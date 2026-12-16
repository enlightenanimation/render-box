"""Second rankings beside the word index, and answers shaped for an agent.

The word index in ``guides.py`` stays the search. This module adds, all without a model at search time:

* written requests: each operation, skill, style and system page's requests in English and Chinese, written once
  at build time (``docs/index/build_asks.py`` into ``docs/index/page-asks.json``), searched as words and fused
  with the word ranking by reciprocal rank; and the Chinese names of every grid entry, which the grid lookup reads.
* a walk over our own graph from the first matches, for briefs that need several pages.
* cards: the answer an agent reads, cut to a token budget: path, title, one line, why it matched and the next
  pages to read, and the plan a request implies (the project type's skill, the style page and the operations).

A dense retriever (multilingual-e5-small) was measured beside these on index-eval's held-out fifth (14 Dec 2026)
and removed: it moved held-out recall at one by one question and lost on the dev split.
"""
from __future__ import annotations

import functools
import json
import os
import re
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

HERE = Path(__file__).resolve().parent
#: Reciprocal-rank constant for every fusion here.
RRF_K = 60
_HAN = re.compile(r"[㐀-鿿]")


def tokens(text: str) -> int:
    """A cheap token estimate: a Chinese character is about one token, other text about four characters a token."""
    han = len(_HAN.findall(text))
    return han + (len(text) - han + 3) // 4


def page_texts(guides: Any) -> dict[str, str]:
    """Every searchable path as a context header (type, family, neighbours), its words and its questions: what
    ``docs/index/build_asks.py`` shows the writer of its requests."""
    nodes = {node["page"]: node for node in guides.graph["nodes"]}
    names = {node["id"]: node["name"] for node in guides.graph["nodes"]}
    near: dict[str, list[str]] = {}
    for edge in guides.graph["edges"]:
        if edge["from"] in names and edge["to"] in names:
            near.setdefault(edge["from"], []).append(f"{edge['type']} {names[edge['to']]}")
            near.setdefault(edge["to"], []).append(f"{edge['type']} of {names[edge['from']]}")
    phrases = {entry["path"]: entry for key in ("docs", "skills", "examples") for entry in guides.index[key]}
    texts = {}
    for row in (*guides.rows, *guides.node_rows):
        node = nodes.get(row["path"]) or {}
        kind = row.get("type") or row["kind"]
        family = node["id"].split(":", 1)[1].split(".")[0] if node.get("type") == "op" else ""
        header = " | ".join(x for x in (kind, family, row["title"]) if x)
        links = "; ".join(near.get(node.get("id"), ())[:8])
        entry = phrases.get(row["path"], {})
        questions = [*(node.get("aliases") or ()), *((entry.get("search_phrases") or {}).values()),
                     *(entry.get("sections") or ())]
        body = [header, row["description"][:700]]
        if links:
            body.append("Linked: " + links)
        if questions:
            body.append("Asked as: " + "; ".join(dict.fromkeys(q for q in questions if q))[:500])
        texts[row["path"]] = "\n".join(body)
    return texts


def blend(matches: list[dict], hits: Sequence[tuple[str, float]], rows: Mapping[str, Mapping[str, Any]], *,
          weight: float, floor: float, pin: int, pinned: int, limit: int, abstained: bool, via: str) -> list[dict]:
    """Fuse a second ranking into the word ranking by reciprocal rank. The first ``pinned`` matches, and at least
    ``pin`` of them, keep their places; an abstained request, or a zero weight, keeps the word answer. A page only
    the second ranking found, scored below ``floor``, joins below every word match: one shared word ("代理" in a
    question about proxies) is not enough to stand above a page the request's own words found. A request the word
    index left empty takes only hits scored ``floor`` or above."""
    if abstained or weight <= 0:
        return matches
    if not matches:
        hits = [(p, s) for p, s in hits if s >= floor]
    pinned = max(pinned, min(pin, len(matches)))
    score: dict[str, float] = {}
    for rank, match in enumerate(matches[pinned:]):
        score[match["path"]] = score.get(match["path"], 0) + 1 / (RRF_K + rank)
    for rank, (path, _) in enumerate(hits):
        if path in rows:
            score[path] = score.get(path, 0) + weight / (RRF_K + rank)
    own = {m["path"]: m for m in matches}
    head = matches[:pinned]
    taken = {m["path"] for m in head}
    weak = {p for p, s in hits if s < floor and p not in own}
    order = [p for p in sorted(score, key=lambda p: (p in weak, -score[p])) if p not in taken]
    tail = [own.get(p) or {**_shown(rows[p]), "matched": [], "via": [via]} for p in order]
    return [*head, *tail][:limit]


# ---------------------------------------------------------------------------------------------------------------
# The requests each page answers (``docs/index/page-asks.json``, written once by ``docs/index/build_asks.py``),
# searched as words: no model at search time, so the one-line host has them too.

