#!/usr/bin/env python3
"""Render a 16:9 (1920x1080, 30fps) split-screen MP4 comparing Track A (Blind)
vs Track B (Reference-Assisted) solving the 500-piece Uluru jigsaw puzzle.

Uses ONLY public puzzle files (`puzzles/uluru/`) and the public
`vuhung16au-gemini-carbon-high` submission solutions.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1920, 1080
FPS = 30
TOTAL_SEC = 58
TOTAL_FRAMES = FPS * TOTAL_SEC  # 1740 frames

# Editorial Palette (RGB) — matches https://jigsaw-challenge.pages.dev/
BOOK_PURPLE = (60, 16, 83)     # RGB(60, 16, 83)   #3C1053
BOOK_RED = (242, 18, 12)       # RGB(242, 18, 12)  #F2120C
BOOK_BLACK = (0, 0, 0)         # RGB(0, 0, 0)      #000000
BOOK_WHITE = (255, 255, 255)   # RGB(255, 255, 255) #FFFFFF
LAW_PURPLE = (181, 24, 37)     # RGB(181, 24, 37)  #B51825
WARM_STONE = (145, 139, 131)   # RGB(145, 139, 131) #918B83
DEEP_CHARCOAL = (48, 44, 42)   # RGB(48, 44, 42)   #302C2A
SOFT_IVORY = (242, 239, 235)   # RGB(242, 239, 235) #F2EFEB

# Semantic mappings
BG = SOFT_IVORY
SURFACE = BOOK_WHITE
BORDER = WARM_STONE
TEXT = DEEP_CHARCOAL
MUTED = WARM_STONE
TRACK_A_COLOR = BOOK_PURPLE
TRACK_B_COLOR = LAW_PURPLE
BOARD_BG = DEEP_CHARCOAL
GRID_LINE = (76, 70, 66)

# Layout geometry for split-screen boards
LEFT_X, RIGHT_X = 48, 972
PANEL_W, PANEL_H = 900, 720
BOARD_Y = 148

# Timeline frame boundaries (at 30 fps)
F_INTRO_END = 6 * FPS       # 0:06 (180)
F_PHASE1_END = 11 * FPS     # 0:11 (330)
F_PHASE2_END = 26 * FPS     # 0:26 (780)
F_PHASE3_END = 44 * FPS     # 0:44 (1320)
F_LOCK_END = 50 * FPS       # 0:50 (1500)
F_END = TOTAL_FRAMES        # 0:58 (1740)

CHAPTERS = [
    (0, F_INTRO_END, "Intro & Rules"),
    (F_INTRO_END, F_PHASE1_END, "Scattered"),
    (F_PHASE1_END, F_PHASE2_END, "Strategy"),
    (F_PHASE2_END, F_PHASE3_END, "Sky & Clouds"),
    (F_PHASE3_END, F_LOCK_END, "500/500 Lock"),
    (F_LOCK_END, F_END, "Scorecard"),
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    )
    for fp in candidates:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def compute_piece_body_center_and_dims(im_arr: np.ndarray) -> tuple[float, float, float, float]:
    """Estimate (body_cx, body_cy, body_w, body_h) directly from the alpha mask."""
    a = (im_arr[:, :, 3] > 127).astype(np.uint8)
    ys, xs = np.where(a > 0)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    sub = a[y0 : y1 + 1, x0 : x1 + 1]
    ph, pw = sub.shape
    row_occ = sub.sum(axis=1) / float(max(1, pw))
    col_occ = sub.sum(axis=0) / float(max(1, ph))

    def edge_idx(occ: np.ndarray) -> int:
        if float(occ[: min(5, len(occ))].max()) >= 0.72:
            return int(np.argmax(occ >= 0.65))
        idxs = np.where(occ >= 0.45)[0]
        return int(idxs[0]) if len(idxs) else 0

    t = edge_idx(row_occ)
    b = ph - 1 - edge_idx(row_occ[::-1])
    l = edge_idx(col_occ)
    r = pw - 1 - edge_idx(col_occ[::-1])
    bx0, by0 = x0 + l, y0 + t
    bw, bh = max(8.0, float(r - l + 1)), max(8.0, float(b - t + 1))
    return bx0 + 0.5 * bw, by0 + 0.5 * bh, bw, bh


def prepare_pieces(
    pieces_dir: Path,
    piece_ids: list[str],
    sol_map: dict[str, dict[str, Any]],
    rows: int,
    cols: int,
    cell_w: float,
    cell_h: float,
    board_ox: float,
    board_oy: float,
    raw_cache: dict[str, tuple[np.ndarray, tuple[float, float, float, float]]],
    med_body_w: float,
    med_body_h: float,
) -> list[dict[str, Any]]:
    """Pre-rotate and scale all 500 pieces for exact interlocking registration."""
    sx = cell_w / med_body_w
    sy = cell_h / med_body_h
    scale = 0.5 * (sx + sy)
    prepared: list[dict[str, Any]] = []

    for pid in piece_ids:
        im_arr, (cx0, cy0, _, _) = raw_cache[pid]
        entry = sol_map[pid]
        r = int(entry["gridPos"]["row"])
        c = int(entry["gridPos"]["col"])
        rot_deg = int(entry["rotationDeg"]) % 360
        rot_k = rot_deg // 90

        h0, w0 = im_arr.shape[:2]
        if rot_k == 0:
            rot_arr = im_arr
            rcx, rcy = cx0, cy0
        elif rot_k == 1:
            rot_arr = np.rot90(im_arr, k=3)
            rcx, rcy = h0 - 1.0 - cy0, cx0
        elif rot_k == 2:
            rot_arr = np.rot90(im_arr, k=2)
            rcx, rcy = w0 - 1.0 - cx0, h0 - 1.0 - cy0
        else:
            rot_arr = np.rot90(im_arr, k=1)
            rcx, rcy = cy0, w0 - 1.0 - cx0

        nw = max(1, int(round(rot_arr.shape[1] * scale)))
        nh = max(1, int(round(rot_arr.shape[0] * scale)))
        pil_img = Image.fromarray(rot_arr).resize((nw, nh), Image.Resampling.LANCZOS)

        px = int(round(board_ox + (c + 0.5) * cell_w - rcx * scale))
        py = int(round(board_oy + (r + 0.5) * cell_h - rcy * scale))

        # Interior texture energy (used for Track B landmark-first ordering)
        gray = cv2.cvtColor(im_arr[:, :, :3], cv2.COLOR_RGB2GRAY).astype(np.float32)
        mask = im_arr[:, :, 3] > 127
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
        gmag = np.hypot(gx, gy)
        # Boost warm reddish/golden pixels (Uluru rock & grass) slightly so landmark contrast is unmistakable
        rgb = im_arr[:, :, :3][mask].astype(np.float32)
        warmth = float(np.mean(np.maximum(0.0, rgb[:, 0] - rgb[:, 2]))) if len(rgb) else 0.0
        tex = float(np.mean(gmag[mask])) + 0.45 * warmth if np.any(mask) else 0.0

        prepared.append(
            {
                "id": pid,
                "row": r,
                "col": c,
                "px": px,
                "py": py,
                "img": pil_img,
                "texture": tex,
            }
        )
    return prepared


def order_track_a_blind(items: list[dict[str, Any]], rows: int, cols: int) -> list[dict[str, Any]]:
    """Track A (Blind): Outer border ring first (CW), then 2x2 BFS wave percolation from (0,0)."""
    def is_border(it: dict[str, Any]) -> bool:
        return it["row"] in (0, rows - 1) or it["col"] in (0, cols - 1)

    def border_key(it: dict[str, Any]) -> tuple[int, int]:
        r, c = it["row"], it["col"]
        if r == 0:
            return (0, c)
        if c == cols - 1:
            return (1, r)
        if r == rows - 1:
            return (2, -c)
        return (3, -r)

    borders = sorted([it for it in items if is_border(it)], key=border_key)
    interiors = sorted(
        [it for it in items if not is_border(it)],
        key=lambda it: (it["row"] + it["col"], abs(it["row"] - it["col"]), it["row"]),
    )
    return borders + interiors


def order_track_b_reference(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Track B (Reference): Visual landmarks (Uluru rock & grass texture) first, sky last."""
    return sorted(items, key=lambda it: (-it["texture"], -it["row"], it["col"]))


