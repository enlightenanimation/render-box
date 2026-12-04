"""Measure look-development sheets: palette distance, silhouette overlap and one variable per change.

    python3 look_measure.py palette spec.json
        spec {scene: <one entry of colour_script.json "scenes", copied whole>, images: [png],
              k?: 5, max_delta_e?: 12, min_cluster_share?: 0.05}
        (or, instead of scene, tokens: {name: hex} with signature: [name]; the older tokens: {name: {hex, signature}}
         is still read)
    python3 look_measure.py silhouette spec.json
        spec {masks: {character: cutout.png (RGBA, from image.remove_background)}, max_iou?: 0.6}
    python3 look_measure.py changes spec.json
        spec {changes: look/changes.jsonl, from_line?: 1}   lines since the last gate; check look.one_variable

Runs in sandbox.run (runtime python: numpy and Pillow only). Writes out/report.json (studio.report.v1). Exit 0 when
every check passes, 1 otherwise. Colour distance is CIE76 delta E in CIELAB (D65), on pixels downscaled to 320 px
wide. All thresholds are starting values to calibrate on the first approved sheets.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

M_RGB_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                      [0.2126729, 0.7151522, 0.0721750],
                      [0.0193339, 0.1191920, 0.9503041]])
WHITE_D65 = np.array([0.95047, 1.0, 1.08883])


def srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB values 0..255, shape (..., 3), to CIELAB under D65."""
    c = rgb.astype(np.float64) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = lin @ M_RGB_XYZ.T / WHITE_D65
    d = 6 / 29
    f = np.where(xyz > d ** 3, np.cbrt(xyz), xyz / (3 * d * d) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def hex_rgb(value: str) -> np.ndarray:
    v = value.lstrip("#")
    return np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


def pixels(path: str, width: int = 320) -> np.ndarray:
    img = Image.open(path).convert("RGB")
    h = max(1, round(img.height * width / img.width))
    return np.asarray(img.resize((width, h), Image.Resampling.BILINEAR)).reshape(-1, 3)


def kmeans(points: np.ndarray, k: int, iterations: int = 25, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Seeded k-means++ in Lab: cluster centres and each cluster's share of the points."""
    rng = np.random.default_rng(seed)
    centres = [points[rng.integers(len(points))]]
    for _ in range(1, k):
        dist = np.min([((points - c) ** 2).sum(1) for c in centres], axis=0)
        centres.append(points[rng.choice(len(points), p=dist / dist.sum())] if dist.sum() else points[0])
    centres = np.array(centres)
    for _ in range(iterations):
        label = ((points[:, None, :] - centres[None]) ** 2).sum(2).argmin(1)
        centres = np.array([points[label == i].mean(0) if (label == i).any() else centres[i] for i in range(k)])
    label = ((points[:, None, :] - centres[None]) ** 2).sum(2).argmin(1)
    return centres, np.bincount(label, minlength=k) / len(points)


def scene_tokens(spec: dict) -> tuple[dict[str, str], set[str]]:
    """Tokens as {name: hex} and the signature names, from a colour-script scene entry or the flat forms."""
    source = spec.get("scene") if isinstance(spec.get("scene"), dict) else spec
    raw, signature = source["tokens"], set(source.get("signature", []))
    tokens = {}
    for name, value in raw.items():
        if isinstance(value, dict):
            tokens[name] = value["hex"]
            if value.get("signature"):
                signature.add(name)
        else:
            tokens[name] = value
    unknown = signature - set(tokens)
    if unknown:
        raise ValueError(f"signature names no token: {sorted(unknown)}")
    return tokens, signature


def palette(spec: dict) -> list[dict]:
    k, limit, floor = spec.get("k", 5), spec.get("max_delta_e", 12.0), spec.get("min_cluster_share", 0.05)
    hexes, signature = scene_tokens(spec)
    names = list(hexes)
    tokens = srgb_to_lab(np.array([hex_rgb(hexes[n]) for n in names]))
    checks = []
    for image in spec["images"]:
        centres, share = kmeans(srgb_to_lab(pixels(image)), k)
        dist = np.sqrt(((centres[:, None, :] - tokens[None]) ** 2).sum(2))
        clusters = [{"share": round(float(s), 3), "nearest": names[int(d.argmin())], "delta_e": round(float(d.min()), 2)}
                    for s, d in zip(share, dist) if s >= floor]
        off = [c for c in clusters if c["delta_e"] > limit]
        missing = [n for i, n in enumerate(names) if n in signature and float(dist[:, i].min()) > limit]
        problems = [f"cluster {c['share']:.0%} is {c['delta_e']} from {c['nearest']}" for c in off]
        problems += [f"signature token {n} not found" for n in missing]
        checks.append({"id": "look.palette", "kind": "blocker", "status": "fail" if problems else "pass",
                       "value": clusters, "limit": limit, "where": [{"t0": 0, "t1": 0, "cue": image}],
                       "tool": "look_measure", **({"reason": "; ".join(problems)} if problems else {})})
    return checks


def mask(path: str, height: int = 512) -> np.ndarray:
    alpha = np.asarray(Image.open(path).convert("RGBA"))[..., 3] > 127
    rows, cols = np.where(alpha)
    if not len(rows):
        return np.zeros((height, 1), bool)
    crop = Image.fromarray((alpha[rows.min():rows.max() + 1, cols.min():cols.max() + 1] * 255).astype(np.uint8))
    w = max(1, round(crop.width * height / crop.height))
    return np.asarray(crop.resize((w, height), Image.Resampling.NEAREST)) > 127


def iou(a: np.ndarray, b: np.ndarray) -> float:
    """Overlap of two height-normalised silhouettes, centred on a shared canvas."""
    width = max(a.shape[1], b.shape[1])
    pad = lambda m: np.pad(m, ((0, 0), ((width - m.shape[1]) // 2, width - m.shape[1] - (width - m.shape[1]) // 2)))  # noqa: E731
    a, b = pad(a), pad(b)
    union = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / union) if union else 0.0


def silhouette(spec: dict) -> list[dict]:
    limit = spec.get("max_iou", 0.6)
    masks = {name: mask(path) for name, path in spec["masks"].items()}
    checks = []
    for x, y in itertools.combinations(sorted(masks), 2):
        value = round(iou(masks[x], masks[y]), 3)
        checks.append({"id": "look.silhouette", "kind": "blocker", "status": "pass" if value < limit else "fail",
                       "value": value, "limit": limit, "where": [{"t0": 0, "t1": 0, "cue": f"{x}|{y}"}],
                       "tool": "look_measure",
                       **({} if value < limit else {"reason": f"{x} and {y} overlap {value} (must be < {limit})"})})
    return checks


MULTI = re.compile(r",|;|\band\b|\+")


def changes(spec: dict) -> list[dict]:
    """look.one_variable: every change line names one field (one preset field or one sheet's prompt line)."""
    first = int(spec.get("from_line", 1))
    problems, value = [], []
    for n, text in enumerate(Path(spec["changes"]).read_text().splitlines(), start=1):
        if n < first or not text.strip():
            continue
        try:
            line = json.loads(text)
        except ValueError:
            problems.append(f"line {n}: not JSON")
            continue
        field = line.get("field") if isinstance(line, dict) else None
        missing = [k for k in ("field", "from", "to", "why") if not isinstance(line, dict) or k not in line]
        if missing:
            problems.append(f"line {n}: missing {', '.join(missing)}")
        elif not isinstance(field, str) or not field.strip() or MULTI.search(field):
            problems.append(f"line {n}: field {field!r} names more than one variable")
        value.append({"line": n, "field": field})
    return [{"id": "look.one_variable", "kind": "blocker", "status": "fail" if problems else "pass", "value": value,
             "limit": "one field per change line", "where": [{"t0": 0, "t1": 0, "cue": spec["changes"]}],
             "tool": "look_measure", **({"reason": "; ".join(problems)} if problems else {})}]


def main(argv: list[str]) -> int:
    modes = {"palette": palette, "silhouette": silhouette, "changes": changes}
    if len(argv) != 2 or argv[0] not in modes:
        print(__doc__)
        return 2
    spec_path = Path(argv[1])
    spec = json.loads(spec_path.read_text())
    checks = modes[argv[0]](spec)
    files = [spec_path, *map(Path, spec.get("images", [])), *map(Path, spec.get("masks", {}).values()),
             *([Path(spec["changes"])] if argv[0] == "changes" else [])]
    defaults = {"palette": {"k": 5, "max_delta_e": 12.0, "min_cluster_share": 0.05}, "silhouette": {"max_iou": 0.6},
                "changes": {}}[argv[0]]
    thresholds = {**defaults, **{k: v for k, v in spec.items() if k in defaults}}
    canonical = json.dumps(thresholds, sort_keys=True, separators=(",", ":")).encode()
    failed = sorted({c["id"] for c in checks if c["status"] == "fail"})
    report = {"schema": "studio.report.v1", "kind": f"look_{argv[0]}",
              "inputs": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
              "code_digest": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "thresholds": thresholds,
              "thresholds_sha256": hashlib.sha256(canonical).hexdigest(), "checks": checks,
              "blockers_failed": failed, "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1))
    for c in checks:
        print(c["id"], c["where"][0]["cue"], c["status"], c.get("reason", ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
