# Submission — uluru (blind)

- **Author**: vuhung16au
- **Model**: Gemini Neon · high (as of 27 Dec 2026)
- **Tool**: Antigravity
- **Track**: `blind`
- **Grid**: `25 × 20` (`500` pieces)
- **Runtime**: `75.02s`
- **Shape violations**: `0 / 955`

## Official Metrics

| Metric | Value |
| :--- | :---: |
| Exact (pos + rot) | 15.6% (78/500) |
| Position Exact | 15.8% |
| Rotation Exact | 44.4% |
| Neighbor Adjacency | 18.12% |
| Mean Manhattan Error | 9.52 |
| Global Rotation Alignment | 180° |

## Approach Notes

First blind solver to break into double-digit exact accuracy on 500-piece Uluru (`6×` previous #1!). Uses **Border-Frame-First** (all 12 distinct rectangular corner layouts + `O(1)` 2-swap/Or-Opt -> `57/86` border pieces exact!) + **Onion-Inward Confidence-First (`d1/d2`)** interior growth using 2D Euclidean-dilated Chamfer (`dil_r=3.5`) + Contour MGC (`ci=5`) + Red-Black Checkerboard polish (**0 shape violations**).
