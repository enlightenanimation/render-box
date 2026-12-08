"""``story.compile``: one story source made into a branching ink script, previs shot cards, board panels and the lines
``audio.direct`` performs, with its continuity checked on every path through the branches.

A model writes the story (``studio.story.v1``)::

    {"schema": "studio.story.v1", "title": "The key", "fps": 24,
     "cast": {"mara": {"name": "Mara", "voice": "vivian"}, "ben": {"name": "Ben", "design": "a tired baritone",
              "figure": "ben.blend", "height_m": 1.8}},
     "places": {"kitchen": {"marks": {"mara": [0, 0], "ben": [1.6, 0.4]}}, "hall": {}},
     "props": ["key"], "facts": ["code"],
     "start": {"scene": "s1", "at": {"mara": "kitchen", "ben": "hall"}, "holds": {"mara": ["key"]},
               "knows": {"mara": ["code"]}},
     "scenes": [
       {"id": "s1", "place": "kitchen", "enter": ["ben"], "beats": [
          {"id": "b1", "line": {"speaker": "mara", "to": "ben", "text": "The code is four ones.",
                                "direction": "low, quick", "curve": [{"t": 3, "emphasis": 0.8}]},
           "tells": ["code"], "shot": {"size": "MCU"}},
          {"id": "b2", "action": "Mara slides the key across.", "who": "mara",
           "effects": {"give": [{"from": "mara", "to": "ben", "prop": "key"}]}}],
        "choices": [{"text": "Ben opens the door", "to": "s2", "needs": {"ben": {"holds": ["key"]}}, "canonical": true},
                    {"text": "Ben leaves", "to": "s3", "effects": {"move": {"ben": "hall"}}}]},
       {"id": "s2", "place": "kitchen", "beats": [...], "end": "inside"},
       {"id": "s3", "place": "hall", "beats": [...], "next": "s1"}]}

Every id is ``[A-Za-z][A-Za-z0-9_]``, at most 40 characters (an ink identifier). A scene has at least one beat and one
way on: ``choices`` (each ``{text, to, needs?, effects?, canonical?}``; a choice whose ``needs`` fail is not offered),
``next`` (one scene) or ``end`` (an ending's id). A beat is a ``line`` (``speaker``, optional ``to``, ``text``, and
``audio.direct``'s ``direction`` and ``curve``) or an ``action`` (``who`` acts), with optional ``tells`` (facts the
speaker or actor passes to everyone present), ``uses`` (props in their hand), ``needs`` (``{char: {at, holds, knows}}``),
``effects`` and ``shot`` (``size`` of the previs sizes, ``focal_mm``). Effects: ``move`` ``{char: place}``, ``take``
``{char: prop}`` (from nobody's hand), ``give`` ``[{from, to, prop}]``, ``drop`` ``{char: prop}``, ``learn``
``{char: [facts]}``. ``enter`` moves characters to the scene's place as it opens.

**Continuity** is the ledger of who is where, who holds what and who knows what. The compiler walks the story's state
graph: a state is a scene with the ledger on entering it, so every path through the branches reaches each state it can
and the checks at a state hold for every path that reaches it. Breaks, each named with the scene, the beat, the
subject and one path (the choice texts) that leads there:

- ``NOT_PRESENT`` a speaker, listener, actor, giver or receiver is not at the scene's place;
- ``NOT_HELD`` a prop used, given, dropped or needed is not in that hand;
- ``NOT_KNOWN`` a fact told or needed is not known to that character;
- ``WRONG_PLACE`` a need names a place the character is not at;
- ``HELD_ELSEWHERE`` a prop taken is already in someone's hand;
- ``DEAD_END`` a state where every choice's needs fail (nothing to choose, no ending);
- ``SOFTLOCK`` a state from which no ending can be reached (a loop with no way out), when the walk was complete.

``out/story.ink`` carries the ledger as ink variables (``at_<char>``, ``holds_<char>_<prop>``, ``knows_<char>_<fact>``)
so the choices' needs gate the same way when ``interactive.play`` explores it, and tags each line (``#line:<beat>``,
``#speaker:``, ``#scene:``, ``#ending:``) and each choice (``#choice:<scene>.<k>``) so a playthrough maps back to the
story's beats. Text is escaped, so a line says exactly what the story says.

The **canonical path** (each choice marked ``canonical``, else the first one offered) becomes the film: a previs scene
for ``previs.render`` (``out/previs/scene_NN.json``, at most 16 shots each; figures stand on their place's ``marks``,
facing whom they speak to; a wide shot opens each scene and each line is a shot on its speaker from the listener's
side of the line of action), board panels for ``board.from_previs`` (``out/previs/panels_NN.json``, each panel on its
shot's middle frame, which ``previs.render``'s ``keys`` renders) and the lines for ``audio.direct``
(``out/direction/NN.json``, at most 12 lines each, with each line's voice from the cast). A place with no marks for
the scene's characters gets no previs: its shots are listed as unplaced.

Writes ``out/story.ink``, ``out/paths.json`` (the states, every path up to the limit and its ending, each break),
``out/report.json`` and ``out/metrics.json``: blockers ``continuity`` (no break on any path), ``dead_ends`` (no dead end
or softlock) and ``endings`` (at least one ending reachable); given ``node`` and inkjs, ``ink_compiles`` (inkjs
compiles the script without an error); warnings ``beat_coverage`` (every beat reachable), ``endings_reached`` (every
declared ending) and ``walk_complete`` (the walk was not cut at ``MAX_STATES``).

Standard library only; the tests run it here.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

try:
    from .. import run_record as rr
except ImportError:   # loaded by path (``-I``)
    _spec = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = rr
    _spec.loader.exec_module(rr)

OUT = Path("out")
OP = "story.compile"
TOOL = "render-box story v1"
SCHEMA = "studio.story.v1"
PATHS_SCHEMA = "studio.story_paths.v1"
ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,39}")
MAX_CAST, MAX_PLACES, MAX_PROPS, MAX_FACTS, MAX_SCENES, MAX_BEATS, MAX_CHOICES = 12, 32, 32, 32, 128, 64, 8
MAX_TEXT = 600
#: The state walk stops at this many states, and lists at most this many paths.
MAX_STATES, MAX_PATHS = 5000, 256
#: Each kind of break the walk names, at most this many times.
MAX_BREAKS_EACH = 20
SIZES = ("EWS", "WS", "MWS", "MS", "MCU", "CU", "ECU")
#: Height of frame a shot of each size covers at its subject, metres (the previs size bands' middles).
COVER_M = {"EWS": 12.0, "WS": 3.4, "MWS": 2.2, "MS": 1.3, "MCU": 0.8, "CU": 0.45, "ECU": 0.25}
FPS = 24
RESOLUTION = (960, 540)
SENSOR_MM = 36.0
#: A line's planned length when its curve names no pace: words at this rate, plus a breath.
WORDS_PER_S, BREATH_S, ACTION_S, ESTABLISH_S = 2.6, 0.4, 2.0, 2.0
PROXY_HEIGHT_M, EYE_SHARE = 1.7, 0.93
LINES_PER_DIRECTION, SHOTS_PER_SCENE = 12, 16
VOICES = ("aiden", "dylan", "eric", "ono_anna", "ryan", "serena", "sohee", "uncle_fu", "vivian")
EFFECTS = ("move", "take", "give", "drop", "learn")
BREAKS = ("NOT_PRESENT", "NOT_HELD", "NOT_KNOWN", "WRONG_PLACE", "HELD_ELSEWHERE")
INK_ESCAPE = set('\\{}[]/|~<>-*+=#"')


class StoryFailure(Exception):
    """The story cannot be read: the call fails naming the field."""


def fail(reason: str) -> None:
    raise StoryFailure(reason)


def _need(ok: bool, where: str, what: str) -> None:
    if not ok:
        fail(f"STORY_INVALID {where} {what}")


def _num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _id(v: Any, where: str) -> str:
    _need(isinstance(v, str) and bool(ID_RE.fullmatch(v)), where, "is an id of a letter then [A-Za-z0-9_], 1 to 40")
    return v


def _ids(v: Any, where: str, known: Sequence[str]) -> list[str]:
    _need(isinstance(v, list) and all(isinstance(x, str) and x in known for x in v), where,
          f"lists ids among {sorted(known)[:8]}")
    return list(v)


def _text(v: Any, where: str) -> str:
    _need(isinstance(v, str) and 1 <= len(v.strip()) <= MAX_TEXT and "\n" not in v, where,
          f"is one line of text, 1 to {MAX_TEXT} characters")
    return v.strip()


# -- reading the story ------------------------------------------------------------------------------------------------

def validate(doc: Any) -> dict[str, Any]:
    """The story with its defaults, or ``StoryFailure`` naming the first field that cannot be read."""
    _need(isinstance(doc, dict) and doc.get("schema") == SCHEMA, "schema", f"is {SCHEMA}")
    known = {"schema", "title", "fps", "cast", "places", "props", "facts", "start", "scenes", "resolution"}
    _need(not set(doc) - known, "story", f"has no field {sorted(set(doc) - known)[:1]}")
    fps = doc.get("fps", FPS)
    _need(isinstance(fps, int) and not isinstance(fps, bool) and 1 <= fps <= 120, "fps", "is 1 to 120")
    cast = doc.get("cast")
    _need(isinstance(cast, dict) and 1 <= len(cast) <= MAX_CAST, "cast", f"names 1 to {MAX_CAST} characters")
    chars: dict[str, dict[str, Any]] = {}
    for cid, c in cast.items():
        _id(cid, "cast key")
        _need(isinstance(c, dict), f"cast.{cid}", "is an object")
        _need(not set(c) - {"name", "voice", "design", "figure", "height_m"}, f"cast.{cid}",
              "holds name, voice or design, figure, height_m")
        _need(c.get("voice") is None or c["voice"] in VOICES, f"cast.{cid}.voice", f"is one of {', '.join(VOICES)}")
        _need(not ("voice" in c and "design" in c), f"cast.{cid}", "names a preset voice or a designed one, not both")
        _need(c.get("design") is None or (isinstance(c["design"], str) and 1 <= len(c["design"]) <= 500),
              f"cast.{cid}.design", "is a described voice, at most 500 characters")
        _need(c.get("figure") is None or (isinstance(c["figure"], str) and c["figure"].endswith(".blend")
                                          and not c["figure"].startswith(("/", "-")) and ".." not in c["figure"]),
              f"cast.{cid}.figure", "is human.build's .blend, one of the previs call's inputs")
        _need(_num(c.get("height_m", PROXY_HEIGHT_M)) and 0.3 <= c.get("height_m", PROXY_HEIGHT_M) <= 3,
              f"cast.{cid}.height_m", "is 0.3 to 3 m")
        chars[cid] = {"name": _text(c.get("name", cid), f"cast.{cid}.name"), "voice": c.get("voice"),
                      "design": c.get("design"), "figure": c.get("figure"), "height_m": c.get("height_m", PROXY_HEIGHT_M)}
    places_in = doc.get("places")
    _need(isinstance(places_in, dict) and 1 <= len(places_in) <= MAX_PLACES, "places", f"names 1 to {MAX_PLACES} places")
    places: dict[str, dict[str, Any]] = {}
    for pid, p in places_in.items():
        _id(pid, "places key")
        p = p or {}
        _need(isinstance(p, dict) and not set(p) - {"marks"}, f"places.{pid}", "is {marks: {char: [x, y]}}")
        marks = p.get("marks") or {}
        _need(isinstance(marks, dict) and all(m in chars and isinstance(v, list) and len(v) == 2 and all(map(_num, v))
                                              for m, v in marks.items()), f"places.{pid}.marks",
              "is {a cast id: [x, y] floor metres}")
        places[pid] = {"marks": {m: [float(v[0]), float(v[1])] for m, v in marks.items()}}
    props = doc.get("props", [])
    _need(isinstance(props, list) and len(props) <= MAX_PROPS and len(set(props)) == len(props), "props",
          f"lists at most {MAX_PROPS} distinct ids")
    facts = doc.get("facts", [])
    _need(isinstance(facts, list) and len(facts) <= MAX_FACTS and len(set(facts)) == len(facts), "facts",
          f"lists at most {MAX_FACTS} distinct ids")
    for i, x in enumerate((*props, *facts)):
        _id(x, f"props and facts [{i}]")
    _need(not (set(props) & set(facts)) and not (set(props) | set(facts)) & (set(chars) | set(places)),
          "props", "share no id with facts, cast or places")
    scenes_in = doc.get("scenes")
    _need(isinstance(scenes_in, list) and 1 <= len(scenes_in) <= MAX_SCENES, "scenes", f"lists 1 to {MAX_SCENES}")
    scene_ids = [s.get("id") if isinstance(s, dict) else None for s in scenes_in]
    ctx = {"chars": chars, "places": places, "props": props, "facts": facts, "scenes": scene_ids}
    scenes: dict[str, dict[str, Any]] = {}
    beat_ids: set[str] = set()
    endings: list[str] = []
    for i, s in enumerate(scenes_in):
        where = f"scenes[{i}]"
        _need(isinstance(s, dict), where, "is an object")
        sid = _id(s.get("id"), f"{where}.id")
        _need(sid not in scenes, f"{where}.id", "is unique")
        _need(not set(s) - {"id", "place", "enter", "beats", "choices", "next", "end"}, where,
              "holds id, place, enter, beats and one of choices, next or end")
        _need(s.get("place") in places, f"{where}.place", "names a place")
        enter = _ids(s.get("enter", []), f"{where}.enter", list(chars))
        beats_in = s.get("beats")
        _need(isinstance(beats_in, list) and 1 <= len(beats_in) <= MAX_BEATS, f"{where}.beats",
              f"lists 1 to {MAX_BEATS} beats")
        beats = [_beat(b, f"{sid}.beats[{k}]", ctx) for k, b in enumerate(beats_in)]
        for b in beats:
            _need(b["id"] not in beat_ids, f"{sid}.beats", f"share no id ({b['id']} twice)")
            beat_ids.add(b["id"])
        ways = [k for k in ("choices", "next", "end") if k in s]
        _need(len(ways) == 1, where, "has exactly one of choices, next or end")
        choices: list[dict[str, Any]] = []
        if "choices" in s:
            _need(isinstance(s["choices"], list) and 1 <= len(s["choices"]) <= MAX_CHOICES, f"{where}.choices",
                  f"lists 1 to {MAX_CHOICES} choices")
            for k, c in enumerate(s["choices"]):
                cw = f"{sid}.choices[{k}]"
                _need(isinstance(c, dict) and not set(c) - {"text", "to", "needs", "effects", "canonical"}, cw,
                      "holds text, to, needs, effects, canonical")
                _need(c.get("to") in scene_ids, f"{cw}.to", "names a scene")
                choices.append({"k": k, "text": _text(c.get("text"), f"{cw}.text"), "to": c["to"],
                                "needs": _needs(c.get("needs"), f"{cw}.needs", ctx),
                                "effects": _effects(c.get("effects"), f"{cw}.effects", ctx),
                                "canonical": bool(c.get("canonical", False))})
            _need(sum(c["canonical"] for c in choices) <= 1, f"{where}.choices", "mark at most one canonical")
        if "next" in s:
            _need(s["next"] in scene_ids, f"{where}.next", "names a scene")
        if "end" in s:
            endings.append(_id(s["end"], f"{where}.end"))
        scenes[sid] = {"id": sid, "place": s["place"], "enter": enter, "beats": beats, "choices": choices,
                       "next": s.get("next"), "end": s.get("end")}
    start = doc.get("start")
    _need(isinstance(start, dict) and not set(start) - {"scene", "at", "holds", "knows"}, "start",
          "holds scene, at, holds and knows")
    _need(start.get("scene") in scenes, "start.scene", "names a scene")
    at = start.get("at") or {}
    _need(isinstance(at, dict) and all(c in chars and p in places for c, p in at.items()), "start.at",
          "is {char: place}")
    holds, knows = start.get("holds") or {}, start.get("knows") or {}
    _need(isinstance(holds, dict) and all(c in chars for c in holds), "start.holds", "is {char: [props]}")
    _need(isinstance(knows, dict) and all(c in chars for c in knows), "start.knows", "is {char: [facts]}")
    held: list[str] = []
    for c, ps in holds.items():
        held += _ids(ps, f"start.holds.{c}", props)
    _need(len(held) == len(set(held)), "start.holds", "puts each prop in one hand")
    for c, fs in knows.items():
        _ids(fs, f"start.knows.{c}", facts)
    ledger = {"at": {c: at.get(c) for c in chars}, "holds": {c: sorted(holds.get(c, [])) for c in chars},
              "knows": {c: sorted(knows.get(c, [])) for c in chars}}
    res = doc.get("resolution", list(RESOLUTION))
    _need(isinstance(res, list) and len(res) == 2 and all(isinstance(v, int) and 64 <= v <= 4096 for v in res),
          "resolution", "is [width, height] pixels")
    return {"schema": SCHEMA, "title": str(doc.get("title") or "story")[:200], "fps": fps, "resolution": res,
            "cast": chars, "places": places, "props": list(props), "facts": list(facts), "start_scene": start["scene"],
            "start": ledger, "scenes": scenes, "order": scene_ids, "endings": sorted(set(endings))}


def _needs(v: Any, where: str, ctx: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    if v is None:
        return {}
    _need(isinstance(v, dict) and all(c in ctx["chars"] for c in v), where, "is {char: {at, holds, knows}}")
    out = {}
    for c, n in v.items():
        _need(isinstance(n, dict) and not set(n) - {"at", "holds", "knows"}, f"{where}.{c}", "holds at, holds, knows")
        _need(n.get("at") is None or n["at"] in ctx["places"], f"{where}.{c}.at", "names a place")
        out[c] = {"at": n.get("at"), "holds": _ids(n.get("holds", []), f"{where}.{c}.holds", ctx["props"]),
                  "knows": _ids(n.get("knows", []), f"{where}.{c}.knows", ctx["facts"])}
    return out


def _effects(v: Any, where: str, ctx: Mapping[str, Any]) -> dict[str, Any]:
    if v is None:
        return {}
    _need(isinstance(v, dict) and not set(v) - set(EFFECTS), where, f"holds any of {', '.join(EFFECTS)}")
    chars, out = ctx["chars"], {}
    if "move" in v:
        _need(isinstance(v["move"], dict) and all(c in chars and p in ctx["places"] for c, p in v["move"].items()),
              f"{where}.move", "is {char: place}")
        out["move"] = dict(v["move"])
    for key in ("take", "drop"):
        if key in v:
            _need(isinstance(v[key], dict) and all(c in chars and p in ctx["props"] for c, p in v[key].items()),
                  f"{where}.{key}", "is {char: prop}")
            out[key] = dict(v[key])
    if "give" in v:
        _need(isinstance(v["give"], list) and all(
            isinstance(g, dict) and set(g) == {"from", "to", "prop"} and g["from"] in chars and g["to"] in chars
            and g["from"] != g["to"] and g["prop"] in ctx["props"] for g in v["give"]), f"{where}.give",
            "is [{from, to, prop}]")
        out["give"] = [dict(g) for g in v["give"]]
    if "learn" in v:
        _need(isinstance(v["learn"], dict) and all(c in chars for c in v["learn"]), f"{where}.learn",
              "is {char: [facts]}")
        out["learn"] = {c: _ids(fs, f"{where}.learn.{c}", ctx["facts"]) for c, fs in v["learn"].items()}
    return out


def _beat(b: Any, where: str, ctx: Mapping[str, Any]) -> dict[str, Any]:
    _need(isinstance(b, dict), where, "is an object")
    _need(not set(b) - {"id", "line", "action", "who", "tells", "uses", "needs", "effects", "shot"}, where,
          "holds id, line or action, who, tells, uses, needs, effects, shot")
    bid = _id(b.get("id"), f"{where}.id")
    _need(("line" in b) != ("action" in b), where, "is a line or an action, not both")
    out: dict[str, Any] = {"id": bid, "line": None, "action": None, "who": None}
    if "line" in b:
        line = b["line"]
        _need(isinstance(line, dict) and not set(line) - {"speaker", "to", "text", "direction", "curve"}, f"{where}.line",
              "holds speaker, to, text, direction, curve")
        _need(line.get("speaker") in ctx["chars"], f"{where}.line.speaker", "names a cast id")
        _need(line.get("to") is None or (line["to"] in ctx["chars"] and line["to"] != line["speaker"]),
              f"{where}.line.to", "names another cast id")
        _need(line.get("direction") is None or (isinstance(line["direction"], str) and len(line["direction"]) <= 500),
              f"{where}.line.direction", "is at most 500 characters")
        _need(isinstance(line.get("curve", []), list), f"{where}.line.curve", "is audio.direct's curve keys")
        out["line"] = {"speaker": line["speaker"], "to": line.get("to"), "text": _text(line.get("text"), f"{where}.line.text"),
                       "direction": line.get("direction"), "curve": list(line.get("curve", []))}
        out["who"] = line["speaker"]
    else:
        out["action"] = _text(b["action"], f"{where}.action")
        _need(b.get("who") is None or b["who"] in ctx["chars"], f"{where}.who", "names a cast id")
        out["who"] = b.get("who")
    out["tells"] = _ids(b.get("tells", []), f"{where}.tells", ctx["facts"])
    out["uses"] = _ids(b.get("uses", []), f"{where}.uses", ctx["props"])
    _need(not (out["tells"] or out["uses"]) or out["who"], where, "names who tells or uses")
    out["needs"] = _needs(b.get("needs"), f"{where}.needs", ctx)
    out["effects"] = _effects(b.get("effects"), f"{where}.effects", ctx)
    shot = b.get("shot") or {}
    _need(isinstance(shot, dict) and not set(shot) - {"size", "focal_mm"} and shot.get("size", "MS") in SIZES
          and _num(shot.get("focal_mm", 35)) and 10 <= shot.get("focal_mm", 35) <= 300, f"{where}.shot",
          f"is {{size: one of {', '.join(SIZES)}, focal_mm}}")
    out["shot"] = {"size": shot.get("size", "MCU" if out["line"] else "MS"), "focal_mm": shot.get("focal_mm")}
    return out


# -- the ledger and its checks ----------------------------------------------------------------------------------------

def ledger_key(ledger: Mapping[str, Any]) -> str:
    return json.dumps(ledger, sort_keys=True, separators=(",", ":"))


def _copy(ledger: Mapping[str, Any]) -> dict[str, Any]:
    return {"at": dict(ledger["at"]), "holds": {c: list(v) for c, v in ledger["holds"].items()},
            "knows": {c: list(v) for c, v in ledger["knows"].items()}}


def holder(ledger: Mapping[str, Any], prop: str) -> str | None:
    return next((c for c, ps in ledger["holds"].items() if prop in ps), None)


def needs_met(ledger: Mapping[str, Any], needs: Mapping[str, Any]) -> list[tuple[str, str, str]]:
    """The needs that fail: ``(code, char, subject)``."""
    out = []
    for c, n in needs.items():
        if n.get("at") and ledger["at"].get(c) != n["at"]:
            out.append(("WRONG_PLACE", c, n["at"]))
        out += [("NOT_HELD", c, p) for p in n.get("holds", []) if p not in ledger["holds"][c]]
        out += [("NOT_KNOWN", c, f) for f in n.get("knows", []) if f not in ledger["knows"][c]]
    return out


def apply_effects(ledger: dict[str, Any], effects: Mapping[str, Any], place: str | None) -> list[tuple[str, str, str]]:
    """Apply ``effects`` to ``ledger`` in place; the breaks they make. A give or drop of a prop not in hand, or a take of
    a prop in someone else's, is a break and changes nothing; a give needs both at ``place`` when one is named."""
    breaks = []
    for c, p in (effects.get("take") or {}).items():
        h = holder(ledger, p)
        if h is not None and h != c:
            breaks.append(("HELD_ELSEWHERE", c, p))
        elif h is None:
            ledger["holds"][c] = sorted({*ledger["holds"][c], p})
    for g in effects.get("give") or []:
        if p_missing := g["prop"] not in ledger["holds"][g["from"]]:
            breaks.append(("NOT_HELD", g["from"], g["prop"]))
        for who in (g["from"], g["to"]):
            if place and ledger["at"].get(who) != place:
                breaks.append(("NOT_PRESENT", who, place))
        if not p_missing:
            ledger["holds"][g["from"]] = [p for p in ledger["holds"][g["from"]] if p != g["prop"]]
            ledger["holds"][g["to"]] = sorted({*ledger["holds"][g["to"]], g["prop"]})
    for c, p in (effects.get("drop") or {}).items():
        if p not in ledger["holds"][c]:
            breaks.append(("NOT_HELD", c, p))
        else:
            ledger["holds"][c] = [x for x in ledger["holds"][c] if x != p]
    for c, fs in (effects.get("learn") or {}).items():
        ledger["knows"][c] = sorted({*ledger["knows"][c], *fs})
    for c, p in (effects.get("move") or {}).items():
        ledger["at"][c] = p
    return breaks


