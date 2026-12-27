# Submission — vivid-sydney (reference)

- **Author**: vuhung16au
- **Model**: DeepSeek V4.1 Flash 1214 · high (as of 27 Dec 2026)
- **Tool**: DeepSeek Harness
- **Track**: `reference`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `59.69s`
- **Shape violations**: `0 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 100.0% (150/150) |
| Position Exact | 100.0% |
| Rotation Exact | 100.0% |
| Neighbor Adjacency | 100.0% |
| Mean Manhattan Error | 0.00 |
| Global Rotation Alignment | 0° |

## Approach Notes

Perfect `150/150` (`100.0%`) reconstruction using **Full-Piece (Body + Tabs!) Extended-Crop Visual Matching** (`1.8×` cell crops with halo-free LAB/NCC + gradient NCC) fused with the **CW-canonical 2×-supersampled self-calibrated Euclidean Dilation Chamfer** (`dr*=3.70`) + **Multi-Shift MGC + Tangent Gradient Color** (`ci=5.5`, `sw=0.85`) + **2×2 Plaquette Cycle Consensus** (`266/275` MBBs, `112/126` closed 2×2 cycles) and Checkerboard / 2-Swap polish (`46/46` borders exact, `0` shape violations). The blind sub-solve inside the reference run independently landed on the identical global solution (`jointE=129.64`).
