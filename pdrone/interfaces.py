"""Swappable propulsion units and flight-control computers (requirement 10).

Hardware swap = a new unit meets the mechanical/electrical ICD in
docs/07_interfaces_icd.md. Software swap = a new class implements the
abstract interface below. `check_propulsion` refuses a unit that cannot
meet the thrust the failure analysis demands, so a swap can't silently
remove the two-motor-failure capability.
"""
from __future__ import annotations

import statistics
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


# ------------------------------------------------------------ propulsion

@dataclass(frozen=True)
class PropulsionSpec:
    model: str
    icd_version: str                  # must match airframe ICD major version
    max_thrust_n: float               # continuous
    emergency_thrust_n: float         # short-time rating (after failures)
    max_power_kw: float
    mass_kg: float
    torque_to_thrust_m: float
    response_time_s: float            # 10-90 % thrust step (collective pitch or RPM)
    bus_voltage_v: tuple[float, float] = (600.0, 900.0)
    can_protocol: str = "DroneCAN-1.0"


@dataclass
class PropulsionTelemetry:
    thrust_n: float = 0.0
    rpm: float = 0.0
    current_a: float = 0.0
    winding_temp_c: float = 25.0
    inverter_temp_c: float = 25.0
    vibration_g: float = 0.0
    healthy: bool = True
    faults: list[str] = field(default_factory=list)


class PropulsionUnit(ABC):
    """One motor + inverter + rotor ("engine")."""

    spec: PropulsionSpec

    @abstractmethod
    def command_thrust(self, thrust_n: float) -> None: ...

    @abstractmethod
    def telemetry(self) -> PropulsionTelemetry: ...

    @abstractmethod
    def isolate(self) -> None:
        """Remove power (inverter off, contactor open) and brake rotor."""


class SimulatedPropulsionUnit(PropulsionUnit):
    """Reference implementation for SIL testing."""

    def __init__(self, spec: PropulsionSpec):
        self.spec = spec
        self._t = PropulsionTelemetry()
        self._failed = False

    def command_thrust(self, thrust_n: float) -> None:
        if self._failed:
            self._t.thrust_n = 0.0
            return
        self._t.thrust_n = max(0.0, min(thrust_n, self.spec.emergency_thrust_n))

    def telemetry(self) -> PropulsionTelemetry:
        return self._t

    def isolate(self) -> None:
        self._failed = True
        self._t.thrust_n = 0.0
        self._t.healthy = False

    def inject_failure(self, fault: str = "inverter") -> None:
        self.isolate()
        self._t.faults.append(fault)


@dataclass
class AirframeRequirement:
    icd_major: str
    required_emergency_thrust_n: float     # from allocation analysis x MTOW
    required_continuous_thrust_n: float
    max_response_time_s: float = 0.15      # gust rejection / handling qualities
    bus_voltage_v: tuple[float, float] = (600.0, 900.0)


def check_propulsion(spec: PropulsionSpec, req: AirframeRequirement) -> list[str]:
    """Empty list = compatible. Otherwise human-readable reasons."""
    problems = []
    if spec.icd_version.split(".")[0] != req.icd_major:
        problems.append(f"ICD {spec.icd_version} incompatible with airframe ICD {req.icd_major}.x")
    if spec.emergency_thrust_n < req.required_emergency_thrust_n:
        problems.append(f"emergency thrust {spec.emergency_thrust_n:.0f} N < required "
                        f"{req.required_emergency_thrust_n:.0f} N (two-failure capability lost)")
    if spec.max_thrust_n < req.required_continuous_thrust_n:
        problems.append(f"continuous thrust {spec.max_thrust_n:.0f} N < required "
                        f"{req.required_continuous_thrust_n:.0f} N")
    if spec.response_time_s > req.max_response_time_s:
        problems.append(f"response {spec.response_time_s:.2f} s slower than {req.max_response_time_s:.2f} s")
    lo, hi = req.bus_voltage_v
    if spec.bus_voltage_v[0] > lo or spec.bus_voltage_v[1] < hi:
        problems.append("bus voltage range does not cover airframe HV bus")
    return problems


