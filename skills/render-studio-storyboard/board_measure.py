"""Board helpers: draw fix marks, detect marks that leaked into a clean frame, and catch copy-paste framing.

    python3 board_measure.py annotate spec.json
        spec {image, out, marks: [{type: circle, box: [x0, y0, x1, y1]} | {type: arrow, from: [x, y], to: [x, y]}
              | {type: note, at: [x, y], text}], colour?: "#FF00FF", width?: 6}
    python3 board_measure.py leak spec.json
        spec {clean, before, colour?: "#FF00FF", tolerance?: 60, max_share?: 0.0005}
        before = history/<id>/v<n>.png, the unmarked version that was marked; never the v<n>_marks.png copy, whose
        marks would be subtracted and hide a leak. A before of another size is resized to clean's size (nearest).
    python3 board_measure.py diversity spec.json
        spec {label, detections: {board_id: detections.json from image.detect}, boards?: {board_id: png},
              min_std?: 0.04}
        Boxes are divided by each board's own size: detections.json's "size", else the board PNG's, else a fail.

Runs in sandbox.run (runtime python: numpy and Pillow only). annotate writes the marked copy; leak and diversity write
out/report.json (studio.report.v1). Exit 1 when a check fails. Thresholds are starting values to calibrate.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def rgb(hex_value: str) -> tuple[int, int, int]:
    v = hex_value.lstrip("#")
    return int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)


def annotate(spec: dict) -> int:
    """Marks in one colour the palette never uses, so a leak can be measured afterwards."""
    img = Image.open(spec["image"]).convert("RGB")
    draw, colour, width = ImageDraw.Draw(img), rgb(spec.get("colour", "#FF00FF")), int(spec.get("width", 6))
    font = ImageFont.load_default(size=max(20, img.width // 60))
    for mark in spec["marks"]:
        if mark["type"] == "circle":
            draw.ellipse(mark["box"], outline=colour, width=width)
        elif mark["type"] == "arrow":
            (x0, y0), (x1, y1) = mark["from"], mark["to"]
            draw.line([x0, y0, x1, y1], fill=colour, width=width)
            angle, head = math.atan2(y1 - y0, x1 - x0), width * 5
            for side in (-0.5, 0.5):
                draw.line([x1, y1, x1 - head * math.cos(angle + side), y1 - head * math.sin(angle + side)],
                          fill=colour, width=width)
        elif mark["type"] == "note":
            draw.text(tuple(mark["at"]), mark["text"], fill=colour, font=font)
    Path(spec["out"]).parent.mkdir(parents=True, exist_ok=True)
    img.save(spec["out"])
    print(spec["out"])
    return 0


def near(path: str, colour: tuple[int, int, int], tolerance: float) -> np.ndarray:
    px = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)
    return np.sqrt(((px - np.array(colour)) ** 2).sum(-1)) <= tolerance


def leak(spec: dict) -> list[dict]:
    colour, tol, limit = rgb(spec.get("colour", "#FF00FF")), spec.get("tolerance", 60), spec.get("max_share", 0.0005)
    if "_marks" in Path(str(spec.get("before", ""))).stem:
        return [{"id": "board.annotation_leak", "kind": "blocker", "status": "fail", "value": "not_measured",
                 "limit": limit, "where": [{"t0": 0, "t1": 0, "cue": spec["clean"]}], "tool": "board_measure",
                 "reason": "before is a marked copy; pass the unmarked history/<id>/v<n>.png"}]
    hits = near(spec["clean"], colour, tol)
    resized = None
    if spec.get("before"):
        img = Image.open(spec["before"]).convert("RGB")
        if (img.height, img.width) != hits.shape:
            resized = [img.width, img.height]
            img = img.resize((hits.shape[1], hits.shape[0]), Image.Resampling.NEAREST)
        px = np.asarray(img, dtype=np.float64)
        hits &= ~(np.sqrt(((px - np.array(colour)) ** 2).sum(-1)) <= tol)
    share = float(hits.mean())
    ys, xs = np.where(hits)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    ok = share <= limit
    return [{"id": "board.annotation_leak", "kind": "blocker", "status": "pass" if ok else "fail",
             "value": {"share": round(share, 6), "box": box, "before_resized_from": resized}, "limit": limit,
             "where": [{"t0": 0, "t1": 0, "cue": spec["clean"]}], "tool": "board_measure",
             **({} if ok else {"reason": f"{share:.4%} of pixels are mark-coloured, inside {box}"})}]


def boxes(path: str, label: str) -> list[dict]:
    """image.detect's detections.json: a list, or a dict holding one; each item has a box and a label."""
    doc = json.loads(Path(path).read_text())
    items = doc.get("detections", doc.get("boxes", [])) if isinstance(doc, dict) else doc
    return [d for d in items if label.lower() in str(d.get("label", "")).lower()]


