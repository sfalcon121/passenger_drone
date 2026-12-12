"""Wind capability check (user requirement: wind resistance comparable to a
high-end helicopter, taken as 35 kt steady from any azimuth + 15 kt gust
for hover/take-off/landing, and the mission flown into a 25 kt headwind).

Quasi-steady checks only. Real gust response (rotor flapping, the
'dihedral' rolling moment of edge-wise rotors, control bandwidth with 6 m
rotors) needs a handling-qualities simulation and wind-tunnel/flight test.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from .allocation import LAYOUTS, max_moment
from .config import G, Design
from .envelope import Limits
from .sizing import SizingResult, forward_power_shaft, geometry, size

KT = 0.514444


@dataclass
class WindReport:
    hover_wind_mps: float
    tilt_deg: float
    tilt_allowed_deg: float
    power_kw: float
    power_available_kw: float
    roll_authority_used: float        # fraction of nominal roll moment
    max_hold_wind_kt: float
    range_in_headwind_km: float       # baseline fuel, 25 kt headwind
    mtow_for_full_range_in_headwind_kg: float | None
    passed: bool
    notes: list[str]


def assess_wind(d: Design, res: SizingResult, limits: Limits = Limits()) -> WindReport:
    w, m = d.wind, d.mission
    W = res.mtow_kg * G
    eta = d.eff.motor_inverter * d.eff.distribution
    notes = []

    v = (w.hover_steady_kt + w.gust_kt) * KT
    drag_side = 0.5 * m.rho * v ** 2 * d.eff.side_flat_plate_area_m2
    tilt = math.degrees(math.atan2(drag_side, W))
    tilt_allowed = limits.max_bank_deg * w.max_tilt_frac_of_bank_limit
    # side-on flight: use the larger area for parasite power
    d_side = replace(d, eff=replace(d.eff, flat_plate_area_m2=d.eff.side_flat_plate_area_m2))
    p_wind = forward_power_shaft(d_side, W, v) / eta / 1000
    n_rotors = d.rotors.n_arms * d.rotors.rotors_per_arm
    p_avail = n_rotors * res.powers_kw["motor_continuous_each"] / eta

    # Rolling moment from side force acting above the CG, vs nominal authority.
    rotors, kq_n = LAYOUTS[d.rotors.layout](d.rotors.torque_to_thrust_m / geometry(d).arm_length_m)
    t_cont = d.motor_tmax_w / d.equip.motor_emergency_rating
    roll_avail = max_moment(rotors, kq_n, set(), t_cont, 1.0, 0, 1) or 1e-9
    roll_need = drag_side * d.eff.cp_height_above_cg_m / (W * geometry(d).arm_length_m)
    used = roll_need / roll_avail

    # Highest steady wind the aircraft can hold position in (tilt-limited or speed-limited).
    v_tilt = math.sqrt(2 * W * math.tan(math.radians(tilt_allowed)) / (m.rho * d.eff.side_flat_plate_area_m2))
    hold = min(v_tilt, m.max_speed_mps) / KT

    # Headwind: how far does the baseline fuel go, and what MTOW to keep 500 km?
    hw = w.cruise_headwind_kt * KT
    e_cruise_kwh = res.energy_kwh["mission"] - res.powers_kw["hover"] * m.hover_time_s / 3600
    from .sizing import best_speeds
    vr, _ = best_speeds(d, W, m.max_speed_mps, hw)
    p_cruise_kw = forward_power_shaft(d, W, vr) / eta / 1000
    range_hw = e_cruise_kwh / p_cruise_kw * (vr - hw) * 3.6
    r2 = size(replace(d, mission=replace(m, design_headwind_mps=hw)))
    mtow_hw = r2.mtow_kg if r2.closed else None

    passed = tilt <= tilt_allowed and p_wind <= p_avail and used <= 0.5
    if used > 0.3:
        notes.append("side-wind rolling moment uses a large share of roll authority")
    notes.append("edge-wise rotor flapping moments in crosswind not modelled: needs HQ simulation")
    notes.append("large (6-7 m) rotors need collective-pitch control for gust-rejection bandwidth")
    if mtow_hw is None:
        notes.append("full 500 km into a 25 kt headwind does not close: reserve covers part of it")
    if range_hw >= 0.99 * m.range_km:
        notes.append(f"design point: {m.range_km:.0f} km into a {w.cruise_headwind_kt:.0f} kt headwind is met")
    return WindReport(v, tilt, tilt_allowed, p_wind, p_avail, used, hold, range_hw, mtow_hw, passed, notes)