def run_beat(ledger: dict[str, Any], beat: Mapping[str, Any], place: str) -> list[tuple[str, str, str]]:
    """Check one beat against the ledger, then apply it; the breaks, ``(code, char, subject)``."""
    breaks = []
    line = beat.get("line")
    who = beat.get("who")
    if line:
        for c in filter(None, (line["speaker"], line.get("to"))):
            if ledger["at"].get(c) != place:
                breaks.append(("NOT_PRESENT", c, place))
    elif who and ledger["at"].get(who) != place:
        breaks.append(("NOT_PRESENT", who, place))
    breaks += needs_met(ledger, beat.get("needs") or {})
    for p in beat.get("uses") or []:
        if p not in ledger["holds"][who]:
            breaks.append(("NOT_HELD", who, p))
    told = []
    for f in beat.get("tells") or []:
        if f not in ledger["knows"][who]:
            breaks.append(("NOT_KNOWN", who, f))
        else:
            told.append(f)
    for c, p in ledger["at"].items():
        if p == place and told:
            ledger["knows"][c] = sorted({*ledger["knows"][c], *told})
    breaks += apply_effects(ledger, beat.get("effects") or {}, place)
    return breaks


def enter_scene(ledger: dict[str, Any], scene: Mapping[str, Any]) -> None:
    for c in scene["enter"]:
        ledger["at"][c] = scene["place"]


