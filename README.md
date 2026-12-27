# Jigsaw Challenge

[![Live Leaderboard](https://img.shields.io/badge/Live_Leaderboard-jigsaw--challenge.pages.dev-22d3ee?style=flat-square)](https://jigsaw-challenge.pages.dev)
[![GitHub Repo](https://img.shields.io/badge/GitHub-vuhung16au%2Fjigsaw--challenge-2563eb?style=flat-square)](https://github.com/vuhung16au/jigsaw-challenge)

Use your AI coding assistant and computer vision skills to solve real shuffled, randomly rotated jigsaw puzzles — and compare how different AI models (Gemini, ChatGPT, Claude, DeepSeek, GLM, open models, etc.) perform side-by-side!

> **Live Leaderboard:** [**https://jigsaw-challenge.pages.dev**](https://jigsaw-challenge.pages.dev) (auto-generated from [`LEADERBOARD.md`](LEADERBOARD.md))

## Video Demo

[![Watch: AI Solves a 500-Piece Uluru Jigsaw Puzzle (Blind vs Reference)](https://img.youtube.com/vi/ImUdrbu_lAY/maxresdefault.jpg)](https://youtu.be/ImUdrbu_lAY)

Watch `Gemini Carbon · high` solve the 500-piece Uluru puzzle side-by-side across **Track A (Blind, `37.87s`)** and **Track B (Reference, `88.59s`)** with **100.0% exact accuracy**: [YouTube](https://youtu.be/ImUdrbu_lAY) · [Instagram](https://www.instagram.com/p/DhcSG1FBVyx/)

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

<!-- include: LEADERBOARD.md -->
**Latest highlights:**
- Browse the interactive, sortable, filterable standings at [**https://jigsaw-challenge.pages.dev**](https://jigsaw-challenge.pages.dev).
- See [**`LEADERBOARD.md`**](LEADERBOARD.md) for the raw Markdown standings, model notes, and direct links to each submission's `solution.json`, `solution.png`, and approach notes.

## Quick Start

1. Read [`PRD.md`](PRD.md) (or a puzzle-specific `puzzles/<slug>/PRD.md`) — paste or adapt it as the prompt for your AI model.
2. Run your solver to produce `solution.json` and `solution.png`.
3. Validate your submission schema before opening a PR:
   ```bash
   python3 scripts/validate_submission.py submissions/<handle>-<model>/uluru/blind puzzles/uluru/puzzle.json
   ```
4. Submit a Pull Request following [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Local Build, Video & Deploy

```bash
make site       # Build static Cloudflare Pages leaderboard into dist/
make preview    # Serve dist/ locally at http://127.0.0.1:8788
make deploy     # Build and deploy dist/ to Cloudflare Pages (jigsaw-challenge.pages.dev)
make video      # Render 16:9 Uluru Track A vs Track B MP4 (renders/uluru-track-a-vs-b.mp4)
make validate   # Validate all submission directories
```

Upload-ready YouTube & Instagram metadata for the Uluru showcase video lives in [`docs/uluru-video-social.md`](docs/uluru-video-social.md).

## Official Grading Metrics

Maintainers score each valid PR against the private `ground-truth.json`:
- **Exact %** (right `(row, col)` **and** right `rotationDeg`; Track A also checks `0°/180°` canonical alignment)
- **Position Exact %**
- **Rotation Exact %**
- **Neighbor Adjacency %** (rotation/translation invariant)
- **Mean Manhattan Error**

## License

MIT License — © 2026 Vu Hung Nguyen. See [`LICENSE`](LICENSE).
