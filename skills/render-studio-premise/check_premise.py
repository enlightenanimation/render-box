"""Deterministic checks for one premise candidate (render-studio-premise): the seven premise.* checks.

Run it in sandbox.run (runtime python) from the film's world, or on your own machine:
    check_premise.py <candidate dir> [--brief brief.json] [--hook-deadline-s N]
The candidate dir holds premise.json, beats.json and ending_image.md (`premises/p2`, or `.` for the locked one).
--hook-deadline-s is the content file's `hook_deadline_s` (content/<content_type>.md in render-studio-script);
without it the value for the brief's content_type below is used. It writes out/report.json in the studio.report.v1
envelope (kind "premise") and exits 0 on pass, 1 on fail. Standard library only; runs on Python 3.11 and 3.12.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

THRESHOLDS = {"words_per_second": 2.5, "read_aloud_s": 30, "read_aloud_s_long": 60, "long_from_s": 180,
              "turn_window": [0.55, 0.75], "ending_words_max": 60, "tile_tolerance_s": 1e-6}
# (runtime upper bound in s, min beats, max beats): one row per runtime band, 15 s to 20 min.
BEAT_TABLE = [(20, 3, 3), (45, 4, 4), (120, 5, 6), (180, 6, 8), (600, 6, 9), (1200, 8, 12)]
HOOK_DEADLINE = {"short-vertical": 3, "short-drama": 8, "science-explainer": 5, "youtube-long": 30}
CARRIERS = {"composition", "performance", "prop", "light", "sound", "cut"}
TEXT_ONLY = re.compile(r"\b(on-?screen text|caption|title card|subtitle|text appears|words appear|we read|"
                       r"lower third|infographic|bullet)", re.I)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(doc: object) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9']+", text or "")


def row(cid: str, problems: list, limit: object, where: list | None = None) -> dict:
    return {"id": cid, "kind": "blocker", "status": "fail" if problems else "pass", "value": problems,
            "limit": limit, "where": where or [], "tool": "check_premise.py"}


def span(b: dict) -> dict:
    return {"t0": b.get("at_s"), "t1": b.get("end_s"), "cue": b.get("id")}


def hook_deadline(brief: dict, runtime: float, given: float | None) -> float:
    if given is not None:
        return given
    kind = brief.get("content_type")
    if kind == "documentary":
        return max(6.0, 0.1 * runtime)
    if kind == "advertisement":
        return 5.0 if runtime >= 60 else 3.0
    return float(HOOK_DEADLINE.get(kind, 8))


def run(cand: Path, brief: dict, given_deadline: float | None) -> tuple[list[dict], dict]:
    prem = json.loads((cand / "premise.json").read_text())
    beats_doc = json.loads((cand / "beats.json").read_text())
    ending = (cand / "ending_image.md").read_text()
    beats = beats_doc.get("beats", [])
    runtime = float(brief["runtime_s"])
    th = dict(THRESHOLDS, hook_deadline_s=hook_deadline(brief, runtime, given_deadline))
    checks: list[dict] = []

    limit_s = th["read_aloud_s_long"] if runtime > th["long_from_s"] else th["read_aloud_s"]
    n_words = sum(len(words(b.get("sentence", ""))) for b in beats)
    read_s = n_words / th["words_per_second"]
    aloud = row("premise.read_aloud", [] if read_s < limit_s else ["too long"],
                f"under {limit_s} s at {th['words_per_second']} words/s")
    aloud["value"] = {"words": n_words, "seconds": round(read_s, 1)}
    checks.append(aloud)

    p: list[str] = []
    band = next(((lo, hi) for top, lo, hi in BEAT_TABLE if runtime <= top), None)
    if band is None:
        p.append(f"runtime {runtime} s is beyond the beat table")
    elif not band[0] <= len(beats) <= band[1]:
        p.append(f"{len(beats)} beats, table wants {band[0]} to {band[1]}")
    for b in beats:
        why = (b.get("why") or "").strip()
        if not why or len(re.findall(r"[.!?](\s|$)", why)) > 1:
            p.append(f"{b.get('id')}: why is not one sentence")
    shots = sum(int(b.get("shots", 0)) for b in beats)
    if shots > brief.get("shot_cap", 0):
        p.append(f"shots {shots} over shot_cap {brief.get('shot_cap')}")
    t = 0.0
    for b in beats:
        if abs(float(b.get("at_s", -1)) - t) > th["tile_tolerance_s"]:
            p.append(f"{b.get('id')}: starts at {b.get('at_s')}, expected {t}")
        t = float(b.get("end_s", t))
    if abs(t - runtime) > th["tile_tolerance_s"]:
        p.append(f"beats end at {t}, runtime is {runtime}")
    checks.append(row("premise.beats", p, {"beats": band, "shot_cap": brief.get("shot_cap")}))

    turns = [b for b in beats if b.get("turn")]
    lo, hi = th["turn_window"]
    p = [] if len(turns) == 1 and lo <= float(turns[0]["at_s"]) / runtime <= hi else \
        [f"{len(turns)} turn beats" if len(turns) != 1 else f"turn at {turns[0]['at_s'] / runtime:.2f} of runtime"]
    checks.append(row("premise.turn", p, th["turn_window"], [span(b) for b in turns]))

    p = []
    first, last = (beats[0], beats[-1]) if beats else ({}, {})
    if not first.get("hook") or float(first.get("at_s", -1)) != 0:
        p.append("first beat is not hook: true at 0 s")
    lands = prem.get("hook_lands_s")
    if not isinstance(lands, (int, float)) or isinstance(lands, bool):
        p.append("premise.json has no numeric hook_lands_s")
    elif not 0 < lands <= min(th["hook_deadline_s"], float(first.get("end_s", 0))):
        p.append(f"hook_lands_s {lands} not inside the first beat and by {th['hook_deadline_s']} s")
    if not last.get("answers_hook"):
        p.append("last beat lacks answers_hook: true")
    if not (prem.get("hook_question") or "").strip():
        p.append("hook_question empty")
    n_end = len(words(ending))
    if not n_end or n_end >= th["ending_words_max"]:
        p.append(f"ending_image.md has {n_end} words (1 to 59)")
    if re.search(r"[\"“”]", ending):
        p.append("ending_image.md quotes a line: the ending is a picture and a sound")
    checks.append(row("premise.hook", p, {"hook_deadline_s": th["hook_deadline_s"]}, [span(first)] if first else []))

    p = []
    for b in beats:
        if not (b.get("seen") or "").strip() or not (b.get("heard") or "").strip():
            p.append(f"{b.get('id')}: seen or heard empty")
        if b.get("carrier") not in CARRIERS:
            p.append(f"{b.get('id')}: carrier {b.get('carrier')!r} not in {sorted(CARRIERS)}")
        if TEXT_ONLY.search(b.get("seen") or ""):
            p.append(f"{b.get('id')}: seen relies on words on screen")
    checks.append(row("premise.carrier", p, sorted(CARRIERS)))

    p = []
    answers = {a.get("cliche", "").strip().lower(): (a.get("answer") or "").strip() for a in prem.get("cliche_answers", [])}
    for hit in prem.get("cliche_hits", []):
        ans = answers.get(hit.strip().lower(), "")
        if len(words(ans)) < 6 or hit.strip().lower() in ans.lower():
            p.append(f"no on-screen answer for {hit!r}")
    if "cliche_hits" not in prem:
        p.append("premise.json has no cliche_hits list (empty is allowed)")
    checks.append(row("premise.cliche", p, "every hit answered with a change on screen"))

    planned = prem.get("spoken_words_planned")
    if not isinstance(planned, (int, float)) or isinstance(planned, bool) or planned < 0:
        checks.append(row("premise.spoken", ["premise.json has no spoken_words_planned"], brief.get("spoken_share_max")))
    else:
        share = round(planned / th["words_per_second"] / runtime, 4)
        spoken = row("premise.spoken", [] if share <= brief.get("spoken_share_max", 0) else [f"share {share}"],
                     brief.get("spoken_share_max"))
        spoken["value"] = share
        checks.append(spoken)
    return checks, th


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv)
    for a in it:
        if a in ("--brief", "--hook-deadline-s"):
            opts[a] = next(it, None)
        else:
            args.append(a)
    if len(args) != 1 or None in opts.values():
        print(__doc__)
        return 2
    cand, brief_path = Path(args[0]), Path(opts.get("--brief", "brief.json"))
    deadline = float(opts["--hook-deadline-s"]) if "--hook-deadline-s" in opts else None
    names = [brief_path, cand / "premise.json", cand / "beats.json", cand / "ending_image.md"]
    try:
        brief = json.loads(brief_path.read_text())
        checks, th = run(cand, brief, deadline)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        th = dict(THRESHOLDS)
        checks = [row("premise.parse", [f"not_measured: {exc}"], "all four files parse")]
    failed = [c["id"] for c in checks if c["status"] == "fail"]
    inputs = {str(n): sha256_bytes(n.read_bytes()) for n in names if n.exists()}
    report = {"schema": "studio.report.v1", "kind": "premise", "inputs": inputs,
              "code_digest": sha256_bytes(Path(__file__).read_bytes()), "thresholds": th,
              "thresholds_sha256": sha256_bytes(canonical(th)), "checks": checks, "blockers_failed": failed,
              "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": failed}))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
