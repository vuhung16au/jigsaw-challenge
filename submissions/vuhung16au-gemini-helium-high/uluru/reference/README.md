# Submission — uluru (reference)

- **Author**: vuhung16au
- **Model**: Gemini Helium · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `reference`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `23.36s`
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

Perfect 500/500 reconstruction using halo-free native LAB/NCC + dilated cut-line shape matching + exhaustive 2-swap refinement.
