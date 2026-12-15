"""Consent-bound shot face replacement, registration and identity continuity. See face_swap.md."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from identity_common import as_input, check_consent, consent_template, engine_record, make_client, upload_checked  # noqa: E402

ROLES = ("donor", "performer", "others")
MODES = {"swap": ("video.face_replace", "video.face_match"),
         "animate": ("video.portrait_animate", "video.face_replace", "video.face_match"),
         "align": ("video.face_match",)}
MOVIE = (".mp4", ".webm", ".mov", ".mkv", ".m4v")
STILL = (".jpg", ".jpeg", ".png", ".webp")
# Canonical edit coordinates for two eye centres, nose tip and mouth corners.
ANCHORS = ((176, 193), (336, 193), (256, 270), (192, 344), (320, 344))


def registration(points: list) -> dict | None:
    """Least-squares rotation, scale and translation. Missing and collapsed faces have no transform."""
    def xy(index):
        return complex(*points[index][:2])

    if len(points) < 468:
        return None
    src = [(xy(33) + xy(133)) / 2, (xy(362) + xy(263)) / 2, xy(1), xy(61), xy(291)]
    if any(not math.isfinite(abs(z)) for z in src) or abs(src[1] - src[0]) < 2:
        return None
    dst = [complex(*p) for p in ANCHORS]
    s, d = sum(src) / len(src), sum(dst) / len(dst)
    a = sum((x-s).conjugate() * (y-d) for x, y in zip(src, dst)) / sum(abs(x-s)**2 for x in src)
    if abs(a) < 1e-8:
        return None
    b = d - a*s
    error = math.sqrt(sum(abs(a*x + b-y)**2 for x, y in zip(src, dst)) / len(src))

    def matrix(c, t):
        return [[c.real, -c.imag, t.real], [c.imag, c.real, t.imag]]

    return {"to_512": matrix(a, b), "from_512": matrix(1/a, -b/a), "rmse_px": round(error, 3)}


def alignment(track: dict, chosen: int) -> dict:
    """Attach a reversible edit transform to each frame of the requested track only."""
    if track["chosen_track"] != chosen:
        raise ValueError("Track mismatch. Do not use this composite.")
    rows, missing, turned = [], [], []
    for i, frame in enumerate(track["frames"]):
        if frame["frame"] != i:
            raise ValueError("Nonsequential face track.")
        faces = [f for f in frame["faces"] if f["track"] == chosen]
        face = faces[0] if len(faces) == 1 else None
        fit = registration(face["landmarks"]) if face else None
        if not fit:
            missing.append(i)
        if face and abs(face.get("yaw_deg", 0)) > 45:
            turned.append(i)
        rows.append({"frame": i, "time_s": frame["t"], "registration": fit})
    return {"track": chosen, "size": track["size"], "missing": missing, "large_turns": turned, "frames": rows}


def continuity(match: dict, alternate: dict | None = None) -> dict:
    """Compare only simultaneous samples. Never let a median conceal a missing or drifting face."""
    def read(report):
        samples = {}
        if report["op"] != "video.face_match":
            raise ValueError("Expected video.face_match evidence.")
        for sample in report["stills"]:
            time, value = sample["time_s"], sample["cosine"]
            if not math.isfinite(time) or time < 0 or time in samples:
                raise ValueError("Invalid sample time.")
            if value is not None and (type(value) not in (int, float) or not -1.0001 <= value <= 1.0001):
                raise ValueError("Invalid cosine.")
            samples[time] = value
        return samples

    scores = read(match)
    other = read(alternate) if alternate is not None else None
    if other is not None and scores.keys() != other.keys():
        raise ValueError("Cast checks have different sampling times.")
    valid = {t: v for t, v in scores.items() if v is not None}
    weakest = min(valid, key=valid.get) if valid else None
    center = median(valid.values()) if valid else None
    low = [t for t, v in valid.items() if v < 0.363]
    missing = [t for t, v in scores.items() if v is None]
    conflict = [] if other is None else [t for t, v in valid.items() if other[t] is None or other[t] >= v]
    decision = "hold" if not valid or low or conflict else "review" if missing or center < 0.5 else "consistent"
    return {"status": decision, "sample_count": len(scores), "median": center, "min": valid.get(weakest),
            "min_at_s": weakest, "no_face": len(missing), "missing_at_s": missing, "low_at_s": low,
            "cast_review_at_s": conflict, "scope": "largest visible face per sample, continuity only"}


def _read(api, call, name, step):
    return json.loads(api.take(api.one(call, "out/" + name), step + "/" + name))


def _video(api, call, role):
    return api.role(call, "out/" + role, suffixes=(".mp4", ".webm"))


def _ref(plate, role):
    return as_input(role + Path(plate["path"]).suffix, plate)


def process(api, approved: dict, mode: str, track: int, frames: int, grant=None) -> dict:
    """Run on the approved uploads. Use signed outputs directly, never write a key to the summary. ``grant(op, label,
    **inputs)`` uploads the engine's consent record for one call; the engine refuses a call without it."""
    video, donor = approved["video"], approved["donor"]
    summary = {"mode": mode, "altered": mode != "align", "status": "hold", "notes": []}
    plate = donor
    if mode == "animate":
        ok = [grant("video.portrait_animate", "portrait", source=donor, driving=video)] if grant else []
        portrait = api.run("video.portrait_animate",
                           {"source": donor["name"], "driving": video["name"], "motion": "expression",
                            "max_frames": frames, **({"consent": ok[0]["name"]} if ok else {})}, "portrait",
                           inputs=[donor, video, *ok])
        check = _read(api, portrait, "metrics.json", "portrait")
        required = {"identity_cosine", "expression_error", "outside_face_unchanged", "flicker_levels"}
        passed = {c["id"] for c in check["checks"] if c["kind"] == "blocker" and c["status"] == "pass"}
        if check["verdict"] != "pass" or not required.issubset(passed):
            summary["notes"].append("Portrait quality gate failed. Review portrait/metrics.json.")
            return summary
        if any(c["status"] != "pass" for c in check["checks"]):
            summary["notes"].append("Check the timing of the animated expression.")
        plate = _ref(_video(api, portrait, "animated"), "animated")
    subject = video
    if mode != "align":
        params = {"video": video["name"], "donor": plate["name"], "track": track, "max_frames": frames}
        inputs = [video, plate]
        if "occlusion" in approved:
            params["occlusion"] = approved["occlusion"]["name"]
            inputs.append(approved["occlusion"])
        if grant:
            ok = grant("video.face_replace", "swap", video=video, donor=plate)
            params["consent"] = ok["name"]
            inputs.append(ok)
        swap = api.run("video.face_replace", params, "swap", inputs=inputs)
        report = _read(api, swap, "report.json", "swap")
        if (report["op"] != "video.face_replace" or report["mode"] != "full" or report["track"] != track
                or report["outside_matte_max_abs_diff"] != 0 or report["matte_pixels_touched"] <= 0):
            summary["notes"].append("Check the target, matte and pixels outside it.")
            return summary
        aligned = alignment(_read(api, swap, "track.json", "swap"), track)
        api.r.save("swap/alignment.json", json.dumps(aligned, allow_nan=False).encode())
        tracking, plate_info, n = report["tracking"], report["donor"], report["frames"]
        if (n <= 0 or len(aligned["frames"]) != n or report["replaced_frames"] != n or aligned["missing"]
                or tracking["created_after_start"] or tracking["order_swaps"] or tracking["max_faces_in_frame"] != 1
                or plate_info["frames_with_face"] != plate_info["frames"]):
            summary["notes"].append("Ambiguous or incomplete track. Isolate one performer and a clear donor.")
            return summary
        if mode == "animate" and plate_info["frames"] != n:
            summary["notes"].append("The animated donor and target have different frame counts.")
            return summary
        if aligned["large_turns"] or (1 < plate_info["frames"] < n):
            summary["notes"].append("Inspect large head turns and any looped donor frames.")
        for role in ("matte", "replacement", "composite"):
            output = _video(api, swap, role)
            api.take(output, "swap/" + Path(output["path"]).name)
        _read(api, swap, "matte.json", "swap")
        subject = _ref(_video(api, swap, "composite"), "composite")
        summary.update(frames=n, track=track, composite_sha256=subject["sha256"])
    reports = []
    for role in ("donor", "alternate"):
        if role in approved:
            anchor = approved[role]
            record = api.run("video.face_match",
                             {"subject": subject["name"], "reference": anchor["name"],
                              "every_s": 0.2, "max_stills": 240}, "match-" + role, inputs=[subject, anchor])
            reports.append(_read(api, record, "report.json", "match-" + role))
    score = continuity(*reports)
    if score["sample_count"] == 240:
        summary["notes"].append("Reached the sampling cap. Check any remaining frames separately.")
    summary["continuity"] = score
    if score["status"] != "hold":
        summary["status"] = "review" if summary["notes"] else score["status"]
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    p.add_argument("--mode", choices=MODES, default="swap")
    p.add_argument("--video", required=True, type=Path)
    p.add_argument("--donor", required=True, type=Path)
    p.add_argument("--alternate", type=Path, help="Optional cleared second cast reference")
    p.add_argument("--occlusion", type=Path)
    p.add_argument("--track", type=int, default=1, choices=(1,), help="One continuous single-face crop")
    p.add_argument("--max-frames", type=int, default=120)
    p.add_argument("--consent", type=Path)
    p.add_argument("--execute", action="store_true", help="Enable calls after reviewing the signed-off rights record")
    p.add_argument("--url", default="http://127.0.0.1:8080")
    p.add_argument("--key-env", default="RENDER_KEY")
    p.add_argument("--out", type=Path, default=Path("out/face-review"))
    a = p.parse_args(argv)
    if not 1 <= a.max_frames <= 300:
        p.error("Use max-frames 1 to 300.")
    if a.mode == "align" and (a.occlusion or a.max_frames != 120):
        p.error("Alignment uses the supplied subject directly. Supply a single-face crop.")
    if a.video.suffix.lower() not in (MOVIE + STILL if a.mode == "align" else MOVIE):
        p.error("Supply a video shot, or a still for alignment.")
    if a.donor.suffix.lower() not in (STILL if a.mode == "animate" else STILL + MOVIE):
        p.error("Use a still donor in animate mode, otherwise a donor still or clip.")
    names = ("video", "donor", "alternate", "occlusion")
    files = {name: getattr(a, name) for name in names if getattr(a, name)}
    if any(path.suffix.lower() not in MOVIE + STILL for path in files.values()):
        p.error("Unsupported media extension.")
    scope = {"workflow": "face_swap", "mode": a.mode, "track": a.track, "max_frames": a.max_frames}
    if not a.execute:
        print(json.dumps(consent_template(files, ROLES, a.project, scope=scope), indent=2))
        return 0
    hashes = check_consent(a.consent, files, ROLES, a.project, scope=scope)
    api = make_client(a.url, a.key_env, a.out, "face-swap")
    api.require(MODES[a.mode])
    summary = process(api, upload_checked(api, files, hashes), a.mode, a.track, a.max_frames,
                      grant=lambda op, label, **slots: engine_record(api, a.consent, a.project, op, label, **slots))
    api.r.save("review.json", json.dumps(summary, indent=2, allow_nan=False).encode())
    print(summary["status"])
    return 0 if summary["status"] == "consistent" else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        # Client exceptions sometimes include signed links. Surface the phase only.
        print(f"Face workflow stopped ({type(exc).__name__}). Check consent, inputs and local receipts.", file=sys.stderr)
        sys.exit(1)
