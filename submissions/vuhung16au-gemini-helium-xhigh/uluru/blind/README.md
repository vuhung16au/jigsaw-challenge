# Submission — uluru (blind)

- **Author**: vuhung16au
- **Model**: Gemini Helium · xhigh (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `25 × 20` (`500` pieces)
- **Shape violations**: `7 / 955`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 0.8% (4/500) |
| Position Exact | 1.2% |
| Rotation Exact | 30.2% |
| Neighbor Adjacency | 14.87% |
| Mean Manhattan Error | 16.01 |
| Global Rotation Alignment | 180° |

## Approach Notes

Kruskal multi-seam cluster merging (`477` seams merged into `23` clusters, max `67/500`) using contour-following MGC color + dilated shape matching (`dr=3, ci=6`, zero reference image). More than doubled neighbor adjacency vs baseline (`6.91% → 14.87%`).