ASKS = HERE / "docs" / "index" / "page-asks.json"
#: On: with its rules a standalone guide that has no requests keeps its place, test_render_guide_recall is 32 of 32,
#: and the held-out first answer is 0.734 with the lane and walk on against 0.705 off (319 questions, 14 Dec 2026).
#: RENDER_ASKS_WE=0 RENDER_ASKS_WZ=0 turns it off for measuring.
ASKS_WEIGHT = float(os.environ.get("RENDER_ASKS_WE", "1"))
ASKS_WEIGHT_HAN = float(os.environ.get("RENDER_ASKS_WZ", "3"))
ASKS_PIN = int(os.environ.get("RENDER_ASKS_PIN", "0"))
ASKS_PIN_HAN = int(os.environ.get("RENDER_ASKS_PINZ", "0"))
#: A request the word index left empty takes a page only when that page's requests hold this share of the
#: request's word weight.
ASKS_FLOOR = float(os.environ.get("RENDER_ASKS_FLOOR", "0.35"))
ASKS_FLOOR_HAN = float(os.environ.get("RENDER_ASKS_FLOORZ", "0.25"))
ASKS_TOP = 30
_WORD = re.compile(r"[a-z0-9]+")
_STOP = frozenset("a an the to of for in on and or with my me i it is be can how what do does from by into this "
                  "that your use using make".split())


def _stem(word: str) -> str:
    for end in ("ing", "ed", "es", "s"):
        if len(word) > len(end) + 3 and word.endswith(end):
            return word[: -len(end)]
    return word


def ask_terms(text: str) -> list[str]:
    """English words (stemmed, common words dropped), and each Chinese character pair and character."""
    low = re.sub(r"\b([a-z])-([a-z]{2,})", r"\1\2 \2", text.casefold())  # "b-roll": broll and roll
    terms = [_stem(w) for w in _WORD.findall(low) if w not in _STOP]
    for run in re.findall(r"[㐀-鿿]+", low):
        terms += [run[i:i + 2] for i in range(len(run) - 1)] or [run]
    return terms


class Asks:
    """BM25 over each page's written requests; a hit's score is the share of the request's word weight it holds."""

    def __init__(self, pages: Mapping[str, Mapping[str, Sequence[str]]]) -> None:
        import math

        self.paths = list(pages)
        self.bags = []
        df: dict[str, int] = {}
        for path in self.paths:
            bag: dict[str, int] = {}
            for q in (*pages[path].get("en", ()), *pages[path].get("zh", ())):
                for t in ask_terms(q):
                    bag[t] = bag.get(t, 0) + 1
            self.bags.append(bag)
            for t in bag:
                df[t] = df.get(t, 0) + 1
        n = len(self.paths)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
        self.unknown = math.log(1 + (n + 0.5) / 0.5)
        lengths = [sum(b.values()) for b in self.bags]
        self.mean = sum(lengths) / max(n, 1)
        self.lengths = lengths

    @classmethod
    def load(cls) -> "Asks | None":
        try:
            pages = dict(json.loads(ASKS.read_text(encoding="utf-8"))["pages"])
        except (OSError, ValueError, KeyError):
            return None
        return cls({**declared_asks(), **pages})

    @functools.lru_cache(maxsize=512)
    def top(self, query: str, k: int = ASKS_TOP) -> tuple[tuple[str, float], ...]:
        terms = list(dict.fromkeys(ask_terms(query)))
        total = sum(self.idf.get(t, self.unknown) for t in terms) or 1.0
        found = []
        for i, bag in enumerate(self.bags):
            hit = [t for t in terms if t in bag]
            if not hit:
                continue
            norm = 1.2 * (0.25 + 0.75 * self.lengths[i] / self.mean)
            bm25 = sum(self.idf[t] * bag[t] * 2.2 / (bag[t] + norm) for t in hit)
            found.append((bm25, sum(self.idf[t] for t in hit) / total, self.paths[i]))
        found.sort(reverse=True)
        return tuple((path, share) for _, share, path in found[:k])

    @functools.lru_cache(maxsize=512)
    def shares(self, query: str) -> dict[str, float]:
        """Every page whose requests hold any word of this request, with the share of its word weight held."""
        return dict(self.top(query, len(self.paths)))


#: The requests a skill's own description declares it serves: ``Use it for "a", "b"`` up to its "Not for".
_USE_FOR = re.compile(r"\bUse (?:it|this) for (.*?)(?:\.\s+Not for\b|$)", re.S)


def declared_asks() -> dict[str, dict[str, list[str]]]:
    """A skill with no written requests (one added after ``page-asks.json`` was written) answers the requests its
    own description quotes, for its file and its graph page. Written requests, where present, replace these."""
    try:
        skills = json.loads((ASKS.parent / "index.json").read_text(encoding="utf-8"))["skills"]
    except (OSError, ValueError, KeyError):
        return {}
    out: dict[str, dict[str, list[str]]] = {}
    for skill in skills:
        said = _USE_FOR.search(skill.get("description") or "")
        quoted = re.findall(r'"([^"]{3,120})"', said.group(1)) if said else []
        if quoted:
            for path in (skill["path"], f"docs/graph/nodes/skill/{skill['name']}.md"):
                out[path] = {"en": quoted}
    return out


