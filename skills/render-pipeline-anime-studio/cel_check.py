"""Measured checks for drawn (cel) animation frames: timing against the timing sheet, holds, line width, colours.

Usage: python cel_check.py FRAMES_DIR [--sheet timesheet.json] [--mask mask.png] [--out report.json] [--line-min 1.5]
       [--line-max 3] [--max-colours 12] [--hold-eps 0.0002]

FRAMES_DIR holds the cut's frames in order (0001.png ...), flat cels before compositing or the composited cut.
timesheet.json is the cut's timing sheet: {"fps": 24, "frames": ["A1", "A1", "A2", ...]}, one drawing id per frame
(the exposure the key animator wrote). mask.png, white where to look, limits the timing checks to those pixels (the
character under a moving camera); line and colours always read the whole frame. --holds-only checks only the frames the
sheet holds (under a pan the always-opaque mask may miss the part that moved). Blockers, each in the report:
- sheet: every frame where the drawing id changes shows a picture change, and every frame where it holds shows none.
- holds: without a sheet, the share of held frames (no change from the frame before) is at least --min-held
  (default 0.4, what animation on twos gives with a still background).
- line: the median dark-line width over the given frames is between --line-min and --line-max px.
- colours: the 5-bit colours that each hold at least 0.2 % of the pixels number at most --max-colours, so fills stay
  flat colour-model colours and no gradient crept in (run on flat cels, before photography adds glow and blur).
A frame holds when fewer than --hold-eps of the pixels change by more than 10 of 255. Writes the report as JSON and exits 1 when a blocker fails.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def frames(folder: Path) -> list[np.ndarray]:
    paths = sorted(p for p in folder.iterdir() if p.suffix.lower() == ".png")
    if len(paths) < 2:
        sys.exit(f"need at least 2 frames in {folder}")
    out = []
    for p in paths:
        im = Image.open(p).convert("RGBA")          # a clear cel is read on white paper, not on black
        paper = Image.new("RGBA", im.size, (255, 255, 255, 255))
        out.append(np.asarray(Image.alpha_composite(paper, im).convert("RGB"), dtype=np.uint8))
    return out


def changes(pics: list[np.ndarray], mask: np.ndarray | None = None) -> list[float]:
    """The share of (masked) pixels that change by more than 10 of 255 from the frame before: a blink is a change."""
    grey = [p.astype(np.float32).mean(axis=2) for p in pics]
    if mask is not None:
        grey = [g[mask] for g in grey]
    return [float((np.abs(b - a) > 10).mean()) for a, b in zip(grey, grey[1:])]


def runs(mask: np.ndarray) -> np.ndarray:
    """Length of the run of True each True pixel sits in, along each row."""
    out = np.zeros(mask.shape, dtype=np.int32)
    for y, row in enumerate(mask):
        x = 0
        while x < row.size:
            if row[x]:
                end = x
                while end < row.size and row[end]:
                    end += 1
                out[y, x:end] = end - x
                x = end
            else:
                x += 1
    return out


def line_width(pic: np.ndarray, dark: int = 80) -> float | None:
    mask = pic.astype(np.int32).sum(axis=2) < dark * 3
    if mask.sum() < 50:
        return None
    width = np.minimum(runs(mask), runs(mask.T).T)
    return float(np.median(width[mask]))


def colours(pic: np.ndarray, share: float = 0.002) -> int:
    q = (pic >> 3).astype(np.int32)
    keys = (q[..., 0] << 10) | (q[..., 1] << 5) | q[..., 2]
    counts = np.bincount(keys.ravel())
    return int((counts >= share * keys.size).sum())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("frames", type=Path)
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--mask", type=Path)
    ap.add_argument("--holds-only", action="store_true")
    ap.add_argument("--out", type=Path, default=Path("cel_check.json"))
    ap.add_argument("--hold-eps", type=float, default=0.0002)
    ap.add_argument("--min-held", type=float, default=0.4)
    ap.add_argument("--line-min", type=float, default=1.5)
    ap.add_argument("--line-max", type=float, default=3.0)
    ap.add_argument("--max-colours", type=int, default=12)
    a = ap.parse_args()
    pics = frames(a.frames)
    mask = np.asarray(Image.open(a.mask).convert("L")) > 127 if a.mask else None
    if mask is not None and (mask.shape != pics[0].shape[:2] or mask.sum() == 0):
        sys.exit("mask must match the frame size and mark some pixels")
    diff = changes(pics, mask)
    held = [d < a.hold_eps for d in diff]
    report: dict = {"frames": len(pics), "held_share": round(sum(held) / len(held), 3), "blockers": {}}
    if a.sheet:
        sheet = json.loads(a.sheet.read_text())["frames"]
        if len(sheet) != len(pics):
            report["blockers"]["sheet"] = {"ok": False, "why": f"sheet has {len(sheet)} frames, cut has {len(pics)}"}
        else:
            wrong = [i + 1 for i in range(len(diff)) if (sheet[i + 1] == sheet[i]) != held[i]
                     and not (a.holds_only and sheet[i + 1] != sheet[i])]
            report["blockers"]["sheet"] = {"ok": not wrong, "frames_off_sheet": wrong[:40]}
    else:
        report["blockers"]["holds"] = {"ok": report["held_share"] >= a.min_held}
    picks = [pics[0], pics[len(pics) // 2], pics[-1]]
    widths = [w for w in (line_width(p) for p in picks) if w is not None]
    lw = float(np.median(widths)) if widths else None
    report["blockers"]["line"] = {"ok": lw is not None and a.line_min <= lw <= a.line_max, "median_px": lw}
    n = max(colours(p) for p in picks)
    report["blockers"]["colours"] = {"ok": n <= a.max_colours, "most_in_a_frame": n}
    report["ok"] = all(b["ok"] for b in report["blockers"].values())
    a.out.write_text(json.dumps(report, indent=1))
    print(json.dumps(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
