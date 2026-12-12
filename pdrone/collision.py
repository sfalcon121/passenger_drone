"""Automatic collision avoidance (requirement 7).

Pipeline:  sensor detections -> fusion into tracks -> conflict detection
(closest point of approach) -> resolution (choose the nearest safe
velocity to the one the pilot/autopilot wants).

Sensor suite assumed (docs/04_configuration.md): 8-camera 360 deg ring
(stereo pairs), 4 imaging radars, 2 lidars (forward/down), ADS-B In,
radar altimeter. This module is sensor-agnostic: each sensor driver
produces `Detection`s in the local NED frame.

All maths is 3-D, constant-velocity prediction. Production systems need
probabilistic tracking (e.g. IMM/JPDA) and certified sense-and-avoid
logic (cf. ACAS sXu); this is the reference behaviour to test against.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum

Vec = tuple[float, float, float]   # north, east, up (m or m/s)


def _sub(a: Vec, b: Vec) -> Vec: return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _add(a: Vec, b: Vec) -> Vec: return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def _mul(a: Vec, k: float) -> Vec: return (a[0] * k, a[1] * k, a[2] * k)
def _dot(a: Vec, b: Vec) -> float: return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _norm(a: Vec) -> float: return math.sqrt(_dot(a, a))


@dataclass
class Detection:
    sensor: str                 # "camera", "radar", "lidar", "adsb"
    position: Vec               # relative to own aircraft
    velocity: Vec = (0.0, 0.0, 0.0)   # absolute velocity of the object
    radius_m: float = 5.0       # object size estimate
    confidence: float = 0.8


@dataclass
class Track:
    position: Vec
    velocity: Vec
    radius_m: float
    sensors: set[str] = field(default_factory=set)
    confidence: float = 0.0


SENSOR_WEIGHT = {"adsb": 1.0, "radar": 0.9, "lidar": 0.9, "camera": 0.7}


def fuse(detections: list[Detection], gate_m: float = 15.0) -> list[Track]:
    """Greedy nearest-neighbour association, confidence-weighted average.
    Confidence of independent sensors combines as 1 - prod(1 - c)."""
    tracks: list[tuple[Track, list[Detection]]] = []
    for d in sorted(detections, key=lambda d: -d.confidence):
        best = None
        for t, members in tracks:
            dist = _norm(_sub(t.position, d.position))
            if dist <= gate_m and (best is None or dist < best[0]):
                best = (dist, t, members)
        if best is None:
            tracks.append((Track(d.position, d.velocity, d.radius_m), [d]))
        else:
            best[2].append(d)
    out = []
    for t, members in tracks:
        w = [m.confidence * SENSOR_WEIGHT.get(m.sensor, 0.5) for m in members]
        sw = sum(w) or 1.0
        pos = tuple(sum(wi * m.position[k] for wi, m in zip(w, members)) / sw for k in range(3))
        vel = tuple(sum(wi * m.velocity[k] for wi, m in zip(w, members)) / sw for k in range(3))
        miss = 1.0
        for m in members:
            miss *= 1 - m.confidence
        out.append(Track(pos, vel, max(m.radius_m for m in members),
                         {m.sensor for m in members}, 1 - miss))
    return out


def cpa(rel_pos: Vec, rel_vel: Vec, horizon_s: float) -> tuple[float, float]:
    """(time of closest approach clipped to [0, horizon], distance then)."""
    vv = _dot(rel_vel, rel_vel)
    t = 0.0 if vv < 1e-9 else max(0.0, min(horizon_s, -_dot(rel_pos, rel_vel) / vv))
    return t, _norm(_add(rel_pos, _mul(rel_vel, t)))


class Alert(Enum):
    CLEAR = 0
    TRAFFIC = 1        # caution: conflict predicted beyond resolution horizon
    RESOLVE = 2        # avoidance manoeuvre required


@dataclass
class AvoidanceConfig:
    own_radius_m: float = 8.0            # half the rotor-tip footprint + margin
    separation_m: float = 30.0           # required miss distance beyond both radii
    resolve_horizon_s: float = 20.0
    traffic_horizon_s: float = 45.0
    min_confidence: float = 0.3
    max_speed_mps: float = 45.0
    max_climb_mps: float = 5.0
    max_descent_mps: float = 3.0


@dataclass
class AvoidanceResult:
    alert: Alert
    velocity_cmd: Vec
    threats: list[Track]
    overridden: bool


def _min_miss(v_own: Vec, tracks: list[Track], horizon: float) -> float:
    worst = math.inf
    for t in tracks:
        _, d = cpa(t.position, _sub(t.velocity, v_own), horizon)
        worst = min(worst, d - t.radius_m)
    return worst


def avoid(v_desired: Vec, tracks: list[Track], authority: str = "command",
          cfg: AvoidanceConfig = AvoidanceConfig(), altitude_agl_m: float = 1e9) -> AvoidanceResult:
    """Choose the velocity closest to `v_desired` that keeps every track at
    least own_radius + separation away over the resolution horizon.
    authority='advisory' (FREESTYLE) computes alerts but never overrides.
    """
    tracks = [t for t in tracks if t.confidence >= cfg.min_confidence]
    need = cfg.own_radius_m + cfg.separation_m
    threats_now = [t for t in tracks if _min_miss(v_desired, [t], cfg.resolve_horizon_s) < need]
    if threats_now:
        alert = Alert.RESOLVE
    elif any(_min_miss(v_desired, [t], cfg.traffic_horizon_s) < need for t in tracks):
        alert = Alert.TRAFFIC
    else:
        return AvoidanceResult(Alert.CLEAR, v_desired, [], False)
    if alert is Alert.TRAFFIC or authority != "command":
        return AvoidanceResult(alert, v_desired, threats_now, False)

    # Candidate velocities: rotate desired heading, change speed, climb/descend, stop.
    spd = math.hypot(v_desired[0], v_desired[1])
    hdg = math.atan2(v_desired[1], v_desired[0]) if spd > 0.1 else 0.0
    cands: list[Vec] = [(0.0, 0.0, 0.0)]
    for dpsi in range(-180, 180, 15):
        for k in (1.0, 0.6, 0.3, 1.2):
            s = min(max(spd, 10.0) * k, cfg.max_speed_mps)
            for vz in (v_desired[2], cfg.max_climb_mps, -cfg.max_descent_mps, 0.0):
                if vz < 0 and altitude_agl_m < 60:
                    continue   # don't resolve downward near the ground
                a = hdg + math.radians(dpsi)
                cands.append((s * math.cos(a), s * math.sin(a), vz))
    best, best_cost = None, math.inf
    fallback, fallback_miss = (0.0, 0.0, 0.0), -math.inf
    for c in cands:
        miss = _min_miss(c, tracks, cfg.resolve_horizon_s)
        if miss > fallback_miss:
            fallback, fallback_miss = c, miss
        if miss >= need:
            cost = _norm(_sub(c, v_desired))
            if cost < best_cost:
                best, best_cost = c, cost
    return AvoidanceResult(alert, best if best is not None else fallback, threats_now, True)
