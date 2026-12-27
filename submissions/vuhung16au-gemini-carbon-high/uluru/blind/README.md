# Submission — uluru (blind)

- **Author**: vuhung16au
- **Model**: Gemini Carbon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `37.87s`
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

Strictly blind (`0` reference image access): parameter-free perimeter flat-count separation (`2*(rows+cols)=90`, exact `50` H / `40` V flat borders) + **Colinear-Flat Rectangular Grid Invariant** + zero-chord-rotation 2×-supersampled Euclidean DT Chamfer (`rk*=3.42`) fused with halo-free bilinear CIE-LAB/MGC (`ci=5.0, sw=0.85`) + **Sparse-Matrix 2×2 Plaquette Belief Propagation** (`Q = A @ T_cw @ A @ T_cw @ A`, converging in `0.31s` to **`955/955` MBBs and `456/456` closed 2×2 cycles**) + blind sky-at-top upright canonicalization (`37.87s` total).
