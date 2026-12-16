"""``interactive.play``: a compiled ink story, a small Godot game or a web build played headless by a scripted, random or
exploring policy, and scored for coverage, dead ends, softlocks, determinism and continuity.

Three drivers, each beside this file, report what they saw; this module reads their reports and scores them, so the
analysis is the same code here and on the machine and the tests run it on synthetic reports:

- **ink** (``ink_play.mjs``, inkjs, MIT): ``.ink`` source (compiled by inkjs) or compiled ``.ink.json``. Policy
  ``explore`` (the default) walks every state breadth first, restoring saved states, up to ``max_states``; ``script``
  plays ``input_script.choices`` (indices or choice texts); ``random`` plays ``runs`` seeded playthroughs. A state is the
  story's saved state with its turn counters dropped and each visit count capped at 3, so a loop comes back to a state
  already seen. The report is the state graph: each state's lines and tags, the choice that led to it, the choices it
  offers, whether it ended (``-> END`` or ``-> DONE``) or ran out of content or raised an error, and the knots.
- **godot** (``godot_play.gd``, Godot 4.7 headless, MIT): a zip of a project folder (``project.godot`` inside) or an
  exported ``.pck``. The driver is the main loop (``--script``): it loads the game's main scene, presses the input
  script's actions on their ticks (or seeded random actions from the game's input map), steps the physics clock at the
  script's ``fps`` (``--fixed-fps``), and writes one line a tick: the tick and the hash of the game's state (a node in
  group ``render_state`` with ``get_state()``, else every 2D and 3D node's position).
- **web** (``web_play.mjs``, the image's Chrome through the puppeteer in its HyperFrames install, Apache-2.0): a zip of
  a web build. ``Math.random`` is seeded and ``Date.now`` and ``performance.now`` follow the player's clock. Drive
  ``game`` (the default): ``index.html`` exposes ``window.__game = {step(dt), sendAction(name, down), getState(),
  actions}`` and only ``step`` moves time. Drive ``page`` (the map's ``web.play``, which is this engine, not a second
  op): any page, driven by ``steps`` on its DOM; its ``setTimeout``, ``setInterval`` and ``requestAnimationFrame`` run
  on the player's clock (each tick fires what falls due in its 1/fps, then one frame), CSS transitions and animations
  are cut to their end state, only ``file:``, ``data:`` and ``blob:`` requests load, and the state is the document's
  hash, scroll, title and focus. In either drive, ``dom`` assertions read the DOM at their ticks and ``checkpoints``
  take screenshots (``out/checkpoints/<name>.png``), each diffed against its ``reference`` PNG.

Godot and web runs are played twice from the same seed; the two hash rows must agree, and the first tick where they do
not is named (determinism). The input script (``studio.input_script.v1``)::

    {"schema": "studio.input_script.v1", "fps": 60, "ticks": 600, "stall_ticks": 240,
     "choices": [0, "Ben opens the door"],                                  (ink: the script policy's choices)
     "inputs": [{"tick": 30, "action": "jump", "down": true}, {"tick": 34, "action": "jump", "down": false}],
     "milestones": [{"name": "got_key", "key": "player.keys", "at_least": 1}, {"name": "won", "key": "won", "equals": true}],
     "goal": "won",
     "assertions": [{"tick": 0, "key": "player.lives", "equals": 3}]}

Keys are dot paths into the state ``getState()`` or ``get_state()`` returns. A web page's script adds::

     "drive": "page", "viewport": [1280, 720],
     "steps": [{"tick": 5, "do": "click", "selector": "#buy"}, {"tick": 6, "do": "type", "selector": "#q", "text": "hi"},
               {"tick": 7, "do": "press", "key": "Enter"}, {"tick": 8, "do": "hover", "selector": "nav a"},
               {"tick": 9, "do": "select", "selector": "#size", "value": "m"}, {"tick": 10, "do": "scroll", "dx": 0, "dy": 600}],
     "dom": [{"tick": 30, "selector": "#cart .count", "text": "1"}, {"tick": 30, "selector": ".error", "count": 0},
             {"tick": 30, "selector": "#buy", "visible": false}, {"tick": 30, "selector": "#q", "attr": "aria-invalid", "value": "false"},
             {"tick": 30, "selector": "h1", "contains": "Thank"}],
     "checkpoints": [{"tick": 30, "name": "after_buy", "reference": "after_buy.png", "max_mismatch": 0.01}]

A step that cannot run (no such element) is that tick's runtime error.

**Scores** (``out/metrics.json``): ink blockers ``dead_ends`` (no state that ran out of content or raised a runtime
error), ``softlocks`` (no state from which no ending can be reached; measured only when the walk was complete),
``endings`` (at least one ending reached) and, given ``story`` (the ``studio.story.v1`` it was compiled from),
``continuity`` (the story's ledger replayed along every explored path by the lines' and choices' tags, with no break);
warnings ``knot_coverage`` and ``walk_complete``. Game blockers ``determinism``, ``softlocks`` (no stretch of
``stall_ticks`` with inputs going in and the state unchanged), ``assertions``, and ``goal`` when the script names one;
``dom_assertions`` (every DOM assertion holds at its tick) and ``reference_diff`` (every checkpoint with a reference
is its size and differs in at most ``max_mismatch`` of its pixels by more than 16 of 255) when the script has them;
warnings ``milestones`` (share reached) and ``state_coverage`` (distinct states over ticks). Writes ``out/play.json``
(the scored summary), ``out/play_log.jsonl`` (one row per ink state or game tick) and ``out/metrics.json``.

Standard library only.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any, Mapping, Sequence

try:
    from . import story as sm
except ImportError:   # loaded by path (``-I``)
    _spec = importlib.util.spec_from_file_location("render_story", Path(__file__).resolve().parent / "story.py")
    sm = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = sm
    _spec.loader.exec_module(sm)

rr = sm.rr
OP = "interactive.play"
TOOL = "render-box play v1"
SCRIPT_SCHEMA = "studio.input_script.v1"
ENGINES = ("ink", "godot", "web")
POLICIES = ("explore", "script", "random")
MAX_STATES, MAX_RUNS, MAX_STEPS = 2000, 64, 400
FPS, TICKS, STALL_TICKS, MAX_TICKS = 60, 600, 240, 36000
#: Runtime messages inkjs gives a story that runs off its end without ``-> END`` or ``-> DONE``.
RAN_OUT = "ran out of content"
DRIVERS = {"ink": "ink_play.mjs", "godot": "godot_play.gd", "web": "web_play.mjs"}
MAX_ZIP_FILES, MAX_ZIP_BYTES = 4000, 512 << 20
#: A web build is driven as a game (``window.__game``) or as a page (``steps`` on its DOM, the page's own timers and
#: animation frames run by the player's clock).
DRIVES = ("game", "page")
VIEWPORT = (1280, 720)
MAX_PAGE_STEPS, MAX_CHECKPOINTS, MAX_TEXT = 1000, 32, 2000
#: A page step's own fields beside ``tick`` and ``do``.
STEP_FIELDS = {"click": ("selector",), "hover": ("selector",), "type": ("selector", "text"), "press": ("key",),
               "select": ("selector", "value"), "scroll": ("dx", "dy")}
#: A DOM assertion tests the first match's text (whitespace collapsed), a part of it, whether it is shown, an
#: attribute's value, or how many elements match.
DOM_TESTS = ("count", "text", "contains", "visible", "attr")
#: A checkpoint fails its reference when more than this share of pixels differ by more than ``PIXEL_TOLERANCE`` (of
#: 255) in any channel, or the sizes differ.
MAX_MISMATCH, PIXEL_TOLERANCE = 0.01, 16
CHECKPOINT_NAME = re.compile(r"[a-z0-9_]{1,40}")


class PlayFailure(Exception):
    """The call cannot be played: it fails naming why."""


class PlayAbsent(Exception):
    """The engine is not on this host: the op is refused as not in the image."""


def fail(reason: str) -> None:
    raise PlayFailure(reason)


# -- the input script ----------------------------------------------------------------------------------------------------

def read_script(doc: Any) -> dict[str, Any]:
    """The input script with its defaults, or ``PlayFailure`` naming the field."""
    if doc is None:
        doc = {"schema": SCRIPT_SCHEMA}
    if not isinstance(doc, dict) or doc.get("schema", SCRIPT_SCHEMA) != SCRIPT_SCHEMA:
        fail(f"BAD_INPUT the input script is a {SCRIPT_SCHEMA} object")
    known = {"schema", "fps", "ticks", "stall_ticks", "choices", "inputs", "milestones", "goal", "assertions", "hold_ticks",
             "drive", "viewport", "steps", "dom", "checkpoints"}
    if set(doc) - known:
        fail(f"BAD_INPUT the input script has no field {sorted(set(doc) - known)[0]}")
    fps, ticks = doc.get("fps", FPS), doc.get("ticks", TICKS)
    stall, hold = doc.get("stall_ticks", STALL_TICKS), doc.get("hold_ticks", 12)
    for name, value, low, high in (("fps", fps, 1, 240), ("ticks", ticks, 1, MAX_TICKS),
                                   ("stall_ticks", stall, 2, MAX_TICKS), ("hold_ticks", hold, 1, 600)):
        if not isinstance(value, int) or isinstance(value, bool) or not low <= value <= high:
            fail(f"BAD_INPUT the input script's {name} is a whole number from {low} to {high}")
    choices = doc.get("choices", [])
    if not isinstance(choices, list) or len(choices) > MAX_STEPS or not all(
            (isinstance(c, int) and not isinstance(c, bool) and c >= 0) or (isinstance(c, str) and c) for c in choices):
        fail(f"BAD_INPUT choices lists at most {MAX_STEPS} choice indices or texts")
    inputs = doc.get("inputs", [])
    if not isinstance(inputs, list) or len(inputs) > 10000 or not all(
            isinstance(r, dict) and set(r) <= {"tick", "action", "down"} and isinstance(r.get("tick"), int)
            and 0 <= r["tick"] < ticks and isinstance(r.get("action"), str) and 0 < len(r["action"]) <= 64
            and isinstance(r.get("down", True), bool) for r in inputs):
        fail("BAD_INPUT inputs is [{tick, action, down}], each tick within the run")
    milestones = doc.get("milestones", [])
    if not isinstance(milestones, list) or len(milestones) > 64 or not all(
            isinstance(m, dict) and isinstance(m.get("name"), str) and isinstance(m.get("key"), str)
            and len(set(m) & {"equals", "at_least"}) == 1 and set(m) <= {"name", "key", "equals", "at_least"}
            for m in milestones):
        fail("BAD_INPUT milestones is [{name, key, equals or at_least}]")
    if len({m["name"] for m in milestones}) != len(milestones):
        fail("BAD_INPUT two milestones share a name")
    goal = doc.get("goal")
    if goal is not None and goal not in {m["name"] for m in milestones}:
        fail("BAD_INPUT goal names one of the milestones")
    assertions = doc.get("assertions", [])
    if not isinstance(assertions, list) or len(assertions) > 256 or not all(
            isinstance(a, dict) and set(a) == {"tick", "key", "equals"} and isinstance(a["tick"], int)
            and 0 <= a["tick"] < ticks and isinstance(a["key"], str) for a in assertions):
        fail("BAD_INPUT assertions is [{tick, key, equals}]")
    page = read_page_fields(doc, ticks)
    if page["drive"] == "page" and inputs:
        fail("BAD_INPUT inputs press a game's actions; a page is driven by steps")
    return {"fps": fps, "ticks": ticks, "stall_ticks": stall, "hold_ticks": hold, "choices": list(choices),
            "inputs": [{"tick": r["tick"], "action": r["action"], "down": r.get("down", True)} for r in inputs],
            "milestones": milestones, "goal": goal, "assertions": assertions, **page}


def _tick_ok(row: Any, ticks: int) -> bool:
    return (isinstance(row, dict) and isinstance(row.get("tick"), int) and not isinstance(row["tick"], bool)
            and 0 <= row["tick"] < ticks)


def _text(value: Any, limit: int) -> bool:
    return isinstance(value, str) and 0 < len(value) <= limit


def read_page_fields(doc: Mapping[str, Any], ticks: int) -> dict[str, Any]:
    """The web fields of the input script: ``drive``, ``viewport``, ``steps`` (page drive only), ``dom`` assertions and
    ``checkpoints`` (screenshots, each diffed against its ``reference`` PNG), or ``PlayFailure`` naming the field."""
    drive = doc.get("drive", "game")
    if drive not in DRIVES:
        fail(f"BAD_INPUT drive is one of {', '.join(DRIVES)}")
    viewport = doc.get("viewport", list(VIEWPORT))
    if not (isinstance(viewport, list) and len(viewport) == 2 and all(
            isinstance(v, int) and not isinstance(v, bool) and 16 <= v <= 4096 for v in viewport)):
        fail("BAD_INPUT viewport is [width, height], each from 16 to 4096")
    steps = doc.get("steps", [])
    if not isinstance(steps, list) or len(steps) > MAX_PAGE_STEPS:
        fail(f"BAD_INPUT steps lists at most {MAX_PAGE_STEPS} steps")
    for n, step in enumerate(steps):
        need = STEP_FIELDS.get(step.get("do")) if isinstance(step, dict) else None
        if need is None or not _tick_ok(step, ticks):
            fail(f"BAD_INPUT steps[{n}] is {{tick, do}} with do one of {', '.join(STEP_FIELDS)}, its tick within the run")
        if set(step) - {"tick", "do", *need} or set(need) - set(step):
            fail(f"BAD_INPUT steps[{n}] ({step['do']}) has exactly tick, do and {', '.join(need) or 'nothing else'}")
        for key in set(need) & {"selector", "text", "key", "value"}:
            if not _text(step[key], MAX_TEXT):
                fail(f"BAD_INPUT steps[{n}].{key} is text of at most {MAX_TEXT} characters")
        for key in set(need) & {"dx", "dy"}:
            if not isinstance(step[key], int) or isinstance(step[key], bool) or abs(step[key]) > 100000:
                fail(f"BAD_INPUT steps[{n}].{key} is a whole number of pixels")
    if steps and drive != "page":
        fail("BAD_INPUT steps drive a page: set drive to page")
    dom = doc.get("dom", [])
    if not isinstance(dom, list) or len(dom) > 256:
        fail("BAD_INPUT dom lists at most 256 assertions")
    for n, a in enumerate(dom):
        if not (_tick_ok(a, ticks) and _text(a.get("selector"), MAX_TEXT)):
            fail(f"BAD_INPUT dom[{n}] is {{tick, selector}} and one test, its tick within the run")
        tests = set(a) & set(DOM_TESTS)
        if len(tests) != 1 or set(a) - {"tick", "selector", "value", *DOM_TESTS} or ("value" in a) != ("attr" in a):
            fail(f"BAD_INPUT dom[{n}] has one of {', '.join(DOM_TESTS)} (attr with its value)")
        test = tests.pop()
        ok = {"count": lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0,
              "visible": lambda v: isinstance(v, bool),
              "text": lambda v: isinstance(v, str) and len(v) <= MAX_TEXT,
              "contains": lambda v: _text(v, MAX_TEXT), "attr": lambda v: _text(v, 64)}[test](a[test])
        if not ok or ("value" in a and not (isinstance(a["value"], str) and len(a["value"]) <= MAX_TEXT)):
            fail(f"BAD_INPUT dom[{n}].{test} is not a {test} value")
    checkpoints = doc.get("checkpoints", [])
    if not isinstance(checkpoints, list) or len(checkpoints) > MAX_CHECKPOINTS:
        fail(f"BAD_INPUT checkpoints lists at most {MAX_CHECKPOINTS} screenshots")
    for n, c in enumerate(checkpoints):
        if not (_tick_ok(c, ticks) and isinstance(c.get("name"), str) and CHECKPOINT_NAME.fullmatch(c["name"])
                and set(c) <= {"tick", "name", "reference", "max_mismatch"}):
            fail(f"BAD_INPUT checkpoints[{n}] is {{tick, name, reference, max_mismatch}}, name of a-z, 0-9 and _")
        if "reference" in c and not (_text(c["reference"], 200) and c["reference"].lower().endswith(".png")):
            fail(f"BAD_INPUT checkpoints[{n}].reference names a .png among the call's inputs")
        m = c.get("max_mismatch", MAX_MISMATCH)
        if not isinstance(m, (int, float)) or isinstance(m, bool) or not 0 <= m <= 1:
            fail(f"BAD_INPUT checkpoints[{n}].max_mismatch is a share from 0 to 1")
    if len({c["name"] for c in checkpoints}) != len(checkpoints):
        fail("BAD_INPUT two checkpoints share a name")
    return {"drive": drive, "viewport": viewport, "steps": steps, "dom": dom,
            "checkpoints": [{**c, "max_mismatch": c.get("max_mismatch", MAX_MISMATCH)} for c in checkpoints]}


def lookup(state: Any, key: str) -> tuple[bool, Any]:
    """``state`` at the dot path ``key``: ``(found, value)``; a number step indexes a list."""
    here = state
    for part in key.split("."):
        if isinstance(here, dict) and part in here:
            here = here[part]
        elif isinstance(here, list) and part.isdigit() and int(part) < len(here):
            here = here[int(part)]
        else:
            return False, None
    return True, here


def reached(state: Any, milestone: Mapping[str, Any]) -> bool:
    found, value = lookup(state, milestone["key"])
    if not found:
        return False
    if "equals" in milestone:
        return value == milestone["equals"]
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= milestone["at_least"]


# -- ink: the state graph ---------------------------------------------------------------------------------------------------

def ink_analysis(report: Mapping[str, Any], story: Mapping[str, Any] | None) -> dict[str, Any]:
    """Score an ``ink_play.mjs`` report: ``{states: [{id, parent, via, lines, choices, ended, error}], knots, visited,
    complete}``. Endings are states that ended cleanly; dead ends ran out of content or raised; a softlock is a state
    from which no ending is reachable (only when ``complete``)."""
    states = report.get("states") or []
    if not states:
        fail("PLAY_FAILED the ink driver reported no state")
    by_id = {s["id"]: s for s in states}
    children: dict[int, list[int]] = {}
    for s in states:
        if s.get("parent") is not None:
            children.setdefault(s["parent"], []).append(s["id"])
        for e in s.get("edges") or []:   # a choice that came back to a state already seen
            children.setdefault(s["id"], []).append(e)
    endings = [s["id"] for s in states if s.get("ended") and not s.get("error")]
    dead = [s["id"] for s in states if s.get("error") or (not s.get("ended") and not s.get("choices") and
                                                            not s.get("open"))]
    can_end = set(endings)
    grew = True
    while grew:
        grew = False
        for i, kids in children.items():
            if i not in can_end and any(k in can_end for k in kids):
                can_end.add(i)
                grew = True
    complete = bool(report.get("complete"))
    soft = [s["id"] for s in states if complete and s["id"] not in can_end and s["id"] not in dead]
    knots = list(report.get("knots") or [])
    visited = sorted(set(report.get("visited") or []) & set(knots)) if knots else []
    out = {"states": len(states), "endings": endings, "ending_tags": sorted({t.split(":", 1)[1] for i in endings
                                                                             for t in _tags(by_id[i]) if t.startswith("ending:")}),
           "dead_ends": dead, "softlocks": soft, "complete": complete, "knots": knots, "visited": visited,
           "paths": {i: ink_path(by_id, i) for i in (*dead, *soft)[:40]}, "policy": report.get("policy", "explore")}
    out["continuity"] = replay_story(story, by_id) if story is not None else None
    return out


def _tags(state: Mapping[str, Any]) -> list[str]:
    return [t for line in state.get("lines") or [] for t in line.get("tags") or []]


def ink_path(by_id: Mapping[int, Mapping[str, Any]], i: int) -> list[str]:
    out = []
    while by_id[i].get("parent") is not None:
        out.append(str((by_id[i].get("via") or {}).get("text", "?")))
        i = by_id[i]["parent"]
    return list(reversed(out))


def replay_story(story: Mapping[str, Any], by_id: Mapping[int, Mapping[str, Any]]) -> dict[str, Any]:
    """The story's ledger replayed along every explored path, from the tags ``story.compile`` writes: ``scene:`` enters
    a scene, ``line:`` runs its beat, a choice's ``choice:<scene>.<k>`` applies its effects. Breaks are named as in
    ``story.compile``; ``unmapped`` counts tags naming no beat or choice of the story."""
    scenes = story["scenes"]
    beats = {b["id"]: (sid, b) for sid, sc in scenes.items() for b in sc["beats"]}
    ledgers: dict[int, dict[str, Any]] = {}
    breaks: list[dict[str, Any]] = []
    seen: set[tuple] = set()
    unmapped: set[str] = set()
    for i in sorted(by_id):
        s = by_id[i]
        parent = s.get("parent")
        ledger = sm._copy(ledgers[parent] if parent is not None and parent in ledgers else story["start"])
        place = (ledgers.get(parent) or {}).get("_place")
        via = s.get("via") or {}
        for tag in via.get("tags") or []:
            if tag.startswith("choice:"):
                sid, _, k = tag[7:].rpartition(".")
                choice = next((c for c in scenes.get(sid, {}).get("choices", []) if str(c["k"]) == k), None)
                if choice is None:
                    unmapped.add(tag)
                    continue
                for b in sm.apply_effects(ledger, choice["effects"], scenes[sid]["place"]):
                    _break(breaks, seen, b, sid, None, by_id, i)
        for line in s.get("lines") or []:
            tags = line.get("tags") or []
            for tag in tags:
                if tag.startswith("scene:"):
                    sid = tag[6:]
                    if sid in scenes:
                        sm.enter_scene(ledger, scenes[sid])
                        place = scenes[sid]["place"]
                    else:
                        unmapped.add(tag)
            for tag in tags:
                if tag.startswith("line:"):
                    if tag[5:] not in beats:
                        unmapped.add(tag)
                        continue
                    sid, beat = beats[tag[5:]]
                    place = scenes[sid]["place"]
                    for b in sm.run_beat(ledger, beat, place):
                        _break(breaks, seen, b, sid, beat["id"], by_id, i)
        ledger["_place"] = place
        ledgers[i] = ledger
    return {"breaks": breaks, "unmapped": sorted(unmapped)}


def _break(breaks: list, seen: set, b: tuple, sid: str, beat: str | None, by_id: Mapping, i: int) -> None:
    code, who, subject = b
    key = (code, sid, beat, who, subject)
    if key not in seen:
        seen.add(key)
        breaks.append({"code": code, "scene": sid, "beat": beat, "who": who, "subject": subject,
                       "path": ink_path(by_id, i)})


def ink_checks(a: Mapping[str, Any]) -> tuple[list[dict[str, Any]], dict[str, float]]:
    def where(ids):
        return [{"t0": 0, "t1": 0, "state": i, "path": a["paths"].get(i, [])} for i in ids[:sm.MAX_BREAKS_EACH]]
    checks = [rr.check("dead_ends", "blocker", "fail" if a["dead_ends"] else "pass", len(a["dead_ends"]), 0, tool=TOOL,
                       where=where(a["dead_ends"])),
              rr.check("softlocks", "blocker", "fail" if a["softlocks"] else ("pass" if a["complete"] else
                                                                              "not_applicable"),
                       len(a["softlocks"]) if a["complete"] else None, 0, tool=TOOL, where=where(a["softlocks"]),
                       reason=None if a["complete"] else "the walk was not complete, so a state left unexplored may "
                       "still reach an ending"),
              rr.check("endings", "blocker", "pass" if a["endings"] else "fail", len(a["endings"]), 1, tool=TOOL)]
    if a["continuity"] is None:
        checks.append(rr.check("continuity", "blocker", "not_applicable", None, 0, tool=TOOL,
                               reason="no story was given to replay the ledger from"))
    else:
        br = a["continuity"]["breaks"]
        checks.append(rr.check("continuity", "blocker", "fail" if br else "pass", len(br), 0, tool=TOOL,
                               where=[{**b, "t0": 0, "t1": 0} for b in br[:sm.MAX_BREAKS_EACH * 3]]))
        un = a["continuity"]["unmapped"]
        checks.append(rr.check("story_tags", "warning", "fail" if un else "pass", len(un), 0, tool=TOOL,
                               reason=f"tags naming nothing in the story: {', '.join(un[:10])}" if un else None))
    share = len(a["visited"]) / len(a["knots"]) if a["knots"] else None
    checks.append(rr.check("knot_coverage", "warning", "not_applicable" if share is None else
                           ("pass" if share >= 1 else "fail"), None if share is None else round(share, 4), 1.0, tool=TOOL,
                           reason=f"never visited: {', '.join(sorted(set(a['knots']) - set(a['visited']))[:20])}"
                           if share is not None and share < 1 else None))
    explored = a.get("policy", "explore") == "explore"
    checks.append(rr.check("walk_complete", "warning", ("pass" if a["complete"] else "fail") if explored else
                           "not_applicable", a["states"], MAX_STATES, tool=TOOL,
                           reason=None if explored else "a scripted or random policy plays paths; it does not walk"))
    return checks, ({"knot_coverage": share} if share is not None else {})


# -- games: two runs of ticks ------------------------------------------------------------------------------------------------

def read_log(text: str) -> list[dict[str, Any]]:
    rows = []
    for n, line in enumerate(text.splitlines()):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            fail(f"PLAY_FAILED the driver's log line {n + 1} is not JSON")
        if not isinstance(row, dict) or not isinstance(row.get("tick"), int) or not isinstance(row.get("hash"), str):
            fail(f"PLAY_FAILED the driver's log line {n + 1} has no tick and hash")
        rows.append(row)
    return rows


def game_analysis(first: Sequence[Mapping[str, Any]], second: Sequence[Mapping[str, Any]],
                  script: Mapping[str, Any]) -> dict[str, Any]:
    """Score two runs' tick rows (``{tick, hash, state?, input?, error?}``): the first divergent tick, stalls (``stall_ticks``
    ticks with input going in and one hash), milestones, assertions and the goal, from the first run's states."""
    if not first:
        fail("PLAY_FAILED the game wrote no tick")
    diverged = next((a["tick"] for a, b in zip(first, second) if a["hash"] != b["hash"]), None)
    if diverged is None and len(first) != len(second):
        diverged = min(len(first), len(second))
    stalls, run_start, run_inputs = [], 0, 0
    for k in range(1, len(first) + 1):
        same = k < len(first) and first[k]["hash"] == first[k - 1]["hash"]
        if k < len(first) and first[k].get("input"):
            run_inputs += 1
        if not same:
            if k - run_start >= script["stall_ticks"] and run_inputs:
                stalls.append({"from": first[run_start]["tick"], "to": first[k - 1]["tick"]})
            run_start, run_inputs = k, 0
    hit: dict[str, int] = {}
    failed_asserts = []
    by_tick = {r["tick"]: r for r in first}
    for r in first:
        state = r.get("state")
        for m in script["milestones"]:
            if m["name"] not in hit and state is not None and reached(state, m):
                hit[m["name"]] = r["tick"]
    for a in script["assertions"]:
        row = by_tick.get(a["tick"])
        found, value = lookup(row.get("state"), a["key"]) if row else (False, None)
        if not found or value != a["equals"]:
            failed_asserts.append({**a, "got": value if found else None, "found": found})
    errors = [r for r in first if r.get("error")]
    return {"ticks": len(first), "diverged": diverged, "stalls": stalls, "milestones": hit, "assertions": failed_asserts,
            "distinct": len({r["hash"] for r in first}), "errors": errors[:10],
            "goal": script["goal"], "goal_tick": hit.get(script["goal"]) if script["goal"] else None,
            "dom": dom_failures(by_tick, script.get("dom", [])),
            "checkpoints": checkpoint_results(by_tick, script.get("checkpoints", []))}


