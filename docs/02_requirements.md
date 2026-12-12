# 02 · Requirements

IDs are stable: reference them in code, tests and issues. **Status** shows what the
conceptual analysis found: ✅ met in analysis · ⚠️ met with caveats · ❌ not met as written (see
note) · 🔧 needs engineering.

## User requirements

| ID | Requirement | Status | Evidence / note |
|---|---|---|---|
| UR-01 | Dual parachute system | ⚠️ | Two ballistic canopies (cluster), rotors braked first (`safety_systems.parachute_sequence`). Both: 7.5 m/s descent; one alone: 10.6 m/s. Target minimum deployment height 15 m (50 ft) with rocket extraction and rotor brakes; supplier must demonstrate (doc 16). |
| UR-02 | 1,400 lb (635 kg) payload | ✅ | Sizing payload. Covers 4 occupants plus baggage. |
| UR-03 | Frame floats if it lands in water | ✅ | Amphibious float gear (doc 16): 3.9 m³ buoyancy (1.3× margin), routine water landings, nothing to inflate. Upright stability and sea-state limit 🔧. |
| UR-04 | 500 km range | ✅ | **Met with the series hybrid:** primary design flies 500 km with full payload into a 25 kt headwind (535 km), 749 km in still air, keeping the 20 min reserve. MTOW 3,067 kg. Robust to any single hardware shortfall (doc 11). Battery-only: ~67 km. |
| UR-05 | Dual fire extinguishers per engine | ✅ | 2 bottles × 8 nacelles, 2-of-2 detector voting, motor isolated before discharge (`fire_step`). Gas agents can't stop Li-ion thermal runaway: battery bay uses containment + venting instead (doc 05). |
| UR-06 | Survive two engine failures and land | ⚠️ | **Any 2 motors on different arms (24 of 28 pairs): survivable** with the stacked co-rotating layout and motors rated 0.30 × weight. **Both motors on one arm (4 of 28): not controllable by any 4-arm layout.** That case must be made extremely improbable by design (segregation), with the parachute as backup. |
| UR-07 | Automatic collision avoidance from cameras + sensors | ✅ | Sensor fusion + closest-point-of-approach + resolution velocity (`collision.py`). Production needs certified DAA logic 🔧. |
| UR-08 | Solar panels on top recharge batteries | ⚠️ | 5.5 m² gives ~0.9 kW peak = 0.3 % of cruise power, ~4.7 kWh/day; ~23 sunny days to fill the battery. Useful for ground trickle charge and as an independent avionics source. Not a range extender. |
| UR-09 | Three flight modes: AUTO / MANUAL / FREESTYLE | ⚠️ | Implemented (`modes.py`). FREESTYLE can't remove rate stabilization or failure reconfiguration (physics), is gated off by default, and is unlikely to be certifiable with passengers. |
| UR-10 | Swappable engines and control system | ✅ | Propulsion ICD + compatibility check that rejects under-rated units; FCC plug-in interface + triplex voter (`interfaces.py`, doc 07). |
| UR-11 | Wheels for ground movement | ✅ | Wheeled gear with 2 hub motors for taxi; retract/fair for drag 🔧. |
| UR-12 | Wind resistance comparable to a high-end helicopter | ⚠️ | Quasi-steady PASS: 50 kt (35 + 15 gust) side wind needs 2.1° tilt; holds position to ~87 kt. Dynamic gust response with 7.0 m rotors 🔧 (collective pitch needed). |

## Derived system requirements

| ID | Requirement | Source |
|---|---|---|
| SR-01 | Rotor layout `stacked_x8`: 4 arms, 2 co-rotating rotors per arm, spin alternates arm to arm | UR-06 analysis |
| SR-02 | Each propulsion unit: emergency thrust ≥ 9,024 N, continuous ≥ 7,219 N, response ≤ 0.15 s | UR-06, UR-12 |
| SR-03 | The two motors on one arm have independent power feeders, inverters, controllers and cooling, with physical separation and a rotor-burst-resistant structure between them | UR-06 same-arm case |
| SR-04 | Rotor diameter 7.0 m, collective-pitch control, hover figure of merit ≥ 0.78 (twisted, tapered, swept-tip blades), rotor speed 80–100 % commanded within an 85 % blade-stall margin (doc 12); stack spacing 0.15 R, lower-rotor offset −60°, 3 equally spaced blades, interference ≤ 1.08 proven on a whirl tower | sizing, UR-12 |
| SR-05 | Series hybrid: 600 kW-class turbogenerator with two axial-flux generators (one per bus half), ~35 % load in cruise; either generator alone holds cruise; battery alone can fly 10 min + 2 min hover after genset failure | UR-04, single-failure tolerance |
| SR-06 | Battery delivers the degraded-hover peak for ≥ 60 s | UR-06 |
| SR-07 | Energy reserve 20 min at best-endurance speed + 2 min hover (confirm with FAA) | §91.151(b) analogue |
| SR-08 | Parachute: rotors braked ≤ 1.5 s before deployment; deployment on pilot handle in all modes; auto-deploy on loss of control / uncontrollable propulsion (configurable) | UR-01 |
| SR-09 | Envelope protection in AUTO/MANUAL: bank 25° (12° degraded), vortex-ring descent ≤ 3 m/s below 12 m/s airspeed, ground proximity, ceiling, geofence | UR-09 |
| SR-10 | Collision avoidance: 30 m separation beyond both object radii, 20 s resolution horizon; FREESTYLE = advisory only | UR-07, UR-09 |
| SR-11 | Triplex FCC, mid-value select, outlier detection | FBW |
| SR-12 | Amphibious float gear with retractable wheels; buoyancy ≥ 1.3 × MTOW | UR-03, doc 16 |
| SR-13 | Hold position in 35 kt steady wind from any azimuth + 15 kt gust using ≤ 60 % of bank authority | UR-12 |
| SR-14 | Footprint ≤ 14.3 m square: sets vertiport TLOF/FATO size | sizing |
| SR-15 | Eight isolated battery modules, one per motor (contactor, fuse, fire barrier, overboard vent); generator + remaining 7 must hold a hover; modules ≤ 50 kg and swappable in ≤ 15 min | doc 16 |
| SR-16 | Power management: generator-failure landing guaranteed at every point (checked continuously); quiet electric-only takeoff/landing permitted only while it holds | doc 09 |
| SR-17 | Fuel capacity ~480 L Jet-A/SAF (primary) / ~424 L gasoline (budget): 500 km into a 25 kt headwind with reserve | UR-04, doc 11 |
| SR-18 | Drag budget ≤ 1.2 m² equivalent flat plate; structure ≤ 20 % MTOW; motors ≥ 8 kW/kg | doc 11 |
