# 06 · Flight modes (UR-09)

Implementation: `pdrone/modes.py`, `pdrone/envelope.py`, `pdrone/collision.py`.

| | AUTO | MANUAL | FREESTYLE |
|---|---|---|---|
| Who flies | Autopilot, takeoff to landing | Pilot | Pilot |
| Interrupt | Any stick input > 15 % → MANUAL | — | — |
| Rate stabilization (inner loop) | on | on | **on (cannot be removed)** |
| Motor-failure reconfiguration | on | on | **on (cannot be removed)** |
| Envelope protection (bank, VRS, ground, ceiling, geofence) | on | on | off |
| Collision avoidance | commands | commands | warns only |
| Energy advisories | acts (divert/land) | advises | advises |
| Parachute handle | works | works | works |
| On survivable failure | → EMERGENCY_LAND | stays MANUAL, limits tighten | → MANUAL (configurable) |
| Entry conditions | plan loaded, nav OK, no propulsion failure | always | enabled in config **and** pilot confirms **and** no failure |

## Why FREESTYLE keeps two things

- **Rate stabilization.** A multicopter is open-loop unstable. Without the inner loop, no
  human can fly it. Removing it would make the aircraft unflyable, not just unrestricted.
- **Failure reconfiguration.** This is how the aircraft keeps flying after a motor fails.
  It costs the pilot nothing in maneuverability.

Everything else the user would call a safeguard is removed.

## Certification note

FREESTYLE with passengers is very unlikely to be accepted under a §21.17(b) basis. That's why
it ships **disabled** (`ModeConfig.freestyle_enabled = False`). Realistic uses: test flying
and training with no passengers, or a future rule change. That decision belongs to the
program and the FAA. The software supports both.

## Emergency modes

- **EMERGENCY_LAND:** automatic landing at the nearest suitable site (from `energy.assess`).
  Entered automatically from AUTO after a survivable failure, or on pilot request.
- **PARACHUTE:** terminal. Entered by the handle (any mode) or automatically when the
  allocation reports the aircraft uncontrollable (`propulsion_lost`) or on loss of control.
  The sequence brakes the rotors first, then fires both canopies.
