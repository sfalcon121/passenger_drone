"""Envelope protection: the safeguards active in AUTO and MANUAL.

Takes the pilot's (or autopilot's) command and clamps it to safe limits.
Returns the limited command plus the list of protections that acted, so the
crew-alerting system can tell the pilot why the aircraft did not follow.
Values are placeholders pending handling-qualities and flight-test work.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace


@dataclass
class Command:
    roll_deg: float = 0.0
    pitch_deg: float = 0.0        # nose-down positive = accelerate forward
    yaw_rate_dps: float = 0.0
    climb_mps: float = 0.0        # negative = descent


@dataclass
class State:
    altitude_agl_m: float
    airspeed_mps: float
    north_m: float = 0.0          # position relative to geofence centre
    east_m: float = 0.0
    heading_deg: float = 0.0
    landing: bool = False         # in a planned landing phase
    degraded: bool = False        # survivable propulsion failure present


@dataclass
class Limits:
    max_bank_deg: float = 25.0
    max_pitch_deg: float = 20.0
    degraded_bank_deg: float = 12.0
    max_yaw_rate_dps: float = 30.0
    max_climb_mps: float = 5.0
    max_descent_mps: float = 6.0
    # Vortex-ring-state protection: limit descent at low airspeed.
    vrs_airspeed_mps: float = 12.0
    vrs_max_descent_mps: float = 3.0
    # Ground proximity.
    low_alt_m: float = 30.0
    low_alt_descent_mps: float = 1.5
    low_alt_bank_deg: float = 15.0
    ceiling_agl_m: float = 1200.0
    geofence_radius_m: float = 50_000.0
    geofence_buffer_m: float = 1_000.0


def protect(cmd: Command, s: State, lim: Limits = Limits()) -> tuple[Command, list[str]]:
    out = replace(cmd)
    acted: list[str] = []

    def clamp(attr: str, lo: float, hi: float, tag: str) -> None:
        v = getattr(out, attr)
        nv = max(lo, min(hi, v))
        if nv != v:
            setattr(out, attr, nv)
            if tag not in acted:
                acted.append(tag)

    bank = lim.degraded_bank_deg if s.degraded else lim.max_bank_deg
    if s.altitude_agl_m < lim.low_alt_m:
        bank = min(bank, lim.low_alt_bank_deg)
    clamp("roll_deg", -bank, bank, "bank_limit")
    clamp("pitch_deg", -lim.max_pitch_deg, lim.max_pitch_deg, "pitch_limit")
    clamp("yaw_rate_dps", -lim.max_yaw_rate_dps, lim.max_yaw_rate_dps, "yaw_rate_limit")

    max_desc = lim.max_descent_mps
    if s.airspeed_mps < lim.vrs_airspeed_mps:
        if out.climb_mps < -lim.vrs_max_descent_mps:
            acted.append("vortex_ring_protection")
        max_desc = min(max_desc, lim.vrs_max_descent_mps)
    if s.altitude_agl_m < lim.low_alt_m and not s.landing:
        if out.climb_mps < -lim.low_alt_descent_mps:
            acted.append("ground_proximity")
        max_desc = min(max_desc, lim.low_alt_descent_mps)
    max_climb = lim.max_climb_mps
    if s.altitude_agl_m >= lim.ceiling_agl_m:
        max_climb = 0.0
    clamp("climb_mps", -max_desc, max_climb, "vertical_speed_limit")
    if s.altitude_agl_m >= lim.ceiling_agl_m and cmd.climb_mps > 0:
        acted.append("ceiling")

    # Geofence: block horizontal commands that move further outward.
    r = math.hypot(s.north_m, s.east_m)
    if r > lim.geofence_radius_m - lim.geofence_buffer_m and r > 0:
        hdg = math.radians(s.heading_deg)
        # body-frame command -> ground direction (pitch fwd, roll right)
        fwd, right = out.pitch_deg, out.roll_deg
        n = fwd * math.cos(hdg) - right * math.sin(hdg)
        e = fwd * math.sin(hdg) + right * math.cos(hdg)
        outward = (n * s.north_m + e * s.east_m) / r
        if outward > 0:
            ux, uy = s.north_m / r, s.east_m / r
            n -= outward * ux
            e -= outward * uy
            out.pitch_deg = n * math.cos(hdg) + e * math.sin(hdg)
            out.roll_deg = -n * math.sin(hdg) + e * math.cos(hdg)
            acted.append("geofence")
    return out, acted
