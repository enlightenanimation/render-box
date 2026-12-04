"""Picture checks for code-made frames: one spec in, one report out.

Run it in ``sandbox.run`` with this file as the entry and a spec JSON as its argument::

    {"runtime": "python", "entry": "frames.py", "argv": ["frames_spec.json"]}

The spec lists checks; each names the PNG frames (call inputs) it compares. The report is written to
``out/report.json`` in the studio report envelope (``studio.report.v1``), so a gate reads it like any kit report.
Only the standard library, numpy and Pillow are imported; ``frames`` calls ``ffprobe`` by name.

Ops (each check is ``{"id", "op", ...}``; ``kind`` is ``"blocker"`` unless the check says ``"warning"``):

- ``same``    a, b: decoded pixels identical (determinism). value: largest channel difference.
- ``close``   a, b, min_psnr (35): PSNR in dB at least min_psnr (seek against play, renderer agreement, loop seam).
- ``differ``  a, b, min_mad (2.0): mean absolute difference at least min_mad (a new seed must change the picture).
- ``region``  a, b, box_a, box_b, max_diff (0): two equal-size regions agree (tile edges, LOD seams).
- ``iou``     a, b, threshold (128): IoU of the bright masks at least min_iou (0.95) (silhouette agreement).
- ``bbox``    a, threshold (128), min_h and max_h, and/or min_w and max_w: bright-mask height and width as shares
              of the frame's height and width (subject size); every bound given must hold.
- ``flag``    a, colour ([255, 0, 255]), max_share (0): share of pixels exactly the flag colour a page paints when
              an in-page assertion fails (the three.js revision check).
- ``shift``   a, b, near, far, expect_ratio, tolerance (0.15): phase-correlation shift of two boxes; their ratio
              against the ratio the depths predict (parallax).
- ``frames``  video, expect: frame count read by ffprobe equals expect.
- ``same_bytes`` a, b: any two files with equal sha256 (a geometry hash JSON written twice from one seed).
- ``json_differ`` a, b, field: the named top-level field differs between two JSON files (a new seed's hash).
- ``json_same``   a, b, field: the named top-level field is equal (the same Blender build on both runs).

Boxes are ``[x0, y0, x1, y1]`` in pixels. A missing input or tool fails the check with value ``"not_measured"``.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCHEMA = "studio.report.v1"
DEFAULTS = {"min_psnr": 35.0, "min_mad": 2.0, "max_diff": 0, "threshold": 128, "min_iou": 0.95, "tolerance": 0.15}


def sha256_file(path: Path) -> str:
    """The sha256 of a file's bytes, for the report's inputs map."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_rgb(path: str) -> np.ndarray:
    """A PNG or JPEG decoded to an H x W x 3 uint8 array (alpha dropped; compare decoded pixels, never file bytes)."""
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def luma(rgb: np.ndarray) -> np.ndarray:
    """Rec. 709 luma as float32, 0..255."""
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def psnr(a: np.ndarray, b: np.ndarray) -> float:
    """Peak signal-to-noise ratio of two equal-size uint8 images; 99.0 when identical."""
    mse = float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))
    return 99.0 if mse == 0 else round(10.0 * np.log10(255.0 ** 2 / mse), 3)


def crop(img: np.ndarray, box: list[int]) -> np.ndarray:
    x0, y0, x1, y1 = (int(v) for v in box)
    return img[y0:y1, x0:x1]


