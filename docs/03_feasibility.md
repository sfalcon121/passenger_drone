# 03 · Feasibility findings

Full numbers: `docs/generated/analysis_report.md`. Model: `pdrone/sizing.py`, `pdrone/allocation.py`.

## Headline results

1. **A plain quadcopter (4 rotors) can't survive even one motor failure.** Every single
   failure leaves it unable to balance yaw.
2. **4 arms × 2 rotors can survive any 2 motor failures on different arms, but only with
   co-rotating stacked pairs.** The usual counter-rotating coaxial arrangement fails 8 of
   those 24 cases at any motor size.
3. **No 4-arm aircraft can survive losing both motors on one arm.** The two working arms
   that remain lie on one line, and nothing can push back about that line. This is geometry,
   not motor size. Options: (a) make it extremely improbable (independent power, controllers,
   cooling and burst shielding per motor) and rely on the parachute; (b) move to 6 arms.
   A 6-arm counter-rotating coaxial layout (12 motors) survives **all 66** two-motor
   combinations, with each motor rated only 0.15 × weight (installed T/W 1.8 vs 2.4).
   It needs more parts and a larger footprint, and it's no longer a quadcopter.
4. **500 km closes only as a series hybrid** with advanced-but-available hardware:
   **Primary design: MTOW ≈ 3,067 kg (6,762 lb), 7.0 m rotors, 14.3 m footprint, 162 km/h
   cruise, 600 kW turbogenerator (2 axial-flux generators) at ~35 % load, axial-flux rotor motors, improved variable-rpm blades, amphibious.** Range with full
   payload: 500 km into a 25 kt headwind, 749 km in still air.
5. **Battery-only reaches ~67 km** with all the requested safety equipment. With today's
   typical hardware it doesn't close at any range.
6. **Rotor size is the biggest lever.** For 500 km into 25 kt: 6.0 m needs 3,772 kg, 6.5 m
   3,305 kg, **7.0 m (chosen) 3,067 kg**, 7.5 m ~2,915 kg (footprint 15.3 m).
7. **Solar roof ≈ 0.4 % of cruise power.** Good for ground trickle charging and an independent
   avionics source; it doesn't extend range in flight.
8. **Wind:** helicopter-class 35 kt + 15 kt gust is easily met in steady-state terms. Into a
   25 kt headwind the primary design still flies 535 km (sized for it, doc 11).

## What the two-failure requirement costs

Motors must deliver 2.4× their hover share (installed thrust-to-weight 2.4). Without it, 1.6
would be enough. The extra motor mass and peak battery power drive MTOW up. The parachutes,
floats, fire bottles and solar roof together add ~260 kg (~8 % MTOW).

## Assumption sets

| Parameter | Advanced (baseline) | Conservative |
|---|---|---|
| Battery pack | 270 Wh/kg, 8C peak | 230 Wh/kg, 6C |
| Motor + inverter | 8 kW/kg | 5 kW/kg |
| Genset | 2.5 kW/kg | 2.0 kW/kg |
| Structure | 20 % MTOW | 24 % |
| Parachutes | 15 kg + 1.2 % MTOW each | 15 kg + 2.0 % |
| Drag area | 1.2 m² | 2.0 m² |
| Reserve | 20 min | 30 min |
| Figure of merit | 0.78 | 0.72 |
| Rotor speed in cruise | 80–100 % (stall-limited) | fixed |
| Motor + inverter efficiency | 95 % (axial flux) | 92 % |

The local `drone` model reviewed the first assumption set. Its points on battery usable SOC,
parachute mass, solar efficiency and cruise L/D were adopted. Cruise L/D is now computed from
physics rather than assumed. Its suggested fuel burn (0.25 kg/kWh) was rejected as too
optimistic for small turbines.

## Model limits

Momentum theory + empirical factors, quasi-steady, no aeroelastics, no rotor-rotor
interference beyond a constant factor, mass fractions from typical aircraft. Expect
±15–25 % on MTOW. These are good enough to rank options and find show-stoppers, not to build from.
