# Submission — vivid-sydney (blind)

- **Author**: vuhung16au
- **Model**: Gemini Helium · xhigh (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `15 × 10` (`150` pieces)
- **Shape violations**: `6 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 0.67% (1/150) |
| Position Exact | 0.67% |
| Rotation Exact | 8.67% |
| Neighbor Adjacency | 25.45% |
| Mean Manhattan Error | 7.56 |
| Global Rotation Alignment | 0° |

## Approach Notes

Kruskal multi-seam cluster merging (`138` seams merged into `12` clusters, max `39/150`) with adaptive shape-heavy weighting (`0.72/0.28`, `dr=4, ci=6`, zero reference image). Nearly tripled neighbor adjacency vs baseline (`9.09% → 25.45%`) in `1.37s`!
