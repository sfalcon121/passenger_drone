# 11 · Reaching 500 km, and keeping it

**Status: met, with margin.** The owner made 500 km the non-negotiable goal, so the primary
design is sized to fly **500 km with full 1,400 lb payload into a 25 kt headwind**, keeping the
20-minute reserve. In still air the same aircraft flies **749 km**. All numbers:
`docs/generated/lever_studies.md` (regenerate with `python3 tools/lever_studies.py`).

## 1. What buys range, and what doesn't

Range comes from **fuel energy × efficiency ÷ (weight × drag)**.

| Lever | Effect | Evidence |
|---|---|---|
| **More fuel** (tank size) | ✅ strong | ~480 L Jet-A/SAF tank: 500 km into 25 kt |
| **Bigger rotors** | ✅ strong | 7.0 → 7.5 m: −152 kg MTOW, −45 kg fuel |
| **Better blades / tuned rotor stack / slower cruise rpm** | ✅ strong, adopted | Blades 0.75 → 0.78 and variable rpm: −304 kg, already in the design; untuned stack would add 154 kg (doc 12) |
| **Lower drag** | ✅ strong | Fairings take another ~140 kg off |
| **Wind-aware altitude choice** | ✅ strong, free | −33 % energy in the example forecast (doc 13) |
| **Lower fuel burn** (engine efficiency) | ✅ medium | The V8 burns ~10 % less per km but is heavier |
| **Lighter structure and motors** | ✅ medium | Every kg saved compounds 2–3× through sizing |
| More horsepower | ❌ none | 345 → 520 kW generator: max range 1,250 → 1,222 km; 600 kW: 1,192 km. The 600 kW generator is there for robustness (unlimited hover, generator redundancy), not range |
| Turbocharger | ⚠️ small | A power and altitude device, a few % fuel at most |
| Better batteries (hybrid) | ⚠️ small | The hybrid's battery is sized for power and emergencies |
| Better batteries (battery-only) | ❌ not near-term | Needs **~1,050 Wh/kg** packs (≈ 4× today's best) |
| Solar roof | ❌ negligible | ~0.4 % of cruise power |

Horsepower buys **stability, hover time and climb**, which is why the generator is in the
600 hp class. It doesn't buy range.

## 2. Battery-only, for reference (7.0 m rotors, still air)

| Pack energy | 270 Wh/kg (today) | 500 | 1,000 | **1,200** | 2,000 |
|---|---|---|---|---|---|
| Max range | 67 km | 196 km | 474 km | **585 km** | 1,031 km |

## 3. Robustness: if hardware comes in heavier than planned

Primary design with **one** item at today's typical value instead of the advanced value:

| Item at today's value | MTOW change |
|---|---|
| Structure 24 % instead of 20 % | +442 kg |
| Motors 5 kW/kg instead of 8 | +312 kg |
| Blades figure of merit 0.75 instead of 0.78 | +237 kg |
| Fixed rotor speed in cruise | +36 kg |
| Drag area 2.0 m² instead of 1.2 | +395 kg |
| Battery 230 Wh/kg, 6C | +289 kg |
| Generator 2.0 kW/kg | +194 kg |
| Parachutes 2 % MTOW each | +157 kg |
| 30 min reserve | +40 kg |
| Rotor stack untuned (1.16 instead of 1.08) | +154 kg |

**Every single shortfall still closes at 500 km into 25 kt.** Watch structure weight, motor
power density and drag most closely. If two or three of these slip together, the recovery
levers are the remaining items in doc 12 (best blades, 7.5 m rotors, fairings), worth about −120 to −150 kg each.

## 4. The range package (as designed)

1. Series hybrid, 600 kW-class turbogenerator (two axial-flux generators) at ~35 % cruise load.
2. 7.0 m rotors, stacked co-rotating pairs, collective pitch, improved blades (FM 0.78), rotor speed lowered in cruise.
3. ~480 L fuel capacity (500 km into 25 kt with 20 min reserve).
4. Drag budget ≤ 1.2 m², structure ≤ 20 % MTOW, motors ≥ 8 kW/kg (SR-18).
5. Rotor targets: figure of merit ≥ 0.78, stack interference ≤ 1.08 proven on a whirl tower (doc 12, 16).
6. Wind-aware altitude and route planning in AUTO (doc 13).
