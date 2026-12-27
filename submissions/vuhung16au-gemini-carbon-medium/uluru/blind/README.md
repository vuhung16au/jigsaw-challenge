# Submission — uluru (blind)

- **Author**: vuhung16au
- **Model**: Gemini Carbon · medium (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `8.70s`
- **Shape violations**: `8 / 955`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 2.6% (13/500) |
| Position Exact | 2.8% |
| Rotation Exact | 24.0% |
| Neighbor Adjacency | 32.25% |
| Mean Manhattan Error | 14.56 |
| Global Rotation Alignment | 180° |

## Approach Notes

Border-line-pure Kruskal cluster merging (`462` seams merged into `38` clusters, top `[132, 80, 68, 45, 31, ...]`) + **Multi-Cluster Rigid Docking** (`17` intact clusters = **`312/500`** pieces preserved onto the board!) + **Red-Black Checkerboard Global Hungarian** fill polish (zero reference image). More than doubled `xhigh` Exact (`1.2% → 2.6%`) and Adjacency (`14.87% → 32.25%`, `4.67×` baseline!).
