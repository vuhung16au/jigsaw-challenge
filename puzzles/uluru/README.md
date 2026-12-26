# Uluru Jigsaw Puzzle (500 Pieces)

- **Grid**: `25 columns × 20 rows` (`500` pieces)
- **Pieces**: [`pieces/`](pieces/) — 500 anonymous RGBA PNGs shuffled with mixed random `0° / 90° / 180° / 270°` CW rotations
- **Scattered preview**: [`scattered.png`](scattered.png)
- **Reference image (Track B only)**: [`reference/ULURU-original.jpg`](reference/ULURU-original.jpg)

## Tracks

- **Track A (`blind`)**: Use only `pieces/` and `puzzle.json`. Do not read `reference/`.
- **Track B (`reference`)**: Use both `pieces/` and `reference/`.

## Validate Your Submission

```bash
python3 scripts/validate_submission.py submissions/<handle>-<model>/uluru/blind puzzles/uluru/puzzle.json
```
