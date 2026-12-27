# Submission — uluru (blind)

- **Author**: vuhung16au
- **Model**: DeepSeek V4.1 Flash 1214 · high (as of 27 Dec 2026)
- **Tool**: DeepSeek Harness
- **Track**: `blind`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `282.52s`
- **Shape violations**: `0 / 955`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 100.0% (500/500) |
| Position Exact | 100.0% |
| Rotation Exact | 100.0% |
| Neighbor Adjacency | 100.0% |
| Mean Manhattan Error | 0.00 |
| Global Rotation Alignment | 0° |

## Approach Notes

DeepSeek V4.1 Flash 1214 · high ran the complete blind pipeline on `pieces/` + `puzzle.json` only (the `reference/` image was never opened). **Exact CW-oriented canonical edges** eliminated mirror-reflection artifacts; **Diagonal-Corner Localization** recovered the `5.0 px` non-square aspect (`6.5σ`) across all 500 pieces, halving rotation states and splitting the border ring into `46` H-borders vs `36` V-borders. **Blind Self-Calibrating 2×-Supersampled Euclidean Dilation Chamfer** auto-selected `dr*=3.45` with `0.5 px` shift refinement + corner-drift penalty; **Multi-Shift MGC & Tangent-Gradient Color** auto-picked `ci=5.0`, `sw=0.70`. **2×2 Plaquette Cycle Consensus** raised pairwise MBBs to `936/955` and closed `434/456` 2×2 cycles, snapping **all `500/500` pieces** into one rigid giant component in `0.22s`. The independent **Exact Global HiGHS MILP Border-Ring** (`86/86` borders exact) + **Lookahead Onion-Inward** solver reproduced the identical global minimum (`0` shape violations).
