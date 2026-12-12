# 09 · Hybrid powertrain

Implementation: `pdrone/hybrid.py` (power management + mission simulation),
`pdrone/config.py` (`Hybrid`, `GENSETS`). Numbers: `docs/generated/analysis_report.md` §5–7.

## Design principle: more than enough power

Owner decision: plenty of power in reserve. With the off-the-shelf turbogenerator idea (doc 16)
the generator is a **600 kW-class unit with two axial-flux generators (2 × 300 kW)**, and it runs at
**~35 % load in cruise**. The reserve power isn't wasted. It's what holds
the aircraft in long hovers, climbs, gusts and failures, and an engine that loafs lasts longer.

| | Minimum generator (cruise-sized) | **600 kW turbogenerator, 2 generators (primary)** |
|---|---|---|
| Generator rating | 275 kW | **600 kW (2 × 300)** |
| Engine load in cruise | 87 % | **35 %** |
| Continuous hover | ~15 min | **unlimited: hovers on the generator alone** |
| Climb rate at MTOW | ~10 m/s | **15.8 m/s** |
| One generator fails | — (single generator) | **mission continues** (300 kW vs 208 kW cruise) |
| Fully electric quiet takeoff + landing | ❌ | **✅** |
| MTOW (7.0 m rotors, all doc 16 ideas) | 2,589 kg | 3,067 kg |

The extra ~480 kg of takeoff weight buys all of that. That's a good trade for a passenger aircraft.

## Architecture: series hybrid

```
            fuel ──► ENGINE ──shaft──► 2 GENERATORS ──► rectifiers ─┐
                     (one throttle,                               │
                      steady RPM)                                 ▼
                                         ┌───────── HV DC BUS (600–900 V) ─────────┐
                                         │   bus A                       bus B      │
   4 BATTERY MODULES ◄─contactors─►──────┤                                          ├──◄─contactors─► 4 BATTERY MODULES
                                         │                                          │
                     inverter ─► motor A1U     ...  8 inverters, one per motor  ...  inverter ─► motor A4L
                     (= that motor's                                                 (+ collective-pitch actuator
                      electronic "throttle")                                            on every rotor)
   SOLAR ROOF ──MPPT──► 28 V avionics buses (+ ground charging of the HV battery)
```

- The engine never drives a rotor directly. It turns a generator at a steady, efficient
  speed, and the electricity goes to a shared DC bus.
- **Each motor has its own inverter.** That's its throttle: an electronic controller the
  flight computer updates hundreds of times per second. With the rotor's collective pitch,
  it's how the aircraft is flown. No mechanical throttle per motor is needed.
- **The battery charges and discharges on the same bus, at the same time the motors are
  powered.** When motors need less than the generator makes, the surplus charges the battery.
  When they need more, the battery adds the difference. A power-management unit sets the
  engine output to hold the battery at its target charge.
- **Eight isolated battery modules, one per motor** (doc 16, idea 2), each with its own
  contactor, fuse, fire barrier and overboard vent, tied to bus A or B. The two motors on each
  arm draw from different halves (SR-03). Modules are 35 kg / 9.5 kWh and swappable by two people.
- **Two generators on the one engine**, one feeding each bus half (doc 16, idea 1).

## How power flows in a 500 km flight (primary, `quiet_arrival` policy, simulated, still air)

| Phase | Motors need | Generator | Battery |
|---|---|---|---|
| Taxi (float-gear wheel motors) | 15 kW | 15 kW | — |
| Takeoff hover | 423 kW | 423 kW (71 %) | 0 |
| Climb | 297 kW | 297 kW | 0 |
| Cruise | 208 → 199 kW (lighter as fuel burns) | load-following, ~33–35 % | held full |
| Descent above 300 m | 132 kW | 132 kW | 0 |
| Descent below 300 m + landing | 132 → 374 kW | **off (quiet, no exhaust at the pad)** | +132 → +374 kW |

The generator now carries the whole flight on its own. The battery is reserved for quiet
arrivals, failures and peaks. In still air the aircraft lands with 214 kg of fuel against a
44 kg reserve: the tanks are sized for 500 km into a 25 kt headwind. A complete engine stop
at any point still leaves the battery able to reach a landing site (minimum margin 26 kWh).

## Power-management policies

| Policy | What it does | Result |
|---|---|---|
| `safety` | Generator on from engine start to shutdown | ✅ two sources at every moment |
| `quiet_arrival` | Generator off below 300 m near the destination | ✅ ~3 min electric-only |
| `quiet` | Electric-only departure **and** arrival | ✅ ~6 min electric-only (min engine-failure margin 14.5 kWh) |

With the old cruise-sized generator, `quiet` failed. The 600 hp class has enough spare power
to refill the battery after an electric departure.

## Failure tolerance of the powertrain