#: The walk over our own graph for briefs that need several pages: from the first ``WALK_SEEDS`` matches to their
#: typed neighbours (a skill's operations, a page's linked operations, styles and systems), each neighbour scored
#: by the seeds' ranks times the share of the request its own written requests hold.
#: On with the requests lane it reads its shares from (measured together, see above). RENDER_WALK_W=0 turns it off.
WALK_WEIGHT = float(os.environ.get("RENDER_WALK_W", "1"))
WALK_SEEDS = int(os.environ.get("RENDER_WALK_SEEDS", "3"))
WALK_MIN = float(os.environ.get("RENDER_WALK_MIN", "0.2"))
WALK_TYPES = frozenset(("op", "skill", "style", "system"))


def walk(matches: list[dict], rows: Mapping[str, Mapping[str, Any]], query: str,
         beside: Any, pinned: int = 0, limit: int = 8) -> list[dict]:
    lane = asks()
    if lane is None or WALK_WEIGHT <= 0 or not matches:
        return matches
    share = lane.shares(query)
    score: dict[str, float] = {}
    # The walk completes the answer (a skill's operations, a look's style); a neighbour of the first match's own
    # type is an alternative to that answer, not a part of it, and the walk leaves it to the word ranking.
    first = rows.get(matches[0]["path"]) or {}
    rival = first.get("type") or first.get("kind")
    for rank, seed in enumerate(matches[:WALK_SEEDS]):
        if seed.get("via") and not seed.get("matched"):
            continue  # a page only a second ranking offered is a guess; walking from it compounds the guess
        for other in beside(seed["path"]):
            row = rows.get(other)
            kind = row and (row.get("type") or row["kind"])
            if row and kind in WALK_TYPES and kind != rival and share.get(other, 0) >= WALK_MIN:
                score[other] = score.get(other, 0) + share[other] / (RRF_K + rank)
    hits = sorted(score.items(), key=lambda kv: -kv[1])
    # The first match is where the walk starts: a neighbour it reached never stands above it.
    return blend(matches, hits, rows, weight=WALK_WEIGHT, floor=0.0, pin=1, pinned=pinned, limit=limit,
                 abstained=False, via="walk")


CHOICES = HERE / "docs" / "index" / "choices.jsonl"


@functools.cache
def choices() -> dict[str, tuple[str, str]]:
    """Each operation's boundary (``docs/index/choices.jsonl``) by graph id: the whole line an agent reads ("Best
    for X. Not for Y: use Z.") and the words the index ranks by, the best-for part alone, since the not-for words
    name the other operation's job."""
    try:
        rows = [json.loads(line) for line in CHOICES.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, ValueError):
        return {}
    out = {}
    for row in rows:
        if not row.get("best_for"):
            continue
        line = f"Best for {row['best_for']}."
        if row.get("not_for"):
            line += f" Not for {row['not_for']}" + (f": use {row['instead']}." if row.get("instead") else ".")
        out[f"op:{row['op']}"] = (line, row["best_for"])
    return out


@functools.cache
def names_zh() -> dict[str, list[str]]:
    """The Chinese names of each grid entry (project type, style, system) by graph id; none when the file is absent."""
    if os.environ.get("RENDER_ASKS") == "off":
        return {}
    try:
        return json.loads(ASKS.read_text(encoding="utf-8")).get("names_zh", {})
    except (OSError, ValueError):
        return {}


@functools.cache
def asks() -> Asks | None:
    return Asks.load() if os.environ.get("RENDER_ASKS") != "off" else None


def fuse_asks(matches: list[dict], rows: Mapping[str, Mapping[str, Any]], query: str, pinned: int = 0,
              limit: int = 8, abstained: bool = False) -> list[dict]:
    lane = asks()
    if lane is None:
        return matches
    han = bool(_HAN.search(query))
    return blend(matches, lane.top(query), rows, weight=ASKS_WEIGHT_HAN if han else ASKS_WEIGHT,
                 floor=ASKS_FLOOR_HAN if han else ASKS_FLOOR,
                 pin=ASKS_PIN_HAN if han else ASKS_PIN, pinned=pinned, limit=limit, abstained=abstained,
                 via="asks")


def _shown(row: Mapping[str, Any]) -> dict[str, Any]:
    keep = ("kind", "path", "title", "description", "node", "type")
    return {key: row[key] for key in keep if key in row}


# ---------------------------------------------------------------------------------------------------------------
# Answers shaped for an agent.

def _line(text: str, limit: int = 160) -> str:
    text = " ".join((text or "").split())
    cut = re.split(r"(?<=[.;])\s", text, maxsplit=1)[0]
    return cut if len(cut) <= limit else cut[:limit - 1].rstrip() + "…"


_PUBLISHED: dict[str, Any] | None = None


def published(node: str) -> str | None:
    """"published 2025-11-25" (or "published: unknown") for a model, method, paper or toolkit node; None otherwise.
    Read from ``docs/index/graph-published.json``, so a card shows the date beside the choice."""
    global _PUBLISHED
    if _PUBLISHED is None:
        path = Path(__file__).resolve().parent / "docs/index/graph-published.json"
        _PUBLISHED = json.loads(path.read_text(encoding="utf-8"))["dates"] if path.is_file() else {}
    row = _PUBLISHED.get(node)
    if row is None:
        return None
    return f"published {row['first_published']}" if row.get("first_published") else "published: unknown"


