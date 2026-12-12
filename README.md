# Open passenger multicopter: 4-seat reference design

An open-source, **pre-engineering** reference design for a 4-seat wingless passenger
multicopter (FAA "special class" rotorcraft, §21.17(b)). It gets as far as conceptual
design can go before licensed engineering, testing and the FAA take over.

> ⚠️ Nothing here is flight-qualified. Don't carry people in anything built from it.

## Result in one paragraph

A 4-arm aircraft with **two stacked, co-rotating, 6.5 m variable-pitch rotors per arm**
(8 motors) and a **series-hybrid** powertrain closes at **MTOW ≈ 2,946 kg (6,495 lb)**. It
carries **1,400 lb payload 538 km** at 162 km/h, with a 13.3 m footprint and every requested
safety system. The generator is in the **600 hp class and loafs at ~59 % in cruise**. That
reserve gives ~35 min continuous hover, 11 m/s climb, a 3,500 m hot-day hover ceiling and
fully electric quiet takeoffs and landings. It survives any single motor failure, any two on
different arms, a generator failure and a battery-string failure. **It can't survive losing
both motors on the same arm.** No 4-arm layout can; that needs design segregation plus the
parachutes, or a 6-arm layout. A 600 hp V8 generator works as an alternative with 7.0 m
rotors. Battery-only reaches ~37 km.

## Layout

```
README.md
docs/
  01_regulatory_basis.md     FAA path, how the design maps to eVTOL criteria
  02_requirements.md         user requirements UR-01..12 with status, derived SR-01..14
  03_feasibility.md          headline findings, assumption sets, model limits
  04_configuration.md        the aircraft, equipment, open-source toolchain
  05_safety_fha.md           35-item functional hazard assessment
  06_flight_modes.md         AUTO / MANUAL / FREESTYLE behavior
  07_interfaces_icd.md       swappable motor & flight-computer interfaces
  08_engineering_handoff.md  decisions, work packages, next steps
  09_hybrid_powertrain.md    series hybrid, power management, turboshaft vs. V8
  10_capabilities.md         what the aircraft can do and survive
  11_path_to_500km.md        what buys range, battery-only requirements, robustness
  12_rotor_efficiency.md     rotor/propeller changes for range and efficiency
  generated/analysis_report.md   all numbers (regenerate, don't edit)
pdrone/                      Python, standard library only
  config.py        every assumption, in one place
  lp.py            small simplex LP solver
  allocation.py    rotor layouts, motor-failure survivability, allocator
  sizing.py        weight/power/energy closure, best speeds, range
  wind.py          helicopter-class wind checks
  hybrid.py        power management + 500 km mission simulation
  performance.py   payload-range, hover ceiling/endurance, climb, failures
  modes.py         flight-mode manager
  envelope.py      envelope protection (bank, vortex ring, ground, geofence)
  collision.py     sensor fusion + collision avoidance
  energy.py        reserves, divert / land-now decisions
  safety_systems.py  parachutes, fire bottles, flotation, solar
  interfaces.py    swappable propulsion units, FCC interface, triplex voter
tools/run_analysis.py        regenerates docs/generated/analysis_report.md
tests/                       55 unit tests
```

## Use

```bash
python3 -m unittest discover -s tests -t .   # run tests (~2 s)
python3 tools/run_analysis.py                # regenerate the analysis (~20 s)
```

Change an assumption in `pdrone/config.py`, re-run the analysis, and every number in the
report updates. Python 3.10+, no dependencies.

## AI assistance

The local `drone` model (llama-swap) reviewed the sizing assumptions and red-teamed the
hazard list. Accepted and rejected points are recorded in docs 03 and 05.
