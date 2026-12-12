# 14 · Tandem-wing hybrid quadplane (efficiency alternative)

**Status:** efficiency alternative. The primary design is the wingless multicopter, chosen
as the most robust (doc 15).

A winged VTOL version of the aircraft: rotors for takeoff and landing, wings in cruise.
Model: `pdrone/quadplane.py`. Numbers: `docs/generated/quadplane_study.md` (regenerate with
`python3 tools/quadplane_study.py`). Sized like the multicopter: 1,400 lb, 500 km into a
25 kt headwind, 20 min reserve, 600 hp-class turboshaft generator.

## Configuration

```
                 ( 7 m )                         ( 7 m )         <- front lift pods (stacked pair each)
                    \                               /
   ==========[ boom ]======== FRONT WING ======[ boom ]==========   16 m span
                    |        ┌─────────┐        |
                    |        │ cabin   │        |
                    |        │ 2 × 2   │        |
                    |        └─────────┘        |
   ==========[ boom ]======== REAR WING =======[ boom ]==========   16 m span
                    |  pusher                pusher |
                 ( 7 m )                         ( 7 m )         <- rear lift pods
                          14.3 m long × 16.7 m wide
```

- **Tandem wings.** Front and rear wings of equal 16 m span share the lift (34 m² total,
  aspect ratio 15). The center of gravity can sit anywhere between them, which handles
  1,400 lb of passengers and baggage far better than a flying wing.
- **Two booms**, one each side of the cabin, join the wings and carry the lift system:
  **4 stacked co-rotating rotor pairs (8 motors)** in a rectangle, one pod ahead of the front
  wing and one behind the rear wing on each boom. In cruise the rotors stop and lock fore-aft
  to cut drag.
- **Two electric pushers** at the rear-wing/boom junctions. Either one alone can hold cruise.
- **Same systems as the multicopter:** series hybrid (600 kW, 2 generators), 8 battery modules, triplex fly-by-wire,
  2 parachutes, floats, 2 fire bottles per motor (10 motors), collision avoidance, wheels,
  three flight modes.

## What makes it different from the Super Stingray it was inspired by

| | Super Stingray (Flightory hobby kit) | This design |
|---|---|---|
| Wing | single flying wing, reflexed airfoil | tandem wing, two lifting surfaces |
| Fuselage | none | 4-seat cabin |
| Lift system | 4 single motors on the wing | 8 motors: 4 stacked co-rotating pairs on two booms |
| Cruise thrust | 1 pusher | 2 pushers, either can fail |
| Power | battery | series hybrid, 600 hp-class generator |
| Failure tolerance | none required | any 2 lift motors on different pods |
| Scale | 1.1 m span, 2 kg | 16 m span, 3.5 t |

No dimensions, airfoils or data from the Stingray are used. The quadplane *concept*
(lift + cruise) is general aeronautical practice and nobody's property. The specific
arrangement and integration here are this project's. Before any commercial use, get a patent
freedom-to-operate search: Joby, Archer, Wisk, Beta and others hold many eVTOL patents.

## Result vs. the wingless multicopter

| | Wingless multicopter | Tandem-wing quadplane |
|---|---|---|
| Takeoff weight | **3,371 kg** | 3,497 kg |
| Fuel for the mission | 484 kg | **286 kg (−41 %)** |
| Cruise speed | 162 km/h | **199 km/h** |
| Engine load in cruise | 44 % | **32 %** |
| Cruise lift-to-drag | 6.1 | **12.6** |
| Continuous hover | **unlimited** | unlimited |
| Climb at full weight | **14.3 m/s** | 5.7 m/s |
| Range, design tanks, still air / 25 kt | **763** / **545 km** | 687 / 517 km |
| Glide with total power loss | none | **11 : 1** |
| Footprint | **14.3 × 14.3 m** | 14.3 × 16.7 m |
| Lift motors running | whole flight | **~3 % of the flight** |
| FAA category | special-class rotorcraft | powered-lift (SFAR / AC 21.17-4 path) |
| Sensitivity to estimate errors | moderate (biggest risk: the rotor stack) | **high**: heavier wings alone add ~455 kg; all five pessimistic cases together: 4,951 kg |

## Reading the result

- **Efficiency:** the quadplane clearly wins: 41 % less fuel, the engine loafing at 32 %.
- **Range:** both meet the 500 km-into-25 kt design point. The multicopter shows more
  still-air range only because it carries bigger tanks. Fuel for fuel, the quadplane goes ~1.6×
  further.
- **Performance:** split. The quadplane is faster and can glide. The multicopter hovers without
  limit, climbs over twice as fast and fits a smaller pad.
- **Longevity:** the quadplane's lift motors work only ~2 % of the flight, and its generator
  runs lighter.
- **Risk:** the quadplane is more complex (wings, transitions, pushers) and much more
  sensitive to the wing weight and drag the engineers actually achieve (+1,338 kg if all five
  pessimistic cases happen together).
- **V8 budget version:** doesn't suit the quadplane (4,078 kg). The V8 stays the budget
  option for the multicopter.

## Open engineering items specific to the quadplane

1. Transition (rotor-borne ↔ wing-borne) control laws, and stall protection in transition.
2. Tandem-wing aerodynamics: downwash of the front wing on the rear, pitch stability, flaps.
3. Wing structure at aspect ratio 15: the single most sensitive mass item.
4. Rotor-wake download on the wings in hover (6 % assumed).
5. Stopped-rotor locking and drag, and blade loads in edgewise flow during transition.
6. Powered-lift certification basis and pilot rating.
