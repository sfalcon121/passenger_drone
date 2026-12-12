# 05 · Preliminary Functional Hazard Assessment

Style: SAE ARP4761 (FHA level only). Severity: **CAT** catastrophic · **HAZ** hazardous ·
**MAJ** major · **MIN** minor. For a crewed aircraft, CAT failure conditions typically need
≤ 1e-9 per flight hour and no single failure leading to CAT. Final targets come from the
certification basis. Items marked † were added after a red-team review by the local
`drone` model, then checked and edited.

| # | Failure condition | Sev. | Mitigation in this design | Open (engineering) |
|---|---|---|---|---|
| H01 | Loss of 1 motor | MAJ | Allocation reconfigures; all 8 cases controllable at 1.10 W thrust | Transient response sim |
| H02 | Loss of 2 motors, different arms | HAZ | All 24 cases controllable (stacked co-rotating layout, 0.30 W motors) | Transient + landing sim |
| H03 | **Loss of both motors on one arm** | **CAT** | **Not controllable with 4 arms.** SR-03 segregation (independent power, inverters, cooling, controllers; burst shielding); parachute | Common-cause analysis, arm damage tolerance, bird-strike on arm |
| H04 | Blade contact between the two rotors of a stacked pair | CAT | Vertical spacing + index angle, flapping clearance monitoring | Aeroelastic analysis, test |
| H05 | Loss of 1 FCC | MIN | Triplex, mid-value voting | — |
| H06 | †Common-mode FCC software error | CAT | Swappable control-law interface allows **dissimilar** FCC implementations | DO-178C DAL A, dissimilarity strategy |
| H07 | Air-data / INS sensor failure | HAZ | Redundant sensors, voting (to be implemented in FCC) | Sensor architecture |
| H08 | Battery thermal runaway | CAT | **8 isolated modules** (doc 16): runaway confined to one 13 kWh module with its own fire barrier, contactor and overboard vent; aircraft hovers on the other 7 + generator. Gas bottles **don't** stop Li-ion runaway, so containment is the primary barrier | Propagation test (DO-311A style), containment design |
| H09 | Generator / engine failure | MAJ | **Two generators** on the engine: one failing leaves enough for cruise; engine stop: battery flies 10 min + 2 min hover (SR-05) | — |
| H10 | †Genset shaft/fuel-line failure → nacelle fire | HAZ | Genset bay fire detection + extinguisher, fuel shutoff valve, vibration monitoring | Firewall design |
| H11 | Motor nacelle fire | HAZ | Two bottles per nacelle, 2-of-2 detection, motor isolated first (`fire_step`) | Agent selection, bottle sizing |
| H12 | HV shock / arc | HAZ | Isolation monitoring, contactors, crash-sensor HV disconnect | HV design |
| H13 | Lightning / HIRF | HAZ | Conductive mesh in composites, bonding, surge protection | DO-160 qualification |
| H14 | Bird strike (rotor, arm, windshield) | HAZ | Two motors per arm; windshield rating | Rotor/arm bird-strike analysis |
| H15 | Icing (rotors, †pitch actuators) | HAZ | Prohibit known icing (operating limitation); OAT/moisture alerting | Ice protection if all-weather |
| H16 | Vortex ring state | CAT | Envelope protection: descent ≤ 3 m/s below 12 m/s airspeed (AUTO/MANUAL) | Boundary from flight test |
| H17 | Loss of control in gusts | CAT | Helicopter-class wind spec; collective pitch for bandwidth | HQ sim, gust spectrum (UR-12) |
| H18 | Mid-air collision | CAT | 360° fusion + avoidance (`collision.py`); ADS-B In/Out; transponder | Certified DAA |
| H19 | †ADS-B spoofing / latency | MAJ | Cross-check ADS-B against radar/camera tracks (fusion confidence) | Spoof detection logic |
| H20 | †Small-drone collision in sensor blind spot | HAZ | Overlapping camera/radar coverage | Coverage analysis |
| H21 | Controlled flight into terrain/obstacles | CAT | Lidar/radar ground + obstacle tracks; ground-proximity protection | Terrain/obstacle database |
| H22 | Energy exhaustion | CAT | Reserve + divert/land-now logic (`energy.py`) | Validated SOC/SOH estimator |
| H23 | Ditching | HAZ | Amphibious float gear (3.9 m³): a water landing is a normal landing | Flotation stability, sea state |
| H24 | Parachute fails / deployed below dead-zone height | CAT | Two canopies; **15 m minimum-height target** with rocket extraction and rotor brakes; warning below it | Supplier demonstration at this weight and rotor size |
| H25 | **Inadvertent parachute deployment** with rotors running | CAT | Arming interlock + guarded handle; auto-deploy logic needs 2 independent conditions | Deployment logic integrity |
| H26 | Float damage / water ingress | MAJ | Permanent amphibious floats (nothing to inflate); compartmented floats | Float compartment design |
| H27 | Pilot error in FREESTYLE | CAT | Mode gated off by default, confirmation, reverts on failure | Likely not certifiable with passengers |
| H28 | Mode confusion | HAZ | Every transition logged and announced (`ModeManager.events`) | Human-factors evaluation |
| H29 | †Pilot incapacitation | CAT | AUTO can land the aircraft; add pilot-monitoring (attention check) → auto-land | Monitoring design |
| H30 | Rotor strike to people on ground / boarding | HAZ | Rotors stopped for boarding; wheels allow taxi away from crowds | Ground ops procedures |
| H31 | Center-of-gravity outside limits (1,400 lb uneven load) | HAZ | Reduces control margin; weight and balance check before AUTO arming | CG envelope from allocation |
| H32 | †Blade fatigue / pitch-mechanism wear | HAZ | Vibration monitoring → precautionary landing | Fatigue substantiation |
| H33 | †Solar panel delaminating into rotors | MAJ | Panels bonded flush, inside rotor-free roof zone | Attachment design |
| H34 | †Taxi hub motor fault / uncommanded movement | MIN | Parking brake interlock, taxi speed limit | — |
| H35 | Crash: occupant injury / egress | CAT | Crash-rated seats, energy-absorbing floor, crash-resistant fuel system, exits both sides | Dynamic seat tests, crashworthiness |

## Top three risks for this configuration

1. **H03, same-arm double motor loss.** This is the configuration's built-in weakness. If the
   FAA won't accept segregation plus parachute as the answer, the alternative is the 6-arm
   `coax_hex12` layout, which survives all 66 two-motor failures (no longer a "quadcopter").
2. **H08, battery thermal runaway.** Much reduced by the 8 isolated modules, but cell-level
   propagation testing is still required. Gas extinguishers don't solve it.
3. **H25 / H24, parachute integrity** (inadvertent deployment and low-altitude dead zone).
