# Submission — vivid-sydney (reference)

- **Author**: vuhung16au
- **Model**: Gemini Neon · xhigh (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `57.15s`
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

First **100.0% (`150/150`) perfect solve** of Vivid Sydney on the reference track (including every pure-black night-sky piece!). Combines **Full-Piece (Body + Tabs!) Extended-Crop Visual Matching** (`1.8×` cell crops locking skyline-boundary tabs directly onto the illuminated harbor/Opera House) with **Blind Self-Calibrating 2×-Supersampled Euclidean Dilation Chamfer** (`dr*=3.70`, `0.5 px` fine shifts + corner-drift penalty) + **2×2 Plaquette Cycle Consensus** (`266/275` MBBs) and exact Checkerboard / 2-Swap / 3-Cycle / Block-Swap polish — independently matched to the identical global minimum by both `Ref-Visual` and `Ref-BlindHybrid` (**46/46 borders exact, 0 shape violations**).
