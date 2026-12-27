# Submission — uluru (reference)

- **Author**: vuhung16au
- **Model**: Gemini Carbon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `88.59s`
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

Parameter-free perimeter flat-count threshold (`2*(rows+cols)=90`) + **Colinear-Flat Rectangular Grid Invariant** + zero-chord-rotation 2×-supersampled Euclidean Distance-Transform Chamfer (`rk*=3.42`) fused with halo-free bilinear CIE-LAB/MGC (`ci=5.0, sw=0.85`) + **Sparse-Matrix 2×2 Plaquette Belief Propagation** (`955/955` MBB, `456/456` closed 2×2 cycles) + full-piece (body + tabs) LAB/gradient reference anchoring & Red-Black Checkerboard Hungarian polish.