def board_size(board: str, path: str, spec: dict) -> tuple[int, int] | None:
    """(width, height) of the image the boxes were drawn on: image.detect's own "size", else the board PNG."""
    doc = json.loads(Path(path).read_text())
    if isinstance(doc, dict) and isinstance(doc.get("size"), list) and len(doc["size"]) == 2:
        return int(doc["size"][0]), int(doc["size"][1])
    png = spec.get("boards", {}).get(board)
    return Image.open(png).size if png else None


def diversity(spec: dict) -> list[dict]:
    """Centre x, centre y and height of the subject's best box across boards; all three nearly constant is a copy."""
    rows, missing, unsized = {}, [], []
    for board, path in sorted(spec["detections"].items()):
        found = sorted(boxes(path, spec["label"]), key=lambda d: -float(d.get("score", 0)))
        if not found:
            missing.append(board)
            continue
        x0, y0, x1, y1 = (found[0].get("box") or found[0].get("bbox"))[:4]
        size = board_size(board, path, spec)
        if not size:
            unsized.append(board)
            continue
        w, h = size
        rows[board] = [(x0 + x1) / 2 / w, (y0 + y1) / 2 / h, (y1 - y0) / h]
    if unsized:
        return [{"id": "board.diversity", "kind": "blocker", "status": "fail", "value": "not_measured", "limit": 3,
                 "where": [], "tool": "board_measure",
                 "reason": f"no image size for {', '.join(unsized)}: detections.json has no size and boards has no PNG"}]
    if len(rows) < 3:
        return [{"id": "board.diversity", "kind": "blocker", "status": "not_applicable", "value": len(rows),
                 "limit": 3, "where": [], "tool": "board_measure", "reason": "fewer than 3 boards show the subject"}]
    std = np.array(list(rows.values())).std(0)
    limit = spec.get("min_std", 0.04)
    ok = bool((std >= limit).any())
    return [{"id": "board.diversity", "kind": "blocker", "status": "pass" if ok else "fail",
             "value": {"std_cx_cy_h": [round(float(s), 4) for s in std], "boards": len(rows), "missing": missing},
             "limit": limit, "where": [], "tool": "board_measure",
             **({} if ok else {"reason": "the subject sits at the same place and size on every board"})}]


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("annotate", "leak", "diversity"):
        print(__doc__)
        return 2
    spec_path = Path(argv[1])
    spec = json.loads(spec_path.read_text())
    if argv[0] == "annotate":
        return annotate(spec)
    checks = leak(spec) if argv[0] == "leak" else diversity(spec)
    files = [spec_path] + [Path(spec[k]) for k in ("clean", "before") if spec.get(k)]
    files += [Path(p) for p in spec.get("detections", {}).values()]
    files += [Path(p) for p in spec.get("boards", {}).values()]
    defaults = ({"colour": "#FF00FF", "tolerance": 60, "max_share": 0.0005} if argv[0] == "leak"
                else {"min_std": 0.04})
    thresholds = {**defaults, **{k: spec[k] for k in defaults if k in spec}}
    failed = [c["id"] for c in checks if c["status"] == "fail"]
    report = {"schema": "studio.report.v1", "kind": f"board_{argv[0]}",
              "inputs": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
              "code_digest": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "thresholds": thresholds,
              "thresholds_sha256": hashlib.sha256(json.dumps(thresholds, sort_keys=True).encode()).hexdigest(),
              "checks": checks, "blockers_failed": failed, "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1))
    for c in checks:
        print(c["id"], c["status"], c.get("reason", ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
