"""Display-space grade tools: fit an ASC CDL that matches one source to a reference, bake CDLs into a .cube, and
report the match checks G01-G05 as a studio.report.v1 envelope.

Runs as `sandbox.run {runtime: python, entry: grade.py, argv: [<command>, <spec.json>]}` with numpy and Pillow (the
graphics venv). Every frame is display-referred Rec.709 / sRGB 8-bit PNG: grade after each source was tone-mapped
exactly once, never on scene-linear data.

  fit  spec.json  {pairs: [{ref, src}], patches?: [{name, ref_box, src_box, max_de}]} -> out/cdl.json, out/report.json
  cube spec.json  {cdls: [cdl.json, ...], size?: 33}  (applied in order) -> out/grade.cube
  check spec.json {pairs: [{ref, src}], patches?} -> out/report.json, where src frames were graded by ffmpeg's lut3d

Every pair is two frames of the same scene and light state: never pair a night shot with a day reference.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

THRESHOLDS = {"mean_luma": 0.02, "percentiles": 0.03, "black_p05": 0.015, "hue_corr": 0.9, "patch_de": 4.0,
              "hue_min_share": 0.01}   # G04 needs this share of pixels above 0.15 saturation in both frames
LUMA = np.array([0.2126, 0.7152, 0.0722])


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0


def stats(rgb: np.ndarray) -> dict:
    y = rgb @ LUMA
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    hue = hue_deg(rgb)
    hist = np.histogram(hue[sat > 0.15], bins=36, range=(0, 360))[0].astype(float)
    # Circular smoothing over +-20 degrees, so a shift across one 10-degree bin edge does not read as a new hue.
    hist = sum(w * np.roll(hist, k) for k, w in zip(range(-2, 3), (1, 2, 3, 2, 1))) / 9
    p = np.percentile(y, [0.5, 5, 50, 95])
    return {"mean": float(y.mean()), "p05": float(p[0]), "p5": float(p[1]), "p50": float(p[2]), "p95": float(p[3]),
            "chroma": float((mx - mn).mean()), "hue_hist": hist, "sat_share": float((sat > 0.15).mean())}


def hue_deg(rgb: np.ndarray) -> np.ndarray:
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360


def apply_cdl(rgb: np.ndarray, cdl: dict) -> np.ndarray:
    """ASC CDL: out = clamp(in * slope + offset) ** power per channel, then saturation about Rec.709 luma."""
    out = np.clip(rgb * np.array(cdl["slope"]) + np.array(cdl["offset"]), 0, 1) ** np.array(cdl["power"])
    y = (out @ LUMA)[..., None]
    return np.clip(y + cdl["saturation"] * (out - y), 0, 1)


def fit(pairs: list[tuple[np.ndarray, np.ndarray]]) -> dict:
    """Per channel, slope and offset match the 5th to 95th percentile spread and the black level; one power matches
    the luma median; saturation matches mean chroma. Pairs are frames of the same moment or the same lit set."""
    ref = np.concatenate([r.reshape(-1, 3) for r, _ in pairs])
    src = np.concatenate([s.reshape(-1, 3) for _, s in pairs])
    r5, r95 = np.percentile(ref, 5, axis=0), np.percentile(ref, 95, axis=0)
    s5, s95 = np.percentile(src, 5, axis=0), np.percentile(src, 95, axis=0)
    slope = (r95 - r5) / np.maximum(s95 - s5, 1e-4)
    offset = r5 - slope * s5
    cdl = {"slope": slope.tolist(), "offset": offset.tolist(), "power": [1.0, 1.0, 1.0], "saturation": 1.0}
    target = np.median(ref @ LUMA)
    mid = np.median(apply_cdl(src, cdl) @ LUMA)
    power = float(np.log(max(target, 1e-4)) / np.log(min(max(mid, 1e-4), 0.9999)))
    cdl["power"] = [power] * 3
    graded = apply_cdl(src, cdl)
    chroma = (graded.max(-1) - graded.min(-1)).mean()
    cdl["saturation"] = float((ref.max(-1) - ref.min(-1)).mean() / max(chroma, 1e-4))
    return {k: (np.round(v, 5).tolist() if isinstance(v, list) else round(v, 5)) for k, v in cdl.items()}


def lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB to CIE Lab (D65)."""
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    xyz = lin @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def de2000(a: np.ndarray, b: np.ndarray) -> float:
    """CIEDE2000 between two Lab colours."""
    L1, a1, b1 = a
    L2, a2, b2 = b
    c_bar = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    g = 0.5 * (1 - np.sqrt(c_bar ** 7 / (c_bar ** 7 + 25 ** 7)))
    a1p, a2p = a1 * (1 + g), a2 * (1 + g)
    c1p, c2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p, h2p = np.degrees(np.arctan2(b1, a1p)) % 360, np.degrees(np.arctan2(b2, a2p)) % 360
    dl, dc = L2 - L1, c2p - c1p
    dh = h2p - h1p - 360 * np.sign(h2p - h1p) * (abs(h2p - h1p) > 180)
    dH = 2 * np.sqrt(c1p * c2p) * np.sin(np.radians(dh / 2))
    l_bar, cp_bar = (L1 + L2) / 2, (c1p + c2p) / 2
    hp_bar = (h1p + h2p + 360 * (abs(h1p - h2p) > 180)) / 2
    t = (1 - 0.17 * np.cos(np.radians(hp_bar - 30)) + 0.24 * np.cos(np.radians(2 * hp_bar))
         + 0.32 * np.cos(np.radians(3 * hp_bar + 6)) - 0.20 * np.cos(np.radians(4 * hp_bar - 63)))
    sl = 1 + 0.015 * (l_bar - 50) ** 2 / np.sqrt(20 + (l_bar - 50) ** 2)
    sc, sh = 1 + 0.045 * cp_bar, 1 + 0.015 * cp_bar * t
    rt = (-2 * np.sqrt(cp_bar ** 7 / (cp_bar ** 7 + 25 ** 7))
          * np.sin(np.radians(60 * np.exp(-(((hp_bar - 275) / 25) ** 2)))))
    return float(np.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2 + rt * (dc / sc) * (dH / sh)))


