# 12 · Rotor and propeller changes for range and efficiency

Baseline: 8 × 6.5 m variable-pitch rotors in 4 stacked co-rotating pairs, figure of merit
(hover efficiency) 0.75, stack interference factor 1.16, drag area 1.2 m².
Quantified with `pdrone.sizing` (500 km, full payload). Positive = heavier/worse.

## Quantified levers

| Change | MTOW | Fuel for 500 km | Hover power | Cruise power | 500 km into 25 kt |
|---|---|---|---|---|---|
| Baseline | 2,946 kg | 356 kg | 495 kW | 250 kW | 3,664 kg |
| **Better blades** (twist, taper, airfoils, tip shape): FM 0.75 → 0.78 | **−210** | −63 | 426 | 206 | 3,150 |
| Best-in-class blades: FM → 0.80 | −316 | −95 | 392 | 183 | 2,950 |
| **Stacked pair tuned** (spacing, index angle, upper/lower pitch split): 1.16 → 1.08 | **−154** | −41 | 426 | 222 | 3,275 |
| Stacked pair *poorly* tuned: 1.16 → 1.25 | **+227** | +61 | 597 | 291 | **does not close** |
| Bigger rotors 6.5 → 7.0 m | −198 | −55 | 414 | — | 3,172 |
| Blades FM 0.78 + stack 1.08 | −208 | −54 | 397 | 213 | 3,163 |
| Blades + stack + **fairings** (hub spinners, blade-root and arm fairings: drag 0.9 m²) | **−322** | **−91** | 373 | 186 | **2,975** |

Two takeaways:

1. **Blade design is the biggest single lever.** Three points of hover efficiency are worth
   ~200 kg of takeoff weight. Large helicopter rotors reach FM 0.75–0.80, so 0.78 is a
   realistic target, not a stretch.
2. **The stacked rotor pair is a make-or-break item.** Tuned well, it saves ~150 kg. Tuned
   badly, the 500 km headwind case stops closing. Spacing, index (phase) angle between upper
   and lower blades, and a different collective on the lower rotor all need whirl-tower
   testing early (doc 08, WP 1).

## Other rotor changes

| Change | Effect | Recommendation |
|---|---|---|
| **Variable RPM + collective pitch** | Slowing the rotor in cruise cuts blade drag; typical rotorcraft gain 5–10 % cruise power (not in the model) | ✅ do it: the design already needs collective pitch for control |
| **Rotor shafts canted forward 3–5°** | Cabin stays level in cruise instead of nose-down, so less fuselage drag | ✅ cheap; set by cruise speed |
| Blade count (2 → 3–5 blades, same total blade area) | Efficiency roughly unchanged; quieter, smoother, smaller blade-passage vibration | ✅ 3–4 blades for noise and comfort |
| Tip speed | Lower = quieter but needs wider blades; net efficiency effect small | Choose for noise (≈ 160–180 m/s) |
| Swept / anhedral tips | Lower noise and tip losses at high advance ratio | ✅ part of blade design (the FM lever above) |
| Ducts / shrouds | Help small drone propellers a lot; at 6.5 m the duct is heavy and draggy in cruise | ❌ not at this size |
| Toroidal (loop) propellers | Mainly a noise benefit on small drones; efficiency gains unproven at this scale | ❌ research only |
| **Pusher propeller for cruise** (compound) | Rotors stay level and unloaded in forward flight; higher cruise speed and efficiency; adds a 9th propulsion unit | ⚠️ worth a trade study. Stays a wingless "special class" aircraft |
| Wing | Biggest range gain of all (L/D 10+ vs ~6) | ❌ out of scope: makes it powered-lift, a different category and design |

## Recommended rotor package

- **Design requirement:** hover figure of merit ≥ 0.78 and stack interference ≤ 1.10, proven
  on a whirl tower before the airframe is frozen.
- 3–4 blades per rotor, variable RPM + collective, swept tips, shafts canted ~4° forward.
- Hub spinners and arm fairings in the 1.2 → 0.9 m² drag budget.

Together these take the baseline from 2,946 kg to ~2,620 kg and **meet 500 km into a 25 kt
headwind at ~2,975 kg**, about the current still-air weight.
