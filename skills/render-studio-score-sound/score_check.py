"""Score checks M01-M08 for one cue, read from its MIDI file, written as a studio.report.v1 envelope in out/report.json.

Standard library only (its own Standard MIDI File reader), so it runs as
`sandbox.run {runtime: python, entry: score_check.py, argv: [<cue>_plan.json]}` on any host. A model cannot hear the
cue or reliably count its bars, so everything it claims about the score is checked here, from the notes themselves.
With `beats` in the plan (beat_this output on the rendered stem) it also checks tempo and on-beat hits (M07, M08).
Every threshold is in THRESHOLDS, copied with its sha256 into the report: starting values, to calibrate.
"""

from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

THRESHOLDS = {
    "diatonic_share": 0.85,     # M02: share of note-time on the declared key's scale
    "hit_frames": {"hard": 1, "soft": 2},   # M04: an onset within this many frames of each hit point
    "beat_period": 0.02,        # M07: median detected beat period within 2% of the score's
    "beat_hit_s": {"hard": 0.040, "soft": 0.080},   # M08: a detected beat this close to each on-beat hit
    "velocity_sd_min": 6.0,     # MW01: below this, the dynamics are flat
    "melody_span_min": 12,      # MW02: melody range in semitones
    "tension_r_min": 0.7,       # MW03: per-bar tension proxy against the planned curve
}
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
MODES = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10), "dorian": (0, 2, 3, 5, 7, 9, 10),
         "mixolydian": (0, 2, 4, 5, 7, 9, 10), "harmonic_minor": (0, 2, 3, 5, 7, 8, 11)}


def varlen(data: bytes, i: int) -> tuple[int, int]:
    value = 0
    while True:
        byte = data[i]
        i += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, i


def read_smf(path: Path) -> dict:
    """Notes in ticks and seconds, programs per channel, tempo map and time signature (formats 0 and 1)."""
    data = path.read_bytes()
    if data[:4] != b"MThd":
        raise ValueError("not a Standard MIDI File")
    fmt, ntracks, division = (int.from_bytes(data[8 + 2 * k:10 + 2 * k], "big") for k in range(3))
    if division & 0x8000:
        raise ValueError("SMPTE time division is not supported; write ticks per beat")
    pos, events = 14, []
    for _ in range(ntracks):
        if data[pos:pos + 4] != b"MTrk":
            raise ValueError("bad track header")
        end = pos + 8 + int.from_bytes(data[pos + 4:pos + 8], "big")
        i, tick, status = pos + 8, 0, 0
        while i < end:
            delta, i = varlen(data, i)
            tick += delta
            if data[i] & 0x80:
                status = data[i]
                i += 1
            if status == 0xFF:
                kind = data[i]
                length, i = varlen(data, i + 1)
                events.append((tick, "meta", kind, data[i:i + length]))
                i += length
            elif status in (0xF0, 0xF7):
                length, i = varlen(data, i)
                i += length
            else:
                high, chan = status & 0xF0, status & 0x0F
                size = 1 if high in (0xC0, 0xD0) else 2
                args = data[i:i + size]
                i += size
                events.append((tick, high, chan, args))
        pos = end
    events.sort(key=lambda e: e[0])
    tempos, signature, programs, open_notes, notes = [(0, 500000)], (4, 4), {}, {}, []
    for tick, kind, chan, args in events:
        if kind == "meta" and chan == 0x51:
            tempos.append((tick, int.from_bytes(args, "big")))
        elif kind == "meta" and chan == 0x58 and tick == 0:
            signature = (args[0], 2 ** args[1])
        elif kind == 0xC0:
            programs.setdefault(chan, (tick, args[0]))
        elif kind == 0x90 and args[1] > 0:
            open_notes.setdefault((chan, args[0]), []).append((tick, args[1]))
        elif kind in (0x80, 0x90) and open_notes.get((chan, args[0])):
            on, vel = open_notes[(chan, args[0])].pop(0)
            notes.append({"channel": chan, "pitch": args[0], "velocity": vel, "on": on, "off": tick})
    tempos = sorted(dict(tempos).items())

    def seconds(t: int) -> float:
        s, last_tick, last_tempo = 0.0, 0, tempos[0][1]
        for at, tempo in tempos:
            if at >= t:
                break
            s += (at - last_tick) * last_tempo / 1e6 / division
            last_tick, last_tempo = at, tempo
        return s + (t - last_tick) * last_tempo / 1e6 / division

    for n in notes:
        n["t0"], n["t1"] = seconds(n["on"]), seconds(n["off"])
    return {"format": fmt, "tpb": division, "tempos": tempos, "signature": signature, "programs": programs,
            "notes": sorted(notes, key=lambda n: (n["on"], -n["pitch"]))}


