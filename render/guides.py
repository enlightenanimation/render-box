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
so the list stays short. An install without the files (an incomplete install) answers ``DOCS_NOT_INSTALLED``.

Nothing here needs an engine: a host that holds the same source (the Studio Runtime) reads ``GUIDES`` itself.
"""
from __future__ import annotations

import functools
import hashlib
import json
import math
import re
from collections import defaultdict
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
        # Source tree, public checkout, or the exact allowlisted export carried by an installed wheel/image.
        self.top = next((base for base in (engine, engine.parent, engine / "guidebook")
                         if (base / INDEX).is_file()), engine)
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

    @functools.cached_property
    def search(self) -> Search:
        return Search(self)

    def skill_ops(self, path: str) -> list[str]:
        """The explicit associations of this skill in the committed map. Never expand a dotted prefix."""
        skill = next((s["name"] for s in self.index["skills"] if s["path"] == path and path.endswith("/SKILL.md")), None)
        return sorted({name for op in self.index.get("ops", ()) if skill and skill in op.get("skills", ())
                       for name in (op["name"], op.get("family")) if name})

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
        if wanted:
            primary = answer["guides"] or answer.get("candidates", ())
            answer["matches"], answer["skills"] = self.search.find(kind, " ".join(wanted), primary)
        return answer

    def get(self, path: str | None) -> dict[str, Any]:
        path = path or MAP
        data = self.read(path)
        suffix = PurePosixPath(path).suffix
        answer = {"schema": "render.docs_get.v1", "path": path, "media_type": MEDIA_TYPES.get(suffix, "text/plain"),
                  "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "text": data.decode("utf-8"),
                  "files": self.beside.get(path, [])}
        if path.endswith("/SKILL.md") and any(s["path"] == path for s in self.index["skills"]):
            answer["skill_ops"] = self.skill_ops(path)
        return answer


def shown(row: dict[str, Any]) -> dict[str, Any]:
    """A row as the listing returns it: without the secondary text it was searched by."""
    return {k: v for k, v in row.items() if k != "more"}


@functools.lru_cache(maxsize=32768)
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


# Keep the literal listing contract. Search also indexes the text behind it, normalises vocabulary and follows
# typed links. Terms and scores stay local to the immutable public corpus. No request is sent to a model.
_WORDS = re.compile(r"[^\W_]+")
_IGNORED = STOPWORDS | set("please help need find using would like could should which where does".split())
_CONCEPTS = (
    "audio sound soundtrack", "speech spoken dialogue dialog", "transcribe transcription transcript",
    "subtitle caption", "dubbing dub adr", "mocap retargeting", "rigging rig skeleton skeletal",
    "simulate simulation physics", "image picture photo", "movie film video", "mesh geometry",
    "material shader", "color colour", "center centre", "license licence", "remove removal erase",
    "segment segmentation cutout matte masking", "upscale upscaling superresolution",
    "render rendering", "verify validate verification validation check verifier", "measure measurement score",
    "require requirement", "compare comparison match", "replace replacement alternative substitute",
    "animate animation animated", "reconstruct reconstruction",
    "clone cloning cloned", "swap swapping swapped", "align alignment aligned",
    "orchestra orchestral orchestration", "synth synthesizer synthesiser",
    "compose composing composition", "sample sampling sampler sampled", "melody melodic",
    "instrument instrumentation", "chop chopping chopped", "sequence sequencing sequencer",
)
_SYNONYM = {word: group.split()[0] for group in _CONCEPTS for word in group.split()}


_PHRASES = {"motion capture": "mocap", "motion tracking": "tracking", "voice over": "voiceover",
            "depth of field": "dof", "lip sync": "lipsync", "super resolution": "superresolution",
            "high dynamic range": "hdr", "point cloud": "pointcloud", "three dimensional": "3d",
            "sound effects": "sfx", "inverse kinematics": "ik", "forward kinematics": "fk"}
_PHRASE = re.compile(r"\b(?:" + "|".join(_PHRASES) + r")\b")


def _alias_key(text: str) -> str:
    """Treat case, hyphens and extra spaces alike for curated graph aliases."""
    return " ".join(_WORDS.findall(text.casefold()))


def _terms(text: str) -> dict[str, str]:
    """A distinct concept casts one vote. Keep the reader's spelling for the explanation."""
    result = {}
    words = " ".join(_WORDS.findall(text.casefold()))
    for word in _PHRASE.sub(lambda m: _PHRASES[m.group()], words).split():
        if len(word) < 2 or word in _IGNORED:
            continue
        singular = word
        if word not in _SYNONYM and len(word) > 4 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
            singular = word[:-1]
        result.setdefault(_SYNONYM.get(singular, singular), word)
    return result


