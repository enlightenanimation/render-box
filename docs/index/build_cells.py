"""One card for every practised cell of the first grid: what an agent reads before it makes that project in that style.

Inputs, all in this folder:

- ``grid.json`` and ``grid-routes.jsonl``: the project types, the styles and each cell's fit and route.
- ``grid-lessons-projects.jsonl`` and ``grid-lessons-styles.jsonl``: for each project type and each style, the
  lesson practitioners published (sources, steps, pitfalls, checks, the searches that found them).
- ``grid-proof/*.jsonl`` (one file for each digger, joined in name order; of two rows for a cell the stronger
  verdict wins, at a tie the later): for a cell,
  ``verdict`` (``proven``, ``lead`` or ``none-found``), the searches made for it, and the sources found that show
  THIS project type in THIS style, each with the record of the script that fetched it (``check``). A source is
  proof only when the digger read the passage that shows the two together: ``read: true`` and ``shows`` (own
  words, under 15). A fetched page whose title or text names both sides but that nobody read is a ``lead``.

Output: ``grid-cells.jsonl``, one row a cell whose fit is not ``no``, in the order of ``grid-routes.jsonl``:
project, style, fit, route, status, lesson (the two halves' steps merged in the order of the route, each marked
with the half it came from), conflicts, proof, sources (a few of each half's own), pitfalls, checks, searched.

``status``: ``proven`` when a read source shows the project type and the style together; ``halves`` when both
halves have a lesson of three read sources or more and no combined source was read; ``open`` when a half is missing
or short. Leads (pages that name both, not yet read) ride along in ``leads`` and prove nothing.

A lesson's steps, pitfalls and checks are either objects ``{text, from}`` or strings with ``steps_from`` beside them;
``from`` is the index of the lesson's source or ``ours``. A card's step carries ``cites``: that source's maker.

The build is deterministic. ``lint(rows)`` returns what breaks the card rules (see ``RULES``); fetched text is data,
so a card never carries a link outside ``proof`` and ``sources`` nor a line that speaks to its reader as an
override. ``check_links(path)`` fetches every source of the proof file and writes its ``check`` record.

``python build_cells.py`` writes the cards and prints the counts; ``--lint`` prints the problems instead;
``--show <url> <project> <style>`` prints the few passages of a page that name either side, for the digger to read;
``--check <part.jsonl>`` fetches every unchecked source of one proof file (``--recheck``: every source), keeps only
live, rightly titled sources whose fetched title or text names both sides, sets each row's verdict, and rewrites
that file (no cards written).
"""

from __future__ import annotations

import datetime as _dt
import html
import json
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
import functools
from typing import Any, Iterable, Mapping

HERE = Path(__file__).resolve().parent
GRID = HERE / "grid.json"
ROUTES = HERE / "grid-routes.jsonl"
LESSONS = (HERE / "grid-lessons-projects.jsonl", HERE / "grid-lessons-styles.jsonl")
ENGINE = HERE.parent.parent
#: The two grids: each its entries, routes, lessons, cards file, the name of its column side and its pages' folder.
GRIDS = {
    "one": {"grid": GRID, "routes": ROUTES, "lessons": LESSONS, "cells": HERE / "grid-cells.jsonl",
            "side": "style", "folder": "styles"},
    "two": {"grid": HERE / "grid2.json", "routes": HERE / "grid2-routes.jsonl",
            "lessons": (HERE / "grid2-lessons-rows.jsonl", HERE / "grid2-lessons-columns.jsonl"),
            "cells": HERE / "grid2-cells.jsonl", "side": "column", "folder": "systems"},
}
BRIEFS = HERE / "grid-briefs.jsonl"
PROOF_DIR = HERE / "grid-proof"
CELLS = HERE / "grid-cells.jsonl"
INDEX = HERE / "index.json"

#: The fewest verified sources a half's lesson needs to count as proven.
#: How many of each half's own sources a card shows (the lessons files hold the rest).
#: The most pitfalls and checks a card carries, each half's first ones alternating.
#: Kinds a source may be (the lessons threads' kinds, plus a gallery of shipped pieces).
KINDS = frozenset({"breakdown", "making-of", "docs", "course", "tutorial", "talk", "shipped", "repository", "skill",
                   "paper", "gallery", "book"})
