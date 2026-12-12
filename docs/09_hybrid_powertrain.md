# 09 · Hybrid powertrain

Implementation: `pdrone/hybrid.py` (power management + mission simulation),
`pdrone/config.py` (`Hybrid`, `GENSETS`). Numbers: `docs/generated/analysis_report.md` §5–7.

## Design principle: more than enough power

Owner decision: the generator is rated in the **600 hp class (~425 kW electrical)** and
normally runs at **~60 % load in cruise**. The reserve power isn't wasted. It's what holds
the aircraft in long hovers, climbs, gusts and failures, and an engine that loafs lasts longer.

| | Minimum generator (cruise-sized) | **600 hp-class generator (baseline)** |
|---|---|---|
| Generator rating | 261 kW | **425 kW** |
| Engine load in cruise | 87 % | **59 %** |
| Continuous hover | ~13 min | **~35 min** |
| Climb rate at MTOW | ~7.6 m/s | **11.1 m/s** |
| Hot-day hover ceiling | ~1,500 m | **~3,500 m** |
| Fully electric quiet takeoff + landing | ❌ not enough recharge power | **✅** |
| MTOW (6.5 m rotors) | 2,724 kg | 2,946 kg |

The extra ~220 kg of takeoff weight buys all of that. That's a good trade for a passenger aircraft.

## Architecture: series hybrid

```
            fuel ──► ENGINE ──shaft──► GENERATOR ──► rectifier ──┐
                     (one throttle,                               │
                      steady RPM)                                 ▼
                                         ┌───────── HV DC BUS (600–900 V) ─────────┐
                                         │   bus A                       bus B      │
   BATTERY STRING 1 ◄──contactor──►──────┤                                          ├──◄──contactor──► BATTERY STRING 2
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
- **Two independent battery strings** on two bus halves. The two motors on each arm draw from
  different halves (SR-03).

## How power flows in a 500 km flight (baseline, `quiet_arrival` policy, simulated)

| Phase | Motors need | Generator | Battery |
|---|---|---|---|
| Taxi (wheel motors) | 15 kW | 15 kW | — |
| Takeoff hover | 495 kW | 425 kW (full) | +70 kW |
| Climb | 353 kW | 353 kW | 0 |
| Cruise | 250 → 233 kW (lighter as fuel burns) | load-following, ~55–59 % | held at ~98 % |
| Descent above 300 m | 174 kW | 174 kW | 0 |
| Descent below 300 m + landing | 174 → 423 kW | **off (quiet, no exhaust at the pad)** | +174 → +423 kW |

Result: lands with 61 kg fuel against a 38 kg reserve. At no point would a generator failure
leave the battery unable to reach a landing site (minimum margin 17.7 kWh).

## Power-management policies

| Policy | What it does | Result |
|---|---|---|
| `safety` | Generator on from engine start to shutdown | ✅ two sources at every moment |
| `quiet_arrival` | Generator off below 300 m near the destination | ✅ ~3 min electric-only |
| `quiet` | Electric-only departure **and** arrival | ✅ ~6 min electric-only (min generator-failure margin 6.6 kWh) |

With the old cruise-sized generator, `quiet` failed. The 600 hp class has enough spare power
to refill the battery after an electric departure.

## Failure tolerance of the powertrain

| Failure | What happens | Status |
|---|---|---|
| Generator / engine stops | Battery alone flies to the nearest site (≤ 15 km with 30 km site spacing) and lands | ✅ simulated over the full mission |
| One battery string lost | Generator + other string = 767 kW vs 495 kW hover | ✅ sized in (`Battery.n_strings`) |
| One HV bus half lost | Takes one motor from each affected arm; allocation covers it | ✅ if buses are split per SR-03 |
| Fuel exhaustion | Same as generator failure, plus energy alerts long before | ✅ `energy.py` |

---

## Engine choice: turboshaft vs. a 600 hp V8

Both fit the same bus interface, so they're **interchangeable** in the UR-10 sense.
`with_genset(design, "turboshaft_600")` or `with_genset(design, "v8_600")`.

### Model result

| | **A: 600 shp turboshaft, 6.5 m rotors (baseline)** | B: 600 hp V8, 7.0 m rotors |
|---|---|---|
| MTOW | **2,946 kg (6,495 lb)** | 3,333 kg (7,350 lb) |
| Generator system mass | 170 kg | 472 kg |
| Cruise load on engine | 59 % | 63 % |
| Fuel for 500 km | 356 kg Jet-A (445 L) | 279 kg gasoline (378 L) |
| Range with full payload | 538 km | 526 km |
| Continuous hover | 35 min | 21 min |
| Climb at MTOW | 11.1 m/s | 9.8 m/s |
| Footprint | 13.3 m | 14.3 m |

The V8 doesn't close with 6.0 m rotors, and at 6.5 m it's heavy (3,575 kg). It needs 7.0 m
rotors to carry its extra ~300 kg of engine.

### Which engines hold ~600 hp for hours?

What matters is a **continuous** rating, not a peak one. A car rated "600 hp" makes that for
seconds. Holding it for a 3-hour flight is a different engine.

| Class | Examples (verify specs with manufacturer) | Continuous 600 hp? | Weight | Notes |
|---|---|---|---|---|
| **Helicopter turboshaft** | Larger Rolls-Royce M250 variants (~600+ shp), Safran Arrius 2 class | **Yes, designed for it** | **~100–150 kg bare** | Certified, smooth, jet fuel. Burns ~30 % more fuel than a piston. Expensive new; overhauled units exist |
| Marine-duty gasoline V8 | Large-displacement marine sterndrive/inboard engines (Mercury Racing, Ilmor class) | Closer: marine engines run at high load for hours | ~350–450 kg with cooling | Recreational marine ratings still limit time at full throttle; check the duty-cycle rating |
| Aluminum supercharged/turbo car V8 | GM LT4/LSA, Ford 6.2 L / 5.2 L builds | **No** (peak rating). OK at ~60–65 % for long periods if built for it | ~230–300 kg dressed | The lightest piston route; durability at sustained load must be proven on a dyno |
| Marine/industrial diesel | 8–9 L inline-6 marine diesels with continuous ratings | Yes | 700–900 kg | Far too heavy: the aircraft doesn't close |

**Answer to your question:** the engine type built to *maintain* ~600 hp is the
**helicopter turboshaft**. At 59 % cruise load it's loafing, as you intended. If you want a
vehicle engine, the best fit is a **marine-duty V8 in the 600 hp class**. It's heavier, so it
needs the 7.0 m rotors (Variant B), but it saves ~20 % fuel.

### V8 engineering issues (if you choose Variant B)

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

- **Baseline / certification path:** 600 shp-class turboshaft (Variant A).
- **Low-cost prototype / experimental:** marine-duty 600 hp V8 with 7.0 m rotors (Variant B).
