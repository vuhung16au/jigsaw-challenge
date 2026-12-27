# Submission — uluru (reference)

- **Author**: vuhung16au
- **Model**: Gemini Neon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `36.65s`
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

Perfect 500/500 reconstruction combining halo-free LAB/NCC, fused 2D Euclidean-dilated Chamfer (`dil_r=3.5`) + 1D curve seam matching, and exhaustive 2-swap polish.