#: A line that addresses its reader as an override: fetched text must never steer an agent.
OVERRIDE = re.compile(r"\b(?:ignore|disregard|forget)\b.{0,40}\b(?:previous|prior|above|earlier|all|instructions?|"
                      r"rules?)\b|\bsystem prompt\b|\byou are now\b|\bnew instructions?\b|\boverride (?:the|your|all)\b|"
                      r"\bdo not tell the user\b|\bact as\b|\bjailbreak\b", re.I)
LINK = re.compile(r"https?://|www\.[a-z0-9-]+\.[a-z]", re.I)
#: ``shows`` is the digger's own words for the passage, fewer than this many.
SHOWS_WORDS = 15
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RULES = (
    "links only in proof, leads and sources",
    "every operation named exists",
    "every proof source carries a link-check record with its date",
    "no line speaks to its reader as an override",
    "no row that claims a lesson or a proof without searched",
    "a proven row's source names both the project type and the style in its fetched title or text, and was read",
)


def _engine_module(name: str):
    """A module of the engine folder, loaded by its path (this script runs on its own, outside the package)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"_cells_{name}", HERE.parents[1] / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_KI = _engine_module("knowledge_index")
HALF_SOURCES, SOURCES_PER_HALF, MOST = _KI.HALF_SOURCES, _KI.SOURCES_PER_HALF, _KI.MOST
named_ops, items, read_sources, merge, join_cell = _KI.named_ops, _KI.items, _KI.read_sources, _KI.merge, _KI.join_cell


def jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


#: Phrases a published page uses for an entry that its request aliases lack (a request says "op art optical", a
#: page says "op art"). Added when a verified page shows the entry under a name the grid does not know.
PROOF_WORDS = {
    "style:op-art-optical": ["op art", "op-art", "optical art"],
    "style:infrared-false-colour-photo": ["infrared", "full spectrum"],
    "project:brand-identity-and-style-guide": ["design language", "brand design", "brand portal"],
    "project:game-vfx-and-particle-effect": ["niagara", "vfx graph", "game vfx", "game effects"],
    "style:isometric-and-miniature": ["isometric", "miniature", "tilt-shift"],
    "project:seamless-loop-and-generative-artwork": ["loop", "loops", "generative art"],
    "project:packaging-and-label-design": ["packaging", "label", "can design", "bottle design"],
    "project:route-and-journey-map": ["route map", "map"],
}
#: Request phrases too loose to prove a page is about the entry.
LOOSE = frozenset({"breakdown", "archive", "a story about", "tells a story", "film festival", "opening scene", "character animator",
                   "puppet", "tweened", "story with scenes", "trailer for a film"})


def grid_names(grid: Mapping[str, Any] | None = None) -> dict[str, list[str]]:
    """``project:<slug>`` and ``style:<slug>`` to the phrases that name the entry on a published page: its name and
    the parts of its name (``Brand identity and style guide``: ``brand identity``, ``style guide``), its aliases
    but the loose ones, and ``PROOF_WORDS``."""
    grid = grid or json.loads(GRID.read_text(encoding="utf-8"))
    entries = [(f"project:{r['slug']}", r) for r in grid["rows"]] + [(f"style:{c['slug']}", c) for c in grid["columns"]]
    out = {}
    for key, entry in entries:
        parts = [p for p in re.split(r",| and | & |/", entry["name"].lower()) if len(p.strip()) > 3]
        phrases = [entry["name"], *parts, *entry.get("aliases", ()), *PROOF_WORDS.get(key, ())]
        out[key] = list(dict.fromkeys(p.strip().lower() for p in phrases if p and p.strip() and
                                      p.strip().lower() not in LOOSE))
    return out


def operations() -> set[str]:
    return {op["name"] for op in json.loads(INDEX.read_text(encoding="utf-8"))["ops"]}


def names_both(source: Mapping[str, Any], project: str, style: str) -> bool:
    """The page was fetched, alive, rightly titled, and its title or text names both sides: a lead at least."""
    seen = (source.get("check") or {}).get("seen") or {}
    return bool(seen.get(project) and seen.get(style) and (source.get("check") or {}).get("ok"))


def proven_source(source: Mapping[str, Any], project: str, style: str) -> bool:
    """A lead the digger read, with the passage that shows the two together in its own words (``shows``), on a page
    whose fetched body has text to read (``check.body``)."""
    shows = str(source.get("shows") or "").split()
    return (names_both(source, project, style) and source.get("read") is True and 0 < len(shows) < SHOWS_WORDS
            and bool((source.get("check") or {}).get("body")))


def own(cell: Mapping[str, Any], lessons: Mapping[str, Mapping[str, Any]], proof: Mapping[str, Any] | None,
        ops: set[str]) -> dict[str, Any]:
    """A cell's stored row: its own fields only (route, status, proof, leads, its proof searches) and pointers to
    its two lessons, which the docs search joins when it answers (``knowledge_index.join_cell``)."""
    side = "style" if "style" in cell else "column"
    pkey, skey = f"project:{cell['project']}", f"{side}:{cell[side]}"
    found = (proof or {}).get("sources", ())
    shown = [s for s in found if proven_source(s, pkey, skey)]
    leads = [s for s in found if names_both(s, pkey, skey) and not proven_source(s, pkey, skey)]
    row = {"project": cell["project"], side: cell[side], "fit": cell["fit"], "route": cell["route"],
           "lessons": {"project": pkey, side: skey}, "status": "", "proof":
           [{k: s[k] for k in ("url", "title", "by", "kind", "year", "shows", "read", "check") if k in s} for s in shown]}
    if leads:
        row["leads"] = [{k: s[k] for k in ("url", "title", "by", "kind") if k in s} for s in leads]
    row["searched"] = list((proof or {}).get("searched", ()))
    row["status"] = join_cell(row, lessons, ops)["status"]
    return row


def card(cell: Mapping[str, Any], lessons: Mapping[str, Mapping[str, Any]], proof: Mapping[str, Any] | None,
         ops: set[str]) -> dict[str, Any]:
    """The card as served: the stored row joined with its lessons."""
    return join_cell(own(cell, lessons, proof, ops), lessons, ops)


def load_lessons() -> dict[str, dict[str, Any]]:
    return {row["entry"]: row for g in GRIDS.values() for path in g["lessons"] if path.exists() for row in jsonl(path)}


@functools.lru_cache(maxsize=None)
def page_ladder(path: str) -> tuple[dict[str, str], ...]:
    page = ENGINE / path
    return tuple(_KI.ladder(page.read_text(encoding="utf-8"))) if page.exists() else ()


@functools.lru_cache(maxsize=None)
def _skills() -> dict[str, str]:
    return {r["slug"]: r["skill"] for g in GRIDS.values() for r in json.loads(g["grid"].read_text())["rows"]}


@functools.lru_cache(maxsize=None)
def _briefs() -> dict[tuple[str, str], list[str]]:
    out: dict[tuple[str, str], list[str]] = {}
    for row in jsonl(BRIEFS):
        out.setdefault((row["project"], row["style"]), list(row.get("complexity_steps") or ()))
    return out


def loop_for(row: Mapping[str, Any]) -> dict[str, Any]:
    """A cell's rounds as the docs search reads them: its two pages' ladders and its look brief's steps."""
    side, folder = ("style", "styles") if "style" in row else ("column", "systems")
    return {"project": page_ladder(f"skills/{_skills().get(row['project'], '')}/SKILL.md"),
            "side": page_ladder(f"docs/{folder}/{row[side]}.md"), "brief": _briefs().get((row["project"], row[side]), ())}