def dom_test(a: Mapping[str, Any], seen: Any) -> tuple[bool, Any]:
    """Whether the driver's reading of one DOM assertion's selector (``{count, text, visible, attrs}`` of its first
    match) passes the assertion's one test, and the value it read."""
    if not isinstance(seen, Mapping):
        return False, None
    if "count" in a:
        return seen.get("count") == a["count"], seen.get("count")
    if not seen.get("count"):
        return False, None   # every other test reads the first match, and nothing matched
    text = " ".join(str(seen.get("text") or "").split())
    if "text" in a:
        return text == " ".join(a["text"].split()), text
    if "contains" in a:
        return " ".join(a["contains"].split()) in text, text
    if "visible" in a:
        return seen.get("visible") is a["visible"], seen.get("visible")
    got = (seen.get("attrs") or {}).get(a["attr"]) if isinstance(seen.get("attrs"), Mapping) else None
    return got == a["value"], got


def dom_failures(by_tick: Mapping[int, Mapping[str, Any]], dom: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Each DOM assertion whose tick's reading fails its test, with what was read (a tick the run never reached
    fails, found false)."""
    failed = []
    for n, a in enumerate(dom):
        row = by_tick.get(a["tick"])
        readings = row.get("dom") if row and isinstance(row.get("dom"), Mapping) else None
        found = readings is not None and str(n) in readings
        ok, got = dom_test(a, readings.get(str(n))) if found else (False, None)
        if not ok:
            failed.append({**a, "index": n, "found": found, "got": got})
    return failed


def checkpoint_results(by_tick: Mapping[int, Mapping[str, Any]],
                       checkpoints: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Each checkpoint's screenshot as the driver saw it, and against its reference: ``pass`` when the sizes match and
    at most ``max_mismatch`` of the pixels differ by more than ``PIXEL_TOLERANCE``; a checkpoint with no reference
    is kept, not judged."""
    out = []
    for c in checkpoints:
        row = by_tick.get(c["tick"])
        shot = (row.get("shots") or {}).get(c["name"]) if row and isinstance(row.get("shots"), Mapping) else None
        res = {"name": c["name"], "tick": c["tick"], "reference": c.get("reference"), "max_mismatch": c["max_mismatch"],
               "taken": isinstance(shot, Mapping) and bool(shot.get("sha256"))}
        diff = shot.get("diff") if isinstance(shot, Mapping) else None
        if c.get("reference"):
            if not res["taken"] or not isinstance(diff, Mapping):
                res.update(status="fail", why="no screenshot or no diff")
            elif (diff.get("width"), diff.get("height")) != (diff.get("ref_width"), diff.get("ref_height")):
                res.update(status="fail", why=f"the page is {diff.get('width')}x{diff.get('height')}, the reference "
                           f"{diff.get('ref_width')}x{diff.get('ref_height')}")
            else:
                share = float(diff.get("mismatch", 1.0))
                res.update(mismatch=round(share, 6), mean_abs=diff.get("mean_abs"),
                           status="pass" if share <= c["max_mismatch"] else "fail")
        out.append(res)
    return out


