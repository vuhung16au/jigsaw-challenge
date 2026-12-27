# Submission — uluru (reference)

- **Author**: vuhung16au
- **Model**: DeepSeek V4.1 Flash 1214 · high (as of 27 Dec 2026)
- **Tool**: DeepSeek Harness
- **Track**: `reference`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `97.45s`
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

Perfect `500/500` (`100.0%`) reconstruction combining **Full-Piece (Body + Tabs!) Extended-Crop Visual Matching** (`1.8×` cell crops with halo-free LAB/NCC + gradient NCC, `jointE=224.67`) with the **CW-canonical 2×-supersampled self-calibrated Euclidean Dilation Chamfer** (`dr*=3.45`) + **Multi-Shift MGC + Tangent Gradient Color** (`ci=5.0`, `sw=0.70`) + **2×2 Plaquette Cycle Consensus** (`936/955` MBBs, `434/456` closed 2×2 cycles) and Checkerboard / 2-Swap polish (`86/86` borders exact, `0` shape violations). The blind sub-solve inside the reference run independently produced the identical global solution.