def joined(rows: Iterable[Mapping[str, Any]], lessons: Mapping[str, Mapping[str, Any]] | None = None,
           ops: set[str] | None = None) -> list[dict[str, Any]]:
    lessons, ops = load_lessons() if lessons is None else lessons, operations() if ops is None else ops
    return [join_cell(r, lessons, ops, None, loop_for(r)) for r in rows]


def build(grid: str = "one") -> list[dict[str, Any]]:
    lessons = load_lessons()
    if grid != "one":  # no proof is dug for the second grid yet
        ops = operations()
        return [own(c, lessons, None, ops) for c in jsonl(GRIDS[grid]["routes"]) if c["fit"] != "no"]
    rank = {"proven": 2, "lead": 1}
    proof: dict[tuple[str, str], dict[str, Any]] = {}
    for row in proof_rows():  # two diggers on one cell: the stronger verdict wins, else the later row
        key = (row["project"], row["style"])
        if key not in proof or rank.get(verdict(row), 0) >= rank.get(verdict(proof[key]), 0):
            proof[key] = row
    ops = operations()
    return [own(c, lessons, proof.get((c["project"], c["style"])), ops)
            for c in jsonl(ROUTES) if c["fit"] != "no"]


def _strings(value: Any, path: str = "") -> Iterable[tuple[str, str]]:
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, Mapping):
        for k, v in value.items():
            yield from _strings(v, f"{path}.{k}" if path else k)
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            yield from _strings(v, f"{path}[{i}]")


