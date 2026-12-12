"""Tandem-wing hybrid quadplane: the owner's winged VTOL configuration.

Configuration (original to this project):
  - 4-seat cabin fuselage with a FRONT and a REAR wing (tandem). Lift is
    shared between the wings, so the CG can sit anywhere between them:
    large CG range for 1,400 lb of passengers and baggage.
  - Two fore-aft BOOMS joining the wings, one each side of the cabin.
    Each boom carries two stacked co-rotating lift-rotor pairs (one ahead
    of the front wing, one behind the rear wing): 8 lift motors in a
    rectangle (`allocation.stacked_rect8`), two-failure tolerant like the
    multicopter. Lift rotors stop and lock fore-aft in cruise.
  - Two electric PUSHER propellers at the rear-wing/boom junctions for
    cruise; either one can fail.
  - Series hybrid: 600 hp-class turboshaft generator + 2 battery strings.

Cruise physics (wing-borne):
  D = q (f_body + f_booms + f_stopped_rotors + S Cd0_wing) + W^2 / (q pi b^2 e)
  P_cruise = D V / eta_prop
Hover physics reuse `sizing.hover_power_shaft` with a download factor for
rotor wake hitting the wings.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from .config import G, Design, baseline
from .sizing import _golden_min, hover_power_shaft


@dataclass
class Airfoil:
    """Section polar at the wing's Reynolds number (~3-4 million: 1 m chord, 50-60 m/s).
    cd = cd_min + k_cd * (cl - cl_min_drag)^2, with k_low_cd used below cl_min_drag."""
    name: str
    cd_min: float
    cl_min_drag: float
    k_cd: float
    k_low_cd: float
    cl_max: float             # wing maximum lift, flaps included where the section has them
    cm: float                 # section pitching moment (nose-down negative)
    structure_factor: float   # wing structure mass vs the baseline section
    note: str = ""


AIRFOILS = {
    # Baseline: a natural-laminar-flow section of the NLF(1)-0416 / NACA 63-4xx class, 15-16 %
    # thick, with simple flaps. Tuned so drag matches the previous fixed cd0 = 0.008 in cruise.
    "nlf_16": Airfoil("NLF 16 % (baseline)", cd_min=0.0078, cl_min_drag=0.55, k_cd=0.010, k_low_cd=0.010,
                      cl_max=2.0, cm=-0.08, structure_factor=1.00,
                      note="low drag at cruise lift; flaps for landing"),
    # Selig S1223: 12 % thick, 8.7 % camber, very high lift. Designed and tested near
    # Re 200,000 (cl_max ~2.2). No published data at Re 3-4 million: these are estimates.
    # Low-drag range sits at high lift (cl ~1.0-1.6); below cl ~0.8 the strongly
    # cambered lower surface separates and drag climbs quickly. The large nose-down moment
    # needs a stiffer (heavier) torsion box, and the thin cusped trailing edge is hard to
    # build stiff; no flaps needed.
    "s1223": Airfoil("Selig S1223", cd_min=0.0105, cl_min_drag=1.25, k_cd=0.012, k_low_cd=0.020,
                     cl_max=2.3, cm=-0.27, structure_factor=1.10,
                     note="high-lift, low-Reynolds section; estimates at this Reynolds number"),
}


def section_cd(a: Airfoil, cl: float) -> float:
    k = a.k_cd if cl >= a.cl_min_drag else a.k_low_cd
    return a.cd_min + k * (cl - a.cl_min_drag) ** 2


def trim_drag_factor(a: Airfoil) -> float:
    """Tandem wings trim the sections' nose-down moment by shifting lift between them;
    the uneven split raises induced drag a little. ~1 % per 0.1 of |cm| beyond 0.05."""
    return 1.0 + 0.10 * max(0.0, abs(a.cm) - 0.05)


@dataclass
class Wing:
    span_m: float = 16.0              # each wing (tandem: both the same span); fits inside the rotor width
    wing_loading_n_m2: float = 1000.0 # total weight / total area of both wings (design search optimum)
    airfoil: str = "nlf_16"           # key in AIRFOILS; sets profile drag, max lift, structure
    oswald_e: float = 0.75            # tandem-wing span efficiency (interference included)
    kg_per_m2: float = 10.0           # wing structure incl. flaps/controls (high aspect ratio)
    fins_kg: float = 25.0             # vertical fins / end plates
    # idea 8 (stall behaviour seen on tandem-wing VTOLs such as BlackFly): front wing mounted
    # lower and at higher incidence so it always stalls first; the nose drops and the
    # aircraft recovers by itself instead of the rear wing stalling and pitching up.
    front_incidence_deg: float = 2.0  # relative to the rear wing
    front_wing_low: bool = True


@dataclass
class QuadplaneParts:
    body_f_m2: float = 0.40           # streamlined cabin fuselage drag area
    boom_f_m2: float = 0.10           # both booms
    stopped_rotor_f_m2: float = 0.15  # 4 stacked 2-blade pairs, locked fore-aft
    download: float = 1.06            # extra hover thrust: rotor wake on wings
    transition_s: float = 120.0       # total time in transition (both ends), at ~70 % hover power
    prop_eff: float = 0.85            # pusher propeller efficiency
    n_pushers: int = 2
    pusher_oei_share: float = 0.70    # each pusher sized for 70 % of max cruise power
    prop_kg_each: float = 15.0
    structure_frac: float = 0.17      # fuselage + booms (wings counted separately)
    wiring_frac: float = 0.035
    max_speed_mps: float = 70.0       # 252 km/h
    solar_on_wings: bool = False      # requirement 8 option: cover the wings too


@dataclass
class QuadplaneDesign:
    base: Design = field(default_factory=baseline)   # mission, rotors, battery, hybrid, equipment
    wing: Wing = field(default_factory=Wing)
    parts: QuadplaneParts = field(default_factory=QuadplaneParts)


def _eta(q: QuadplaneDesign) -> float:
    return q.base.eff.motor_inverter * q.base.eff.distribution


def wing_area(q: QuadplaneDesign, weight_n: float) -> float:
    return weight_n / q.wing.wing_loading_n_m2


def stall_speed(q: QuadplaneDesign, weight_n: float, rho: float | None = None) -> float:
    rho = rho or q.base.mission.rho
    return math.sqrt(2 * weight_n / (rho * wing_area(q, weight_n) * AIRFOILS[q.wing.airfoil].cl_max))


def stall_order(q: QuadplaneDesign, lift_split_front: float = 0.5) -> str:
    """Which wing reaches its stall angle first as the aircraft slows down.
    Both wings see the same body angle; the front wing's extra incidence
    (minus the small extra load it may carry) makes it stall first."""
    margin = q.wing.front_incidence_deg - 4.0 * (lift_split_front - 0.5)
    return "front" if margin > 0 else "rear"


def cruise_drag(q: QuadplaneDesign, weight_n: float, V: float, rho: float | None = None,
                area_weight_n: float | None = None) -> float:
    """Drag (N) in wing-borne flight. `area_weight_n` fixes the wing area
    (the aircraft's design MTOW) when flying lighter than design weight."""
    rho = rho or q.base.mission.rho
    p = q.parts
    S = wing_area(q, area_weight_n or weight_n)
    qd = 0.5 * rho * V * V
    a = AIRFOILS[q.wing.airfoil]
    cl = weight_n / (qd * S)
    f = p.body_f_m2 + p.boom_f_m2 + p.stopped_rotor_f_m2 + S * section_cd(a, cl)
    induced = weight_n ** 2 / (qd * math.pi * q.wing.span_m ** 2 * q.wing.oswald_e) * trim_drag_factor(a)
    return qd * f + induced


def cruise_power_shaft(q: QuadplaneDesign, weight_n: float, V: float, rho: float | None = None,
                       area_weight_n: float | None = None) -> float:
    return cruise_drag(q, weight_n, V, rho, area_weight_n) * V / q.parts.prop_eff


def best_speeds(q: QuadplaneDesign, weight_n: float, headwind: float = 0.0,
                area_weight_n: float | None = None) -> tuple[float, float]:
    """(best-range, best-endurance) airspeeds, never below 1.3 x stall."""
    vmin = max(1.3 * stall_speed(q, area_weight_n or weight_n), headwind + 1.0)
    vmax = max(q.parts.max_speed_mps, vmin + 1.0)
    p = lambda v: cruise_power_shaft(q, weight_n, v, area_weight_n=area_weight_n)
    v_r = _golden_min(lambda v: p(v) / (v - headwind), vmin, vmax)
    v_e = _golden_min(p, max(1.3 * stall_speed(q, area_weight_n or weight_n), 1.0), vmax)
    return v_r, v_e


@dataclass
class QPResult:
    closed: bool
    mtow_kg: float
    masses: dict[str, float] = field(default_factory=dict)
    powers_kw: dict[str, float] = field(default_factory=dict)
    energy_kwh: dict[str, float] = field(default_factory=dict)
    info: dict[str, float] = field(default_factory=dict)
    note: str = ""


def size_quadplane(q: QuadplaneDesign, mtow_guess: float = 3000.0, max_mtow: float = 25000.0) -> QPResult:
    b = q.base
    m, eq, h, bat, p = b.mission, b.equip, b.hybrid, b.battery, q.parts
    eta = _eta(q)
    D = b.rotors.diameter_m
    A = math.pi * (D / 2) ** 2
    n_lift = b.rotors.n_arms * b.rotors.rotors_per_arm
    mtow = mtow_guess
    res = QPResult(False, mtow)
    for _ in range(500):
        W = mtow * G
        v_r, v_e = best_speeds(q, W, m.design_headwind_mps)
        p_hover = hover_power_shaft(b, W * p.download) / eta
        p_cruise = cruise_power_shaft(q, W, v_r) / eta
        p_endur = cruise_power_shaft(q, W, v_e) / eta
        p_cruise_max = cruise_power_shaft(q, W, p.max_speed_mps) / eta
        # lift motors: same two-failure sizing as the multicopter (0.30 W each)
        t_motor = b.motor_tmax_w * W * p.download
        p_motor_max = (b.rotors.stack_interference * math.sqrt(2) * t_motor ** 1.5
                       / math.sqrt(2 * m.rho * A) / b.rotors.figure_of_merit)
        p_motor_cont = max(p_motor_max / eq.motor_emergency_rating, 1.3 * p_hover * eta / n_lift)
        p_peak = max(1.3 * p_hover, hover_power_shaft(b, b.degraded_thrust * W * p.download) / eta * 1.15)
        # pushers: each 70 % of max cruise / climb shaft power
        p_push_each = p.pusher_oei_share * max(p_cruise_max, p_cruise * 1.4) * eta

        t_cruise_h = m.range_km * 1000 / (v_r - m.design_headwind_mps) / 3600
        e_mission = (p_hover * m.hover_time_s + 0.7 * p_hover * p.transition_s) / 3.6e6 * 1000 \
            + p_cruise * t_cruise_h
        e_reserve = p_endur * m.reserve_cruise_min / 60 + p_hover * m.reserve_hover_s / 3600

        usable_per_kg = bat.specific_energy_whkg * bat.usable_soc * bat.end_of_life_capacity / 1000
        p_gen = max(p_cruise * h.genset_margin, h.genset_fixed_kw * 1000)
        masses = {"payload": m.payload_kg}
        masses["genset"] = p_gen / 1000 / h.genset_kw_per_kg + h.engine_derate_mass_kg
        e_fuel = (e_mission + e_reserve) / 1000
        masses["fuel_and_tank"] = e_fuel * h.fuel_kg_per_kwh_e * h.tank_factor
        e_batt = (p_cruise * h.battery_only_cruise_min / 60 + p_hover * h.battery_only_hover_s / 3600) / 1000
        p_batt = max(1.1 * p_hover, p_peak - p_gen)
        if bat.n_strings > 1:
            p_batt = max(p_batt, (1.1 * p_hover - p_gen) * bat.n_strings / (bat.n_strings - 1))
        masses["battery"] = max(e_batt / usable_per_kg, p_batt / 1000 / bat.max_c_rate / (bat.specific_energy_whkg / 1000))
        masses["lift_motors"] = n_lift * p_motor_cont / 1000 / eq.motor_kw_per_kg
        masses["pushers"] = p.n_pushers * (p_push_each / 1000 / eq.motor_kw_per_kg + p.prop_kg_each)
        S = wing_area(q, W)
        masses["wings"] = S * q.wing.kg_per_m2 * AIRFOILS[q.wing.airfoil].structure_factor + q.wing.fins_kg
        masses["fuselage_booms"] = p.structure_frac * mtow
        masses["landing_gear_wheels"] = b.frac.landing_gear_wheels * mtow + eq.taxi_motors_kg
        masses["hv_wiring"] = p.wiring_frac * mtow
        masses["avionics_fcs"] = eq.avionics_fcs_kg
        masses["collision_sensors"] = eq.collision_sensors_kg
        masses["seats_interior"] = eq.seats_interior_kg
        masses["fire_suppression"] = ((n_lift + p.n_pushers) * (eq.fire_bottles_per_motor * eq.fire_bottle_kg
                                                                 + eq.fire_detect_plumbing_per_motor_kg)
                                      + eq.fire_battery_bay_kg)
        masses["parachutes"] = eq.n_parachutes * (eq.parachute_fixed_kg + eq.parachute_mtow_fraction * mtow)
        masses["flotation"] = mtow * eq.flotation_margin / 1025.0 * eq.flotation_kg_per_m3
        solar_area = eq.solar_area_m2 + (S * 0.8 if p.solar_on_wings else 0.0)
        masses["solar"] = solar_area * eq.solar_kg_per_m2 + eq.solar_mppt_kg
        new = sum(masses.values())
        if new > max_mtow or new != new:
            res.note = f"does not close (MTOW > {max_mtow:.0f} kg)"
            res.mtow_kg, res.masses = new, masses
            return res
        if abs(new - mtow) < 1e-5 * mtow:
            mtow = new
            break
        mtow = 0.5 * (mtow + new)
    else:
        res.note = "did not converge"
        return res

    W = mtow * G
    S = wing_area(q, W)
    batt_kwh = masses["battery"] * bat.specific_energy_whkg / 1000
    span = q.wing.span_m
    hub_y = D / 2 + b.rotors.cabin_half_width_m + b.rotors.tip_clearance_m
    hub_x = (D + b.rotors.tip_clearance_m) / 2
    solar_kw = solar_area * eq.solar_efficiency * 0.85
    res.closed, res.mtow_kg, res.masses = True, mtow, masses
    res.powers_kw = {"hover": p_hover / 1000, "cruise": p_cruise / 1000, "best_endurance": p_endur / 1000,
                     "peak_failure": p_peak / 1000, "lift_motor_emergency_each": p_motor_max / 1000,
                     "pusher_each": p_push_each / 1000, "genset_rated": p_gen / 1000,
                     "battery_peak": batt_kwh * bat.max_c_rate, "battery_continuous": batt_kwh * bat.continuous_c_rate,
                     "solar_peak": solar_kw}
    res.energy_kwh = {"mission": e_mission / 1000, "reserve": e_reserve / 1000, "battery_nominal": batt_kwh}
    res.info = {
        "cruise_speed_mps": v_r, "best_endurance_speed_mps": v_e,
        "stall_speed_mps": stall_speed(q, W),
        "lift_to_drag": W / cruise_drag(q, W, v_r),
        "effective_ld": W * v_r / (p_cruise * eta),
        "wing_area_m2": S, "wing_chord_m": S / 2 / span, "wing_aspect_ratio": span ** 2 / (S / 2),
        "length_m": 2 * hub_x + D, "width_m": max(span, 2 * hub_y + D),
        "hub_x_m": hub_x, "hub_y_m": hub_y,
        "fuel_usable_kg": masses["fuel_and_tank"] / h.tank_factor,
        "battery_usable_kwh": batt_kwh * bat.usable_soc * bat.end_of_life_capacity,
        "flight_time_h": t_cruise_h + (m.hover_time_s + p.transition_s) / 3600,
        "engine_load_cruise": p_cruise / p_gen,
        "glide_ratio": W / cruise_drag(q, W, v_e),
        "lift_motor_hours_share": (m.hover_time_s + p.transition_s) / 3600 / (t_cruise_h + (m.hover_time_s + p.transition_s) / 3600),
    }
    return res


def qp_range_km(q: QuadplaneDesign, r: QPResult, payload_kg: float, fuel_kg: float, headwind: float = 0.0) -> float:
    """Wing-borne range at best-range speed, weight falling as fuel burns."""
    b = q.base
    eta = _eta(q)
    bsfc = b.hybrid.fuel_kg_per_kwh_e
    W_design = r.mtow_kg * G
    empty = r.mtow_kg - b.mission.payload_kg - r.info["fuel_usable_kg"]
    reserve = (r.powers_kw["best_endurance"] * b.mission.reserve_cruise_min / 60
               + r.powers_kw["hover"] * b.mission.reserve_hover_s / 3600) * bsfc
    mass0 = empty + payload_kg + fuel_kg
    fuel = fuel_kg - (hover_power_shaft(b, mass0 * G * q.parts.download) / eta / 1000
                      * (b.mission.hover_time_s + 0.7 * q.parts.transition_s) / 3600 * bsfc)
    dist, step = 0.0, 5000.0
    while fuel > reserve:
        W = (empty + payload_kg + fuel) * G
        v, _ = best_speeds(q, W, headwind, area_weight_n=W_design)
        pw = cruise_power_shaft(q, W, v, area_weight_n=W_design) / eta / 1000
        burn = pw * step / (v - headwind) / 3600 * bsfc
        if burn > fuel - reserve:
            dist += step * (fuel - reserve) / burn
            break
        fuel -= burn
        dist += step
    return dist / 1000


def default_quadplane(**rotor_overrides) -> QuadplaneDesign:
    b = baseline()
    if rotor_overrides:
        b = replace(b, rotors=replace(b.rotors, **rotor_overrides))
    return QuadplaneDesign(base=b)
