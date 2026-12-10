"""The engine's own guides, served by the engine: ``VERBS`` holds one row per route (``verbs.Verb``), and
``service.table()`` joins them after the library's, so an agent that has only the address and a key can read the same
skills, documents and examples the public repository holds.

| Route | Answer |
| --- | --- |
| ``GET /render/docs?kind=&q=`` | ``{schema, start_here, index, guides: [{kind, path, title, description}]}`` |
| ``GET /render/docs/get?path=`` | ``{schema, path, media_type, bytes, sha256, text, files}`` |

The list is the committed map ``docs/index/index.json`` (``docs/index/build_index.py``, which a contract test holds
equal to the tree), and only a file that map names is ever read: every document, every file of a skill or an example,
the start pages and the two files of the map itself. Paths are engine-relative, as in the map, in both layouts (the
engine folder itself, and the public repository, whose ``docs``, ``skills``, ``examples`` and top pages sit above
``render/``). Any tenant key may read, nothing is metered, and no file changes while a process runs, so each one is
read from disk once. A guide's own page (a document, a ``SKILL.md``, an example's README) also names its other files,
so the list stays short. An install without the files (the published Python package) answers ``DOCS_NOT_INSTALLED``.

Nothing here needs an engine: a host that holds the same source (the Studio Runtime) reads ``GUIDES`` itself.
"""
from __future__ import annotations

import functools
import hashlib
import json
import math
from collections.abc import Mapping
from pathlib import Path, PurePosixPath
from typing import Any

from .protocol import RenderRefusal
from .verbs import Verb, arguments

INDEX = "docs/index/index.json"
MAP = "docs/index/llms.txt"
#: The knowledge graph (``docs/index/build_graph.py``): typed nodes and edges, and a page per node.
GRAPH = "docs/graph/graph.json"
KINDS = ("doc", "skill", "example", "node")
#: Words too common to rank a guide by.
STOPWORDS = frozenset("a an and are as at be by can do for from get give how i in into is it its make me my of on one "
                      "or so that the their them then this to use want we what when with without you your".split())
CANDIDATES = 8
#: Words of a brief that asks for a replacement: what to use instead of a named thing.
#: The share of a brief's word weight that its best row must hold to answer it at all; set on the dev probes (the
#: largest floor that drops no answerable one), never on the held-out set.
FLOOR = 0.24
#: With a floor, a brief at least this share of whose words (and at least two) no row uses at all is answered with
#: nothing; one typo or rare word in a short query is not enough.
UNKNOWN = 0.15
#: An engine guide's score weight against a graph node's: a skill or document is the curated route for a task.
GUIDE_WEIGHT = 1.4
#: How strongly a row's length divides its score (0 none, 1 in proportion).
LENGTH = 0.5
#: What a word found only in a row's secondary text (an operation's full guidance) counts against one in its title or
#: description: it can match and it counts toward the floor, but it does not make the row longer.
MORE = 0.5
REPLACING = ("instead replace replacement alternative avoid without cannot paid proprietary closed licence license "
             "deprecated superseded successor fork migrate")
#: Engine-relative folders and files the public repository keeps at its top, beside ``render/``: the one statement of
#: that layout in Python (``docs/index/build_index.py`` and ``live/build_static_bundle.py`` read it; the export's
#: ``TOP`` map in ``live/export_repository.sh`` places them, with its own renames).
TOP_FOLDERS = ("docs", "skills", "examples")
TOP_FILES = ("README.md", "CONTRIBUTING.md", "THIRD_PARTY_NOTICES.md", "LICENSE", "SECURITY.md", "CODE_OF_CONDUCT.md")
MEDIA_TYPES = {".md": "text/markdown", ".json": "application/json", ".html": "text/html", ".css": "text/css",
               ".js": "text/javascript", ".mjs": "text/javascript", ".svg": "image/svg+xml", ".csv": "text/csv",
               ".vtt": "text/vtt", ".py": "text/x-python"}