def card(match: Mapping[str, Any], links: Sequence[tuple[str, str]] = ()) -> dict[str, Any]:
    out = {"path": match["path"], "title": match["title"], "kind": match.get("type") or match.get("kind"),
           "line": _line(match.get("description", ""))}
    when = published(str(match.get("node") or ""))
    if when:
        out["published"] = when
    if match.get("choice"):
        out["choice"] = match["choice"]
    why = [w for w in match.get("matched") or () if w][:3]
    if why:
        out["why"] = why
    nxt = [dst for relation, dst in links if not relation.startswith("inverse:")][:3]
    if nxt:
        out["next"] = nxt
    return out


# --- grid cell cards: the two lessons joined at answer time ---------------------------------------------------

#: The fewest read sources a lesson needs for its half to count; how many each half shows on a card; the most
#: pitfalls and checks a card carries.
HALF_SOURCES = 3
SOURCES_PER_HALF = 2
MOST = 6
#: A ``family.name`` word, and the endings that make it a file name instead of an operation.
OPNAME = re.compile(r"\b([a-z0-9_]+)\.([a-z0-9_]+)\b")
FILE_ENDS = frozenset("json js py xml csv md html svg step stl glb ply png mp4 wav obj fbx blend usd gltf txt".split())


def named_ops(text: str, families: set[str]) -> list[str]:
    """The ``family.name`` words of ``text`` whose family is an operation family (a file name is not one)."""
    return [m.group(0) for m in OPNAME.finditer(text) if m.group(1) in families and m.group(2) not in FILE_ENDS]


def items(half: Mapping[str, Any] | None, field: str) -> list[tuple[str, Any]]:
    """A lesson field as (text, from) pairs, from either form."""
    raw, froms = (half or {}).get(field) or (), (half or {}).get(f"{field}_from") or ()
    out = []
    for i, item in enumerate(raw):
        if isinstance(item, Mapping):
            out.append((str(item.get("text", "")), item.get("from")))
        else:
            out.append((str(item), froms[i] if i < len(froms) else None))
    return [(t, f) for t, f in out if t.strip()]


def read_sources(half: Mapping[str, Any] | None) -> list[Mapping[str, Any]]:
    """A lesson's sources that count: all of them in the first form, the read ones once ``read`` is recorded."""
    sources = list((half or {}).get("sources") or ())
    return [s for s in sources if s.get("read")] if any("read" in s for s in sources) else sources


def cites(half: Mapping[str, Any] | None, origin: Any) -> str:
    sources = (half or {}).get("sources") or ()
    if isinstance(origin, int) and 0 <= origin < len(sources):
        return str(sources[origin].get("by") or sources[origin].get("title") or "")
    return "ours" if origin == "ours" else ""


def _first_op_at(step: str, route_ops: list[str], families: set[str]) -> float:
    for name in named_ops(step, families):
        if name in route_ops:
            return route_ops.index(name)
    return float("inf")


def merge(project: Mapping[str, Any] | None, style: Mapping[str, Any] | None, route: str,
          ops: set[str]) -> tuple[list[dict[str, str]], list[str]]:
    """The two halves' steps in one order, and the conflicts named.

    The project type's steps are the spine, in their own order. A style step that names an operation the project
    also gives a step for stands just after that step, and the pair is named as a conflict for the agent to settle
    by the brief. A style step that names another operation of the route goes after the last project step at or
    before that operation in the route. One that names none goes before the first project step of the route's last
    operation (the finish), else at the end. The style's own steps keep their order."""
    families = {name.split(".")[0] for name in ops}
    route_ops = named_ops(route, families)
    last = len(route_ops) - 1
    out = [{"step": s, "from": "project", "cites": cites(project, f), "_at": _first_op_at(s, route_ops, families),
            "_ops": set(named_ops(s, families))} for s, f in items(project, "steps")]
    conflicts = []
    for step, origin in items(style, "steps"):
        at, own = _first_op_at(step, route_ops, families), set(named_ops(step, families))
        spine = [(i, s) for i, s in enumerate(out) if s["from"] == "project"]
        same = [i for i, s in spine if own & s["_ops"]]
        if same:
            i = same[-1]
            conflicts.append(", ".join(sorted(own & out[i]["_ops"])) +
                             ": the project type and the style each give a step; settle it by the brief")
        elif at != float("inf"):
            i = max([i for i, s in spine if s["_at"] <= at], default=-1)
        else:
            finish = [i for i, s in spine if last >= 0 and s["_at"] == last]
            i = finish[0] - 1 if finish else len(out) - 1
        while not same and i + 1 < len(out) and out[i + 1]["from"] == "style":
            i += 1
        out.insert(i + 1, {"step": step, "from": "style", "cites": cites(style, origin), "_at": at, "_ops": own})
    return [{k: s[k] for k in ("step", "from", "cites") if s.get(k)} for s in out], conflicts


def alternate(a: Iterable[str], b: Iterable[str], most: int) -> list[str]:
    a, b, out = list(a), list(b), []
    for i in range(max(len(a), len(b))):
        for side in (a, b):
            if i < len(side) and side[i] not in out:
                out.append(side[i])
    return out[:most]