# Match a distinctive name or a subject and an action together. This helps with an
# ambiguous word such as "bank", "score", "clone" or "face". Include unspaced Chinese
# text and keep the user's words in the explanation. Each route needs an installed file.
_TOPICS = {
    "identity/portrait_matte.py": (
        "modnet 人像抠图 人像分割 头发抠图 发丝抠图",
        "portrait hair headshot person silhouette 人像 发丝 头发 人物",
        "matte matting cutout alpha extraction foreground 抠图 提取 透明 前景"),
    "identity/face_swap.py": (
        "faceswap 换脸 人脸替换 人脸一致性 人脸对齐 身份对齐 角色一致性",
        "face facial portrait likeness actor performer cast person eyes 人脸 人像 演员 面部 脸部 角色",
        "swap replace donor transfer match alignment align compare consistency drift recognizable continuity "
        "same stunt stand 眼睛 换脸 替换 对齐 一致 漂移 相似 同一 匹配"),
    "identity/voice_clone.py": (
        "openvoice 变声 声音克隆 语音克隆 人声克隆 音色转换 音色迁移 声纹匹配",
        "voice speaker timbre dub dubbed speech dialogue narrator voiceover 声音 声线 音色 声纹 配音 台词",
        "clone cloning transfer conversion convert change copy match reference timing sound identity speaker "
        "克隆 参考 模仿 转换 替换 换成 迁移 匹配 保留 节奏"),
    "identity/voice_nano.py": (
        "chatterbox 参考音频 语音合成 文本转语音",
        "voice speech wav tts speaker 声音 语音 音频 录音",
        "script text english synthesize synthesise watermark read tts 文本 朗读 合成 英文 文字 台词"),
    "sound-synthesis/compose.py": (
        "配乐 音乐创作 音乐制作 音乐合成 编曲 电子乐 电子音乐 管弦乐 交响乐 合成器",
        "music string strings synth synthesizer orchestra orchestral chord melody electronic midi bass "
        "乐曲 音乐 旋律 弦乐 和弦 乐器",
        "compose composition production arrange arrangement midi bar bars cue progression track write synth "
        "orchestral score voicing edit 小节 作曲 编写 编曲 写作 制作 生成 混合"),
    "sound-synthesis/amt.py": (
        "旋律续写 旋律补全 音符补全",
        "music piano melody chord midi bar bars musical phrase 音乐 钢琴 旋律 音符 乐谱",
        "infill anticipatory missing empty fill continuation gap middle interpolate answering complete extend 续写 补全 缺失 空缺 填充"),
    "sound-synthesis/sample_bank.py": (
        "sfz 采样乐器 采样器 采样库",
        "sample samples sampling recording recordings piano keyboard wav instrument 音频 采样 钢琴 录音",
        "layer layered bank velocity playable map key keys instrument pitched keyboard loud soft mapping "
        "力度 乐器 键盘 音色 分层 可弹奏"),
    "sound-synthesis/score_review.py": (
        "music21 调性分析 音符比对 乐谱校验",
        "music musical piece score note notes midi transcription pitch onset 乐谱 曲子 音乐 音符 音高",
        "accuracy accurately transcription compare comparison precision recall evaluate key disagree errors "
        "tonality verify review 调性 识别 核对 转录 校验 比对"),
}


def _topic_matches(query: str, words: set[str], columns: tuple[str, ...]) -> list[str]:
    def hits(column):
        return [w for w in column.split() if (w in words if w.isascii() else w in query)]

    named, subject, action = map(hits, columns)
    if named or (subject and action and len(set(subject + action)) >= 2):
        return list(dict.fromkeys(named + subject + action))
    return []


