# Sample PRD / Prompt — Jigsaw Challenge

> Copy or adapt this PRD as the starting prompt for your AI coding assistant (Gemini, ChatGPT, Claude, etc.).

## Objective

Given a folder of shuffled, randomly rotated (`0° / 90° / 180° / 270°` CW) RGBA jigsaw piece PNGs (`puzzles/<puzzle>/pieces/piece-*.png`) and public metadata (`puzzles/<puzzle>/puzzle.json`), reconstruct the complete puzzle grid and output:

1. `solution.json` matching the standardized schema below
2. `solution.png` visually compositing all placed pieces in their solved positions and rotations
3. `README.md` documenting your approach, model, runtime, and lessons learned

## Rules

- **Track A (`blind`)**: Use **only** `pieces/` and `puzzle.json`. Do **not** read or pass `reference/` to your solver.
- **Track B (`reference`)**: You may use both `pieces/` and `reference/`.
- Every piece ID must appear **exactly once**.
- Every `(row, col)` cell in `[0..rows-1] × [0..cols-1]` must be occupied **exactly once** (zero overlaps, zero gaps).
- `rotationDeg` must be one of `0`, `90`, `180`, `270` (clockwise rotation applied to the input PNG in `pieces/` to place it upright on the board).

## Required `solution.json` Schema

```json
{
  "puzzleId": "<uluru|vivid-sydney>",
  "solverMode": "<blind|reference>",
  "grid": { "rows": 20, "cols": 25 },
  "pieceCount": 500,
  "metadata": {
    "author": "<github-handle>",
    "model": "<model-name>",
    "tool": "<cli-or-ide>",
    "track": "<blind|reference>",
    "runtimeSeconds": 12.3,
    "humanInterventions": "none"
  },
  "pieces": [
    { "id": "piece-001", "gridPos": { "row": 0, "col": 0 }, "rotationDeg": 0 }
  ]
}
```

## Verification

Before submitting, run:

```bash
python3 scripts/validate_submission.py <submission-dir> puzzles/<puzzle>/puzzle.json
```

## Tips

- Inspect piece edges carefully: digital cut lines can leave a thin bright halo around piece perimeters.
- Classify outer border sides (`flat` vs `tab` vs `blank`) to anchor the 4 corners and perimeter cleanly.
- Expect uniform regions (bright blue sky in `uluru`, pure-black night sky in `vivid-sydney`) to stress greedy solvers — try global matching, best-buddy merging, or backtracking!