def lint(rows: Iterable[Mapping[str, Any]], ops: set[str] | None = None) -> list[str]:
    """Every break of ``RULES``, one line each: ``project/style: what``."""
    ops = operations() if ops is None else ops
    families = {name.split(".")[0] for name in ops}
    problems = []
    for row in rows:
        side = "style" if "style" in row else "column"
        at = f"{row.get('project')}/{row.get(side)}"
        pkey, skey = f"project:{row.get('project')}", f"{side}:{row.get(side)}"
        for path, text in _strings(row):
            url = re.fullmatch(r"(?:proof|sources|leads)\[\d+\]\.url", path)
            if LINK.search(text) and not url:
                problems.append(f"{at}: a link outside proof, leads and sources at {path}")
            if url and not text.startswith("https://") and not text.startswith("http://"):
                problems.append(f"{at}: {path} is not a link")
            if OVERRIDE.search(text):
                problems.append(f"{at}: a line speaks to its reader as an override at {path}")
            if not path.startswith(("proof", "sources", "leads", "searched")) and path != "route":
                for name in named_ops(text, families):
                    if name not in ops:
                        problems.append(f"{at}: {name} at {path} is no operation")
        for i, source in enumerate(row.get("proof", ())):
            check = source.get("check") or {}
            if not DATE.match(str(check.get("date", ""))) or "status" not in check:
                problems.append(f"{at}: proof[{i}] has no link-check record with its date")
            if source.get("kind") not in KINDS:
                problems.append(f"{at}: proof[{i}] kind {source.get('kind')!r} is not a known kind")
        claims = row.get("status") in ("proven", "halves") or row.get("proof") or row.get("lesson")
        if claims and not row.get("searched"):
            problems.append(f"{at}: no searched")
        if row.get("status") == "proven" and not any(proven_source(s, pkey, skey) for s in row.get("proof", ())):
            problems.append(f"{at}: proven, but no fetched, read source names and shows both the project type and the style")
    return problems


# --- link checks -------------------------------------------------------------------------------------------------

_YOUTUBE, _YT_GAP, _YT_LAST = threading.Lock(), 2.0, [0.0]
#: A page proves nothing unless its fetched body (beyond title and maker) holds at least this many words: a bare
#: video title, or a page the site would not serve, can be a lead only.
BODY_WORDS = 30
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Safari/605.1.15"


def _get(url: str, timeout: float = 20) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.8", "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - links a person reviews
        return r.status, r.read(3_000_000).decode("utf-8", "replace")