class Guides:
    """The files ``index.json`` names, under ``engine`` (the folder that holds ``service.py``)."""

    def __init__(self, engine: Path) -> None:
        self.engine = engine
        self.top = engine if (engine / INDEX).is_file() else engine.parent
        self.files: dict[str, bytes] = {}

    def locate(self, path: str) -> Path:
        above = path.split("/", 1)[0] in TOP_FOLDERS or path in TOP_FILES
        return (self.top if above else self.engine) / path

    @functools.cached_property
    def index(self) -> dict[str, Any]:
        try:
            return json.loads(self.locate(INDEX).read_text(encoding="utf-8"))
        except OSError:
            raise RenderRefusal("DOCS_NOT_INSTALLED", "this engine was installed without its skills and documents; "
                                "the repository's docs/, skills/ and examples/ folders hold them", 404) from None

    @functools.cached_property
    def rows(self) -> tuple[dict[str, Any], ...]:
        """One row per document, skill and example, named by its own page."""
        index, rows = self.index, []
        for kind, key in (("doc", "docs"), ("skill", "skills"), ("example", "examples")):
            for entry in index[key]:
                rows.append({"kind": kind, "path": entry["path"], "title": entry.get("title") or entry["name"],
                             "description": entry.get("summary") or entry.get("description") or ""})
        return tuple(rows)

    @functools.cached_property
    def graph(self) -> dict[str, Any]:
        """The knowledge graph, or an empty one for an install that predates it."""
        path = self.locate(GRAPH)
        if not path.is_file():
            return {"nodes": [], "edges": []}
        return json.loads(path.read_text(encoding="utf-8"))

    @functools.cached_property
    def node_rows(self) -> tuple[dict[str, Any], ...]:
        """One row per graph node, named by its page; the description carries what a reader would search by."""
        rows = []
        for node in self.graph["nodes"]:
            words = [node.get("summary") or "", node.get("trigger") or "", " ".join(node.get("aliases") or ()),
                     node.get("inputs") or ""]
            rows.append({"kind": "node", "path": node["page"], "title": node["name"], "node": node["id"],
                         "type": node["type"], "description": " ".join(w for w in words if w).strip(),
                         "more": node.get("guidance") or ""})
        return tuple(rows)

    @functools.cached_property
    def replaces(self) -> dict[str, frozenset[str]]:
        """For each node's page, the pages of the things it replaces or stands in for (``supersedes``, and
        ``alternative_to`` either way): what a brief asking for a replacement names."""
        page = {n["id"]: n["page"] for n in self.graph["nodes"]}
        out: dict[str, set[str]] = {}
        for e in self.graph["edges"]:
            if e["type"] in ("alternative_to", "supersedes") and e["from"] in page and e["to"] in page:
                out.setdefault(page[e["from"]], set()).add(page[e["to"]])
                if e["type"] == "alternative_to":
                    out.setdefault(page[e["to"]], set()).add(page[e["from"]])
        return {k: frozenset(v) for k, v in out.items()}

    @functools.cached_property
    def beside(self) -> dict[str, list[str]]:
        """Each guide's own page, and the other files of that guide."""
        return {entry["path"]: [path for path in entry.get("files") or () if path != entry["path"]]
                for key in ("docs", "skills", "examples") for entry in self.index[key]}

    @functools.cached_property
    def names(self) -> frozenset[str]:
        """Every path that may be read."""
        graph = {GRAPH, *(row["path"] for row in self.node_rows)} if self.node_rows else set()
        if graph and (self.index.get("graph") or {}).get("sources"):
            graph.add(self.index["graph"]["sources"])   # the source decisions: one per post, bookmark and repository
        return frozenset({INDEX, MAP, *(page["path"] for page in self.index["start_here"]), *graph,
                          *self.beside, *(path for files in self.beside.values() for path in files)})

    def read(self, path: str) -> bytes:
        if path not in self.names:
            raise RenderRefusal("DOCS_NOT_FOUND", f"no guide file {path[:200]}; docs_list names every one", 404)
        if path not in self.files:
            try:
                self.files[path] = self.locate(path).read_bytes()
            except OSError:
                raise RenderRefusal("DOCS_NOT_FOUND", f"this engine does not hold {path}", 404) from None
        return self.files[path]

    def listing(self, kind: str | None, words: str | None) -> dict[str, Any]:
        if kind and kind not in KINDS:
            raise RenderRefusal("BAD_REQUEST", f"kind is one of {', '.join(KINDS)}")
        wanted = (words or "").lower().split()
        # Graph nodes join the list when asked for by kind or by words, so the bare list stays the short one.
        pool = [*self.rows, *(self.node_rows if kind == "node" or wanted else ())]
        pool = [row for row in pool if not kind or row["kind"] == kind]
        found = [row for row in pool
                 if all(word in f"{row['path']} {row['title']} {row['description']}".lower() for word in wanted)]
        if len(found) > 1 and stems(" ".join(wanted)):
            found = ranked(found, wanted, need=0, limit=len(found))  # every match, best first
        answer = {"schema": "render.docs_list.v1", "start_here": self.index["start_here"],
                  "index": [MAP, INDEX], "guides": [shown(row) for row in found]}
        if wanted and not found:
            answer["candidates"] = [shown(row) for row in ranked(pool, wanted, replaces=self.replaces, floor=FLOOR)]
        return answer

    def get(self, path: str | None) -> dict[str, Any]:
        path = path or MAP
        data = self.read(path)
        suffix = PurePosixPath(path).suffix
        return {"schema": "render.docs_get.v1", "path": path, "media_type": MEDIA_TYPES.get(suffix, "text/plain"),
                "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "text": data.decode("utf-8"),
                "files": self.beside.get(path, [])}


