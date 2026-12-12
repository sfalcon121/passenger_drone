# 16 · Ideas adopted from other aircraft

Owner decision (2026-12-11): adopt all eight ideas found in a review of comparable aircraft
and research. Each is credited to where it was seen; none copies another design's specific
geometry or data. Effects are from the sizing model with all other ideas in place
(`python3 -I` toggle study; numbers in `docs/generated/`).

| # | Idea | Seen on / source | How it's built into this design | Effect on MTOW | What it buys |
|---|---|---|---|---|---|
| 1 | **Two generators on the one engine** | SureFly hybrid octocopter; Safran TG600 (two GENeUS generators) | Turboshaft drives two 300 kW generators, one per HV bus half (`Hybrid.n_generators = 2`) | +62 kg | A generator failure leaves 300 kW, enough to **continue the mission** (cruise needs 293 kW) |
| 2 | **Isolated power module per motor** | LIFT HEXA (each motor has its own controller and battery) | Battery split into 8 modules, one per motor, each with its own contactor, fuse, fire barrier and vent, tied to bus A/B (`Battery.n_strings = 8`) | +92 kg | A module fault or thermal runaway stays in one module; losing one leaves 1,341 kW vs 574 kW hover |
| 3 | **Low-altitude ballistic parachute** | LIFT HEXA (company claims deployment from 40 ft) | Target minimum deployment height **15 m (50 ft)** (was 60 m) with rocket extraction and rotor brakes (stop ≤ 1.5 s) | ~0 | Closes most of the takeoff/landing "dead zone". **Supplier must demonstrate it at this aircraft's weight and rotor size** |
| 4 | **Off-the-shelf turbogenerator** | Safran TG600 (600 kW, production agreement July 2026); Rolls-Royce 500–1,200 kW family | Generator class raised to **600 kW electrical**, Jet-A or sustainable aviation fuel | +306 kg | **Hovers on the generator alone (unlimited hover)**, climb 13.1 m/s, engine at 49 % in cruise; factory support instead of a custom unit |
| 5 | **Swappable battery modules** | Volocopter (battery swap in ~5 min; at least two of every critical item) | Module ICD and compatibility check (`interfaces.check_battery_module`): ≤ 50 kg (two-person), fire barrier and vent required, swap ≤ 15 min | ~0 (modules come out at 49 kg / 13 kWh) | Quick replacement of aged or faulty modules; extends UR-10 swappability to batteries |
| 6 | **Proven stacked-rotor geometry** | NASA Langley stacked-rotor hover tests (~7 % power saving at 0.15 R spacing, −60° offset); Army/UT Austin (equal blade spacing quietest) | Stack spacing 0.15 R (~0.5 m), lower-rotor offset −60°, 3 equally spaced blades; interference factor set to the "tuned" **1.08** | **−405 kg** | Pays for most of the other ideas. **Must be confirmed on a whirl tower**: untuned (1.16) adds 405 kg, badly tuned (1.25) doesn't close |
| 7 | **Floats as landing gear** | LIFT HEXA (7 floats; land or water) | Amphibious float gear with retractable wheels and taxi motors replaces wheels + inflatable bags (`Fractions.gear_type`) | +239 kg | Routine water landings, nothing to inflate or fail; floats give 4.5 m³ buoyancy |
| 8 | **Front wing stalls first** (quadplane alternative only) | Opener/Pivotal BlackFly (lower forward wing stalls first, nose drops) | Quadplane front wing mounted low at +2° incidence (`Wing.front_incidence_deg`, `stall_order()`) | 0 | Natural stall recovery for the tandem-wing alternative |

**Net:** MTOW 3,172 → **3,582 kg** (+410 kg, +13 %). Figures in this doc are from when the ideas were adopted; the later axial-flux change (doc 18)
and improved variable-rpm blades (doc 12) brought MTOW to 3,067 kg. The robustness rule (doc 15) accepts the
weight: ideas 1, 2, 3 and 7 are direct safety and maintenance gains. Idea 4 turns hover from
battery-limited (28 min) into unlimited, and a battery problem can no longer end a hover.

## New design risk created

Idea 6 is the one assumption the design now leans on. With the stack untuned it still closes,
at 3,987 kg. With a badly tuned stack (1.25) it doesn't close. The rotor-stack whirl-tower test
(doc 08, WP 1) moves to the **top of the engineering list**.

## Also found: similar projects

- **Uniqopter** (Toronto): open-source hybrid-electric VTOL with 4 ducted propellers above the
  cabin, publishing its blueprints. The closest "same idea" project; a possible collaborator.
- **Ambular**: open-source emergency-medical eVTOL.
- **CityAirbus (2017–2021)**: four seats, four coaxial rotor pairs, single-failure tolerant;
  later replaced by a winged design. Same layout family as this primary design.
- **Opener BlackFly, Airbus Vahana**: tandem-wing VTOLs, relevant to the quadplane alternative.

Before any commercial use: patent freedom-to-operate search (doc 14).

## Sources

- SureFly: https://en.wikipedia.org/wiki/Workhorse_SureFly · https://vertidev.vtol.org/aircraft/getAircraft/aircraftID/848
- LIFT HEXA: https://www.liftaircraft.com/safety · https://evtol.news/lift-hexa
- Volocopter: https://www.volocopter.com/solutions/volocity · https://www.aopa.org/news-and-media/all-news/2020/november/pilot/future-flight-volocopter
- Safran TG600: https://www.safran-group.com/fr/produits-services/tg600 · https://www.safran-group.com/pressroom/electra-and-safran-reach-development-and-production-agreement-tg600-turbogenerator-power-el9-hybrid-2026-07-15
- Rolls-Royce turbogenerator: https://www.aerospacetestinginternational.com/news/engine-testing/rolls-royce-reveals-turbogenerator-for-evtol-and-hybrid-electric-aircraft.html
- NASA stacked rotors: https://ntrs.nasa.gov/api/citations/20200002436/downloads/20200002436.pdf · https://ntrs.nasa.gov/citations/20190001477
- Army stacked-rotor acoustics: https://www.army.mil/article/241151/army_researchers_look_to_reduce_rotorcraft_noise
- CityAirbus: https://www.airbus.com/en/newsroom/press-releases/2017-10-cityairbus-demonstrator-passes-major-propulsion-testing-milestone
- BlackFly: https://en.wikipedia.org/wiki/Pivotal_BlackFly · Vahana: https://airbus.com/en/urbanairmobility/vahana
- Uniqopter: https://evtol.news/uniqopter-uniqopter · Ambular: https://evtol.news/ambular-30