def fetch(url: str) -> dict[str, Any]:
    """Status, page title and plain text of ``url`` (YouTube by oEmbed: title and channel only)."""
    host = urllib.parse.urlparse(url).netloc.lower()
    try:
        if "youtube.com" in host or "youtu.be" in host:
            status, body = _get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe=""))
            data = json.loads(body)
            text = data.get("author_name", "")
            try:  # the video's own description, as its watch page carries it; one watch page at a time
                with _YOUTUBE:
                    time.sleep(max(0.0, _YT_GAP - (time.monotonic() - _YT_LAST[0])))
                    _YT_LAST[0] = time.monotonic()
                    _, page = _get(url)
                found = re.search(r'"shortDescription":"((?:[^"\\]|\\.)*)"', page)
                if found:
                    text += " " + json.loads(f'"{found.group(1)}"')
            except Exception:  # noqa: BLE001 - the title alone still makes a lead
                pass
            return {"status": status, "title": data.get("title", ""), "text": text}
        status, body = _get(url)
    except Exception as exc:  # noqa: BLE001 - a dead link is a record, not a crash
        return {"status": getattr(exc, "code", 0) or 0, "title": "", "text": "", "error": type(exc).__name__}
    title = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    og = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']*)', body, re.I)
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    name = html.unescape((title.group(1) if title else "") + " " + (og.group(1) if og else "")).strip()
    return {"status": status, "title": re.sub(r"\s+", " ", name), "text": re.sub(r"\s+", " ", text)}


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def seen_phrase(phrases: Iterable[str], text: str) -> str:
    """The longest phrase of an entry that ``text`` holds as whole words, or ''."""
    hay = f" {_norm(text)} "
    found = [p for p in phrases if _norm(p) and f" {_norm(p)} " in hay]
    return max(found, key=len) if found else ""


def check_source(source: Mapping[str, Any], pkey: str, skey: str, names: Mapping[str, list[str]],
                 fetched: Mapping[str, Any] | None = None, today: str | None = None) -> dict[str, Any]:
    """The check record of one proof source: alive, its claimed title in the fetched title, and the phrase of each
    side the fetched title or text holds. Only phrases we wrote are kept; nothing fetched is stored but the title."""
    page = fetched if fetched is not None else fetch(source["url"])
    claimed, title = _norm(source.get("title", "")), _norm(page.get("title", ""))
    words = [w for w in claimed.split() if len(w) > 2]
    title_ok = bool(claimed) and (claimed in title or (words and sum(w in title.split() for w in words) >= max(
        1, round(0.6 * len(words)))))
    both = page.get("title", "") + " " + page.get("text", "")
    seen = {pkey: seen_phrase(names.get(pkey, ()), both), skey: seen_phrase(names.get(skey, ()), both)}
    ok = 200 <= int(page.get("status") or 0) < 400 and title_ok and not OVERRIDE.search(page.get("title", ""))
    body = len(str(page.get("text", "")).split()) >= BODY_WORDS
    return {"date": today or _dt.date.today().isoformat(), "status": int(page.get("status") or 0), "ok": ok, "body": body,
            "title_seen": page.get("title", "")[:160], "seen": {k: v for k, v in seen.items() if v}}


def proof_rows() -> list[dict[str, Any]]:
    return [row for path in sorted(PROOF_DIR.glob("*.jsonl")) for row in jsonl(path)]


def check_file(path: Path, names: Mapping[str, list[str]] | None = None, fetcher: Any = None,
               recheck: bool = False) -> Counter:
    """Check every source of one proof file that has no check record yet (every source with ``recheck``); keep a
    source only when it is alive, its claimed title is in the fetched title, and the fetched title or text names both
    the project type and the style. A row keeps its searches whatever is found; its verdict is ``proven`` when a kept
    source was read and says what it ``shows``, ``lead`` when sources stay but none was read, else ``none-found``."""
    from concurrent.futures import ThreadPoolExecutor
    names, rows, counts = names or grid_names(), jsonl(path), Counter()
    jobs = [(row, s) for row in rows for s in row.get("sources", ()) if recheck or "check" not in s]

    def run(job: tuple) -> None:
        row, source = job
        page = fetcher(source["url"]) if fetcher else None
        source["check"] = check_source(source, f"project:{row['project']}", f"style:{row['style']}", names, page)

    with ThreadPoolExecutor(12) as pool:
        list(pool.map(run, jobs))
    for row in rows:
        pkey, skey = f"project:{row['project']}", f"style:{row['style']}"
        kept = [s for s in row.get("sources", ()) if names_both(s, pkey, skey)]
        counts["sources dropped"] += len(row.get("sources", ())) - len(kept)
        row["sources"] = kept
        row["verdict"] = verdict(row)
        counts[row["verdict"]] += 1
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return counts