def game_checks(a: Mapping[str, Any], script: Mapping[str, Any]) -> tuple[list[dict[str, Any]], dict[str, float]]:
    fps = script["fps"]
    span = (lambda t0, t1, **kw: {"t0": round(t0 / fps, 4), "t1": round(t1 / fps, 4), "frame": t0, **kw})
    checks = [rr.check("determinism", "blocker", "fail" if a["diverged"] is not None else "pass", a["diverged"], None,
                       tool=TOOL, where=[span(a["diverged"], a["diverged"])] if a["diverged"] is not None else [],
                       reason=f"the second run's state differs from tick {a['diverged']}" if a["diverged"] is not None
                       else None),
              rr.check("softlocks", "blocker", "fail" if a["stalls"] else "pass", len(a["stalls"]), 0, tool=TOOL,
                       where=[span(s["from"], s["to"]) for s in a["stalls"][:20]]),
              rr.check("runtime_errors", "blocker", "fail" if a["errors"] else "pass", len(a["errors"]), 0, tool=TOOL,
                       where=[span(r["tick"], r["tick"], error=str(r["error"])[:200]) for r in a["errors"]]),
              rr.check("assertions", "blocker" if script["assertions"] else "warning",
                       "fail" if a["assertions"] else ("pass" if script["assertions"] else "not_applicable"),
                       len(a["assertions"]) if script["assertions"] else None, 0, tool=TOOL,
                       where=[span(x["tick"], x["tick"], key=x["key"]) for x in a["assertions"][:20]],
                       reason=None if script["assertions"] else "the input script asserts no state")]
    if script.get("dom"):
        checks.append(rr.check("dom_assertions", "blocker", "fail" if a["dom"] else "pass", len(a["dom"]), 0, tool=TOOL,
                               where=[span(x["tick"], x["tick"], selector=x["selector"][:120], got=x["got"])
                                      for x in a["dom"][:20]]))
    judged = [c for c in a.get("checkpoints", []) if c.get("reference")]
    if judged:
        bad = [c for c in judged if c["status"] != "pass"]
        worst = max((c.get("mismatch", 1.0) for c in judged), default=0.0)
        checks.append(rr.check("reference_diff", "blocker", "fail" if bad else "pass", round(worst, 6),
                               min(c["max_mismatch"] for c in judged), tool=TOOL,
                               where=[span(c["tick"], c["tick"], checkpoint=c["name"], why=c.get("why"),
                                           mismatch=c.get("mismatch")) for c in bad[:20]]))
    if script["goal"]:
        checks.append(rr.check("goal", "blocker", "pass" if a["goal_tick"] is not None else "fail", a["goal_tick"], None,
                               tool=TOOL, reason=None if a["goal_tick"] is not None else
                               f"the run ended without reaching {script['goal']}"))
    quality: dict[str, float] = {}
    if script["milestones"]:
        share = len(a["milestones"]) / len(script["milestones"])
        quality["milestones"] = share
        checks.append(rr.check("milestones", "warning", "pass" if share >= 1 else "fail", round(share, 4), 1.0, tool=TOOL,
                               reason=None if share >= 1 else "not reached: " + ", ".join(
                                   m["name"] for m in script["milestones"] if m["name"] not in a["milestones"])))
    states = a["distinct"] / max(1, a["ticks"])
    checks.append(rr.check("state_coverage", "warning", "pass" if a["distinct"] > 1 else "fail", round(states, 4), None,
                           tool=TOOL, reason=None if a["distinct"] > 1 else "the state never changed"))
    return checks, quality


