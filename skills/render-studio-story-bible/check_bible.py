"""Deterministic checks for the story bible (render-studio-story-bible): the nine bible.* code checks.

Run it in sandbox.run (runtime python) from the film's world, or on your own machine:
    check_bible.py [root]
root (default ".") holds characters/<id>.json, relations.json, timeline.json, world_rules.json, locations.json,
props.json, plus beats.json and brief.json from the earlier stages. It writes out/report.json in the
studio.report.v1 envelope (kind "bible") and exits 0 on pass, 1 on fail. Standard library only; Python 3.11 and 3.12.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

THRESHOLDS = {"min_value_change": 0.3, "screen_tolerance": 0.05, "match_tolerance_s": 0.01, "eps": 1e-9}
FILES = ("relations.json", "timeline.json", "world_rules.json", "locations.json", "props.json", "beats.json",
         "brief.json")
ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
STORY_TIME = re.compile(r"^day(\d+)T([01]\d|2[0-3]):([0-5]\d)$")


def keep_duplicates(pairs: list) -> dict:
    """json drops a repeated key silently; record it, so a prop placed twice in 'b3' is seen."""
    seen: dict = {}
    dups = sorted({k for i, (k, _) in enumerate(pairs) if k in {q for q, _ in pairs[:i]}})
    for k, v in pairs:
        seen[k] = v
    if dups:
        seen["__duplicates__"] = dups
    return seen


def load(path: Path) -> object:
    return json.loads(path.read_text(), object_pairs_hook=keep_duplicates)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(doc: object) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def row(cid: str, problems: list, limit: object) -> dict:
    return {"id": cid, "kind": "blocker", "status": "fail" if problems else "pass", "value": problems,
            "limit": limit, "where": [], "tool": "check_bible.py"}


def hours(stamp: str) -> float | None:
    m = STORY_TIME.match(str(stamp))
    return None if not m else (int(m.group(1)) - 1) * 24 + int(m.group(2)) + int(m.group(3)) / 60


def run(root: Path) -> tuple[list[dict], dict]:
    docs = {name: load(root / name) for name in FILES}
    chars = {}
    for path in sorted((root / "characters").glob("*.json")):
        chars[path.stem] = load(path)
    tl, props = docs["timeline.json"], docs["props.json"].get("props", [])
    scenes = tl.get("scenes", [])
    scene_ids = [s.get("id") for s in scenes]
    locs = {loc.get("id"): loc for loc in docs["locations.json"].get("locations", [])}
    beats = {b.get("id"): b for b in docs["beats.json"].get("beats", [])}
    present = {s.get("id"): set(s.get("characters", [])) for s in scenes}
    flashbacks = set(tl.get("flashbacks", []))
    checks = []

    p = []
    for cid, c in chars.items():
        for key in ("schema", "id", "kind", "want", "need", "flaw", "lie", "persistent", "states"):
            if key not in c:
                p.append(f"characters/{cid}.json: missing {key}")
        if c.get("id") != cid:
            p.append(f"characters/{cid}.json: id {c.get('id')!r} differs from the file name")
        if c.get("kind") != "person" and "behaviour" not in c.get("persistent", {}) and c.get("kind") is not None:
            p.append(f"characters/{cid}.json: non-person with no behaviour sheet")
    for name, keys in (("timeline.json", ("schema", "runtime_s", "scenes", "flashbacks")),
                       ("relations.json", ("schema", "edges")), ("world_rules.json", ("schema", "rules")),
                       ("locations.json", ("schema", "locations")), ("props.json", ("schema", "props"))):
        p += [f"{name}: missing {k}" for k in keys if k not in docs[name]]
    for s in scenes:
        for k in ("id", "location", "story_start", "story_elapsed_h", "screen_s", "characters", "polarity_in",
                  "polarity_out"):
            if k not in s:
                p.append(f"timeline.json {s.get('id')}: missing {k}")
        if hours(s.get("story_start")) is None:
            p.append(f"timeline.json {s.get('id')}: story_start {s.get('story_start')!r} is not day<N>T<HH:MM>")
    for kind, ids in (("character", chars), ("location", locs), ("prop", [x.get("id") for x in props])):
        p += [f"{kind} id {i!r} is not lowercase with dashes" for i in ids if not ID.match(str(i))]
    checks.append(row("bible.schema", p, "every file parses with its fields; ids lowercase with dashes"))

    p = []
    known_scenes = set(scene_ids)
    if known_scenes != set(beats):
        p.append(f"scene ids {sorted(known_scenes)} differ from beat ids {sorted(beats)}")
    for s in scenes:
        if s.get("location") not in locs:
            p.append(f"{s.get('id')}: unknown location {s.get('location')!r}")
        elif s.get("id") not in locs[s["location"]].get("scenes", []):
            p.append(f"{s.get('id')}: location {s['location']} does not list it")
        p += [f"{s.get('id')}: unknown character {c!r}" for c in s.get("characters", []) if c not in chars]
    for lid, loc in locs.items():
        p += [f"location {lid}: unknown scene {x!r}" for x in loc.get("scenes", []) if x not in known_scenes]
    for e in docs["relations.json"].get("edges", []):
        p += [f"relation: unknown character {e.get(k)!r}" for k in ("source", "target") if e.get(k) not in chars]
    for pr in props:
        for scene, where in pr.get("where", {}).items():
            if scene == "__duplicates__":
                continue
            if scene not in known_scenes:
                p.append(f"prop {pr.get('id')}: unknown scene {scene!r}")
            loc, _, spot = str(where).partition(":")
            if where not in chars and not (loc in locs and spot):
                p.append(f"prop {pr.get('id')} {scene}: where {where!r} is neither a character nor <location>:<spot>")
    for cid, c in chars.items():
        p += [f"{cid}: state for unknown scene {st.get('scene')!r}" for st in c.get("states", [])
              if st.get("scene") not in known_scenes]
    checks.append(row("bible.refs", p, "every referenced id exists"))

    p = []
    for cid, c in chars.items():
        n = sum(cid in present[s] for s in present)
        need = 2 if c.get("want") else 1
        if n < need:
            p.append(f"{cid} is in {n} scenes, needs {need}")
    p += [f"prop {pr.get('id')} is in no scene" for pr in props if not pr.get("where")]
    checks.append(row("bible.orphans", p, "a character in 1 scene (2 with a want); a prop in 1"))

    p = []
    for cid, c in chars.items():
        got = [st.get("scene") for st in c.get("states", [])]
        want = [s for s in scene_ids if cid in present[s]]
        if sorted(got) != sorted(want):
            p.append(f"{cid}: states for {got}, present in {want}")
    checks.append(row("bible.states", p, "one state per scene present, none for others"))

    p, prev_end = [], None
    for s in scenes:
        start = hours(s.get("story_start"))
        if start is None:
            p.append(f"{s.get('id')}: story_start unreadable")
            continue
        if s.get("id") in flashbacks:
            continue
        if prev_end is not None and start < prev_end - THRESHOLDS["eps"]:
            p.append(f"{s.get('id')} starts at {start:.2f} h, before the previous scene ends at {prev_end:.2f} h")
        prev_end = start + float(s.get("story_elapsed_h", 0))
    checks.append(row("bible.time", p, "story time never goes back outside a listed flashback"))

    p = []
    for pr in props:
        where = pr.get("where", {})
        p += [f"prop {pr.get('id')}: two places in {d}" for d in where.get("__duplicates__", [])]
        for scene, place in where.items():
            if scene != "__duplicates__" and place in chars and place not in present.get(scene, set()):
                p.append(f"prop {pr.get('id')} {scene}: held by {place}, who is not in the scene")
    checks.append(row("bible.prop_place", p, "one place per scene; a holder is present"))

    p, last_edge = [], {}
    for e in docs["relations.json"].get("edges", []):
        b = e.get("since_beat")
        pair = frozenset((e.get("source"), e.get("target")))
        if b not in present:
            p.append(f"edge {e.get('source')}->{e.get('target')}: since_beat {b!r} is not a scene")
        elif not pair <= present[b]:
            p.append(f"edge {e.get('source')}->{e.get('target')}: not both present in {b}")
        if pair in last_edge and b in present and last_edge[pair] in present \
                and scene_ids.index(b) <= scene_ids.index(last_edge[pair]):
            p.append(f"edge {e.get('source')}->{e.get('target')}: changes at {b}, not after {last_edge[pair]}")
        last_edge[pair] = b
    checks.append(row("bible.relations", p, "an edge changes at a later scene where both are present"))

    p = []
    runtime = float(docs["brief.json"].get("runtime_s", tl.get("runtime_s", 0)))
    total = sum(float(s.get("screen_s", 0)) for s in scenes)
    if abs(total - runtime) > THRESHOLDS["screen_tolerance"] * runtime:
        p.append(f"screen_s sums to {total}, runtime {runtime}")
    for s in scenes:
        b = beats.get(s.get("id"))
        if b and abs(float(s.get("screen_s", 0)) - (b["end_s"] - b["at_s"])) > THRESHOLDS["match_tolerance_s"]:
            p.append(f"{s.get('id')}: screen_s {s.get('screen_s')} != beat {b['end_s'] - b['at_s']}")
    checks.append(row("bible.screen_time", p, "sum within 5% of runtime; each equals its beat"))

    p = []
    for s in scenes:
        a, z = float(s.get("polarity_in", 0)), float(s.get("polarity_out", 0))
        if abs(z - a) < THRESHOLDS["min_value_change"] - THRESHOLDS["eps"]:
            p.append(f"{s.get('id')}: change {abs(z - a):.2f} under 0.3")
        if beats.get(s.get("id"), {}).get("turn") and a * z >= 0:
            p.append(f"{s.get('id')} is the turn: {a} to {z} does not flip sign")
    sign = tl.get("ending_sign", 1)
    if scenes and float(scenes[-1].get("polarity_out", 0)) * sign <= 0:
        p.append(f"last scene ends at {scenes[-1].get('polarity_out')}, ending_sign is {sign}")
    checks.append(row("bible.value_change", p, "|out - in| >= 0.3; the turn flips sign; the end has ending_sign"))
    return checks, dict(THRESHOLDS)


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        print(__doc__)
        return 2
    root = Path(argv[0] if argv else ".")
    try:
        checks, th = run(root)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        checks, th = [row("bible.schema", [f"not_measured: {exc}"], "every file parses")], dict(THRESHOLDS)
    names = [root / n for n in FILES] + sorted((root / "characters").glob("*.json"))
    inputs = {str(n.relative_to(root)): sha256_bytes(n.read_bytes()) for n in names if n.exists()}
    failed = [c["id"] for c in checks if c["status"] == "fail"]
    report = {"schema": "studio.report.v1", "kind": "bible", "inputs": inputs,
              "code_digest": sha256_bytes(Path(__file__).read_bytes()), "thresholds": th,
              "thresholds_sha256": sha256_bytes(canonical(th)), "checks": checks, "blockers_failed": failed,
              "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": failed}))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
