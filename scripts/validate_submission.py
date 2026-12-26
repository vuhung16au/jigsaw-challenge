#!/usr/bin/env python3
"""Validate a Jigsaw Challenge submission directory without requiring ground truth."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VALID_ROTATIONS = {0, 90, 180, 270}
VALID_TRACKS = {"blind", "reference"}


def validate_submission(sub_dir: Path, puzzle_meta_path: Path, skip_image: bool = False) -> list[str]:
    errors: list[str] = []

    if not sub_dir.is_dir():
        return [f"Submission directory not found: {sub_dir}"]
    if not puzzle_meta_path.is_file():
        return [f"Puzzle metadata not found: {puzzle_meta_path}"]

    meta = json.loads(puzzle_meta_path.read_text(encoding="utf-8"))
    expected_id = meta["puzzleId"]
    rows = int(meta["grid"]["rows"])
    cols = int(meta["grid"]["cols"])
    expected_count = int(meta["pieceCount"])
    expected_ids = {f"piece-{i:03d}" for i in range(1, expected_count + 1)}

    sol_path = sub_dir / "solution.json"
    png_path = sub_dir / "solution.png"
    readme_path = sub_dir / "README.md"

    if not sol_path.is_file():
        errors.append(f"Missing required file: {sol_path}")
        return errors
    if not readme_path.is_file():
        errors.append(f"Missing required file: {readme_path}")
    if not skip_image and not png_path.is_file():
        errors.append(f"Missing required file: {png_path}")

    sol = json.loads(sol_path.read_text(encoding="utf-8"))

    if sol.get("puzzleId") != expected_id:
        errors.append(f"puzzleId mismatch: got {sol.get('puzzleId')!r}, expected {expected_id!r}")

    track = sol.get("solverMode") or sol.get("metadata", {}).get("track")
    if track not in VALID_TRACKS:
        errors.append(f"Invalid solverMode/track: {track!r} (expected one of {sorted(VALID_TRACKS)})")

    grid = sol.get("grid", {})
    if grid.get("rows") != rows or grid.get("cols") != cols:
        errors.append(f"grid mismatch: got {grid}, expected {{'rows': {rows}, 'cols': {cols}}}")

    pieces = sol.get("pieces")
    if not isinstance(pieces, list):
        errors.append("'pieces' must be a list")
        return errors

    if len(pieces) != expected_count:
        errors.append(f"pieceCount mismatch: got {len(pieces)} entries, expected {expected_count}")

    seen_ids: set[str] = set()
    seen_cells: set[tuple[int, int]] = set()
    for idx, p in enumerate(pieces):
        pid = p.get("id")
        if not isinstance(pid, str) or pid not in expected_ids:
            errors.append(f"pieces[{idx}] has invalid id: {pid!r}")
        elif pid in seen_ids:
            errors.append(f"Duplicate piece id: {pid}")
        else:
            seen_ids.add(pid)

        gp = p.get("gridPos")
        if not isinstance(gp, dict) or "row" not in gp or "col" not in gp:
            errors.append(f"pieces[{idx}] ({pid}) missing gridPos.row/col")
            continue
        r, c = gp["row"], gp["col"]
        if not (isinstance(r, int) and isinstance(c, int) and 0 <= r < rows and 0 <= c < cols):
            errors.append(f"pieces[{idx}] ({pid}) out-of-bounds gridPos: ({r}, {c})")
        elif (r, c) in seen_cells:
            errors.append(f"Overlapping gridPos ({r}, {c}) on piece {pid}")
        else:
            seen_cells.add((r, c))

        rot = p.get("rotationDeg")
        if rot not in VALID_ROTATIONS:
            errors.append(f"pieces[{idx}] ({pid}) invalid rotationDeg: {rot!r} (expected 0, 90, 180, or 270)")

    missing_ids = expected_ids - seen_ids
    if missing_ids:
        sample = sorted(missing_ids)[:5]
        errors.append(f"Missing {len(missing_ids)} piece id(s), e.g. {sample}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Jigsaw Challenge submission")
    parser.add_argument("submission_dir", type=Path, help="Path to submissions/<handle>-<model>/<puzzle>/<track>")
    parser.add_argument("puzzle_meta", type=Path, help="Path to puzzles/<puzzle>/puzzle.json")
    parser.add_argument("--skip-image", action="store_true", help="Skip checking solution.png existence")
    args = parser.parse_args(argv)

    errors = validate_submission(args.submission_dir, args.puzzle_meta, skip_image=args.skip_image)
    if errors:
        print(f"INVALID ({len(errors)} error(s)):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"VALID: {args.submission_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
