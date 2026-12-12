# 09 · Hybrid powertrain

Implementation: `pdrone/hybrid.py` (power management + mission simulation),
`pdrone/config.py` (`Hybrid`, `GENSETS`). Numbers: `docs/generated/analysis_report.md` §5–7.

## Design principle: more than enough power

Owner decision: the generator is rated in the **600 hp class (~425 kW electrical)** and
normally runs at **~60 % load in cruise**. The reserve power isn't wasted. It's what holds
the aircraft in long hovers, climbs, gusts and failures, and an engine that loafs lasts longer.

| | Minimum generator (cruise-sized) | **600 hp-class generator (primary)** |
|---|---|---|
| Generator rating | 263 kW | **425 kW** |
| Engine load in cruise | 87 % | **60 %** |
| Continuous hover | ~12 min | **~28 min** |
| Climb rate at MTOW | ~7 m/s | **10.4 m/s** |
| Hot-day hover ceiling | ~1,500 m | **~3,200 m** |
| Fully electric quiet takeoff + landing | ❌ not enough recharge power | **✅** |
| MTOW (7.0 m rotors, 500 km into 25 kt) | 2,926 kg | 3,172 kg |

The extra ~250 kg of takeoff weight buys all of that. That's a good trade for a passenger aircraft.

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

## How power flows in a 500 km flight (primary, `quiet_arrival` policy, simulated, still air)

| Phase | Motors need | Generator | Battery |
|---|---|---|---|
| Taxi (wheel motors) | 15 kW | 15 kW | — |
| Takeoff hover | 514 kW | 425 kW (full) | +89 kW |
| Climb | 364 kW | 364 kW | 0 |
| Cruise | 252 → 237 kW (lighter as fuel burns) | load-following, ~55–60 % | held at ~98 % |
| Descent above 300 m | 176 kW | 176 kW | 0 |
| Descent below 300 m + landing | 176 → 443 kW | **off (quiet, no exhaust at the pad)** | +176 → +443 kW |

In still air it lands with 186 kg of fuel against a 38 kg reserve: the tanks are sized for
500 km into a 25 kt headwind. At no point would a generator failure leave the battery unable to
reach a landing site (minimum margin 17.6 kWh).

## Power-management policies

| Policy | What it does | Result |
|---|---|---|
| `safety` | Generator on from engine start to shutdown | ✅ two sources at every moment |
| `quiet_arrival` | Generator off below 300 m near the destination | ✅ ~3 min electric-only |
| `quiet` | Electric-only departure **and** arrival | ✅ ~6 min electric-only (min generator-failure margin 6.0 kWh) |

With the old cruise-sized generator, `quiet` failed. The 600 hp class has enough spare power
to refill the battery after an electric departure.

## Failure tolerance of the powertrain

| Failure | What happens | Status |
|---|---|---|
| Generator / engine stops | Battery alone flies to the nearest site (≤ 15 km with 30 km site spacing) and lands | ✅ simulated over the full mission |
| One battery string lost | Generator + other string = 774 kW vs 514 kW hover | ✅ sized in (`Battery.n_strings`) |
| One HV bus half lost | Takes one motor from each affected arm; allocation covers it | ✅ if buses are split per SR-03 |
| Fuel exhaustion | Same as generator failure, plus energy alerts long before | ✅ `energy.py` |

---

## Engine choice: turboshaft vs. a 600 hp V8

Both fit the same bus interface, so they're **interchangeable** in the UR-10 sense.
`with_genset(design, "turboshaft_600")` (primary) or `with_genset(design, "v8_600")` (budget).

### Model result (both sized for 500 km into 25 kt, full payload)

| | **Primary: 600 shp turboshaft** | Budget: 600 hp V8 |
|---|---|---|
| Rotors | 7.0 m | 7.0 m (same layout) |
| MTOW | **3,172 kg (6,994 lb)** | 3,708 kg (8,174 lb) |
| Generator system mass | 170 kg | 472 kg |
| Cruise load on engine | 60 % | 73 % |
| Fuel capacity | 486 kg Jet-A (608 L) | 435 kg gasoline (588 L) |
| Range, full payload, still air / 25 kt headwind | **770 / 550 km** | 757 / 540 km |
| Continuous hover | **28 min** | 14 min |
| Climb at MTOW | **10.4 m/s** | 8.8 m/s |
| Hot-day hover ceiling | **~3,200 m** | ~1,800 m |
| Footprint | 14.3 m | 14.3 m |

The V8 version needs 7.0 m rotors: at 6.5 m or smaller it doesn't close for this mission.
Its structure, motors and battery are scaled up for its extra ~300 kg of engine. That's why
the two share a rotor layout but not exact parts.

### Which engines hold ~600 hp for hours?

What matters is a **continuous** rating, not a peak one. A car rated "600 hp" makes that for
seconds. Holding it for a 3-hour flight is a different engine.

| Class | Examples (verify specs with manufacturer) | Continuous 600 hp? | Weight | Notes |
|---|---|---|---|---|
| **Helicopter turboshaft** | Larger Rolls-Royce M250 variants (~600+ shp), Safran Arrius 2 class | **Yes, designed for it** | **~100–150 kg bare** | Certified, smooth, jet fuel. Burns ~30 % more fuel than a piston. Expensive new; overhauled units exist |
| Marine-duty gasoline V8 | Large-displacement marine sterndrive/inboard engines (Mercury Racing, Ilmor class) | Closer: marine engines run at high load for hours | ~350–450 kg with cooling | Recreational marine ratings still limit time at full throttle; check the duty-cycle rating |
| Aluminum supercharged/turbo car V8 | GM LT4/LSA, Ford 6.2 L / 5.2 L builds | **No** (peak rating). OK at ~60–65 % for long periods if built for it | ~230–300 kg dressed | The lightest piston route; durability at sustained load must be proven on a dyno |
| Marine/industrial diesel | 8–9 L inline-6 marine diesels with continuous ratings | Yes | 700–900 kg | Far too heavy: the aircraft doesn't close |

**Answer:** the engine type built to *maintain* ~600 hp is the **helicopter turboshaft**. At
~60 % cruise load it's loafing, as intended. The best vehicle engine is a **marine-duty V8 in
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

- **Primary design (best efficiency, performance and range; certification path):** 600
  shp-class turboshaft.
- **Budget alternative (low-cost prototype / experimental):** marine-duty 600 hp V8, same
  7.0 m rotor layout.
