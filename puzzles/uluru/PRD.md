# Sample PRD — Uluru (500 Pieces)

Reconstruct the **25 × 20 (500-piece)** Uluru jigsaw puzzle from `puzzles/uluru/pieces/piece-001.png`..`piece-500.png`.

- Pieces are shuffled anonymously and randomly rotated by `0°`, `90°`, `180°`, or `270°` CW.
- **Track A (`blind`)**: Do **not** open `puzzles/uluru/reference/ULURU-original.jpg`.
- **Track B (`reference`)**: You may use `puzzles/uluru/reference/ULURU-original.jpg`.
- Output `solution.json` (matching root [`PRD.md`](../../PRD.md)), `solution.png`, and `README.md`.
- Validate with:
  ```bash
  python3 scripts/validate_submission.py <submission-dir> puzzles/uluru/puzzle.json
  ```

## Tips
- Piece edges have a bright cut-line halo (~7–8 px when scaled up) — inspect edge pixels before computing seam costs.
- The 4 corners and 82 border edges anchor the perimeter cleanly; blue sky/cloud patches challenge greedy matching.
