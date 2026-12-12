"""Aircraft capabilities for the hybrid baseline: payload-range, hover
ceiling, hover endurance, speed, climb, endurance, failure performance.

"Sustained" power = genset (lapsed with density) + battery continuous
rating; "short-time" adds the battery peak rating. Hover needs more
power than the cruise-sized genset makes, so hover time is limited by the
battery: one of the main characteristics of this design.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from .config import G, Design
from .sizing import SizingResult, best_speeds, forward_power_shaft, hover_power_shaft, _golden_min


def isa_density(alt_m: float, dT: float = 0.0) -> float:
    T_isa = 288.15 - 0.0065 * alt_m
    p = 101325.0 * (T_isa / 288.15) ** 5.25588
    return p / (287.053 * (T_isa + dT))


def _at_rho(d: Design, rho: float) -> Design:
    return replace(d, mission=replace(d.mission, rho=rho))


def genset_available_kw(d: Design, r: SizingResult, rho: float) -> float:
    """Turbine power lapse ~ density ratio^0.8 relative to the sizing condition."""
    return r.powers_kw["genset_rated"] * min(1.0, (rho / d.mission.rho) ** 0.8)


def _eta(d: Design) -> float:
    return d.eff.motor_inverter * d.eff.distribution


def hover_ceiling_m(d: Design, r: SizingResult, mass_kg: float, dT: float = 0.0,
                    short_time: bool = False) -> float:
    """Highest altitude (out of ground effect) where available power covers hover."""
    def margin(h):
        rho = isa_density(h, dT)
        need = hover_power_shaft(_at_rho(d, rho), mass_kg * G) / _eta(d) / 1000
        batt = r.powers_kw["battery_peak" if short_time else "battery_continuous"]
        motors = 8 * r.powers_kw["motor_continuous_each"] / _eta(d)
        avail = min(genset_available_kw(d, r, rho) + batt, motors)
        return avail - need
    if margin(0) < 0:
        return 0.0
    lo, hi = 0.0, 8000.0
    if margin(hi) > 0:
        return hi
    while hi - lo > 5:
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if margin(mid) > 0 else (lo, mid)
    return lo


def hover_endurance_min(d: Design, r: SizingResult, mass_kg: float, keep_reserve_kwh: float) -> float:
    """Continuous hover with genset at full power and the battery covering
    the deficit, keeping `keep_reserve_kwh` in the battery (genset-out landing)."""
    p_hover = hover_power_shaft(d, mass_kg * G) / _eta(d) / 1000
    deficit = p_hover - r.powers_kw["genset_rated"]
    if deficit <= 0:
        return math.inf
    return max(0.0, r.info["battery_usable_kwh"] - keep_reserve_kwh) / deficit * 60


def range_km(d: Design, r: SizingResult, payload_kg: float, fuel_kg: float, headwind_mps: float = 0.0) -> float:
    """Cruise range at best-range speed, burning fuel down to the reserve.
    Includes 3 min hover and taxi allowances; integrates weight loss."""
    eta = _eta(d)
    bsfc = d.hybrid.fuel_kg_per_kwh_e
    empty = r.mtow_kg - d.mission.payload_kg - r.info["fuel_usable_kg"]
    mass = empty + payload_kg + fuel_kg
    reserve = (r.powers_kw["best_endurance"] * d.mission.reserve_cruise_min / 60
               + r.powers_kw["hover"] * d.mission.reserve_hover_s / 3600) * bsfc
    fuel = fuel_kg - hover_power_shaft(d, mass * G) / eta / 1000 * d.mission.hover_time_s / 3600 * bsfc
    dist = 0.0
    step = 5000.0
    while fuel > reserve:
        W = (empty + payload_kg + fuel) * G
        v, _ = best_speeds(d, W, d.mission.max_speed_mps, headwind_mps)
        p = forward_power_shaft(d, W, v) / eta / 1000
        burn = p * step / (v - headwind_mps) / 3600 * bsfc
        if burn > fuel - reserve:
            dist += step * (fuel - reserve) / burn
            break
        fuel -= burn
        dist += step
    return dist / 1000


def max_speed_mps(d: Design, r: SizingResult, mass_kg: float, sustained_kw: float) -> float:
    """Highest speed whose power fits in `sustained_kw` (capped by max_speed)."""
    eta = _eta(d)
    W = mass_kg * G
    lo = _golden_min(lambda v: forward_power_shaft(d, W, v), 5.0, 70.0)
    hi = 90.0
    if forward_power_shaft(d, W, lo) / eta / 1000 > sustained_kw:
        return 0.0
    while hi - lo > 0.05:
        mid = 0.5 * (lo + hi)
        if forward_power_shaft(d, W, mid) / eta / 1000 <= sustained_kw:
            lo = mid
        else:
            hi = mid
    return lo


def climb_rate_mps(d: Design, mass_kg: float, avail_kw: float, v: float) -> float:
    W = mass_kg * G
    excess = avail_kw * 1000 * _eta(d) - forward_power_shaft(d, W, v)
    return max(0.0, excess * 0.8 / W)


@dataclass
class Capabilities:
    rows: list[tuple[str, str, str]]          # (capability, value, note)
    payload_range: list[tuple[float, float, float]]   # (payload kg, fuel kg, range km)


def capabilities(d: Design, r: SizingResult) -> Capabilities:
    rows = []
    mtow = r.mtow_kg
    fuel_full = r.info["fuel_usable_kg"]
    payload = d.mission.payload_kg
    gen = r.powers_kw["genset_rated"]
    sustained = gen + r.powers_kw["battery_continuous"]
    eta = _eta(d)
    W = mtow * G
    v_r, v_e = best_speeds(d, W, d.mission.max_speed_mps)

    rng = range_km(d, r, payload, fuel_full)
    rows.append(("Range, full payload (1,400 lb), still air", f"{rng:.0f} km ({rng / 1.852:.0f} nm)",
                 "best-range speed, fuel reserve kept"))
    rows.append(("Range, full payload, 25 kt headwind", f"{range_km(d, r, payload, fuel_full, 25 * 0.5144):.0f} km", ""))
    rows.append(("Ferry range (pilot only, ~90 kg)", f"{range_km(d, r, 90.0, fuel_full):.0f} km", "tank-limited"))
    endur_h = (fuel_full - (r.powers_kw["best_endurance"] * d.mission.reserve_cruise_min / 60) * d.hybrid.fuel_kg_per_kwh_e) \
        / (r.powers_kw["best_endurance"] * d.hybrid.fuel_kg_per_kwh_e)
    rows.append(("Endurance (loiter at best-endurance speed)", f"{endur_h:.1f} h", f"at {v_e * 3.6:.0f} km/h"))
    rows.append(("Cruise speed (best range, capped)", f"{v_r * 3.6:.0f} km/h ({v_r / 0.5144:.0f} kt)",
                 f"cap {d.mission.max_speed_mps * 3.6:.0f} km/h for edge-wise rotor limits"))
    vmax_gen = max_speed_mps(d, r, mtow, gen)
    rows.append(("Max sustained speed on generator alone", f"{min(vmax_gen, d.mission.max_speed_mps) * 3.6:.0f} km/h",
                 "power-limited value " f"{vmax_gen * 3.6:.0f} km/h before the cap"))
    rows.append(("Climb rate at MTOW (sustained power)", f"{climb_rate_mps(d, mtow, sustained, v_e):.1f} m/s",
                 f"at {v_e * 3.6:.0f} km/h; {climb_rate_mps(d, mtow, gen, v_e):.1f} m/s on genset alone"))
    keep = hover_power_shaft(d, W) / eta / 1000 * 120 / 3600
    he = hover_endurance_min(d, r, mtow, keep)
    if math.isinf(he):
        rows.append(("Continuous hover at MTOW", "unlimited",
                     f"genset {gen:.0f} kW ≥ hover {r.powers_kw['hover']:.0f} kW: hovers on the generator alone"))
    else:
        rows.append(("Continuous hover at MTOW", f"{he:.1f} min",
                     f"genset {gen:.0f} kW < hover {r.powers_kw['hover']:.0f} kW: battery covers the gap; "
                     "2-min genset-out landing kept"))
    for label, dT in (("ISA", 0.0), ("ISA+20 °C (hot day)", 20.0)):
        hc = hover_ceiling_m(d, r, mtow, dT)
        rows.append((f"Hover ceiling OGE at MTOW, {label}", f"{hc:,.0f} m ({hc * 3.281:,.0f} ft)", "power-limited; blade stall at altitude not modelled"))
    rows.append(("Max hold-position wind", "≈ 87 kt (quasi-steady)", "see wind section; gusts need HQ sim"))
    rows.append(("Two-motor failure (different arms)", "controlled hover and landing",
                 "24/24 cases; motors at emergency rating"))
    from .hybrid import POLICIES, simulate
    sim = simulate(d, r, POLICIES["safety"])
    rows.append(("Generator failure", "battery-only landing" if sim.min_genset_out_margin_kwh >= 0 else "NOT covered",
                 f"min margin {sim.min_genset_out_margin_kwh:.1f} kWh over the 500 km mission (simulated)"))
    ns = d.battery.n_strings
    one_string_kw = gen + r.powers_kw["battery_peak"] * (ns - 1) / ns
    rows.append(("Battery module failure", "continue and land vertically" if one_string_kw >= r.powers_kw["hover"] else "NOT hover-capable",
                 f"genset {gen:.0f} kW + remaining {ns - 1} of {ns} modules = {one_string_kw:.0f} kW vs hover {r.powers_kw['hover']:.0f} kW"))
    ng = d.hybrid.n_generators
    if ng > 1:
        half = gen * (ng - 1) / ng
        rows.append(("One of two generators fails", "continue the mission" if half >= r.powers_kw["cruise"] else "divert",
                     f"remaining generator {half:.0f} kW vs cruise {r.powers_kw['cruise']:.0f} kW; battery covers hover peaks"))
    rows.append(("Payload", "4 seats, 1,400 lb (635 kg)", ""))
    rows.append(("Footprint / rotor diameter", f"{r.info['footprint_m']:.1f} m square / {d.rotors.diameter_m} m", ""))

    pr = []
    for p in (0, 150, 300, 450, payload):
        pr.append((p, fuel_full, range_km(d, r, p, fuel_full)))
    return Capabilities(rows, pr)
