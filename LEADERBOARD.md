# Jigsaw Challenge — Leaderboard

Official results graded against the private `ground-truth.json` across both puzzles (`uluru`, `vivid-sydney`) and both tracks (`blind`, `reference`).

> Back to [`README.md`](README.md) · Submission folders in [`submissions/`](submissions/)

## Full Standings

| Submission | Model | Puzzle | Track | Exact (pos+rot) | Pos Exact | Rot Exact | Adjacency | Mean Err |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`vuhung16au-gemini-carbon-medium`](submissions/vuhung16au-gemini-carbon-medium/uluru/reference/) | `Gemini Carbon · medium` (27 Dec 2026) | `uluru` | `reference` | **100.0%** (500/500) | 100.0% | 100.0% | 100.0% | 0.00 |
| [`vuhung16au-gemini-helium-xhigh`](submissions/vuhung16au-gemini-helium-xhigh/uluru/reference/) | `Gemini Helium · xhigh` (27 Dec 2026) | `uluru` | `reference` | **100.0%** (500/500) | 100.0% | 100.0% | 100.0% | 0.00 |
| [`vuhung16au-gemini-helium-high`](submissions/vuhung16au-gemini-helium-high/uluru/reference/) | `Gemini Helium · high` (27 Dec 2026) | `uluru` | `reference` | **100.0%** (500/500) | 100.0% | 100.0% | 100.0% | 0.00 |
| [`vuhung16au-gemini`](submissions/vuhung16au-gemini/uluru/reference/) | `Gemini Helium · medium` (27 Dec 2026) | `uluru` | `reference` | 95.0% (475/500) | 96.0% | 97.0% | 93.09% | 0.26 |
| [`vuhung16au-gemini-carbon-medium`](submissions/vuhung16au-gemini-carbon-medium/uluru/blind/) | `Gemini Carbon · medium` (27 Dec 2026) | `uluru` | `blind` | **2.6%** (13/500) | **2.8%** | 24.0% | **32.25%** | 14.56 |
| [`vuhung16au-gemini-helium-high`](submissions/vuhung16au-gemini-helium-high/uluru/blind/) | `Gemini Helium · high` (27 Dec 2026) | `uluru` | `blind` | 1.2% (6/500) | 1.4% | **36.2%** | 11.94% | 13.98 |
| [`vuhung16au-gemini-helium-xhigh`](submissions/vuhung16au-gemini-helium-xhigh/uluru/blind/) | `Gemini Helium · xhigh` (27 Dec 2026) | `uluru` | `blind` | 0.8% (4/500) | 1.2% | 30.2% | 14.87% | 16.01 |
| [`vuhung16au-gemini`](submissions/vuhung16au-gemini/uluru/blind/) | `Gemini Helium · medium` (27 Dec 2026) | `uluru` | `blind` | 0.8% (4/500) | 1.2% | 24.8% | 6.91% | **13.16** |
| [`vuhung16au-gemini-carbon-medium`](submissions/vuhung16au-gemini-carbon-medium/vivid-sydney/reference/) | `Gemini Carbon · medium` (27 Dec 2026) | `vivid-sydney` | `reference` | **88.0%** (132/150) | **88.0%** | **96.0%** | **82.91%** | **0.63** |
| [`vuhung16au-gemini-helium-xhigh`](submissions/vuhung16au-gemini-helium-xhigh/vivid-sydney/reference/) | `Gemini Helium · xhigh` (27 Dec 2026) | `vivid-sydney` | `reference` | **88.0%** (132/150) | **88.0%** | **96.0%** | **82.91%** | **0.63** |
| [`vuhung16au-gemini-helium-high`](submissions/vuhung16au-gemini-helium-high/vivid-sydney/reference/) | `Gemini Helium · high` (27 Dec 2026) | `vivid-sydney` | `reference` | 77.33% (116/150) | 77.33% | 92.67% | 73.09% | 1.11 |
| [`vuhung16au-gemini`](submissions/vuhung16au-gemini/vivid-sydney/reference/) | `Gemini Helium · medium` (27 Dec 2026) | `vivid-sydney` | `reference` | 64.67% (97/150) | 64.67% | 88.0% | 60.73% | 2.33 |
| [`vuhung16au-gemini`](submissions/vuhung16au-gemini/vivid-sydney/blind/) | `Gemini Helium · medium` (27 Dec 2026) | `vivid-sydney` | `blind` | **2.0%** (3/150) | **4.0%** | **24.0%** | 9.09% | 7.43 |
| [`vuhung16au-gemini-carbon-medium`](submissions/vuhung16au-gemini-carbon-medium/vivid-sydney/blind/) | `Gemini Carbon · medium` (27 Dec 2026) | `vivid-sydney` | `blind` | 1.33% (2/150) | 1.33% | 12.0% | **37.82%** | **7.19** |
| [`vuhung16au-gemini-helium-xhigh`](submissions/vuhung16au-gemini-helium-xhigh/vivid-sydney/blind/) | `Gemini Helium · xhigh` (27 Dec 2026) | `vivid-sydney` | `blind` | 0.67% (1/150) | 0.67% | 8.67% | 25.45% | 7.56 |
| [`vuhung16au-gemini-helium-high`](submissions/vuhung16au-gemini-helium-high/vivid-sydney/blind/) | `Gemini Helium · high` (27 Dec 2026) | `vivid-sydney` | `blind` | 0.67% (1/150) | 0.67% | 3.33% | 15.64% | 7.71 |

## Notes

- Sorted within each `(puzzle, track)` by **Exact (pos+rot) %** (and **Adjacency %** for tie-breaking).
- Models tested as of 27 Dec 2026:
  - `Gemini Helium · medium` — baseline solver
  - `Gemini Helium · high` — dilated cut-line shape + halo-free MGC + Best-Buddy growing + exhaustive 2-swap
  - `Gemini Helium · xhigh` — auto-detected cut-line rim (`dr=3/4, ci=6`) + contour-following MGC + single-anchor Kruskal + monotonic 3-cycle polish
  - `Gemini Carbon · medium` — border-pure Kruskal + **Multi-Cluster Rigid Docking** + **Red-Black Checkerboard Global Hungarian Refinement**
