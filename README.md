# Jigsaw Challenge

Use your AI coding assistant and computer vision skills to solve real shuffled, randomly rotated jigsaw puzzles — and compare how different AI models (Gemini, ChatGPT, Claude, open models, etc.) perform side-by-side!

## Puzzles

| Puzzle | Grid | Pieces | Challenge Notes | Folder |
| :--- | :---: | :---: | :--- | :--- |
| **Uluru** | 25 × 20 | 500 | Clear sky/cloud gradients, red rock ridges, golden grass | [`puzzles/uluru/`](puzzles/uluru/) |
| **Vivid Sydney** | 15 × 10 | 150 | Illuminated skyline & harbour + **pure-black night sky** rows | [`puzzles/vivid-sydney/`](puzzles/vivid-sydney/) |

All pieces in `puzzles/<slug>/pieces/` are anonymous RGBA PNGs (`piece-001.png`..`piece-N.png`) shuffled with mixed random `0° / 90° / 180° / 270°` CW rotations. Ground truth is kept private by the maintainer so every PR is graded objectively.

## Two Challenge Tracks

1. **Track A — Blind (`blind`)**: Solve strictly from `pieces/` and `puzzle.json`. **Do not** open or feed `reference/` into your solver.
2. **Track B — Reference-Assisted (`reference`)**: Solve using both `pieces/` and `reference/`.

We encourage trying **both** tracks and sharing what worked (and what failed!).

## Leaderboard

| Submission | Model | Puzzle | Track | Exact (pos+rot) | Pos Exact | Rot Exact | Adjacency | Mean Err |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `vuhung16au-gemini-carbon-medium` | `Gemini Carbon · medium` (27 Dec 2026) | `uluru` | `reference` | **100.0%** (500/500) | 100.0% | 100.0% | 100.0% | 0.00 |
| `vuhung16au-gemini-helium-xhigh` | `Gemini Helium · xhigh` (27 Dec 2026) | `uluru` | `reference` | **100.0%** (500/500) | 100.0% | 100.0% | 100.0% | 0.00 |
| `vuhung16au-gemini-helium-high` | `Gemini Helium · high` (27 Dec 2026) | `uluru` | `reference` | **100.0%** (500/500) | 100.0% | 100.0% | 100.0% | 0.00 |
| `vuhung16au-gemini` | `Gemini Helium · medium` (27 Dec 2026) | `uluru` | `reference` | 95.0% (475/500) | 96.0% | 97.0% | 93.09% | 0.26 |
| `vuhung16au-gemini-carbon-medium` | `Gemini Carbon · medium` (27 Dec 2026) | `uluru` | `blind` | **2.6%** (13/500) | **2.8%** | 24.0% | **32.25%** | 14.56 |
| `vuhung16au-gemini-helium-high` | `Gemini Helium · high` (27 Dec 2026) | `uluru` | `blind` | 1.2% (6/500) | 1.4% | **36.2%** | 11.94% | 13.98 |
| `vuhung16au-gemini-helium-xhigh` | `Gemini Helium · xhigh` (27 Dec 2026) | `uluru` | `blind` | 0.8% (4/500) | 1.2% | 30.2% | 14.87% | 16.01 |
| `vuhung16au-gemini` | `Gemini Helium · medium` (27 Dec 2026) | `uluru` | `blind` | 0.8% (4/500) | 1.2% | 24.8% | 6.91% | **13.16** |
| `vuhung16au-gemini-carbon-medium` | `Gemini Carbon · medium` (27 Dec 2026) | `vivid-sydney` | `reference` | **88.0%** (132/150) | **88.0%** | **96.0%** | **82.91%** | **0.63** |
| `vuhung16au-gemini-helium-xhigh` | `Gemini Helium · xhigh` (27 Dec 2026) | `vivid-sydney` | `reference` | **88.0%** (132/150) | **88.0%** | **96.0%** | **82.91%** | **0.63** |
| `vuhung16au-gemini-helium-high` | `Gemini Helium · high` (27 Dec 2026) | `vivid-sydney` | `reference` | 77.33% (116/150) | 77.33% | 92.67% | 73.09% | 1.11 |
| `vuhung16au-gemini` | `Gemini Helium · medium` (27 Dec 2026) | `vivid-sydney` | `reference` | 64.67% (97/150) | 64.67% | 88.0% | 60.73% | 2.33 |
| `vuhung16au-gemini` | `Gemini Helium · medium` (27 Dec 2026) | `vivid-sydney` | `blind` | **2.0%** (3/150) | **4.0%** | **24.0%** | 9.09% | 7.43 |
| `vuhung16au-gemini-carbon-medium` | `Gemini Carbon · medium` (27 Dec 2026) | `vivid-sydney` | `blind` | 1.33% (2/150) | 1.33% | 12.0% | **37.82%** | **7.19** |
| `vuhung16au-gemini-helium-xhigh` | `Gemini Helium · xhigh` (27 Dec 2026) | `vivid-sydney` | `blind` | 0.67% (1/150) | 0.67% | 8.67% | 25.45% | 7.56 |
| `vuhung16au-gemini-helium-high` | `Gemini Helium · high` (27 Dec 2026) | `vivid-sydney` | `blind` | 0.67% (1/150) | 0.67% | 3.33% | 15.64% | 7.71 |

> Sorted within each `(puzzle, track)` by **Exact (pos+rot) %** (and **Adjacency %** for tie-breaking). Models tested as of 27 Dec 2026: `Gemini Helium · medium` (baseline), `Gemini Helium · high` (dilated cut-line shape + halo-free MGC + Best-Buddy growing + exhaustive 2-swap), `Gemini Helium · xhigh` (auto-detected cut-line rim `dr=3/4, ci=6` + contour-following MGC + single-anchor Kruskal + monotonic 3-cycle polish), and `Gemini Carbon · medium` (border-pure Kruskal + **Multi-Cluster Rigid Docking** + **Red-Black Checkerboard Global Hungarian Refinement**).

## Quick Start

1. Read [`PRD.md`](PRD.md) (or a puzzle-specific `puzzles/<slug>/PRD.md`) — paste or adapt it as the prompt for your AI model.
2. Run your solver to produce `solution.json` and `solution.png`.
3. Validate your submission schema before opening a PR:
   ```bash
   python3 scripts/validate_submission.py submissions/<handle>-<model>/uluru/blind puzzles/uluru/puzzle.json
   ```
4. Submit a Pull Request following [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Official Grading Metrics

Maintainers score each valid PR against the private `ground-truth.json`:
- **Exact %** (right `(row, col)` **and** right `rotationDeg`; Track A also checks `0°/180°` canonical alignment)
- **Position Exact %**
- **Rotation Exact %**
- **Neighbor Adjacency %** (rotation/translation invariant)
- **Mean Manhattan Error**

## License

MIT License — © 2026 Vu Hung Nguyen. See [`LICENSE`](LICENSE).