def shown(row: dict[str, Any]) -> dict[str, Any]:
    """A row as the listing returns it: without the secondary text it was searched by."""
    return {k: v for k, v in row.items() if k != "more"}


@functools.lru_cache(maxsize=None)
def stems(text: str) -> frozenset[str]:
    """The content words of ``text``, lower-cased and crudely stemmed, so a brief in a reader's own words meets a
    guide written in other forms of the same words. Remembered per text: the guides never change while a process
    runs, so each row is stemmed once."""
    out = set()
    for word in "".join(c if c.isalnum() else " " for c in text.lower()).split():
        if len(word) < 3 or word in STOPWORDS:
            continue
        for end in ("ing", "ies", "es", "ed", "s"):
            if word.endswith(end) and len(word) - len(end) >= 3:
                word = word[: -len(end)] + ("y" if end == "ies" else "")
                if end in ("ing", "ed") and word[-1] == word[-2] and word[-1] not in "aeioulsz":
                    word = word[:-1]  # spinning, spinned -> spin
                break
        out.add(word)
    return frozenset(out)


def ranked(rows: list[dict[str, Any]], wanted: list[str], need: int = 2, limit: int = CANDIDATES,
           replaces: Mapping[str, frozenset[str]] | None = None, floor: float = 0.0) -> list[dict[str, Any]]:
    """The guides and nodes that best share the request's words, best first, on one score. Each shared word counts
    by how rare it is among the rows (a word every row uses counts almost nothing), a word in the title counts half
    again, and a row must share at least ``need`` words (or the only one). The sum is divided by the square root of the
    row's length against the mean (``LENGTH``), so a long node does not win by having more words to hit, and an engine
    guide's score is weighted by ``GUIDE_WEIGHT``. When the brief asks for a replacement (``REPLACING``), a node also
    takes the score of the best-scoring thing it replaces. A skill is one answer, its guide, at the better of its guide's
    and its node's score. A row's secondary text (``more``: an operation's full guidance) matches too, each such word at
    ``MORE`` of its weight, without making the row longer. With a ``floor``, nothing answers a brief when no row holds
    that share of its word weight, or when at least ``UNKNOWN`` of its words appear in no row at all: an index that
    has no answer says so. Deterministic: ties go by path."""
    want = stems(" ".join(wanted))
    if not want:
        return []
    need = min(need, len(want))
    bags = [(row, stems(row["title"]), stems(f"{row['path']} {row['title']} {row['description']}"),
             stems(row.get("more") or "")) for row in rows]
    used = {w: sum(1 for _, _, body, more in bags if w in body or w in more) for w in want}
    unknown = sum(1 for w in want if not used[w])
    if floor and (unknown == len(want) or unknown >= max(2, UNKNOWN * len(want))):
        return []  # a brief whose words this index does not use is not about it
    weight = {w: math.log((len(bags) + 1) / (1 + used[w])) for w in want}
    total = sum(weight[w] for w in want if used[w]) or 1.0  # a typo or a word no page uses cannot be matched
    if max(((sum(weight[w] for w in want & body) + MORE * sum(weight[w] for w in (want & more) - body)) / total
             for _, _, body, more in bags), default=0.0) < floor:
        return []
    mean = sum(len(body) for _, _, body, _ in bags) / len(bags)
    own: dict[str, tuple[float, dict[str, Any]]] = {}
    for row, title, body, more in bags:
        hits = want & body
        extra = (want & more) - body
        if len(hits | extra) >= need:
            value = sum(weight[w] for w in hits) + 0.5 * sum(weight[w] for w in hits & title) + \
                MORE * sum(weight[w] for w in extra)
            value *= (GUIDE_WEIGHT if row.get("kind") != "node" else 1.0) / (max(len(body), 1) / mean) ** LENGTH
            own[row["path"]] = (value, row)
    score = {path: value for path, (value, _) in own.items()}
    if replaces and want & stems(REPLACING):
        for path in own:
            score[path] += max((own[q][0] for q in replaces.get(path, ()) if q in own), default=0.0)
    for path, (_, row) in list(own.items()):
        guide = f"skills/{row['title']}/SKILL.md" if row.get("type") == "skill" else None
        if guide in own:
            score[guide] = max(score[guide], score.pop(path))
            del own[path]
    order = sorted(((-round(score[path], 9), path, row) for path, (_, row) in own.items()), key=lambda t: t[:2])
    return [row for _, _, row in order][:limit]