def offered(ledger: Mapping[str, Any], scene: Mapping[str, Any]) -> list[dict[str, Any]]:
    return [c for c in scene["choices"] if not needs_met(ledger, c["needs"])]


def walk(story: Mapping[str, Any], max_states: int = MAX_STATES) -> dict[str, Any]:
    """The state graph from the start: each state is ``(scene, ledger on entry)``; its beats are checked and its ways on
    followed. Returns states, edges, breaks (each with one path), dead ends, softlocks, endings and coverage."""
    scenes = story["scenes"]
    start = (story["start_scene"], ledger_key(story["start"]))
    index: dict[tuple[str, str], int] = {start: 0}
    states: list[dict[str, Any]] = [{"scene": start[0], "ledger": _copy(story["start"]), "parent": None, "via": None}]
    edges: dict[int, list[int]] = {}
    labels: dict[tuple[int, int], str] = {}
    breaks: list[dict[str, Any]] = []
    seen_breaks: set[tuple] = set()
    reached_beats: set[str] = set()
    endings: dict[str, int] = {}
    dead: list[int] = []
    queue, truncated = [0], False
    while queue:
        i = queue.pop(0)
        st = states[i]
        scene = scenes[st["scene"]]
        ledger = _copy(st["ledger"])
        enter_scene(ledger, scene)
        for beat in scene["beats"]:
            reached_beats.add(beat["id"])
            for code, who, subject in run_beat(ledger, beat, scene["place"]):
                key = (code, scene["id"], beat["id"], who, subject)
                if key not in seen_breaks:
                    seen_breaks.add(key)
                    breaks.append({"code": code, "scene": scene["id"], "beat": beat["id"], "who": who,
                                   "subject": subject, "state": i})
        st["exit_ledger"] = ledger
        if scene["end"]:
            st["ending"] = scene["end"]
            endings.setdefault(scene["end"], i)
            edges[i] = []
            continue
        ways = []
        if scene["next"]:
            ways.append((None, scene["next"], {}))
        else:
            ways += [(c, c["to"], c["effects"]) for c in offered(ledger, scene)]
        if not ways:
            dead.append(i)
        edges[i] = []
        for choice, to, effects in ways:
            nxt = _copy(ledger)
            for code, who, subject in apply_effects(nxt, effects, scene["place"]):
                key = (code, scene["id"], f"choice{choice['k'] if choice else ''}", who, subject)
                if key not in seen_breaks:
                    seen_breaks.add(key)
                    breaks.append({"code": code, "scene": scene["id"], "beat": None,
                                   "choice": choice["k"] if choice else None, "who": who, "subject": subject, "state": i})
            k = (to, ledger_key(nxt))
            if k not in index:
                if len(states) >= max_states:
                    truncated = True
                    continue
                index[k] = len(states)
                states.append({"scene": to, "ledger": nxt, "parent": i,
                               "via": {"choice": choice["k"], "text": choice["text"]} if choice else {"next": to}})
                queue.append(index[k])
            edges[i].append(index[k])
            labels.setdefault((i, index[k]), f"{scene['id']}:{choice['text']}" if choice else f"{scene['id']}->{to}")
    # Softlocks: states from which no ending is reachable (only claimed when the walk was complete).
    can_end = {i for i, s in enumerate(states) if s.get("ending")}
    grew = True
    while grew:
        grew = False
        for i, outs in edges.items():
            if i not in can_end and any(o in can_end for o in outs):
                can_end.add(i)
                grew = True
    softlocks = [] if truncated else [i for i in range(len(states)) if i not in can_end and i not in dead]
    for b in breaks:
        b["path"] = path_to(states, b.pop("state"))
    all_beats = [b["id"] for sid in story["order"] for b in scenes[sid]["beats"]]
    return {"states": states, "edges": edges, "labels": labels, "breaks": breaks, "dead_ends": dead, "softlocks": softlocks,
            "endings": endings, "truncated": truncated, "reached_beats": reached_beats, "all_beats": all_beats,
            "reached_scenes": sorted({s["scene"] for s in states})}


