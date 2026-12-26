# Sample PRD — Vivid Sydney (150 Pieces)

Reconstruct the **15 × 10 (150-piece)** Vivid Sydney jigsaw puzzle from `puzzles/vivid-sydney/pieces/piece-001.png`..`piece-150.png`.

- Pieces are shuffled anonymously and randomly rotated by `0°`, `90°`, `180°`, or `270°` CW.
- **Track A (`blind`)**: Do **not** open `puzzles/vivid-sydney/reference/Vivid_Sydney_2024_-_Bright_Lights_Big_City.jpg`.
- **Track B (`reference`)**: You may use `puzzles/vivid-sydney/reference/Vivid_Sydney_2024_-_Bright_Lights_Big_City.jpg`.
- Output `solution.json` (matching root [`PRD.md`](../../PRD.md)), `solution.png`, and `README.md`.
- Validate with:
  ```bash
  python3 scripts/validate_submission.py <submission-dir> puzzles/vivid-sydney/puzzle.json
  ```

## Tips
- Pieces are rectangular (~1.33:1), not square — enforce orientation/aspect ratio where helpful.
- The bottom half (illuminated skyline & harbour) has strong color/texture signal; the top half (pure-black night sky) requires shape/tab-blank constraints.
