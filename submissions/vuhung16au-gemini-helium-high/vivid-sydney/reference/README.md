# Submission — vivid-sydney (reference)

- **Author**: vuhung16au
- **Model**: Gemini Helium · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `15 × 10` (`150` pieces)
- **Runtime**: `2.08s`
- **Shape violations**: `0 / 275`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 77.33% (116/150) |
| Position Exact | 77.33% |
| Rotation Exact | 92.67% |
| Neighbor Adjacency | 73.09% |
| Mean Manhattan Error | 1.11 |
| Global Rotation Alignment | 0° |

## Approach Notes

Added non-square aspect-ratio penalty + dilated cut-line shape matching + exhaustive 2-swap refinement (+18.0% over initial 59.33% baseline, 0 shape violations!).