def path_to(states: Sequence[Mapping[str, Any]], i: int) -> list[str]:
    """The choices taken from the start to state ``i``: ``scene:choice text`` (or ``scene->next``)."""
    out = []
    while states[i]["parent"] is not None:
        parent = states[i]["parent"]
        via = states[i]["via"]
        out.append(f"{states[parent]['scene']}:{via['text']}" if "text" in via else f"{states[parent]['scene']}->{via['next']}")
        i = parent
    return [f"start:{states[0]['scene']}", *reversed(out)]


def paths(walked: Mapping[str, Any], limit: int = MAX_PATHS) -> tuple[list[dict[str, Any]], bool]:
    """Simple paths from the start over the state graph, each ending at an ending, a dead end or a return to a state
    already on it (``loop``); at most ``limit``, and whether more were left."""
    states, edges, labels = walked["states"], walked["edges"], walked["labels"]

    def label(trail: Sequence[int]) -> list[str]:
        return [f"start:{states[0]['scene']}", *(labels[(a, b)] for a, b in zip(trail, trail[1:]))]
    out: list[dict[str, Any]] = []
    more = False
    stack: list[tuple[int, list[int]]] = [(0, [0])]
    while stack:
        i, trail = stack.pop()
        outs = edges.get(i, [])
        end = states[i].get("ending")
        if end or not outs:
            if len(out) >= limit:
                more = True
                break
            out.append({"scenes": [states[j]["scene"] for j in trail], "path": label(trail),
                        "ends": "ending" if end else ("dead_end" if i in walked["dead_ends"] else "cut"),
                        "ending": end})
            continue
        for o in reversed(outs):
            if o in trail:
                if len(out) >= limit:
                    more = True
                    break
                out.append({"scenes": [states[j]["scene"] for j in (*trail, o)],
                            "path": [*label(trail), f"{labels[(i, o)]} (loop)"], "ends": "loop",
                            "ending": None})
            else:
                stack.append((o, [*trail, o]))
    return out, more


