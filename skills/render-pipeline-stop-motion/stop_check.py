"""Measured checks, and the deflicker, for stop-motion frames: light flicker, the clean plate, poses held on the sheet.

Usage:
  python stop_check.py measure FRAMES_DIR --static static.png [--plate plate.png --mask-dir MASKS] [--sheet sheet.json]
                       [--max-flicker 0.4] [--max-plate 2.0] [--out report.json]
  python stop_check.py deflicker FRAMES_DIR --static static.png --to OUT_DIR

FRAMES_DIR holds a shot's frames in order (0001.png ...). static.png is white where the set never moves in the shot
(wall, floor, table edge), the region a stop-motion animator watches for light change. Blockers in measure:
- flicker: the standard deviation of the static region's mean brightness across frames, in per cent of full scale,
  is at most --max-flicker (0.4 by default; a set lit by daylight or a failing lamp reads 1 to 3).
- plate: with --plate (the empty set shot from the same camera) and --mask-dir (one mask a frame, white on the puppet
  and its rig), every frame's mean difference from the plate outside its mask is at most --max-plate (per cent): the
  camera and light did not move between the take and the plate.
- sheet: with --sheet ({"fps": 24, "frames": ["P1", "P1", "P2", ...]}, one pose id a frame), a frame whose pose id
  repeats shows the same picture (fewer than 0.02 % of pixels change by more than 10 of 255), and a new id shows a
  change: on twos each pose is one photograph exposed twice.
deflicker divides each frame by its static region's brightness over the shot's median, the per-frame gain a
deflicker tool applies, and writes the corrected frames. Exits 1 when a blocker fails.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def load(folder: Path) -> tuple[list[Path], list[np.ndarray]]:
    paths = sorted(p for p in folder.iterdir() if p.suffix.lower() == ".png")
    if len(paths) < 2:
        sys.exit(f"need at least 2 frames in {folder}")
    return paths, [np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) for p in paths]


def region(path: Path, shape: tuple[int, int]) -> np.ndarray:
    m = np.asarray(Image.open(path).convert("L")) > 127
    if m.shape != shape or not m.any():
        sys.exit(f"{path} must match the frame size and mark some pixels")
    return m


def levels(pics: list[np.ndarray], static: np.ndarray) -> np.ndarray:
    return np.array([p.mean(axis=2)[static].mean() for p in pics])


def measure(a: argparse.Namespace) -> int:
    _, pics = load(a.frames)
    static = region(a.static, pics[0].shape[:2])
    lv = levels(pics, static)
    flicker = float(lv.std() / 255 * 100)
    rep: dict = {"frames": len(pics), "blockers": {"flicker": {"ok": flicker <= a.max_flicker, "pct": round(flicker, 3)}}}
    if a.plate and a.mask_dir:
        plate = np.asarray(Image.open(a.plate).convert("RGB"), dtype=np.float32)
        masks = sorted(p for p in a.mask_dir.iterdir() if p.suffix.lower() == ".png")
        if len(masks) != len(pics):
            sys.exit("one mask a frame")
        worst = 0.0
        for p, m in zip(pics, masks):
            keep = ~region(m, p.shape[:2])
            worst = max(worst, float(np.abs(p - plate).mean(axis=2)[keep].mean() / 255 * 100))
        rep["blockers"]["plate"] = {"ok": worst <= a.max_plate, "worst_pct": round(worst, 3)}
    if a.sheet:
        sheet = json.loads(a.sheet.read_text())["frames"]
        grey = [p.mean(axis=2) for p in pics]
        moved = [float((np.abs(b - c) > 10).mean()) >= 0.0002 for c, b in zip(grey, grey[1:])]
        wrong = [i + 2 for i, mv in enumerate(moved) if mv != (sheet[i + 1] != sheet[i])] if len(sheet) == len(pics) else ["length"]
        rep["blockers"]["sheet"] = {"ok": not wrong, "frames_off_sheet": wrong[:40]}
    rep["ok"] = all(b["ok"] for b in rep["blockers"].values())
    (a.out or Path("stop_check.json")).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))
    return 0 if rep["ok"] else 1


def deflicker(a: argparse.Namespace) -> int:
    paths, pics = load(a.frames)
    static = region(a.static, pics[0].shape[:2])
    lv = levels(pics, static)
    target = float(np.median(lv))
    a.to.mkdir(parents=True, exist_ok=True)
    for path, p, level in zip(paths, pics, lv):
        Image.fromarray(np.clip(p * (target / level), 0, 255).astype(np.uint8)).save(a.to / path.name)
    print(json.dumps({"frames": len(pics), "gain_min": round(float(target / lv.max()), 4), "gain_max": round(float(target / lv.min()), 4)}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("measure", "deflicker"))
    ap.add_argument("frames", type=Path)
    ap.add_argument("--static", type=Path, required=True)
    ap.add_argument("--plate", type=Path)
    ap.add_argument("--mask-dir", type=Path)
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--max-flicker", type=float, default=0.4)
    ap.add_argument("--max-plate", type=float, default=2.0)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--to", type=Path)
    a = ap.parse_args()
    if a.mode == "deflicker" and not a.to:
        sys.exit("deflicker needs --to")
    return measure(a) if a.mode == "measure" else deflicker(a)


if __name__ == "__main__":
    raise SystemExit(main())
