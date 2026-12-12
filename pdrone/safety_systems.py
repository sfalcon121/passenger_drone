"""Emergency-system logic: dual parachutes (req. 1), flotation (req. 3),
dual fire extinguishers per motor (req. 5), and the solar roof (req. 8).

These are the decision/sequence rules the hardware must implement. The
hardware itself (rocket extractors, canopies, squibs, bottles, float
bags) are certified components from specialist suppliers.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field


# ---------------------------------------------------------------- parachutes

@dataclass
class ParachuteConfig:
    n_canopies: int = 2
    min_agl_m: float = 15.0          # idea 3 target (50 ft): rocket extraction + rotor brakes; supplier must prove it
    max_deploy_speed_mps: float = 60.0
    rotor_stop_timeout_s: float = 1.5
    second_canopy_delay_s: float = 0.0   # 0 = deploy together (cluster)


@dataclass
class ParachuteState:
    rotors_stopped: bool = False
    deploy_start_s: float = 0.0
    deployed: list[bool] = field(default_factory=lambda: [False, False])
    events: list[str] = field(default_factory=list)


def parachute_sequence(cfg: ParachuteConfig, st: ParachuteState, t_since_cmd: float,
                       altitude_agl_m: float, airspeed_mps: float, rotors_stopped: bool) -> ParachuteState:
    """Run every control cycle after a deployment command.

    Rotors are braked FIRST: lines tangling in spinning rotors is the main
    failure mode. Deployment proceeds after a timeout even if a rotor
    reports not stopped (better a damaged canopy than none).
    """
    if not st.rotors_stopped:
        if rotors_stopped or t_since_cmd >= cfg.rotor_stop_timeout_s:
            st.rotors_stopped = True
            st.events.append("rotors stopped" if rotors_stopped else "rotor stop timeout: deploying anyway")
        else:
            return st
    if altitude_agl_m < cfg.min_agl_m:
        st.events.append("WARNING: below minimum deployment height, inflation not assured")
    if airspeed_mps > cfg.max_deploy_speed_mps:
        st.events.append("WARNING: above max deployment speed")
    if not any(st.deployed):
        st.deploy_start_s = t_since_cmd
    for i in range(cfg.n_canopies):
        if not st.deployed[i] and t_since_cmd - st.deploy_start_s >= i * cfg.second_canopy_delay_s:
            st.deployed[i] = True
            st.events.append(f"canopy {i + 1} fired")
    return st


def descent_rate(mass_kg: float, canopy_area_m2_each: float, n_open: int, cd: float = 0.8,
                 rho: float = 1.225) -> float:
    return math.sqrt(2 * mass_kg * 9.80665 / (rho * cd * canopy_area_m2_each * n_open))


# -------------------------------------------------------------- fire system

@dataclass
class Nacelle:
    name: str
    bottles: int = 2
    discharged: int = 0
    motor_isolated: bool = False
    fire_since_s: float | None = None


@dataclass
class FireConfig:
    alarm_temp_c: float = 180.0
    confirm_sensors: int = 2          # of 2 detectors must agree (no single-sensor discharge)
    second_shot_delay_s: float = 30.0


def fire_step(n: Nacelle, temps_c: list[float], t_s: float, cfg: FireConfig = FireConfig()) -> list[str]:
    """One control cycle for one motor nacelle. Returns crew-alert messages.

    Sequence: confirmed fire -> isolate motor (inverter off, HV contactor
    open, allocation removes the motor) -> bottle 1 -> if still hot after
    `second_shot_delay_s` -> bottle 2.
    """
    msgs = []
    hot = sum(1 for t in temps_c if t >= cfg.alarm_temp_c)
    if hot == 0:
        n.fire_since_s = None
        return msgs
    if hot < cfg.confirm_sensors:
        return [f"{n.name}: FIRE DETECTOR DISAGREE (check)"]
    if n.fire_since_s is None:
        n.fire_since_s = t_s
    msgs.append(f"{n.name}: FIRE")
    if not n.motor_isolated:
        n.motor_isolated = True
        msgs.append(f"{n.name}: motor isolated, reallocating thrust")
    if n.discharged == 0:
        n.discharged = 1
        msgs.append(f"{n.name}: bottle 1 discharged")
    elif n.discharged == 1 and t_s - n.fire_since_s >= cfg.second_shot_delay_s:
        n.discharged = 2
        msgs.append(f"{n.name}: bottle 2 discharged")
    elif n.discharged >= n.bottles:
        msgs.append(f"{n.name}: FIRE PERSISTS, bottles empty: LAND IMMEDIATELY")
    return msgs


# ---------------------------------------------------------------- flotation

def flotation_volume_m3(mass_kg: float, margin: float = 1.3, water_density: float = 1025.0) -> float:
    return mass_kg * margin / water_density


def float_decision(water_contact: bool, altitude_agl_m: float, over_water: bool,
                   pilot_arm: bool) -> bool:
    """For the wheels + inflatable-float gear option only (the primary design
    uses permanent amphibious floats, idea 7). Inflate on water immersion
    sensors, or by pilot when ditching is imminent. Inflating at speed/height
    damages bags, so automatic inflation needs immersion; manual needs arming
    and low height."""
    if water_contact:
        return True
    return pilot_arm and over_water and altitude_agl_m < 15.0


# -------------------------------------------------------------- solar roof

def solar_power_kw(area_m2: float, efficiency: float, irradiance_w_m2: float,
                   system_eff: float = 0.85) -> float:
    return area_m2 * efficiency * irradiance_w_m2 * system_eff / 1000


def solar_mode(on_ground: bool, battery_soc: float, battery_temp_c: float) -> str:
    """Solar charges the traction battery only on the ground and inside
    the safe charging window; in flight it feeds the avionics bus (an
    independent backup supply, not a range extender)."""
    if not on_ground:
        return "avionics_bus"
    if battery_temp_c < 0 or battery_temp_c > 45:
        return "idle_temp"
    if battery_soc >= 0.98:
        return "avionics_bus"
    return "charge_traction"
