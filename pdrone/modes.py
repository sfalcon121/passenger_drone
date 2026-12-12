"""Flight-mode manager (requirement 9).

AUTO       Flies the loaded plan from takeoff to landing. Any pilot stick
           input beyond the deadband interrupts it and hands over to MANUAL.
MANUAL     Pilot flies; envelope protection (pdrone.envelope) and collision
           avoidance (pdrone.collision) stay active as safeguards.
FREESTYLE  Pilot flies with envelope protection and automatic avoidance
           OFF (avoidance still warns). Two things can never be switched
           off because the aircraft cannot fly without them:
             - inner-loop rate stabilisation (a multicopter is unflyable
               by hand without it),
             - motor-failure reconfiguration (control allocation).
           Freestyle is gated: it must be enabled in the aircraft
           configuration AND confirmed by the pilot. Default: disabled.
           A certification authority is unlikely to accept it with
           passengers aboard; see docs/06_flight_modes.md.
EMERGENCY_LAND  Automatic landing at the nearest suitable site after a
           survivable failure (entered from AUTO, or on pilot request).
PARACHUTE  Terminal: rotors braked, canopies deployed.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class FlightMode(Enum):
    STANDBY = "standby"
    AUTO = "auto"
    MANUAL = "manual"
    FREESTYLE = "freestyle"
    EMERGENCY_LAND = "emergency_land"
    PARACHUTE = "parachute"


@dataclass
class PilotInput:
    roll: float = 0.0       # -1..1
    pitch: float = 0.0      # -1..1
    yaw: float = 0.0        # -1..1
    climb: float = 0.0      # -1..1 (centre-sprung collective/climb stick)
    mode_request: FlightMode | None = None
    freestyle_confirm: bool = False
    parachute_handle: bool = False


@dataclass
class Health:
    airborne: bool = False
    flight_plan_loaded: bool = False
    nav_ok: bool = True
    propulsion_degraded: bool = False    # failures present but allocation still feasible
    propulsion_lost: bool = False        # allocation infeasible: not controllable
    loss_of_control: bool = False        # attitude/rate outside recoverable bounds
    altitude_agl_m: float = 0.0


@dataclass
class ModeConfig:
    takeover_deadband: float = 0.15
    freestyle_enabled: bool = False      # aircraft-configuration gate
    freestyle_revert_on_failure: bool = True
    auto_parachute: bool = True          # auto-deploy on loss of control/propulsion


@dataclass
class ModeManager:
    config: ModeConfig = field(default_factory=ModeConfig)
    mode: FlightMode = FlightMode.STANDBY
    events: list[str] = field(default_factory=list)

    def _set(self, mode: FlightMode, why: str) -> None:
        if mode != self.mode:
            self.events.append(f"{self.mode.value}->{mode.value}: {why}")
            self.mode = mode

    def _stick_active(self, p: PilotInput) -> bool:
        db = self.config.takeover_deadband
        return any(abs(v) > db for v in (p.roll, p.pitch, p.yaw, p.climb))

    def update(self, p: PilotInput, h: Health) -> FlightMode:
        if self.mode is FlightMode.PARACHUTE:
            return self.mode
        # 1. Parachute: pilot handle always works, in every mode.
        if p.parachute_handle:
            self._set(FlightMode.PARACHUTE, "pilot pulled parachute handle")
            return self.mode
        # 2. Unrecoverable: automatic deployment (configurable).
        if h.airborne and (h.propulsion_lost or h.loss_of_control):
            if self.config.auto_parachute:
                self._set(FlightMode.PARACHUTE, "uncontrollable: auto deploy")
            else:
                self._set(FlightMode.EMERGENCY_LAND, "uncontrollable: best-effort landing")
            return self.mode
        # 3. Survivable failure.
        if h.propulsion_degraded:
            if self.mode is FlightMode.AUTO:
                self._set(FlightMode.EMERGENCY_LAND, "propulsion degraded: land at nearest site")
            elif self.mode is FlightMode.FREESTYLE and self.config.freestyle_revert_on_failure:
                self._set(FlightMode.MANUAL, "propulsion degraded: safeguards restored")
        # 4. Pilot interrupts automation.
        if self.mode in (FlightMode.AUTO, FlightMode.EMERGENCY_LAND) and self._stick_active(p):
            self._set(FlightMode.MANUAL, "pilot input interrupted automatic flight")
        # 5. Explicit mode requests.
        req = p.mode_request
        if req is FlightMode.AUTO:
            if h.flight_plan_loaded and h.nav_ok and not h.propulsion_degraded:
                self._set(FlightMode.AUTO, "pilot request")
            else:
                self.events.append("AUTO refused: plan/nav/propulsion not ready")
        elif req is FlightMode.MANUAL:
            self._set(FlightMode.MANUAL, "pilot request")
        elif req is FlightMode.FREESTYLE:
            if not self.config.freestyle_enabled:
                self.events.append("FREESTYLE refused: disabled in aircraft configuration")
            elif not p.freestyle_confirm:
                self.events.append("FREESTYLE refused: pilot confirmation required")
            elif h.propulsion_degraded:
                self.events.append("FREESTYLE refused: propulsion degraded")
            else:
                self._set(FlightMode.FREESTYLE, "pilot request (confirmed)")
        elif req is FlightMode.EMERGENCY_LAND:
            self._set(FlightMode.EMERGENCY_LAND, "pilot request")
        return self.mode

    @property
    def envelope_protection(self) -> bool:
        return self.mode in (FlightMode.AUTO, FlightMode.MANUAL, FlightMode.EMERGENCY_LAND)

    @property
    def avoidance_authority(self) -> str:
        """'command' = avoidance may override; 'advisory' = warn only."""
        return "advisory" if self.mode in (FlightMode.FREESTYLE, FlightMode.STANDBY) else "command"
