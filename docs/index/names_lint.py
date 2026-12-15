"""Every name a page tells an agent to use, checked against the code that owns it.

The pages are the skills (``skills/*/SKILL.md``), the style, system and benchmark pages (``docs/styles``,
``docs/systems``, ``docs/benchmarks``) and ``docs/loop.md``. A name is one of these kinds, each with one owner:

- ``op``: a value of ``"op":`` or a back-ticked ``family.name`` of an operation family -> the rows of ``ops.OPS``.
- ``param``: a key of ``params`` in an example call of a named operation -> that row's ``params``.
- ``verb``: a back-ticked ``noun_word`` of a verb noun, or ``render <noun> <word>`` -> ``VERBS.json``.
- ``arg``: a key of an example call written ``verb_name {key: ...}`` -> that verb's ``input`` properties.
- ``check``: a back-ticked ``family.name`` that is no operation -> the kit's check ids and the ids the code spells.
- ``exporter``: a form after ``--to`` or beside the word exporter -> ``robot_env.EXPORTERS``, ``robot_env.EPISODE_FORMS``
  and ``exporters/``.
- ``path``: a link, or a path that begins at one of the render folders -> the files on disk.
- ``flag``: a ``--flag`` in a ``render ...`` command or in a script's ``argv`` -> that command's own parser.

``lint(render) -> list[Row]`` reads everything; ``python names_lint.py [--all]`` prints the misses (or every row) as
tab-separated ``page, name, kind, exists, nearest`` and the counts by kind. It reads files only, except ``ops``.
"""

from __future__ import annotations

import ast
import difflib
import importlib
import importlib.util
import json
import re
import sys
import types
from collections import Counter
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
RENDER = HERE.parents[1]

#: Suffixes that make a dotted word a file, not a name.
FILE_SUFFIXES = frozenset(
    "py json md png js xml blend mp4 webm ply sh mjs npz otio glb wav txt yaml yml jsonl usd csv html css exr jpg svg "
    "toml urdf obj ttf bsp gltf mov npy zip usda usdz stl step srt ass vtt mkv gif webp pdf ts onnx bvh fbx abc vdb "
    "mcap sdf pddl xosc xodr rwb cif extxyz frag glsl lottie tgs mid midi flac mp3 ogg aac m4a pc2 cube lut".split())
#: Folders whose files are generated or are data about the pages themselves, so they prove no name.
NOT_SOURCE = ("docs/index/graph", "docs/graph", "docs/index/names_lint.py")
#: The local commands of ``render`` and the file that parses each one's words.
LOCAL_PARSERS = {"ale": ("ale.py",), "env": ("robot_env.py",), "serve": ("serve.py", "cli.py", "toolchain.py"),
                 "setup": ("toolchain.py", "cli.py"), "key": ("cli.py",), "world pack": ("download.py",),
                 "world fetch": ("download.py",)}
#: Dotted words that are fields of a record or report, not operations or checks: each names the file that spells the
#: field, and the lint refuses the entry once that file no longer does.
FIELDS: dict[str, tuple[str, str]] = {
    "human.required": ("studio/records.py", '"required"'),
    "human.approved_by": ("studio/records.py", "approved_by"),
    "audio.target_lufs": ("studio/mix_gate.py", "target_lufs"),
    "sound.silences": ("studio/audio_sheet.py", "silences"),
    "matte.edited_pixels_beyond_plate": ("worker/face_replace.py", "edited_pixels_beyond_plate"),
}

TICK = re.compile(r"`([^`\n]+)`")
DOTTED = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z0-9_]+){1,2}")
UNDERSCORED = re.compile(r"[a-z]+_[a-z_]+")
OP_VALUE = re.compile(r"\"?\bop\"?: ?\"([a-z][a-z0-9_]*\.[a-z0-9_.]+)\"")
PARAMS = re.compile(r"\"?\bparams\"?: ?\{")
KEY = re.compile(r"\"?([A-Za-z_][A-Za-z0-9_]*)\"?:")
RENDER_COMMAND = re.compile(r"(?:^|[`$] ?)render ([a-z]+)(?: ([a-z]+))?([^`\n]*)", re.M)
FLAG = re.compile(r"(?<![\w-])--([a-z][a-z0-9-]*)")
ARGV = re.compile(r"\"?entry\"?: ?\"?([\w./-]+\.py)\"?,? ?\"?argv\"?: ?\[([^\]]*)\]")
OP_CALL = re.compile(r"\b([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+) ?\{")
OP_WITH = re.compile(r"`([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+)` with `([a-z][a-z0-9_]*)`")
#: A page gives its own checks their ids: ``as `x.y```, ``"id": "x.y"`` or "`x.y` and `x.z` are the names of checks";
#: ``Check `x.y`: op ...`` too. A label one skill gives is known to every page.
LABEL = re.compile(r"\b(?:as|Check)\s+`([a-z][a-z0-9_]*\.[a-z0-9_.]+)`|\"?\bid\"?: ?\"([a-z][a-z0-9_]*\.[a-z0-9_.]+)\"")
LABEL_LIST = re.compile(r"((?:`[a-z0-9_.]+`(?:,\s+|\s+and\s+|,\s+and\s+)?)+)\s+are the names of checks in this skill")
FORM_LIST = re.compile(r"--to <form>[^(\n]{0,60}\(((?:`[a-z0-9-]+`,?\s*)+)")
CHECK_SCRIPT = re.compile(r"check_[a-z0-9_]+")
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
TO_FORM = re.compile(r"--to ([a-z][a-z0-9-]*)")
EXPORTER_WORD = re.compile(r"`([a-z][a-z0-9_-]*)` exporter|exporter `([a-z][a-z0-9_-]*)`")
QUOTED_PATH = re.compile(r"\"((?:docs|skills)/[\w./-]+\.[a-z]+)\"")


