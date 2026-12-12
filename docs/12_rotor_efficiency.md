# 12 · Rotor and propeller changes for range and efficiency

Primary design: 8 × 7.0 m variable-pitch rotors in 4 stacked co-rotating pairs, figure of
merit (hover efficiency) 0.75, stack interference factor **1.08 (tuned, doc 16 idea 6)**, drag
area 1.2 m² plus float gear. Numbers from `docs/generated/lever_studies.md` §4 (500 km into
25 kt, full payload).

## Quantified levers

| Change | MTOW | Fuel | Hover power | Cruise power |
|---|---|---|---|---|
| Primary design | 3,371 kg | 484 kg | 508 kW | 263 kW |
| **Better blades** (twist, taper, airfoils, tips): FM 0.75 → 0.78 | **−269 kg** | −88 kg | 431 | 215 |
| Best-in-class blades: FM → 0.80 | −401 kg | −131 kg | 394 | 192 |
| Stack at NASA test level: interference 1.08 → 1.00 | −203 kg | −60 kg | 428 | 231 |
| **Stack untuned**: 1.08 → 1.16 | **+277 kg** | +82 kg | 614 | 306 |
| Stack *poorly* tuned: 1.08 → 1.25 | **+808 kg** | +241 kg | 811 | 391 |
| Rotors 7.0 → 7.5 m | −234 kg | −72 kg | 425 | 225 |
| Blades 0.78 + **fairings** (hub spinners, blade-root and arm fairings: drag 1.2 → 0.9 m²) | **−411 kg** | **−137 kg** | 402 | 188 |

1. **Blade design is the biggest single lever.** Three points of hover efficiency are worth
   ~340 kg. Large helicopter rotors reach 0.75–0.80, so 0.78 is a realistic target.
2. **The stacked pair is make-or-break.** The design now assumes it's tuned (1.08), as NASA's
   tests suggest is achievable. Untuned it adds ~277 kg; badly tuned, ~808 kg (it closed only after the axial-flux change, doc 18).
   The whirl-tower test is the top engineering item (doc 08, WP 1).

## Other rotor changes

| Change | Effect | Recommendation |
|---|---|---|
| **Variable RPM + collective pitch** | Slowing the rotor in cruise cuts blade drag; typically 5–10 % cruise power (not in the model) | ✅ the design already needs collective pitch |
| **Shafts canted forward 3–5°** | Cabin stays level in cruise instead of nose-down: less fuselage drag | ✅ cheap |
| 3–4 blades instead of 2 (same blade area) | Efficiency about the same; quieter and smoother | ✅ for noise and comfort |
| Tip speed | Lower is quieter but needs wider blades; small net efficiency effect | Choose for noise (≈ 160–180 m/s) |
| Swept / anhedral tips | Lower noise and tip losses | ✅ part of the blade lever above |
| Ducts / shrouds | Help small drone propellers; at 7 m the duct is heavy and draggy | ❌ |
| Toroidal (loop) propellers | Mainly a noise benefit on small drones; unproven at this scale | ❌ research only |
| **Pusher propeller for cruise** (compound) | Rotors stay level and unloaded in cruise; faster and more efficient; adds a 9th propulsion unit | ⚠️ worth a trade study; stays wingless |
| Wing | Biggest gain of all (L/D 10+) | ❌ makes it a powered-lift aircraft: different category and design |

## Rotor design requirements

- Hover figure of merit ≥ 0.78, stack interference ≤ 1.08 (spacing 0.15 R, −60° offset,
  3 equally spaced blades), proven on a whirl tower before the airframe is frozen.
- 3–4 blades, variable RPM + collective, swept tips, shafts canted ~4° forward.
- Hub spinners and arm fairings inside the 0.9–1.2 m² drag budget.

Better blades plus fairings would take the primary design from 3,371 kg to ~2,960 kg with the
same 500 km-into-25 kt capability, or keep the weight and add range.
