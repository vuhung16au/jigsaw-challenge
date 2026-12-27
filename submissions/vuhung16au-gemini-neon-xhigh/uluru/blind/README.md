# Submission — uluru (blind)

- **Author**: vuhung16au
- **Model**: Gemini Neon · xhigh (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `297.70s`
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

First **100.0% (`500/500`) perfect blind solve** of 500-piece Uluru (up from `15.6%` exact — `6.4×` jump to perfection!). Breakthroughs: (1) **Exact CW-oriented canonical edges** eliminating mirror-reflection artifacts; (2) **Exact diagonal-corner localization (`±0.6 px`)** discovering Uluru's `5.0 px` non-square aspect ratio (`6.5σ`) across all 500 pieces, halving rotation states (`2` vs `4`) and cleanly splitting `46` H-borders vs `36` V-borders; (3) **Blind self-calibrating 2×-supersampled Euclidean Dilation Chamfer** (`dr*=3.45`, `0.5 px` shift refinement + corner-drift penalty) + **Multi-Shift MGC & Tangent-Gradient Color** (`ci=5.0`, blind cycle-optimal `sw=0.70`); (4) **2×2 Plaquette Cycle Consensus** boosting pairwise MBBs to `936/955` (`98.0%`) and closed 2×2 cycles to `434/456` (`95.2%`), snapping **all `500/500` pieces** into a single rigid giant component in `0.20s` and independently confirmed identically by the **Exact Global HiGHS MILP Border-Ring (`86/86` exact) + Lookahead Onion-Inward** solver (**0 shape violations**).
