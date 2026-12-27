# Submission — vivid-sydney (blind)

- **Author**: vuhung16au
- **Model**: Gemini Neon · xhigh (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `48.77s`
- **Shape violations**: `0 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 100.0% (150/150) |
| Position Exact | 100.0% |
| Rotation Exact | 100.0% |
| Neighbor Adjacency | 100.0% |
| Mean Manhattan Error | 0.00 |
| Global Rotation Alignment | 180° |

## Approach Notes

First **100.0% (`150/150`) perfect blind solve** of Vivid Sydney — solving all ~50 pure-black night-sky pieces with zero reference image! Uses **Exact CW-oriented canonical edges** + **Diagonal-Corner H/V separation** + **Blind Self-Calibrating 2×-Supersampled Euclidean Dilation Chamfer** (`dr*=3.70`, `0.5 px` refinement + corner-drift penalty) + **Multi-Shift MGC & Tangent-Gradient Color** (`ci=5.5`, blind cycle-optimal `sw=0.85`) + **2×2 Plaquette Cycle Consensus** (`266/275` MBBs, `112/126` closed 2×2 cycles), snapping **all `150/150` pieces** into a single rigid giant component in `0.03s` and independently matched identically by the **Exact Global HiGHS MILP Border-Ring (`46/46` exact) + Lookahead Onion-Inward** solver (**0 shape violations**).
