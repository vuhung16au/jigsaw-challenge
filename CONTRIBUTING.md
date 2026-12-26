# Contributing a Submission

Thank you for participating in **Jigsaw Challenge**!

## Submission Directory Layout

Place your solution under:

```text
submissions/<github-handle>-<model-slug>/<puzzle>/<track>/
├── solution.json    # Required — standardized grid & rotation assignments
├── solution.png     # Required — rendered composite of your solved puzzle
└── README.md        # Required — model, tool, prompt summary, approach, runtime
```

Where:
- `<puzzle>` is `uluru` or `vivid-sydney`
- `<track>` is `blind` (no reference image used) or `reference` (reference image allowed)

## Checklist Before Opening a PR

1. Confirm your `solution.json` follows the schema in [`submissions/README.md`](submissions/README.md).
2. Run the validator (requires Python 3.10+ and Pillow, or standard library if `--skip-image` is passed):
   ```bash
   python3 scripts/validate_submission.py submissions/<handle>-<model>/<puzzle>/<track> puzzles/<puzzle>/puzzle.json
   ```
3. For **Track A (`blind`)**, honestly confirm your solver never opened `puzzles/<puzzle>/reference/`.
4. Do **not** modify `puzzles/` or other participants' submissions.
5. Open a PR with your model name, track(s), and any interesting findings.