class PropulsionRegistry:
    """Maps the 8 positions (A1U..A4L) to installed units."""

    def __init__(self, req: AirframeRequirement, positions: list[str]):
        self.req = req
        self.units: dict[str, PropulsionUnit] = {}
        self.positions = positions

    def install(self, position: str, unit: PropulsionUnit) -> None:
        if position not in self.positions:
            raise ValueError(f"unknown position {position}")
        problems = check_propulsion(unit.spec, self.req)
        if problems:
            raise ValueError(f"{unit.spec.model} rejected at {position}: " + "; ".join(problems))
        self.units[position] = unit

    def failed_positions(self) -> set[str]:
        return {p for p in self.positions if p not in self.units or not self.units[p].telemetry().healthy}


# ------------------------------------------------------ battery modules (idea 5)

@dataclass(frozen=True)
class BatteryModuleSpec:
    model: str
    icd_version: str
    energy_kwh: float
    mass_kg: float
    peak_power_kw: float              # short-time (< 60 s)
    voltage_range_v: tuple[float, float]
    has_internal_fire_barrier: bool = True
    has_vent_port: bool = True        # thermal-runaway gases ducted overboard
    swap_minutes: float = 10.0


@dataclass
class ModuleRequirement:
    icd_major: str
    min_energy_kwh: float
    min_peak_power_kw: float
    max_mass_kg: float = 50.0         # two-person handling
    bus_voltage_v: tuple[float, float] = (600.0, 900.0)
    max_swap_minutes: float = 15.0


def check_battery_module(spec: BatteryModuleSpec, req: ModuleRequirement) -> list[str]:
    """Empty list = the module may be installed in any of the 8 bays."""
    problems = []
    if spec.icd_version.split(".")[0] != req.icd_major:
        problems.append(f"ICD {spec.icd_version} incompatible with airframe ICD {req.icd_major}.x")
    if spec.energy_kwh < req.min_energy_kwh:
        problems.append(f"energy {spec.energy_kwh:.1f} kWh < {req.min_energy_kwh:.1f} kWh")
    if spec.peak_power_kw < req.min_peak_power_kw:
        problems.append(f"peak power {spec.peak_power_kw:.0f} kW < {req.min_peak_power_kw:.0f} kW")
    if spec.mass_kg > req.max_mass_kg:
        problems.append(f"mass {spec.mass_kg:.0f} kg > {req.max_mass_kg:.0f} kg two-person limit")
    lo, hi = req.bus_voltage_v
    if spec.voltage_range_v[0] > lo or spec.voltage_range_v[1] < hi:
        problems.append("voltage range does not cover airframe HV bus")
    if not (spec.has_internal_fire_barrier and spec.has_vent_port):
        problems.append("module lacks thermal-runaway barrier or overboard vent")
    if spec.swap_minutes > req.max_swap_minutes:
        problems.append(f"swap time {spec.swap_minutes:.0f} min > {req.max_swap_minutes:.0f} min")
    return problems


# ------------------------------------------------------ flight control

@dataclass
class FccOutput:
    thrust_cmd_n: dict[str, float]
    healthy: bool = True


class FlightControlComputer(ABC):
    """A swappable control law. Three independent instances (ideally
    dissimilar hardware/software) run in parallel; the voter picks."""

    name: str = "fcc"

    @abstractmethod
    def step(self, state: dict, pilot: dict, failed: set[str]) -> FccOutput: ...


def vote(outputs: list[FccOutput], tolerance_n: float = 500.0) -> tuple[dict[str, float], list[int]]:
    """Mid-value select per channel across healthy FCCs. Returns the voted
    commands and the indices of FCCs that disagree beyond tolerance (to be
    flagged and, if persistent, taken offline)."""
    healthy = [(i, o) for i, o in enumerate(outputs) if o.healthy]
    if not healthy:
        raise RuntimeError("no healthy flight control computer")
    channels = healthy[0][1].thrust_cmd_n.keys()
    voted = {c: statistics.median(o.thrust_cmd_n[c] for _, o in healthy) for c in channels}
    outliers = sorted({i for i, o in healthy for c in channels
                       if abs(o.thrust_cmd_n[c] - voted[c]) > tolerance_n})
    return voted, outliers
