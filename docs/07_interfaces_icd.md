# 07 · Interface control: swappable propulsion and flight control (UR-10)

ICD version **1.0**. A unit is interchangeable when its ICD major version matches and
`pdrone.interfaces.check_propulsion` returns no problems. Mechanical/electrical values
marked TBD are set during detailed design. The structure is defined here so the slots
exist from day one.

## 1. Propulsion unit (motor + inverter + rotor head), 8 positions A1U…A4L

### Performance (from analysis, MTOW 3,582 kg)

| Parameter | Requirement |
|---|---|
| Emergency thrust (≥ 2.5 min) | ≥ 10,538 N |
| Continuous thrust | ≥ 8,430 N |
| Emergency shaft power | ≥ 238 kW |
| Thrust response 10–90 % | ≤ 0.15 s (collective pitch) |
| Rotor diameter | 7.0 m (envelope: rotor tip clearance 0.35 m) |
| Rotation | Set by position: A1/A3 CCW, A2/A4 CW (stacked pair co-rotating) |

### Mechanical (TBD values)

- Mounting: bolted flange on arm station, bolt circle TBD, fail-safe (redundant load path).
- Envelope: max mass TBD, CG within ± TBD mm of flange axis.
- Quick-disconnect for fluid (coolant) with dry-break couplings.

### Electrical

- HV bus: 600–900 V DC nominal (TBD). Each unit connects through its own feeder and
  contactor. **The two units on one arm are on different buses** (SR-03).
- LV: 28 V DC for controller logic, from two independent avionics buses.
- Isolation monitoring, crash-sensor disconnect.

### Data

- DroneCAN 1.0 (or CAN-FD/ARINC 825 for production), dual redundant bus.
- Commands: thrust (or collective + RPM) set-point. Telemetry: thrust estimate, RPM,
  current, winding/inverter temperature, vibration, fault codes (`PropulsionTelemetry`).
- `isolate()` command: inverter off, contactor open, rotor brake.

### Acceptance

New unit types need a data package: thrust/power map, response, thermal limits, failure
modes (FMEA), and an updated allocation run with its `torque_to_thrust_m`.

## 2. Flight-control computer / control law

- Software interface: `FlightControlComputer.step(state, pilot, failed) -> FccOutput`.
- Three instances run in parallel. `vote()` performs mid-value selection per motor channel
  and flags outliers beyond 500 N.
- Swapping a control law means providing a new `FlightControlComputer` subclass. The voter,
  mode manager, envelope protection and allocation stay the same.
- Recommended: at least one channel with **dissimilar** hardware/software (FHA H06).
- Hardware: TBD form factor, dual power inputs, dual CAN, time sync, discrete outputs for
  parachute/float/fire squibs routed through an independent safety controller.
