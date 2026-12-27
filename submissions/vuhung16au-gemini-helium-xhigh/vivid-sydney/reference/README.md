# Submission — vivid-sydney (reference)

- **Author**: vuhung16au
- **Model**: Gemini Helium · xhigh (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `15 × 10` (`150` pieces)
- **Shape violations**: `0 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 88.0% (132/150) |
| Position Exact | 88.0% |
| Rotation Exact | 96.0% |
| Neighbor Adjacency | 82.91% |
| Mean Manhattan Error | 0.63 |
| Global Rotation Alignment | 0° |

## Approach Notes

Exact auto-detected cut-line rim (`dr=4, ci=6`) + non-square aspect ratio + shape-weighted seam matching (`0.88/0.12`) + exhaustive 2-swap & monotonic 3-cycle polish. Converged identically across `seam_w ∈ {0.012, 0.018, 0.024}` with **0 shape violations** (+28.67% over initial 59.33%, +23.33% over medium, +10.67% over high!).