def build_scattered_mosaic(
    raw_cache: dict[str, tuple[np.ndarray, tuple[float, float, float, float]]],
    piece_ids: list[str],
    w: int,
    h: int,
    seed: int = 42,
    dim_alpha: float = 1.0,
) -> Image.Image:
    """Create a scattered, randomly rotated piece backdrop image."""
    rng = np.random.default_rng(seed)
    canvas = Image.new("RGBA", (w, h), (*BOARD_BG, 255))
    sample_ids = list(piece_ids)
    rng.shuffle(sample_ids)
    step_x = w / 25.0
    step_y = h / 20.0
    for idx, pid in enumerate(sample_ids):
        r, c = divmod(idx, 25)
        arr, _ = raw_cache[pid]
        scale = min(step_x, step_y) / 96.0 * float(rng.uniform(0.88, 1.08))
        nw = max(8, int(round(arr.shape[1] * scale)))
        nh = max(8, int(round(arr.shape[0] * scale)))
        p = Image.fromarray(arr).resize((nw, nh), Image.Resampling.BILINEAR)
        # Keep existing random orientation plus tiny playful jitter for visual scatter
        ang = float(rng.uniform(-14.0, 14.0))
        p = p.rotate(ang, expand=True, resample=Image.Resampling.BILINEAR)
        if dim_alpha < 1.0:
            r_c, g_c, b_c, a_c = p.split()
            a_c = a_c.point(lambda v: int(v * dim_alpha))
            p = Image.merge("RGBA", (r_c, g_c, b_c, a_c))
        cx = int(round((c + 0.5) * step_x + rng.uniform(-6, 6) - p.width / 2))
        cy = int(round((r + 0.5) * step_y + rng.uniform(-6, 6) - p.height / 2))
        canvas.alpha_composite(p, (max(-p.width // 2, cx), max(-p.height // 2, cy)))
    return canvas.convert("RGB")


def alpha_composite_safe(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
    """Alpha-composite src onto dst safely even when src extends slightly beyond dst bounds."""
    sx0 = max(0, -x)
    sy0 = max(0, -y)
    dx0 = max(0, x)
    dy0 = max(0, y)
    ov_w = min(src.width - sx0, dst.width - dx0)
    ov_h = min(src.height - sy0, dst.height - dy0)
    if ov_w <= 0 or ov_h <= 0:
        return
    if sx0 == 0 and sy0 == 0 and ov_w == src.width and ov_h == src.height:
        dst.alpha_composite(src, (dx0, dy0))
    else:
        dst.alpha_composite(src.crop((sx0, sy0, sx0 + ov_w, sy0 + ov_h)), (dx0, dy0))


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def placed_count_for_frame(f: int, n_total: int) -> int:
    if f < F_PHASE1_END:
        return 0
    if f < F_PHASE2_END:
        t = (f - F_PHASE1_END) / float(F_PHASE2_END - F_PHASE1_END)
        return int(round(ease_in_out(t) * 235))
    if f < F_PHASE3_END:
        t = (f - F_PHASE2_END) / float(F_PHASE3_END - F_PHASE2_END)
        return 235 + int(round(ease_in_out(t) * (n_total - 235)))
    return n_total


def draw_rounded_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, ...] | None = None,
    outline: tuple[int, ...] | None = None,
    width: int = 1,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_top_accent_bar(draw: ImageDraw.ImageDraw) -> None:
    """Draw a 6px editorial accent bar: bookpurple -> lawpurple -> bookred."""
    h = 6
    x1 = int(WIDTH * 0.62)
    x2 = int(WIDTH * 0.84)
    draw.rectangle((0, 0, x1, h), fill=BOOK_PURPLE)
    draw.rectangle((x1, 0, x2, h), fill=LAW_PURPLE)
    draw.rectangle((x2, 0, WIDTH, h), fill=BOOK_RED)


def draw_progress_bar(draw: ImageDraw.ImageDraw, f: int, fonts: dict[str, Any]) -> None:
    x0, x1 = 48, WIDTH - 48
    y0, y1 = HEIGHT - 54, HEIGHT - 40
    draw_rounded_box(draw, (x0, y0, x1, y1), radius=7, fill=(219, 214, 207), outline=(*WARM_STONE, 120), width=1)
    prog = min(1.0, f / float(TOTAL_FRAMES - 1))
    px = int(round(x0 + prog * (x1 - x0)))
    if px > x0 + 6:
        draw_rounded_box(draw, (x0, y0, px, y1), radius=7, fill=BOOK_PURPLE)
        # Small bookred playhead dot
        draw.ellipse((px - 6, y0 + 1, px + 6, y1 - 1), fill=BOOK_RED)

    # Chapter ticks & labels
    for st, ed, label in CHAPTERS:
        tx = int(round(x0 + (st / float(TOTAL_FRAMES)) * (x1 - x0)))
        if st > 0:
            draw.line([(tx, y0 - 4), (tx, y1 + 4)], fill=SOFT_IVORY, width=3)
        mx = int(round(x0 + ((st + ed) * 0.5 / float(TOTAL_FRAMES)) * (x1 - x0)))
        active = st <= f < ed
        draw.text(
            (mx, y1 + 10),
            label,
            fill=BOOK_PURPLE if active else WARM_STONE,
            font=fonts["tiny_bold"] if active else fonts["tiny"],
            anchor="ma",
        )


def make_intro_frame(mosaic_bg: Image.Image, fonts: dict[str, Any]) -> Image.Image:
    # Resize mosaic backdrop to full 1920x1080 and blend into softivory watermark
    bg_full = mosaic_bg.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR)
    ivory_arr = np.full((HEIGHT, WIDTH, 3), SOFT_IVORY, dtype=np.float32)
    bg_arr = (np.array(bg_full, dtype=np.float32) * 0.14 + ivory_arr * 0.86).astype(np.uint8)
    img = Image.fromarray(bg_arr)
    draw = ImageDraw.Draw(img, "RGBA")
    draw_top_accent_bar(draw)

    draw_rounded_box(draw, (780, 124, 1140, 170), radius=23, fill=(*BOOK_PURPLE, 26), outline=(*BOOK_PURPLE, 110), width=2)
    draw.text((960, 147), "AI JIGSAW CHALLENGE", fill=BOOK_PURPLE, font=fonts["badge"], anchor="mm")

    draw.text((960, 248), "500-Piece Uluru Puzzle", fill=BOOK_BLACK, font=fonts["hero"], anchor="mm")
    draw.text(
        (960, 326),
        "Track A (Blind) vs Track B (Reference-Assisted)",
        fill=DEEP_CHARCOAL,
        font=fonts["subhero"],
        anchor="mm",
    )
    draw.text(
        (960, 378),
        "25 × 20 Grid  ·  500 Shuffled Pieces  ·  Mixed Random 0° / 90° / 180° / 270° Rotations",
        fill=WARM_STONE,
        font=fonts["body_bold"],
        anchor="mm",
    )

    # Track A card
    draw_rounded_box(draw, (170, 456, 920, 770), radius=22, fill=BOOK_WHITE, outline=WARM_STONE, width=2)
    draw_rounded_box(draw, (170, 456, 920, 466), radius=5, fill=BOOK_PURPLE)
    draw_rounded_box(draw, (212, 496, 466, 540), radius=22, fill=BOOK_PURPLE)
    draw.text((339, 518), "TRACK A · BLIND", fill=BOOK_WHITE, font=fonts["badge"], anchor="mm")
    draw.text((212, 578), "No Reference Image Allowed", fill=BOOK_BLACK, font=fonts["card_title"])
    draw.text((212, 628), "• Reads only anonymous pieces/ + puzzle.json", fill=DEEP_CHARCOAL, font=fonts["body"])
    draw.text((212, 668), "• Solves from cut geometry & halo-free edge color", fill=DEEP_CHARCOAL, font=fonts["body"])
    draw.text((212, 708), "• 2×2 plaquette belief propagation (955/955 MBB)", fill=DEEP_CHARCOAL, font=fonts["body"])

    # Track B card
    draw_rounded_box(draw, (1000, 456, 1750, 770), radius=22, fill=BOOK_WHITE, outline=WARM_STONE, width=2)
    draw_rounded_box(draw, (1000, 456, 1750, 466), radius=5, fill=LAW_PURPLE)
    draw_rounded_box(draw, (1042, 496, 1344, 540), radius=22, fill=LAW_PURPLE)
    draw.text((1193, 518), "TRACK B · REFERENCE", fill=BOOK_WHITE, font=fonts["badge"], anchor="mm")
    draw.text((1042, 578), "Reference Image Allowed", fill=BOOK_BLACK, font=fonts["card_title"])
    draw.text((1042, 628), "• Uses pieces/ + reference/ULURU-original.jpg", fill=DEEP_CHARCOAL, font=fonts["body"])
    draw.text((1042, 668), "• Full-piece (body + tabs) LAB/gradient matching", fill=DEEP_CHARCOAL, font=fonts["body"])
    draw.text((1042, 708), "• Joint seam + visual checkerboard refinement", fill=DEEP_CHARCOAL, font=fonts["body"])

    draw.text(
        (960, 865),
        "Model showcased: Gemini Carbon · high (as of 27 Dec 2026)  ·  Ground truth kept private for grading",
        fill=DEEP_CHARCOAL,
        font=fonts["body"],
        anchor="mm",
    )
    draw.text(
        (960, 920),
        "jigsaw-challenge.pages.dev   ·   github.com/vuhung16au/jigsaw-challenge",
        fill=BOOK_PURPLE,
        font=fonts["body_bold"],
        anchor="mm",
    )
    return img


def make_outro_frame(solved_preview: Image.Image, fonts: dict[str, Any]) -> Image.Image:
    ivory_arr = np.full((HEIGHT, WIDTH, 3), SOFT_IVORY, dtype=np.float32)
    bg_arr = (
        np.array(solved_preview.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR), dtype=np.float32) * 0.12
        + ivory_arr * 0.88
    ).astype(np.uint8)
    img = Image.fromarray(bg_arr)
    draw = ImageDraw.Draw(img, "RGBA")
    draw_top_accent_bar(draw)

    draw_rounded_box(draw, (740, 108, 1180, 154), radius=23, fill=BOOK_PURPLE)
    draw.ellipse((766, 125, 778, 137), fill=BOOK_RED)
    draw.text((972, 131), "OFFICIAL VERIFIED SCORECARD", fill=BOOK_WHITE, font=fonts["badge"], anchor="mm")

    draw.text((960, 224), "100.0% Clean Sweep — Both Tracks", fill=BOOK_BLACK, font=fonts["hero"], anchor="mm")
    draw.text((960, 290), "Model: Gemini Carbon · high  ·  Uluru (25 × 20 = 500 pieces)", fill=DEEP_CHARCOAL, font=fonts["subhero"], anchor="mm")

    # Scorecard box (white card with solid bookpurple header bar)
    draw_rounded_box(draw, (220, 355, 1700, 745), radius=22, fill=BOOK_WHITE, outline=WARM_STONE, width=2)
    draw.rounded_rectangle((220, 355, 1700, 444), radius=22, fill=BOOK_PURPLE)
    draw.rectangle((220, 412, 1700, 444), fill=BOOK_PURPLE)
    draw.line([(220, 444), (1700, 444)], fill=LAW_PURPLE, width=4)

    cols_x = [390, 690, 960, 1230, 1500]
    headers = ["Track", "Exact (pos+rot)", "Neighbor Adj", "Shape Viol.", "Runtime"]
    for cx, h_txt in zip(cols_x, headers):
        draw.text((cx, 400), h_txt, fill=BOOK_WHITE, font=fonts["body_bold"], anchor="mm")

    # Row A (Track A · Blind)
    draw_rounded_box(draw, (256, 470, 1664, 578), radius=14, fill=(*BOOK_PURPLE, 18), outline=(*BOOK_PURPLE, 90), width=1)
    draw.text((390, 524), "Track A · Blind", fill=BOOK_PURPLE, font=fonts["card_title"], anchor="mm")
    draw.text((690, 524), "100.0% (500/500)", fill=BOOK_BLACK, font=fonts["card_title"], anchor="mm")
    draw.text((960, 524), "100.0%", fill=DEEP_CHARCOAL, font=fonts["card_title"], anchor="mm")
    draw.text((1230, 524), "0 / 955", fill=DEEP_CHARCOAL, font=fonts["card_title"], anchor="mm")
    draw.text((1500, 524), "37.87s", fill=BOOK_PURPLE, font=fonts["card_title"], anchor="mm")

    # Row B (Track B · Ref)
    draw_rounded_box(draw, (256, 604, 1664, 712), radius=14, fill=(*LAW_PURPLE, 18), outline=(*LAW_PURPLE, 90), width=1)
    draw.text((390, 658), "Track B · Ref", fill=LAW_PURPLE, font=fonts["card_title"], anchor="mm")
    draw.text((690, 658), "100.0% (500/500)", fill=BOOK_BLACK, font=fonts["card_title"], anchor="mm")
    draw.text((960, 658), "100.0%", fill=DEEP_CHARCOAL, font=fonts["card_title"], anchor="mm")
    draw.text((1230, 658), "0 / 955", fill=DEEP_CHARCOAL, font=fonts["card_title"], anchor="mm")
    draw.text((1500, 658), "88.59s", fill=LAW_PURPLE, font=fonts["card_title"], anchor="mm")

    # CTA pills
    draw_rounded_box(draw, (320, 810, 930, 900), radius=16, fill=BOOK_PURPLE)
    draw.text((625, 840), "LIVE LEADERBOARD", fill=SOFT_IVORY, font=fonts["tiny_bold"], anchor="mm")
    draw.text((625, 872), "https://jigsaw-challenge.pages.dev", fill=BOOK_WHITE, font=fonts["body_bold"], anchor="mm")

    draw_rounded_box(draw, (990, 810, 1600, 900), radius=16, fill=BOOK_WHITE, outline=LAW_PURPLE, width=3)
    draw.text((1295, 840), "OPEN SOURCE · SUBMIT A PR", fill=LAW_PURPLE, font=fonts["tiny_bold"], anchor="mm")
    draw.text((1295, 872), "github.com/vuhung16au/jigsaw-challenge", fill=BOOK_BLACK, font=fonts["body_bold"], anchor="mm")
    return img


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 16:9 Uluru Track A vs Track B MP4 video")
    parser.add_argument("--puzzle-dir", type=Path, default=Path("puzzles/uluru"))
    parser.add_argument(
        "--blind-sol",
        type=Path,
        default=Path("submissions/vuhung16au-gemini-carbon-high/uluru/blind/solution.json"),
    )
    parser.add_argument(
        "--ref-sol",
        type=Path,
        default=Path("submissions/vuhung16au-gemini-carbon-high/uluru/reference/solution.json"),
    )
    parser.add_argument("--out", type=Path, default=Path("renders/uluru-track-a-vs-b.mp4"))
    args = parser.parse_args()

    meta = json.loads((args.puzzle_dir / "puzzle.json").read_text(encoding="utf-8"))
    rows = int(meta["grid"]["rows"])
    cols = int(meta["grid"]["cols"])
    pieces_dir = args.puzzle_dir / str(meta["piecesDir"])
    ref_path = args.puzzle_dir / str(meta["referenceImage"])

    files = sorted(pieces_dir.glob("piece-*.png"))
    piece_ids = [f.stem for f in files]
    n_total = len(piece_ids)

    print(f"[video] Loading {n_total} Uluru piece PNGs…")
    raw_cache: dict[str, tuple[np.ndarray, tuple[float, float, float, float]]] = {}
    bws: list[float] = []
    bhs: list[float] = []
    for f in files:
        arr = np.array(Image.open(f).convert("RGBA"))
        body = compute_piece_body_center_and_dims(arr)
        raw_cache[f.stem] = (arr, body)
        bws.append(body[2])
        bhs.append(body[3])
    med_bw = float(np.median(bws))
    med_bh = float(np.median(bhs))

    sol_a = json.loads(args.blind_sol.read_text(encoding="utf-8"))
    sol_b = json.loads(args.ref_sol.read_text(encoding="utf-8"))
    map_a = {p["id"]: p for p in sol_a["pieces"]}
    map_b = {p["id"]: p for p in sol_b["pieces"]}

    # Compute exact inner board rectangle centered inside each 900x720 panel
    ref_img = Image.open(ref_path).convert("RGB")
    ref_aspect = ref_img.width / float(ref_img.height)
    pad_inner = 18
    max_bw, max_bh = PANEL_W - 2 * pad_inner, PANEL_H - 2 * pad_inner
    if max_bw / max_bh > ref_aspect:
        board_h = max_bh
        board_w = int(round(board_h * ref_aspect))
    else:
        board_w = max_bw
        board_h = int(round(board_w / ref_aspect))
    board_ox = (PANEL_W - board_w) * 0.5
    board_oy = (PANEL_H - board_h) * 0.5
    cell_w = board_w / float(cols)
    cell_h = board_h / float(rows)

    print("[video] Pre-scaling & registering Track A (Blind) and Track B (Reference) pieces…")
    items_a = order_track_a_blind(
        prepare_pieces(pieces_dir, piece_ids, map_a, rows, cols, cell_w, cell_h, board_ox, board_oy, raw_cache, med_bw, med_bh),
        rows,
        cols,
    )
    items_b = order_track_b_reference(
        prepare_pieces(pieces_dir, piece_ids, map_b, rows, cols, cell_w, cell_h, board_ox, board_oy, raw_cache, med_bw, med_bh)
    )

    # Pre-render static panel backdrops
    scattered_a = build_scattered_mosaic(raw_cache, piece_ids, board_w, board_h, seed=101, dim_alpha=0.88)
    scattered_b = build_scattered_mosaic(raw_cache, piece_ids, board_w, board_h, seed=202, dim_alpha=0.88)
    ref_board = ref_img.resize((board_w, board_h), Image.Resampling.LANCZOS)
    ref_ghost_arr = (
        np.array(ref_board, dtype=np.float32) * 0.22
        + np.array(BOARD_BG, dtype=np.float32) * 0.78
    ).astype(np.uint8)
    ref_ghost = Image.fromarray(ref_ghost_arr)

    # Persistent incremental piece layers (RGBA)
    layer_a = Image.new("RGBA", (PANEL_W, PANEL_H), (0, 0, 0, 0))
    layer_b = Image.new("RGBA", (PANEL_W, PANEL_H), (0, 0, 0, 0))
    placed_a = 0
    placed_b = 0

    fonts = {
        "hero": load_font(68, bold=True),
        "subhero": load_font(30, bold=False),
        "card_title": load_font(28, bold=True),
        "badge": load_font(18, bold=True),
        "header": load_font(24, bold=True),
        "body": load_font(22, bold=False),
        "body_bold": load_font(22, bold=True),
        "phase": load_font(21, bold=True),
        "counter": load_font(20, bold=True),
        "tiny": load_font(14, bold=False),
        "tiny_bold": load_font(14, bold=True),
    }

    intro_frame = make_intro_frame(scattered_a, fonts)
    outro_frame = make_outro_frame(ref_img, fonts)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "20",
        "-preset", "medium",
        "-movflags", "+faststart",
        str(args.out),
    ]
    print(f"[video] Encoding {TOTAL_FRAMES} frames ({TOTAL_SEC}s @ {FPS}fps) -> {args.out}")
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    # Panel base backgrounds
    empty_panel_a = Image.new("RGB", (PANEL_W, PANEL_H), BOARD_BG)
    empty_panel_b = Image.new("RGB", (PANEL_W, PANEL_H), BOARD_BG)
    empty_panel_b.paste(ref_ghost, (int(round(board_ox)), int(round(board_oy))))

    # Pre-draw subtle grid on empty Track A panel
    gd = ImageDraw.Draw(empty_panel_a)
    for r in range(rows + 1):
        y = int(round(board_oy + r * cell_h))
        gd.line([(int(round(board_ox)), y), (int(round(board_ox + board_w)), y)], fill=GRID_LINE, width=1)
    for c in range(cols + 1):
        x = int(round(board_ox + c * cell_w))
        gd.line([(x, int(round(board_oy))), (x, int(round(board_oy + board_h)))], fill=GRID_LINE, width=1)

    scat_panel_a = empty_panel_a.copy()
    scat_panel_a.paste(scattered_a, (int(round(board_ox)), int(round(board_oy))))
    scat_panel_b = empty_panel_b.copy()
    scat_panel_b.paste(scattered_b, (int(round(board_ox)), int(round(board_oy))))

    # Pre-compose static solved panels after we build layers? Keep dynamic during solve.
    try:
        for f in range(TOTAL_FRAMES):
            # Intro card with subtle fade-in/out
            if f < F_INTRO_END:
                frame = intro_frame.copy()
                if f < 15:
                    alpha = f / 15.0
                    frame = Image.fromarray((np.array(frame, dtype=np.float32) * alpha).astype(np.uint8))
                assert frame.size == (WIDTH, HEIGHT) and frame.mode == "RGB"
                proc.stdin.write(frame.tobytes())
                continue

            # Outro scorecard
            if f >= F_LOCK_END:
                frame = outro_frame.copy()
                if f < F_LOCK_END + 12:
                    t = (f - F_LOCK_END) / 12.0
                    frame = Image.blend(Image.new("RGB", (WIDTH, HEIGHT), BG), frame, t)
                assert frame.size == (WIDTH, HEIGHT) and frame.mode == "RGB"
                proc.stdin.write(frame.tobytes())
                continue

            # Split-screen active section (0:06 – 0:50)
            target_n = placed_count_for_frame(f, n_total)
            while placed_a < target_n:
                it = items_a[placed_a]
                alpha_composite_safe(layer_a, it["img"], it["px"], it["py"])
                placed_a += 1
            while placed_b < target_n:
                it = items_b[placed_b]
                alpha_composite_safe(layer_b, it["img"], it["px"], it["py"])
                placed_b += 1

            canvas = Image.new("RGB", (WIDTH, HEIGHT), BG)
            draw = ImageDraw.Draw(canvas, "RGBA")
            draw_top_accent_bar(draw)

            # Top header bar
            sec_now = f // FPS
            mm, ss = divmod(sec_now, 60)
            draw.text((48, 38), "AI Jigsaw Challenge · Uluru (500 pcs)", fill=BOOK_BLACK, font=fonts["header"], anchor="lm")
            draw_rounded_box(draw, (WIDTH - 200, 20, WIDTH - 48, 58), radius=19, fill=SURFACE, outline=BORDER, width=2)
            draw.text((WIDTH - 124, 39), f"{mm:02d}:{ss:02d}", fill=BOOK_PURPLE, font=fonts["counter"], anchor="mm")

            # Phase banner text
            if f < F_PHASE1_END:
                phase_txt = "Phase 1 · 500 Shuffled & Randomly Rotated Pieces (0° / 90° / 180° / 270°)"
                phase_col = WARM_STONE
                strat_a = "Input: pieces/ + puzzle.json ONLY"
                strat_b = "Input: pieces/ + ULURU-original.jpg"
            elif f < F_PHASE2_END:
                phase_txt = "Phase 2 · Border + 2×2 Plaquette Percolation vs Visual Landmark Anchoring"
                phase_col = DEEP_CHARCOAL
                strat_a = "Strategy: Outer border ring → 2×2 plaquette BFS"
                strat_b = "Strategy: Red rock & golden grass anchored first"
            elif f < F_PHASE3_END:
                phase_txt = "Phase 3 · Resolving Uniform Blue Sky & Clouds with Zero Shape Violations"
                phase_col = DEEP_CHARCOAL
                strat_a = "2×-DT Chamfer + Sparse-Matrix 2×2 Belief Prop."
                strat_b = "Joint seam + full-piece (body+tabs) checkerboard"
            else:
                phase_txt = "Phase 4 · Completed 500 / 500 Interlocking Lock — 100.0% Exact on Both Tracks!"
                phase_col = BOOK_PURPLE
                strat_a = "SOLVED: 500/500 Exact · 0.00 Err · 37.87s"
                strat_b = "SOLVED: 500/500 Exact · 0.00 Err · 88.59s"

            draw.text((960, 39), phase_txt, fill=phase_col, font=fonts["phase"], anchor="mm")

            # Track title badges above panels
            draw_rounded_box(draw, (LEFT_X, 82, LEFT_X + 350, 128), radius=12, fill=TRACK_A_COLOR)
            draw.text((LEFT_X + 175, 105), "TRACK A · BLIND (NO REF)", fill=BOOK_WHITE, font=fonts["badge"], anchor="mm")
            draw.text((LEFT_X + PANEL_W - 8, 105), f"Placed: {placed_a:3d} / 500", fill=BOOK_BLACK, font=fonts["counter"], anchor="rm")

            draw_rounded_box(draw, (RIGHT_X, 82, RIGHT_X + 410, 128), radius=12, fill=TRACK_B_COLOR)
            draw.text((RIGHT_X + 205, 105), "TRACK B · REFERENCE-ASSISTED", fill=BOOK_WHITE, font=fonts["badge"], anchor="mm")
            draw.text((RIGHT_X + PANEL_W - 8, 105), f"Placed: {placed_b:3d} / 500", fill=BOOK_BLACK, font=fonts["counter"], anchor="rm")

            # Composite Left Panel (Track A)
            if f < F_PHASE1_END:
                pa = scat_panel_a.copy()
                if f >= F_PHASE1_END - 25:
                    t = (f - (F_PHASE1_END - 25)) / 25.0
                    pa = Image.blend(pa, empty_panel_a, t)
            else:
                pa = empty_panel_a.copy()
                if placed_a > 0:
                    pa.paste(layer_a, (0, 0), layer_a)

            # Composite Right Panel (Track B)
            if f < F_PHASE1_END:
                pb = scat_panel_b.copy()
                if f >= F_PHASE1_END - 25:
                    t = (f - (F_PHASE1_END - 25)) / 25.0
                    pb = Image.blend(pb, empty_panel_b, t)
            else:
                pb = empty_panel_b.copy()
                if placed_b > 0:
                    pb.paste(layer_b, (0, 0), layer_b)

            # Highlight newly placed wave subtly (last 6 pieces)
            if F_PHASE1_END <= f < F_PHASE3_END and placed_a > 0:
                da = ImageDraw.Draw(pa, "RGBA")
                for it in items_a[max(0, placed_a - 6) : placed_a]:
                    x_c = int(round(board_ox + it["col"] * cell_w))
                    y_c = int(round(board_oy + it["row"] * cell_h))
                    da.rectangle([x_c, y_c, x_c + int(cell_w), y_c + int(cell_h)], outline=(*BOOK_PURPLE, 220), width=3)
                db = ImageDraw.Draw(pb, "RGBA")
                for it in items_b[max(0, placed_b - 6) : placed_b]:
                    x_c = int(round(board_ox + it["col"] * cell_w))
                    y_c = int(round(board_oy + it["row"] * cell_h))
                    db.rectangle([x_c, y_c, x_c + int(cell_w), y_c + int(cell_h)], outline=(*LAW_PURPLE, 220), width=3)

            canvas.paste(pa, (LEFT_X, BOARD_Y))
            canvas.paste(pb, (RIGHT_X, BOARD_Y))

            # Panel frames & completion pills
            draw.rounded_rectangle((LEFT_X, BOARD_Y, LEFT_X + PANEL_W, BOARD_Y + PANEL_H), radius=10, outline=TRACK_A_COLOR if f >= F_PHASE3_END else BORDER, width=4 if f >= F_PHASE3_END else 2)
            draw.rounded_rectangle((RIGHT_X, BOARD_Y, RIGHT_X + PANEL_W, BOARD_Y + PANEL_H), radius=10, outline=TRACK_B_COLOR if f >= F_PHASE3_END else BORDER, width=4 if f >= F_PHASE3_END else 2)

            if f >= F_PHASE3_END:
                for px0 in (LEFT_X, RIGHT_X):
                    draw_rounded_box(draw, (px0 + 240, BOARD_Y + PANEL_H - 76, px0 + 660, BOARD_Y + PANEL_H - 24), radius=26, fill=BOOK_PURPLE, outline=BOOK_WHITE, width=2)
                    draw.ellipse((px0 + 266, BOARD_Y + PANEL_H - 56, px0 + 278, BOARD_Y + PANEL_H - 44), fill=BOOK_RED)
                    draw.text((px0 + 462, BOARD_Y + PANEL_H - 50), "500 / 500 EXACT (100.0%)", fill=BOOK_WHITE, font=fonts["badge"], anchor="mm")

            # Per-panel strategy footer captions
            draw_rounded_box(draw, (LEFT_X, BOARD_Y + PANEL_H + 14, LEFT_X + PANEL_W, BOARD_Y + PANEL_H + 58), radius=10, fill=SURFACE, outline=TRACK_A_COLOR if f >= F_PHASE3_END else BORDER, width=2 if f >= F_PHASE3_END else 1)
            draw.text((LEFT_X + PANEL_W // 2, BOARD_Y + PANEL_H + 36), strat_a, fill=TRACK_A_COLOR if f >= F_PHASE3_END else TEXT, font=fonts["body_bold"] if f >= F_PHASE3_END else fonts["body"], anchor="mm")

            draw_rounded_box(draw, (RIGHT_X, BOARD_Y + PANEL_H + 14, RIGHT_X + PANEL_W, BOARD_Y + PANEL_H + 58), radius=10, fill=SURFACE, outline=TRACK_B_COLOR if f >= F_PHASE3_END else BORDER, width=2 if f >= F_PHASE3_END else 1)
            draw.text((RIGHT_X + PANEL_W // 2, BOARD_Y + PANEL_H + 36), strat_b, fill=TRACK_B_COLOR if f >= F_PHASE3_END else TEXT, font=fonts["body_bold"] if f >= F_PHASE3_END else fonts["body"], anchor="mm")

            # Subtle divider between panels
            draw.line([(960, 148), (960, BOARD_Y + PANEL_H + 58)], fill=WARM_STONE, width=2)

            draw_progress_bar(draw, f, fonts)
            assert canvas.size == (WIDTH, HEIGHT) and canvas.mode == "RGB"
            proc.stdin.write(canvas.tobytes())
    finally:
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            print(stderr, file=sys.stderr)
            raise SystemExit(f"ffmpeg failed with exit code {rc}")

    size_mb = args.out.stat().st_size / (1024 * 1024)
    print(f"[video] DONE -> {args.out} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