# -- running the drivers --------------------------------------------------------------------------------------------------

def engine_of(name: str, engine: str | None) -> str:
    if engine:
        return engine
    low = name.lower()
    if low.endswith((".ink", ".ink.json", ".json")):
        return "ink"
    if low.endswith(".pck"):
        return "godot"
    fail("BAD_INPUT params.engine names ink, godot or web for this project")
    return ""


def unzip(src: Path, dest: Path) -> Path:
    """A zip's files under ``dest``, refusing links, absolute paths, ``..`` and more than the limits."""
    try:
        zf = zipfile.ZipFile(src)
    except zipfile.BadZipFile:
        fail("BAD_INPUT the project is not a zip")
    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_ZIP_FILES or sum(i.file_size for i in infos) > MAX_ZIP_BYTES:
            fail(f"BAD_INPUT the project holds more than {MAX_ZIP_FILES} files or {MAX_ZIP_BYTES >> 20} MiB")
        for i in infos:
            parts = Path(i.filename).parts
            if i.filename.startswith("/") or ".." in parts or (i.external_attr >> 16) & 0o170000 == 0o120000:
                fail(f"BAD_INPUT the zip entry {i.filename[:80]} leaves its folder or is a link")
        zf.extractall(dest)
    return dest


def copy_page_vendor(site: Path, vendor: str | None) -> list[str]:
    """The image's page libraries a web build names (``vendor/<file>`` or ``vendor/<folder>/...`` in its index.html)
    but does not carry, copied beside it, as ``web.capture`` copies them beside a page; a file the build sent wins."""
    if not vendor or not Path(vendor).is_dir():
        return []
    page = (site / "index.html").read_text(errors="replace")
    copied = []
    for source in sorted(Path(vendor).iterdir()):
        target = site / "vendor" / source.name
        if target.exists() or not re.search(r"vendor/" + re.escape(source.name) + r"(?![A-Za-z0-9_.-])", page):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree if source.is_dir() else shutil.copyfile)(source, target)
        copied.append(source.name)
    return copied


