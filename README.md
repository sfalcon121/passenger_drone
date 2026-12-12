# Passenger Drone — Pro Bono Community Build Reference

**Status:** Open conceptual reference design · Pre-engineering · Not flight-qualified · Non-commercial project intent

> ⚠️ Nothing here is flight-qualified. Do not fly passengers in anything built from this reference.

![Primary design: four-seat hybrid multicopter on amphibious floats](docs/images/primary_front.png)

<sub>Generic conceptual render built from the sizing dimensions; not an engineering model. More views
(on water, top, tandem-wing alternative) in `docs/images/`; regenerate with `tools/render_images.sh`.</sub>

## Purpose

This repository exists to keep a 4-seat hybrid passenger multicopter concept freely available
for study, simulation, and enthusiast experimentation. It is **not a product, not for sale, and
not intended for passenger operations.**

The project's pro bono purpose is simple: preserve the design as an open reference, and invite
a community of real enthusiasts to see whether a small group can build something like it for a
**sub-$65,000 raw-material cost target**. That figure is a build-challenge target for materials
and major components—not a quote, not a certification budget, and not a promise. Labor, tools,
shop space, testing, insurance, regulatory work, and contingency costs are separate.

The design is meant to be enjoyed, studied, improved, and built by people getting
together—not sold as a kit, aircraft, service, or commercial product.

## Preserved design specification

This rewrite keeps the original design targets intact:

| Item | Design target |
|---|---|
| Layout | 4-seat hybrid passenger multicopter, 4 arms |
| Rotors | Two stacked, co-rotating, variable-pitch rotors per arm; 8 motors total |
| Powertrain | Series hybrid: 600 kW turbogenerator, two axial-flux generators, 8 isolated battery modules, direct-drive axial-flux rotor motors, improved blades with variable rotor speed |
| MTOW | ≈ 3,067 kg / 6,762 lb |
| Payload and range | 1,400 lb payload for 500 km into a 25 kt headwind; 749 km still air |
| Cruise speed | 162 km/h |
| Hover | Design target: unlimited hover on generator alone; 3,200 m hot-day hover ceiling |
| Failure survivability | Single motor failure; any two motor failures on different arms; generator failure; battery-string failure |
| Known limitation | Cannot survive loss of both motors on the same arm |

These are design targets and analysis assumptions, not demonstrated or certified performance.

## The sub-$65,000 raw-material challenge

The goal is to see who can make something like this for under $65,000 in raw materials and
major components, using volunteer labor, shared tools, donated shop time, and community
collaboration.

To keep the pro bono intent clear:

- **No sale of the design as a product.** No one is authorized to sell this aircraft, a kit, or
  a build service as an official project offering.
- **No paid endorsement.** The project name and repository should not imply that a builder,
  supplier, or aircraft is endorsed by the project.
- **Public cost tracking.** Builders are encouraged to publish a bill of materials, receipts
  where appropriate, substitutions, and cost assumptions.
- **Volunteer and shared-labor model.** The challenge assumes people working together, not a
  commercial manufacturing operation.
- **Safety first.** Any build should begin with uncrewed, tethered, or ground testing only.
  Passenger flight is outside the project's intent and is not supported by this reference design.

**Why the target is so far below a commercial estimate.** Doc 17 prices a prototype at
$2.5M–$6.8M, but that figure uses commercial rates: parts bought new from suppliers who build in
margin, overhead and certification cost, plus paid assembly labor. The challenge is to work
around that cost structure. That means building from enthusiast-made parts, surplus and
salvaged components, shared tooling, and volunteer time, not reproducing a for-profit production
line. Builders are encouraged to document which line items they beat, and how.

The $65,000 target is an aspiration for raw-material cost only. It does not include
certification, engineering review, hangar, insurance, test equipment, travel, or labor.

## What the repository contains

- **Documentation:** regulatory basis mapped to FAA "special class" rotorcraft regulations
  (§21.17(b)); user requirements UR-01..12; derived safety requirements SR-01..14; a 35-item
  functional hazard assessment; alternative configurations including a V8-generator budget
  variant and a winged VTOL efficiency variant.
- **Analysis code:** a `pdrone/` Python package using only the standard library, covering
  sizing, weight/power/energy closure, rotor layout, motor-failure survivability, mission
  simulation, payload-range analysis, hover ceiling, wind-aware cruise planning, and energy
  reserves.
- **Tools and tests:** scripts to regenerate analysis reports, including `run_analysis.py`,
  plus 75 unit tests.

## Safety and regulatory boundaries

Nothing in this repository is flight-qualified. **Do not fly passengers in anything built from
this reference.** The regulatory mapping is informational only. Builders are responsible for
complying with all applicable laws, airworthiness requirements, airspace rules, and local
regulations.

The design's failure-survivability targets are analysis assumptions. In particular, the concept
cannot survive losing both motors on the same arm.

## License and project intent

The repository is released under the Apache License 2.0 (see [LICENSE](LICENSE)). That license
governs use of the code and materials it covers. This charter states the project's pro bono and
non-commercial intent; it is not an additional license restriction. Commercial use is outside
the project's stated intent and must not imply project endorsement.

## Participation

The repository is maintained by its author only and does not accept pull requests. Feedback is
handled through GitHub issues. The best contribution is careful review, simulation, cost
research, safety critique, and transparent build documentation that keeps the pro bono,
low-cost, enthusiast-led spirit intact.

## Repository layout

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
  18_axial_flux.md           axial-flux rotor motors and generators: what changed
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
