"""When each model, weights set, method, paper and toolkit was first published, for every place an agent chooses.

The data is ``docs/index/graph-published.json`` (written by ``docs/index/first_published.py`` from primary sources;
an unknown stays unknown with its reason). The text of an operation row is not decided here: the row's own renderer
(``ops.choice_line``) asks ``published_of`` for the date and prints nothing when it answers None.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DATES = HERE / "docs" / "index" / "graph-published.json"
GROUPS = HERE / "docs" / "index" / "model-groups.json"
#: The rule an agent reads beside a choice of model.
NEWEST_FIRST = ("Take the newest model that fits the licence and size rules; an older one only for the advantage its "
                "entry names (older_wins_when: a vertical task, a measured quality edge, size or speed).")
#: Where a bare model name is looked for, in order: a weights set pulled on demand, a weight baked into an image, a
#: graph model node, then a tool or repository node (a package such as silero-vad).
KINDS = ("weights", "baked", "model", "tool", "repo")


def _read(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


@functools.lru_cache(maxsize=1)
def dates() -> dict[str, dict[str, Any]]:
    """Every dated subject (``weights:<name>``, ``baked:<name>``, ``model:<id>``, ...) and its row; empty when the
    file is absent (a worker image carries none)."""
    return (_read(DATES) or {}).get("dates", {})


@functools.lru_cache(maxsize=1)
def runs() -> dict[str, list[str]]:
    """What each operation runs (``op:<name>`` to the tools, models and weights sets it calls), from the same file."""
    return (_read(DATES) or {}).get("runs", {})


#: The most models or tools an operation's date line names; the rest are counted.
RUNS_SHOWN = 6


@functools.lru_cache(maxsize=None)
def op_published(name: str) -> dict[str, Any]:
    """When operation ``name`` was first published (the commit that first named it) and, newest first, when each
    model or tool it runs was: ``{added, runs: [{name, published}]}``; empty when the date file is absent or does not
    list the operation."""
    if f"op:{name}" not in dates():  # no date file (a worker image), or a film step this engine does not date
        return {}
    seen: dict[str, str | None] = {}
    for key in newest_first(list(runs().get(f"op:{name}", []))):  # a baked file and its tool node share a name
        seen.setdefault(key.split(":", 1)[1], published_of(key))
    return {"added": published_of(f"op:{name}"), "runs": [{"name": k, "published": d} for k, d in seen.items()]}


@functools.lru_cache(maxsize=None)
def op_line(name: str) -> str:
    """The sentence an agent reads when it lists or calls operation ``name``: its own first date, then what it runs
    with each first publication date, newest first; "" when the date file is absent."""
    row = op_published(name)
    if not row:
        return ""
    items = [f"{r['name']} ({r['published'] or 'date unknown'})" for r in row["runs"][:RUNS_SHOWN]]
    more = len(row["runs"]) - RUNS_SHOWN
    tail = f"; runs, newest first: {', '.join(items)}" + (f" and {more} more" if more > 0 else "") if items else ""
    return f" First published: this operation {row['added'] or 'date unknown'}{tail}."


def row_of(model_key: str) -> dict[str, Any] | None:
    """The row of ``model_key``: a full key (``baked:dinov2-small``) or a bare name tried as each of ``KINDS``."""
    table = dates()
    if model_key in table:
        return table[model_key]
    for kind in KINDS:
        if f"{kind}:{model_key}" in table:
            return table[f"{kind}:{model_key}"]
    return None


def published_of(model_key: str) -> str | None:
    """The ISO date ``model_key`` was first published, at the precision held; None when unknown or not listed."""
    table = dates()
    for key in (model_key, *(f"{kind}:{model_key}" for kind in KINDS)):
        if (table.get(key) or {}).get("first_published"):
            return table[key]["first_published"]
    return None


def newest_first(model_keys: list[str]) -> list[str]:
    """``model_keys`` ordered newest first; unknown dates last, in their given order."""
    known = sorted((k for k in model_keys if published_of(k)), key=lambda k: published_of(k) or "", reverse=True)
    return known + [k for k in model_keys if not published_of(k)]


BOUNDARIES = HERE / "docs" / "index" / "model-boundaries.json"
#: The most words a model's one line may hold wherever a model is listed (Bell, 14 Dec: clear boundaries).
LINE_WORDS = 25


@functools.lru_cache(maxsize=1)
def boundaries() -> dict[str, dict[str, Any]]:
    """Each model's ``best_for``, ``not_for``, ``instead`` and ``costs``, each ``{text, evidence}`` (empty text where
    no evidence was found); empty when the file is absent."""
    return (_read(BOUNDARIES) or {}).get("models", {})


def _key(model_key: str) -> str | None:
    if model_key in boundaries() or model_key in dates():
        return model_key
    return next((f"{kind}:{model_key}" for kind in KINDS
                 if f"{kind}:{model_key}" in boundaries() or f"{kind}:{model_key}" in dates()), None)


def line(model_key: str) -> str:
    """One line of at most ``LINE_WORDS`` words: "published <date>. Best for X. Not for Y: use Z." Parts without
    evidence are left out; when the whole is too long, the alternative goes first, then the limit."""
    key = _key(model_key) or model_key
    day = published_of(key)
    row = boundaries().get(key, {})
    text = lambda field: str((row.get(field) or {}).get("text") or "").strip().rstrip(".")  # noqa: E731
    head = f"published {day}." if day else "published: unknown."
    best = f" Best for {text('best_for')}." if text("best_for") else ""
    limit, instead = text("not_for"), text("instead")
    tails = []
    if limit and instead:
        tails.append(f" Not for {limit}: use {instead}.")
    if limit:
        tails.append(f" Not for {limit}.")
    if instead and not limit:
        tails.append(f" Else use {instead}.")
    for tail in [*tails, ""]:
        out = head + best + tail
        if len(out.split()) <= LINE_WORDS:
            return out
    return head
