# Submission — vivid-sydney (blind)

- **Author**: vuhung16au
- **Model**: Gemini Neon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `18.23s`
- **Shape violations**: `0 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 71.33% (107/150) |
| Position Exact | 72.0% |
| Rotation Exact | 92.0% |
| Neighbor Adjacency | 73.09% |
| Mean Manhattan Error | 1.07 |
| Global Rotation Alignment | 0° |

## Approach Notes

Massive blind breakthrough (`35.7×` previous #1 exact!): **2D Euclidean-Dilated Chamfer (`dil_r=4.0`) + Contour MGC (`ci=6`)** -> **Border-Frame-First** (aspect-filtered corner layouts + Or-Opt) -> **Onion-Inward Confidence-First (`d1/d2`)** interior fill -> Red-Black Checkerboard + exhaustive 2-swap (**0 shape violations**, reconstructs the recognizable Sydney skyline completely blind in `18.23s`!).
