# 04 · Configuration

All numbers come from `docs/generated/analysis_report.md` (regenerate with
`python3 tools/run_analysis.py`).

```
              Top view (not to scale)          14.3 m square footprint
        A2 (CW, 2 stacked)        A1 (CCW, 2 stacked)
              ( 7.0 m )  \      /  ( 7.0 m )
                          \____/
                          |cabin|  ← solar roof, 2 parachute bays
                          |2 x 2|     on the cabin top
                          |_____|
                          /    \
              ( 7.0 m )  /      \  ( 7.0 m )
        A3 (CCW, 2 stacked)       A4 (CW, 2 stacked)
```

## Lift and propulsion

- **4 arms, 2 stacked co-rotating rotors per arm (8 motors).** Spin alternates arm to arm.
  This was chosen by exhaustive search. The more common counter-rotating coaxial layout
  fails 8 of the 24 cross-arm double failures. Research on co-rotating "stacked" rotors
  indicates hover efficiency comparable to counter-rotating at the right index angle.
  Our model applies the same 1.16 interference penalty either way; this must be **verified
  by test**.
- **7.0 m rotors, collective pitch.** Large rotors keep disk loading near helicopter values
  (228 N/m²), and that's what makes 500 km possible. Rotors this large have too much inertia
  for RPM-only control, so blade pitch provides the control bandwidth (also needed for wind).
- **Motors:** each rated 0.30 × aircraft weight in emergency thrust (9,919 N; ~217 kW shaft). Direct-drive axial-flux motors (no gearbox), ~95 % with inverter (doc 18). Each stack: 0.15 R spacing, −60° offset, 3 blades (doc 16).
  That's 2.4× its normal hover share: the cost of surviving two failures.

## Powertrain: series hybrid (details: doc 09; range: doc 11)

| Item | Value |
|---|---|
| Turbogenerator (Jet-A/SAF) | 600 kW class (e.g. Safran TG600), **two axial-flux generators** one per bus half; ~44 % load in cruise (doc 09). Budget alternative: 600 hp marine-duty V8 with a 700 hp axial-flux generator |
| Fuel | ~484 kg (605 L) Jet-A/SAF: 500 km into a 25 kt headwind with reserve (doc 11) |
| Battery | ~95 kWh in **8 isolated, swappable modules** (44 kg each), one per motor, sized for engine-out landing |
| Solar roof | 5.5 m², ~0.9 kW peak, feeds the avionics bus in flight and trickle-charges on the ground |

Why not battery-only: with 1,400 lb payload, two parachutes, floats, fire system and
two-failure motors, battery-only maxes out at **~51 km**. Battery-only is still the right
choice for the sub-scale demonstrator.

## Safety equipment

- **Parachutes (UR-01):** two ballistic canopies in roof bays between the rotor discs,
  deployed together after the rotors brake. ~432 m² each (round, Cd 1.3); 7.5 m/s descent
  on both, 10.6 m/s on one. Target minimum deployment height 15 m (50 ft) with rocket
  extraction and rotor brakes (≤ 1.5 s); supplier must demonstrate it.
- **Flotation (UR-03), amphibious float gear (doc 16):** two main floats with retractable
  wheels and the taxi motors are the landing gear, giving 4.3 m³ of buoyancy (1.3 × MTOW). Water
  landings are routine and there's nothing to inflate.
- **Fire (UR-05):** 2 bottles per motor nacelle (16 total) plus genset bay and battery
  bay detection. The battery bay relies on containment and overboard venting.
- **Occupants:** 2×2 crash-rated seats, energy-absorbing subfloor, doors on both sides
  usable on water.

## Sensing (UR-07)

8 cameras (4 stereo pairs, 360°), 4 imaging radars (one per quadrant), 2 lidars (forward and
downward), ADS-B In/Out, transponder, radar altimeter. Mass allowance 40 kg.

## Ground handling (UR-11)

Retractable wheels in the amphibious floats, 2 electric hub motors for taxi on land, and a
parking-brake interlock. On water the aircraft taxis on its floats using low rotor thrust.
Float drag in cruise (0.2 m²) is included in the sizing.

## Wind (UR-12)

Target: 35 kt steady from any azimuth + 15 kt gust for hover, takeoff and landing. That's
the class of a high-end helicopter. Quasi-steady analysis passes with large margin (2.1°
tilt, 0.7 % roll authority). The real test is gust rejection, which needs collective pitch
and a dynamic simulation.

## Open-source toolchain (recommended)

| Need | Tool |
|---|---|
| Conceptual sizing, allocation, logic | this repo (`pdrone`, Python stdlib only) |
| Geometry / aero (vortex lattice) | OpenVSP |
| CAD | FreeCAD (or CadQuery for parametric) |
| Structures FEA | CalculiX / Code_Aster |
| CFD (rotor interaction, stacked rotors) | OpenFOAM, or DUST (mid-fidelity rotorcraft) |
| Flight-dynamics sim & SITL | PX4 or ArduPilot SITL + Gazebo (custom 8-motor airframe) |
| Sub-scale autopilot | PX4 (BSD license) on Pixhawk-class hardware |

Note: no open-source autopilot is certified to DO-178C. They're for the demonstrator and
research. The production flight software must be developed under a certified process.
