#!/usr/bin/env python3
"""Build the static Cloudflare Pages leaderboard site from LEADERBOARD.md.

Zero third-party dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROW_LINK_RE = re.compile(r"^\[`?([^`\]]+)`?\]\(([^)]+)\)$")
FRAC_RE = re.compile(r"([\d.]+%)\s*(?:\(([^)]+)\))?")
NUM_RE = re.compile(r"[\d.]+")


def strip_md(text: str) -> str:
    """Strip basic inline markdown (**bold**, `code`, links) to plain text."""
    text = text.strip()
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = text.replace("**", "").replace("`", "")
    return text.strip()


def md_inline_to_html(text: str, repo_url: str) -> str:
    """Convert inline markdown (**bold**, `code`, links) safely to HTML."""
    parts: list[str] = []
    pos = 0
    pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")
    for m in pattern.finditer(text):
        if m.start() > pos:
            parts.append(html.escape(text[pos : m.start()]))
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            parts.append(f"<strong>{html.escape(tok[2:-2])}</strong>")
        elif tok.startswith("`") and tok.endswith("`"):
            parts.append(f"<code>{html.escape(tok[1:-1])}</code>")
        else:
            lm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", tok)
            if lm:
                label, href = lm.group(1), lm.group(2)
                if not href.startswith(("http://", "https://", "#")):
                    href = f"{repo_url.rstrip('/')}/blob/main/{href.lstrip('/')}"
                parts.append(
                    f'<a href="{html.escape(href, quote=True)}" target="_blank" rel="noopener">'
                    f"{html.escape(label)}</a>"
                )
        pos = m.end()
    if pos < len(text):
        parts.append(html.escape(text[pos:]))
    return "".join(parts)


def parse_pct(raw: str) -> float:
    m = NUM_RE.search(raw)
    return float(m.group(0)) if m else 0.0


def parse_leaderboard(lb_path: Path, repo_root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Parse markdown standings table and model notes from LEADERBOARD.md."""
    text = lb_path.read_text(encoding="utf-8")
    rows: list[dict[str, Any]] = []
    notes: list[str] = []
    in_notes = False

    for line in text.splitlines():
        s = line.strip()
        if s.startswith("## Notes"):
            in_notes = True
            continue
        if in_notes:
            if s.startswith("## "):
                in_notes = False
            elif s.startswith("- "):
                notes.append(line.rstrip())
            continue

        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 9:
            continue
        if cells[0].startswith("Submission") or cells[0].startswith(":---") or cells[0].startswith("---"):
            continue

        lm = ROW_LINK_RE.match(cells[0])
        if lm:
            sub_slug, rel_path = lm.group(1).strip(), lm.group(2).strip()
        else:
            sub_slug, rel_path = strip_md(cells[0]), ""
        if rel_path and not rel_path.endswith("/"):
            rel_path += "/"

        model_raw = strip_md(cells[1])
        puzzle = strip_md(cells[2])
        track = strip_md(cells[3])

        exact_clean = strip_md(cells[4])
        fm = FRAC_RE.search(exact_clean)
        exact_pct_str = fm.group(1) if fm else exact_clean
        exact_frac = fm.group(2) or "" if fm else ""
        exact_val = parse_pct(exact_pct_str)

        pos_str = strip_md(cells[5])
        rot_str = strip_md(cells[6])
        adj_str = strip_md(cells[7])
        err_str = strip_md(cells[8])

        runtime_sec: float | None = None
        shape_viol: int | None = None
        if rel_path:
            sol_path = repo_root / rel_path / "solution.json"
            if sol_path.is_file():
                try:
                    sol = json.loads(sol_path.read_text(encoding="utf-8"))
                    meta = sol.get("metadata", {})
                    rt = meta.get("runtimeSeconds")
                    if isinstance(rt, (int, float)):
                        runtime_sec = float(rt)
                    sv = meta.get("shapeViolations")
                    if isinstance(sv, int):
                        shape_viol = sv
                except (json.JSONDecodeError, OSError):
                    pass

        rows.append(
            {
                "submission": sub_slug,
                "relPath": rel_path,
                "model": model_raw,
                "puzzle": puzzle,
                "track": track,
                "exactPct": exact_val,
                "exactStr": exact_pct_str,
                "exactFrac": exact_frac,
                "posPct": parse_pct(pos_str),
                "posStr": pos_str,
                "rotPct": parse_pct(rot_str),
                "rotStr": rot_str,
                "adjPct": parse_pct(adj_str),
                "adjStr": adj_str,
                "meanErr": parse_pct(err_str),
                "meanErrStr": err_str,
                "runtimeSec": runtime_sec,
                "shapeViol": shape_viol,
            }
        )

    return rows, notes