class Search:
    """One inverted index per installed corpus. Markdown companions count for their own guide. Graph pages are
    indexed from the same structured records as their text, avoiding thousands of file opens on a cold query."""

    def __init__(self, guides: Guides) -> None:
        self.rows = {row["path"]: row for row in (*guides.rows, *guides.node_rows)}
        self.postings: dict[str, dict[str, int]] = defaultdict(dict)
        self.parent: dict[str, str] = {}
        self.links: dict[str, list[tuple[str, str]]] = defaultdict(list)
        self.skills = {s["name"]: s["path"] for s in guides.index["skills"]}
        self.exact: dict[str, set[str]] = defaultdict(set)
        self.aliases: dict[str, set[str]] = defaultdict(set)
        self.phrases: set[str] = set()
        self.taught: dict[str, set[str]] = defaultdict(set)
        self.companions: dict[str, str] = {}
        self.filenames: dict[str, list[str]] = defaultdict(list)
        for parent, files in guides.beside.items():
            if self.rows[parent]["kind"] != "skill":
                continue
            for file in files:
                if file.endswith(".py"):
                    self.companions[file] = parent
                    self.filenames[PurePosixPath(file).name.casefold()].append(file)
                    self.filenames[file.casefold()].append(file)
        for entry in guides.index["start_here"]:
            path = entry["path"]
            self.rows.setdefault(path, {"kind": "doc", "path": path, "title": path,
                                        "description": entry.get("why", "")})
        for path, row in self.rows.items():
            self.add(path, row["title"], 5)
            self.add(path, row["description"], 3)
            self.add(path, path, 2)
            self.exact[row["title"].casefold()].add(path)
            if row["kind"] == "node":
                continue
            for file in (path, *guides.beside.get(path, ())):
                if not file.lower().endswith((".md", ".markdown")):
                    continue
                try:
                    body = guides.read(file).decode("utf-8")
                except (RenderRefusal, UnicodeDecodeError):
                    continue  # missing companion in a partial checkout, never read outside the map
                self.parent[file] = path
                self.add(file, body, 1)
                self.add(file, " ".join(line for line in body.splitlines() if line.startswith("#")), 3)
        pages = {row["node"]: row["path"] for row in guides.node_rows}
        for node in guides.graph["nodes"]:
            path = pages.get(node["id"])
            if path:
                for alias in node.get("aliases", ()):
                    self.add(path, alias, 5)
                    self.exact[alias.casefold()].add(path)
                    if len(alias) >= 2 and any("一" <= c <= "鿿" for c in alias):
                        self.phrases.add(alias.casefold())
                    if alias and node.get("type") == "op":
                        self.aliases[_alias_key(alias)].add(path)
                self.add(path, " ".join(v for v in node.values() if isinstance(v, str)), 2)
        for edge in guides.graph["edges"]:
            src, dst = pages.get(edge["from"]), pages.get(edge["to"])
            if src and dst:
                relation = edge["type"]
                self.links[src].append((relation, dst))
                self.links[dst].append(("inverse:" + relation, src))
        for op in guides.index.get("ops", ()):
            for name in op.get("skills", ()):
                if name in self.skills:
                    self.add(self.skills[name], op["name"], 3)
                    self.exact[op["name"].casefold()].add(self.skills[name])
                    self.taught[op["name"].casefold()].add(self.skills[name])

    def add(self, path: str, text: str, weight: int) -> None:
        for term in _terms(text):
            posting = self.postings[term]
            posting[path] = max(weight, posting.get(path, 0))

    def find(self, kind: str | None, query: str, primary=()) -> tuple[list[dict], list[str]]:
        """Resolve companion names and purpose before presenting the skill shortlist."""
        hits, skills = self._rank(kind, query, primary)
        key = query.strip().casefold()
        # A Chinese sentence often has no whitespace. Recover the longest
        # indexed expression without splitting every character into a term.
        if not hits and key not in self.exact and not key.isascii():
            phrase = max((s for s in self.phrases if s in key), default="", key=lambda s: (len(s), s))
            if phrase:
                hits, skills = self._rank(kind, phrase, ())
        words = set(_WORDS.findall(key))
        routing = []
        for script, columns in _TOPICS.items():
            file = "skills/render-box-" + script
            if file not in self.companions:
                continue
            matched = _topic_matches(key, words, columns)
            if matched:
                routing.append((file, matched))
        # File names are exact lookups. No code is imported or read during search.
        files = self.filenames.get(key, ())
        if files:
            routing = [(file, [key]) for file in files]
        elif not routing:
            # A different sense of a shared term should not recommend a
            # production skill. Preserve the literal catalogue lookup.
            incompatible = False
            if words & {"clone", "cloning", "fork"} and words & {"git", "repository", "github", "repo"}:
                incompatible = True
            if "bank" in words and words & {"balance", "account", "statement", "transaction"}:
                incompatible = True
            if incompatible and not words & {"audio", "video", "voice", "music", "sound", "render", "animation"}:
                return [], []
            return hits, skills
        file, matched = max(routing, key=lambda row: len(row[1]))
        parent = self.companions[file]
        # An exact operation keeps its own teacher. Descriptive briefs can still
        # point straight to a lesson attached to the corresponding skill.
        first_op = hits[0]["title"].casefold() if hits and hits[0].get("type") == "op" else ""
        teacher = self.taught.get(key)
        if first_op and _alias_key(query) in self.aliases:
            teacher = self.taught.get(first_op)
        if teacher and parent not in teacher:
            return hits, skills
        if not kind or kind == "skill":
            row = {**shown(self.rows[parent]), "via": [file], "matched": matched[:12]}
            hits = [hit for hit in hits if hit["path"] != parent]
            at = int(parent in self.taught.get(first_op, ()))
            hits.insert(at, row)
        return hits[:CANDIDATES], list(dict.fromkeys([parent, *skills]))[:5]

    def _rank(self, kind: str | None, query: str, primary) -> tuple[list[dict], list[str]]:
        """Rank independent pages by weighted term coverage, then propagate evidence a single typed hop.
        Keep the best passage per guide, expose supporting paths and never treat suggested skills as read."""
        terms = _terms(query)
        known = {w: math.log1p(len(self.rows) / len(self.postings[w])) for w in terms if w in self.postings}
        if not known or len(terms) - len(known) >= max(2, len(terms) * UNKNOWN):
            return [], []
        scores: dict[str, float] = defaultdict(float)
        covered: dict[str, float] = defaultdict(float)
        matched: dict[str, list[str]] = defaultdict(list)
        for word, weight in known.items():
            for path, boost in self.postings[word].items():
                scores[path] += weight * boost
                covered[path] += weight
                matched[path].append(terms[word])
        total = sum(known.values())
        named_ops = self.aliases.get(_alias_key(query), set())
        direct = self.exact.get(query.casefold(), set()) | named_ops
        # A rare missing term (often the name of a product or format) is
        # evidence too. Long briefs need 30% of the query's total weight
        # together on one page before borrowing a lexical suggestion.
        missing_weight = (len(terms) - len(known)) * math.log1p(len(self.rows))
        if len(terms) >= 5 and not direct and max(covered.values(), default=0) < 0.30 * (total + missing_weight):
            return [], []
        best: dict[str, tuple[float, str]] = {}
        for path, score in scores.items():
            if path not in direct and (covered[path] < FLOOR * total or len(matched[path]) < min(2, len(known))):
                continue
            parent = self.parent.get(path, path)
            score *= covered[path] / total
            if path in direct:
                score += 5 * total
            if self.rows[parent]["kind"] == "skill":
                score *= GUIDE_WEIGHT
            elif self.rows[parent].get("type") == "op":
                score *= 1.15  # break close ties in favour of an engine operation
            best[parent] = max(best.get(parent, (0.0, "")), (score, path))

        # Follow a verifier, replacement or requirement when the brief asks for one. A linked skill is a route
        # to the operation it teaches. Generic hub nodes should not recommend every skill that uses a common tool.
        intent = {"inverse:verifies": "verify" in terms or "measure" in terms,
                  "alternative_to": "replace" in terms, "inverse:alternative_to": "replace" in terms,
                  "inverse:supersedes": "replace" in terms, "requires": "require" in terms or "license" in terms}
        ranked_paths: dict[str, tuple[float, str]] = {}
        for path, (score, source) in best.items():
            row = self.rows[path]
            target = self.skills.get(row["title"], path) if row.get("type") == "skill" and kind != "node" else path
            ranked_paths[target] = max(ranked_paths.get(target, (0.0, "")), (score, source))
        for path in sorted(best, key=lambda p: (-best[p][0], p))[:CANDIDATES]:
            score, source = best[path]
            for relation, other in self.links.get(path, ()):
                row = self.rows[other]
                teaches = (relation == "inverse:uses" and row.get("type") == "skill"
                           and self.rows[path].get("type") == "op")
                if teaches or intent.get(relation):
                    target = self.skills.get(row["title"], other) if row.get("type") == "skill" and kind != "node" else other
                    # "Face replacement" already names the operation. Only promote a
                    # linked alternative above it for a separate replacement request.
                    value = score * (0.85 if teaches else 0.8 if path in named_ops else 1.1)
                    ranked_paths[target] = max(ranked_paths.get(target, (0.0, "")), (value, source))

        results, skills = [], []
        teachers = self.taught.get(query.casefold())
        for path in sorted(ranked_paths, key=lambda p: (-ranked_paths[p][0], p)):
            row = self.rows[path]
            if row["kind"] == "skill" and len(skills) < 5 and (not teachers or path in teachers):
                skills.append(path)
            if len(results) < CANDIDATES and (not kind or row["kind"] == kind):
                source = ranked_paths[path][1]
                results.append({**shown(row), "matched": matched[source][:12], "via": [source] if source != path else []})
        # In longer briefs the original field-length-normalized ranker is the stronger
        # signal. Keep its leading answers and use reciprocal ranks to fill the tail.
        # When that ranker abstains, require a strong match in a single passage.
        if len(terms) >= 5 and not direct:
            if not primary:
                if len(known) < len(terms) or max(covered.values(), default=0) < 0.80 * total:
                    return [], []
            else:
                by_path = {row["path"]: row for row in results}
                priority = {}
                for i, row in enumerate(primary[:CANDIDATES]):
                    path = row["path"]
                    evidence = stems(" ".join(str(row.get(key) or "") for key in ("title", "path", "description")))
                    by_path.setdefault(path, {**row, "matched": sorted(stems(query) & evidence)[:12], "via": []})
                    priority[path] = 1 / (3 + i)
                for i, row in enumerate(results):
                    path = row["path"]
                    priority[path] = priority.get(path, 0) + 0.7 / (3 + i)
                head = [row["path"] for row in primary[:3]]
                tail = sorted((p for p in priority if p not in head), key=lambda p: (-priority[p], p))
                results = [by_path[p] for p in (head + tail)[:CANDIDATES]]
                skills = list(dict.fromkeys([row["path"] for row in results if row["kind"] == "skill"] + skills))[:5]
        # The primary ranker can restore an operation that had no lexical skill
        # hit. Keep a direct teacher for its first result ahead of unrelated guides.
        # Merely recommending this path still grants no read receipt.
        if results and results[0].get("type") == "op":
            routes = self.taught.get(results[0]["title"].casefold())
            if routes:
                first = next((s for s in skills if s in routes), min(routes))
                skills = list(dict.fromkeys([first, *skills]))[:5]
        return results, skills


