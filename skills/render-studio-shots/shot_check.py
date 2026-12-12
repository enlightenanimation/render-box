"""Shot checks an agent can read: frame 0 and the last frame against the anchors (S02, or the S12 layout warning
for H3 reference-mode takes, which cannot take a first frame), the camera move against the previs (S03), and
frame-difference spikes (S09).

Three commands. ``anchors`` and ``follow`` write ``out/report.json``, a ``studio.report.v1`` envelope whose check
rows carry ``where`` in take seconds and the take id as ``cue``; ``measure`` writes the motion JSON it is given:

    python shot_check.py anchors anchors_spec.json      -> out/report.json   (Pillow and numpy)
    python shot_check.py follow follow_spec.json        -> out/report.json   (numpy)
    /opt/tools/venv/bin/python shot_check.py measure clip.mp4 out/name_motion.json [mask_dir]   (OpenCV)

``anchors`` and ``follow`` run as a plain ``sandbox.run`` python entry on every engine. ``measure`` needs OpenCV, so
run it from a bash entry with the tool venv's python; it has not been run on the engine yet, so check its first output
against a clip whose move you know (a pure pan gives tx only). Measure the take and the previs clay render of the same
shot (conformed to the same fps and size), then compare them with ``follow``. Thresholds are starting values to
calibrate on approved shots. S02 measures layout, edge correlation and colour. Run ``measure.visual`` separately
with the ``ssim`` and ``dino`` lanes for DINOv2 evidence on the same anchor pairs.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

THRESHOLDS = {"layout_min": 0.80, "edge_min": 0.60, "colour_max": 0.12, "follow_r_min": 0.9,
              "endpoint_max": 0.05, "lag_max": 3, "inlier_min": 0.5, "moving_min": 0.01, "spike_ratio": 3.0}


def canonical_digest(doc) -> str:
    """sha256 of the canonical JSON (sorted keys, no spaces, UTF-8), as the studio kit's ``digest``."""
    return hashlib.sha256(json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def envelope(kind: str, inputs: dict, thresholds: dict, checks: list, **extra) -> dict:
    """A ``studio.report.v1`` report; ``blockers_failed`` and ``verdict`` come from the checks only."""
    me = Path(__file__)
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    raised = [{"id": c["id"]} for c in checks if c["kind"] == "warning" and c["status"] == "fail"]
    return {"schema": "studio.report.v1", "kind": kind, "inputs": inputs,
            "code_digest": canonical_digest(sorted([[me.name, hashlib.sha256(me.read_bytes()).hexdigest()]])),
            "thresholds": thresholds, "thresholds_sha256": canonical_digest(thresholds), "checks": checks,
            "blockers_failed": failed, "warnings_raised": raised, "verdict": "fail" if failed else "pass", **extra}


def row(cid: str, kind: str, status: str, value, limit, where: list, reason: str | None = None) -> dict:
    return {"id": cid, "kind": kind, "status": status, "value": value, "limit": limit, "where": where,
            "tool": "shot_check.py", **({"reason": reason} if reason else {})}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def thumb(path: Path, size: tuple[int, int]) -> np.ndarray:
    from PIL import Image
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB").resize(size, Image.BILINEAR), dtype=np.float64) / 255.0


def corr(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a.ravel() - a.mean(), b.ravel() - b.mean()
    den = float(np.sqrt((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / den) if den > 0 else 0.0


def edges(gray: np.ndarray) -> np.ndarray:
    gx, gy = np.zeros_like(gray), np.zeros_like(gray)
    gx[:, 1:-1], gy[1:-1, :] = gray[:, 2:] - gray[:, :-2], gray[2:, :] - gray[:-2, :]
    return np.hypot(gx, gy)


def compare(frame: Path, anchor: Path, t: dict) -> dict:
    """Layout (64x36 luma thumbnail correlation, 36x64 for portrait), edges (gradient correlation at 128x72), colour (mean RGB gap)."""
    from PIL import Image
    with Image.open(anchor) as im:
        size = (128, 72) if im.width >= im.height else (72, 128)
    fa, aa = thumb(frame, size), thumb(anchor, size)
    ga, gb = fa.mean(axis=2), aa.mean(axis=2)
    small = lambda g: g.reshape(g.shape[0] // 2, 2, g.shape[1] // 2, 2).mean(axis=(1, 3))
    layout, edge = corr(small(ga), small(gb)), corr(edges(ga), edges(gb))
    colour = float(np.abs(fa.mean(axis=(0, 1)) - aa.mean(axis=(0, 1))).max())
    ok = layout >= t["layout_min"] and edge >= t["edge_min"] and colour <= t["colour_max"]
    return {"frame": frame.name, "anchor": anchor.name, "layout": round(layout, 3), "edges": round(edge, 3),
            "colour_gap": round(colour, 3), "status": "pass" if ok else "fail"}


def cmd_anchors(spec: dict, root: Path, t: dict) -> tuple[list, dict]:
    """S02 for first-frame and first/last-frame takes. A reference-mode take (``mode: "reference"``) cannot be
    given a first frame, so S02 is not_applicable and the layout comparison becomes the S12 warning; identity
    is then carried by S07."""
    fps, take = float(spec.get("fps", 24)), spec.get("take")
    pairs = [compare(root / p["frame"], root / p["anchor"], t) for p in spec["pairs"]]
    where = [{"t0": round(int(p.get("at_frame", 0)) / fps, 4), "t1": round((int(p.get("at_frame", 0)) + 1) / fps, 4),
              "cue": take} for p in spec["pairs"]]
    inputs = {name: sha(root / name) for p in spec["pairs"] for name in (p["frame"], p["anchor"])}
    limits = {"layout_min": t["layout_min"], "edge_min": t["edge_min"], "colour_max": t["colour_max"]}
    if spec.get("mode") == "reference":
        loose = [p for p in pairs if p["layout"] < t["layout_min"]]
        checks = [row("S02", "blocker", "not_applicable", None, limits, where,
                      "H3 reference mode takes no first frame; identity is carried by S07"),
                  row("S12", "warning", "fail" if loose else "pass", pairs, {"layout_min": t["layout_min"]}, where)]
    else:
        bad = any(p["status"] == "fail" for p in pairs)
        checks = [row("S02", "blocker", "fail" if bad else "pass", pairs, limits, where)]
    return checks, inputs


def cmd_follow(spec: dict, root: Path, t: dict) -> tuple[list, dict]:
    take = json.loads((root / spec["take_motion"]).read_text())
    plan = json.loads((root / spec["previs_motion"]).read_text())
    inputs = {spec["take_motion"]: sha(root / spec["take_motion"]), spec["previs_motion"]: sha(root / spec["previs_motion"])}
    fps, cue = float(spec.get("fps", 24)), spec.get("take")
    n = min(len(take["frames"]), len(plan["frames"]))
    whole = [{"t0": 0.0, "t1": round(n / fps, 4), "cue": cue}]
    limits = {k: t[k] for k in ("follow_r_min", "endpoint_max", "lag_max", "inlier_min")}
    inliers = float(np.median([f["inliers"] for f in take["frames"][:n]]))
    if inliers < t["inlier_min"]:
        return [row("S03", "blocker", "fail", "not_measured", limits, whole,
                    f"median RANSAC inlier ratio {inliers:.2f} < {t['inlier_min']}: estimate unreliable")], inputs
    rows = []
    for key in ("tx", "ty", "scale"):
        a = np.cumsum([f[key] for f in take["frames"][:n]])
        b = np.cumsum([f[key] for f in plan["frames"][:n]])
        if float(b.max() - b.min()) < t["moving_min"]:
            rows.append({"channel": key, "status": "not_applicable", "reason": "the previs does not move here"})
            continue
        va, vb = np.diff(a, prepend=0), np.diff(b, prepend=0)
        lags = range(-6, 7)
        lag = max(lags, key=lambda k: corr(va[max(0, k):n + min(0, k)], vb[max(0, -k):n - max(0, k)]))
        r, end = corr(a, b), float(abs(a[-1] - b[-1]))
        ok = r >= t["follow_r_min"] and end <= t["endpoint_max"] and abs(lag) <= t["lag_max"]
        rows.append({"channel": key, "r": round(r, 3), "endpoint_error": round(end, 4), "lag_frames": lag,
                     "status": "pass" if ok else "fail"})
    failed = any(r_["status"] == "fail" for r_ in rows)
    moving = [r_ for r_ in rows if r_["status"] != "not_applicable"]
    check = row("S03", "blocker", "fail" if failed else ("pass" if moving else "not_applicable"),
                {"channels": rows, "inlier_median": round(inliers, 3)}, limits, whole,
                None if moving else "the previs camera does not move")
    diffs = np.array([f["diff"] for f in take["frames"][:n]])
    med = float(np.median(diffs)) or 1e-9
    spikes = [i for i, d in enumerate(diffs) if d > t["spike_ratio"] * med]
    spike = row("S09", "warning", "fail" if spikes else "pass", spikes[:30],
                f"{t['spike_ratio']}x median frame difference",
                [{"t0": round(i / fps, 4), "t1": round((i + 1) / fps, 4), "cue": cue} for i in spikes[:30]])
    return [check, spike], inputs


def cmd_measure(video: str, target: str, mask_dir: str | None) -> dict:
    """Per frame: global similarity transform (tx, ty as fractions of width; scale - 1) from Shi-Tomasi corners
    tracked by pyramidal Lucas-Kanade and fitted by RANSAC, its inlier ratio, and the mean absolute grey difference
    to the previous frame. Optional masks (mask_NNNN.png, white = moving subject) are left out of the tracking."""
    import cv2
    cap, frames, prev, k = cv2.VideoCapture(video), [], None, 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        width = gray.shape[1]
        row = {"tx": 0.0, "ty": 0.0, "scale": 0.0, "inliers": 1.0, "diff": 0.0}
        if prev is not None:
            keep = None
            if mask_dir:
                m = cv2.imread(str(Path(mask_dir) / f"mask_{k:04d}.png"), cv2.IMREAD_GRAYSCALE)
                keep = None if m is None else (m < 128).astype(np.uint8) * 255
            pts = cv2.goodFeaturesToTrack(prev, maxCorners=400, qualityLevel=0.01, minDistance=8, mask=keep)
            if pts is not None and len(pts) >= 8:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, gray, pts, None)
                good = st.ravel() == 1
                m2, inl = cv2.estimateAffinePartial2D(pts[good], nxt[good], method=cv2.RANSAC)
                if m2 is not None:
                    s = float(np.hypot(m2[0, 0], m2[1, 0]))
                    row = {"tx": float(m2[0, 2]) / width, "ty": float(m2[1, 2]) / width, "scale": s - 1.0,
                           "inliers": float(inl.mean()) if inl is not None else 0.0}
                else:
                    row["inliers"] = 0.0
            else:
                row["inliers"] = 0.0
            row["diff"] = float(np.abs(gray.astype(np.int16) - prev.astype(np.int16)).mean()) / 255.0
        frames.append(row)
        prev, k = gray, k + 1
    doc = {"schema": "shots.motion.v1", "video": Path(video).name, "frames": frames}
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    Path(target).write_text(json.dumps(doc))
    return {"frames": len(frames)}


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help") or argv[0] not in ("anchors", "follow", "measure"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    if argv[0] == "measure":
        print(json.dumps(cmd_measure(argv[1], argv[2], argv[3] if len(argv) > 3 else None)))
        return 0
    spec_path = Path(argv[1])
    spec = json.loads(spec_path.read_text())
    t = {**THRESHOLDS, **spec.get("thresholds", {})}
    checks, inputs = (cmd_anchors if argv[0] == "anchors" else cmd_follow)(spec, spec_path.parent, t)
    inputs[spec_path.name] = sha(spec_path)
    report = envelope(f"shots.{argv[0]}", inputs, t, checks, shot=spec.get("shot"), take=spec.get("take"))
    Path("out").mkdir(exist_ok=True)
    Path("out", "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({c["id"]: c["status"] for c in report["checks"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
