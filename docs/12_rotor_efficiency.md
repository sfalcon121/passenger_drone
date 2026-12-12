# 12 · Rotor and propeller changes for range and efficiency

Primary design: 8 × 7.0 m variable-pitch rotors in 4 stacked co-rotating pairs, figure of
merit (hover efficiency) 0.75, stack interference factor 1.16, drag area 1.2 m². Numbers from
`docs/generated/lever_studies.md` §4 (500 km into 25 kt, full payload).

## Quantified levers

| Change | MTOW | Fuel | Hover power | Cruise power |
|---|---|---|---|---|
| Primary design | 3,172 kg | 486 kg | 514 kW | 253 kW |
| **Better blades** (twist, taper, airfoils, tips): FM 0.75 → 0.78 | **−282 kg** | −96 kg | 430 | 203 |
| Best-in-class blades: FM → 0.80 | −417 kg | −142 kg | 390 | 179 |
| **Stack tuned** (spacing, index angle, upper/lower pitch split): 1.16 → 1.08 | **−198 kg** | −61 kg | 434 | 222 |
| Stack *poorly* tuned: 1.16 → 1.25 | **+322 kg** | +100 kg | 640 | 304 |
| Rotors 7.0 → 7.5 m | −242 kg | −78 kg | 426 | 213 |
| Blades 0.78 + stack 1.08 | −409 kg | −134 kg | 374 | 184 |
| Blades + stack + **fairings** (hub spinners, blade-root and arm fairings: drag 0.9 m²) | **−545 kg** | **−184 kg** | 347 | 157 |

1. **Blade design is the biggest single lever.** Three points of hover efficiency are worth
   ~280 kg. Large helicopter rotors reach 0.75–0.80, so 0.78 is a realistic target.
2. **The stacked pair is make-or-break.** Tuned well it saves ~200 kg; tuned badly it adds
   ~320 kg. It needs whirl-tower testing early (doc 08, WP 1).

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

- Hover figure of merit ≥ 0.78, stack interference ≤ 1.10, proven on a whirl tower before
  the airframe is frozen.
- 3–4 blades, variable RPM + collective, swept tips, shafts canted ~4° forward.
- Hub spinners and arm fairings inside the 0.9–1.2 m² drag budget.

Achieving all of them would take the primary design from 3,172 kg to ~2,630 kg with the same
500 km-into-25 kt capability, or keep the weight and add range.
