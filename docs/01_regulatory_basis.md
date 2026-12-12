# 01 · Regulatory basis (FAA, United States)

> Summary of the brief this project started from, plus how this design maps onto it.
> Not legal advice. Every statement here must be confirmed with the FAA (Aircraft
> Certification Office / project officer) before you rely on it.

## What the aircraft is, legally

- Once a drone carries people, Part 107 (small UAS) no longer applies. A 4-seat
  passenger multicopter is a **crewed aircraft**.
- This design has **no wing and no tilting rotors**. It is a wingless multicopter (EHang
  or Volocopter style), so the FAA will most likely class it as a **special class rotorcraft**,
  not powered-lift. The FAA's vertical-flight rules treat both categories separately from
  conventional (Part 27) helicopters.
- One consequence: the pilot rating path for powered-lift (the October 2024 SFAR) may not
  be the one that applies. Confirm the pilot certificate and rating needed for a
  special-class rotorcraft with the FAA early.

## Certification path (special class, §21.17(b))

- No ready-made rulebook like Part 27 exists. The FAA writes **custom airworthiness
  criteria** for each design, based on its design, production, airworthiness and
  intended operation.
- AC 21.17-4 is the FAA's guidance for powered-lift type, production and airworthiness
  certification. It is a useful template for the issue papers even for a special-class
  rotorcraft.
- Existing noise rules apply; the FAA decides case by case whether new ones are needed.

## Typical eVTOL certification areas → where this project addresses them

| Area | Design response | Where |
|---|---|---|
| Propulsion redundancy | 8 motors on 4 arms; any 1 failure, and any 2 on different arms, survivable (computed) | `pdrone/allocation.py`, report §1 |
| Fly-by-wire | Triplex FCC, mid-value voting, swappable control law interface | `pdrone/interfaces.py` |
| Battery safety | Cell isolation, venting, battery-bay fire detection; thermal-runaway containment is an engineering task | doc 05, doc 08 |
| Energy management | SOC/SOH-aware reserves, divert/land-now logic, cold derate | `pdrone/energy.py` |
| Electrical power | Hybrid: genset + battery = two independent sources; solar feeds avionics bus as third | doc 04 |
| Occupant protection | Crash-rated seats, energy-absorbing floor, floats, two parachutes, emergency exits | doc 04 |
| Environmental | Lightning/HIRF, bird strike, icing limits | doc 05, doc 08 |
| Crew alerting | Every protection/failure produces a message | `modes.py`, `envelope.py`, `safety_systems.py` |
| Wind | Helicopter-class: 35 kt any azimuth + 15 kt gust | `pdrone/wind.py`, report §4 |

## Operating equipment (from the brief)

§91.205 instruments; position and anticollision lights; transponder and ADS-B Out where
required; extra equipment for IFR or night. All are in the avionics mass allowance
(`Equipment.avionics_fcs_kg`).

## Pilot and operations

- PIC needs the right category certificate plus a **type rating** for the specific aircraft.
- Carrying passengers for money requires a **Part 135** certificate.
- **No current US path exists for carrying passengers without a pilot on board.** AUTO mode
  is therefore a pilot-supervised autopilot. A pilot is always on board and can interrupt.
- The FAA has released draft vertiport design standards. This aircraft's 14.3 m footprint
  sets the touchdown/lift-off area size.

## Realistic route for an open-source project

1. **Sub-scale unmanned demonstrator** (under 55 lb, Part 107) to validate control laws and
   failure handling. See doc 08.
2. **Full-scale unmanned / tethered testing** under an experimental certificate (research &
   development). Passengers are not carried in this phase.
3. Only an organization able to hold a type certificate (design approval holder) can take the
   design through §21.17(b). That is the point where licensed engineering takes over.

## Where things stand (from the brief, late 2026)

No 4-passenger eVTOL has a full FAA type certificate yet. Joby reports being in the final
stage (for-credit testing). Pre-certification flying is happening under the eIPP pilot program.