#: The guides beside this file.
GUIDES = Guides(Path(__file__).resolve().parent)


async def _list(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    return GUIDES.listing(query.get("kind"), query.get("q"))


async def _get(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    return GUIDES.get(query.get("path"))


VERBS = (
    Verb("docs_list", "GET", "/render/docs",
         arguments(kind={"type": "string", "enum": list(KINDS)},
                   q={"type": "string", "description": "Words that must all appear in a guide's path, title or "
                      "description; when none holds them all, candidates ranks the guides that hold the most."}),
         "render.docs_list.v1",
         "Lists the engine's own skills, documents and worked examples as {start_here, index, guides: [{kind, path, "
         "title, description}]}; kind is doc, skill, example or node (a knowledge-graph node: a method, tool, "
         "format, model, source or verifier, with its typed links). Nodes are listed when asked for by kind or by words. "
         "Describe the task in your own words: when no guide holds every word, candidates ranks the closest. "
         "start_here is the reading order for an agent that is new here. Read any listed path with docs_get. Any key may read, and nothing is metered.",
         "read", "none", call=_list),
    Verb("docs_get", "GET", "/render/docs/get",
         arguments(path={"type": "string", "description": f"A path docs_list names; {MAP}, the short map, when absent."}),
         "render.docs_get.v1",
         "One file of the engine's guides as {path, media_type, bytes, sha256, text, files}: a document, a skill's "
         "SKILL.md or another of its files, or a file of a worked example; files names the rest of a guide's files when "
         "the path is the guide's own page. Without a path it answers the short map of them all.",
         "read", "none", call=_get),
)