def short_source(source: Mapping[str, Any], half: str) -> dict[str, Any]:
    """A lesson source as a card lists it; a title that carries a web address loses it (the link is ``url``)."""
    out = {"for": half, **{k: source[k] for k in ("url", "title", "by", "kind") if k in source}}
    if "title" in out:
        out["title"] = re.sub(r"\s*(?:https?://|www\.)\S+", "", str(out["title"])).strip()
    return out


#: The line every card carries, as the loop contract states it.
ASK = ("Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words "
       "before you guess.")
_LADDER = re.compile(r"^\*\*Ladder\.\*\*\s*(.+)$", re.M)


def ladder(markdown: str) -> list[dict[str, str]]:
    """The rungs of a page's Loop ladder (``**Ladder.** 1 what, check: how · 2 ...``): what each round gets right
    and the measured check that ends it."""
    found = _LADDER.search(markdown or "")
    if not found:
        return []
    body = re.split(r"\.\s+Use the lowest rung", found.group(1))[0]
    out = []
    for part in body.split(" · "):
        get, _, check = re.sub(r"^\s*\d+\s+", "", part.strip()).partition(", check: ")
        if get.strip():
            out.append({"get": get.strip(), "check": check.strip().rstrip(".")})
    return out


def _words(text: str) -> set[str]:
    return {_stem(w) for w in _WORD.findall(str(text).casefold()) if w not in _STOP and len(w) > 3}