def canonical(story: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The film's path: from the start, each scene's canonical choice (else the first offered), until an ending, a dead
    end or a scene seen with the same ledger. Each step is ``{scene, beats, ledger_in}``."""
    scenes = story["scenes"]
    ledger, sid, seen, out = _copy(story["start"]), story["start_scene"], set(), []
    while sid is not None and (sid, ledger_key(ledger)) not in seen:
        seen.add((sid, ledger_key(ledger)))
        scene = scenes[sid]
        enter_scene(ledger, scene)
        out.append({"scene": sid, "ledger_in": _copy(ledger)})
        for beat in scene["beats"]:
            run_beat(ledger, beat, scene["place"])
        if scene["end"]:
            break
        if scene["next"]:
            sid = scene["next"]
            continue
        choices = offered(ledger, scene)
        pick = next((c for c in choices if c["canonical"]), choices[0] if choices else None)
        if pick is None:
            break
        apply_effects(ledger, pick["effects"], scene["place"])
        sid = pick["to"]
    return out


# -- ink ---------------------------------------------------------------------------------------------------------------

def ink_text(s: str) -> str:
    """``s`` with every character ink reads as syntax escaped, so the line plays exactly as written."""
    return "".join(f"\\{ch}" if ch in INK_ESCAPE else ch for ch in s)


def _assign(effects: Mapping[str, Any], story: Mapping[str, Any]) -> list[str]:
    lines = []
    for c, p in (effects.get("take") or {}).items():
        lines += [f"~ holds_{o}_{p} = false" for o in story["cast"] if o != c] + [f"~ holds_{c}_{p} = true"]
    for g in effects.get("give") or []:
        lines += [f"~ holds_{g['from']}_{g['prop']} = false", f"~ holds_{g['to']}_{g['prop']} = true"]
    for c, p in (effects.get("drop") or {}).items():
        lines.append(f"~ holds_{c}_{p} = false")
    for c, fs in (effects.get("learn") or {}).items():
        lines += [f"~ knows_{c}_{f} = true" for f in fs]
    for c, p in (effects.get("move") or {}).items():
        lines.append(f'~ at_{c} = "{p}"')
    return lines


def _condition(needs: Mapping[str, Any]) -> str:
    parts = []
    for c, n in needs.items():
        if n.get("at"):
            parts.append(f'at_{c} == "{n["at"]}"')
        parts += [f"holds_{c}_{p}" for p in n.get("holds", [])]
        parts += [f"knows_{c}_{f}" for f in n.get("knows", [])]
    return " and ".join(parts)


def to_ink(story: Mapping[str, Any]) -> str:
    """The story as an ink script: the ledger as variables, a knot per scene, tagged lines and gated choices."""
    cast, start = story["cast"], story["start"]
    out = [f"// {story['title']}: compiled by {TOOL} from {SCHEMA}. Edit the story, not this file.", ""]
    for c in cast:
        place = start["at"].get(c)
        out.append(f'VAR at_{c} = "{place or ""}"')
        out += [f"VAR holds_{c}_{p} = {'true' if p in start['holds'][c] else 'false'}" for p in story["props"]]
        out += [f"VAR knows_{c}_{f} = {'true' if f in start['knows'][c] else 'false'}" for f in story["facts"]]
    out += ["", f"-> {story['start_scene']}", ""]
    for sid in story["order"]:
        scene = story["scenes"][sid]
        out.append(f"=== {sid} ===")
        out += [f'~ at_{c} = "{scene["place"]}"' for c in scene["enter"]]
        for k, beat in enumerate(scene["beats"]):
            tags = [f"line:{beat['id']}"]
            if k == 0:
                tags += [f"scene:{sid}", f"place:{scene['place']}"]
            if beat["line"]:
                line = beat["line"]
                tags.append(f"speaker:{line['speaker']}")
                if line.get("to"):
                    tags.append(f"to:{line['to']}")
                text = f"{ink_text(cast[line['speaker']]['name'])}: {ink_text(line['text'])}"
            else:
                text = ink_text(beat["action"])
                tags.append("action")
            tags += [f"shot:{beat['shot']['size']}"]
            if scene["end"] and k == len(scene["beats"]) - 1:
                tags.append(f"ending:{scene['end']}")
            told = beat["tells"]
            if told:
                tags += [f"tells:{f}" for f in told]
            out.append(f"{text} {' '.join('#' + t for t in tags)}")
            if told:
                for c in cast:
                    out += [f'{{ at_{c} == "{scene["place"]}":'] + [f"    ~ knows_{c}_{f} = true" for f in told] + ["}"]
            out += _assign(beat["effects"], story)
        if scene["end"]:
            out.append("-> END")
        elif scene["next"]:
            out.append(f"-> {scene['next']}")
        else:
            for c in scene["choices"]:
                cond = _condition(c["needs"])
                out.append(f"+ {'{' + cond + '} ' if cond else ''}[{ink_text(c['text'])} #choice:{sid}.{c['k']}]")
                out += [f"  {a}" for a in _assign(c["effects"], story)]
                out.append(f"  -> {c['to']}")
        out.append("")
    return "\n".join(out)


# -- previs, panels and direction for the canonical path ---------------------------------------------------------------

def _line_seconds(line: Mapping[str, Any]) -> float:
    words = len(line["text"].split())
    paces = [k["pace_wps"] for k in line.get("curve", []) if isinstance(k, dict) and _num(k.get("pace_wps"))]
    pauses = sum(k["pause_s"] for k in line.get("curve", []) if isinstance(k, dict) and _num(k.get("pause_s")))
    rate = sum(paces) / len(paces) if paces else WORDS_PER_S
    return words / max(rate, 0.5) + pauses + BREATH_S


def _facing(a: Sequence[float], b: Sequence[float]) -> float:
    return round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 3)


def _unit(v: Sequence[float]) -> list[float]:
    n = math.hypot(v[0], v[1])
    return [v[0] / n, v[1] / n] if n > 1e-9 else [1.0, 0.0]


def shot_camera(subject: Sequence[float], other: Sequence[float] | None, line: Sequence[Sequence[float]] | None,
                size: str, focal: float, eye_z: float, aspect: float) -> dict[str, Any]:
    """A camera framing ``subject`` at ``size`` from the A side of ``line`` (left of it seen from its first point),
    over ``other``'s shoulder when there is one."""
    sensor_v = SENSOR_MM / aspect
    d = max(0.6, COVER_M[size] * focal / sensor_v)
    if line:
        u = _unit([line[1][0] - line[0][0], line[1][1] - line[0][1]])
        n = [-u[1], u[0]]
    else:
        n, u = [0.0, -1.0], [1.0, 0.0]
    if other is not None:
        to = _unit([other[0] - subject[0], other[1] - subject[1]])
        pos = [subject[0] + to[0] * d + n[0] * 0.35 * d, subject[1] + to[1] * d + n[1] * 0.35 * d]
    else:
        pos = [subject[0] + n[0] * d, subject[1] + n[1] * d]
    if line:   # keep the camera on side A however the pair stands
        ax, ay = line[0]
        side = u[0] * (pos[1] - ay) - u[1] * (pos[0] - ax)
        if side <= 0.1:
            pos = [pos[0] + n[0] * (0.1 - side + 0.3), pos[1] + n[1] * (0.1 - side + 0.3)]
    z = eye_z if size not in ("EWS", "WS") else eye_z + 0.1
    return {"focal_mm": focal, "sensor_mm": SENSOR_MM, "shutter_deg": 180, "ease": "smooth",
            "keys": [{"f": 0, "location": [round(pos[0], 4), round(pos[1], 4), round(z, 4)],
                      "look_at": [round(subject[0], 4), round(subject[1], 4), round(eye_z, 4)]}]}


def film(story: Mapping[str, Any], steps: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The canonical path as shots: each scene opens on a wide shot, then one shot per beat. Shots are grouped into
    previs scene files of at most ``SHOTS_PER_SCENE``; a story scene whose place has no marks for its characters is
    listed in ``unplaced``."""
    fps, (w, h) = story["fps"], story["resolution"]
    aspect = w / h
    groups: list[dict[str, Any]] = []
    lines: list[dict[str, Any]] = []
    unplaced: list[str] = []
    for n, step in enumerate(steps):
        scene = story["scenes"][step["scene"]]
        place = story["places"][scene["place"]]
        present = [c for c, p in step["ledger_in"]["at"].items() if p == scene["place"]]
        for beat in scene["beats"]:
            if beat["line"]:
                lines.append({"beat": beat["id"], "scene": scene["id"], "line": beat["line"]})
        marks = place["marks"]
        cast_here = sorted({c for c in present} | {b["who"] for b in scene["beats"] if b["who"]}
                           | {b["line"]["to"] for b in scene["beats"] if b["line"] and b["line"].get("to")})
        if not cast_here or any(c not in marks for c in cast_here):
            unplaced.append(scene["id"])
            continue
        tag = f"{scene['id']}_{n}"
        pts = [marks[c] for c in cast_here]
        line = [marks[cast_here[0]], marks[cast_here[1]]] if len(cast_here) > 1 and \
            math.dist(marks[cast_here[0]], marks[cast_here[1]]) > 1e-3 else None
        figures = []
        for c in cast_here:
            others = [marks[o] for o in cast_here if o != c]
            spoken = next((b["line"]["to"] for b in scene["beats"] if b["line"] and b["line"]["speaker"] == c
                           and b["line"].get("to")), None)
            target = marks[spoken] if spoken else (others[0] if others else [marks[c][0] + 1, marks[c][1]])
            cast = story["cast"][c]
            fig = {"id": c, "height_m": cast["height_m"],
                   "keys": [{"f": 0, "location": [marks[c][0], marks[c][1], 0], "facing_deg": _facing(marks[c], target)}]}
            if cast["figure"]:
                fig["figure"] = cast["figure"]
            figures.append(fig)
        shots = []
        centre = [sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)]
        spread = max((math.dist(p, centre) for p in pts), default=0.0)
        eye = max(story["cast"][c]["height_m"] for c in cast_here) * EYE_SHARE
        cues: list[tuple[str, Mapping[str, Any] | None, float]] = [("establish", None, ESTABLISH_S)]
        cues += [("beat", b, _line_seconds(b["line"]) if b["line"] else ACTION_S) for b in scene["beats"]]
        for kind, beat, seconds in cues:
            frames = max(1, round(seconds * fps))
            if kind == "establish":
                size = "WS" if spread < 2.5 else "EWS"
                subject, other, subjects, looks, focal = centre, None, cast_here, [], 28.0
                cam = shot_camera(subject, other, line, size, focal, eye * 0.8, aspect)
                cam["keys"][0]["location"][2] = round(eye + 0.1, 4)
                sid, beat_id = f"{tag}_W", None
            else:
                who = beat["who"] or cast_here[0]
                to = beat["line"].get("to") if beat["line"] else None
                size, focal = beat["shot"]["size"], beat["shot"]["focal_mm"] or (50.0 if beat["shot"]["size"] in
                                                                                ("CU", "ECU") else 35.0)
                subject = marks[who]
                other = marks[to] if to else None
                subjects = [who]
                looks = [{"who": who, "at": to}] if to else []
                cam = shot_camera(subject, other, line, size, focal,
                                  story["cast"][who]["height_m"] * EYE_SHARE, aspect)
                sid, beat_id = f"{tag}_{beat['id']}", beat["id"]
            shots.append({"id": sid, "scene": tag, "size": size, "axis_side": "A" if line else None,
                          "subjects": subjects, "looks": looks, "camera": cam, "frames": frames, "beat": beat_id})
        groups.append({"tag": tag, "scene": scene["id"], "line_of_action": line, "figures": figures, "shots": shots})
    return {"groups": groups, "lines": lines, "unplaced": unplaced}


def previs_files(story: Mapping[str, Any], shot_list: Mapping[str, Any]) -> list[dict[str, Any]]:
    """``[{scene, panels}]``: previs scene documents of at most ``SHOTS_PER_SCENE`` shots (a story scene never split
    across two unless it alone has more) and their board panels."""
    fps = story["fps"]
    batches: list[list[Mapping[str, Any]]] = [[]]
    for g in shot_list["groups"]:
        for k in range(0, len(g["shots"]), SHOTS_PER_SCENE):
            part = {**g, "shots": g["shots"][k:k + SHOTS_PER_SCENE]}
            if sum(len(x["shots"]) for x in batches[-1]) + len(part["shots"]) > SHOTS_PER_SCENE:
                batches.append([])
            batches[-1].append(part)
    out = []
    for batch in (b for b in batches if b):
        figures: dict[str, dict[str, Any]] = {}
        shots, panels, frame = [], [], 0
        for g in batch:
            for fig in g["figures"]:   # a figure's later scene adds a key where that scene starts
                key = {**fig["keys"][0], "f": frame}
                if fig["id"] in figures:
                    figures[fig["id"]]["keys"].append(key)
                else:
                    figures[fig["id"]] = {**fig, "keys": [key]}
            for s in g["shots"]:
                f_in, f_out = frame, frame + s["frames"] - 1
                cam = {**s["camera"], "keys": [{**k, "f": f_in} for k in s["camera"]["keys"]],
                       "focus_on": s["subjects"][0] if s["beat"] else None}
                if cam["focus_on"] is None:
                    cam.pop("focus_on")
                row = {"id": s["id"], "scene": s["scene"], "frame_in": f_in, "frame_out": f_out, "size": s["size"],
                       "subjects": s["subjects"], "looks": s["looks"], "camera": cam}
                if s["axis_side"]:
                    row["axis_side"] = s["axis_side"]
                shots.append(row)
                panel = {"id": f"p_{s['id']}", "camera_ref": {"shot": s["id"], "frame": (f_in + f_out) // 2},
                         "duration_frames": s["frames"], "action": ""}
                beat = _beat_by_id(story, s["beat"]) if s["beat"] else None
                if beat and beat["line"]:
                    panel["dialogue"] = [{"id": beat["id"], "speaker": beat["line"]["speaker"],
                                          "text": beat["line"]["text"], "start": 0}]
                elif beat:
                    panel["action"] = beat["action"]
                else:
                    panel["action"] = f"{g['scene']}: {', '.join(f['id'] for f in g['figures'])}"
                panels.append(panel)
                frame = f_out + 1
        for fig in figures.values():   # keys in order, one per frame
            fig["keys"] = sorted({k["f"]: k for k in fig["keys"]}.values(), key=lambda k: k["f"])
        scene_doc = {"schema": "render.previs_scene.v1", "fps": fps, "resolution": list(story["resolution"]),
                     "set": [{"id": "floor", "kind": "plane", "location": [0, 0, 0], "size": [40, 40, 0]}],
                     "figures": list(figures.values()),
                     "lights": [{"id": "key", "kind": "sun", "location": [4, -6, 8], "aim": [0, 0, 0], "energy": 3}],
                     "scenes": {g["tag"]: ({"line_of_action": g["line_of_action"]} if g["line_of_action"] else {})
                                for g in batch},
                     "shots": shots}
        out.append({"scene": scene_doc, "panels": {"schema": "studio.panels.v1", "fps": fps, "panels": panels}})
    return out


def _beat_by_id(story: Mapping[str, Any], bid: str) -> dict[str, Any] | None:
    return next((b for s in story["scenes"].values() for b in s["beats"] if b["id"] == bid), None)


def directions(story: Mapping[str, Any], lines: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The canonical path's lines as ``studio.direction.v1`` documents of at most ``LINES_PER_DIRECTION`` lines."""
    rows = []
    for item in lines:
        line, cast = item["line"], story["cast"][item["line"]["speaker"]]
        row = {"id": item["beat"], "speaker": line["speaker"], "text": line["text"]}
        if cast["voice"]:
            row["voice"] = cast["voice"]
        elif cast["design"]:
            row["design"] = cast["design"]
        if line.get("direction"):
            row["direction"] = line["direction"]
        if line.get("curve"):
            row["curve"] = line["curve"]
        rows.append(row)
    return [{"kind": "studio.direction.v1", "fps": story["fps"], "lines": rows[k:k + LINES_PER_DIRECTION]}
            for k in range(0, len(rows), LINES_PER_DIRECTION)]


# -- the check and the verb ---------------------------------------------------------------------------------------------

def story_checks(story: Mapping[str, Any], walked: Mapping[str, Any], ink: Mapping[str, Any] | None
                 ) -> tuple[list[dict[str, Any]], dict[str, float]]:
    breaks = walked["breaks"]
    by_code: dict[str, list[dict[str, Any]]] = {}
    for b in breaks:
        by_code.setdefault(b["code"], []).append(b)
    where = [{**b, "t0": 0, "t1": 0} for code in BREAKS for b in by_code.get(code, [])[:MAX_BREAKS_EACH]]
    checks = [rr.check("continuity", "blocker", "fail" if breaks else "pass", len(breaks), 0, tool=TOOL, where=where,
                       reason=", ".join(f"{len(v)} {k}" for k, v in sorted(by_code.items())) or None)]
    stuck = [{"code": "DEAD_END", "scene": walked["states"][i]["scene"], "path": path_to(walked["states"], i),
              "t0": 0, "t1": 0} for i in walked["dead_ends"][:MAX_BREAKS_EACH]]
    stuck += [{"code": "SOFTLOCK", "scene": walked["states"][i]["scene"], "path": path_to(walked["states"], i),
               "t0": 0, "t1": 0} for i in walked["softlocks"][:MAX_BREAKS_EACH]]
    n_stuck = len(walked["dead_ends"]) + len(walked["softlocks"])
    checks.append(rr.check("dead_ends", "blocker", "fail" if n_stuck else "pass", n_stuck, 0, tool=TOOL, where=stuck))
    checks.append(rr.check("endings", "blocker", "pass" if walked["endings"] else "fail", len(walked["endings"]), 1,
                           tool=TOOL, reason=None if walked["endings"] else "no ending is reachable from the start"))
    if ink is None:
        checks.append(rr.check("ink_compiles", "blocker", "not_applicable", None, 0, tool=TOOL,
                               reason="no inkjs on this host: the script was written, not compiled"))
    elif ink.get("ok"):
        checks.append(rr.check("ink_compiles", "blocker", "pass", 0, 0, tool="inkjs"))
    else:
        checks.append(rr.check("ink_compiles", "blocker", "fail", len(ink.get("errors") or [1]), 0, tool="inkjs",
                               reason="; ".join(map(str, ink.get("errors") or [ink.get("reason", "it did not run")]))[:500]))
    unreached = [b for b in walked["all_beats"] if b not in walked["reached_beats"]]
    share = 1 - len(unreached) / max(1, len(walked["all_beats"]))
    checks.append(rr.check("beat_coverage", "warning", "fail" if unreached else "pass", round(share, 4), 1.0, tool=TOOL,
                           reason=f"never reached: {', '.join(unreached[:20])}" if unreached else None))
    missing = [e for e in story["endings"] if e not in walked["endings"]]
    checks.append(rr.check("endings_reached", "warning", "fail" if missing else "pass",
                           len(story["endings"]) - len(missing), len(story["endings"]), tool=TOOL,
                           reason=f"never reached: {', '.join(missing)}" if missing else None))
    checks.append(rr.check("walk_complete", "warning", "fail" if walked["truncated"] else "pass",
                           len(walked["states"]), MAX_STATES, tool=TOOL,
                           reason="the walk stopped at the state limit; softlocks were not looked for"
                           if walked["truncated"] else None))
    return checks, {"beat_coverage": share}


def ink_compile(ink_path: Path, tools: Mapping[str, Any]) -> dict[str, Any] | None:
    """inkjs compiles ``ink_path`` (``ink_play.mjs compile``), or None when this host has no node or inkjs."""
    node, inkjs = tools.get("node"), tools.get("inkjs")
    if not node or not inkjs or not Path(node).exists() or not Path(inkjs).exists():
        return None
    driver = Path(__file__).with_name("ink_play.mjs")
    run = subprocess.run([node, str(driver), "compile", str(ink_path)], capture_output=True, text=True, timeout=120,
                         env={**os.environ, "INKJS": str(inkjs)})
    try:
        doc = json.loads(run.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"ok": False, "reason": (run.stderr or run.stdout)[-500:] or f"exit {run.returncode}"}
    return {"ok": bool(doc.get("ok")), "errors": doc.get("errors") or [], "warnings": doc.get("warnings") or []}


def compile_story(story_doc: Any, out: Path, tools: Mapping[str, Any] | None = None,
                  inputs: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Every output of ``story.compile`` under ``out``; returns the metrics document."""
    story = validate(story_doc)
    out.mkdir(parents=True, exist_ok=True)
    walked = walk(story)
    listed, more = paths(walked)
    (out / "story.ink").write_text(to_ink(story))
    ink = ink_compile(out / "story.ink", tools or {})
    steps = canonical(story)
    shot_list = film(story, steps)
    written = ["story.ink"]
    files = previs_files(story, shot_list)
    if files:
        (out / "previs").mkdir(exist_ok=True)
    for n, f in enumerate(files, 1):
        for key, name in (("scene", f"previs/scene_{n:02d}.json"), ("panels", f"previs/panels_{n:02d}.json")):
            (out / name).write_text(json.dumps(f[key], indent=1) + "\n")
            written.append(name)
    lines = directions(story, shot_list["lines"])
    if lines:
        (out / "direction").mkdir(exist_ok=True)
    for n, d in enumerate(lines, 1):
        name = f"direction/{n:02d}.json"
        (out / name).write_text(json.dumps(d, indent=1) + "\n")
        written.append(name)
    paths_doc = {"schema": PATHS_SCHEMA, "states": len(walked["states"]), "truncated": walked["truncated"],
                 "endings": {e: path_to(walked["states"], i) for e, i in sorted(walked["endings"].items())},
                 "paths": listed, "paths_more": more, "breaks": walked["breaks"],
                 "dead_ends": [path_to(walked["states"], i) for i in walked["dead_ends"]],
                 "softlocks": [path_to(walked["states"], i) for i in walked["softlocks"]],
                 "canonical": [s["scene"] for s in steps]}
    (out / "paths.json").write_text(json.dumps(paths_doc, indent=1) + "\n")
    written.append("paths.json")
    report = {"schema": "studio.story_report.v1", "title": story["title"], "scenes": len(story["scenes"]),
              "beats": len(walked["all_beats"]), "states": len(walked["states"]), "paths": len(listed),
              "endings": sorted(walked["endings"]), "canonical": paths_doc["canonical"],
              "shots": sum(len(g["shots"]) for g in shot_list["groups"]), "lines": len(shot_list["lines"]),
              "unplaced": shot_list["unplaced"], "ink": ink, "files": [*written, "report.json", "metrics.json"]}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    checks, quality = story_checks(story, walked, ink)
    thresholds = {"max_states": MAX_STATES, "max_paths": MAX_PATHS, "words_per_s": WORDS_PER_S}
    return write_metrics(out, checks, quality, thresholds, inputs or {},
                         extra={"title": story["title"], "states": len(walked["states"]), "paths": len(listed)})


def code_digest() -> str:
    h = hashlib.sha256()
    for path in (Path(__file__), Path(rr.__file__)):
        h.update(path.read_bytes())
    return h.hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_metrics(out: Path, checks: Sequence[Mapping[str, Any]], quality: Mapping[str, float],
                  thresholds: Mapping[str, Any], inputs: Mapping[str, str], op: str = OP,
                  extra: Mapping[str, Any] | None = None, digest: str | None = None) -> dict[str, Any]:
    """``out/metrics.json`` (and its copy and a ``measure.scored`` event in the op's own folder, ``RENDER_OP_RUN``)."""
    doc = rr.metrics_doc(op, inputs=inputs, thresholds=thresholds, checks=checks, code_digest=digest or code_digest(),
                         quality=quality, extra=extra)
    problems = rr.metrics_problems(doc)
    if problems:
        fail(f"the report breaks its rules: {problems[0]}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (out / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
        rows = [rr.event(0, "measure.scored", op, {"score": doc["score"], "verdict": doc["verdict"]})]
        (Path(folder) / "events.jsonl").write_text(rr.events_text(rows))
    return doc


def verb_story_compile(spec: Mapping[str, Any]) -> dict[str, Any]:
    """``tool_run.py story_compile``: ``params.story`` (one of the call's inputs) compiled into ``out/``."""
    name = spec["params"].get("story")
    if not isinstance(name, str) or name not in spec.get("inputs", []):
        fail("BAD_INPUT params.story names the story .json among the call's inputs")
    try:
        doc = json.loads(Path(name).read_text())
    except (OSError, ValueError) as e:
        fail(f"STORY_INVALID the story is not JSON: {e}")
    return compile_story(doc, OUT, spec.get("tools") or {}, {"story": sha256_file(name)})
