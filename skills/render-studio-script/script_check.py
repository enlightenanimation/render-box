"""Deterministic checks for the script stage (render-studio-script).

Run it in sandbox.run (runtime python) with the script, its sidecar and the bible as inputs:
    script_check.py spec.json
spec.json: {"script": "script/script.fountain" | "script/script.av.md", "sidecar": "script/script.json",
            "characters"?: ["characters/<id>.json", ...], "props"?: "props.json",
            "table_read"?: {"<line id>": "script/table_read/<line id>.wav", ...}}
It writes out/report.json in the studio.report.v1 envelope (kind "script"). Standard library only, Python 3.11.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

DEFAULTS = {"words_per_second": 2.5, "spoken_share_max": 0.30, "hook_deadline_s": 3.0, "runtime_tolerance": 0.02,
            "table_read_tolerance": 0.10, "min_value_change": 0.3, "max_title_s": 8.0, "ending_window": 0.10,
            "rehook_max_gap_s": 90.0}
REQUIRED = ("runtime_s", "beats", "lines")
BEAT_FIELDS = ("id", "t0", "t1", "value_before", "value_after")
LINE_FIELDS = ("id", "beat", "speaker", "text")
EXPLAINER_PARTS = ["question", "wrong_model", "test", "right_model", "example", "consequence"]
TIMECODE = re.compile(r"^(\d+):([0-5]\d):([0-5]\d(?:\.\d+)?)$")
SPOKEN_AV = ("NARR", "SOT", "VO", "DLG")
CARRIERS = {"composition", "performance", "prop", "light", "sound", "cut"}
TEXT_CARRIER = re.compile(r"\b(on-?screen text|text on screen|text overlay|captions?|title card|lower thirds?|bullet "
                          r"points?|slide ?deck|slideshow|title slide|infographic|pop-?up|kinetic type|subtitles?|"
                          r"graphic reads|we read|split screen|text appears|words appear)\b|\b(super|superimposed|"
                          r"chyron|graphic|text|title)\s*:", re.I)
HEADING = re.compile(r"^(INT|EXT|EST|INT\./EXT|INT/EXT|I/E)[. ]", re.I)


def canonical(doc: object) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def words(text: str) -> list[str]:
    """Spoken words: letters, digits and apostrophes, so 'tomorrow?' is one word."""
    return re.findall(r"[A-Za-z0-9']+", text)


def norm(text: str) -> str:
    return " ".join(w.lower() for w in words(text))


def strip_markup(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"\[\[.*?\]\]", "", text, flags=re.S)


def parse_fountain(text: str) -> dict:
    """The Fountain subset this skill writes: title page, headings, action, cues, parentheticals, dialogue, notes."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip())
    if blocks and re.match(r"^[A-Za-z][A-Za-z ]*:", blocks[0]):
        blocks = blocks[1:]                                   # title page
    out: dict = {"headings": [], "action": [], "dialogue": []}
    for block in blocks:
        lines = [ln.rstrip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        first = strip_markup(lines[0]).strip()
        if lines[0].startswith(("#", "=")) or not first and len(lines) == 1:
            continue
        if HEADING.match(first) or (first.startswith(".") and not first.startswith("..")):
            out["headings"].append(first)
            lines = lines[1:]
            if not lines:
                continue
            first = strip_markup(lines[0]).strip()
        cue = re.sub(r"\s*\((V\.O\.|O\.S\.|O\.C\.|CONT'D)\)\s*$", "", first.lstrip("@")).strip()
        is_cue = len(lines) > 1 and (first.startswith("@") or (first.upper() == first and re.search("[A-Z]", first)
                                     and not first.endswith("TO:")))
        if is_cue:
            spoken = " ".join(strip_markup(ln).strip() for ln in lines[1:] if not ln.strip().startswith("("))
            out["dialogue"].append({"speaker": cue, "text": spoken.strip()})
        else:
            out["action"].extend(strip_markup(ln).strip() for ln in lines)
    return out


def parse_av(text: str) -> dict:
    """A two-column A/V table: | id | time | picture | audio |, audio entries 'LABEL (SPEAKER): text' split by <br>."""
    out: dict = {"headings": [], "action": [], "dialogue": []}
    header = None
    for raw in text.splitlines():
        if not raw.strip().startswith("|"):
            continue
        cells = [c.strip() for c in raw.strip().strip("|").split("|")]
        if header is None:
            if any(c.lower() == "picture" for c in cells) and any(c.lower() == "audio" for c in cells):
                header = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        row = dict(zip(header, cells))
        out["headings"].append(row.get("id", ""))
        out["action"].append(row.get("picture", ""))
        for entry in re.split(r"<br\s*/?>", row.get("audio", "")):
            m = re.match(r"\s*([A-Z]+)\s*(?:\(([^)]*)\))?\s*:\s*(.*)", entry)
            if m and m.group(1) in SPOKEN_AV:
                speaker = (m.group(2) or "NARRATOR").strip().upper()
                out["dialogue"].append({"speaker": speaker, "text": m.group(3).strip()})
    return out


def wav_seconds(path: Path) -> float | None:
    """Duration from the RIFF header (data bytes over byte rate); any PCM or float WAV."""
    data = path.read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return None
    pos, rate, size = 12, None, None
    while pos + 8 <= len(data):
        tag, length = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        if tag == b"fmt ":
            rate = struct.unpack("<I", data[pos + 16:pos + 20])[0]
        elif tag == b"data":
            size = min(length, len(data) - pos - 8)
        pos += 8 + length + (length & 1)
    return size / rate if rate and size is not None else None


def check(cid: str, ok: bool, value: object, limit: object, where: list | None = None, kind: str = "blocker",
          reason: str | None = None) -> dict:
    row = {"id": cid, "kind": kind, "status": "pass" if ok else "fail", "value": value, "limit": limit,
           "where": where or [], "tool": "script_check.py"}
    if reason:
        row.update(status="not_applicable", reason=reason)
    return row


def seconds(tc: object) -> float | None:
    """HH:MM:SS(.ff) to seconds; None if malformed."""
    m = TIMECODE.match(str(tc))
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else None


def sot_span(line: dict) -> float | None:
    src = line.get("source")
    if not isinstance(src, dict) or not src.get("take"):
        return None
    t_in, t_out = seconds(src.get("in")), seconds(src.get("out"))
    return t_out - t_in if t_in is not None and t_out is not None and t_out > t_in else None


def envelope(spec: dict, inputs: dict, th: dict, checks: list[dict]) -> dict:
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    warned = [{"id": c["id"]} for c in checks if c["kind"] == "warning" and c["status"] != "pass"]
    return {"schema": "studio.report.v1", "kind": "script", "inputs": inputs,
            "code_digest": sha256_bytes(Path(__file__).read_bytes()), "thresholds": th,
            "thresholds_sha256": sha256_bytes(canonical(th)), "checks": checks, "blockers_failed": failed,
            "warnings_raised": warned, "verdict": "fail" if failed else "pass"}


def missing_fields(side: dict) -> list[str]:
    miss = [k for k in REQUIRED if k not in side]
    for i, b in enumerate(side.get("beats") or []):
        miss += [f"beats[{i}].{k}" for k in BEAT_FIELDS if k not in b]
    for i, ln in enumerate(side.get("lines") or []):
        miss += [f"lines[{i}].{k}" for k in LINE_FIELDS if k not in ln]
    return miss


def run(spec: dict, root: Path) -> dict:
    script_path, side_path = root / spec.get("script", ""), root / spec.get("sidecar", "")
    inputs, th = {}, dict(DEFAULTS)
    try:
        side, text = json.loads(side_path.read_text()), script_path.read_text()
        inputs = {spec["script"]: sha256_bytes(script_path.read_bytes()),
                  spec["sidecar"]: sha256_bytes(side_path.read_bytes())}
    except (KeyError, OSError, ValueError) as exc:
        return envelope(spec, inputs, th, [check("script.parse", False, f"unreadable: {exc}", "spec, script and sidecar")])
    miss = missing_fields(side)
    if miss:
        return envelope(spec, inputs, th, [check("script.parse", False, {"missing_fields": miss}, "every required field")])
    parsed = parse_av(text) if side.get("format") == "av" else parse_fountain(text)
    th = dict(DEFAULTS, **{k: side[k] for k in ("words_per_second", "spoken_share_max", "hook_deadline_s",
                                                  "max_line_words", "rehook_max_gap_s") if k in side})
    wps, runtime = float(th["words_per_second"]), float(side["runtime_s"])
    beats, lines = side["beats"], side["lines"]
    span = {b["id"]: b for b in beats}
    checks: list[dict] = []

    want = [(ln["speaker"].upper(), norm(ln["text"])) for ln in lines]
    got = [(d["speaker"].upper(), norm(d["text"])) for d in parsed["dialogue"]]
    bad = next((i for i, (a, b) in enumerate(zip(want, got)) if a != b), None)
    if bad is None and len(want) != len(got):
        bad = min(len(want), len(got))
    checks.append(check("script.parse", bad is None and (parsed["headings"] or side.get("format") == "av"),
                        {"spoken_blocks": len(got), "sidecar_lines": len(want), "first_mismatch": bad}, "equal"))

    cues = sorted({s for s, _ in got})
    if spec.get("characters"):
        names = set()
        for p in spec["characters"]:
            c = json.loads((root / p).read_text())
            names.add(str(c.get("cue") or c.get("name") or c["id"]).upper())
        names.add("NARRATOR")
        missing = [c for c in cues if c not in names]
        checks.append(check("script.cast", not missing, missing, "every cue in the bible"))
    else:
        checks.append(check("script.cast", True, None, None, reason="no_bible"))

    if spec.get("props"):
        raw = json.loads((root / spec["props"]).read_text())
        known = {p["id"] for p in (raw.get("props", []) if isinstance(raw, dict) else raw)}
        used = set(side.get("props_used", [])) | {t["prop"] for t in side.get("text_in_frame", [])}
        checks.append(check("script.props", used <= known, sorted(used - known), "every prop in props.json"))
    else:
        checks.append(check("script.props", True, None, None, reason="no_bible"))

    gaps, t = [], 0.0
    for b in beats:
        if abs(b["t0"] - t) > 1e-6:
            gaps.append({"t0": t, "t1": b["t0"]})
        t = b["t1"]
    total = beats[-1]["t1"] if beats else 0.0
    checks.append(check("script.runtime", not gaps and abs(total - runtime) <= th["runtime_tolerance"] * runtime,
                        {"beats_end_s": total, "gaps": len(gaps)}, f"{runtime} s ±{th['runtime_tolerance']:.0%}", gaps))

    est = {ln["id"]: (sot_span(ln) or len(words(ln["text"])) / wps) + float(ln.get("pause_after_s", 0)) for ln in lines}
    over = []
    for b in beats:
        need = sum(est[ln["id"]] for ln in lines if ln["beat"] == b["id"])
        if need > b["t1"] - b["t0"]:
            over.append({"t0": b["t0"], "t1": b["t1"], "cue": b["id"]})
    measured = {}
    for lid, wav in (spec.get("table_read") or {}).items():
        measured[lid] = wav_seconds(root / wav)
    if measured and all(v is not None for v in measured.values()):
        m_total, e_total = sum(measured.values()), sum(est[k] for k in measured)
        drift = abs(m_total - e_total) / e_total if e_total else 0.0
        checks.append(check("script.timing", not over and drift <= th["table_read_tolerance"],
                            {"beats_over": len(over), "read_s": round(m_total, 2), "estimate_s": round(e_total, 2)},
                            f"±{th['table_read_tolerance']:.0%}", over))
    else:
        row = check("script.timing", not over, {"beats_over": len(over), "estimate_s": round(sum(est.values()), 2)},
                    "speech fits each beat", over)
        if measured:
            row.update(status="fail", value="not_measured")
        checks.append(row)
        if not over and lines and not measured:
            checks.append(check("script.table_read", True, None, None, kind="warning", reason="no_tts_approved"))

    spoken = sum(len(words(ln["text"])) for ln in lines) / wps
    share = spoken / runtime if runtime else 0.0
    checks.append(check("script.spoken_share", share <= th["spoken_share_max"], round(share, 3),
                        th["spoken_share_max"]))

    long_lines = [ln["id"] for ln in lines if len(words(ln["text"])) > th.get("max_line_words", 99)]
    checks.append(check("script.line_length", not long_lines, long_lines, th.get("max_line_words"), kind="warning"))

    hook = side.get("hook", {})
    hb, ans = span.get(hook.get("beat")), span.get(hook.get("answered_by"))
    hook_ok = bool(hb and ans and hb["t0"] == 0 and hb["t1"] <= th["hook_deadline_s"] and hb.get("seen")
                   and hb.get("heard") and hook.get("question") and ans["t0"] > hb["t0"])
    checks.append(check("script.hook", hook_ok, hook, f"beat at 0 s ending by {th['hook_deadline_s']} s, answered later"))

    flat = [{"t0": b["t0"], "t1": b["t1"], "cue": b["id"]} for b in beats
            if not b.get("change") or abs(b["value_after"] - b["value_before"]) < th["min_value_change"]]
    checks.append(check("script.beat_change", not flat, len(flat), th["min_value_change"], flat))

    window = side.get("turn_window")
    if window:
        turns = [b for b in beats if b.get("turn")]
        turn_ok = len(turns) == 1 and window[0] * runtime <= turns[0]["t0"] <= window[1] * runtime \
            and turns[0]["value_before"] * turns[0]["value_after"] < 0
        checks.append(check("script.turn", turn_ok, [b["id"] for b in turns], f"one turn beat, t0 in {window}, sign flips",
                            [{"t0": b["t0"], "t1": b["t1"], "cue": b["id"]} for b in turns]))
    else:
        checks.append(check("script.turn", True, None, None, reason="no_turn_window"))

    no_carrier = [{"t0": b["t0"], "t1": b["t1"], "cue": b["id"]} for b in beats if b.get("kind") not in ("title", "credit")
                  and (not b.get("seen") or not b.get("heard") or b.get("carrier") not in CARRIERS)]
    checks.append(check("script.carriers", not no_carrier, len(no_carrier), sorted(CARRIERS), no_carrier))

    allowed = {norm(t["text"]) for t in side.get("text_in_frame", [])}
    hits = [a for a in parsed["action"] if TEXT_CARRIER.search(a)]
    hits += [q for a in parsed["action"] for q in re.findall(r"\"([^\"]+)\"", a) if norm(q) not in allowed]
    cards = [b for b in beats if b.get("kind") in ("title", "credit")]
    card_s = sum(b["t1"] - b["t0"] for b in cards)
    kinds = [b["kind"] for b in cards]
    cards_ok = kinds.count("title") <= 1 and kinds.count("credit") <= 1 and card_s <= th["max_title_s"]
    checks.append(check("script.no_text", not hits and cards_ok, {"hits": hits[:10], "card_s": card_s},
                        "no text carrier; at most 1 title and 1 credit card, 8 s together"))

    end = side.get("ending", {})
    eb = span.get(end.get("beat"))
    story_end = max((b["t1"] for b in beats if b.get("kind") not in ("title", "credit")), default=0.0)
    end_ok = bool(eb and end.get("image") and end.get("sound") and eb["t1"] == story_end
                  and eb["t1"] >= (1 - th["ending_window"]) * runtime - card_s)
    checks.append(check("script.ending", end_ok, end, "the last story beat, inside the final 10%"))

    ctype = side.get("content_type")
    checks += type_checks(side, ctype, beats, lines, span, runtime, th)

    for p in list(spec.get("characters") or []) + ([spec["props"]] if spec.get("props") else []):
        inputs[p] = sha256_bytes((root / p).read_bytes())
    return envelope(spec, inputs, th, checks)


def at_s(side_loop: dict, key: str, span: dict) -> float | None:
    """A loop end as seconds: '<key>_s' directly, else the t0 of the beat id under key."""
    if f"{key}_s" in side_loop:
        return float(side_loop[f"{key}_s"])
    beat = span.get(side_loop.get(key))
    return float(beat["t0"]) if beat else None


def type_checks(side: dict, ctype: str | None, beats: list, lines: list, span: dict, runtime: float,
                th: dict) -> list[dict]:
    """Rules from content/<type>.md that the numbers can decide."""
    out: list[dict] = []
    if ctype == "youtube-long" or "loops" in side:
        cta = min((b["t0"] for b in beats if b.get("kind") == "cta"), default=runtime)
        bad, mid = [], False
        for lp in side.get("loops") or []:
            o, c = at_s(lp, "opened_at", span), at_s(lp, "closed_by" if "closed_by" in lp else "closed_at", span)
            if o is None or c is None or not o < c <= cta:
                bad.append(lp.get("id"))
            elif runtime / 3 <= c <= 2 * runtime / 3:
                mid = True
        ok = bool(side.get("loops")) and not bad and mid
        out.append(check("script.loops", ok, {"bad": bad, "closed_in_middle_third": mid},
                         "each loop opens before it closes, closes before the CTA; one closes in the middle third"))
    if ctype == "youtube-long":
        marks = [0.0] + sorted(float(b["t0"]) for b in beats if b.get("rehook")) + [(1 - th["ending_window"]) * runtime]
        gaps = [{"t0": a, "t1": b} for a, b in zip(marks, marks[1:]) if b - a > th["rehook_max_gap_s"]]
        out.append(check("script.rehook", not gaps, len(gaps), f"≤{th['rehook_max_gap_s']} s between re-hooks", gaps))
    if ctype == "science-explainer":
        parts = [b.get("part") for b in beats if b.get("kind") not in ("title", "credit")]
        out.append(check("script.parts", parts == EXPLAINER_PARTS, parts, EXPLAINER_PARTS))
    if ctype == "documentary":
        unsourced = [ln["id"] for ln in lines if ln.get("kind") == "sot" and sot_span(ln) is None]
        out.append(check("script.sot_source", not unsourced, unsourced,
                         "every SOT line has source {take, in, out} as HH:MM:SS, out after in"))
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    spec_path = Path(argv[0])
    report = run(json.loads(spec_path.read_text()), spec_path.parent)
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": report["blockers_failed"]}))
    return 0 if report["verdict"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
