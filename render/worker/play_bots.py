"""``interactive.bots``: input scripts for many plays of one game, written by rule and by seed. A bot here does not
see the game: it presses the game's own actions in the rhythm of a genre (a platformer runs forward and jumps, a
survival game keeps changing direction, a puzzle taps one action at a time), so many seeds cover many ways of
playing. Each script is the caller's own ``studio.input_script.v1`` with its ``inputs`` replaced; play each with
``interactive.play`` and read them together with ``measure.playtest``. Standard library only."""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
GENRES = ("platformer", "survival", "puzzle")
COUNT_MAX = 64
#: ``interactive.play`` takes at most this many input rows.
INPUTS_MAX = 10_000


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The script gave no result worth using."""


def presses(genre: str, dice: random.Random, ticks: int, move: list[str], act: list[str]) -> list[dict[str, Any]]:
    """One play's input rows for a genre, in tick order; every press is let go before the play ends."""
    rows: list[dict[str, Any]] = []
    last = ticks - 1

    def down(tick: int, action: str) -> None:
        rows.append({"tick": tick, "action": action, "down": True})

    def up(tick: int, action: str) -> None:
        rows.append({"tick": min(tick, last), "action": action, "down": False})

    if genre == "platformer":
        forward = move[0]
        down(0, forward)
        tick = dice.randint(10, 60)
        while tick < last - 2:
            if len(move) > 1 and dice.random() < 0.1:            # a step back, then on again
                held = dice.randint(8, 30)
                up(tick, forward)
                down(tick, move[1])
                up(tick + held, move[1])
                if tick + held + 1 < last:
                    down(tick + held + 1, forward)
                tick += held + 2
            elif act:
                action = dice.choice(act)
                down(tick, action)
                up(tick + dice.randint(3, 20), action)
            tick += dice.randint(21, 90)
    elif genre == "survival":
        tick, held = 0, None
        while tick < last - 2:
            turn = dice.choice(move)
            if turn != held:
                if held:
                    up(tick, held)
                down(tick, turn)
                held = turn
            if act and dice.random() < 0.3:
                action = dice.choice(act)
                down(tick + 1, action)
                up(tick + 1 + dice.randint(2, 10), action)
            tick += dice.randint(15, 60)
    else:
        every, tick = move + act, dice.randint(2, 20)
        while tick < last - 2:
            action = dice.choice(every)
            down(tick, action)
            up(tick + dice.randint(2, 4), action)
            tick += dice.randint(8, 40)
    rows.sort(key=lambda row: row["tick"])
    held: set[str] = set()
    for row in rows:
        (held.add if row["down"] else held.discard)(row["action"])
    return rows + [{"tick": last, "action": action, "down": False} for action in sorted(held)]


def bots(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"script", "genre", "count", "seed", "move", "act"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    genre, move, act = params.get("genre"), list(params.get("move") or []), list(params.get("act") or [])
    if genre not in GENRES or not move:
        raise Refusal(f"params.genre is one of {', '.join(GENRES)} and params.move names at least one of the game's actions")
    try:
        base = json.loads(Path(str(params["script"])).read_text())
        ticks = base["ticks"]
        fits = isinstance(base.get("schema"), str) and isinstance(ticks, int) and not isinstance(ticks, bool) and ticks >= 30
    except (ValueError, OSError, KeyError, TypeError):
        fits = False
    if not fits:
        raise Failure(f"{params['script']} is not an input script with its ticks (30 or more): write the game's goal, "
                      "milestones and ticks there, and this op fills in the inputs")
    count, seed = int(params.get("count", 8)), int(params.get("seed", 0))
    (OUT / "bots").mkdir(parents=True, exist_ok=True)
    listed = []
    for index in range(count):
        own = seed * 1_000_003 + index
        rows = presses(genre, random.Random(own), ticks, move, act)
        if len(rows) > INPUTS_MAX:
            raise Failure(f"a play of {ticks} ticks needs {len(rows)} inputs: interactive.play takes {INPUTS_MAX}")
        name = f"bots/{index + 1:04d}.json"
        (OUT / name).write_text(json.dumps({**base, "inputs": rows}, indent=1) + "\n")
        listed.append({"file": f"out/{name}", "seed": own, "inputs": len(rows)})
    (OUT / "bots.json").write_text(json.dumps(
        {"op": "interactive.bots", "genre": genre, "seed": seed, "move": move, "act": act, "ticks": ticks, "scripts": listed,
         "note": "the bots press by rule and by seed and do not see the game: a goal none of them reaches may still be reachable"},
        indent=1) + "\n")
    return {"scripts": count, "genre": genre}
