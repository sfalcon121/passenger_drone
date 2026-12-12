# 11 · What it takes to reach 500 km, and keep it

**Status: the baseline meets 500 km.** The hybrid baseline (600 shp-class turboshaft
generator, 6.5 m rotors) flies **538 km with full 1,400 lb payload, in still air, and lands
with the 20-minute reserve intact**. The simulated mission confirms it, landing with 56 kg of
fuel against a 38 kg reserve.

So the question becomes how to make 500 km *robust*: in wind, with real (heavier) hardware,
and as the aircraft ages. Source: lever studies run with `pdrone.sizing`.

## 1. Which levers actually add range

Range comes from **fuel energy × efficiency ÷ (weight × drag)**. Power does not add range.

| Lever | Effect on range | Why |
|---|---|---|
| **More fuel** | ✅ strong | The direct one. Costs MTOW: each extra 100 km ≈ +60–80 kg fuel plus structure |
| **Lower fuel burn** (better engine efficiency) | ✅ strong | A recuperated turbine at 0.33 kg/kWh saves ~20 % fuel. The V8 at 0.29 saves more fuel but is heavier |
| **Bigger rotors** | ✅ strong | Lower disk loading: less power everywhere. 6.5 → 7.0 m drops MTOW ~200 kg |
| **Lower drag** | ✅ strong | Cruise power is mostly drag. 1.2 → 0.9 m² saves ~300 kg MTOW in the headwind case |
| **Lighter structure / motors** | ✅ medium | Every kg saved compounds ~2–3× through the sizing loop |
| More horsepower / bigger engine | ❌ none | 345 → 520 kW generator: max range unchanged (743 km). 600 kW: slightly less (heavier) |
| Turbocharger | ⚠️ small | Keeps power at altitude and improves fuel burn a few % on a piston engine. It's a power device, not a range device |
| Better batteries (hybrid) | ⚠️ small | In the hybrid the battery is sized for power and emergencies, not range. Better cells save some weight |
| Better batteries (battery-only) | ❌ not near-term | Needs **~1,200 Wh/kg packs** (≈ 4.5× today's best) with 7 m rotors |
| Solar roof | ❌ negligible | ~0.4 % of cruise power |

The answer to "engine horsepower or turbos?": **horsepower buys stability, hover time and
climb** (that's why the baseline uses a 600 hp-class generator), **but not range**. Range
comes from fuel, efficiency and drag.

## 2. Battery-only: what it would take

| Pack specific energy | Max range (7.0 m rotors) |
|---|---|
| 270 Wh/kg (best today) | ~50 km |
| 500 Wh/kg (lithium-sulfur / solid-state targets) | ~140 km* |
| 1,000 Wh/kg | ~406 km |
| **1,200 Wh/kg** | **~504 km** |
| 2,000 Wh/kg | ~896 km |

\* the 500 Wh/kg figure is at 6.5 m rotors. All cases keep the 20 min reserve, 85 % usable
charge window and 80 % end-of-life capacity. Battery-only 500 km is a long-term goal, not a
design option. The hybrid is.

## 3. Making 500 km robust

### Into a 25 kt headwind (still flying 500 km over the ground)

| Option | MTOW | Fuel |
|---|---|---|
| Baseline (6.5 m, 600 shp turbine), bigger tanks | 3,664 kg | 645 kg |
| **7.0 m rotors** | **3,172 kg** | 486 kg |
| Recuperated / efficient turbine (0.33 kg/kWh) | 3,113 kg | 425 kg |
| Drag cleanup 1.2 → 0.9 m² | 3,368 kg | 543 kg |
| 600 hp V8, 7.0 m rotors | 3,708 kg | 435 kg |

Practical recommendation: **build the tanks for the headwind case, fill them for the day's
mission.** A ~650 L Jet-A tank capacity with 6.5 m rotors, or ~600 L with 7.0 m rotors, covers
500 km into 25 kt. On calm days the aircraft simply carries less fuel and is lighter.

### If hardware turns out heavier than planned

Baseline with **one** item at today's typical value instead of the advanced value:

| Item at today's value | MTOW change |
|---|---|
| Structure 24 % instead of 20 % | +531 kg |
| Motors 5 kW/kg instead of 8 | +463 kg |
| Drag area 2.0 m² instead of 1.2 | +397 kg |
| Battery 230 Wh/kg, 6C instead of 270 Wh/kg, 8C | +368 kg |
| Rotor figure of merit 0.72 instead of 0.75 | +325 kg |
| Parachutes 2 % MTOW each instead of 1.2 % | +180 kg |
| Generator 2.0 kW/kg instead of 2.5 | +152 kg |
| Reserve 30 min instead of 20 | +62 kg |

**Every single shortfall still closes at 500 km.** It only fails if almost all of them happen
together. The items to watch most closely in engineering are **structure weight, motor power
density and drag**.

## 4. Recommended range package

1. **Series hybrid with a 600 hp-class generator** (baseline). It gives stability and
   longevity, not range.
2. **6.5 m rotors**, with **7.0 m as the fallback** if weight grows. 7.0 m gives the most
   margin for the footprint cost (14.3 m vs 13.3 m).
3. **Fuel tanks sized for 500 km into 25 kt** (~650 L Jet-A at 6.5 m).
4. **Drag budget as a design requirement:** ≤ 1.2 m² equivalent flat-plate area, with
   retractable or faired gear, faired arms and a streamlined cabin.
5. **Weight budget as a design requirement:** structure ≤ 20 % MTOW, motors ≥ 8 kW/kg.
6. Prefer an **efficient (recuperated) turboshaft** if one is available in the 600 shp class.
   Otherwise the **600 hp V8 with 7.0 m rotors** trades weight for fuel economy.
