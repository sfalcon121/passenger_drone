# 10 · What the aircraft can do

Variant A (baseline) = 600 shp-class turboshaft generator, 6.5 m rotors. Variant B = 600 hp
V8 generator, 7.0 m rotors. All values are from `docs/generated/analysis_report.md` §7:
conceptual-level estimates (±15–25 %).

## Mission

| | Variant A (baseline) | Variant B (V8) |
|---|---|---|
| Seats / payload | 4 / 1,400 lb (635 kg) | same |
| Max takeoff weight | 2,946 kg (6,495 lb) | 3,333 kg (7,350 lb) |
| Range, full payload, still air | **538 km (290 nm)** | **526 km (284 nm)** |
| Range, full payload, 25 kt headwind | 384 km (500 km with bigger tanks, see doc 11) | 376 km |
| Range, pilot only | 698 km | 666 km |
| Endurance (loiter) | 3.5 h at 126 km/h | 3.5 h at 128 km/h |
| Cruise speed | 162 km/h (87 kt) | 162 km/h |
| Engine load in cruise | ~59 % | ~63 % |
| Climb rate at MTOW | 11.1 m/s (2,190 ft/min) | 9.8 m/s |
| Continuous hover | ~35 min | ~21 min |
| Hover ceiling, standard day | ~4,200 m (13,800 ft) | ~3,500 m (11,400 ft) |
| Hover ceiling, hot day (ISA+20 °C) | ~3,500 m (11,500 ft) | ~2,800 m (9,100 ft) |
| Wind for takeoff/landing | 35 kt any direction + 15 kt gust (helicopter class) | same |
| Electric-only (quiet) takeoff and landing | yes | yes |
| Fuel | Jet-A, 445 L for 500 km | gasoline, 378 L |
| Footprint | 13.3 m square | 14.3 m square |

### Payload vs. range (Variant A, full fuel)

| Payload | 0 kg | 150 kg | 300 kg | 450 kg | 635 kg (max) |
|---|---|---|---|---|---|
| Range | 731 km | 678 km | 630 km | 586 km | 538 km |

## What it survives

| Event | Outcome |
|---|---|
| Any 1 motor fails | Continues, lands normally (8/8 cases controllable) |
| Any 2 motors on different arms fail | Controlled hover and landing (24/24 cases) |
| Both motors on one arm fail | **Not controllable**: parachutes. Prevented by design segregation (SR-03) |
| Engine/generator stops | Battery-only flight to the nearest site and landing (≥ 17 kWh margin all mission) |
| One battery string fails | Generator + other string (767 kW) hold a 495 kW hover; lands normally |
| Fire in a motor nacelle | Motor isolated, 2 extinguisher shots, flies on 7 motors |
| Fuel low / headwind | Energy management diverts or lands with reserve intact |
| Traffic / obstacle | Automatic avoidance (AUTO, MANUAL); warning (FREESTYLE) |
| Water landing | Floats (3.7 m³ buoyancy), exits usable on water |
| Catastrophic event above ~60 m | Two ballistic parachutes, 7.5 m/s descent (10.6 m/s on one) |

## What it can't do (honest limits)

- **Unlimited hover at MTOW:** ~35 min at a time. 7.0 m rotors make it unlimited
  (MTOW 2,748 kg, 14.3 m footprint).
- **500 km into a strong headwind on standard tanks:** 25 kt cuts range to ~384 km. Bigger
  tanks fix it (doc 11).
- **Battery-only operation:** ~37 km. Battery-only 500 km needs ~1,200 Wh/kg packs.
- **Known icing:** not designed for it.
- **Small landing spots:** needs a ~14 × 14 m clear area plus margins (vertiport standard).
- **Fast flight:** capped at 162 km/h. Wingless rotors become inefficient and rough above that.
- **Survive same-arm double motor loss:** needs the 6-arm alternative.

## Missions it suits

Regional air taxi (city-to-city up to ~500 km), island and coastal hops (floats, parachutes),
remote-site access without runways, high-altitude and hot-day operations (3,500 m hot-day
hover ceiling), medical transfer between hospitals with helipads, and private ownership under
experimental rules during development.
