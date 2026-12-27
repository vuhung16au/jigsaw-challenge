# Submission — vivid-sydney (blind)

- **Author**: vuhung16au
- **Model**: Gemini Carbon · medium (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `0.97s`
- **Shape violations**: `6 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 1.33% (2/150) |
| Position Exact | 1.33% |
| Rotation Exact | 12.0% |
| Neighbor Adjacency | 37.82% |
| Mean Manhattan Error | 7.19 |
| Global Rotation Alignment | 180° |

## Approach Notes

Border-line-pure Kruskal cluster merging (`138` seams merged into `12` clusters, top `[50, 34, 29, 20]`) + **Multi-Cluster Rigid Docking** (`4` intact clusters = **`79/150`** pieces preserved!) + **Red-Black Checkerboard Global Hungarian** fill polish (zero reference image). Reached **`37.82%` neighbor adjacency** (`4.16×` baseline, `+12.37%` over `xhigh`) and **`7.19` Mean Error** (new #1) in `0.97s`!
