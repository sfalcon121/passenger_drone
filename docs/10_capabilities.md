# 10 · What the aircraft can do

**Primary design** = wingless multicopter, 600 kW-class turboshaft generator with two
generators, 7.0 m stacked rotors, 8 isolated battery modules, amphibious float gear: chosen as
the most robust (doc 15), with the eight adopted ideas (doc 16). **Budget alternative** = the
same layout with a 600 hp marine-duty V8 generator. Both are sized to fly **500 km with full
payload into a 25 kt headwind**. Values come from `docs/generated/analysis_report.md` §7
(conceptual estimates, ±15–25 %).

## Mission

| | Primary (turboshaft) | Budget (V8) |
|---|---|---|
| Seats / payload | 4 / 1,400 lb (635 kg) | same |
| Max takeoff weight | **3,582 kg (7,897 lb)** | 3,853 kg (8,495 lb) |
| Range, full payload, still air | **772 km (417 nm)** | 754 km (407 nm) |
| Range, full payload, 25 kt headwind | **551 km** | 539 km |
| Range, pilot only | 956 km | 926 km |
| Endurance (loiter) | 4.8 h at 126 km/h | 4.7 h at 130 km/h |
| Cruise speed | 162 km/h (87 kt) | 162 km/h |
| Engine load in cruise | **~49 %** | ~76 % |
| Climb rate at MTOW | **13.1 m/s (2,580 ft/min)** | 8.9 m/s |
| Continuous hover | **unlimited (generator alone)** | ~16 min |
| Hover ceiling (power), standard / hot day | ~5,600 / ~4,900 m* | ~3,100 / ~2,400 m* |
| Wind for takeoff/landing | 35 kt any direction + 15 kt gust | same |
| Water | **amphibious: lands on water routinely** | same |
| Electric-only (quiet) takeoff and landing | yes | yes |
| Fuel capacity | Jet-A / SAF, ~702 L | gasoline, ~606 L |
| Footprint | 14.3 m square | 14.3 m square |

\* Power-limited only. Blade stall at altitude isn't modeled, so real ceilings will be lower.

### Payload vs. range (primary, full fuel, still air)

| Payload | 0 kg | 150 kg | 300 kg | 450 kg | 635 kg (max) |
|---|---|---|---|---|---|
| Range | 992 km | 933 km | 879 km | 829 km | 772 km |

## What it survives

| Event | Outcome |
|---|---|
| Any 1 motor fails | Continues, lands normally (8/8 cases controllable) |
| Any 2 motors on different arms fail | Controlled hover and landing (24/24 cases) |
| Both motors on one arm fail | **Not controllable**: parachutes. Prevented by design segregation (SR-03) and per-motor power modules |
| One of the two generators fails | **Continues the mission**: 300 kW left vs 293 kW cruise; battery covers hover |
| Engine stops (both generators) | Battery-only flight to the nearest site and landing (≥ 26 kWh margin all mission) |
| One battery module fails or overheats | Isolated; generator + 7 modules (1,341 kW) vs 574 kW hover; lands normally |
| Fire in a motor nacelle | Motor isolated, 2 extinguisher shots, flies on 7 motors |
| Fuel low / headwind | Energy management diverts or lands with reserve intact |
| Traffic / obstacle | Automatic avoidance (AUTO, MANUAL); warning (FREESTYLE) |
| Water landing | Normal operation on amphibious floats (4.5 m³ buoyancy) |
| Catastrophic event above ~15 m (target) | Two ballistic parachutes, 7.5 m/s descent (10.6 m/s on one) |

## Wind as a resource (doc 13)

AUTO mode picks the cruise altitude with the best wind from the forecast. In the example
forecast that saves about a third of the trip's energy. It also credits rising air: a 2 m/s
updraft cuts cruise power by about a quarter while the aircraft is in it.

## What it can't do (honest limits)

- **Battery-only operation:** ~47 km. Battery-only 500 km needs ~1,200 Wh/kg packs.
- **Known icing:** not designed for it.
- **Small landing spots:** needs a ~15 × 15 m clear area plus margins (vertiport standard).
- **Fast flight:** capped at 162 km/h. Wingless rotors become inefficient and rough above that.
- **Survive same-arm double motor loss:** needs the 6-arm alternative.
- **Glide:** none; the quadplane alternative glides 11:1 (doc 14).

## Missions it suits

Regional air taxi (city-to-city 500 km in any reasonable wind), island, lake and coastal
service (amphibious), search and rescue and long hover work (unlimited hover), remote-site
access, mountain and hot-day operations, and medical transfer.