class Row(NamedTuple):
    page: str
    name: str
    kind: str
    exists: bool
    nearest: str


def pages(render: Path) -> list[Path]:
    found = [*render.glob("skills/*/SKILL.md")]
    for folder in ("styles", "systems", "benchmarks"):
        found += render.glob(f"docs/{folder}/*.md")
    return sorted([*found, render / "docs" / "loop.md"])


def body(text: str) -> str:
    """The page without its front matter, which names aliases, not things to call."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end > 0:
            return "\n" * text[:end + 5].count("\n") + text[end + 5:]
    return text


def _keys(text: str, start: int) -> list[str]:
    """The top-level keys of the object whose ``{`` is just before ``start``."""
    depth, at, keys, own = 1, start, [], []
    while at < len(text) and depth:
        char = text[at]
        if char in "{[":
            depth += 1
        elif char in "}]":
            depth -= 1
        elif char == '"':
            close = text.find('"', at + 1)
            if depth == 1 and close > 0 and text[close + 1:close + 2] == ":":
                keys.append(text[at + 1:close])
            at = close if close > 0 else at
        elif depth == 1:
            own.append((at, char))
        at += 1
    flat = "".join(char for _, char in own)
    keys += [m.group(1) for m in re.finditer(r"(?:^|[,{\s])([A-Za-z_][A-Za-z0-9_]*):", flat)]
    return [key for key in dict.fromkeys(keys) if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key)]


class Truth:
    """What exists, read once."""

    def __init__(self, render: Path) -> None:
        # A private package rooted at the engine folder, as build_index.py loads it: the same in either layout.
        package = "_render_names_engine"
        if package not in sys.modules:
            sys.modules[package] = types.ModuleType(package)
            sys.modules[package].__path__ = [str(render)]
        ops = importlib.import_module(f"{package}.ops")

        self.render = render
        self.ops = {name: set(spec.params) for name, spec in ops.OPS.items()}
        #: What ``with `x``` may name beside a parameter: a value a parameter lists.
        self.values = {name: {str(c) for rule in spec.params.values() for c in rule.choices}
                       for name, spec in ops.OPS.items()}
        #: Operations whose one parameter is a free command line or script, so ``with `x``` names a tool, not a key.
        self.free = {name for name, keys in self.ops.items() if keys & {"args", "entry"}}
        self.op_families = {name.split(".")[0] for name in self.ops}
        manifest = json.loads((render / "VERBS.json").read_text())
        self.verbs = {row["name"]: set((row["input"].get("properties") or {})) for row in manifest["verbs"]}
        self.nouns = {name.split("_")[0] for name in self.verbs if "_" in name}
        self.files = [p for p in render.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        self.relative = {p.relative_to(render).as_posix() for p in self.files}
        self.tops = {p.name for p in render.iterdir() if p.is_dir()} | {p.name for p in (render / "studio").iterdir()
                                                                         if p.is_dir()}
        source = []
        for path in self.files:
            rel = path.relative_to(render).as_posix()
            if path.suffix in (".py", ".json", ".sh", ".mjs", ".js", ".toml") and not rel.startswith(NOT_SOURCE) \
                    and rel != "VERBS.json" and path.stat().st_size < 3_000_000:
                source.append(path.read_text(errors="replace"))
        self.source = "\n".join(source)
        self.words = set(re.findall(r"[\"']([A-Za-z_][\w.-]*)[\"']", self.source))
        self.checks = kit_checks(render)
        for path in render.glob("skills/*/checks/lint.py"):  # a lint pack reports as "<pack>.lint"
            self.checks |= {f"{pack}.lint" for pack in re.findall(r'^    "([a-z0-9]+)": \[', path.read_text(), re.M)}
        self.fields = {name for name, (file, needle) in FIELDS.items() if needle in (render / file).read_text()}
        self.skill_tops = {p.name for p in render.glob("skills/*/*") if p.is_dir()}
        self.call_fields = self.verbs.get("call_start", set()) | self.verbs.get("session_call", set())
        self.labels: set[str] = set()
        for page in pages(render):
            text = body(page.read_text())
            self.labels |= {a or b for a, b in LABEL.findall(text)}
            for listed in LABEL_LIST.findall(text):
                self.labels |= set(re.findall(r"`([a-z0-9_.]+)`", listed))
        self.stems = {p.stem for p in self.files if p.suffix == ".py"}
        self.check_families = {name.split(".")[0] for name in self.checks}
        found = re.search(r"^EXPORTERS = (\{.*?\})", (render / "robot_env.py").read_text(), re.S | re.M)
        forms = ast.literal_eval(found.group(1)) if found else {}
        episodes = re.search(r"^EPISODE_FORMS = (\(.*?\))", (render / "robot_env.py").read_text(), re.S | re.M)
        self.exporters = set(forms) | set(forms.values()) | {p.stem for p in (render / "exporters").glob("*.py")} \
            | set(ast.literal_eval(episodes.group(1)) if episodes else ())
        self.flags = {command: set(FLAG.findall("\n".join((render / f).read_text() for f in files)))
                      for command, files in LOCAL_PARSERS.items()}

    def path_exists(self, page: Path, name: str) -> bool:
        name = name.strip("/")
        if (page.parent / name).exists() or (self.render / name).exists() or (self.render.parents[2] / name).exists():
            return True
        return any(rel == name or rel.endswith("/" + name) for rel in self.relative)


def kit_checks(render: Path) -> set[str]:
    """Every check id the kit reports, as the index generator reads them from the kit's source."""
    spec = importlib.util.spec_from_file_location("render_build_index_for_names", render / "docs/index/build_index.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    base, source = module.find_base(module.HERE)
    return {row["id"] for row in module.kit_checks(module.Tree(base, source))}


def near(name: str, among: set[str]) -> str:
    close = difflib.get_close_matches(name, sorted(among), n=1, cutoff=0.6)
    return close[0] if close else ""


def lint_page(page: Path, truth: Truth) -> list[Row]:
    text = body(page.read_text())
    label = page.relative_to(truth.render).as_posix() if page.is_relative_to(truth.render) else page.name
    rows: dict[tuple[str, str], Row] = {}
    upstream = label.startswith("docs/benchmarks/")  # a benchmark page cites the benchmark's own repository

    def add(name: str, kind: str, exists: bool, among: set[str] = frozenset()) -> None:
        rows.setdefault((name, kind), Row(label, name, kind, exists, "" if exists else near(name, set(among))))

    labels = truth.labels
    for listed in FORM_LIST.findall(text):
        for form in re.findall(r"`([a-z0-9-]+)`", listed):
            add(form, "exporter", form in truth.exporters, truth.exporters)
    for op, key in OP_WITH.findall(text):
        if op in truth.ops and truth.ops[op] and op not in truth.free:
            known = key in truth.ops[op] | truth.values[op] | truth.call_fields
            add(f"{op} {key}", "param", known, {f"{op} {k}" for k in truth.ops[op]})
    for match in OP_VALUE.finditer(text):
        op = match.group(1)
        add(op, "op", op in truth.ops, truth.ops)
        stop = OP_VALUE.search(text, match.end())
        params = PARAMS.search(text, match.end(), stop.start() if stop else min(len(text), match.end() + 1500))
        if params and op in truth.ops:
            for key in _keys(text, params.end()):
                add(f"{op} {key}", "param", key in truth.ops[op], {f"{op} {k}" for k in truth.ops[op]})
    for span in TICK.findall(text):
        word = span.strip()
        if DOTTED.fullmatch(word) and word.rsplit(".", 1)[1] not in FILE_SUFFIXES:
            family = word.split(".")[0]
            if word in truth.ops:
                add(word, "op", True)
            elif family in truth.op_families | truth.check_families:
                local = word in labels or word in truth.fields
                kind = "check" if family in truth.check_families or word in truth.words or local else "op"
                add(word, kind, word in truth.checks or word in truth.words or local,
                    truth.ops.keys() | truth.checks | {w for w in truth.words if w.startswith(family + ".")})
        elif UNDERSCORED.fullmatch(word) and word.split("_")[0] in truth.nouns:
            if word in truth.verbs:
                add(word, "verb", True)
            elif word not in truth.words and not any(word in keys for keys in truth.verbs.values()):
                add(word, "verb", False, set(truth.verbs))
        elif word.endswith(".py") and CHECK_SCRIPT.fullmatch(word[:-3]) and not upstream:
            add(word, "check", word[:-3] in truth.stems, {stem + ".py" for stem in truth.stems})
        for call in OP_CALL.finditer(span):
            if call.group(1) in truth.ops and truth.ops[call.group(1)]:
                op = call.group(1)
                for key in _keys(span, call.end()):
                    add(f"{op} {key}", "param", key in truth.ops[op] | truth.call_fields,
                        {f"{op} {k}" for k in truth.ops[op]})
        for name, keys in truth.verbs.items():
            for call in re.finditer(rf"\b{name} ?\{{", span):
                for key in _keys(span, call.end()):
                    add(f"{name} {key}", "arg", key in keys, {f"{name} {k}" for k in keys})
        if "/" in word and not re.search(r"[<>*{}$ |,=]|\.\.\.|://", word) and "." in word.rsplit("/", 1)[1] \
                and not upstream and (word.split("/")[0] in truth.tops or (
                    word.split("/")[0] in truth.skill_tops and word.endswith((".py", ".sh", ".mjs")))):
            add(word, "path", truth.path_exists(page, word.split("#")[0]))
    for first, second in EXPORTER_WORD.findall(text):
        add(first or second, "exporter", (first or second) in truth.exporters, truth.exporters)
    for form in TO_FORM.findall(text):
        add(form, "exporter", form in truth.exporters, truth.exporters)
    for target in [*LINK.findall(text), *QUOTED_PATH.findall(text)]:
        if not re.match(r"[a-z]+:", target) and not re.search(r"[<>*{}]", target):
            add(target, "path", truth.path_exists(page, target))
    for match in RENDER_COMMAND.finditer(text):
        first, second, rest = match.group(1), match.group(2) or "", match.group(3)
        if f"{first} {second}" in LOCAL_PARSERS or first in LOCAL_PARSERS:
            command = f"{first} {second}" if f"{first} {second}" in LOCAL_PARSERS else first
            allowed = truth.flags[command]
            add(f"render {command}", "verb", True)
        elif f"{first}_{second}" in truth.verbs or first in truth.verbs:
            verb = f"{first}_{second}" if f"{first}_{second}" in truth.verbs else first
            allowed = {key.replace("_", "-") for key in truth.verbs[verb]} | truth.verbs[verb] | {"json", "help"}
            command = verb.replace("_", " ", 1)
            add(f"render {command}", "verb", True)
        elif first in truth.nouns and second:
            add(f"render {first} {second}", "verb", False, {"render " + v.replace("_", " ", 1) for v in truth.verbs})
            continue
        else:
            continue
        for flag in FLAG.findall(rest):
            add(f"render {command} --{flag}", "flag", flag in allowed, {f"render {command} --{f}" for f in allowed})
    for script, argv in ARGV.findall(text):
        base = script.rsplit("/", 1)[-1]
        words = re.findall(r"\"([^\"]*)\"", argv)
        kit = base == "studio_main.py"  # the kit's one entry, written into the sandbox; its first word is the command
        if kit and not argv.lstrip().startswith('"'):
            continue
        if kit:
            base = words[0].replace("-", "_") + ".py"
        sources = [p for p in truth.files if p.name == base]
        add(f"{script} {words[0]}" if kit else script, "path", bool(sources))
        have = set(FLAG.findall("\n".join(p.read_text(errors="replace") for p in sources)))
        for flag in (w[2:] for w in words if w.startswith("--")):
            add(f"{script} --{flag}", "flag", flag in have, {f"{script} --{f}" for f in have})
    return list(rows.values())


def lint(render: Path = RENDER) -> list[Row]:
    truth = Truth(render)
    return [row for page in pages(render) for row in lint_page(page, truth)]


def misses(render: Path = RENDER) -> list[Row]:
    return [row for row in lint(render) if not row.exists]


def main(argv: list[str]) -> int:
    rows = lint()
    total, missed = Counter(row.kind for row in rows), Counter(row.kind for row in rows if not row.exists)
    for row in rows:
        if "--all" in argv or not row.exists:
            print("\t".join((row.page, row.name, row.kind, "yes" if row.exists else "no", row.nearest)))
    for kind in sorted(total):
        print(f"# {kind}: {total[kind]} named, {missed[kind]} missing", file=sys.stderr)
    print(f"# all: {len(rows)} named, {sum(missed.values())} missing", file=sys.stderr)
    return 1 if missed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