def project_root(folder: Path, marker: str) -> Path:
    """The folder holding ``marker``: the zip's top level or its one top folder."""
    if (folder / marker).is_file():
        return folder
    tops = [p for p in folder.iterdir() if p.is_dir()]
    if len(tops) == 1 and (tops[0] / marker).is_file():
        return tops[0]
    fail(f"BAD_INPUT the project has no {marker} at its top")
    return folder


def _last_json(text: str) -> dict[str, Any]:
    for line in reversed(text.strip().splitlines()):
        try:
            doc = json.loads(line)
        except ValueError:
            continue
        if isinstance(doc, dict):
            return doc
    fail("PLAY_FAILED the driver printed no result")
    return {}


def run_ink(project: Path, params: Mapping[str, Any], script: Mapping[str, Any], tools: Mapping[str, Any],
            work: Path) -> dict[str, Any]:
    node, inkjs = tools.get("node"), tools.get("inkjs")
    if not node or not inkjs or not Path(inkjs).exists():
        raise PlayAbsent("this engine has no inkjs (the image's /opt/tools/inkjs)")
    job = {"project": str(project), "policy": params.get("policy") or ("script" if script["choices"] else "explore"),
           "choices": script["choices"], "seed": int(params.get("seed", 0)), "runs": int(params.get("runs", 8)),
           "max_states": int(params.get("max_states", MAX_STATES)), "max_steps": MAX_STEPS}
    (work / "job.json").write_text(json.dumps(job))
    run = subprocess.run([node, str(Path(__file__).with_name(DRIVERS["ink"])), "play", str(work / "job.json")],
                         capture_output=True, text=True, timeout=int(params.get("timeout_s", 600)),
                         env={**os.environ, "INKJS": str(inkjs)})
    doc = _last_json(run.stdout)
    if doc.get("compile_errors"):
        fail("PLAY_FAILED inkjs could not compile the story: " + "; ".join(doc["compile_errors"])[:500])
    if not doc.get("states"):
        fail(f"PLAY_FAILED the ink driver: {doc.get('reason') or run.stderr[-400:]}")
    return doc


