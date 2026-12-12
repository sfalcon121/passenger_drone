# 18 · Axial-flux motors and generators

Owner decision (2026-12-12): use axial-flux machines for both the eight rotor motors and the
generators, on both the primary (turbine) and budget (V8) models. Values are in
`pdrone/config.py` (`Efficiencies.motor_inverter`, `GENSETS`).

## Why axial flux

- **The rotors turn slowly.** A 7 m rotor at a 180 m/s tip speed runs at about 490 rpm and needs
  very high torque. That's where axial-flux (disc-shaped) motors are strongest, so each motor
  **drives its rotor directly, with no gearbox**: fewer parts, no gearbox oil, less maintenance
  (the robustness rule, doc 15).
- **They make the 8 kW/kg motor assumption believable.** With conventional radial motors the
  cautious 5 kW/kg case is more realistic, and that adds over 500 kg (doc 11).
- **The generator wastes less.** An axial-flux generator turns about 96.5 % of the engine's
  shaft power into electricity, against about 93 % for a conventional one. The V8 model drives a
  **~700 hp (520 kW) axial-flux generator**, so it never runs near its limit.

| Assumption | Before | Now |
|---|---|---|
| Rotor motor + inverter efficiency | 92 % (radial) | **95 %** (axial flux ~96.5 % × SiC inverter ~98.5 %) |
| Rotor motor power-to-weight, continuous | 8 kW/kg | 8 kW/kg (unchanged) |
| Turbine fuel per kWh of electricity | 0.40 kg | **0.385 kg** |
| V8 fuel per kWh of electricity | 0.29 kg | **0.28 kg** |
| V8 generator system | ~55 kg generator, 0.90 kW/kg | **~40 kg generator, 0.93 kW/kg** |
| Lift motor cost rate | $100–250 per kW | $120–300 per kW (~20 % premium) |

## Result (500 km with full payload into a 25 kt headwind)

At the time of this change. Improved blades and variable rotor speed (doc 12) later took the
primary to 3,067 kg and the budget model to 3,379 kg.

| | Primary before | **Primary now** | Budget before | **Budget now** |
|---|---|---|---|---|
| Takeoff weight | 3,582 kg | **3,371 kg** (−211) | 3,853 kg | **3,643 kg** (−210) |
| Fuel per trip | 561 kg | **484 kg** (−14 %) | 448 kg | **389 kg** (−13 %) |
| Cruise power | 293 kW | **263 kW** | 322 kW | **290 kW** |
| Engine load in cruise | 49 % | **44 %** | 76 % | **68 %** |
| Climb at full weight | 13.1 m/s | **14.3 m/s** | 8.9 m/s | **9.7 m/s** |
| Continuous hover | unlimited | unlimited | 16 min | **22 min** |
| Range, still air / 25 kt (full tanks) | 772 / 551 km | 763 / 545 km | 754 / 539 km | 748 / 534 km |
| Prototype hardware cost | $2.6–7.2M | $2.6–7.1M | $2.3–6.5M | $2.2–6.4M |

Range with full tanks barely moves because the tanks are resized to the mission: the gain
shows up as a lighter aircraft that burns less fuel.

## The robustness gain matters most

- **A badly tuned rotor stack no longer sinks the design.** At interference 1.25 it used to fail
  to close; now it closes at +808 kg. An untuned stack costs +277 kg instead of +405 kg.
- **Every single-item shortfall costs less:** +66 to +679 kg, down from +92 to +973 kg.
- **Both engines now close with 6.5 m rotors** (turbine 3,807 kg, V8 3,991 kg), a fallback if
  7 m rotors prove impractical.
- Battery-only range rises from ~47 to ~51 km. It is still no path to 500 km.

## Engineering items it adds

- Cooling a large, thin motor disc at full hover power.
- Bearings and structure stiff enough to hold the small air gap under rotor loads (direct drive
  puts rotor bending loads near the motor).
- Fewer qualified aviation suppliers; motors are among the costliest parts of a community build
  unless sourced surplus or enthusiast-built.
