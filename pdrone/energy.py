"""Energy management: battery state and fuel, reserves, diversion decisions.

Batteries don't get lighter as they discharge, so a battery aircraft
flies its reserve at the same weight as takeoff. The hybrid baseline
burns fuel and gets lighter, but its battery-only emergency reserve
(genset failure) is planned at full battery mass.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class BatteryState:
    nominal_kwh: float
    soc: float                 # 0..1, from BMS (coulomb counting + model fusion)
    soh: float = 1.0           # capacity fraction vs new
    min_soc: float = 0.10      # never plan below this (cell protection)
    temp_c: float = 25.0

    @property
    def usable_kwh(self) -> float:
        derate = 1.0 if self.temp_c >= 10 else max(0.6, 1 - 0.02 * (10 - self.temp_c))
        return max(0.0, (self.soc - self.min_soc)) * self.nominal_kwh * self.soh * derate


@dataclass
class EnergyModel:
    cruise_kw: float           # electrical, at cruise speed
    cruise_speed_mps: float
    hover_kw: float
    endurance_kw: float        # at best-endurance speed
    reserve_min: float = 20.0
    landing_hover_s: float = 120.0

    def leg_kwh(self, distance_m: float, headwind_mps: float = 0.0) -> float:
        gs = self.cruise_speed_mps - headwind_mps
        if gs <= 1.0:
            return math.inf
        return self.cruise_kw * distance_m / gs / 3600 + self.hover_kw * self.landing_hover_s / 3600

    @property
    def reserve_kwh(self) -> float:
        return self.endurance_kw * self.reserve_min / 60


@dataclass
class Site:
    name: str
    distance_m: float
    suitable: bool = True       # surface, size, obstacles OK for this aircraft


@dataclass
class EnergyAdvice:
    status: str                 # "OK", "DIVERT", "LAND_NOW"
    available_kwh: float
    to_destination_kwh: float
    target: str | None
    messages: list[str]


def assess(available_kwh: float, model: EnergyModel, destination: Site,
           alternates: list[Site], headwind_mps: float = 0.0) -> EnergyAdvice:
    """Decide whether the destination is still reachable with full reserve.
    `available_kwh` = battery usable (+ fuel energy for hybrids)."""
    need_dest = model.leg_kwh(destination.distance_m, headwind_mps) + model.reserve_kwh
    msgs = []
    if available_kwh >= need_dest:
        return EnergyAdvice("OK", available_kwh, need_dest, destination.name, msgs)
    msgs.append(f"ENERGY: destination needs {need_dest:.0f} kWh incl. reserve, "
                f"{available_kwh:.0f} available")
    reachable = sorted((a for a in alternates if a.suitable
                        and available_kwh >= model.leg_kwh(a.distance_m, headwind_mps) + model.reserve_kwh),
                       key=lambda a: a.distance_m)
    if reachable:
        msgs.append(f"DIVERT to {reachable[0].name}")
        return EnergyAdvice("DIVERT", available_kwh, need_dest, reachable[0].name, msgs)
    # Nothing reachable with reserve: use the reserve for the nearest suitable site.
    near = sorted((a for a in alternates if a.suitable), key=lambda a: a.distance_m)
    target = near[0].name if near and available_kwh >= model.leg_kwh(near[0].distance_m, headwind_mps) else None
    msgs.append("LAND NOW: reserve in use" + (f", nearest site {target}" if target else ", no site reachable"))
    return EnergyAdvice("LAND_NOW", available_kwh, need_dest, target, msgs)
