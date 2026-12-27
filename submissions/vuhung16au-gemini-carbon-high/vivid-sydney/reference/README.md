# Submission — vivid-sydney (reference)

- **Author**: vuhung16au
- **Model**: Gemini Carbon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `14.66s`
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

Parameter-free perimeter flat-count threshold (`2*(rows+cols)=50`) + **Colinear-Flat Rectangular Grid Invariant** + zero-chord-rotation 2×-supersampled Euclidean DT Chamfer (`rk*=3.72`) fused with halo-free bilinear CIE-LAB/MGC (`ci=6.0, sw=0.85`) + **Sparse-Matrix 2×2 Plaquette Belief Propagation** (`275/275` MBB, `126/126` closed 2×2 cycles) + full-piece (body + protruding tabs) LAB/gradient reference anchoring & Red-Black Checkerboard Hungarian polish, resolving every pure-black night-sky piece to 100.0% exactness in `14.66s`.
