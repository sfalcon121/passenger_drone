# 12 · Rotor blades and rotor speed

Primary design: 8 × 7.0 m variable-pitch rotors in 4 stacked co-rotating pairs, stack
interference factor **1.08 (tuned, doc 16 idea 6)**, drag area 1.2 m² plus float gear, direct-drive
axial-flux motors (doc 18). Numbers from `docs/generated/lever_studies.md` §4 (500 km into
25 kt, full payload). Model: `pdrone/sizing.py` (`cruise_tip_speed`, `forward_power_shaft`).

## Adopted blade design (owner decision, 2026-12-12)

A helicopter-style blade built for hover, at figure of merit (hover efficiency) **0.78**:

| Feature | Target | Why |
|---|---|---|
| Twist | about −12° to −16°, nonlinear | Even airflow across the disc: the largest single hover gain |
| Planform | taper about 2:1–3:1 outboard of 70 % radius | Less drag where the blade is fastest |
| Airfoils | modern rotor sections (VR-12 / OA-2xx class) | More lift per drag, gentle stall |
| Tips | swept back and slightly drooped (BERP-style) | Weaker tip vortex: less power lost, less noise |
| Blades per rotor | 3, equally spaced | Quietest stack in Army/UT Austin tests |
| Hover tip speed | 180 m/s | Community noise |
| Pitch | collective on every rotor | Control and failure handling |

## Adopted: slower rotors in cruise (variable rpm)

Direct-drive motors have no gearbox, so each rotor's speed can change freely. In forward flight
the flight controller lowers rotor speed to cut blade drag ("optimum speed rotor", proven on the
A160 Hummingbird). The model picks the lowest-power tip speed within three limits:

- no slower than 80 % of hover rpm,
- advance ratio (forward speed ÷ tip speed) ≤ 0.35,
- blade loading no more than **85 %** of a simplified retreating-blade stall boundary
  (C_T/σ ≤ 0.12 − 0.05 μ), keeping margin for gusts and manoeuvres.

At 162 km/h cruise the stall limit is what stops it: rotors slow from **180 to 171 m/s** tip
speed (−5 %). That's worth about 3 % of cruise power and 36 kg of takeoff weight, less than the
5–10 % often quoted, because these rotors already carry high blade loading. Full rpm returns
automatically at low speed and in hover.

## Result

| | Before (blade 0.75, fixed rpm) | **Now (blade 0.78, variable rpm)** |
|---|---|---|
| Takeoff weight | 3,371 kg | **3,067 kg** (−304) |
| Fuel per 500 km trip | 484 kg | **384 kg** (−21 %) |
| Hover power | 508 kW | **424 kW** |
| Cruise power | 263 kW | **208 kW** |
| Climb at full weight | 14.3 m/s | **15.8 m/s** |
| Engine load in cruise | 44 % | **35 %** |

## Remaining levers and risks (from the current design)

| Change | MTOW | Fuel | Hover power | Cruise power |
|---|---|---|---|---|
| Primary design | 3,067 kg | 384 kg | 424 kW | 208 kW |
| Blades come in ordinary: FM 0.78 → 0.75 | +237 kg | +77 kg | 493 | 250 |
| Best-in-class blades: FM → 0.80 | −119 kg | −39 kg | 389 | 187 |
| Fixed rotor speed (no rpm reduction) | +36 kg | +13 kg | 431 | 215 |
| **Stack untuned**: 1.08 → 1.16 | **+154 kg** | +43 kg | 490 | 231 |
| Stack *poorly* tuned: 1.08 → 1.25 | **+377 kg** | +107 kg | 583 | 264 |
| Stack at NASA test level: 1.08 → 1.00 | −128 kg | −36 kg | 368 | 190 |
| Rotors 7.0 → 7.5 m | −152 kg | −45 kg | 366 | 185 |
| **Fairings** (hub spinners, blade-root and arm fairings: drag 1.2 → 0.9 m²) | −139 kg | −48 kg | 395 | 181 |

1. **Blade quality is now a requirement, not a bonus.** If the blades only reach 0.75 the design
   still closes, 237 kg heavier.
2. **The stacked pair is still the top test item.** Tuned (1.08) is assumed, as NASA's tests
   suggest. Untuned adds ~154 kg; badly tuned ~377 kg. Both blade efficiency and stack tuning
   are proven together on the whirl tower (doc 08, WP 1).

## Other rotor changes

| Change | Effect | Recommendation |
|---|---|---|
| **Shafts canted forward 3–5°** | Cabin stays level in cruise instead of nose-down: less fuselage drag | ✅ cheap |
| More than 3 blades (same blade area) | Efficiency about the same; quieter and smoother | ⚠️ for noise and comfort only |
| Ducts / shrouds | Help small drone propellers; at 7 m the duct is heavy and draggy | ❌ |
| Toroidal (loop) propellers | Mainly a noise benefit on small drones; can't take collective pitch; unproven at this scale | ❌ noise experiment on the scale model only |
| **Pusher propeller for cruise** (compound) | Rotors stay level and unloaded in cruise; faster and more efficient; adds a 9th propulsion unit | ⚠️ worth a trade study; stays wingless |
| Wing | Biggest gain of all (L/D 10+) | ❌ makes it a powered-lift aircraft: different category and design |

Quadplane pushers (doc 14) are a different case: fast forward flight wants a modern
variable-pitch 5–6-blade propeller (about 85–88 % efficient), not a rotor.

## Rotor design requirements

- Hover figure of merit ≥ 0.78, stack interference ≤ 1.08 (spacing 0.15 R, −60° offset,
  3 equally spaced blades), proven on a whirl tower before the airframe is frozen.
- Blade geometry as in the table above; collective pitch on every rotor.
- Rotor speed 80–100 % of hover rpm, commanded by the flight controller within the stall margin;
  whirl-tower and flight tests must confirm the stall boundary used here.
- Shafts canted ~4° forward; hub spinners and arm fairings inside the 0.9–1.2 m² drag budget.
