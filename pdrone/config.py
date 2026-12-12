"""Baseline design parameters. SI units unless noted.

Every number here is a conceptual-design ASSUMPTION, tagged with where it
comes from. Change them here; analysis and docs regenerate from this file.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

G = 9.80665
LB = 0.45359237


@dataclass
class Mission:
    payload_kg: float = 1400 * LB          # user requirement: 1400 lb (occupants + baggage)
    occupants: int = 4
    range_km: float = 500.0                # user requirement
    cruise_speed_mps: float | None = None  # None = fly at best-range speed (computed)
    max_speed_mps: float = 45.0            # 162 km/h cap: edge-wise rotor limits (advance ratio ~0.25)
    design_headwind_mps: float = 25 * 0.514444  # owner decision: 500 km guaranteed into a 25 kt headwind (~770 km still air)
    hover_time_s: float = 180.0            # takeoff + landing hover/manoeuvre, total
    reserve_cruise_min: float = 20.0       # §91.151(b) rotorcraft VFR = 20 min; confirm vs. certification/ops basis
    reserve_hover_s: float = 120.0         # landing at the alternate
    rho: float = 1.112                     # ISA at 1000 m: design density (hot/high margin)


@dataclass
class Rotors:
    layout: str = "stacked_x8"             # see pdrone.allocation.LAYOUTS
    n_arms: int = 4
    rotors_per_arm: int = 2
    diameter_m: float = 7.0                # primary design (most robust, doc 15); needs collective pitch
    figure_of_merit: float = 0.78         # improved blades (doc 12): nonlinear twist, outboard taper, rotor
                                           # airfoils, swept/drooped tips. 0.75 = ordinary good large rotor
    stack_interference: float = 1.08       # 2-rotor stack vs 1 rotor; "tuned" value (1.16 = untuned). NASA Langley
                                           # stacked-rotor hover tests: ~7 % power saving vs a single-plane rotor
                                           # at spacing 0.15 R, -60 deg offset (idea 6); to be proven on a whirl tower
    stack_spacing_frac_r: float = 0.15     # vertical gap between the two rotors, as a fraction of radius
    stack_index_deg: float = -60.0         # azimuthal offset of the lower rotor's blades
    blades_per_rotor: int = 3              # equal blade spacing: quietest stack in Army/UT Austin tests
    torque_to_thrust_m: float = 0.11       # Q/T = R*Cq/Ct, for yaw authority
    tip_speed_mps: float = 180.0           # hover tip speed, kept low for community noise
    # Variable rotor speed in cruise ("optimum speed rotor", doc 12): the direct-drive motors slow
    # the rotors in forward flight to cut blade drag, limited by retreating-blade stall.
    cruise_rpm_min_frac: float = 0.80      # slowest allowed cruise rpm vs hover (1.0 = fixed speed)
    hover_ct_sigma: float = 0.08           # blade loading at hover (sets solidity)
    blade_cd0: float = 0.008               # blade section drag polar: cd = cd0 + cd2 * cl^2
    blade_cd2: float = 0.012
    stall_margin: float = 0.85             # use at most 85 % of the stall-limited blade loading (gusts, manoeuvre)
    max_advance_ratio: float = 0.35
    induced_factor: float = 1.15           # non-ideal induced losses (k)
    cabin_half_width_m: float = 1.0        # 2x2 seating
    tip_clearance_m: float = 0.35


@dataclass
class Efficiencies:
    motor_inverter: float = 0.95         # direct-drive axial-flux motor ~96.5 % x SiC inverter ~98.5 % (radial: 0.92)
    distribution: float = 0.97
    flat_plate_area_m2: float = 1.2        # streamlined cabin, faired arms, hubs (gear drag added by gear type)
    side_flat_plate_area_m2: float = 3.5   # broadside: cabin side + arms + gear (crosswind hover)
    cp_height_above_cg_m: float = 0.6      # centre of side pressure above CG (wind rolling moment)


@dataclass
class Battery:
    specific_energy_whkg: float = 270.0    # pack level, best 2026 aviation-grade Li-ion (230 = conservative)
    usable_soc: float = 0.85             # local-AI review: 0.90 aggressive
    end_of_life_capacity: float = 0.80     # size for an aged pack
    continuous_c_rate: float = 3.0         # sustained discharge
    n_strings: int = 8                     # idea 2: one isolated module per motor (own contactor, fuse, fire barrier),
                                           # tied to bus A/B; losing one must still allow hover with the generator
    module_overhead: float = 0.06          # extra mass for 8 enclosures, contactors, barriers (vs 2 big strings)
    module_max_kg: float = 50.0            # idea 5: swappable by two people
    max_c_rate: float = 8.0                # short-time (<60 s) peak discharge, high-power aviation cells


@dataclass
class Hybrid:
    genset_type: str = "turboshaft_600"
    fuel: str = "Jet-A / SAF"
    fuel_density_kg_l: float = 0.80
    genset_kw_per_kg: float = 2.5          # turbogenerator incl. generator + rectifier
    fuel_kg_per_kwh_e: float = 0.385       # Jet-A per kWh electrical (axial-flux generator); turboshafts ~0.35-0.40 kg/kWh shaft
    tank_factor: float = 1.10              # tank structure + unusable fuel
    genset_margin: float = 1.15            # genset rated above cruise demand
    genset_basis: str = "cruise"           # "cruise" (lighter) or "hover" (sustained hover on fuel)
    genset_fixed_kw: float = 600.0         # idea 4: 600 kW off-the-shelf turbogenerator class (e.g. Safran TG600)
    n_generators: int = 2                  # idea 1: two generators on the one engine, one per bus half
    dual_generator_mass_factor: float = 1.06  # two half-size generators weigh a little more than one
    engine_derate_mass_kg: float = 0.0     # extra engine mass for running below rating (bigger engine, same generator)
    idle_fuel_frac: float = 0.15           # fuel flow at idle, fraction of rated-power flow
    charge_power_frac: float = 0.25        # max recharge power, fraction of genset rating
    battery_only_cruise_min: float = 10.0  # genset failure: reach a landing site on battery
    battery_only_hover_s: float = 120.0


@dataclass
class Fractions:
    structure: float = 0.20                # crash-rated composite cabin, arms, energy-absorbing floor (0.24 = conservative)
    landing_gear_wheels: float = 0.035     # wheeled gear (requirement 11), used when gear_type == "wheels"
    gear_type: str = "amphibious_floats"   # idea 7: floats with retractable wheels are the landing gear
    amphibious_gear_frac: float = 0.065    # float gear incl. wheels, replaces wheels + inflatable floats
    float_gear_drag_m2: float = 0.20       # extra drag area of the floats in cruise
    hv_wiring: float = 0.03


@dataclass
class Equipment:
    avionics_fcs_kg: float = 55.0          # triplex FCC, AHRS/INS, displays, radios, ADS-B, transponder, lights
    collision_sensors_kg: float = 40.0     # camera ring, radars, lidars, processors (requirement 7)
    seats_interior_kg: float = 120.0       # 4 crash-rated seats + restraints + interior
    taxi_motors_kg: float = 20.0           # 2 wheel hub motors (requirement 11)
    motor_kw_per_kg: float = 8.0           # direct-drive axial-flux motor + SiC inverter, continuous (5 = conservative)
    motor_emergency_rating: float = 1.25   # short-time rating usable after failures
    # Requirement 5: dual extinguisher bottles per motor nacelle
    fire_bottles_per_motor: int = 2
    fire_bottle_kg: float = 2.2
    fire_detect_plumbing_per_motor_kg: float = 1.5
    fire_battery_bay_kg: float = 15.0
    # Requirement 1: two ballistic parachutes
    n_parachutes: int = 2
    parachute_fixed_kg: float = 15.0       # local-AI review: heavier
    parachute_mtow_fraction: float = 0.012  # 0.020 = conservative
    parachute_descent_mps: float = 7.5
    parachute_min_agl_m: float = 15.0      # idea 3: target (50 ft) with rocket extraction + rotor brakes; supplier to prove
    rotor_brake_s: float = 1.5             # rotors stopped before the canopy line passes them
    parachute_cd: float = 1.30             # round canopy, on nominal area
    # Requirement 3: flotation
    flotation_margin: float = 1.30
    flotation_kg_per_m3: float = 18.0
    # Requirement 8: solar roof
    solar_area_m2: float = 5.5
    solar_efficiency: float = 0.20        # installed, incl. gaps/curvature
    solar_kg_per_m2: float = 3.0
    solar_mppt_kg: float = 6.0
    peak_sun_hours: float = 5.0


@dataclass
class Wind:
    """Wind requirement (user request: comparable to a high-end helicopter)."""
    hover_steady_kt: float = 35.0          # take-off/landing/hover, any azimuth
    gust_kt: float = 15.0                  # on top of steady wind
    cruise_headwind_kt: float = 25.0       # mission still flown (reserve may be used)
    max_tilt_frac_of_bank_limit: float = 0.6   # leave 40% of bank authority for manoeuvre


@dataclass
class Design:
    powertrain: str = "series_hybrid"      # "battery" or "series_hybrid"
    mission: Mission = field(default_factory=Mission)
    rotors: Rotors = field(default_factory=Rotors)
    eff: Efficiencies = field(default_factory=Efficiencies)
    battery: Battery = field(default_factory=Battery)
    hybrid: Hybrid = field(default_factory=Hybrid)
    frac: Fractions = field(default_factory=Fractions)
    equip: Equipment = field(default_factory=Equipment)
    wind: Wind = field(default_factory=Wind)
    # Per-motor max thrust as a fraction of aircraft weight, from the
    # allocation analysis (pdrone.allocation.min_tmax). 0.30 for stacked_x8.
    motor_tmax_w: float = 0.30
    degraded_thrust: float = 1.10          # thrust required after failures, x weight


# Generator options for the series hybrid. Values are engineering estimates.
# Design principle (owner decision): generator rated ~425 kW electrical (600 hp
# class) and normally run near 60 % load, for stability margin and longevity.
_COMMON = dict(genset_fixed_kw=0.0, engine_derate_mass_kg=0.0)
GENSETS = {
    # PRIMARY DESIGN. 600 shp-class helicopter turboshaft + axial-flux generators.
    # Axial-flux generator ~96.5 % vs ~93 % radial: 0.40 x 0.93 / 0.965 = 0.385 kg/kWh electric.
    "turboshaft_600": dict(_COMMON, genset_type="turboshaft_600", fuel="Jet-A / SAF", fuel_density_kg_l=0.80,
                           genset_kw_per_kg=2.5, fuel_kg_per_kwh_e=0.385, genset_fixed_kw=600.0),
    # BUDGET ALTERNATIVE (same 7.0 m rotor layout). 600 hp-continuous-class V8 (marine-duty)
    # driving a ~700 hp (520 kW) axial-flux generator, so the generator never runs near its limit.
    # ~300 kg engine + ~100 kg turbo/cooling/exhaust/mounts + ~40 kg axial-flux generator
    # + ~15 kg rectifier  =>  ~0.93 kW/kg at 425 kW.
    # Turbo gasoline at steady part load ~0.27 kg/kWh shaft / 0.965 generator -> 0.28 per kWh electric.
    "v8_600": dict(_COMMON, genset_type="v8_600", fuel="gasoline (mogas/UL94)", fuel_density_kg_l=0.74,
                   genset_kw_per_kg=0.93, fuel_kg_per_kwh_e=0.28, genset_fixed_kw=425.0),
    # Minimum-size generators, sized to cruise only (for comparison).
    "turboshaft_min": dict(_COMMON, genset_type="turboshaft_min", fuel="Jet-A", fuel_density_kg_l=0.80,
                           genset_kw_per_kg=2.5, fuel_kg_per_kwh_e=0.385),
    "v8_min": dict(_COMMON, genset_type="v8_min", fuel="gasoline (mogas/UL94)", fuel_density_kg_l=0.74,
                   genset_kw_per_kg=1.03, fuel_kg_per_kwh_e=0.28),
}


def with_genset(d: "Design", name: str) -> "Design":
    return replace(d, hybrid=replace(d.hybrid, **GENSETS[name]))


def baseline(**overrides) -> Design:
    """The 'advanced' assumption set: best 2026 state of the art."""
    return replace(Design(), **overrides)


def conservative(**overrides) -> Design:
    """Today's typical hardware. Used to show sensitivity."""
    d = Design()
    d.mission.reserve_cruise_min = 30.0
    d.rotors.figure_of_merit = 0.72
    d.rotors.cruise_rpm_min_frac = 1.0     # fixed-speed rotors
    d.eff.flat_plate_area_m2 = 2.0
    d.battery.specific_energy_whkg = 230.0
    d.battery.max_c_rate = 6.0
    d.hybrid.genset_kw_per_kg = 2.0
    d.frac.structure = 0.24
    d.equip.motor_kw_per_kg = 5.0
    d.eff.motor_inverter = 0.92            # conventional radial motors
    d.equip.parachute_mtow_fraction = 0.020
    return replace(d, **overrides)
