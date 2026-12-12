"""Rough build-cost estimate (USD, 2026) for one flying prototype.

ORDER-OF-MAGNITUDE ONLY. Ranges are engineering judgement for one-off,
non-certified aerospace-grade hardware bought or fabricated in small
quantity. They are not quotes. Engineering, testing and certification are
reported separately (`NON_RECURRING`) because they dwarf the hardware.

Every component cost scales from the sized aircraft (kg, kW, kWh, count),
so the estimate follows the design when it changes.
"""
from __future__ import annotations

from dataclasses import dataclass

from .config import Design
from .sizing import SizingResult

# (low, high) unit rates
RATES = {
    "structure_per_kg": (800.0, 2000.0),        # one-off composite incl. tooling and layup labor
    "wing_per_kg": (900.0, 2200.0),             # high-aspect-ratio composite wing
    "lift_motor_per_kw": (120.0, 300.0),        # axial-flux motor + SiC inverter, continuous kW (~20 % over radial)
    "pusher_unit": (30_000.0, 60_000.0),        # motor, inverter, propeller
    "rotor_set": (40_000.0, 100_000.0),         # one 7 m rotor: hub, 3 blades, pitch actuator
    "rotor_lock": (5_000.0, 12_000.0),          # quadplane stop-and-lock per pod
    "turbine_gen_per_kw": (800.0, 1600.0),      # turboshaft + generators + rectifiers (new)
    "piston_gen_per_kw": (250.0, 500.0),        # marine V8 + generator + rectifier + cooling
    "battery_per_kwh": (700.0, 1500.0),         # aviation-grade modules with barriers and BMS
    "hv_distribution": (60_000.0, 150_000.0),   # buses, contactors, cabling, isolation monitoring
    "avionics_fcs": (150_000.0, 350_000.0),     # triplex FCC, displays, radios, ADS-B, transponder
    "collision_sensors": (60_000.0, 150_000.0), # cameras, radars, lidars, compute
    "parachute_each": (60_000.0, 150_000.0),    # large ballistic system, rocket extraction
    "float_gear_per_kg": (300.0, 700.0),        # amphibious floats with retractable wheels
    "wheel_gear_per_kg": (150.0, 400.0),
    "taxi_motors": (10_000.0, 25_000.0),
    "fire_per_motor": (3_500.0, 7_000.0),       # 2 bottles, detectors, plumbing per nacelle
    "fire_battery_bay": (10_000.0, 25_000.0),
    "seats_interior": (40_000.0, 100_000.0),    # 4 crash-rated seats, restraints, interior
    "solar": (10_000.0, 25_000.0),
    "fuel_system": (40_000.0, 100_000.0),       # crash-resistant tanks, lines, valves
    "integration_frac": (0.20, 0.40),           # assembly, wiring, ground-test labor on hardware
}

# Engineering, ground and flight test to fly ONE prototype (not certification).
NON_RECURRING = {
    "prototype_engineering_and_test": (8e6, 25e6),
    "type_certification_program": (300e6, 1000e6),   # order of magnitude seen in public eVTOL programs
}


@dataclass
class CostEstimate:
    items: dict[str, tuple[float, float]]
    low: float
    high: float


def _r(key: str, qty: float = 1.0) -> tuple[float, float]:
    lo, hi = RATES[key]
    return lo * qty, hi * qty


def _finish(items: dict[str, tuple[float, float]]) -> CostEstimate:
    lo = sum(v[0] for v in items.values())
    hi = sum(v[1] for v in items.values())
    f_lo, f_hi = RATES["integration_frac"]
    items["assembly_and_integration"] = (lo * f_lo, hi * f_hi)
    return CostEstimate(items, lo * (1 + f_lo), hi * (1 + f_hi))


def _common(d: Design, n_motors: int, gear_kg: float, amphibious: bool) -> dict[str, tuple[float, float]]:
    eq = d.equip
    items = {
        "rotor_sets": _r("rotor_set", d.rotors.n_arms * d.rotors.rotors_per_arm),
        "hv_distribution": _r("hv_distribution"),
        "avionics_fcs": _r("avionics_fcs"),
        "collision_sensors": _r("collision_sensors"),
        "parachutes": _r("parachute_each", eq.n_parachutes),
        "landing_gear": _r("float_gear_per_kg" if amphibious else "wheel_gear_per_kg", gear_kg),
        "taxi_motors": _r("taxi_motors"),
        "fire_suppression": tuple(a + b for a, b in zip(_r("fire_per_motor", n_motors), _r("fire_battery_bay"))),
        "seats_interior": _r("seats_interior"),
        "solar": _r("solar"),
        "fuel_system": _r("fuel_system"),
    }
    return items


def multicopter_cost(d: Design, r: SizingResult) -> CostEstimate:
    n_lift = d.rotors.n_arms * d.rotors.rotors_per_arm
    amph = d.frac.gear_type == "amphibious_floats"
    items = _common(d, n_lift, r.masses["landing_gear_wheels"] - d.equip.taxi_motors_kg, amph)
    items["structure"] = _r("structure_per_kg", r.masses["structure"])
    items["lift_motors_inverters"] = _r("lift_motor_per_kw", n_lift * r.powers_kw["motor_continuous_each"])
    gen_key = "piston_gen_per_kw" if "v8" in d.hybrid.genset_type else "turbine_gen_per_kw"
    items["generator"] = _r(gen_key, r.powers_kw["genset_rated"])
    items["battery"] = _r("battery_per_kwh", r.energy_kwh["battery_nominal"])
    return _finish(items)


def quadplane_cost(q, r) -> CostEstimate:
    d = q.base
    n_lift = d.rotors.n_arms * d.rotors.rotors_per_arm
    items = _common(d, n_lift + q.parts.n_pushers, r.masses["landing_gear_wheels"] - d.equip.taxi_motors_kg, False)
    items["structure"] = _r("structure_per_kg", r.masses["fuselage_booms"])
    items["wings"] = _r("wing_per_kg", r.masses["wings"])
    items["lift_motors_inverters"] = _r("lift_motor_per_kw", n_lift * r.powers_kw["lift_motor_emergency_each"] / d.equip.motor_emergency_rating)
    items["pushers"] = _r("pusher_unit", q.parts.n_pushers)
    items["rotor_locks"] = _r("rotor_lock", d.rotors.n_arms)
    gen_key = "piston_gen_per_kw" if "v8" in d.hybrid.genset_type else "turbine_gen_per_kw"
    items["generator"] = _r(gen_key, r.powers_kw["genset_rated"])
    items["battery"] = _r("battery_per_kwh", r.energy_kwh["battery_nominal"])
    return _finish(items)
