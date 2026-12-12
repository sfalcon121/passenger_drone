# Open passenger multicopter: 4-seat reference design

An open-source, **pre-engineering** reference design for a 4-seat wingless passenger
multicopter (FAA "special class" rotorcraft, §21.17(b)). It gets as far as conceptual
design can go before licensed engineering, testing and the FAA take over.

> ⚠️ Nothing here is flight-qualified. Don't carry people in anything built from it.

## Result in one paragraph

**Primary design** (chosen as the most robust: sturdy, low maintenance, safest; doc 15): a 4-arm aircraft with
**two stacked, co-rotating, 7.0 m variable-pitch rotors per arm** (8 motors) and a
**series-hybrid** powertrain: a **600 kW turbogenerator with two generators**, 8 isolated
battery modules and amphibious float gear (doc 16). It closes at **MTOW ≈ 3,582 kg (7,897 lb)**
and carries **1,400 lb 500 km into a 25 kt headwind** (772 km
in still air) at 162 km/h, with a 14.3 m footprint and every requested safety system. The
generator loafs at ~49 % in cruise. That reserve gives unlimited hover on the generator alone, 13 m/s
climb, a 3,200 m hot-day hover ceiling and
fully electric quiet takeoffs and landings. It survives any single motor failure, any two on
different arms, a generator failure and a battery-string failure. **It can't survive losing
both motors on the same arm.** No 4-arm layout can; that needs design segregation plus the
parachutes, or a 6-arm layout. The **budget alternative** swaps in a 600 hp marine-duty V8
generator on the same rotor layout (3,853 kg, 754 km). Battery-only reaches ~47 km.
AUTO mode uses the wind: it picks the cruise altitude with the best winds aloft.

The **efficiency alternative** is a winged VTOL version (doc 14: tandem wings, boom-mounted
lift rotors, twin pushers). It uses 43 % less fuel and cruises at ~200 km/h, at the cost of
weight, hover time, complexity and higher design risk.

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
  13_wind_energy.md          using the wind: what works (altitude, rising air) and what doesn't
  14_tandem_quadplane.md     efficiency alternative: tandem-wing quadplane
  15_design_selection.md     why the primary is primary: robustness scorecard and ranking rule
  16_borrowed_ideas.md       eight ideas adopted from other aircraft and research, with sources
  17_performance_and_cost.md performance and prototype build cost by model
  generated/analysis_report.md   all numbers (regenerate, don't edit)
pdrone/                      Python, standard library only
  config.py        every assumption, in one place
  lp.py            small simplex LP solver
  allocation.py    rotor layouts, motor-failure survivability, allocator
  sizing.py        weight/power/energy closure, best speeds, range
  wind.py          helicopter-class wind checks
  hybrid.py        power management + 500 km mission simulation
  performance.py   payload-range, hover ceiling/endurance, climb, failures
  windops.py       wind-aware cruise altitude and rising-air planning
  quadplane.py     tandem-wing hybrid quadplane sizing and range
  cost.py          prototype build-cost estimate from the sized aircraft
  modes.py         flight-mode manager
  envelope.py      envelope protection (bank, vortex ring, ground, geofence)
  collision.py     sensor fusion + collision avoidance
  energy.py        reserves, divert / land-now decisions
  safety_systems.py  parachutes, fire bottles, flotation, solar
  interfaces.py    swappable propulsion units, FCC interface, triplex voter
tools/run_analysis.py        regenerates docs/generated/analysis_report.md
tools/lever_studies.py       regenerates docs/generated/lever_studies.md
tools/quadplane_study.py     regenerates docs/generated/quadplane_study.md
tools/cost_study.py          regenerates docs/generated/performance_and_cost.md
tests/                       75 unit tests
```

## Use

```bash
python3 -m unittest discover -s tests -t .   # run tests (~2 s)
python3 tools/run_analysis.py                # regenerate the analysis (~20 s)
```

Change an assumption in `pdrone/config.py`, re-run the analysis, and every number in the
report updates. Python 3.10+, no dependencies.

## AI assistance

A locally hosted model reviewed the sizing assumptions and red-teamed the hazard list.
Accepted and rejected points are recorded in docs 03 and 05.

## Contact and contributions

- **Questions, feedback, corrections:** open an issue on this repository. That's the way to
  reach the author.
- **Changes:** this repository is maintained by its author only and doesn't accept pull
  requests. If you spot an error, please describe it in an issue instead.
- You're free to fork and build on it under the license below.

## License

Apache License 2.0. See [LICENSE](LICENSE). Provided "as is", without warranty of any kind.
This is a conceptual design; nothing here is flight-qualified, and no one should fly in
anything built from it.