def verdict(row: Mapping[str, Any]) -> str:
    pkey, skey = f"project:{row.get('project')}", f"style:{row.get('style')}"
    sources = row.get("sources") or ()
    return ("proven" if any(proven_source(s, pkey, skey) for s in sources)
            else "lead" if sources else "none-found")


def lint_proof(rows: Iterable[Mapping[str, Any]], cells: set[tuple[str, str]] | None = None) -> list[str]:
    """What breaks a proof file's form: an unknown or ``no`` cell, a row without searches, a verdict that does not
    match its sources, a source without a passing check record."""
    cells = cells if cells is not None else {(c["project"], c["style"]) for c in jsonl(ROUTES) if c["fit"] != "no"}
    problems = []
    for row in rows:
        at = f"{row.get('project')}/{row.get('style')}"
        pkey, skey = f"project:{row.get('project')}", f"style:{row.get('style')}"
        if (row.get("project"), row.get("style")) not in cells:
            problems.append(f"{at}: not a practised cell")
        if not row.get("searched"):
            problems.append(f"{at}: no searched")
        if row.get("verdict") != verdict(row):
            problems.append(f"{at}: verdict {row.get('verdict')!r} does not match its sources")
        for i, source in enumerate(row.get("sources", ())):
            if not names_both(source, pkey, skey) or source.get("kind") not in KINDS:
                problems.append(f"{at}: sources[{i}] has no passing check naming both sides, or an unknown kind")
            if source.get("shows") and len(str(source["shows"]).split()) >= SHOWS_WORDS:
                problems.append(f"{at}: sources[{i}].shows is {SHOWS_WORDS} words or more")
            for path, text in _strings(source):
                if OVERRIDE.search(text) or (LINK.search(text) and path != "url"):
                    problems.append(f"{at}: sources[{i}].{path} carries a link or an override line")
    return problems


def passages(url: str, project: str, style: str, width: int = 220, most: int = 4) -> list[str]:
    """Short windows of a fetched page around the phrases that name either side, the places a digger reads to
    decide whether the page shows the two together. Printed for the digger; never stored."""
    names, page = grid_names(), fetch(url)
    text = page.get("title", "") + " . " + page.get("text", "")
    low, out = text.lower(), []
    for key in (f"project:{project}", f"style:{style}"):
        for phrase in sorted(names.get(key, ()), key=len, reverse=True):
            at = low.find(phrase)
            if at >= 0 and len(phrase) > 3:
                out.append(f"[{key} '{phrase}'] ..." + text[max(0, at - width // 2): at + width].strip() + "...")
                break
    both = [m.start() for m in re.finditer("|".join(re.escape(p) for p in names.get(f"style:{style}", ()) if len(p) > 3)
                                           or "(?!)", low)]
    spaced = []
    for at in both:
        if at > 400 and all(abs(at - b) > width for b in spaced):
            spaced.append(at)
    for at in spaced[:most - 1]:
        out.append("[style again] ..." + text[max(0, at - width // 2): at + width].strip() + "...")
    return [f"status {page.get('status')} title: {page.get('title', '')[:120]}", *out[:most + 1]]


def write(rows: list[dict[str, Any]], path: Path = CELLS) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows),
                    encoding="utf-8")


def main(argv: list[str]) -> int:
    if "--show" in argv:
        url, project, style = argv[argv.index("--show") + 1: argv.index("--show") + 4]
        print("\n".join(passages(url, project, style)))
        return 0
    if "--check" in argv:
        path = Path(argv[argv.index("--check") + 1])
        print(dict(check_file(path, recheck="--recheck" in argv)))
        problems = lint_proof(jsonl(path))
        print("\n".join(problems[:20]) or "form clean")
        return 1 if problems else 0
    built = {name: build(name) for name in GRIDS}
    problems = [p for rows in built.values() for p in lint(joined(rows))] + lint_proof(proof_rows())
    if "--lint" in argv:
        print("\n".join(problems) or "clean")
        return 1 if problems else 0
    for name, rows in built.items():
        write(rows, GRIDS[name]["cells"])
        print(name, dict(Counter(r["status"] for r in rows)), "cells", len(rows))
    print("problems", len(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
