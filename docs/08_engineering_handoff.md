# 08 · Engineering handoff: where this repo stops

This project takes the design as far as conceptual work can go without licensed engineers,
test facilities and the FAA. Everything below needs them.

## Decisions the program owner must make first

1. **Accept the same-arm double motor loss limitation** (segregation + parachute), **or
   move to 6 arms** (`coax_hex12`: 12 motors, survives all 66 two-motor failures,
   motors half the size, no longer a quadcopter). Next analysis step: size it with
   `sizing.py` (needs a 6-arm geometry function) and compare MTOW and footprint.
2. **Decided (doc 15):** primary = wingless multicopter with a 600 shp turboshaft generator
   and 7.0 m rotors, the most robust option. Efficiency alternative = tandem-wing quadplane
   (doc 14). Budget alternative = 600 hp marine-duty V8 generator (doc 09). Battery-only is not
   an option for 500 km (~67 km).
3. **FREESTYLE scope:** passengers allowed (likely uncertifiable) or test/training only.
4. **Parachute philosophy:** cluster (both needed: 10.6 m/s on one) or fully redundant (each
   canopy sized for MTOW: roughly double the parachute mass).

## Engineering work packages (needs qualified people)

| WP | Work | Discipline |
|---|---|---|
| 1 | **Top priority.** Stacked co-rotating rotor: prove interference ≤ 1.08 at 0.15 R spacing / −60° offset (NASA test geometry), blade figure of merit ≥ 0.78, the blade-stall boundary used for slowing the rotors in cruise, blade clearance, noise (CFD + whirl-tower test). A badly tuned stack adds ~380 kg; ordinary blades ~240 kg | Rotor aerodynamics |
| 2 | Primary structure: crash-rated cabin, arms (damage tolerance, burst shielding), load paths for parachute opening shock, flotation loads | Structures (FEA, test) |
| 3 | Crashworthiness: seats (dynamic test), energy-absorbing subfloor, crash-resistant fuel system | Crash safety |
| 4 | Battery: cells, thermal-runaway propagation test, containment, venting, BMS (SOC/SOH estimator) | Electrochemistry / HV |
| 5 | Turbogenerator selection and integration, firewall, fuel system | Powerplant |
| 6 | HV architecture: buses, segregation per SR-03, isolation, lightning | Electrical |
| 7 | Flight dynamics: 6-DOF model, control laws, gust response (UR-12), handling qualities | Flight controls |
| 8 | DO-178C DAL A flight software, DO-254 hardware, dissimilar FCC | Software / avionics |
| 9 | Detect-and-avoid certification (sensor coverage, false alarms, ACAS sXu-style logic) | Avionics / ATM |
| 10 | Parachute system with supplier: canopy sizing, rocket extraction, **15 m minimum deployment height target** with rotor brakes, inadvertent-deployment integrity | Recovery systems |
| 11 | Amphibious float gear: hydrodynamics, stability, sea-state limit, egress on water | Marine / crash |
| 12 | Full system safety assessment (FHA → PSSA → SSA, FTA, CCA) | Safety |
| 13 | Noise certification basis | Acoustics |
| 14 | Certification basis negotiation (§21.17(b) issue papers), means of compliance | Certification |

## Recommended next steps you can do without them

1. **Put this folder under version control** (your Gitea instance would work).
2. **Sub-scale demonstrator, 1:5 to 1:4 scale, under 55 lb (Part 107):** 8 motors on 4 arms in
   stacked co-rotating pairs, PX4 with a custom mixer, battery-only. Fly the failure cases:
   kill any 2 motors on different arms in flight and confirm the controlled landing. This
   tests the allocation result directly.
3. **PX4/ArduPilot SITL** with the same 8-motor geometry; port `envelope.py` and
   `collision.py` logic as companion-computer modules (ROS 2 / MAVSDK).
4. **OpenVSP model** of the 14.3 m layout to refine drag area and rotor clearances.
5. Contact parachute and float suppliers early. Their data replaces the biggest guesses here.

## What NOT to do

Don't fly people in anything built from this repository. The analysis is conceptual. The
loads, structure, crashworthiness, battery safety and flight software haven't been designed,
let alone tested.
