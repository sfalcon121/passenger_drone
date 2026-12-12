# 15 · Design selection

**Decision (owner, 2026-12-11): the most robust design is primary.** Robust means sturdy,
low impact on routine maintenance, and best on safety. Efficiency, performance and range
come second; cost third.

| Role | Design | Why |
|---|---|---|
| **Primary** | Wingless multicopter, 600 shp-class **turboshaft** generator, 7.0 m stacked rotors | Most robust on every criterion below |
| Efficiency alternative | Tandem-wing quadplane, turboshaft (doc 14) | 36 % less fuel, 199 km/h, can glide; more complex and fragile to estimate errors |
| Budget alternative | Wingless multicopter, 600 hp marine-duty **V8** generator (doc 09) | Cheapest to buy and service; heavier, less hover and climb |

## Robustness scorecard

| Criterion | Multicopter + turboshaft (primary) | Multicopter + V8 (budget) | Quadplane + turboshaft (efficiency) |
|---|---|---|---|
| **Sturdiness** | | | |
| Structure | Compact square frame, short stiff arms | Same | 16 m wings at aspect ratio 15, two booms: more structure exposed to gusts, hangar rash and fatigue |
| Sensitivity to estimate errors | Any single shortfall still closes (+72 to +716 kg) | Heavier to start with (3,708 kg) | 30 % heavier wings alone: +590 kg; five pessimistic cases together: doesn't close |
| Wind | Steady 35 kt + gusts quasi-steady pass; no wing to load in gusts | Same | Wing adds gust loads in cruise; stopped rotors loaded edgewise in transition |
| **Maintenance** | | | |
| Propulsion units | 8 lift motors | 8 lift motors | 8 lift + 2 pusher motors |
| Extra mechanisms | — | — | Rotor stop-and-lock (4), flaps/control surfaces, pusher props |
| Generator | Turboshaft: built for continuous rated power; on-condition maintenance with long overhaul intervals (typically thousands of hours) | Car-derived V8 at aviation duty: frequent inspections and rebuilds, cooling system, ignition | Turboshaft, lighter duty (47 %) |
| Lift-motor wear | Run the whole flight | Same | Run ~2 % of the flight |
| **Safety** | | | |
| Phases of flight | Hover, climb, cruise, descent: one control mode | Same | Adds two **transitions**, historically the riskiest phase for winged VTOL |
| Two-motor failure | Survivable in all phases (24/24 cross-arm) | Same | Lift: same in hover; pusher: either one holds cruise |
| Total power loss | Parachutes only (above ~60 m) | Same | **Glide 11:1 plus parachutes**: the quadplane's one clear safety advantage |
| Hover reserve / climb | **28 min / 10.4 m/s** | 14 min / 8.8 m/s | 10 min / 5.7 m/s |
| Fuel and fire | Jet-A: low volatility | Gasoline: more volatile | Jet-A |
| Certification maturity | Special-class rotorcraft, custom criteria | Car engine has no FAA type certificate | Powered-lift: clearer rule path, but more systems to show compliance for |

## Result

The **multicopter with the turboshaft generator** wins sturdiness and maintenance outright and
wins safety on balance. Its one real gap against the quadplane is gliding after a total power
loss. That's covered by the hybrid's two independent sources (generator plus two battery
strings) and the two parachutes.

## How to apply the rule from now on

Rank any future option by: **1. robustness** (sturdiness, maintenance, safety, tolerance
to estimate errors), **2. efficiency, performance and range**, **3. cost**. Keep the runner-up
in each category documented as an alternative.