#: The guides beside this file.
GUIDES = Guides(Path(__file__).resolve().parent)


async def _list(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    return GUIDES.listing(query.get("kind"), query.get("q"))


async def _get(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    return GUIDES.get(query.get("path"))


VERBS = (
    Verb("docs_list", "GET", "/render/docs",
         arguments(kind={"type": "string", "enum": list(KINDS)},
                   q={"type": "string", "description": "A task, keyword or operation. Search titles, aliases, "
                      "lessons and linked concepts. Inspect matches and skills for relevant reading."}),
         "render.docs_list.v1",
         "Lists the engine's own skills, documents and worked examples as {start_here, index, guides: [{kind, path, "
         "title, description}]}; kind is doc, skill, example or node (a knowledge-graph node: a method, tool, "
         "format, model, source or verifier, with its typed links). Nodes are listed when asked for by kind or by words. "
         "Search with q for ranked matches with evidence paths and suggested skills. Read a relevant SKILL.md before MCP compute. "
         "start_here is the reading order for an agent that is new here. Read any listed path with docs_get. Any key may read, and nothing is metered.",
         "read", "none", call=_list),
    Verb("docs_get", "GET", "/render/docs/get",
         arguments(path={"type": "string", "description": f"A path docs_list names; {MAP}, the short map, when absent."}),
         "render.docs_get.v1",
         "One file of the engine's guides as {path, media_type, bytes, sha256, text, files}: a document, a skill's "
         "SKILL.md or another of its files, or a file of a worked example; files names the rest of a guide's files when "
         "the path is the guide's own page. Skills list skill_ops. MCP returns skill_receipt for compute. Without a path it answers the short map of them all.",
         "read", "none", call=_get),
)
