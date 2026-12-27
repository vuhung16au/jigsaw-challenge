# Submission — vivid-sydney (blind)

- **Author**: vuhung16au
- **Model**: Gemini Carbon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `8.81s`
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

Strictly blind (`0` reference image access): parameter-free perimeter flat-count separation (`2*(rows+cols)=50`, exact `30` H / `20` V flat borders) + **Colinear-Flat Rectangular Grid Invariant** + zero-chord-rotation 2×-supersampled Euclidean DT Chamfer (`rk*=3.72`) fused with halo-free bilinear CIE-LAB/MGC (`ci=6.0, sw=0.85`) + **Sparse-Matrix 2×2 Plaquette Belief Propagation** (`Q = A @ T_cw @ A @ T_cw @ A`, converging in `40.1ms` to **`275/275` MBBs and `126/126` closed 2×2 cycles**) + blind night-sky-at-top upright canonicalization (`8.81s` total, `0°` upright!).
