"""Series-hybrid power management and mission simulation.

Architecture (series hybrid): turbogenerator -> HV DC bus <- battery.
Motors only see the DC bus, so the genset can run at its best operating
point while the battery covers peaks (hover, climb, failures) and is
recharged in cruise.

Power-management policies
  "safety": genset running from before takeoff to after landing. Two
            independent sources at every moment of flight.
  "quiet_arrival": genset off below `quiet_alt_m` near the destination
            (electric-only approach and landing: lower noise, no exhaust at
            the pad). Battery is full after cruise, so this is affordable.
  "quiet":  electric-only departure AND arrival. The simulation shows the
            departure leaves the battery too low to cover a genset failure
            early in cruise (genset has little surplus to recharge).
  Every policy is checked against the generator-failure rule each step.

Generator-failure rule (single-failure tolerance): at every instant the
battery's remaining energy must cover flying to the nearest suitable
landing site plus a 2-minute hover landing. Nearest-site distance is the
smaller of: distance back to origin, distance to destination, and half the
spacing of en-route emergency sites.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .config import G, Design
from .sizing import SizingResult, forward_power_shaft, hover_power_shaft


@dataclass
class Policy:
    name: str = "safety"
    quiet_departure: bool = False
    quiet_arrival: bool = False
    quiet_alt_m: float = 300.0
    target_soc: float = 0.95            # of usable window, held in cruise
    cruise_alt_m: float = 450.0
    climb_rate_mps: float = 2.5
    climb_speed_mps: float = 25.0       # forward speed in climb/descent (stays out of vortex ring state)
    hover_takeoff_s: float = 60.0
    hover_landing_s: float = 60.0
    taxi_s: float = 120.0
    taxi_kw: float = 15.0
    enroute_site_spacing_km: float = 30.0
    charge_eff: float = 0.95


POLICIES = {
    "safety": Policy("safety"),
    "quiet_arrival": Policy("quiet_arrival", quiet_arrival=True),
    "quiet": Policy("quiet", quiet_departure=True, quiet_arrival=True),
}


@dataclass
class Sample:
    t_min: float
    phase: str
    dist_km: float
    alt_m: float
    demand_kw: float
    genset_kw: float
    battery_kw: float          # + discharge, - charge
    battery_frac: float        # of usable window
    fuel_kg: float
    mass_kg: float
    genset_out_margin_kwh: float


@dataclass
class MissionResult:
    policy: str
    samples: list[Sample] = field(default_factory=list)
    fuel_used_kg: float = 0.0
    fuel_left_kg: float = 0.0
    fuel_reserve_kg: float = 0.0
    min_genset_out_margin_kwh: float = 1e9
    min_margin_phase: str = ""
    max_battery_kw: float = 0.0
    battery_peak_limit_kw: float = 0.0
    duration_min: float = 0.0
    electric_only_min: float = 0.0
    ok: bool = True
    issues: list[str] = field(default_factory=list)


def simulate(d: Design, r: SizingResult, policy: Policy = Policy(), dt: float = 5.0) -> MissionResult:
    m, h = d.mission, d.hybrid
    eta = d.eff.motor_inverter * d.eff.distribution
    gen_rated = r.powers_kw["genset_rated"]
    usable = r.info["battery_usable_kwh"]
    peak_kw = r.powers_kw["battery_peak"]
    bsfc = h.fuel_kg_per_kwh_e
    fuel0 = r.info["fuel_usable_kg"]
    v_cruise = r.info["cruise_speed_mps"]
    range_m = m.range_km * 1000

    res = MissionResult(policy.name, battery_peak_limit_kw=peak_kw)
    mass0 = r.mtow_kg
    batt = usable
    fuel = fuel0
    t = 0.0
    dist = 0.0
    alt = 0.0
    climb_time = (policy.cruise_alt_m - 15) / policy.climb_rate_mps
    climb_dist = climb_time * policy.climb_speed_mps
    descent_dist = climb_dist

    # reserve fuel: 20 min at best endurance + 2 min hover, at landing weight (approx. MTOW)
    W0 = mass0 * G
    res.fuel_reserve_kg = (r.powers_kw["best_endurance"] * m.reserve_cruise_min / 60
                           + r.powers_kw["hover"] * m.reserve_hover_s / 3600) * bsfc

    phases = [("taxi_out", policy.taxi_s), ("takeoff_hover", policy.hover_takeoff_s),
              ("climb", climb_time), ("cruise", None), ("descent", climb_time),
              ("landing_hover", policy.hover_landing_s), ("taxi_in", policy.taxi_s)]
    last_logged = -1e9
    for phase, duration in phases:
        tp = 0.0
        while True:
            if duration is not None and tp >= duration:
                break
            if phase == "cruise" and dist >= range_m - descent_dist:
                break
            mass = mass0 - (fuel0 - fuel)
            W = mass * G
            # ---- demand and kinematics
            if phase.startswith("taxi"):
                demand, v, vz = policy.taxi_kw, 0.0, 0.0
                airborne = False
            elif phase.endswith("hover"):
                demand = hover_power_shaft(d, W) / eta / 1000
                v, vz = 0.0, 0.0
                airborne = True
                alt = 15.0
            elif phase == "climb":
                v, vz = policy.climb_speed_mps, policy.climb_rate_mps
                demand = (forward_power_shaft(d, W, v) + W * vz / 0.8) / eta / 1000
                airborne = True
            elif phase == "descent":
                v, vz = policy.climb_speed_mps, -policy.climb_rate_mps
                p = forward_power_shaft(d, W, v)
                demand = max(0.6 * p, p + W * vz * 0.5) / eta / 1000
                airborne = True
            else:
                v, vz = v_cruise, 0.0
                demand = forward_power_shaft(d, W, v) / eta / 1000
                airborne = True
            # ---- genset scheduling
            near_pad = ((policy.quiet_departure and dist < 3000)
                        or (policy.quiet_arrival and dist > range_m - 3000))
            if near_pad and (alt < policy.quiet_alt_m or not airborne):
                gen_on = False
            else:
                gen_on = airborne or phase == "taxi_out"
            if gen_on:
                want = demand
                if batt < policy.target_soc * usable:
                    want += h.charge_power_frac * gen_rated
                gen = min(gen_rated, want)
                fuel -= bsfc * max(gen, h.idle_fuel_frac * gen_rated) * dt / 3600
            else:
                gen = 0.0
            batt_kw = demand - gen
            if batt_kw < 0:
                batt = min(usable, batt - batt_kw * policy.charge_eff * dt / 3600)
            else:
                batt -= batt_kw * dt / 3600
            res.max_battery_kw = max(res.max_battery_kw, batt_kw)
            if not gen_on and airborne:
                res.electric_only_min += dt / 60
            # ---- generator-failure margin
            if airborne:
                d_site = min(dist, max(range_m - dist, 0.0), policy.enroute_site_spacing_km * 500)
                need = (forward_power_shaft(d, W, v_cruise) / eta / 1000) * d_site / v_cruise / 3600 \
                    + hover_power_shaft(d, W) / eta / 1000 * 120 / 3600
                margin = batt - need
                if margin < res.min_genset_out_margin_kwh:
                    res.min_genset_out_margin_kwh, res.min_margin_phase = margin, phase
            else:
                margin = batt
            # ---- integrate
            dist += v * dt
            alt = max(0.0, alt + vz * dt) if phase in ("climb", "descent") else alt
            if phase == "climb":
                alt = min(alt, policy.cruise_alt_m)
            if phase.startswith("taxi"):
                alt = 0.0
            t += dt
            tp += dt
            if t - last_logged >= 60 or tp <= dt:
                res.samples.append(Sample(t / 60, phase, dist / 1000, alt, demand, gen, batt_kw,
                                          batt / usable, fuel, mass, margin))
                last_logged = t
    res.fuel_used_kg = fuel0 - fuel
    res.fuel_left_kg = fuel
    res.duration_min = t / 60
    if batt < 0:
        res.ok = False
        res.issues.append("battery exhausted")
    if res.min_genset_out_margin_kwh < 0:
        res.ok = False
        res.issues.append(f"generator failure not survivable during {res.min_margin_phase} "
                          f"(short by {-res.min_genset_out_margin_kwh:.1f} kWh)")
    if res.max_battery_kw > peak_kw:
        res.ok = False
        res.issues.append(f"battery peak {res.max_battery_kw:.0f} kW exceeds {peak_kw:.0f} kW")
    if fuel < res.fuel_reserve_kg * 0.999:
        res.ok = False
        res.issues.append(f"landed with {fuel:.0f} kg fuel, below {res.fuel_reserve_kg:.0f} kg reserve")
    return res