def phase_shift(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """The (dx, dy) in pixels that moves region a onto region b, by phase correlation with a Hann window."""
    ga, gb = luma(a), luma(b)
    window = np.outer(np.hanning(ga.shape[0]), np.hanning(ga.shape[1]))
    fa, fb = np.fft.fft2((ga - ga.mean()) * window), np.fft.fft2((gb - gb.mean()) * window)
    cross = fb * np.conj(fa)
    cross /= np.maximum(np.abs(cross), 1e-12)
    corr = np.real(np.fft.ifft2(cross))
    dy, dx = np.unravel_index(int(np.argmax(corr)), corr.shape)
    h, w = corr.shape
    return (float(dx - w if dx > w // 2 else dx), float(dy - h if dy > h // 2 else dy))


def measure(check: dict) -> tuple[str, object, object]:
    """Run one check: (status, value, limit)."""
    op, p = check["op"], {**DEFAULTS, **check}
    if op == "frames":
        if shutil.which("ffprobe") is None:
            return "fail", "not_measured", p["expect"]
        done = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_read_frames", "-of", "json", p["video"]], capture_output=True, text=True)
        if done.returncode != 0:
            return "fail", "not_measured", p["expect"]
        count = int(json.loads(done.stdout)["streams"][0]["nb_read_frames"])
        return ("pass" if count == int(p["expect"]) else "fail"), count, int(p["expect"])
    if op == "same_bytes":
        da, db = sha256_file(Path(p["a"])), sha256_file(Path(p["b"]))
        return ("pass" if da == db else "fail"), {"a": da, "b": db}, "equal"
    if op in ("json_differ", "json_same"):
        va = json.loads(Path(p["a"]).read_text()).get(p["field"])
        vb = json.loads(Path(p["b"]).read_text()).get(p["field"])
        if va is None or vb is None:
            return "fail", "not_measured", p["field"]
        ok = (va != vb) if op == "json_differ" else (va == vb)
        return ("pass" if ok else "fail"), {"a": va, "b": vb}, ("differ" if op == "json_differ" else "equal")
    a = load_rgb(p["a"])
    if op == "bbox":
        mask = luma(a) >= p["threshold"]
        ys, xs = np.nonzero(mask.any(axis=1))[0], np.nonzero(mask.any(axis=0))[0]
        h = 0.0 if ys.size == 0 else round((int(ys[-1]) - int(ys[0]) + 1) / a.shape[0], 4)
        w = 0.0 if xs.size == 0 else round((int(xs[-1]) - int(xs[0]) + 1) / a.shape[1], 4)
        value, limit, ok = {}, {}, True
        for axis, share in (("h", h), ("w", w)):
            lo, hi = p.get("min_" + axis), p.get("max_" + axis)
            if lo is None and hi is None:
                continue
            lo, hi = 0.0 if lo is None else lo, 1.0 if hi is None else hi
            value[axis], limit[axis] = share, [lo, hi]
            ok = ok and lo <= share <= hi
        if not value:
            return "fail", "no bound given: set min_h/max_h or min_w/max_w", None
        return ("pass" if ok else "fail"), value, limit
    if op == "flag":
        colour = np.array(p.get("colour", [255, 0, 255]), dtype=np.uint8)
        share = round(float(np.mean(np.all(a == colour, axis=-1))), 6)
        return ("pass" if share <= p.get("max_share", 0.0) else "fail"), share, p.get("max_share", 0.0)
    b = load_rgb(p["b"])
    if op == "region":
        ra, rb = crop(a, p["box_a"]), crop(b, p["box_b"])
        if ra.shape != rb.shape:
            return "fail", f"regions differ in size: {ra.shape} and {rb.shape}", p["max_diff"]
        diff = int(np.max(np.abs(ra.astype(np.int16) - rb.astype(np.int16))))
        return ("pass" if diff <= p["max_diff"] else "fail"), diff, p["max_diff"]
    if op == "shift":
        near = phase_shift(crop(a, p["near"]), crop(b, p["near"]))
        far = phase_shift(crop(a, p["far"]), crop(b, p["far"]))
        far_len, near_len = float(np.hypot(*far)), float(np.hypot(*near))
        if far_len < 0.5:
            return "fail", {"near": near, "far": far, "reason": "the far box did not move; use frames further apart"}, None
        ratio = round(near_len / far_len, 3)
        ok = abs(ratio - p["expect_ratio"]) <= p["tolerance"] * p["expect_ratio"]
        return ("pass" if ok else "fail"), {"ratio": ratio, "near": near, "far": far}, p["expect_ratio"]
    if a.shape != b.shape:
        return "fail", f"sizes differ: {a.shape[1]}x{a.shape[0]} and {b.shape[1]}x{b.shape[0]}", None
    if op == "same":
        diff = int(np.max(np.abs(a.astype(np.int16) - b.astype(np.int16))))
        return ("pass" if diff == 0 else "fail"), diff, 0
    if op == "close":
        value = psnr(a, b)
        return ("pass" if value >= p["min_psnr"] else "fail"), value, p["min_psnr"]
    if op == "differ":
        mad = round(float(np.mean(np.abs(a.astype(np.float64) - b.astype(np.float64)))), 3)
        return ("pass" if mad >= p["min_mad"] else "fail"), mad, p["min_mad"]
    if op == "iou":
        ma, mb = luma(a) >= p["threshold"], luma(b) >= p["threshold"]
        union = int(np.count_nonzero(ma | mb))
        iou = 1.0 if union == 0 else round(int(np.count_nonzero(ma & mb)) / union, 4)
        return ("pass" if iou >= p["min_iou"] else "fail"), iou, p["min_iou"]
    raise ValueError(f"unknown op {op!r}")


def named_files(check: dict) -> list[str]:
    return [check[k] for k in ("a", "b", "video") if k in check]


def run(spec: dict) -> dict:
    """Every check of the spec, as one report envelope."""
    checks, inputs = [], {}
    for check in spec["checks"]:
        kind = check.get("kind", "blocker")
        missing = [name for name in named_files(check) if not Path(name).is_file()]
        for name in named_files(check):
            if Path(name).is_file():
                inputs[name] = sha256_file(Path(name))
        if missing:
            status, value, limit = "fail", "not_measured", None
            reason = "missing input: " + ", ".join(missing)
        else:
            status, value, limit = measure(check)
            reason = None
        row = {"id": check["id"], "kind": kind, "status": status, "value": value, "limit": limit,
               "where": check.get("where", []), "tool": "frames.py " + check["op"]}
        if reason:
            row["reason"] = reason
        checks.append(row)
    thresholds = {c["id"]: {k: v for k, v in c.items() if k in DEFAULTS or k in ("expect", "min_h", "max_h", "min_w",
                                                                                 "max_w", "max_share", "expect_ratio")} for c in spec["checks"]}
    blob = json.dumps(thresholds, sort_keys=True, separators=(",", ":")).encode()
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    warned = [{"id": c["id"]} for c in checks if c["kind"] == "warning" and c["status"] == "fail"]
    return {"schema": SCHEMA, "kind": "frames", "inputs": inputs, "code_digest": sha256_file(Path(__file__)),
            "thresholds": thresholds, "thresholds_sha256": hashlib.sha256(blob).hexdigest(), "checks": checks,
            "blockers_failed": failed, "warnings_raised": warned, "verdict": "fail" if failed else "pass"}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    report = run(json.loads(Path(argv[0]).read_text()))
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": report["blockers_failed"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
