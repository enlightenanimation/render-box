"""``measure.playtest``: a difficulty report from many plays of one game. Each input is one ``interactive.play``
summary (``out/play.json``) of the same game under another seed or input script; the report says how often the goal
was reached, how long it took, where plays stalled and which milestones most plays never reach. Standard library."""
from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
PLAYS_MIN, PLAYS_MAX = 3, 200
#: The share of plays that reach the goal, by name, from the easiest down.
BANDS = ((0.95, "trivial"), (0.8, "easy"), (0.4, "fair"), (0.1, "hard"), (0.0, "unfair"))


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The plays gave no result worth using."""


def summary(doc: Any) -> Mapping[str, Any] | None:
    """The part of a play summary that holds ``goal_tick``: the document itself or one level inside it."""
    if isinstance(doc, dict):
        if "goal_tick" in doc:
            return doc
        for value in doc.values():
            if isinstance(value, dict) and "goal_tick" in value:
                return value
    return None


def band(rate: float) -> str:
    return next(name for least, name in BANDS if rate >= least)


def playtest(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"plays", "clear_min", "clear_max"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    names = list(params.get("plays") or [])
    if not PLAYS_MIN <= len(names) <= PLAYS_MAX:
        raise Refusal(f"params.plays lists {PLAYS_MIN} to {PLAYS_MAX} play summaries")
    plays = []
    for name in names:
        try:
            found = summary(json.loads(Path(name).read_text()))
        except (ValueError, OSError):
            found = None
        if found is None or not found.get("goal"):
            raise Failure(f"{name} is not an interactive.play summary with a goal: give each script a goal")
        plays.append(found)
    count = len(plays)
    cleared = [int(p["goal_tick"]) for p in plays if p.get("goal_tick") is not None]
    rate = len(cleared) / count
    reached: dict[str, int] = {}
    for play in plays:
        for name, tick in (play.get("milestones") or {}).items():
            reached[name] = reached.get(name, 0) + (tick is not None)
    stalled = sum(1 for p in plays if p.get("stalls"))
    uneven = [names[i] for i, p in enumerate(plays) if p.get("diverged") not in (None, False, [], 0)]
    low, high = float(params.get("clear_min", 0.0)), float(params.get("clear_max", 1.0))
    checks = [{"id": "repeatable", "ok": not uneven, "value": uneven, "limit": [],
               "note": "plays whose two passes of the same inputs disagreed: the game is not deterministic"},
              {"id": "clear_rate", "ok": low <= rate <= high, "value": round(rate, 3), "limit": [low, high],
               "note": "the share of plays that reached the goal, against the band asked for"}]
    report = {"op": "measure.playtest", "plays": count, "cleared": len(cleared), "clear_rate": round(rate, 3),
              "difficulty": band(rate), "stalled": stalled,
              "goal_tick": None if not cleared else {"least": min(cleared), "median": statistics.median(cleared),
                                                     "most": max(cleared)},
              "milestones": {name: round(hits / count, 3) for name, hits in sorted(reached.items())},
              "checks": checks, "failed": [c["id"] for c in checks if not c["ok"]],
              "verdict": "pass" if all(c["ok"] for c in checks) else "fail"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "playtest.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "failed": report["failed"], "clear_rate": report["clear_rate"],
            "difficulty": report["difficulty"]}