def run_game(engine: str, project: Path, params: Mapping[str, Any], script: Mapping[str, Any],
             tools: Mapping[str, Any], work: Path) -> tuple[list[dict], list[dict], dict[str, Any]]:
    """Two runs of the Godot or web driver from the same seed: their tick rows and the driver's notes."""
    # Every path a driver is handed is absolute: Godot's --path makes the project folder its working folder, so a
    # relative job or log path would name a file inside the game (9 Dec 2026: "Parse JSON failed", "render_play: no job").
    work = work.resolve()
    spec = {"policy": params.get("policy") or ("script" if script["inputs"] else "random"), "seed": int(params.get("seed", 0)),
            "fps": script["fps"], "ticks": script["ticks"], "inputs": script["inputs"], "hold_ticks": script["hold_ticks"],
            "keys": sorted({m["key"] for m in script["milestones"]} | {a["key"] for a in script["assertions"]})}
    if engine == "web":
        spec.update(drive=script["drive"], viewport=script["viewport"], steps=script["steps"],
                    dom=[{"tick": a["tick"], "selector": a["selector"], "attr": a.get("attr")} for a in script["dom"]])
        if script["drive"] == "page" and not params.get("policy"):
            spec["policy"] = "script"
        if script["drive"] == "page" and spec["policy"] != "script":
            fail("BAD_INPUT a page is played by its steps: policy script")
    if engine == "godot":
        godot = tools.get("godot")
        if not godot or not Path(godot).exists():
            raise PlayAbsent("this engine has no Godot (the image's /opt/tools/bin/godot)")
        if project.suffix.lower() == ".pck":
            where = ["--main-pack", str(project.resolve())]
        else:
            where = ["--path", str(project_root(unzip(project, work / "game"), "project.godot"))]
            # A project folder carries its sources, not Godot's imported resources: import them once, headless.
            subprocess.run([godot, "--headless", *where, "--import"], capture_output=True, text=True,
                           timeout=int(params.get("timeout_s", 600)))
    else:
        node, hf = tools.get("node"), tools.get("hyperframes")
        if not node or not hf or not Path(hf).exists() or not os.environ.get("CHROME"):
            raise PlayAbsent("this engine has no Chrome and puppeteer (the HyperFrames install)")
        site = project_root(unzip(project, work / "site"), "index.html")
        copy_page_vendor(site, tools.get("vendor"))
    logs, notes = [], {}
    for n in (1, 2):
        log = work / f"pass{n}.jsonl"
        job = {**spec, "log": str(log)}
        if engine == "web":
            job["checkpoints"] = [{"tick": c["tick"], "name": c["name"], "path": str(work / f"shots{n}" / f"{c['name']}.png"),
                                   "reference": str(Path(c["reference"]).resolve()) if c.get("reference") else None}
                                  for c in script["checkpoints"]]
            (work / f"shots{n}").mkdir(exist_ok=True)
        (work / f"job{n}.json").write_text(json.dumps(job))
        if engine == "godot":
            cmd = [godot, "--headless", *where, "--fixed-fps", str(script["fps"]), "--script",
                   str(Path(__file__).with_name(DRIVERS["godot"]))]
            env = {**os.environ, "RENDER_PLAY_JOB": str(work / f"job{n}.json")}
        else:
            cmd = [node, str(Path(__file__).with_name(DRIVERS["web"])), str(site / "index.html"), str(work / f"job{n}.json")]
            env = {**os.environ, "HYPERFRAMES": str(hf)}
        run = subprocess.run(cmd, capture_output=True, text=True, timeout=int(params.get("timeout_s", 600)), env=env)
        if not log.is_file() or not log.stat().st_size:
            fail(f"PLAY_FAILED the {engine} run wrote no ticks (exit {run.returncode}): {(run.stderr or run.stdout)[-400:]}")
        logs.append(read_log(log.read_text()))
        if n == 1:
            notes = {"exit": run.returncode, "stderr_tail": run.stderr[-400:],
                     "script_errors": [ln.strip()[:300] for ln in run.stderr.splitlines()
                                       if "SCRIPT ERROR" in ln or ln.startswith("ERROR:")][:20]}
    return logs[0], logs[1], notes


