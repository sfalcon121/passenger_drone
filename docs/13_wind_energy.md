# 13 · Using the wind: recharging and performance

Owner question: can the wind against the frame be used to recharge or improve performance?
Implementation: `pdrone/windops.py`. Numbers: `docs/generated/lever_studies.md` §5.

## Short answer

**Recharging from the wind in flight: no. Using the wind for performance: yes, a lot,** by
choosing where to fly rather than by catching air with the frame.

## What doesn't work, and why

| Idea | Verdict | Why |
|---|---|---|
| Turbine or "wind catcher" on the frame to charge in flight | ❌ | The airflow is created by the aircraft's own motion. Anything that extracts energy from it adds drag, and the rotors spend more power overcoming that drag than the turbine recovers. No net gain is possible |
| Regenerative descent (rotors windmilling to charge the battery) | ❌ not worth it | Surplus power only appears in descents steeper than ~8 m/s (uncomfortable, close to vortex-ring conditions). A whole 450 m descent holds only 3.9 kWh, ~0.3 % of a trip. Normal descents already save energy by cutting generator load |
| Charging from wind on the ground with the main rotors | ❌ | The rotor disks are horizontal, so wind blows across them, not through them |
| Using the cabin/body as a lifting body | ❌ | A low-aspect body's lift-to-drag (~2–4) is worse than the rotors' (~6 at cruise), so lift from the body costs more power |
| Small deployable ground wind turbine | ⚠️ ground kit only | ~1 kW from a 1.5 m turbine in 25 kt, like the solar roof. Not worth carrying in flight; could live at a remote landing site |

## What works (implemented)

### 1. Fly at the altitude with the best wind

Wind speed and direction change with height. AUTO mode evaluates the winds-aloft forecast
for every layer, including the cost of climbing there, and picks the cheapest.
`plan_cruise_altitude()`; the pilot sees the same table as an advisory in MANUAL.

Example 500 km trip (illustrative forecast, not real data):

| Layer | Wind | Ground speed | Energy | Time |
|---|---|---|---|---|
| 150 m | 18 kt headwind | 129 km/h | 964 kWh | 3.9 h |
| 450 m | 25 kt headwind | 116 km/h | 1,081 kWh | 4.3 h |
| 900 m | 12 kt headwind | 140 km/h | 909 kWh | 3.6 h |
| **1,500 m** | **8 kt tailwind** | **177 km/h** | **736 kWh** | **2.8 h** |

**32 % less energy and 1.5 h faster** than the worst choice: roughly 45 % more range on the same fuel.

### 2. Ride rising air (ridge lift, thermals, mountain wave)

Air moving upward supplies lift for free. The rotors' power drops by weight × updraft speed
(never below 30 % of level power, so control authority stays).

| Updraft over a 100 km leg | 0 | 0.5 m/s | 1.0 m/s | 2.0 m/s |
|---|---|---|---|---|
| Energy saved | — | 7 % | 14 % | 27 % |

Practical use: route planning along ridges on the windward side, and soaring-style flight
along known lift lines. `WindLayer.updraft_mps` / `updraft_fraction` carry it in the plan.

### 3. Ram air for cooling (design feature)

In cruise, forward speed pushes air through scoops to cool the generator, battery and
motors, so the electric cooling fans can idle. Fans are only needed in hover and on the ground.
This saves several kW in cruise. Add scoops with closable doors to the cooling design (WP 5/6).

## Safety rules for wind use

- Altitude choice stays inside the envelope protection: ceiling, geofence and airspace.
- Updraft credit is only planned, never relied on: energy reserves are computed **without** it.
- Rising air near ridges comes with turbulence and downdrafts on the lee side. The planner
  must avoid lee sides (future work: terrain-aware wind model).
