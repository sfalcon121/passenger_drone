# 17 · Performance and cost by model

Full tables: `docs/generated/performance_and_cost.md` (regenerate with
`python3 tools/cost_study.py`; rates in `pdrone/cost.py`). Charts: the summary page,
section "Performance and cost".

| | Primary (turbine multicopter) | Budget (V8 multicopter) | Efficiency alt. (quadplane) |
|---|---|---|---|
| Takeoff weight | 3,067 kg | 3,379 kg | 3,431 kg |
| Range, still air / into 25 kt | **749 / 535 km** | 739 / 527 km | 686 / 517 km |
| Cruise speed | 162 km/h | 162 km/h | **199 km/h** |
| Climb at full weight | **15.8 m/s** | 10.5 m/s | 5.7 m/s |
| Continuous hover | **unlimited** | 39 min | unlimited |
| Fuel per 500 km trip | 384 kg | 314 kg | **279 kg** |
| **Prototype hardware cost** | **$2.5M – $6.8M** | **$2.1M – $6.1M** | **$2.9M – $8.1M** |

What the cost numbers are, and aren't:

- **One flying, non-certified prototype**: parts bought or fabricated one-off, plus assembly.
  Order-of-magnitude ranges from unit rates, not quotes. The wide spread is real at this stage.
- The biggest items are the **composite structure**, **assembly labor**, the **generator**
  (a new 600 kW turbine is $0.5–1M; the V8 system $0.1–0.2M) and the **eight 7 m rotors**.
- **Not included:** engineering, ground and flight testing to fly the prototype (**$8–25M**),
  and a full FAA certification program (**~$300M–1B**, the order seen in public eVTOL programs).
- **These are commercial-rate figures.** The project's community build challenge (README)
  targets under $65,000 in raw materials by avoiding that cost structure: enthusiast-built
  parts, surplus and salvaged components, shared tools and volunteer labor.
- **Cheapest ways down:** an overhauled (not new) turboshaft, buying rotor blades from an
  existing helicopter supplier instead of custom tooling, and a sub-scale demonstrator first
  (doc 08) to retire risk before spending on full-scale hardware.
