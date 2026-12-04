"""Measure voice takes against their line and direction, for an agent that cannot hear them.

Run it with ``sandbox.run {runtime: "python", entry: "take_check.py", argv: ["take_spec.json"]}``, the takes, their
``audio.transcribe`` transcripts, the spec and this script as inputs. It needs only the standard library and numpy,
so it runs on every engine. It writes ``out/report.json``, a ``studio.report.v1`` envelope: one check row per take
and check (V01 to V09, ``where`` naming the take as ``cue``), plus the extra keys ``takes`` (per-take numbers) and
``ballot`` (the best three passing takes). Pauses are measured twice: the gap between whisper.cpp word times, which
often swallows silence, and the longest run of 10 ms RMS frames under ``voiced_dbfs`` between the middles of the
two words. V05 and V06 decide on the quiet run.
Thresholds are starting values: calibrate them on the first 20 approved takes and pass them in ``thresholds``.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import struct
import sys
from pathlib import Path

import numpy as np

THRESHOLDS = {
    "long_line_words": 10,        # lines this long are scored by WER; shorter lines need an exact match
    "wer_max": 0.05,
    "tail_min_s": 0.05,           # the last word must end this long before the file ends (not truncated)
    "clip_level": 0.9999,
    "clip_run": 3,
    "gap_max_s": 0.3,             # an undirected gap inside a line
    "pause_tol_s": 0.15,          # a directed pause is met within this many seconds of the asked length
    "rate_tol_frac": 0.20,
    "contour_st": 1.0,            # semitones of rise or fall across the last word
    "band_st": 2.0,               # F0 median within this many semitones of the frozen voice's reference
    "f0_min_hz": 60.0,
    "f0_max_hz": 600.0,
    "yin_threshold": 0.15,
    "voiced_dbfs": -50.0,
}


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    """PCM 16/24/32-bit or float 32/64-bit WAV to a mono float array in [-1, 1] and its sample rate."""
    data = path.read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError(f"{path}: not a RIFF WAVE file")
    pos, fmt, raw = 12, None, None
    while pos + 8 <= len(data):
        cid, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = data[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            fmt = body
        elif cid == b"data":
            raw = body
        pos += 8 + size + (size & 1)
    if fmt is None or raw is None:
        raise ValueError(f"{path}: missing fmt or data chunk")
    tag, channels, rate = struct.unpack("<HHI", fmt[:8])
    bits = struct.unpack("<H", fmt[14:16])[0]
    if tag == 0xFFFE:
        tag = struct.unpack("<H", fmt[24:26])[0]
    if tag == 3:
        x = np.frombuffer(raw, dtype="<f4" if bits == 32 else "<f8").astype(np.float64)
    elif tag == 1 and bits == 16:
        x = np.frombuffer(raw, dtype="<i2") / 32768.0
    elif tag == 1 and bits == 24:
        b = np.frombuffer(raw[:len(raw) - len(raw) % 3], dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = np.where(v >= 1 << 23, v - (1 << 24), v) / float(1 << 23)
    elif tag == 1 and bits == 32:
        x = np.frombuffer(raw, dtype="<i4") / 2147483648.0
    else:
        raise ValueError(f"{path}: unsupported WAV format tag {tag}, {bits} bits")
    x = x[:len(x) - len(x) % channels].reshape(-1, channels)
    return x.mean(axis=1), rate


def words_of(text: str) -> list[str]:
    """Lower case, punctuation dropped (apostrophes kept), split on spaces: the normalised form both sides share."""
    return re.sub(r"[^a-z0-9' ]+", " ", text.lower().replace("-", " ")).split()


def wer(ref: list[str], hyp: list[str]) -> float:
    """Word error rate: (substitutions + deletions + insertions) / words in the reference."""
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1] / max(1, len(ref))


def longest_clip_run(x: np.ndarray, level: float) -> int:
    hot = np.abs(x) >= level
    if not hot.any():
        return 0
    edges = np.diff(np.concatenate(([0], hot.astype(np.int8), [0])))
    return int((np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)).max())


def yin_track(x: np.ndarray, rate: int, t: dict) -> list[tuple[float, float]]:
    """(time_s, f0_hz) for voiced 10 ms frames: YIN's cumulative mean normalised difference, first dip under the
    threshold, parabolic refinement. Frames quieter than ``voiced_dbfs`` are left out."""
    tau_min, tau_max = int(rate / t["f0_max_hz"]), int(rate / t["f0_min_hz"])
    width, hop, out = int(rate * 0.033), int(rate * 0.01), []
    for start in range(0, len(x) - width - tau_max, hop):
        frame = x[start:start + width + tau_max]
        a = frame[:width]
        if 20 * math.log10(float(np.sqrt(np.mean(a * a))) + 1e-12) < t["voiced_dbfs"]:
            continue
        r = np.correlate(frame, a, mode="valid")
        sq = np.concatenate(([0.0], np.cumsum(frame * frame)))
        e = sq[width:width + tau_max + 1] - sq[:tau_max + 1]
        d = e[0] + e - 2 * r
        cm = np.ones_like(d)
        cs = np.cumsum(d[1:])
        cm[1:] = d[1:] * np.arange(1, len(d)) / np.where(cs > 0, cs, 1e-12)
        below = np.flatnonzero(cm[tau_min:] < t["yin_threshold"])
        if not len(below):
            continue
        tau = tau_min + int(below[0])
        while tau + 1 < len(cm) and cm[tau + 1] < cm[tau]:
            tau += 1
        if 0 < tau < len(cm) - 1:
            den = cm[tau - 1] - 2 * cm[tau] + cm[tau + 1]
            tau = tau + (0.5 * (cm[tau - 1] - cm[tau + 1]) / den if den else 0.0)
        out.append(((start + width / 2) / rate, rate / tau))
    return out


def semitones(f: float, ref: float) -> float:
    return 12 * math.log2(f / ref)


def canonical_digest(doc) -> str:
    """sha256 of the canonical JSON (sorted keys, no spaces, UTF-8), as the studio kit's ``digest``."""
    return hashlib.sha256(json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def envelope(kind: str, inputs: dict, thresholds: dict, checks: list, **extra) -> dict:
    """A ``studio.report.v1`` report; ``blockers_failed`` and ``verdict`` come from the checks only."""
    me = Path(__file__)
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    raised = [{"id": c["id"], **({"cue": c["where"][0]["cue"]} if c["where"] else {})}
              for c in checks if c["kind"] == "warning" and c["status"] == "fail"]
    return {"schema": "studio.report.v1", "kind": kind, "inputs": inputs,
            "code_digest": canonical_digest(sorted([[me.name, hashlib.sha256(me.read_bytes()).hexdigest()]])),
            "thresholds": thresholds, "thresholds_sha256": canonical_digest(thresholds), "checks": checks,
            "blockers_failed": failed, "warnings_raised": raised, "verdict": "fail" if failed else "pass", **extra}


def rms_db(x: np.ndarray, rate: int) -> np.ndarray:
    """dBFS of consecutive 10 ms frames."""
    hop = max(1, int(rate * 0.01))
    n = len(x) // hop
    fr = x[:n * hop].reshape(n, hop)
    return 20 * np.log10(np.sqrt((fr * fr).mean(axis=1)) + 1e-12)


def quiet_gap(db: np.ndarray, a_mid: float, b_mid: float, t: dict) -> tuple[float, float]:
    """(length_s, start_s) of the longest run of 10 ms frames under ``voiced_dbfs`` between the middle of one word
    and the middle of the next. Token times can swallow more than 0.1 s of a pause, so the search spans half of
    each neighbouring word rather than a fixed margin round the token gap."""
    lo = max(0, int(a_mid / 0.01))
    hi = min(len(db), int(math.ceil(b_mid / 0.01)))
    if hi <= lo:
        return 0.0, round(a_mid, 3)
    quiet = db[lo:hi] < t["voiced_dbfs"]
    if not quiet.any():
        return 0.0, round(a_mid, 3)
    edges = np.diff(np.concatenate(([0], quiet.astype(np.int8), [0])))
    starts, ends = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    k = int(np.argmax(ends - starts))
    return round(float(ends[k] - starts[k]) * 0.01, 3), round((lo + int(starts[k])) * 0.01, 3)


def measure_take(take: dict, line: dict, direction: dict, reference: dict, root: Path, t: dict) -> dict:
    """One take's check rows (each ``where`` names the take as ``cue``) and its summary numbers."""
    x, rate = read_wav(root / take["wav"])
    duration = len(x) / rate
    doc = json.loads((root / take["transcript"]).read_text())
    words = [w for w in doc.get("words", []) if words_of(str(w.get("word", "")))]
    ref, hyp = words_of(line["text"]), words_of(" ".join(str(w["word"]) for w in words))
    checks: list[dict] = []
    span_at = ([float(words[0]["start"]), float(words[-1]["end"])] if words else [0.0, duration])
    whole = [{"t0": round(span_at[0], 3), "t1": round(span_at[1], 3), "cue": take["id"]}]

    def check(cid: str, kind: str, ok: bool | None, value, limit, reason: str | None = None,
              where: list | None = None, tool: str = "take_check.py") -> None:
        status = "not_applicable" if ok is None else ("pass" if ok else "fail")
        checks.append({"id": cid, "kind": kind, "status": status, "value": value, "limit": limit,
                       "where": where or whole, "tool": tool, **({"reason": reason} if reason else {})})

    asr = "audio.transcribe (whisper.cpp)"
    if len(ref) >= t["long_line_words"]:
        score = wer(ref, hyp)
        check("V01", "blocker", score <= t["wer_max"], round(score, 4), t["wer_max"], tool=asr)
    else:
        check("V01", "blocker", hyp == ref, " ".join(hyp), " ".join(ref), tool=asr)
    if not words:
        check("V02", "blocker", False, "no words", "speech present", tool=asr)
        return {"checks": checks, "summary": {"id": take["id"], "duration_s": round(duration, 3), "verdict": "fail"}}
    tail = duration - float(words[-1]["end"])
    check("V02", "blocker", tail >= t["tail_min_s"], round(tail, 3), t["tail_min_s"], tool=asr)
    run = longest_clip_run(x, t["clip_level"])
    check("V03", "blocker", run < t["clip_run"], run, t["clip_run"] - 1)
    span = span_at[1] - span_at[0]
    window = direction.get("window_s")
    check("V04", "blocker", None if window is None else span <= window, round(span, 3), window,
          None if window is not None else "no window in the direction")
    asked = {p["after"].lower(): float(p["s"]) for p in direction.get("pauses", [])}
    db = rms_db(x, rate)
    gaps = []
    for a, b in zip(words, words[1:]):
        a_end, b_start = float(a["end"]), float(b["start"])
        quiet, at = quiet_gap(db, (float(a["start"]) + a_end) / 2, (b_start + float(b["end"])) / 2, t)
        gaps.append({"after": words_of(str(a["word"]))[-1], "token_gap_s": round(b_start - a_end, 3),
                     "energy_gap_s": quiet, "t0": at, "t1": round(at + quiet, 3)})
    stray = [g for g in gaps if g["energy_gap_s"] > t["gap_max_s"] and g["after"] not in asked]
    check("V05", "blocker", not stray, stray, t["gap_max_s"],
          where=[{"t0": g["t0"], "t1": g["t1"], "cue": take["id"]} for g in stray] or None)
    misses = []
    for after, want in asked.items():
        got = [g for g in gaps if g["after"] == after]
        if not got or abs(got[0]["energy_gap_s"] - want) > t["pause_tol_s"]:
            misses.append({"after": after, "asked_s": want, "energy_gap_s": got[0]["energy_gap_s"] if got else None,
                           "token_gap_s": got[0]["token_gap_s"] if got else None})
    check("V06", "warning", None if not asked else not misses, misses or [g for g in gaps if g["after"] in asked],
          t["pause_tol_s"], None if asked else "no directed pauses")
    rate_wps = len(hyp) / span if span > 0 else 0.0
    pace = direction.get("pace_wps")
    check("V07", "warning", None if pace is None else abs(rate_wps - pace) <= t["rate_tol_frac"] * pace,
          round(rate_wps, 2), pace, None if pace is not None else "no pace in the direction")
    track = yin_track(x, rate, t)
    f0 = [f for _, f in track]
    median = float(np.median(f0)) if f0 else None
    last_w = [float(words[-1]["start"]), float(words[-1]["end"])]
    last = [(s, f) for s, f in track if last_w[0] <= s <= last_w[1]]
    contour = direction.get("contour")
    at_last = [{"t0": round(last_w[0], 3), "t1": round(last_w[1], 3), "cue": take["id"]}]
    if contour and len(last) >= 4 and median:
        ts, st = np.array([s for s, _ in last]), np.array([semitones(f, median) for _, f in last])
        change = float(np.polyfit(ts, st, 1)[0] * (ts[-1] - ts[0]))
        want = {"rise": change >= t["contour_st"], "fall": change <= -t["contour_st"],
                "flat": abs(change) < t["contour_st"]}[contour]
        check("V08", "warning", want, round(change, 2), contour, where=at_last)
    else:
        check("V08", "warning", None, None, contour,
              "no contour asked" if not contour else "fewer than 4 voiced frames in the last word", where=at_last)
    band = reference.get("f0_median_hz")
    if band and median:
        off = semitones(median, band)
        check("V09", "warning", abs(off) <= t["band_st"], round(off, 2), t["band_st"])
    else:
        check("V09", "warning", None, None, t["band_st"], "no reference F0 or no voiced frames")
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    return {"checks": checks, "summary": {
        "id": take["id"], "duration_s": round(duration, 3), "rate_hz": rate, "speech_s": round(span, 3),
        "speech_t0": round(span_at[0], 3), "speech_t1": round(span_at[1], 3), "wps": round(rate_wps, 2),
        "f0_median_hz": round(median, 1) if median else None, "gaps": gaps,
        "warnings_failed": sum(c["kind"] == "warning" and c["status"] == "fail" for c in checks),
        "blockers_failed": failed, "verdict": "fail" if failed else "pass"}}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print("usage: take_check.py take_spec.json   (writes out/report.json, a studio.report.v1 envelope)")
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    spec_path = Path(argv[0])
    root, spec = spec_path.parent, json.loads(spec_path.read_text())
    t = {**THRESHOLDS, **spec.get("thresholds", {})}
    measured = [measure_take(k, spec["line"], spec.get("direction", {}), spec.get("reference", {}), root, t)
                for k in spec["takes"]]
    checks = [row for m in measured for row in m["checks"]]
    takes = [m["summary"] for m in measured]
    pace = spec.get("direction", {}).get("pace_wps")
    ranked = sorted((r for r in takes if "wps" in r and r["verdict"] == "pass"),
                    key=lambda r: (r["warnings_failed"], abs(r["wps"] - (pace or r["wps"]))))
    rates = [r["wps"] for r in takes if r.get("wps")]
    spread = (max(rates) - min(rates)) / float(np.median(rates)) if len(rates) > 1 else 0.0
    sha = lambda p: hashlib.sha256((root / p).read_bytes()).hexdigest()
    inputs = {p: sha(p) for k in spec["takes"] for p in (k["wav"], k["transcript"])}
    inputs[spec_path.name] = hashlib.sha256(spec_path.read_bytes()).hexdigest()
    report = envelope("voice.takes", inputs, t, checks, line=spec["line"]["id"], takes=takes,
                      rate_spread=round(spread, 3), rate_spread_flag=spread > 0.25,
                      ballot=[r["id"] for r in ranked][:3])
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({"line": report["line"], "ballot": report["ballot"],
                      "failed": {r["id"]: r.get("blockers_failed") for r in takes if r["verdict"] == "fail"}}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
