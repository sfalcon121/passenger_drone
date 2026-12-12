"""Wind-aware flight planning: using the wind as a performance resource.

What works (and is implemented here):
  - Altitude selection: winds change with height (wind shear). Cruising in
    the layer with the weakest headwind / strongest tailwind cuts energy
    per ground kilometre. Climb cost is included.
  - Rising air (ridge lift, thermals, wave): an updraft of w m/s supplies
    W*w of power the rotors no longer have to (≈28 % of cruise power for
    2 m/s at MTOW). Routes along known lift save energy.

What does not work (documented in docs/13_wind_energy.md):
  - Harvesting the relative airflow in flight: any turbine adds more drag
    power than it recovers (no free energy from your own motion).
  - Regenerative descent: surplus only appears in descents steeper than
    ~8 m/s, and a 450 m descent holds ~4 kWh in total.
  - Charging from wind on the ground with the main rotors: their disks are
    horizontal, so wind blows across them, not through them.

AUTO mode uses `plan_cruise_altitude` with the winds-aloft forecast; the
pilot sees the same table as an advisory in MANUAL.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

from .config import G, Design
from .performance import isa_density
from .sizing import SizingResult, best_speeds, forward_power_shaft


@dataclass
class WindLayer:
    alt_m: float
    headwind_mps: float          # + against the aircraft, - tailwind
    updraft_mps: float = 0.0     # mean vertical air motion along the leg in this layer
    updraft_fraction: float = 0.0  # share of the leg flown in that rising air


@dataclass
class LayerPlan:
    alt_m: float
    headwind_mps: float
    airspeed_mps: float
    groundspeed_mps: float
    cruise_kw: float
    climb_kwh: float
    total_kwh: float
    minutes: float
    updraft_mps: float = 0.0
    updraft_fraction: float = 0.0


def _eta(d: Design) -> float:
    return d.eff.motor_inverter * d.eff.distribution


def leg_energy(d: Design, mass_kg: float, distance_m: float, layer: WindLayer,
               from_alt_m: float = 0.0) -> LayerPlan:
    """Electrical energy to fly one leg in `layer`, climbing from `from_alt_m`.
    Rising air credit: power reduced by W*w over the fraction of the leg in lift
    (never below 30 % of level power: the rotors must keep control)."""
    eta = _eta(d)
    W = mass_kg * G
    if layer.headwind_mps >= d.mission.max_speed_mps - 1.0:
        inf = float("inf")
        return LayerPlan(layer.alt_m, layer.headwind_mps, d.mission.max_speed_mps, 0.0, inf, inf, inf, inf,
                         layer.updraft_mps, layer.updraft_fraction)
    dl = replace(d, mission=replace(d.mission, rho=isa_density(layer.alt_m)))
    v, _ = best_speeds(dl, W, d.mission.max_speed_mps, layer.headwind_mps)
    p_level = forward_power_shaft(dl, W, v)
    p_lift = max(0.3 * p_level, p_level - W * layer.updraft_mps)
    p = (1 - layer.updraft_fraction) * p_level + layer.updraft_fraction * p_lift
    gs = v - layer.headwind_mps
    t = distance_m / gs
    dh = max(0.0, layer.alt_m - from_alt_m)
    climb_kwh = W * dh / 0.8 / eta / 3.6e6 * 0.5   # ~half of climb energy is returned in the descent as lower power
    cruise_kwh = p / eta * t / 3.6e6
    return LayerPlan(layer.alt_m, layer.headwind_mps, v, gs, p / eta / 1000, climb_kwh,
                     cruise_kwh + climb_kwh, t / 60, layer.updraft_mps, layer.updraft_fraction)


def plan_cruise_altitude(d: Design, r: SizingResult, layers: list[WindLayer], distance_m: float,
                         mass_kg: float | None = None, max_alt_m: float = 3000.0) -> tuple[LayerPlan, list[LayerPlan]]:
    """Evaluate every forecast layer; return (best, all) by total energy."""
    mass = mass_kg or r.mtow_kg
    plans = [leg_energy(d, mass, distance_m, L) for L in layers if L.alt_m <= max_alt_m]
    plans = [p for p in plans if p.groundspeed_mps > 1.0]
    best = min(plans, key=lambda p: p.total_kwh)
    return best, plans


# Example forecast used in the report and docs (illustrative, not real data):
# a typical sheared profile with a stronger headwind low down and a tailwind
# above a frontal layer, plus ridge lift along part of the route at 450 m.
EXAMPLE_LAYERS = [
    WindLayer(150, 18 * 0.5144),
    WindLayer(450, 25 * 0.5144),
    WindLayer(450, 25 * 0.5144, updraft_mps=1.5, updraft_fraction=0.25),
    WindLayer(900, 12 * 0.5144),
    WindLayer(1500, -8 * 0.5144),
]
