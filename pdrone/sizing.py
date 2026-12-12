"""Conceptual sizing: closes the weight/power/energy loop for a Design.

Physics (per arm, stacked rotor pair treated as one disk):
  hover        P = k_stack * T * v_h / FM,            v_h = sqrt(T / (2 rho A))
  forward      P = k_stack*k*T*v_i + P_profile*(1+4.65 mu^2) + 0.5 rho V^3 f
               v_i from Glauert: v_i = v_h^2 / sqrt((V cos a)^2 + (V sin a + v_i)^2)
               P_profile scales with (Vt/Vt_hover)^3 * cd(cl)/cd(cl_hover) when the rotors
               slow down in cruise (variable rpm), within a retreating-blade stall limit.
Mass: fixed equipment + MTOW fractions + motors + powertrain, iterated to
convergence. A design "does not close" when MTOW diverges.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .config import G, Design


@dataclass
class Geometry:
    arm_length_m: float
    footprint_m: float          # square footprint side, rotor tip to rotor tip
    disk_area_per_arm_m2: float


def geometry(d: Design) -> Geometry:
    r = d.rotors
    radius = r.diameter_m / 2
    # adjacent hubs (90 deg apart) must clear each other; rotors must clear the cabin
    l_adjacent = (r.diameter_m + r.tip_clearance_m) / math.sqrt(2)
    l_cabin = radius + r.cabin_half_width_m + r.tip_clearance_m
    arm = max(l_adjacent, l_cabin)
    return Geometry(arm, 2 * arm * math.cos(math.radians(45)) + r.diameter_m, math.pi * radius ** 2)


def drag_area(d: Design) -> float:
    """Equivalent flat-plate drag area including the landing gear type."""
    f = d.eff.flat_plate_area_m2
    if d.frac.gear_type == "amphibious_floats":
        f += d.frac.float_gear_drag_m2
    return f


def hover_power_shaft(d: Design, weight_n: float, lifting_arms: float | None = None) -> float:
    r = d.rotors
    n = lifting_arms or r.n_arms
    A = geometry(d).disk_area_per_arm_m2
    T = weight_n / n
    vh = math.sqrt(T / (2 * d.mission.rho * A))
    return n * r.stack_interference * T * vh / r.figure_of_merit


def _ct_sigma_limit(mu: float) -> float:
    """Stall-limited blade loading in level forward flight (McHugh-type boundary, simplified)."""
    return 0.12 - 0.05 * mu


def _forward_parts(d: Design, weight_n: float, V: float):
    """Induced + parasite power, hover profile power and thrust/weight at airspeed V.
    Only the profile term depends on rotor speed."""
    r, rho = d.rotors, d.mission.rho
    A = geometry(d).disk_area_per_arm_m2
    n = r.n_arms
    drag = 0.5 * rho * V ** 2 * drag_area(d)
    T = math.hypot(weight_n, drag) / n
    tilt = math.atan2(drag, weight_n)
    vh2 = T / (2 * rho * A)
    vi = math.sqrt(vh2)
    for _ in range(200):
        new = vh2 / math.sqrt((V * math.cos(tilt)) ** 2 + (V * math.sin(tilt) + vi) ** 2)
        if abs(new - vi) < 1e-6:
            vi = new
            break
        vi = 0.5 * (vi + new)
    p_hover = hover_power_shaft(d, weight_n)
    vh_hover = math.sqrt((weight_n / n) / (2 * rho * A))
    p_ind_hover = r.stack_interference * r.induced_factor * weight_n * vh_hover
    p_profile = max(p_hover - p_ind_hover, 0.0)
    fixed = n * r.stack_interference * r.induced_factor * T * vi + drag * V
    return fixed, p_profile, T / (weight_n / n)


def _profile_power(d: Design, p_profile: float, t_ratio: float, V: float, vt: float) -> float:
    r = d.rotors
    k = vt / r.tip_speed_mps
    cl_h = 6 * r.hover_ct_sigma
    cl = cl_h * t_ratio / k ** 2
    cd_ratio = (r.blade_cd0 + r.blade_cd2 * cl ** 2) / (r.blade_cd0 + r.blade_cd2 * cl_h ** 2)
    return p_profile * k ** 3 * cd_ratio * (1 + 4.65 * (V / vt) ** 2)


def _best_tip(d: Design, p_profile: float, t_ratio: float, V: float) -> float:
    r = d.rotors
    vt_h = r.tip_speed_mps
    if r.cruise_rpm_min_frac >= 1.0 or V < 1.0:
        return vt_h
    lo = max(r.cruise_rpm_min_frac * vt_h, V / r.max_advance_ratio)
    for _ in range(30):     # stall limit depends on mu, which depends on vt
        need = vt_h * math.sqrt(r.hover_ct_sigma * t_ratio / (r.stall_margin * _ct_sigma_limit(V / lo)))
        if need <= lo + 1e-6:
            break
        lo = need
    if lo >= vt_h:
        return vt_h
    f = lambda vt: _profile_power(d, p_profile, t_ratio, V, vt)     # convex in vt
    if f(lo + 0.05) >= f(lo):
        return lo                     # usually stall-limited: slowest allowed speed is best
    return _golden_min(f, lo, vt_h, tol=0.05)


def cruise_tip_speed(d: Design, weight_n: float, V: float) -> float:
    """Rotor tip speed the flight controller picks at airspeed V: lowest power within
    the rpm range, the advance-ratio cap and the retreating-blade stall margin."""
    _, p_profile, t_ratio = _forward_parts(d, weight_n, V)
    return _best_tip(d, p_profile, t_ratio, V)


def forward_power_shaft(d: Design, weight_n: float, V: float) -> float:
    fixed, p_profile, t_ratio = _forward_parts(d, weight_n, V)
    vt = _best_tip(d, p_profile, t_ratio, V)
    return fixed + _profile_power(d, p_profile, t_ratio, V, vt)


def _golden_min(f, a: float, b: float, tol: float = 1e-3) -> float:
    g = (math.sqrt(5) - 1) / 2
    c, d_ = b - g * (b - a), a + g * (b - a)
    while b - a > tol:
        if f(c) < f(d_):
            b, d_ = d_, c
            c = b - g * (b - a)
        else:
            a, c = c, d_
            d_ = a + g * (b - a)
    return 0.5 * (a + b)


def best_speeds(d: Design, weight_n: float, vmax: float = 70.0,
                headwind: float = 0.0) -> tuple[float, float]:
    """(best-range airspeed, best-endurance airspeed) in m/s, searched 5..vmax.
    Best range maximises ground distance per energy: (V - headwind) / P."""
    lo = max(5.0, headwind + 1.0)
    v_range = _golden_min(lambda v: forward_power_shaft(d, weight_n, v) / (v - headwind), lo, max(vmax, lo + 1))
    v_endur = _golden_min(lambda v: forward_power_shaft(d, weight_n, v), 5.0, vmax)
    return v_range, v_endur


@dataclass
class SizingResult:
    closed: bool
    mtow_kg: float
    masses: dict[str, float] = field(default_factory=dict)
    powers_kw: dict[str, float] = field(default_factory=dict)
    energy_kwh: dict[str, float] = field(default_factory=dict)
    info: dict[str, float] = field(default_factory=dict)
    note: str = ""


def size(d: Design, mtow_guess: float = 3000.0, max_mtow: float = 25000.0) -> SizingResult:
    m, e, eq, fr = d.mission, d.eff, d.equip, d.frac
    eta = e.motor_inverter * e.distribution
    geo = geometry(d)
    mtow = mtow_guess
    res = SizingResult(False, mtow)
    p_gen = 0.0
    for _ in range(500):
        W = mtow * G
        v_range, v_endur = best_speeds(d, W, m.max_speed_mps, m.design_headwind_mps)
        V = m.cruise_speed_mps or v_range
        p_hover = hover_power_shaft(d, W) / eta
        p_cruise = forward_power_shaft(d, W, V) / eta
        p_endur = forward_power_shaft(d, W, v_endur) / eta
        # worst failure: two arms carry the degraded-thrust load (single motor out per arm)
        n_rotors = d.rotors.n_arms * d.rotors.rotors_per_arm
        t_motor = d.motor_tmax_w * W
        # per-motor power at max thrust, stacked with a loaded partner (conservative)
        A = geo.disk_area_per_arm_m2
        p_motor_max = (d.rotors.stack_interference * math.sqrt(2) * t_motor ** 1.5
                       / math.sqrt(2 * m.rho * A) / d.rotors.figure_of_merit)
        p_motor_cont = max(p_motor_max / eq.motor_emergency_rating, 1.3 * hover_power_shaft(d, W) / n_rotors)
        p_peak = max(1.3 * p_hover,
                     hover_power_shaft(d, d.degraded_thrust * W) / eta * 1.15)  # failure case incl. uneven arm loading

        t_cruise_h = m.range_km * 1000 / (V - m.design_headwind_mps) / 3600
        e_mission = p_hover * m.hover_time_s / 3600 + p_cruise * t_cruise_h
        e_reserve = p_endur * m.reserve_cruise_min / 60 + p_hover * m.reserve_hover_s / 3600

        b = d.battery
        usable_per_kg = b.specific_energy_whkg * b.usable_soc * b.end_of_life_capacity / 1000  # kWh/kg
        masses = {}
        if d.powertrain == "battery":
            e_batt = (e_mission + e_reserve) / 1000  # kWh usable
            m_batt = max(e_batt / usable_per_kg,
                         p_peak / 1000 / b.max_c_rate / (b.specific_energy_whkg / 1000))
            masses["battery"] = m_batt
            e_fuel = 0.0
        else:
            h = d.hybrid
            p_gen = p_cruise * h.genset_margin
            if h.genset_basis == "hover":
                p_gen = max(p_gen, 1.05 * p_hover)
            p_gen = max(p_gen, h.genset_fixed_kw * 1000)
            masses["genset"] = (p_gen / 1000 / h.genset_kw_per_kg
                                * (h.dual_generator_mass_factor if h.n_generators > 1 else 1.0)
                                + h.engine_derate_mass_kg)
            e_fuel = (e_mission + e_reserve) / 1000          # kWh electrical from fuel (conservative)
            masses["fuel_and_tank"] = e_fuel * h.fuel_kg_per_kwh_e * h.tank_factor
            e_batt = (p_cruise * h.battery_only_cruise_min / 60 + p_hover * h.battery_only_hover_s / 3600) / 1000
            # Battery power: single failures only. Either the genset fails (battery
            # alone flies to a landing, hover-capable) or a motor fails (genset +
            # battery together supply the degraded-hover peak).
            p_batt = max(1.1 * p_hover, p_peak - p_gen)
            # Loss of one battery string: genset + remaining strings must still hover (x1.1).
            ns = d.battery.n_strings
            if ns > 1:
                p_batt = max(p_batt, (1.1 * p_hover - p_gen) * ns / (ns - 1))
            masses["battery"] = max(e_batt / usable_per_kg,
                                    p_batt / 1000 / b.max_c_rate / (b.specific_energy_whkg / 1000))

        masses["battery"] *= 1 + (d.battery.module_overhead if d.battery.n_strings > 2 else 0.0)
        masses["payload"] = m.payload_kg
        masses["motors_inverters"] = n_rotors * p_motor_cont / 1000 / eq.motor_kw_per_kg
        masses["structure"] = fr.structure * mtow
        if fr.gear_type == "amphibious_floats":
            masses["landing_gear_wheels"] = fr.amphibious_gear_frac * mtow + eq.taxi_motors_kg
        else:
            masses["landing_gear_wheels"] = fr.landing_gear_wheels * mtow + eq.taxi_motors_kg
        masses["hv_wiring"] = fr.hv_wiring * mtow
        masses["avionics_fcs"] = eq.avionics_fcs_kg
        masses["collision_sensors"] = eq.collision_sensors_kg
        masses["seats_interior"] = eq.seats_interior_kg
        masses["fire_suppression"] = (n_rotors * (eq.fire_bottles_per_motor * eq.fire_bottle_kg
                                                  + eq.fire_detect_plumbing_per_motor_kg)
                                      + eq.fire_battery_bay_kg)
        masses["parachutes"] = eq.n_parachutes * (eq.parachute_fixed_kg + eq.parachute_mtow_fraction * mtow)
        float_vol = mtow * eq.flotation_margin / 1025.0
        masses["flotation"] = 0.0 if fr.gear_type == "amphibious_floats" else float_vol * eq.flotation_kg_per_m3
        masses["solar"] = eq.solar_area_m2 * eq.solar_kg_per_m2 + eq.solar_mppt_kg

        new = sum(masses.values())
        if new > max_mtow or new != new:
            res.note = f"does not close (MTOW > {max_mtow:.0f} kg)"
            res.mtow_kg = new
            res.masses = masses
            return res
        if abs(new - mtow) < 1e-5 * mtow:
            mtow = new
            break
        mtow = 0.5 * (mtow + new)
    else:
        res.note = "did not converge"
        return res

    W = mtow * G
    solar_peak_kw = eq.solar_area_m2 * eq.solar_efficiency * 1.0 * 0.85
    batt_nominal_kwh = masses["battery"] * d.battery.specific_energy_whkg / 1000
    canopy_area = 2 * W / (m.rho * eq.parachute_cd * eq.parachute_descent_mps ** 2)
    res.closed = True
    res.mtow_kg = mtow
    res.masses = masses
    res.powers_kw = {"hover": p_hover / 1000, "cruise": p_cruise / 1000,
                     "best_endurance": p_endur / 1000, "peak_failure": p_peak / 1000,
                     "motor_continuous_each": p_motor_cont / 1000,
                     "motor_emergency_each": p_motor_max / 1000,
                     "solar_peak": solar_peak_kw,
                     "genset_rated": (p_gen / 1000) if d.powertrain != "battery" else 0.0,
                     "battery_continuous": batt_nominal_kwh * d.battery.continuous_c_rate,
                     "battery_peak": batt_nominal_kwh * d.battery.max_c_rate}
    res.energy_kwh = {"mission": e_mission / 1000, "reserve": e_reserve / 1000,
                      "battery_nominal": batt_nominal_kwh, "fuel_electrical": e_fuel}
    res.info = {
        "cruise_speed_mps": V, "cruise_tip_speed_mps": cruise_tip_speed(d, W, V), "best_range_speed_mps": v_range, "best_endurance_speed_mps": v_endur,
        "effective_ld": W * V / (p_cruise * eta),
        "disk_loading_n_m2": W / (d.rotors.n_arms * geo.disk_area_per_arm_m2),
        "arm_length_m": geo.arm_length_m, "footprint_m": geo.footprint_m,
        "flight_time_h": t_cruise_h + m.hover_time_s / 3600,
        "float_volume_m3": float_vol,
        "parachute_canopy_area_total_m2": canopy_area,
        "parachute_descent_one_canopy_mps": eq.parachute_descent_mps * math.sqrt(eq.n_parachutes),
        "solar_kwh_per_day": solar_peak_kw * eq.peak_sun_hours,
        "solar_share_of_cruise_pct": 100 * solar_peak_kw / (p_cruise / 1000),
        "solar_days_to_full_battery": batt_nominal_kwh / max(solar_peak_kw * eq.peak_sun_hours, 1e-9),
        "empty_mass_kg": mtow - m.payload_kg - masses.get("fuel_and_tank", 0.0),
        "fuel_usable_kg": masses.get("fuel_and_tank", 0.0) / d.hybrid.tank_factor if d.powertrain != "battery" else 0.0,
        "battery_usable_kwh": batt_nominal_kwh * d.battery.usable_soc * d.battery.end_of_life_capacity,
    }
    return res


def max_range_km(d: Design, lo: float = 5.0, hi: float = 600.0) -> float:
    """Largest mission range (km) for which the design still closes."""
    from dataclasses import replace
    def closes(r):
        return size(replace(d, mission=replace(d.mission, range_km=r))).closed
    if not closes(lo):
        return 0.0
    if closes(hi):
        return hi
    while hi - lo > 1.0:
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if closes(mid) else (lo, mid)
    return lo
