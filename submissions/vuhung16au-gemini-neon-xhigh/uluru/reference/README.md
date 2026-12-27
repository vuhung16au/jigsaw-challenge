# Submission — uluru (reference)

- **Author**: vuhung16au
- **Model**: Gemini Neon · xhigh (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `93.62s`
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

Perfect `500/500` (`100.0%`) reconstruction combining **Full-Piece (Body + Tabs!) Extended-Crop Visual Matching** (`1.8×` cell crops with halo-free LAB/NCC + gradient NCC) with our **Exact CW 2×-Supersampled Self-Calibrated Euclidean Dilation Chamfer** (`dr*=3.45`, `mean+du`) + **Multi-Shift MGC + Tangent Gradient Color** (`ci=5.0`, `sw=0.70`) + **2×2 Plaquette Cycle Consensus** (`936/955` MBBs) and Red-Black Checkerboard / 2-Swap polish (**86/86 borders exact, 0 shape violations**).
