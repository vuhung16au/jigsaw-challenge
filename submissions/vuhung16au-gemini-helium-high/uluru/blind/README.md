# Submission — uluru (blind)

- **Author**: vuhung16au
- **Model**: Gemini Helium · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `15.12s`
- **Shape violations**: `10 / 955`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 1.2% (6/500) |
| Position Exact | 1.4% |
| Rotation Exact | 36.2% |
| Neighbor Adjacency | 11.94% |
| Mean Manhattan Error | 13.98 |
| Global Rotation Alignment | 0° |

## Approach Notes

Best-Buddy core growing using dilated cut-line shape matching + halo-free MGC color continuity (zero reference image). Nearly doubled adjacency vs baseline (6.91% → 11.94%).