def play(params: Mapping[str, Any], inputs: Sequence[str], tools: Mapping[str, Any], out: Path = Path("out"),
         work: Path = Path("work")) -> dict[str, Any]:
    """``interactive.play``: every output under ``out``; returns the metrics document."""
    name = params.get("project")
    if not isinstance(name, str) or name not in inputs:
        fail("BAD_INPUT params.project names the story or game among the call's inputs")
    engine = engine_of(name, params.get("engine"))
    if engine not in ENGINES:
        fail(f"BAD_INPUT params.engine is one of {', '.join(ENGINES)}")
    script = read_script(_json_input(params.get("input_script"), inputs, "input_script"))
    if engine != "web" and (script["drive"] != "game" or script["dom"] or script["checkpoints"]):
        fail("BAD_INPUT drive, steps, dom and checkpoints play a web build")
    for c in script["checkpoints"]:
        if c.get("reference") and c["reference"] not in inputs:
            fail(f"BAD_INPUT checkpoint {c['name']}'s reference {c['reference'][:80]} is not among the call's inputs")
    story_doc = _json_input(params.get("story"), inputs, "story")
    story = sm.validate(story_doc) if story_doc is not None else None
    out.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    hashes = {"project": sm.sha256_file(name)}
    if engine == "ink":
        report = run_ink(Path(name), params, script, tools, work)
        a = ink_analysis(report, story)
        checks, quality = ink_checks(a)
        with open(out / "play_log.jsonl", "w") as f:
            for s in report["states"]:
                f.write(json.dumps(s, sort_keys=True) + "\n")
        summary = {k: v for k, v in a.items() if k != "paths"}
        summary["dead_end_paths"] = [a["paths"].get(i) for i in a["dead_ends"][:20]]
        summary["softlock_paths"] = [a["paths"].get(i) for i in a["softlocks"][:20]]
        summary["policy"] = report.get("policy")
    else:
        if story is not None:
            fail("BAD_INPUT params.story replays a compiled ink story's ledger; a game reports its own state")
        first, second, notes = run_game(engine, Path(name), params, script, tools, work)
        a = game_analysis(first, second, script)
        a["errors"] = [*a["errors"], *({"tick": 0, "error": e} for e in notes.get("script_errors", []))][:20]
        checks, quality = game_checks(a, script)
        shutil.copyfile(work / "pass1.jsonl", out / "play_log.jsonl")
        for c in script["checkpoints"]:
            shot = work / "shots1" / f"{c['name']}.png"
            if shot.is_file():
                (out / "checkpoints").mkdir(exist_ok=True)
                shutil.copyfile(shot, out / "checkpoints" / shot.name)
        summary = {**a, "driver": notes}
    summary = {"schema": "studio.play.v1", "engine": engine, **summary}
    (out / "play.json").write_text(json.dumps(summary, indent=1, sort_keys=True, default=str) + "\n")
    thresholds = {"max_states": int(params.get("max_states", MAX_STATES)), "stall_ticks": script["stall_ticks"],
                  "fps": script["fps"], "ticks": script["ticks"]}
    shutil.rmtree(work, ignore_errors=True)
    return sm.write_metrics(out, checks, quality, thresholds, hashes, op=OP, extra={"engine": engine},
                            digest=code_digest())


def _json_input(name: Any, inputs: Sequence[str], key: str) -> Any:
    if name is None:
        return None
    if not isinstance(name, str) or name not in inputs:
        fail(f"BAD_INPUT params.{key} names a .json among the call's inputs")
    try:
        return json.loads(Path(name).read_text())
    except (OSError, ValueError) as e:
        fail(f"BAD_INPUT params.{key} is not JSON: {e}")


def code_digest() -> str:
    import hashlib
    h = hashlib.sha256()
    here = Path(__file__).parent
    for path in (Path(__file__), Path(sm.__file__), Path(rr.__file__), *(here / d for d in DRIVERS.values())):
        if path.is_file():
            h.update(path.read_bytes())
    return h.hexdigest()


def verb_interactive_play(spec: Mapping[str, Any]) -> dict[str, Any]:
    """``tool_run.py interactive_play``."""
    return play(spec["params"], list(spec.get("inputs") or []), spec.get("tools") or {})
