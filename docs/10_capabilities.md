# 10 · What the aircraft can do

**Primary design** = 600 shp-class turboshaft generator, 7.0 m rotors: chosen for the best
efficiency, performance and range. **Budget alternative** = 600 hp marine-duty V8 generator
on the same 7.0 m rotor layout, with structure and motors scaled for its extra weight.
Both are sized to fly **500 km with full payload into a 25 kt headwind**. Values come from
`docs/generated/analysis_report.md` §7 and are conceptual estimates (±15–25 %).

## Mission

| | Primary (turboshaft) | Budget (V8) |
|---|---|---|
| Seats / payload | 4 / 1,400 lb (635 kg) | same |
| Max takeoff weight | **3,172 kg (6,994 lb)** | 3,708 kg (8,174 lb) |
| Range, full payload, still air | **770 km (416 nm)** | 757 km (409 nm) |
| Range, full payload, 25 kt headwind | **550 km** | 540 km |
| Range, pilot only | 982 km | 946 km |
| Endurance (loiter) | 4.8 h at 125 km/h | 4.7 h at 134 km/h |
| Cruise speed | 162 km/h (87 kt) | 162 km/h |
| Engine load in cruise | ~60 % | ~73 % |
| Climb rate at MTOW | **10.4 m/s (2,050 ft/min)** | 8.8 m/s |
| Continuous hover | **~28 min** | ~14 min |
| Hover ceiling, standard day | ~3,900 m (12,900 ft) | ~2,500 m (8,300 ft) |
| Hover ceiling, hot day (ISA+20 °C) | ~3,200 m (10,600 ft) | ~1,800 m (6,000 ft) |
| Wind for takeoff/landing | 35 kt any direction + 15 kt gust | same |
| Electric-only (quiet) takeoff and landing | yes | yes |
| Fuel capacity | Jet-A, ~608 L | gasoline, ~588 L |
| Footprint | 14.3 m square | 14.3 m square |

### Payload vs. range (primary, full fuel, still air)

| Payload | 0 kg | 150 kg | 300 kg | 450 kg | 635 kg (max) |
|---|---|---|---|---|---|
| Range | 1,025 km | 955 km | 892 km | 835 km | 770 km |

## Why the turboshaft is primary

It wins on everything except fuel per kilometre. It's 536 kg lighter, hovers twice as long,
climbs faster, hovers ~1,400 m higher on a hot day and flies further. The V8 burns ~10 %
less fuel and costs far less to buy and maintain, which makes it the budget alternative.

## What it survives

| Event | Outcome |
|---|---|
| Any 1 motor fails | Continues, lands normally (8/8 cases controllable) |
| Any 2 motors on different arms fail | Controlled hover and landing (24/24 cases) |
| Both motors on one arm fail | **Not controllable**: parachutes. Prevented by design segregation (SR-03) |
| Engine/generator stops | Battery-only flight to the nearest site and landing (≥ 17.6 kWh margin all mission) |
| One battery string fails | Generator + other string (774 kW) hold a 514 kW hover; lands normally |
| Fire in a motor nacelle | Motor isolated, 2 extinguisher shots, flies on 7 motors |
| Fuel low / headwind | Energy management diverts or lands with reserve intact |
| Traffic / obstacle | Automatic avoidance (AUTO, MANUAL); warning (FREESTYLE) |
| Water landing | Floats (4.0 m³ buoyancy), exits usable on water |
| Catastrophic event above ~60 m | Two ballistic parachutes, 7.5 m/s descent (10.6 m/s on one) |

## Wind as a resource (doc 13)

AUTO mode picks the cruise altitude with the best wind from the forecast. In the example
forecast that saves 32 % of the trip's energy. It also credits rising air along the route:
a 2 m/s updraft cuts cruise power by ~27 % while the aircraft is in it.

## What it can't do (honest limits)

- **Unlimited hover at full weight:** ~28 min at a time (more at lighter weights).
- **Battery-only operation:** ~50 km. Battery-only 500 km needs ~1,200 Wh/kg packs.
- **Known icing:** not designed for it.
- **Small landing spots:** needs a ~15 × 15 m clear area plus margins (vertiport standard).
- **Fast flight:** capped at 162 km/h. Wingless rotors become inefficient and rough above that.
- **Survive same-arm double motor loss:** needs the 6-arm alternative.

## Missions it suits

Regional air taxi (city-to-city 500 km in any reasonable wind), island and coastal hops (floats,
parachutes), remote-site access without runways, mountain and hot-day operations, medical
transfer between hospitals with helipads, and private ownership under experimental rules during
development.
