# 11 · Reaching 500 km, and keeping it

**Status: met, with margin.** The owner made 500 km the non-negotiable goal, so the primary
design is sized to fly **500 km with full 1,400 lb payload into a 25 kt headwind**, keeping the
20-minute reserve. In still air the same aircraft flies **763 km**. All numbers:
`docs/generated/lever_studies.md` (regenerate with `python3 tools/lever_studies.py`).

## 1. What buys range, and what doesn't

Range comes from **fuel energy × efficiency ÷ (weight × drag)**.

| Lever | Effect | Evidence |
|---|---|---|
| **More fuel** (tank size) | ✅ strong | ~605 L Jet-A/SAF tank: 500 km into 25 kt |
| **Bigger rotors** | ✅ strong | 7.0 → 7.5 m: −234 kg MTOW, −72 kg fuel |
| **Better blades / tuned rotor stack** | ✅ strong | Blades 0.75 → 0.78: −269 kg; tuned stack is already in the design (untuned would add 277 kg) (doc 12) |
| **Lower drag** | ✅ strong | Fairings take another ~160 kg off |
| **Wind-aware altitude choice** | ✅ strong, free | −32 % energy in the example forecast (doc 13) |
| **Lower fuel burn** (engine efficiency) | ✅ medium | The V8 burns ~10 % less per km but is heavier |
| **Lighter structure and motors** | ✅ medium | Every kg saved compounds 2–3× through sizing |
| More horsepower | ❌ none | 345 → 520 kW generator: max range 1,011 → 1,007 km; 600 kW: 982 km. The 600 kW generator is there for robustness (unlimited hover, generator redundancy), not range |
| Turbocharger | ⚠️ small | A power and altitude device, a few % fuel at most |
| Better batteries (hybrid) | ⚠️ small | The hybrid's battery is sized for power and emergencies |
| Better batteries (battery-only) | ❌ not near-term | Needs **~1,200 Wh/kg** packs (≈ 4.5× today's best) |
| Solar roof | ❌ negligible | ~0.4 % of cruise power |

Horsepower buys **stability, hover time and climb**, which is why the generator is in the
600 hp class. It doesn't buy range.

## 2. Battery-only, for reference (7.0 m rotors, still air)

| Pack energy | 270 Wh/kg (today) | 500 | 1,000 | **1,200** | 2,000 |
|---|---|---|---|---|---|
| Max range | 50 km | 162 km | 406 km | **504 km** | 896 km |

## 3. Robustness: if hardware comes in heavier than planned

Primary design with **one** item at today's typical value instead of the advanced value:

| Item at today's value | MTOW change |
|---|---|
| Structure 24 % instead of 20 % | +679 kg |
| Motors 5 kW/kg instead of 8 | +790 kg |
| Rotor figure of merit 0.72 instead of 0.75 | +446 kg |
| Drag area 2.0 m² instead of 1.2 | +514 kg |
| Battery 230 Wh/kg, 6C | +402 kg |
| Generator 2.0 kW/kg | +248 kg |
| Parachutes 2 % MTOW each | +223 kg |
| 30 min reserve | +66 kg |
| Rotor stack untuned (1.16 instead of 1.08) | +277 kg |

**Every single shortfall still closes at 500 km into 25 kt.** Watch structure weight, motor
power density and drag most closely. If two or three of these slip together, the recovery
levers are the rotor improvements in doc 12, worth −340 to −510 kg. The still-air spec (500
km, MTOW ~3,060 kg) is the fallback.

## 4. The range package (as designed)

1. Series hybrid, 600 kW-class turbogenerator (two axial-flux generators) at ~44 % cruise load.
2. 7.0 m rotors, stacked co-rotating pairs, collective pitch, variable RPM.
3. ~605 L fuel capacity (500 km into 25 kt with 20 min reserve).
4. Drag budget ≤ 1.2 m², structure ≤ 20 % MTOW, motors ≥ 8 kW/kg (SR-18).
5. Rotor targets: figure of merit ≥ 0.78, stack interference ≤ 1.08 proven on a whirl tower (doc 12, 16).
6. Wind-aware altitude and route planning in AUTO (doc 13).
