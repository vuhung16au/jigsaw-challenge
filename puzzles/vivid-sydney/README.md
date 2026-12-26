# Vivid Sydney Jigsaw Puzzle (150 Pieces)

- **Grid**: `15 columns × 10 rows` (`150` pieces, `2:1` aspect ratio)
- **Pieces**: [`pieces/`](pieces/) — 150 anonymous RGBA PNGs shuffled with mixed random `0° / 90° / 180° / 270°` CW rotations
- **Scattered preview**: [`scattered.png`](scattered.png)
- **Reference image (Track B only)**: [`reference/Vivid_Sydney_2024_-_Bright_Lights_Big_City.jpg`](reference/Vivid_Sydney_2024_-_Bright_Lights_Big_City.jpg)

## Difficulty Note

While smaller than Uluru (`150` vs `500` pieces), the **top 4 rows contain pure-black night sky** where ~50 pieces are visually near-identical `(0, 0, 0)`. Solving them accurately rewards **tab/blank shape matching** and using the non-square `~1.33:1` piece aspect ratio!

## Validate Your Submission

```bash
python3 scripts/validate_submission.py submissions/<handle>-<model>/vivid-sydney/blind puzzles/vivid-sydney/puzzle.json
```
