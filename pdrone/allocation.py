"""Control allocation and motor-failure survivability analysis.

Question answered: for a given rotor layout, with any set of motors failed,
can the remaining motors still (a) hold the aircraft level in hover with
zero net roll/pitch/yaw moment and (b) keep enough control margin in every
axis to fly a controlled landing?

Everything is normalised: thrust in units of aircraft weight W, positions
in units of arm length L (hub distance from centre), moments in W*L.
Each check is a linear programme solved with `pdrone.lp`.

Sign conventions: x forward, y left, z up. A rotor with spin=+1 turns
counter-clockwise seen from above and its reaction torque yaws the body
clockwise (negative Mz).
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field

from .lp import linprog_max

AXES = ("roll", "pitch", "yaw")


@dataclass(frozen=True)
class Rotor:
    name: str
    x: float          # forward position / L
    y: float          # left position / L
    spin: int         # +1 CCW from above, -1 CW
    arm: int          # arm index, for common-cause grouping


def quad_x(kq_n: float) -> tuple[list[Rotor], float]:
    """Plain 4-rotor X quad. Returns (rotors, kq_n)."""
    rotors = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        rotors.append(Rotor(f"M{k + 1}", math.cos(a), math.sin(a), 1 if k % 2 == 0 else -1, k))
    return rotors, kq_n


def coax_x8(kq_n: float) -> tuple[list[Rotor], float]:
    """4-arm X layout with a coaxial, counter-rotating pair on each arm."""
    rotors = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        s = 1 if k % 2 == 0 else -1
        x, y = math.cos(a), math.sin(a)
        rotors.append(Rotor(f"A{k + 1}U", x, y, s, k))
        rotors.append(Rotor(f"A{k + 1}L", x, y, -s, k))
    return rotors, kq_n


def stacked_x8(kq_n: float) -> tuple[list[Rotor], float]:
    """BASELINE. 4-arm X layout with two CO-rotating stacked rotors per arm;
    spin direction alternates arm to arm (like a quad). Found by exhaustive
    search over spin patterns: it is the only family that keeps full
    control after any two motor failures on *different* arms. Losing both
    motors on one arm is not survivable by any 4-arm layout (the remaining
    arms lie on one line) and must be made extremely improbable by design.
    """
    rotors = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        s = 1 if k % 2 == 0 else -1
        x, y = math.cos(a), math.sin(a)
        rotors.append(Rotor(f"A{k + 1}U", x, y, s, k))
        rotors.append(Rotor(f"A{k + 1}L", x, y, s, k))
    return rotors, kq_n


def coax_hex12(kq_n: float) -> tuple[list[Rotor], float]:
    """ALTERNATIVE (not a quadcopter): 6 arms, counter-rotating coaxial pair
    per arm. Survives every 2-motor failure, including both on one arm."""
    rotors = []
    for k in range(6):
        a = math.radians(30 + 60 * k)
        s = 1 if k % 2 == 0 else -1
        x, y = math.cos(a), math.sin(a)
        rotors.append(Rotor(f"A{k + 1}U", x, y, s, k))
        rotors.append(Rotor(f"A{k + 1}L", x, y, -s, k))
    return rotors, kq_n


def stacked_rect8(kq_n: float, ax: float = 0.6, ay: float = 0.8) -> tuple[list[Rotor], float]:
    """Tandem-wing quadplane lift system: 4 stacked co-rotating pairs at the
    ends of two fore-aft booms, i.e. a rectangle (+-ax forward, +-ay lateral,
    normalised so the hub distance from centre is 1). Spin alternates around
    the rectangle like an X quad."""
    n = math.hypot(ax, ay)
    pts = [(ax, ay, 1), (-ax, ay, -1), (-ax, -ay, 1), (ax, -ay, -1)]
    rotors = []
    for k, (x, y, s) in enumerate(pts):
        rotors.append(Rotor(f"P{k + 1}U", x / n, y / n, s, k))
        rotors.append(Rotor(f"P{k + 1}L", x / n, y / n, s, k))
    return rotors, kq_n


LAYOUTS = {"quad_x": quad_x, "coax_x8": coax_x8, "stacked_x8": stacked_x8, "coax_hex12": coax_hex12}


def effectiveness(rotors: list[Rotor], kq_n: float) -> list[list[float]]:
    """Rows: Fz, Mx(roll), My(pitch), Mz(yaw); one column per rotor."""
    return [
        [1.0 for _ in rotors],
        [r.y for r in rotors],
        [-r.x for r in rotors],
        [-r.spin * kq_n for r in rotors],
    ]


def max_moment(rotors, kq_n, failed: set[str], t_max: float, fz: float,
               axis: int | None = None, sign: int = 1) -> float | None:
    """Largest moment attainable about `axis` (0 roll, 1 pitch, 2 yaw) in
    direction `sign` while producing total thrust `fz` and zero moment on
    the other axes. axis=None only checks trim feasibility (returns 0.0).
    Returns None when even trim is impossible.
    """
    alive = [r for r in rotors if r.name not in failed]
    p = len(alive)
    if p == 0:
        return None
    B = effectiveness(alive, kq_n)
    # variables: t_1..t_p, s_1..s_p (upper-bound slacks), m
    nv = 2 * p + 1
    A, b = [], []
    A.append(B[0] + [0.0] * p + [0.0]); b.append(fz)
    for k in range(3):
        coef_m = -float(sign) if axis == k else 0.0
        A.append(B[k + 1] + [0.0] * p + [coef_m]); b.append(0.0)
    for i in range(p):
        row = [0.0] * nv
        row[i] = 1.0
        row[p + i] = 1.0
        A.append(row); b.append(t_max)
    c = [0.0] * nv
    if axis is not None:
        c[-1] = 1.0
    status, x, obj = linprog_max(c, A, b)
    if status != "optimal":
        return None
    return obj if axis is not None else 0.0


@dataclass
class Requirement:
    """Minimum capability that must remain after a failure.

    Placeholder values: final numbers come from handling-qualities analysis
    and the certification basis (engineering task).
    """
    thrust: float = 1.10        # total thrust available, in W (arrest descent / flare)
    roll: float = 0.03          # moment, in W*L
    pitch: float = 0.03
    yaw_frac_kq: float = 0.10   # yaw moment as fraction of W*kq_n


@dataclass
class CaseResult:
    failed: tuple[str, ...]
    margins: dict[str, float | None] = field(default_factory=dict)  # e.g. "roll+": value
    passed: bool = False


def evaluate_case(rotors, kq_n, failed, t_max, req: Requirement) -> CaseResult:
    res = CaseResult(tuple(sorted(failed)))
    need = {"roll": req.roll, "pitch": req.pitch, "yaw": req.yaw_frac_kq * kq_n}
    trim_ok = max_moment(rotors, kq_n, set(failed), t_max, req.thrust) is not None
    ok = trim_ok
    for k, ax in enumerate(AXES):
        for sgn, tag in ((1, "+"), (-1, "-")):
            v = max_moment(rotors, kq_n, set(failed), t_max, req.thrust, k, sgn) if trim_ok else None
            res.margins[ax + tag] = v
            if v is None or v < need[ax] - 1e-9:
                ok = False
    res.passed = ok
    return res


def failure_sets(rotors, n_failed: int, exclude_same_arm: bool = False):
    for combo in itertools.combinations(rotors, n_failed):
        if exclude_same_arm and len({r.arm for r in combo}) < len(combo):
            continue
        yield {r.name for r in combo}


def survey(rotors, kq_n, t_max, req, n_failed, exclude_same_arm=False) -> list[CaseResult]:
    return [evaluate_case(rotors, kq_n, f, t_max, req)
            for f in failure_sets(rotors, n_failed, exclude_same_arm)]


def min_tmax(rotors, kq_n, req, max_failed: int, exclude_same_arm=False,
             hi: float = 2.0, tol: float = 1e-3) -> float | None:
    """Smallest per-motor max thrust (in W) such that every failure set of
    size 0..max_failed passes. None if unreachable even at `hi`."""
    sets = [set()]
    for n in range(1, max_failed + 1):
        sets += list(failure_sets(rotors, n, exclude_same_arm))

    def all_pass(t):
        return all(evaluate_case(rotors, kq_n, f, t, req).passed for f in sets)

    if not all_pass(hi):
        return None
    lo = req.thrust / len(rotors)
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if all_pass(mid):
            hi = mid
        else:
            lo = mid
    return hi


def allocate(rotors, kq_n, failed: set[str], t_max: float, wrench: list[float]) -> list[float] | None:
    """Reference allocator: thrust per rotor (W units) meeting the desired
    [Fz, Mx, My, Mz] exactly while keeping thrusts as far from saturation
    as possible (maximise the minimum headroom). Failed rotors get 0.
    Returns None if the wrench is unattainable.
    """
    alive = [r for r in rotors if r.name not in failed]
    p = len(alive)
    B = effectiveness(alive, kq_n)
    # vars: t (p), s_hi (p), s_lo (p), h ; t + s_hi = t_max ; t - s_lo = 0 ; s_hi - h - e_hi = 0 ...
    # Simpler: maximise h subject to t_i >= h, t_i <= t_max - h  (h >= 0)
    # vars: t(p), a(p): t - a - h = 0 ; c(p): t + c + h = t_max ; h
    nv = 3 * p + 1
    A, b = [], []
    for k in range(4):
        A.append(B[k] + [0.0] * (2 * p + 1)); b.append(wrench[k])
    for i in range(p):
        row = [0.0] * nv; row[i] = 1.0; row[p + i] = -1.0; row[-1] = -1.0
        A.append(row); b.append(0.0)
        row = [0.0] * nv; row[i] = 1.0; row[2 * p + i] = 1.0; row[-1] = 1.0
        A.append(row); b.append(t_max)
    c = [0.0] * nv; c[-1] = 1.0
    status, x, _ = linprog_max(c, A, b)
    if status != "optimal":
        return None
    out, j = [], 0
    for r in rotors:
        if r.name in failed:
            out.append(0.0)
        else:
            out.append(x[j]); j += 1
    return out
