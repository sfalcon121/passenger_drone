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
| Takeoff weight | **3,067 kg** | 3,431 kg |
| Fuel for the mission | 384 kg | **279 kg (−27 %)** |
| Cruise speed | 162 km/h | **199 km/h** |
| Engine load in cruise | 35 % | **31 %** |
| Cruise lift-to-drag | 6.1 | **12.6** |
| Continuous hover | **unlimited** | unlimited |
| Climb at full weight | **15.8 m/s** | 5.7 m/s |
| Range, design tanks, still air / 25 kt | **749** / **535 km** | 686 / 517 km |
| Glide with total power loss | none | **11 : 1** |
| Footprint | **14.3 × 14.3 m** | 14.3 × 16.7 m |
| Lift motors running | whole flight | **~3 % of the flight** |
| FAA category | special-class rotorcraft | powered-lift (SFAR / AC 21.17-4 path) |
| Sensitivity to estimate errors | moderate (biggest risk: the rotor stack) | **high**: heavier wings alone add ~375 kg; all five pessimistic cases together: 4,473 kg |

## Reading the result

- **Efficiency:** the quadplane clearly wins: 27 % less fuel, the engine loafing at 31 %.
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

## Wing airfoil: why not the Selig S1223 (owner question, 2026-12-12)

The wing uses a natural-laminar-flow section, 15–16 % thick (NLF(1)-0416 / NACA 63-4xx class),
with simple flaps. The model now carries a drag polar per airfoil (`pdrone/quadplane.py`,
`AIRFOILS`), so sections can be compared directly. The Selig S1223 was checked as a swap, both
on the same wing and with the wing re-sized to suit it (`docs/generated/quadplane_study.md` §6):

| Wing | Takeoff weight | Fuel per trip | Cruise L/D | Glide | Stall speed | Engine load |
|---|---|---|---|---|---|---|
| **Baseline NLF (kept)** | **3,431 kg** | **279 kg** | **12.7** | **11.3 : 1** | 108 km/h | 31 % |
| S1223, same wing | 3,849 kg (+418) | 371 kg (+33 %) | 10.9 | 10.1 : 1 | 101 km/h | 36 % |
| S1223, best re-sized wing (12 m span) | 3,538 kg (+107) | 368 kg (+32 %) | 9.6 | 9.0 : 1 | 135 km/h | 46 % |

Why it loses here:

- **It's built for a different job.** The S1223 is a high-lift section designed for slow model
  aircraft and heavy-lift competitions (Reynolds number ~200,000). Its low-drag range sits at
  lift coefficients of about 1.0–1.6. This aircraft cruises at about 0.6, where the strongly
  cambered underside separates and the section drag is about twice the NLF's.
- **Sizing the wing to suit it doesn't rescue it.** A smaller, more heavily loaded wing raises the
  cruise lift coefficient only to ~0.9, and raises the stall speed to 135 km/h, so transitions
  happen faster and with less margin.
- **Robustness costs:** a very large nose-down pitching moment (about −0.27 vs −0.08) needs a
  stiffer, heavier wing torsion box and more trim, and the thin cusped trailing edge is hard to
  build stiff and keep undamaged.
- **Uncertain data:** there are no published S1223 measurements at this wing's Reynolds number
  (~3–4 million); the values used are estimates, and they're more likely optimistic than not.

Its one real advantage, about 15 % more maximum lift without flaps, matters less here because
the lift rotors carry the aircraft at low speed. **Where the S1223 does fit:** the sub-55 lb
scale model (doc 08). Its wing flies at the low Reynolds numbers the S1223 was designed for.

## Open engineering items specific to the quadplane

1. Transition (rotor-borne ↔ wing-borne) control laws, and stall protection in transition.
2. Tandem-wing aerodynamics: downwash of the front wing on the rear, pitch stability, flaps.
3. Wing structure at aspect ratio 15: the single most sensitive mass item.
4. Rotor-wake download on the wings in hover (6 % assumed).
5. Stopped-rotor locking and drag, and blade loads in edgewise flow during transition.
6. Powered-lift certification basis and pilot rating.
