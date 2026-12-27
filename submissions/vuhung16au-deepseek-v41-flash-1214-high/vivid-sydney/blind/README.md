# Submission — vivid-sydney (blind)

- **Author**: vuhung16au
- **Model**: DeepSeek V4.1 Flash 1214 · high (as of 27 Dec 2026)
- **Tool**: DeepSeek Harness
- **Track**: `blind`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `51.48s`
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

DeepSeek V4.1 Flash 1214 · high ran the complete blind pipeline on `pieces/` + `puzzle.json` only (the `reference/` image was never opened). **Exact CW-oriented canonical edges** eliminated mirror-reflection artifacts, **Diagonal-Corner H/V separation** handled the non-square `15×10` cells, and **Blind Self-Calibrating 2×-Supersampled Euclidean Dilation Chamfer** auto-selected `dr*=3.70` with `0.5 px` shift refinement + corner-drift penalty. **Multi-Shift MGC & Tangent-Gradient Color** auto-picked `ci=5.5`, `sw=0.85`. **2×2 Plaquette Cycle Consensus** raised pairwise MBBs to `266/275` with `112/126` closed 2×2 cycles, snapping **all `150/150` pieces** into a single rigid giant component in `0.01s`. The independent **Exact Global HiGHS MILP Border-Ring** (`46/46` borders exact) + **Lookahead Onion-Inward** solver reproduced the identical global minimum (`0` shape violations), and the solution is `100.0%` exact against ground truth.