| Failure | What happens | Status |
|---|---|---|
| One of the two generators fails | Other generator (300 kW) holds cruise (208 kW); battery covers hover | ✅ mission continues |
| Engine stops (both generators) | Battery alone flies to the nearest site (≤ 15 km with 30 km site spacing) and lands | ✅ simulated over the full mission |
| One battery module lost or overheating | Isolated; generator + 7 modules = 1,133 kW vs 424 kW hover | ✅ sized in (`Battery.n_strings = 8`) |
| One HV bus half lost | Takes one motor from each affected arm; allocation covers it | ✅ if buses are split per SR-03 |
| Fuel exhaustion | Same as generator failure, plus energy alerts long before | ✅ `energy.py` |

---

## Engine choice: turboshaft vs. a 600 hp V8

Both fit the same bus interface, so they're **interchangeable** in the UR-10 sense.
`with_genset(design, "turboshaft_600")` (primary) or `with_genset(design, "v8_600")` (budget).

### Model result (both sized for 500 km into 25 kt, full payload, all doc 16 ideas)

| | **Primary: 600 kW turboshaft generator** | Budget: 600 hp V8 |
|---|---|---|
| Rotors | 7.0 m | 7.0 m (same layout) |
| MTOW | **3,067 kg (6,762 lb)** | 3,379 kg (7,449 lb) |
| Generator system mass / rating | 254 kg / 600 kW | 501 kg / 425 kW |
| Cruise load on engine | 35 % | 55 % |
| Fuel capacity | 384 kg Jet-A/SAF (480 L) | 314 kg gasoline (424 L) |
| Range, full payload, still air / 25 kt headwind | **749 / 535 km** | 739 / 527 km |
| Continuous hover | **unlimited** | 39 min |
| Climb at MTOW | **15.8 m/s** | 10.5 m/s |
| One generator fails | **mission continues** | diverts (212 kW vs 234 kW cruise) |
| Footprint | 14.3 m | 14.3 m |

The V8 can't reach the 600 kW class at a sensible weight, so it stays at 425 kW. That's
another reason it's the budget option. It needs 7.0 m rotors; at 6.5 m or smaller it doesn't
close. Its structure, motors and battery are scaled up for its extra engine weight.

### Which engines hold ~600 hp for hours?

What matters is a **continuous** rating, not a peak one. A car rated "600 hp" makes that for
seconds. Holding it for a 3-hour flight is a different engine.

| Class | Examples (verify specs with manufacturer) | Continuous 600 hp? | Weight | Notes |
|---|---|---|---|---|
| **Helicopter turboshaft** | Larger Rolls-Royce M250 variants (~600+ shp), Safran Arrius 2 class | **Yes, designed for it** | **~100–150 kg bare** | Certified, smooth, jet fuel. Burns ~30 % more fuel than a piston. Expensive new; overhauled units exist |
| Marine-duty gasoline V8 | Large-displacement marine sterndrive/inboard engines (Mercury Racing, Ilmor class) | Closer: marine engines run at high load for hours | ~350–450 kg with cooling | Recreational marine ratings still limit time at full throttle; check the duty-cycle rating |
| Aluminum supercharged/turbo car V8 | GM LT4/LSA, Ford 6.2 L / 5.2 L builds | **No** (peak rating). OK at ~60–65 % for long periods if built for it | ~230–300 kg dressed | The lightest piston route; durability at sustained load must be proven on a dyno |
| Marine/industrial diesel | 8–9 L inline-6 marine diesels with continuous ratings | Yes | 700–900 kg | Far too heavy: the aircraft doesn't close |

**Answer:** the engine type built to *maintain* this power is the **helicopter turboshaft**,
and turbogenerators built on one exist (e.g. Safran TG600, 600 kW). At ~35 % cruise load
it's loafing, as intended. The best vehicle engine is a **marine-duty V8 in
the 600 hp class**. It's heavier, so it works at ~73 % load and burns ~10 % less fuel per km.

### V8 engineering issues (budget alternative)

| Issue | Why it matters | Direction |
|---|---|---|
| Continuous duty | Aviation runs 60–75 % for hours; cars average 10–30 % | Marine-duty or forged build; oil cooler, piston squirters; 100+ hour dyno endurance run at the flight profile before flying |
| Cooling | ~300 kW of waste heat at low airspeed (hover) | Radiator with electric fans sized for a hot-day hover; adds drag (~0.1 m²) |
| Vibration | Piston engine shakes a light airframe | Elastomeric isolation mounts, torsional damper to the generator |
| Single ECU / ignition / fuel pump | Single points of failure | Dual ECU, dual coils, dual fuel pumps (the battery covers an engine stop regardless) |
| Gasoline fire risk | More volatile than Jet-A | Crash-resistant fuel bladders, firewall, engine-bay fire bottles |
| No gearbox needed | — | Generator designed for engine RPM (3,000–4,000 rpm), coupled to the crank. Avoids the reduction-gearbox failures common in car-engine aircraft conversions |
| Turbo | Keeps power at altitude, small fuel saving | Good addition, but it adds heat and one more thing to fail |
| Certification | Car engines have no FAA engine type certificate | Fine for experimental and prototype flying; very hard for a type certificate. The turboshaft is the easier certified path |

### Recommendation

- **Primary design (most robust; certification path):** 600 kW-class turbogenerator with two
  generators.
- **Budget alternative (low-cost prototype / experimental):** marine-duty 600 hp V8, same
  7.0 m rotor layout.