def render_notes_html(note_lines: list[str], repo_url: str) -> str:
    """Render nested markdown bullets from LEADERBOARD.md ## Notes into HTML."""
    out: list[str] = []
    in_sub = False
    for line in note_lines:
        stripped = line.strip()
        is_sub = line.startswith("  - ") or line.startswith("\t- ")
        content = stripped[2:].strip() if stripped.startswith("- ") else stripped
        item_html = md_inline_to_html(content, repo_url)
        if is_sub:
            if not in_sub:
                out.append("<ul>")
                in_sub = True
            out.append(f"<li>{item_html}</li>")
        else:
            if in_sub:
                out.append("</ul></li>")
                in_sub = False
            out.append(f"<li>{item_html}")
            # Defer closing tag if next item is nested
            out.append("<!--CLOSE_LI-->")
    if in_sub:
        out.append("</ul></li>")
    html_str = "\n".join(out)
    # Properly close parent <li> tags before sibling <li> or end
    html_str = html_str.replace("<!--CLOSE_LI-->\n<ul>", "\n<ul>")
    html_str = html_str.replace("<!--CLOSE_LI-->", "</li>")
    return f'<ul class="notes-list">\n{html_str}\n</ul>'


def build_html(rows: list[dict[str, Any]], note_lines: list[str], repo_url: str) -> str:
    repo_url = repo_url.rstrip("/")
    puzzles = sorted({r["puzzle"] for r in rows})
    models = sorted({re.sub(r"\s*\([^)]*\)\s*$", "", r["model"]) for r in rows})
    perfect_rows = sum(1 for r in rows if r["exactPct"] >= 99.99)
    # Count models with 100% across all 4 (puzzle, track) combos
    by_model: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        key = re.sub(r"\s*\([^)]*\)\s*$", "", r["model"])
        by_model.setdefault(key, []).append(r)
    clean_sweeps = sum(
        1 for rs in by_model.values() if len(rs) >= 4 and all(x["exactPct"] >= 99.99 for x in rs)
    )
    updated_at = datetime.now(timezone.utc).strftime("%d %b %Y · %H:%M UTC")
    rows_json = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    notes_html = render_notes_html(note_lines, repo_url)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Jigsaw Challenge — AI Model Leaderboard</title>
  <meta name="description" content="Official leaderboard comparing AI models on real shuffled, randomly rotated jigsaw puzzles (Uluru 500 pcs & Vivid Sydney 150 pcs) across Blind and Reference-Assisted tracks." />
  <style>
    :root {{
      /* Primary Colors */
      --bookpurple: #3C1053;   /* RGB(60, 16, 83) */
      --bookred: #F2120C;      /* RGB(242, 18, 12) */
      --bookblack: #000000;    /* RGB(0, 0, 0) */
      --bookwhite: #FFFFFF;    /* RGB(255, 255, 255) */

      /* Secondary Colors */
      --lawpurple: #B51825;    /* RGB(181, 24, 37) */
      --warmstone: #918B83;    /* RGB(145, 139, 131) */
      --deepcharcoal: #302C2A; /* RGB(48, 44, 42) */
      --softivory: #F2EFEB;    /* RGB(242, 239, 235) */

      /* Semantic Tokens */
      --bg: var(--softivory);
      --surface: var(--bookwhite);
      --border: rgba(145, 139, 131, 0.38);
      --border-strong: rgba(145, 139, 131, 0.58);
      --text: var(--deepcharcoal);
      --muted: #665f59;
      --radius: 14px;
      --shadow: 0 2px 10px rgba(48, 44, 42, 0.05);
      --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: var(--font);
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      min-height: 100vh;
    }}
    body::before {{
      content: "";
      display: block;
      height: 5px;
      width: 100%;
      background: linear-gradient(90deg, var(--bookpurple) 0%, var(--bookpurple) 62%, var(--lawpurple) 84%, var(--bookred) 100%);
    }}
    a {{ color: var(--bookpurple); text-decoration: none; }}
    a:hover {{ color: var(--lawpurple); text-decoration: underline; }}
    .wrap {{
      max-width: 1340px;
      margin: 0 auto;
      padding: 28px 20px 60px;
    }}
    header {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 20px;
      padding-bottom: 24px;
      border-bottom: 2px solid var(--bookpurple);
    }}
    .eyebrow {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 4px 12px;
      border-radius: 999px;
      background: rgba(60, 16, 83, 0.10);
      border: 1px solid rgba(60, 16, 83, 0.25);
      color: var(--bookpurple);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      margin-bottom: 10px;
    }}
    h1 {{
      margin: 0 0 8px;
      color: var(--bookblack);
      font-size: clamp(28px, 4vw, 42px);
      letter-spacing: -0.02em;
      line-height: 1.1;
    }}
    .subtitle {{
      margin: 0;
      max-width: 700px;
      color: var(--deepcharcoal);
      font-size: 15px;
    }}
    .subtitle code {{
      background: rgba(60, 16, 83, 0.08);
      color: var(--bookpurple);
      padding: 1px 5px;
      border-radius: 4px;
      font-family: var(--mono);
      font-size: 13px;
    }}
    .cta-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 6px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
      border: 1px solid var(--border-strong);
      background: var(--bookwhite);
      color: var(--deepcharcoal);
      box-shadow: var(--shadow);
      transition: transform 0.12s ease, border-color 0.15s ease, background 0.15s ease, color 0.15s ease;
    }}
    .btn:hover {{
      text-decoration: none;
      border-color: var(--bookpurple);
      color: var(--bookpurple);
      transform: translateY(-1px);
    }}
    .btn-primary {{
      background: var(--bookpurple);
      border-color: var(--bookpurple);
      color: var(--bookwhite);
    }}
    .btn-primary:hover {{
      background: var(--lawpurple);
      border-color: var(--lawpurple);
      color: var(--bookwhite);
    }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin: 24px 0;
    }}
    .kpi {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 3px solid var(--bookpurple);
      border-radius: var(--radius);
      padding: 16px 18px;
      box-shadow: var(--shadow);
    }}
    .kpi:nth-child(even) {{
      border-top-color: var(--lawpurple);
    }}
    .kpi-label {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      font-weight: 700;
    }}
    .kpi-value {{
      color: var(--bookblack);
      font-size: 28px;
      font-weight: 800;
      margin-top: 4px;
      font-variant-numeric: tabular-nums;
    }}
    .kpi-sub {{
      color: var(--muted);
      font-size: 12px;
      margin-top: 2px;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
      margin: 20px 0 14px;
      padding: 14px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
    }}
    .pill-group {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }}
    .group-label {{
      font-size: 12px;
      font-weight: 700;
      color: var(--muted);
      margin-right: 4px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .pill {{
      cursor: pointer;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      background: var(--softivory);
      color: var(--deepcharcoal);
      font-size: 13px;
      font-weight: 600;
      transition: all 0.12s ease;
    }}
    .pill:hover {{ color: var(--bookpurple); border-color: var(--bookpurple); }}
    .pill.active {{
      background: var(--bookpurple);
      border-color: var(--bookpurple);
      color: var(--bookwhite);
    }}
    .pill.active[data-track="blind"] {{
      background: var(--bookpurple);
      border-color: var(--bookpurple);
      color: var(--bookwhite);
    }}
    .pill.active[data-track="reference"] {{
      background: var(--lawpurple);
      border-color: var(--lawpurple);
      color: var(--bookwhite);
    }}
    .search {{
      background: var(--softivory);
      border: 1px solid var(--border-strong);
      border-radius: 9px;
      padding: 8px 12px;
      color: var(--bookblack);
      font-size: 13px;
      min-width: 220px;
      outline: none;
    }}
    .search::placeholder {{ color: var(--muted); }}
    .search:focus {{ border-color: var(--bookpurple); background: var(--bookwhite); }}
    .table-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      overflow: hidden;
      box-shadow: var(--shadow);
    }}
    .table-scroll {{
      overflow-x: auto;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      min-width: 920px;
      font-size: 14px;
    }}
    thead th {{
      text-align: left;
      padding: 13px 14px;
      background: var(--bookpurple);
      color: var(--bookwhite);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      border-bottom: 2px solid var(--lawpurple);
      cursor: pointer;
      user-select: none;
      white-space: nowrap;
    }}
    thead th:hover {{ background: #4d1769; }}
    thead th.num, tbody td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    thead th.center, tbody td.center {{ text-align: center; }}
    tbody tr {{
      border-bottom: 1px solid rgba(145, 139, 131, 0.25);
      transition: background 0.1s ease;
    }}
    tbody tr:nth-child(even) {{ background: rgba(242, 239, 235, 0.42); }}
    tbody tr:last-child {{ border-bottom: none; }}
    tbody tr:hover {{ background: rgba(60, 16, 83, 0.06); }}
    tbody td {{ padding: 11px 14px; vertical-align: middle; color: var(--deepcharcoal); }}
    .rank {{ font-weight: 700; width: 54px; text-align: center; color: var(--bookblack); }}
    .model-name {{ font-weight: 700; color: var(--bookblack); }}
    .sub-id {{
      display: block;
      font-family: var(--mono);
      font-size: 11px;
      color: var(--muted);
      margin-top: 2px;
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      white-space: nowrap;
    }}
    .badge-blind {{ background: rgba(60, 16, 83, 0.11); color: var(--bookpurple); }}
    .badge-ref {{ background: rgba(181, 24, 37, 0.11); color: var(--lawpurple); }}
    .badge-puzzle {{ background: var(--softivory); color: var(--deepcharcoal); border: 1px solid rgba(145, 139, 131, 0.35); }}
    .badge-perfect {{
      background: var(--bookpurple);
      color: var(--bookwhite);
      border: 1px solid var(--bookpurple);
      font-weight: 700;
    }}
    .badge-perfect::before {{
      content: "";
      display: inline-block;
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--bookred);
      margin-right: 6px;
    }}
    .frac {{ color: var(--muted); font-size: 12px; margin-left: 4px; }}
    .links-cell {{ white-space: nowrap; }}
    .links-cell a {{
      display: inline-block;
      padding: 3px 6px;
      margin: 0 1px;
      border-radius: 6px;
      border: 1px solid rgba(145, 139, 131, 0.42);
      background: var(--softivory);
      font-size: 11px;
      font-weight: 600;
      color: var(--deepcharcoal);
    }}
    .links-cell a:hover {{
      background: var(--bookpurple);
      color: var(--bookwhite);
      border-color: var(--bookpurple);
      text-decoration: none;
    }}
    .empty {{
      text-align: center;
      padding: 36px;
      color: var(--muted);
    }}
    .section {{
      margin-top: 28px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px 22px;
      box-shadow: var(--shadow);
    }}
    .section h2 {{
      margin: 0 0 12px;
      font-size: 18px;
      color: var(--bookblack);
      letter-spacing: -0.01em;
    }}
    .notes-list {{
      margin: 0;
      padding-left: 20px;
      color: var(--deepcharcoal);
      font-size: 14px;
    }}
    .notes-list li {{ margin: 6px 0; }}
    .notes-list ul {{ margin-top: 6px; padding-left: 18px; }}
    .notes-list code {{
      background: var(--softivory);
      color: var(--bookpurple);
      border: 1px solid rgba(145, 139, 131, 0.30);
      padding: 1px 5px;
      border-radius: 5px;
      font-family: var(--mono);
      font-size: 12px;
    }}
    .notes-list strong {{ color: var(--bookblack); }}
    .tracks-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 14px;
      margin-top: 12px;
    }}
    .track-box {{
      padding: 14px 16px;
      border-radius: 12px;
      background: var(--softivory);
      border: 1px solid rgba(145, 139, 131, 0.35);
    }}
    .track-box h3 {{ margin: 0 0 6px; font-size: 15px; color: var(--bookblack); }}
    .track-box p {{ margin: 0; font-size: 13px; color: var(--deepcharcoal); }}
    .track-box code {{
      background: var(--bookwhite);
      color: var(--bookpurple);
      padding: 1px 5px;
      border-radius: 4px;
      font-family: var(--mono);
      font-size: 12px;
    }}
    footer {{
      margin-top: 32px;
      padding-top: 18px;
      border-top: 1px solid var(--border-strong);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 12px;
      font-size: 13px;
      color: var(--muted);
    }}
    .sort-ind {{ font-size: 10px; opacity: 0.85; margin-left: 3px; }}
    .meta-bar {{
      font-size: 12px;
      color: var(--muted);
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <div class="eyebrow">Official Benchmark Standings</div>
        <h1>Jigsaw Challenge Leaderboard</h1>
        <p class="subtitle">
          Comparing AI coding assistants and computer vision solvers on real shuffled, randomly rotated
          (<code>0° / 90° / 180° / 270°</code> CW) jigsaw puzzles across <strong>Track A (Blind)</strong>
          and <strong>Track B (Reference-Assisted)</strong>. Generated directly from <code>LEADERBOARD.md</code>.
        </p>
      </div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{html.escape(repo_url, quote=True)}" target="_blank" rel="noopener">
          View on GitHub →
        </a>
        <a class="btn" href="{html.escape(repo_url, quote=True)}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">
          Submit a PR
        </a>
      </div>
    </header>

    <section class="kpis" aria-label="Summary metrics">
      <div class="kpi">
        <div class="kpi-label">Puzzles</div>
        <div class="kpi-value">{len(puzzles)}</div>
        <div class="kpi-sub">Uluru (500 pcs) · Vivid Sydney (150 pcs)</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Models Tested</div>
        <div class="kpi-value">{len(models)}</div>
        <div class="kpi-sub">{len(rows)} graded submissions</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">100% Clean Sweeps</div>
        <div class="kpi-value">{clean_sweeps}</div>
        <div class="kpi-sub">Models hitting 1,300 / 1,300 exact</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Perfect Runs</div>
        <div class="kpi-value">{perfect_rows} / {len(rows)}</div>
        <div class="kpi-sub">100.0% exact pos + rotation</div>
      </div>
    </section>

    <section class="controls" aria-label="Leaderboard filters">
      <div class="pill-group" id="puzzleFilters">
        <span class="group-label">Puzzle</span>
        <button class="pill active" data-puzzle="all">All</button>
        <button class="pill" data-puzzle="uluru">Uluru (500)</button>
        <button class="pill" data-puzzle="vivid-sydney">Vivid Sydney (150)</button>
      </div>
      <div class="pill-group" id="trackFilters">
        <span class="group-label">Track</span>
        <button class="pill active" data-track="all">All</button>
        <button class="pill" data-track="blind">Track A · Blind</button>
        <button class="pill" data-track="reference">Track B · Reference</button>
      </div>
      <input id="searchBox" class="search" type="search" placeholder="Search model or submission…" aria-label="Search model or submission" />
    </section>

    <div class="meta-bar">
      <span id="countSummary">Showing {len(rows)} submissions</span>
      <span>Click any column header to sort · Default: Exact % ↓, Adjacency % ↓, Runtime ↑</span>
    </div>

    <div class="table-card">
      <div class="table-scroll">
        <table id="lbTable">
          <thead>
            <tr>
              <th class="center" data-sort="rank">#</th>
              <th data-sort="model">Model / Submission<span class="sort-ind"></span></th>
              <th class="center" data-sort="puzzle">Puzzle<span class="sort-ind"></span></th>
              <th class="center" data-sort="track">Track<span class="sort-ind"></span></th>
              <th class="num" data-sort="exactPct">Exact (pos+rot)<span class="sort-ind"></span></th>
              <th class="num" data-sort="posPct">Pos Exact<span class="sort-ind"></span></th>
              <th class="num" data-sort="rotPct">Rot Exact<span class="sort-ind"></span></th>
              <th class="num" data-sort="adjPct">Adjacency<span class="sort-ind"></span></th>
              <th class="num" data-sort="meanErr">Mean Err<span class="sort-ind"></span></th>
              <th class="num" data-sort="runtimeSec">Runtime<span class="sort-ind"></span></th>
              <th class="center">Links</th>
            </tr>
          </thead>
          <tbody id="lbBody"></tbody>
        </table>
      </div>
    </div>

    <section class="section">
      <h2>Two Challenge Tracks</h2>
      <div class="tracks-grid">
        <div class="track-box">
          <h3><span class="badge badge-blind">Track A · Blind</span></h3>
          <p>Solve strictly from <code>pieces/</code> and <code>puzzle.json</code>. Reading or feeding the <code>reference/</code> image into the solver is strictly prohibited.</p>
        </div>
        <div class="track-box">
          <h3><span class="badge badge-ref">Track B · Reference-Assisted</span></h3>
          <p>Solve using both <code>pieces/</code> and <code>reference/</code>. Ground truth remains private by the maintainer for objective grading on every PR.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <h2>Model Notes &amp; Methodology</h2>
      {notes_html}
    </section>

    <footer>
      <div>
        MIT License · Source of truth:
        <a href="{html.escape(repo_url, quote=True)}/blob/main/LEADERBOARD.md" target="_blank" rel="noopener">LEADERBOARD.md</a> ·
        <a href="{html.escape(repo_url, quote=True)}/blob/main/PRD.md" target="_blank" rel="noopener">PRD.md</a> ·
        <a href="{html.escape(repo_url, quote=True)}" target="_blank" rel="noopener">github.com/vuhung16au/jigsaw-challenge</a>
      </div>
      <div>Built {html.escape(updated_at)}</div>
    </footer>
  </div>

  <script>
    const REPO_URL = {json.dumps(repo_url)};
    const ROWS = {rows_json};

    const state = {{
      puzzle: "all",
      track: "all",
      query: "",
      sortKey: "exactPct",
      sortDir: "desc",
    }};

    function esc(s) {{
      return String(s ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function fmtRuntime(sec) {{
      if (sec === null || sec === undefined || Number.isNaN(sec)) return "—";
      return sec.toFixed(sec < 10 ? 2 : 1) + "s";
    }}

    function rankBadge(i) {{
      if (i === 0) return "🥇";
      if (i === 1) return "🥈";
      if (i === 2) return "🥉";
      return String(i + 1);
    }}

    function compareRows(a, b) {{
      const k = state.sortKey;
      const dir = state.sortDir === "asc" ? 1 : -1;
      if (k === "exactPct") {{
        if (a.exactPct !== b.exactPct) return (a.exactPct - b.exactPct) * dir;
        if (a.adjPct !== b.adjPct) return (a.adjPct - b.adjPct) * dir;
        const ra = a.runtimeSec ?? 1e9, rb = b.runtimeSec ?? 1e9;
        return (ra - rb) * (dir === -1 ? 1 : -1);
      }}
      if (k === "runtimeSec") {{
        const va = a.runtimeSec ?? 1e9, vb = b.runtimeSec ?? 1e9;
        return (va - vb) * dir;
      }}
      if (typeof a[k] === "number" && typeof b[k] === "number") {{
        return (a[k] - b[k]) * dir;
      }}
      return String(a[k] ?? "").localeCompare(String(b[k] ?? "")) * dir;
    }}

    function render() {{
      const q = state.query.trim().toLowerCase();
      const filtered = ROWS.filter((r) => {{
        if (state.puzzle !== "all" && r.puzzle !== state.puzzle) return false;
        if (state.track !== "all" && r.track !== state.track) return false;
        if (q && !(r.model.toLowerCase().includes(q) || r.submission.toLowerCase().includes(q))) return false;
        return true;
      }}).sort(compareRows);

      const summary = document.getElementById("countSummary");
      summary.textContent = `Showing ${{filtered.length}} of ${{ROWS.length}} submissions`;

      const tbody = document.getElementById("lbBody");
      if (!filtered.length) {{
        tbody.innerHTML = '<tr><td colspan="11" class="empty">No submissions match your current filters.</td></tr>';
        return;
      }}

      tbody.innerHTML = filtered.map((r, idx) => {{
        const trackCls = r.track === "blind" ? "badge-blind" : "badge-ref";
        const trackLbl = r.track === "blind" ? "Track A · blind" : "Track B · ref";
        const exactHtml = r.exactPct >= 99.99
          ? `<span class="badge badge-perfect">${{esc(r.exactStr)}}</span>`
          : `<strong>${{esc(r.exactStr)}}</strong>`;
        const fracHtml = r.exactFrac ? `<span class="frac">(${{esc(r.exactFrac)}})</span>` : "";
        const rel = r.relPath ? r.relPath.replace(/^\\/+/, "") : "";
        const folderUrl = rel ? `${{REPO_URL}}/tree/main/${{rel}}` : REPO_URL;
        const pngUrl = rel ? `${{REPO_URL}}/blob/main/${{rel}}solution.png` : REPO_URL;
        const mdUrl = rel ? `${{REPO_URL}}/blob/main/${{rel}}README.md` : REPO_URL;

        return `<tr>
          <td class="rank">${{rankBadge(idx)}}</td>
          <td>
            <span class="model-name">${{esc(r.model)}}</span>
            <span class="sub-id">${{esc(r.submission)}}</span>
          </td>
          <td class="center"><span class="badge badge-puzzle">${{esc(r.puzzle)}}</span></td>
          <td class="center"><span class="badge ${{trackCls}}">${{trackLbl}}</span></td>
          <td class="num">${{exactHtml}}${{fracHtml}}</td>
          <td class="num">${{esc(r.posStr)}}</td>
          <td class="num">${{esc(r.rotStr)}}</td>
          <td class="num">${{esc(r.adjStr)}}</td>
          <td class="num">${{esc(r.meanErrStr)}}</td>
          <td class="num">${{fmtRuntime(r.runtimeSec)}}</td>
          <td class="center links-cell">
            <a href="${{esc(folderUrl)}}" target="_blank" rel="noopener">Dir</a>
            <a href="${{esc(pngUrl)}}" target="_blank" rel="noopener">PNG</a>
            <a href="${{esc(mdUrl)}}" target="_blank" rel="noopener">Notes</a>
          </td>
        </tr>`;
      }}).join("");

      document.querySelectorAll("#lbTable thead th[data-sort]").forEach((th) => {{
        const ind = th.querySelector(".sort-ind");
        if (!ind) return;
        ind.textContent = th.dataset.sort === state.sortKey ? (state.sortDir === "asc" ? " ▲" : " ▼") : "";
      }});
    }}

    document.querySelectorAll("#puzzleFilters .pill").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll("#puzzleFilters .pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.puzzle = btn.dataset.puzzle;
        render();
      }});
    }});

    document.querySelectorAll("#trackFilters .pill").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll("#trackFilters .pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.track = btn.dataset.track;
        render();
      }});
    }});

    document.getElementById("searchBox").addEventListener("input", (e) => {{
      state.query = e.target.value;
      render();
    }});

    document.querySelectorAll("#lbTable thead th[data-sort]").forEach((th) => {{
      if (th.dataset.sort === "rank") return;
      th.addEventListener("click", () => {{
        const key = th.dataset.sort;
        if (state.sortKey === key) {{
          state.sortDir = state.sortDir === "desc" ? "asc" : "desc";
        }} else {{
          state.sortKey = key;
          state.sortDir = (key === "meanErr" || key === "runtimeSec" || key === "model" || key === "puzzle" || key === "track") ? "asc" : "desc";
        }}
        render();
      }});
    }});

    render();
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build static Cloudflare Pages leaderboard from LEADERBOARD.md")
    parser.add_argument("--leaderboard", type=Path, default=Path("LEADERBOARD.md"))
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, default=Path("dist"))
    parser.add_argument("--repo-url", default="https://github.com/vuhung16au/jigsaw-challenge")
    args = parser.parse_args()

    rows, notes = parse_leaderboard(args.leaderboard, args.repo_root)
    if not rows:
        raise SystemExit(f"No leaderboard rows parsed from {args.leaderboard}")

    args.out.mkdir(parents=True, exist_ok=True)
    out_html = args.out / "index.html"
    out_html.write_text(build_html(rows, notes, args.repo_url), encoding="utf-8")

    headers = (
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Cache-Control: public, max-age=300\n"
    )
    (args.out / "_headers").write_text(headers, encoding="utf-8")

    print(f"[build-site] Parsed {len(rows)} leaderboard rows -> {out_html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
