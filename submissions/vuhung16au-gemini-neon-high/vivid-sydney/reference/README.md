# Submission — vivid-sydney (reference)

- **Author**: vuhung16au
- **Model**: Gemini Neon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `17.33s`
- **Shape violations**: `0 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 88.0% (132/150) |
| Position Exact | 88.67% |
| Rotation Exact | 98.0% |
| Neighbor Adjacency | 86.55% |
| Mean Manhattan Error | 0.69 |
| Global Rotation Alignment | 0° |

## Approach Notes

Fused 2D Euclidean-dilated Chamfer (`dil_r=4.0`, full compatible scan) + 1D curve + Roof-Locked Border polish + Confidence-First Onion-Inward pure-black sky refill + exhaustive 2-swap/3-cycle/Checkerboard (**98.0% rotation, 86.55% adjacency, 0 shape violations**).
