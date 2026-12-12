"""Lint every shot card of a film against its targets and write one report envelope.

    python3 card_lint.py targets.json shots/ [props.json]
Runs in sandbox.run (runtime python) or on any Python 3.11+ with the standard library only. Always writes
out/report.json (studio.report.v1, kind "shot_cards"), also when a card is malformed or unreadable: such a card fails
card.schema and is left out of the later checks. Exit 0 when every blocker passes, 1 otherwise.

Thresholds are starting values to calibrate; they are copied into the report with their sha256.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

CARRIERS = {"composition", "performance", "prop", "light", "sound", "cut"}
KINDS = {"shot", "title", "credit"}
ROUTES = {"A", "B", "C", "E", "2D"}
SIZES = {"EWS", "WS", "MS", "MCU", "CU", "ECU"}
MOVES = {"static", "pan", "tilt", "push_in", "pull_out", "truck", "crane", "handheld"}
AXIS = {"A", "B", "on"}
SHOT_ID = re.compile(r"^S\d{2,3}$")
REQUIRED = ("schema", "id", "scene", "fps", "duration_frames", "handles_frames", "kind", "carrier", "route", "size",
            "lens", "move", "move_detail", "move_reason", "axis_side", "action", "beats", "light_kit", "light_change",
            "wardrobe", "palette_token", "colour_target", "depth_layers", "sound_line", "sound", "diegetic_text",
            "prop_ids", "holds", "exempt", "prohibited")
SOUND_KEYS = ("ambience", "music", "effects", "silences", "hierarchy")
DEFAULTS = {"duration_tolerance": 0.02, "action_max_words": 14, "titles_max_s": 8.0,
            "route_limits_s": {"B": [4, 15], "C": [3, 10]}, "cycles_s_per_frame": 60.0}
TWO_ACTIONS = re.compile(r"\bthen\b|;", re.I)
QUIET = re.compile(r"drops? out|cuts? out|goes quiet|falls? silent|\bsilen(ce|t)\b|dies away|goes still", re.I)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(doc: object) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def check(cid: str, problems: list[str], value: object, limit: object, where: list[dict]) -> dict:
    return {"id": cid, "kind": "blocker", "status": "fail" if problems else "pass", "value": value, "limit": limit,
            "where": where, "tool": "card_lint", **({"reason": "; ".join(problems)} if problems else {})}


def number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def schema_problems(c: dict, fps: float) -> list[str]:
    """Everything that would make a later check misread the card. A card with any problem is skipped later."""
    cid = c.get("id") or c.get("_file", "?")
    bad = [f"{cid}: missing {k}" for k in REQUIRED if k not in c]
    if c.get("schema") != "studio.shot.v1":
        bad.append(f"{cid}: schema {c.get('schema')!r} is not studio.shot.v1")
    if not SHOT_ID.match(str(c.get("id", ""))):
        bad.append(f"{cid}: id must be S<nn>, for example S08")
    for key, allowed in (("kind", KINDS), ("route", ROUTES), ("size", SIZES), ("move", MOVES), ("axis_side", AXIS)):
        if key in c and c.get(key) not in allowed:
            bad.append(f"{cid}: {key} {c.get(key)!r} is not one of {sorted(allowed)}")
    if not number(c.get("fps")) or float(c.get("fps")) != fps:
        bad.append(f"{cid}: fps {c.get('fps')!r} != {fps:g}")
    for key in ("duration_frames", "handles_frames"):
        if key in c and not (isinstance(c[key], int) and c[key] >= (1 if key == "duration_frames" else 0)):
            bad.append(f"{cid}: {key} must be a whole number of frames")
    if "lens" in c and not (number(c["lens"]) and c["lens"] > 0):
        bad.append(f"{cid}: lens must be a focal length in mm")
    kit = c.get("light_kit")
    if "light_kit" in c and not (isinstance(kit, dict) and str(kit.get("kit", "")).strip()
                                 and number(kit.get("key_to_fill")) and isinstance(kit.get("key"), dict)):
        bad.append(f"{cid}: light_kit needs kit (a name in light_kits.json), key and a numeric key_to_fill")
    lc = c.get("light_change")
    if "light_change" in c and not (lc is False or (isinstance(lc, str) and lc.strip())):
        bad.append(f"{cid}: light_change must be false or the reason")
    if "wardrobe" in c and not (isinstance(c["wardrobe"], dict)
                                and all(isinstance(v, str) and v.strip() for v in c["wardrobe"].values())):
        bad.append(f"{cid}: wardrobe must map each character to its locked phrase")
    for key in ("beats", "depth_layers", "diegetic_text", "prop_ids", "holds", "exempt", "prohibited"):
        if key in c and not isinstance(c[key], list):
            bad.append(f"{cid}: {key} must be a list")
    sound = c.get("sound")
    if "sound" in c and not (isinstance(sound, dict) and all(k in sound for k in SOUND_KEYS)
                             and isinstance(sound.get("silences"), list)):
        bad.append(f"{cid}: sound needs {', '.join(SOUND_KEYS)} (silences may be [])")
    for beat in c.get("beats", []) if isinstance(c.get("beats"), list) else []:
        t = beat.get("t") if isinstance(beat, dict) else None
        if not (isinstance(t, list) and len(t) == 2 and all(number(x) for x in t)):
            bad.append(f"{cid}: beat t {t!r} must be [s0, s1]")
    return bad


def lint(cards: list[dict], targets: dict, props: dict | None, unreadable: list[str]) -> list[dict]:
    t = {**DEFAULTS, **targets}
    fps = float(t["fps"])
    out = []

    bad = [f"{name}: not readable JSON" for name in unreadable]
    ok = []
    for c in cards:
        problems = schema_problems(c, fps)
        bad += problems
        if not problems:
            ok.append(c)
    skipped = [c.get("id") or c.get("_file", "?") for c in cards if c not in ok] + unreadable
    out.append(check("card.schema", bad, {"problems": len(bad), "skipped_later": skipped}, 0, []))
    cards = ok

    timeline, clock = {}, 0.0
    for card in cards:
        seconds = card["duration_frames"] / fps
        timeline[card["id"]] = {"t0": round(clock, 3), "t1": round(clock + seconds, 3), "cue": card["id"]}
        clock += seconds
    at = lambda ids: [timeline[i] for i in ids if i in timeline]  # noqa: E731
    total = lambda c: c["duration_frames"] + 2 * c["handles_frames"]  # noqa: E731  frames the route must make

    hit = [c["id"] for c in cards if c["carrier"] not in CARRIERS]
    out.append(check("card.carrier", [f"{i}: carrier not one of the six" for i in hit], hit, sorted(CARRIERS), at(hit)))

    scenes: dict[str, float] = {}
    for c in cards:
        if c["kind"] == "shot":
            scenes[c["scene"]] = scenes.get(c["scene"], 0.0) + c["duration_frames"] / fps
    bad, value = [], {}
    for scene, want in t.get("scene_seconds", {}).items():
        got = scenes.get(scene, 0.0)
        value[scene] = {"cards_s": round(got, 3), "script_s": want, "off": round(got / want - 1, 4) if want else None}
        if not want or abs(got / want - 1) > t["duration_tolerance"]:
            bad.append(f"{scene}: cards {got:.2f} s against script {want:.2f} s")
    bad += [f"{s}: scene has cards but no script timing" for s in scenes if s not in t.get("scene_seconds", {})]
    out.append(check("card.duration", bad, value, t["duration_tolerance"], []))

    bad, hit = [], []
    for c in cards:
        limits = t["route_limits_s"].get(c["route"])
        if limits:
            need = total(c) / fps
            if not limits[0] <= need <= limits[1]:
                bad.append(f"{c['id']}: route {c['route']} needs {need:.2f} s with handles, allowed {limits}")
                hit.append(c["id"])
        elif c["route"] in ("A", "2D") and c["handles_frames"]:
            bad.append(f"{c['id']}: route {c['route']} renders the cut range only; handles_frames must be 0")
            hit.append(c["id"])
    out.append(check("card.route_length", bad, hit, t["route_limits_s"], at(hit)))

    bad, hit, side = [], [], {}
    for c in cards:
        s = c["axis_side"]
        if s != "on":
            first = side.setdefault(c["scene"], s)
            if s != first and not str(c.get("axis_cross", "")).strip():
                bad.append(f"{c['id']}: crosses the line in {c['scene']} without axis_cross")
                hit.append(c["id"])
    out.append(check("card.axis", bad, hit, "one side per scene unless axis_cross", at(hit)))

    bad, hit = [], []
    for c in cards:
        words = str(c["action"]).split()
        if c["kind"] == "shot" and (not words or len(words) > t["action_max_words"] or TWO_ACTIONS.search(c["action"])):
            bad.append(f"{c['id']}: action must be one clause of at most {t['action_max_words']} words")
            hit.append(c["id"])
    out.append(check("card.one_action", bad, hit, t["action_max_words"], at(hit)))

    bad, hit = [], []
    for c in cards:
        span, end, frame = c["duration_frames"] / fps, 0.0, 1 / fps
        for beat in c["beats"]:
            t0, t1 = beat["t"]
            if abs(t0 - end) > frame or t1 <= t0 or not beat.get("seen"):
                bad.append(f"{c['id']}: beat {beat['t']} leaves a gap, overlaps or shows nothing")
                hit.append(c["id"])
                break
            end = t1
        else:
            if abs(end - span) > frame:
                bad.append(f"{c['id']}: beats end at {end:.2f} s, the shot at {span:.2f} s")
                hit.append(c["id"])
    out.append(check("card.beats", bad, hit, "beats cover 0..duration within 1 frame", at(hit)))

    bad, hit = [], []
    for c in cards:
        span, silences = c["duration_frames"] / fps, c["sound"]["silences"]
        for s in silences:
            st, floor = s.get("t") if isinstance(s, dict) else None, s.get("floor_dbfs") if isinstance(s, dict) else None
            if not (isinstance(st, list) and len(st) == 2 and 0 <= st[0] < st[1] <= span + 1 / fps
                    and isinstance(floor, list) and len(floor) == 2 and floor[0] < floor[1] <= 0):
                bad.append(f"{c['id']}: silence {s!r} needs t inside the shot and floor_dbfs [low, high]")
                hit.append(c["id"])
        for beat in c["beats"]:
            if QUIET.search(str(beat.get("heard", ""))) and not any(
                    isinstance(s, dict) and isinstance(s.get("t"), list) and len(s["t"]) == 2
                    and s["t"][0] < beat["t"][1] and s["t"][1] > beat["t"][0] for s in silences):
                bad.append(f"{c['id']}: beat {beat['t']} says sound drops out but sound.silences has none there")
                hit.append(c["id"])
    out.append(check("card.silence", bad, sorted(set(hit)), "a silence cue wherever a beat goes quiet", at(hit)))

    hit = [c["id"] for c in cards if c["kind"] == "shot"
           and not str(c["light_kit"]["key"].get("motivated_by", "")).strip()]
    out.append(check("card.light", [f"{i}: key light has no motivating source" for i in hit], hit,
                     "light_kit.key.motivated_by", at(hit)))

    hit = [c["id"] for c in cards if c["kind"] == "shot" and
           (len(c["depth_layers"]) != 3 or not all(str(x).strip() for x in c["depth_layers"]))]
    out.append(check("card.depth", [f"{i}: needs foreground, middle and background" for i in hit], hit, 3, at(hit)))

    bad, hit = [], []
    by_id = {p.get("id"): p for p in (props or {}).get("props", []) if isinstance(p, dict)}
    for c in cards:
        if not c["diegetic_text"] and not c["prop_ids"]:
            continue
        if props is None:
            bad.append(f"{c['id']}: diegetic text but no props.json given")
        else:
            missing = [p for p in c["prop_ids"] if p not in by_id]
            unlit = [p for p in c["prop_ids"] if p in by_id
                     and not (str(by_id[p].get("lit_by", "")).strip() and by_id[p].get("in_perspective"))]
            words = {w for p in c["prop_ids"] if p in by_id for w in by_id[p].get("words", [])}
            loose = [w for line in c["diegetic_text"] for w in str(line).split() if w not in words]
            bad += [f"{c['id']}: prop {p} not in props.json" for p in missing]
            bad += [f"{c['id']}: prop {p} is not lit and in perspective" for p in unlit]
            bad += [f"{c['id']}: word {w!r} is in no listed prop's words" for w in loose]
            if not (missing or unlit or loose):
                continue
        hit.append(c["id"])
    out.append(check("card.diegetic", bad, hit, "each word in a listed prop's words", at(hit)))

    titles = [c for c in cards if c["kind"] == "title"]
    credits = [c for c in cards if c["kind"] == "credit"]
    secs = sum(c["duration_frames"] for c in titles + credits) / fps
    bad = [f"{len(titles)} title and {len(credits)} credit cards, {secs:.2f} s together"] if (
        len(titles) > 1 or len(credits) > 1 or secs >= t["titles_max_s"]) else []
    out.append(check("card.titles", bad, round(secs, 3), t["titles_max_s"], []))

    usd, hours, lines, prices = 0.0, 0.0, {}, t.get("prices_usd_per_s", {})
    for c in cards:
        takes = int(c.get("takes", 1))
        if c["route"] == "A":
            hours += c["duration_frames"] * takes * t["cycles_s_per_frame"] / 3600
        elif c["route"] in prices:
            cost = prices[c["route"]] * total(c) / fps * takes
            usd += cost
            lines[c["id"]] = round(cost, 3)
    budget, cap = t.get("budget_usd", 0.0), t.get("machine_hours_cap", 0.0)
    bad = [f"shots cost {usd:.2f} USD, budget {budget:.2f}"] if usd > budget else []
    bad += [f"{c['id']}: no price for route {c['route']}" for c in cards
            if c["route"] in ("B", "C", "E") and c["route"] not in prices]
    out.append(check("card.cost", bad, {"usd": round(usd, 3), "per_shot": lines}, budget, []))
    bad = [f"Cycles needs {hours:.1f} machine hours, cap {cap}"] if hours > cap else []
    out.append(check("card.machine", bad, round(hours, 2), cap, []))

    n = sum(1 for c in cards if c["kind"] == "shot")
    shot_cap = t.get("shot_cap", 0)
    out.append(check("card.shot_cap", [f"{n} shots, cap {shot_cap}"] if n > shot_cap else [], n, shot_cap, []))
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    target_path, shots = Path(argv[0]), Path(argv[1])
    props_path = Path(argv[2]) if len(argv) > 2 else None
    files = sorted(shots.glob("*.json"))
    cards, unreadable = [], []
    for p in files:
        try:
            doc = json.loads(p.read_text())
            cards.append({**doc, "_file": p.name}) if isinstance(doc, dict) else unreadable.append(p.name)
        except (OSError, ValueError):
            unreadable.append(p.name)
    cards.sort(key=lambda c: (c.get("order", 0) if number(c.get("order", 0)) else 0, str(c.get("id"))))
    targets, props, thresholds = {}, None, dict(DEFAULTS)
    try:
        targets = json.loads(target_path.read_text())
        props = json.loads(props_path.read_text()) if props_path else None
        thresholds = {**DEFAULTS, **{k: v for k, v in targets.items() if k != "scene_seconds"}}
        checks = lint(cards, targets, props, unreadable)
    except Exception as exc:  # noqa: BLE001  the report is written whatever breaks
        checks = [check("card.schema", [f"lint stopped: {type(exc).__name__}: {exc}"], "not_measured", 0, [])]
    inputs = {str(p): digest(p.read_bytes()) for p in [target_path, *files, *([props_path] if props_path else [])]
              if p.is_file()}
    failed = [c["id"] for c in checks if c["status"] == "fail"]
    report = {"schema": "studio.report.v1", "kind": "shot_cards", "inputs": inputs,
              "code_digest": digest(Path(__file__).read_bytes()), "thresholds": thresholds,
              "thresholds_sha256": digest(canonical(thresholds)), "checks": checks, "blockers_failed": failed,
              "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    for c in checks:
        print(f"{c['id']:<18} {c['status']:<5} {c.get('reason', '')}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