def check(cid: str, ok: bool | None, value, limit, where=None, kind="blocker", reason=None) -> dict:
    row = {"id": cid, "kind": kind, "status": "not_applicable" if ok is None else ("pass" if ok else "fail"),
           "value": value, "limit": limit, "where": where or [], "tool": "score_check.py"}
    if reason:
        row["reason"] = reason
    return row


def motif_count(pitches: list[int], motif: list[int], invert: bool) -> int:
    steps = [b - a for a, b in zip(pitches, pitches[1:])]
    shapes = [motif] + ([[-m for m in motif]] if invert else [])
    return sum(steps[k:k + len(motif)] == shape for shape in shapes for k in range(len(steps) - len(motif) + 1))


def beat_times(path: Path) -> list[float]:
    """beat_this's .beats text (time, beat number per line) or a JSON list of seconds."""
    text = path.read_text()
    if text.lstrip().startswith("["):
        return [float(t) for t in json.loads(text)]
    return [float(line.split()[0]) for line in text.splitlines() if line.strip()]


def run(plan: dict, base: Path) -> dict:
    fps = float(plan["fps"])
    length_s = (plan["out_frame"] - plan["in_frame"]) / fps
    checks = []
    try:
        smf = read_smf(base / plan["midi"])
    except (ValueError, IndexError, OSError) as exc:
        checks.append(check("M01", False, f"unreadable: {exc}", "a valid SMF"))
        return envelope(plan, base, checks)
    notes = [n for n in smf["notes"] if n["channel"] != 9]
    parts = {p["channel"]: p for p in plan["parts"]}

    # M01 parses, has notes on declared channels only, bar count as planned, nothing past the cue's out point.
    num, den = smf["signature"]
    bar_ticks = num * smf["tpb"] * 4 / den
    bars = math.ceil(max(n["off"] for n in smf["notes"]) / bar_ticks) if smf["notes"] else 0
    stray = sorted({n["channel"] for n in smf["notes"]} - set(parts))
    late = [n["t1"] for n in smf["notes"] if n["t1"] > length_s + 1 / fps]
    checks.append(check("M01", bool(notes) and not stray and bars == plan["bars"] and not late,
                        {"bars": bars, "undeclared_channels": stray, "notes_past_out": len(late)},
                        {"bars": plan["bars"], "length_s": round(length_s, 3)}))

    # M02 key: share of note-time on the declared scale.
    scale = {(NOTE[plan["key"]["tonic"]] + d) % 12 for d in MODES[plan["key"]["mode"]]}
    total = sum(n["t1"] - n["t0"] for n in notes) or 1.0
    share = sum(n["t1"] - n["t0"] for n in notes if n["pitch"] % 12 in scale) / total
    checks.append(check("M02", share >= THRESHOLDS["diatonic_share"], round(share, 3), THRESHOLDS["diatonic_share"]))

    # M03 each part has its program set before its first note, and stays in its range.
    problems = []
    for chan, part in parts.items():
        mine = [n for n in smf["notes"] if n["channel"] == chan]
        prog = smf["programs"].get(chan)
        if chan != 9 and (prog is None or prog[1] != part["program"] or (mine and prog[0] > mine[0]["on"])):
            problems.append({"channel": chan, "program": prog[1] if prog else None, "want": part["program"]})
        problems += [{"channel": chan, "t0": round(n["t0"], 3), "pitch": n["pitch"]} for n in mine
                     if not part["low"] <= n["pitch"] <= part["high"]]
    checks.append(check("M03", not problems, problems[:20], "programs set at the start; notes in range"))

    # M04 an onset lands on every hit point.
    onsets = sorted({round(n["t0"], 4) for n in smf["notes"]})
    misses = []
    for hit in plan.get("hit_points", []):
        t = (hit["frame"] - plan["in_frame"]) / fps
        tol = THRESHOLDS["hit_frames"][hit.get("sync", "hard")] / fps
        if not any(abs(o - t) <= tol for o in onsets):
            misses.append({"t0": round(t, 3), "t1": round(t, 3), "cue": hit.get("what", "")})
    checks.append(check("M04", not misses, len(misses), THRESHOLDS["hit_frames"], misses))

    # M05 the motif recurs in the melody (top note of each onset), transposed, and inverted if allowed.
    top = {}
    for n in smf["notes"]:
        if n["channel"] == plan["melody_channel"]:
            top[n["on"]] = max(top.get(n["on"], 0), n["pitch"])
    melody = [top[k] for k in sorted(top)]
    motif = plan["motif"]
    count = motif_count(melody, motif["intervals"], "invert" in motif.get("allow", []))
    checks.append(check("M05", count >= motif["min_count"], count, motif["min_count"]))

    # M06 no more simultaneous notes than the cue's density limit.
    edges = sorted([(n["on"], 1) for n in notes] + [(n["off"], -1) for n in notes], key=lambda e: (e[0], e[1]))
    level = peak = 0
    for _, step in edges:
        level += step
        peak = max(peak, level)
    checks.append(check("M06", peak <= plan["max_polyphony"], peak, plan["max_polyphony"]))

    # M07, M08 on the rendered stem, from beat_this.
    if plan.get("beats"):
        beats = beat_times(base / plan["beats"])
        unit = plan.get("beat_unit_quarters", 4 / den)
        tempo = statistics.median(t for _, t in smf["tempos"]) / 1e6 * unit
        period = statistics.median(b - a for a, b in zip(beats, beats[1:])) if len(beats) > 2 else 0.0
        err = abs(period - tempo) / tempo
        checks.append(check("M07", err <= THRESHOLDS["beat_period"], round(err, 4), THRESHOLDS["beat_period"]))
        far = []
        for hit in (h for h in plan.get("hit_points", []) if h.get("on_beat")):
            t = (hit["frame"] - plan["in_frame"]) / fps
            if not any(abs(b - t) <= THRESHOLDS["beat_hit_s"][hit.get("sync", "hard")] for b in beats):
                far.append({"t0": round(t, 3), "t1": round(t, 3), "cue": hit.get("what", "")})
        checks.append(check("M08", not far, len(far), THRESHOLDS["beat_hit_s"], far))
    else:
        why = "no beats: render the stem and run beat_this first"
        checks.append(check("M07", None, None, None, reason=why))
        checks.append(check("M08", None, None, None, reason=why))

    # Warnings: flat dynamics, one register, tension shape.
    vels = [n["velocity"] for n in notes]
    sd = statistics.pstdev(vels) if len(vels) > 1 else 0.0
    checks.append(check("MW01", sd >= THRESHOLDS["velocity_sd_min"], round(sd, 2), THRESHOLDS["velocity_sd_min"],
                        kind="warning"))
    span = max(melody) - min(melody) if melody else 0
    checks.append(check("MW02", span >= THRESHOLDS["melody_span_min"], span, THRESHOLDS["melody_span_min"],
                        kind="warning"))
    if plan.get("tension"):
        curve = []
        for b in range(len(plan["tension"])):
            inbar = [n for n in notes if b * bar_ticks <= n["on"] < (b + 1) * bar_ticks]
            curve.append(len(inbar) + sum(n["velocity"] for n in inbar) / 127 + sum(n["pitch"] for n in inbar) / 1270)
        r = statistics.correlation(curve, plan["tension"]) if len(set(curve)) > 1 else 0.0
        checks.append(check("MW03", r >= THRESHOLDS["tension_r_min"], round(r, 3), THRESHOLDS["tension_r_min"],
                            kind="warning"))
    return envelope(plan, base, checks)


def envelope(plan: dict, base: Path, checks: list[dict]) -> dict:
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    thresholds = json.dumps(THRESHOLDS, sort_keys=True, separators=(",", ":"))
    inputs = {k: hashlib.sha256((base / plan[k]).read_bytes()).hexdigest() for k in ("midi", "beats")
              if plan.get(k) and (base / plan[k]).is_file()}
    return {"schema": "studio.report.v1", "kind": "score", "cue": plan.get("cue"), "inputs": inputs,
            "code_digest": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "thresholds": THRESHOLDS,
            "thresholds_sha256": hashlib.sha256(thresholds.encode()).hexdigest(), "checks": checks,
            "blockers_failed": failed,
            "warnings_raised": [{"id": c["id"]} for c in checks if c["kind"] == "warning" and c["status"] == "fail"],
            "verdict": "fail" if failed else "pass"}


def main(argv: list[str]) -> int:
    plan_path = Path(argv[0])
    report = run(json.loads(plan_path.read_text()), plan_path.parent)
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1))
    print(report["verdict"], report["blockers_failed"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