def check_rows(pairs, patches, base: Path) -> list[dict]:
    rows = []
    for n, (ref, src) in enumerate(pairs):
        a, b = stats(ref), stats(src)
        where = [{"t0": n, "t1": n, "cue": f"pair {n}"}]
        rows.append(row("G01", abs(a["mean"] - b["mean"]), THRESHOLDS["mean_luma"], where))
        rows.append(row("G02", max(abs(a[k] - b[k]) for k in ("p5", "p50", "p95")), THRESHOLDS["percentiles"], where))
        rows.append(row("G03", abs(a["p05"] - b["p05"]), THRESHOLDS["black_p05"], where))
        share = min(a["sat_share"], b["sat_share"])
        if share < THRESHOLDS["hue_min_share"]:
            rows.append(not_applicable("G04", round(share, 4), where, "too few saturated pixels for a hue histogram "
                                       "(dark or desaturated frame); colour targets (D07) decide"))
        elif a["hue_hist"].std() == 0 or b["hue_hist"].std() == 0:
            rows.append(not_applicable("G04", "flat hue histogram", where, "a flat hue histogram has no correlation"))
        else:
            corr = float(np.corrcoef(a["hue_hist"], b["hue_hist"])[0, 1])
            rows.append(row("G04", corr, THRESHOLDS["hue_corr"], where, higher=True))
    for p in patches or []:
        ref, src = pairs[p.get("pair", 0)]
        x0, y0, x1, y1 = p["ref_box"]
        u0, v0, u1, v1 = p["src_box"]
        d = de2000(lab(ref[y0:y1, x0:x1].reshape(-1, 3).mean(0)), lab(src[v0:v1, u0:u1].reshape(-1, 3).mean(0)))
        rows.append(row("G05", d, p.get("max_de", THRESHOLDS["patch_de"]), [{"t0": 0, "t1": 0, "cue": p["name"]}]))
    return rows


def row(cid: str, value: float, limit: float, where, higher: bool = False) -> dict:
    ok = value >= limit if higher else value <= limit
    return {"id": cid, "kind": "blocker", "status": "pass" if ok else "fail", "value": round(value, 4),
            "limit": limit, "where": where, "tool": "grade.py"}


def not_applicable(cid: str, value, where, reason: str) -> dict:
    return {"id": cid, "kind": "blocker", "status": "not_applicable", "value": value,
            "limit": THRESHOLDS["hue_corr"], "where": where, "tool": "grade.py", "reason": reason}


def envelope(rows: list[dict], inputs: dict) -> dict:
    failed = sorted({r["id"] for r in rows if r["status"] == "fail"})
    text = json.dumps(THRESHOLDS, sort_keys=True, separators=(",", ":"))
    return {"schema": "studio.report.v1", "kind": "grade", "inputs": inputs,
            "code_digest": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "thresholds": THRESHOLDS,
            "thresholds_sha256": hashlib.sha256(text.encode()).hexdigest(), "checks": rows,
            "blockers_failed": failed, "warnings_raised": [], "verdict": "fail" if failed else "pass"}


def cube(cdls: list[dict], size: int) -> str:
    axis = np.linspace(0, 1, size)
    b, g, r = np.meshgrid(axis, axis, axis, indexing="ij")    # red changes fastest, as .cube requires
    rgb = np.stack([r, g, b], -1).reshape(-1, 3)
    for cdl in cdls:
        rgb = apply_cdl(rgb, cdl)
    lines = [f"LUT_3D_SIZE {size}", "DOMAIN_MIN 0 0 0", "DOMAIN_MAX 1 1 1"]
    return "\n".join(lines + [f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in rgb]) + "\n"


def main(argv: list[str]) -> int:
    command, spec_path = argv[0], Path(argv[1])
    spec, base = json.loads(spec_path.read_text()), spec_path.parent
    Path("out").mkdir(exist_ok=True)
    if command == "cube":
        cdls = [json.loads((base / c).read_text()) for c in spec["cdls"]]
        Path("out/grade.cube").write_text(cube(cdls, spec.get("size", 33)))
        print("out/grade.cube")
        return 0
    pairs = [(load(base / p["ref"]), load(base / p["src"])) for p in spec["pairs"]]
    inputs = {p[k]: hashlib.sha256((base / p[k]).read_bytes()).hexdigest() for p in spec["pairs"] for k in ("ref", "src")}
    before = check_rows(pairs, spec.get("patches"), base)
    if command == "fit":
        cdl = fit(pairs)
        Path("out/cdl.json").write_text(json.dumps(cdl, indent=1))
        pairs = [(r, apply_cdl(s, cdl)) for r, s in pairs]
    report = envelope(check_rows(pairs, spec.get("patches"), base), inputs)
    report["before"] = before
    Path("out/report.json").write_text(json.dumps(report, indent=1))
    print(report["verdict"], report["blockers_failed"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