def rounds(lesson: Sequence[Mapping[str, Any]], project: Sequence[Mapping[str, str]],
           side: Sequence[Mapping[str, str]] = (), brief: Sequence[str] = ()) -> list[dict[str, Any]]:
    """The card's steps grouped by round. The rounds are the look brief's ``complexity_steps`` when the cell has a
    brief, else the project type's ladder beside the style's; each round ends on the ladder checks that fall to it.
    Each merged lesson step goes to the round its words share most with, rounds never going back."""
    n = len(brief) or max(len(project), len(side))
    if not n:
        return []
    def at(rungs: Sequence[Mapping[str, str]], i: int) -> int | None:  # noqa: E306
        return min(len(rungs) - 1, i * len(rungs) // n) if rungs else None
    out, seen = [], set()
    for i in range(n):
        title, checks = ([brief[i]] if brief else []), []
        for tag, rungs in (("P", project), ("S", side)):
            k = at(rungs, i)
            if k is None or (tag, k) in seen:
                continue
            seen.add((tag, k))
            if not brief:
                title.append(rungs[k]["get"])
            if rungs[k]["check"]:
                checks.append(rungs[k]["check"])
        out.append({"round": " / ".join(title), "check": "; ".join(checks), "steps": []})
    steps = list(lesson)
    m = len(steps)
    if m:
        bags = [_words(r["round"] + " " + r["check"]) for r in out]
        score = [[len(_words(s["step"]) & bags[i]) - 0.5 * abs(i / n - j / m) for i in range(n)]
                 for j, s in enumerate(steps)]
        best = [score[0][:]]  # best[j][i]: the best total with step j in round i, rounds never going back
        for j in range(1, m):
            run, row = float("-inf"), []
            for i in range(n):
                run = max(run, best[j - 1][i])
                row.append(run + score[j][i])
            best.append(row)
        i = max(range(n), key=lambda k: best[m - 1][k])
        for j in range(m - 1, -1, -1):
            out[i]["steps"].insert(0, ("P: " if steps[j]["from"] == "project" else "S: ") + steps[j]["step"])
            if j:
                i = max(range(i + 1), key=lambda k: best[j - 1][k])
    return out


def cell_annex(project: str, style: str, makers: Iterable[Mapping[str, Any]] = (),
               pipelines: Iterable[Mapping[str, Any]] = (), ready: Mapping[str, Mapping[str, Any]] | None = None
               ) -> dict[str, Any]:
    """The two lines a card takes from other files, when they exist: ``hosted``, the project type's maker decision
    (``generator first``, ``code first`` or ``mixed``, and why; a row may narrow it to one style), and ``pipeline``,
    the production pipeline the cell follows and, when a stage lists the project type, that stage. ``questions``: up
    to three ready questions from ``ready`` (``fact-questions.json``'s entries, each answered by a fact of its own
    entry): the project type's first, the style's or system's first, then the project type's second."""
    out: dict[str, Any] = {}
    ready = ready or {}
    first = list((ready.get(f"project:{project}") or {}).get("ready") or ())
    other = list((ready.get(f"style:{style}") or ready.get(f"column:{style}") or {}).get("ready") or ())
    asked = list(dict.fromkeys(str(q) for q in (first[:1] + other[:1] + first[1:2]) if q))
    if asked:
        out["questions"] = asked
    best = None
    for row in makers:
        if row.get("project") == project and row.get("style") in (None, style):
            if best is None or row.get("style") == style:
                best = row
    if best and best.get("decision"):
        out["hosted"] = f"{best['decision']}: {best.get('reason', '')}".strip().rstrip(":")
    for entry in pipelines:
        if project in (entry.get("projects") or ()) or style in (entry.get("styles") or ()):
            name = str(entry.get("id") or entry.get("kind") or "")
            stage = next((str(st.get("stage") or st.get("name")) for st in entry.get("stages") or ()
                          if project in (st.get("projects") or ())), "")
            out["pipeline"] = f"{name} > {stage}" if stage else name
            break
    return out


def join_cell(row: Mapping[str, Any], lessons: Mapping[str, Mapping[str, Any]], ops: set[str],
              annex: Mapping[str, Any] | None = None, loop: Mapping[str, Sequence[Any]] | None = None) -> dict[str, Any]:
    """A grid cell's card as an agent reads it: the cell's own stored fields (``grid-cells.jsonl``: route, proof,
    leads, searches, pointers to its two lessons) joined with the project type's and the style's lessons. Steps
    merge in the route's order, pitfalls and checks alternate, and the status follows: ``proven`` with a read
    proof, ``halves`` when both lessons stand on enough read sources, else ``open`` with the halves ``missing``."""
    side = "style" if "style" in row else "column"
    pkey, skey = row["lessons"]["project"], row["lessons"][side]
    project, style = lessons.get(pkey), lessons.get(skey)
    lesson, conflicts = merge(project, style, row["route"], ops)
    whole = [h for h in (project, style) if h and len(read_sources(h)) >= HALF_SOURCES]
    status = "proven" if row.get("proof") else "halves" if len(whole) == 2 else "open"
    out: dict[str, Any] = {k: row[k] for k in ("project", side, "fit", "route")}
    out.update(status=status, lesson=lesson)
    out.update({k: v for k, v in (annex or {}).items() if k in ("pipeline", "hosted") and v})
    out["ask"] = {"say": ASK, **({"questions": list(annex["questions"])} if (annex or {}).get("questions") else {})}
    if loop:
        grouped = rounds(lesson, loop.get("project") or (), loop.get("side") or (), loop.get("brief") or ())
        if grouped:
            out["rounds"] = grouped
    if conflicts:
        out["conflicts"] = conflicts
    if status == "open":
        out["missing"] = [k for k, h in ((pkey, project), (skey, style)) if not h or len(read_sources(h)) < HALF_SOURCES]
    out["proof"] = list(row.get("proof") or ())
    if row.get("leads"):
        out["leads"] = list(row["leads"])
    out["sources"] = [short_source(s, k) for k, h in ((pkey, project), (skey, style))
                      for s in read_sources(h)[:SOURCES_PER_HALF]]
    texts = lambda h, f: [t for t, _ in items(h, f)]  # noqa: E731
    out["pitfalls"] = alternate(texts(project, "pitfalls"), texts(style, "pitfalls"), MOST)
    out["checks"] = alternate(texts(project, "checks"), texts(style, "checks"), MOST)
    out["searched"] = list(dict.fromkeys([*(row.get("searched") or ()), *(project or {}).get("searched", ()),
                                          *(style or {}).get("searched", ())]))
    return out


#: The most of a ``budget`` a cell's card may take; the rest goes to the matched pages' cards.
CARD_SHARE = 0.85
#: Tokens of the card kept for the pipeline pointer, the hosted line and the ask line with its ready questions,
#: whether or not their files exist yet; the rest of the card never uses them.
ROOM = {"pipeline": 20, "hosted": 40, "ask": 70}


def _within(text: str, room: int) -> str:
    words = str(text).split()
    while words and tokens(" ".join(words)) > room:
        words.pop()
    return " ".join(words)


def _cost(value: Any) -> float:
    return tokens(json.dumps(value, ensure_ascii=False))


def cell_card(card: Mapping[str, Any], budget: float) -> dict[str, Any]:
    """A grid cell's card as the plan carries it, cut to ``budget`` tokens.

    First the pipeline pointer, the hosted line and the ask line with its questions, each in a reserved room. Then
    the rounds: what to get right in each round, the merged steps that belong to it (``P`` from the project type,
    ``S`` from the style or system) and the measured check that ends it; without rounds, the steps in one list. Then
    conflicts, checks, pitfalls and the proof, leads or sources. Cut in this order: pitfalls, checks and the extra
    sources to one; steps to one a round, the latest first; pitfalls, checks and sources to none; each round's check
    to its first clause; steps to none; then the last rounds, keeping two. The first proof stays."""
    head: dict[str, Any] = {"status": card["status"]}
    for key in ("pipeline", "hosted"):
        if card.get(key):
            head[key] = _within(card[key], ROOM[key])
    ask = {"say": (card.get("ask") or {}).get("say", ASK), "questions": list((card.get("ask") or {}).get("questions") or ())}
    while ask["questions"] and _cost(ask) > ROOM["ask"]:
        ask["questions"].pop()
    head["ask"] = ask if ask["questions"] else {"say": ask["say"]}
    budget -= sum(ROOM.values())
    out: dict[str, Any] = {}
    if card.get("missing"):
        out["missing"] = card["missing"]
    grouped = [{"round": r["round"], "steps": list(r["steps"]), "check": r["check"]} for r in card.get("rounds") or ()]
    if grouped:
        out["rounds"] = grouped
    else:
        out["steps"] = [("P: " if s["from"] == "project" else "S: ") + s["step"] for s in card.get("lesson") or ()]
    for key in ("conflicts", "checks", "pitfalls"):
        if card.get(key):
            out[key] = list(card[key])
    proof = [{"title": p["title"], "url": p["url"]} for p in card.get("proof") or ()]
    if proof:
        out["proof"] = proof
    elif card.get("leads"):  # pages that name both, not yet read: worth opening, prove nothing
        out["leads"] = [{"title": s["title"], "url": s["url"]} for s in card["leads"]]
    elif card.get("sources"):
        out["sources"] = [{"for": s["for"], "title": s["title"], "url": s["url"]} for s in card["sources"]]

    def over() -> bool:
        return _cost(out) > budget

    def trim(floors: Mapping[str, int]) -> None:
        for key, floor in floors.items():
            while len(out.get(key) or ()) > floor and over():
                out[key].pop()
            if key in out and not out[key]:
                del out[key]

    def thin(per_round: int) -> None:
        """The latest round with the most steps gives one up first; the last step of a half goes last."""
        while over():
            fat = [r for r in grouped if len(r["steps"]) > per_round]
            if not fat:
                return
            steps = max(reversed(fat), key=lambda r: len(r["steps"]))["steps"]
            count = Counter(x[:3] for r in grouped for x in r["steps"])
            spare = [i for i, x in enumerate(steps) if count[x[:3]] > 1]
            steps.pop(spare[-1] if spare else -1)

    trim({"pitfalls": 1, "checks": 1, "proof": 1, "leads": 1, "sources": 1, "steps": 6, "conflicts": 1})
    thin(1)
    trim({"pitfalls": 0, "checks": 0, "leads": 0, "sources": 0, "steps": 1, "conflicts": 0})
    for r in grouped:
        if over():
            r["check"] = re.split(r"[;:]", r["check"])[0].strip()
    thin(0)
    while len(grouped) > 2 and over():
        grouped.pop()
    for r in grouped:
        if not r["steps"]:
            del r["steps"]
    return {**head, **out}


def _fact_published(fact: Mapping[str, Any], rows: Mapping[str, Mapping[str, Any]] | None = None) -> str | None:
    fid = str(fact.get("id") or "")
    if fid.startswith("fact:"):
        when = published(fid.removeprefix("fact:"))
        if when:
            return when
    page = str(fact.get("page") or "")
    if page and rows and page in rows and rows[page].get("node"):
        when = published(str(rows[page]["node"]))
        if when:
            return when
    if page.startswith("docs/graph/nodes/") and page.endswith(".md"):
        parts = page.removeprefix("docs/graph/nodes/").removesuffix(".md").split("/", 1)
        if len(parts) == 2:
            return published(f"{parts[0]}:{parts[1]}")
    return None


def _enrich_fact(fact: Mapping[str, Any], rows: Mapping[str, Mapping[str, Any]] | None = None) -> dict[str, Any]:
    out = dict(fact)
    if not out.get("published"):
        when = _fact_published(out, rows)
        if when:
            out["published"] = when
    return out


def cards(answer: Mapping[str, Any], links: Mapping[str, Sequence[tuple[str, str]]], budget: int,
          skill_ops: Any = None, rows: Mapping[str, Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """The listing cut to ``budget`` tokens: a plan first (skill, style or system page, operations), then cards."""
    out: dict[str, Any] = {"schema": "render.docs_cards.v1"}
    plan = {}
    for key, label in (("grid", "style"), ("sim_grid", "system")):
        cell = answer.get(key) or {}
        if cell.get("project"):
            plan.setdefault("skill", cell["project"]["path"])
        if cell.get(label):
            plan[label] = cell[label]["path"]
        if cell.get("card") and "card" not in plan:
            plan["route"] = cell["card"]["route"]
            plan["card"] = cell_card(cell["card"], budget * CARD_SHARE)
    skills = answer.get("skills") or ()
    raw_facts = [_enrich_fact(f, rows) for f in (answer.get("facts") or ())]
    model_fact_query = (
        not answer.get("grid")
        and not answer.get("sim_grid")
        and not answer.get("pipeline")
        and bool(raw_facts)
        and raw_facts[0].get("kind") == "model"
    )
    if skills and not model_fact_query:
        plan.setdefault("skill", skills[0])
    ops = [m["title"] for m in answer.get("matches") or () if str(m.get("node", "")).startswith("op:")][:5]
    if not ops and plan.get("skill") and skill_ops:
        try:
            ops = list(skill_ops(plan["skill"]))[:5]
        except Exception:  # noqa: BLE001 - a plan without operations is still a plan
            ops = []
    if ops:
        plan["ops"] = ops
    choice = answer.get("short_list")
    if choice:  # the choice stands in for the cards, preserving the plan inside the same budget
        slim_plan = {k: plan[k] for k in ("skill", "style", "system") if k in plan}
        for chosen_plan in [p for p in (plan, slim_plan) if p]:
            probe: dict[str, Any] = {"schema": "render.docs_cards.v1", "plan": chosen_plan}
            if raw_facts:  # the fact that answers the question comes with the choice too
                probe["facts"] = raw_facts[:1]
            items = list(choice["items"])
            while len(items) > 2 and tokens(json.dumps({**probe, "short_list": {**choice, "items": items},
                                                        "more": 0, "tokens": budget}, ensure_ascii=False)) > budget:
                items.pop()
            full = {**probe, "short_list": {**choice, "items": items},
                    "more": max(0, len(answer.get("matches") or ()) - len(items))}
            cost = tokens(json.dumps({**full, "tokens": budget}, ensure_ascii=False))
            if cost <= budget:
                full["tokens"] = tokens(json.dumps({**full, "tokens": cost}, ensure_ascii=False))
                return full
        items = list(choice["items"])  # tight budget fallback: the short_list itself within budget
        while len(items) > 2 and tokens(json.dumps({**choice, "items": items}, ensure_ascii=False)) > budget:
            items.pop()
        if tokens(json.dumps({**choice, "items": items}, ensure_ascii=False)) <= budget:
            if raw_facts:
                out["facts"] = raw_facts[:1]
            out["short_list"] = {**choice, "items": items}
            out["more"] = max(0, len(answer.get("matches") or ()) - len(items))
            out["tokens"] = tokens(json.dumps(out, ensure_ascii=False))
            return out
        # too small a budget for a choice of two: the plan and cards
    if plan:
        out["plan"] = plan
    # The facts that answer the question, with their source and page: the first always, the rest within budget.
    facts = []
    for fact in raw_facts:
        if facts and tokens(json.dumps([*facts, fact], ensure_ascii=False)) > budget // 3:
            break
        facts.append(fact)
    if facts:
        out["facts"] = facts
    used = tokens(json.dumps(out, ensure_ascii=False))
    matches = list(answer["matches"] if "matches" in answer else answer.get("guides") or ())
    shown = []
    for match in matches:
        if rows and match["path"] in rows:
            own = rows[match["path"]]
            match = {**match, "description": match.get("description") or own.get("description", ""),
                     "choice": match.get("choice") or own.get("choice"),
                     "node": match.get("node") or own.get("node")}
        c = card(match, links.get(match["path"], ()))
        cost = tokens(json.dumps(c, ensure_ascii=False))
        if shown and used + cost > budget:
            break
        shown.append(c)
        used += cost
    out["cards"] = shown
    out["more"] = max(0, len(matches) - len(shown))
    out["tokens"] = used
    return out


SHORT_ASK = "Pick the one that fits, or ask again with the missing word."
SHORT_CHARS = 720  # the card view an agent reads: about 180 tokens


def short_list(matches: Sequence[Mapping[str, Any]], rows: Mapping[str, Mapping[str, Any]],
               nodes: Mapping[str, Mapping[str, Any]], chars: int = SHORT_CHARS) -> dict[str, Any] | None:
    """The first pages of an answer as a choice: up to five, each by its graph id with one line (an operation's
    boundary, "Best for X. Not for Y: use Z.", else the first sentence of the page's summary), within ``chars`` of
    JSON, and one instruction. A wrong first page is the search's commonest fault and the reader trusts it; laid side
    by side with what each is not for, the right one is picked far more often. None when fewer than two pages."""
    out: dict[str, Any] = {"items": [], "ask": SHORT_ASK}
    used, seen = len(json.dumps(out, ensure_ascii=False)), set()
    for match in matches:
        if len(out["items"]) == 5:
            break
        node = nodes.get(match["path"]) or {}
        page = match.get("node") or node.get("id") or match["path"]
        if page in seen:  # a skill's SKILL.md and its graph page are one page
            continue
        seen.add(page)
        own = rows.get(match["path"]) or {}
        line = match.get("choice") or own.get("choice") or _line(
            match.get("description") or own.get("description") or node.get("summary") or node.get("trigger") or "", 95)
        item: dict[str, Any] = {"id": page, "line": line}
        when = published(str(page))
        if when:
            item["published"] = when
        cost = len(json.dumps(item, ensure_ascii=False)) + 2
        if out["items"] and used + cost > chars:
            break
        out["items"].append(item)
        used += cost
    return out if len(out["items"]) > 1 else None


_NEAR_RANK = {
    "uses": 0,
    "teaches": 1,
    "style": 2,
    "verifies": 3,
    "implements": 4,
    "follows": 5,
}


def _near_rank(edge: tuple[str, str]) -> tuple[int, int]:
    relation = edge[0]
    if relation.startswith("inverse:"):
        base = relation.removeprefix("inverse:")
        return (1, _NEAR_RANK.get(base, len(_NEAR_RANK)))
    return (0, _NEAR_RANK.get(relation, len(_NEAR_RANK)))


def neighbours(path: str, links: Mapping[str, Sequence[tuple[str, str]]], rows: Mapping[str, Mapping[str, Any]],
               budget: int) -> dict[str, Any]:
    """A page's typed neighbours as cards, nearest relations first, cut to ``budget`` tokens."""
    out: dict[str, Any] = {"schema": "render.docs_near.v1", "path": path, "near": []}
    used = tokens(json.dumps(out))
    for relation, dst in sorted(links.get(path, ()), key=_near_rank):
        row = rows.get(dst)
        if not row:
            continue
        c = {"relation": relation, **card(row)}
        cost = tokens(json.dumps(c, ensure_ascii=False))
        if out["near"] and used + cost > budget:
            break
        out["near"].append(c)
        used += cost
    out["tokens"] = used
    return out
