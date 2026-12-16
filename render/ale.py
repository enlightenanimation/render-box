"""An ALE task from a finished world: ``render ale export`` packages one world version, and its hidden instances
(each a fork of it), into the task folder ALE (Agent's Last Exam) reads, and ``render ale lint`` checks a task folder
against ALE's rules. Both run on the caller's computer, like ``render world pack``: the world arrives as the plain
``.rwb`` that ``world_export`` answers (``bundle.py``), so every byte is checked against the world's own SHA-256
manifest on the way out, and no engine, store or network is touched.

**The task folder** follows ALE's public task layout (``agentslastexam/ale-tasks-base``, schema ``1.4+ale.1``), under
``tasks/<platform>/<slug>/``::

    task.toml                    schema_version, artifacts, [task], [metadata], [environment], [agent],
                                 [verifier] (environment_mode = "separate"), [verifier.environment]
    instruction.md               what the agent is asked to do
    environment/Dockerfile       FROM the pinned ALE base; copies assets/ in
    environment/assets/**        what the agent sees: calibrated photos, spec and drawing PDFs, a practice scene
    environment/assets.sha256    "<sha256>  assets/<path>" per asset, straight from the world's manifest
    tests/test.sh, verify.py     the verifier, run apart from the agent; it writes a reward in [0, 1]
    tests/assets/**              its ground truth: reference meshes, MJCF, tolerances, metric.json, provenance.json,
                                 instances/i0..iN/** (the hidden instances)
    solution/solve.sh, assets/** the oracle, which ``ale validate`` must score 1

**The world it reads.** One version of the task world holds, by path:

- ``ale/task.json``: ``render.ale_task.v1`` (``TASK_FIELDS``): ``platform`` and ``slug``, ``keywords``, ``notes``,
  ``metric`` (``{name, lo: 0, hi: 1}``: the outcome the verifier scores) and ``budgets`` (``BUDGET_BOUNDS``).
- ``env/**``, when the version holds ``env/env.json``: a robot environment package (``robot_env.py``), linted and
  copied to ``environment/assets/env/``; its other half is already under ``hidden/``.
- ``ale/instruction.md``; ``visible/**`` (to ``environment/assets/``); ``hidden/verify.py`` (to
  ``tests/verify.py``) and the rest of ``hidden/**`` (to ``tests/assets/``); ``solution/solve.sh`` and the rest of
  ``solution/**`` (to ``solution/``).

Every other path (work files, ``.blend`` scenes, renders, logs) stays out of the task. Each hidden instance is a fork
of the task world (its bundle's version 0 has the task world as parent), named ``i0``, ``i1``, ... with no gap; its
head's ``instance/**`` becomes ``tests/assets/instances/<id>/**``.

**Determinism.** The same bundles give the same folder, byte for byte: ``task.toml`` comes from ``_toml`` in a fixed
key order, JSON with sorted keys, every list sorted, no clock and no host detail.

**Lint** (``lint``) reads a task folder, trusts nothing the exporter wrote, and answers every fault by its rule
(``RULES``); ``export`` lints its own output and leaves nothing at the target on a fault. The ALE task format of the
robotics domain is private: the rules come from its public base repository and its engine's documented lint (unknown
keys fail, a base image pinned by tag, a separate verifier for hidden ground truth), and from this exporter's own
contract (an outcome metric in [0, 1] that is not wall-clock, a verifier that reads no clock, assets equal to their
listed hashes, a visible surface with no hidden byte or path, instances with no gap).

Public API: ``export(main, instances, out, version=None) -> dict``, ``lint(task_dir) -> [{code, message}]``,
``main(argv)``; ``KIND``, ``RULES``, ``BASE_IMAGE``, ``SCHEMA_VERSION``, ``ARTIFACT``, ``ALLOWED_KEYS``. A refusal is a
``RenderRefusal`` (400) whose code is a rule's name. Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import tomllib
from pathlib import Path
from typing import Any, Mapping, Sequence, TextIO

from . import bundle, robot_env
from .protocol import RenderRefusal

KIND = "render.ale_task.v1"
PROVENANCE_KIND = "render.ale_provenance.v1"
SCHEMA_VERSION = "1.4+ale.1"
ARTIFACT = "/home/user/submission"
#: The one base every exported task builds from, pinned by version tag (``BASE_RE`` is what lint accepts).
BASE_IMAGE = "ghcr.io/agentslastexam/container-ubuntu22-base:0.1.1"
BASE_RE = re.compile(r"ghcr\.io/agentslastexam/[a-z0-9][a-z0-9._-]*:[0-9][A-Za-z0-9._-]*(@sha256:[0-9a-f]{64})?")
SLUG_RE = re.compile(r"[a-z0-9][a-z0-9_-]{0,62}")
INSTANCE_RE = re.compile(r"i(0|[1-9][0-9]?)")
TASK_FILE, INSTRUCTION = "ale/task.json", "ale/instruction.md"
VISIBLE, HIDDEN, SOLUTION, INSTANCE = "visible/", "hidden/", "solution/", "instance/"
VERIFY, SOLVE = "hidden/verify.py", "solution/solve.sh"
TEST_SH = "#!/usr/bin/env bash\nexec python3 verify.py\n"
TASK_FIELDS = frozenset({"kind", "platform", "slug", "keywords", "notes", "metric", "budgets"})
#: Each budget and its bounds, inclusive: seconds for the agent, the verifier and the image build; CPUs, memory and
#: storage in megabytes, GPUs.
BUDGET_BOUNDS = {"agent_timeout_s": (60, 86_400), "verifier_timeout_s": (10, 7_200), "build_timeout_s": (60, 7_200),
                 "cpus": (1, 64), "memory_mb": (512, 262_144), "storage_mb": (1_024, 1_048_576), "gpus": (0, 8)}
#: Every key a task.toml may hold, by table (``""`` is the top level); any other key is ``ALE_UNKNOWN_KEY``.
ALLOWED_KEYS = {
    "": {"schema_version", "artifacts", "task", "metadata", "environment", "agent", "verifier", "solution"},
    "task": {"name", "keywords"},
    "metadata": {"blocked", "blocked_reason", "source_platform", "source_id", "source_snapshot", "conversion_notes"},
    "environment": {"os", "build_timeout_sec", "cpus", "memory_mb", "storage_mb", "gpus", "gpu_types",
                    "gpu_memory_mb", "env"},
    "agent": {"user", "timeout_sec", "network_mode", "allowed_hosts", "workdir"},
    "verifier": {"timeout_sec", "environment_mode", "env", "user", "network_mode", "environment"},
    "verifier.environment": {"cpus", "memory_mb", "storage_mb", "gpus"},
    "solution": {"env"},
}
#: The keys an exported task must carry, by table.
REQUIRED_KEYS = {"": {"schema_version", "artifacts"}, "task": {"name"}, "agent": {"timeout_sec"},
                 "verifier": {"timeout_sec", "environment_mode"},
                 "environment": {"build_timeout_sec", "cpus", "memory_mb", "storage_mb", "gpus"}}
#: A metric named for elapsed time is a wall-clock metric, whatever its range.
WALL_CLOCK_NAME = re.compile(r"(^|_)(time|times|seconds|secs|s|ms|latency|duration|elapsed|runtime|fps|speed)(_|$)")
#: Calls that read a clock: a verifier that calls one scores the machine, not the submission.
CLOCK_CALLS = frozenset({"time.time", "time.time_ns", "time.perf_counter", "time.perf_counter_ns", "time.monotonic",
                         "time.monotonic_ns", "time.process_time", "time.process_time_ns", "datetime.now",
                         "datetime.utcnow", "datetime.datetime.now", "datetime.datetime.utcnow", "date.today",
                         "datetime.date.today"})
#: The files a task folder holds; anything else is ``ALE_UNEXPECTED_FILE``.
TOP_FILES = frozenset({"task.toml", "instruction.md", "environment/Dockerfile", "environment/assets.sha256",
                       "tests/test.sh", "tests/verify.py", "tests/assets/metric.json", "tests/assets/provenance.json",
                       "solution/solve.sh"})
TOP_PREFIXES = ("environment/assets/", "tests/assets/", "solution/assets/")
#: The paths a visible file may not name: the verifier's and the oracle's.
HIDDEN_NAME = re.compile(rb"tests/(assets|verify\.py|test\.sh)|solution/(assets|solve\.sh)|instances/i[0-9]")
#: Each lint rule, by the code its refusal carries.
RULES = {
    "ALE_TASK_INVALID": "task.toml is TOML with every key an exported task needs",
    "ALE_UNKNOWN_KEY": "task.toml holds no key the schema does not name",
    "ALE_SCHEMA_VERSION": f'schema_version is "{SCHEMA_VERSION}"',
    "ALE_ARTIFACTS": f'artifacts is exactly ["{ARTIFACT}"]',
    "ALE_VERIFIER_NOT_SEPARATE": '[verifier] environment_mode is "separate", so the agent never sees tests/',
    "ALE_BASE_UNPINNED": "the Dockerfile's one FROM is an agentslastexam base pinned by version tag",
    "ALE_METRIC_RANGE": "tests/assets/metric.json declares the outcome metric over [0, 1]",
    "ALE_WALL_CLOCK_METRIC": "the metric is no elapsed-time measure and the verifier reads no clock",
    "ALE_VERIFIER_MISSING": "tests/test.sh runs tests/verify.py, which parses as Python",
    "ALE_SOLUTION_MISSING": "solution/solve.sh is there, so ale validate can score the oracle",
    "ALE_ASSET_HASH_MISMATCH": "assets.sha256 lists every asset once with its bytes' sha256, and nothing else",
    "ALE_HIDDEN_LEAK": "the visible surface holds no verifier or oracle byte and names no hidden path",
    "ALE_UNEXPECTED_FILE": "the folder holds only the files of the layout, and no link",
    "ALE_INSTANCES": "the hidden instances are i0, i1, ... with no gap, at least one",
    "ALE_BUDGET": "every budget is an integer inside its bounds",
    "ALE_WORLD_INVALID": "the world version holds a whole render.ale_task.v1 task",
    "ALE_INSTANCE_NOT_A_FORK": "each instance bundle is a fork of the task world",
}


def _refuse(code: str, message: str) -> RenderRefusal:
    assert code in RULES, code
    return RenderRefusal(code, message[:500])


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


# --- reading a world bundle -------------------------------------------------------------------------------------


class World:
    """One version of a world read from its ``.rwb``: ``files`` by path (sha256 and bytes from the version record),
    ``read(path)`` its bytes, checked against that sha256, and ``provenance()``."""

    def __init__(self, raw: bytes, version: int | None = None) -> None:
        size = bundle.manifest_size(raw[:bundle.BLOCK])
        doc, bundle_id = bundle.read(raw[bundle.BLOCK:bundle.BLOCK + size], len(raw))
        records = {r["version"]: r for r in doc["versions"]}
        number = doc["source"]["head"] if version is None else version
        if number not in records:
            raise _refuse("ALE_WORLD_INVALID", f"the bundle holds versions {min(records)}..{max(records)}, not "
                          f"version {number}")
        self.raw, self.doc, self.bundle = raw, doc, bundle_id
        self.world, self.version, self.record = doc["source"]["world"], number, records[number]
        self.first = records[min(records)]
        self.offsets = {f["sha256"]: f["offset"] for f in doc["files"]}
        self.files = {f["path"]: f for f in self.record["files"]}

    def read(self, path: str) -> bytes:
        row = self.files[path]
        at = self.offsets[row["sha256"]]
        data = self.raw[at:at + row["bytes"]]
        if len(data) != row["bytes"] or _sha(data) != row["sha256"]:
            raise RenderRefusal("BUNDLE_INVALID", f"the bundle's bytes for {path} are not its sha256")
        return data

    def under(self, prefix: str) -> list[str]:
        return sorted(p for p in self.files if p.startswith(prefix))

    def provenance(self) -> dict[str, Any]:
        return {"world": self.world, "version": self.version, "bundle": self.bundle, "content": self.doc["content"]}


# --- the declaration --------------------------------------------------------------------------------------------


def _metric_faults(metric: Any) -> list[tuple[str, str]]:
    if not isinstance(metric, dict) or set(metric) != {"name", "lo", "hi"} or not isinstance(metric["name"], str) \
            or not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", metric["name"]):
        return [("ALE_METRIC_RANGE", f"the metric {metric!r} is not {{name, lo, hi}} with a snake_case name")]
    faults = []
    if not all(isinstance(metric[k], (int, float)) and not isinstance(metric[k], bool) for k in ("lo", "hi")) \
            or (metric["lo"], metric["hi"]) != (0, 1):
        faults.append(("ALE_METRIC_RANGE", f"metric {metric['name']} ranges over [{metric['lo']}, {metric['hi']}], "
                       "not [0, 1]"))
    if WALL_CLOCK_NAME.search(metric["name"]):
        faults.append(("ALE_WALL_CLOCK_METRIC", f"metric {metric['name']} names an elapsed-time measure; score the "
                       "outcome, never the machine's speed"))
    return faults


def _budget_faults(budgets: Any) -> list[tuple[str, str]]:
    if not isinstance(budgets, dict) or set(budgets) != set(BUDGET_BOUNDS):
        return [("ALE_BUDGET", f"budgets names {sorted(budgets) if isinstance(budgets, dict) else budgets!r}, not "
                 f"{sorted(BUDGET_BOUNDS)}")]
    return [("ALE_BUDGET", f"budget {k} is {budgets[k]!r}, not an integer in [{lo}, {hi}]")
            for k, (lo, hi) in BUDGET_BOUNDS.items() if not (_int(budgets[k]) and lo <= budgets[k] <= hi)]


def declaration(task: Any) -> dict[str, Any]:
    """``task`` checked as a ``render.ale_task.v1``; the first fault refuses by its rule."""
    if not isinstance(task, dict) or task.get("kind") != KIND or set(task) != TASK_FIELDS:
        raise _refuse("ALE_WORLD_INVALID", f"{TASK_FILE} is not a {KIND} with exactly {sorted(TASK_FIELDS)}")
    for key in ("platform", "slug"):
        if not isinstance(task[key], str) or not SLUG_RE.fullmatch(task[key]):
            raise _refuse("ALE_WORLD_INVALID", f"{key} {task[key]!r} is not a lowercase slug")
    if not isinstance(task["keywords"], list) or not all(isinstance(k, str) and k for k in task["keywords"]) \
            or not isinstance(task["notes"], str):
        raise _refuse("ALE_WORLD_INVALID", "keywords is not a list of words, or notes is not text")
    faults = _metric_faults(task["metric"]) + _budget_faults(task["budgets"])
    if faults:
        raise _refuse(*faults[0])
    return task


# --- writing -----------------------------------------------------------------------------------------------------


def _toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)   # a JSON string is a TOML basic string
    if isinstance(value, list):
        return "[" + ", ".join(_toml_value(v) for v in value) + "]"
    raise TypeError(value)


def _toml(tables: Sequence[tuple[str, Mapping[str, Any]]]) -> str:
    """TOML in the order given: the ``""`` table's keys first, then each ``[table]``."""
    out = []
    for name, keys in tables:
        if name:
            out.append(f"\n[{name}]")
        out += [f"{k} = {_toml_value(v)}" for k, v in keys.items()]
    return "\n".join(out).lstrip("\n") + "\n"


def task_toml(task: Mapping[str, Any], source: Mapping[str, Any]) -> str:
    b = task["budgets"]
    name = task["slug"].replace("_", "-")
    return _toml([
        ("", {"schema_version": SCHEMA_VERSION, "artifacts": [ARTIFACT]}),
        ("task", {"name": f"agentslastexam/{name}", "keywords": sorted(set(task["keywords"]))}),
        ("metadata", {"source_platform": "render-box", "source_id": source["world"],
                      "source_snapshot": f"v{source['version']}:{source['content']}",
                      "conversion_notes": task["notes"]}),
        ("environment", {"build_timeout_sec": b["build_timeout_s"], "cpus": b["cpus"], "memory_mb": b["memory_mb"],
                         "storage_mb": b["storage_mb"], "gpus": b["gpus"]}),
        ("agent", {"user": "user", "timeout_sec": b["agent_timeout_s"], "network_mode": "no-network"}),
        ("verifier", {"timeout_sec": b["verifier_timeout_s"], "environment_mode": "separate"}),
        ("verifier.environment", {"cpus": b["cpus"], "memory_mb": b["memory_mb"]}),
    ])


def dockerfile() -> str:
    return (f"FROM {BASE_IMAGE}\n"
            "COPY assets/ /home/user/assets/\n"
            f"RUN mkdir -p {ARTIFACT} && chown -R user:user /home/user\n"
            "USER user\n"
            "WORKDIR /home/user\n")


def assets_sha256(rows: Sequence[tuple[str, str]]) -> str:
    """``sha256sum`` lines (``<hex>  assets/<path>``), sorted by path, relative to ``environment/``."""
    return "".join(f"{sha}  assets/{path}\n" for path, sha in sorted(rows))


def _json(doc: Any) -> bytes:
    return (json.dumps(doc, indent=2, sort_keys=True) + "\n").encode()


def export(main: bytes, instances: Mapping[str, bytes], out: Path, *, version: int | None = None) -> dict[str, Any]:
    """Writes ``out/tasks/<platform>/<slug>/`` from the task world's ``.rwb`` (``version``, default its head) and
    each instance fork's ``.rwb`` by id, lints it, and answers ``{task, files, assets, instances, provenance}``. A
    fault leaves the target as it was."""
    world = World(main, version)
    for path in (TASK_FILE, INSTRUCTION, VERIFY, SOLVE):
        if path not in world.files:
            raise _refuse("ALE_WORLD_INVALID", f"world {world.world} version {world.version} holds no {path}")
    try:
        task = declaration(json.loads(world.read(TASK_FILE)))
    except ValueError:
        raise _refuse("ALE_WORLD_INVALID", f"{TASK_FILE} is not JSON") from None
    ids = sorted(instances, key=lambda i: int(i[1:]) if INSTANCE_RE.fullmatch(i) else -1)
    if not ids or ids != [f"i{n}" for n in range(len(ids))]:
        raise _refuse("ALE_INSTANCES", f"instances {ids} are not i0..i{max(len(ids) - 1, 0)} with no gap, at least one")
    forks = {}
    for i in ids:
        fork = World(instances[i])
        parent = fork.first["parent"]
        if fork.first["version"] != 0 or not parent or parent.get("world") != world.world:
            raise _refuse("ALE_INSTANCE_NOT_A_FORK", f"instance {i} (world {fork.world}) is not a fork of task world "
                          f"{world.world}: its first version has parent {parent}")
        if not fork.under(INSTANCE):
            raise _refuse("ALE_WORLD_INVALID", f"instance {i} (world {fork.world}) holds nothing under {INSTANCE}")
        forks[i] = fork
    provenance = {"kind": PROVENANCE_KIND, "task": world.provenance(),
                  "instances": {i: fork.provenance() for i, fork in forks.items()}}
    files: dict[str, bytes] = {
        "task.toml": task_toml(task, world.provenance()).encode(),
        "instruction.md": world.read(INSTRUCTION),
        "environment/Dockerfile": dockerfile().encode(),
        "tests/test.sh": TEST_SH.encode(),
        "tests/verify.py": world.read(VERIFY),
        "tests/assets/metric.json": _json(task["metric"]),
        "tests/assets/provenance.json": _json(provenance),
    }
    assets = []
    for path in world.under(VISIBLE):
        rel = path[len(VISIBLE):]
        files[f"environment/assets/{rel}"] = world.read(path)
        assets.append((rel, world.files[path]["sha256"]))   # straight from the world's manifest
    if robot_env.ENV_FILE in world.files:
        # A robot environment package rides along: what a policy sees (env/**) beside the visible files, its
        # verifier half (hidden/**) with the ground truth below. It is linted first: a package whose files disagree
        # would export a task no runtime can load.
        package = {path: world.read(path) for prefix in (robot_env.ENV, HIDDEN) for path in world.under(prefix)}
        faults = robot_env.lint(package)
        if faults:
            raise RenderRefusal(faults[0]["code"], faults[0]["message"])
        for path in world.under(robot_env.ENV):
            files[f"environment/assets/{path}"] = world.read(path)
            assets.append((path, world.files[path]["sha256"]))
        assets.sort()
    files["environment/assets.sha256"] = assets_sha256(assets).encode()
    for path in world.under(HIDDEN):
        if path != VERIFY:
            files[f"tests/assets/{path[len(HIDDEN):]}"] = world.read(path)
    for path in world.under(SOLUTION):
        files[path if path == SOLVE else f"solution/assets/{path[len(SOLUTION):]}"] = world.read(path)
    for i, fork in forks.items():
        for path in fork.under(INSTANCE):
            files[f"tests/assets/instances/{i}/{path[len(INSTANCE):]}"] = fork.read(path)
    target = out / "tasks" / task["platform"] / task["slug"]
    target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f".{task['slug']}.", dir=target.parent))
    try:
        for rel in sorted(files):
            (stage / rel).parent.mkdir(parents=True, exist_ok=True)
            (stage / rel).write_bytes(files[rel])
        faults = lint(stage)
        if faults:
            raise _refuse(faults[0]["code"], faults[0]["message"])
        if target.exists():
            shutil.rmtree(target)
        os.replace(stage, target)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    return {"task": target.relative_to(out).as_posix(), "files": len(files), "assets": len(assets),
            "instances": ids, "provenance": provenance}


# --- lint ---------------------------------------------------------------------------------------------------------


def _clock_calls(source: str) -> list[str]:
    """The clock-reading calls in ``source`` by dotted name, following ``import x as y`` and ``from x import y``."""
    tree = ast.parse(source)
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            aliases.update({a.asname or a.name: a.name for a in node.names})
        elif isinstance(node, ast.ImportFrom) and node.module:
            aliases.update({a.asname or a.name: f"{node.module}.{a.name}" for a in node.names})
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        parts, at = [], node.func
        while isinstance(at, ast.Attribute):
            parts.insert(0, at.attr)
            at = at.value
        if isinstance(at, ast.Name):
            name = ".".join([aliases.get(at.id, at.id), *parts])
            if name in CLOCK_CALLS:
                found.append(f"{name} (line {node.lineno})")
    return sorted(found)


def _key_faults(doc: Mapping[str, Any]) -> list[tuple[str, str]]:
    faults = []
    tables = {"": doc, **{k: v for k, v in doc.items() if isinstance(v, dict)}}
    if isinstance(doc.get("verifier"), dict) and isinstance(doc["verifier"].get("environment"), dict):
        tables["verifier.environment"] = doc["verifier"]["environment"]
    for name, table in tables.items():
        allowed = ALLOWED_KEYS.get(name)
        if allowed is None:
            faults.append(("ALE_UNKNOWN_KEY", f"task.toml has a table [{name}] the schema does not name"))
            continue
        faults += [("ALE_UNKNOWN_KEY", f"task.toml has {f'[{name}] ' if name else ''}{k}, a key the schema does not "
                    "name") for k in sorted(set(table) - allowed)]
    missing = [f"{t + '.' if t else ''}{k}" for t, keys in REQUIRED_KEYS.items() for k in sorted(keys)
               if k not in (tables.get(t) or {})]
    if missing:
        faults.append(("ALE_TASK_INVALID", f"task.toml lacks {', '.join(missing)}"))
    return faults


def _toml_faults(doc: Mapping[str, Any]) -> list[tuple[str, str]]:
    faults = _key_faults(doc)
    if doc.get("schema_version") != SCHEMA_VERSION:
        faults.append(("ALE_SCHEMA_VERSION", f"schema_version is {doc.get('schema_version')!r}"))
    if doc.get("artifacts") != [ARTIFACT]:
        faults.append(("ALE_ARTIFACTS", f"artifacts is {doc.get('artifacts')!r}"))
    verifier = doc.get("verifier") if isinstance(doc.get("verifier"), dict) else {}
    if verifier.get("environment_mode") != "separate":
        faults.append(("ALE_VERIFIER_NOT_SEPARATE", f"environment_mode is {verifier.get('environment_mode')!r}"))
    if any(code == "ALE_TASK_INVALID" for code, _ in faults):
        return faults   # a missing budget key is named once, as missing
    env, agent = doc["environment"], doc["agent"]
    budgets = {"agent_timeout_s": agent["timeout_sec"], "verifier_timeout_s": verifier["timeout_sec"],
               "build_timeout_s": env["build_timeout_sec"],
               **{k: env[k] for k in ("cpus", "memory_mb", "storage_mb", "gpus")}}
    return faults + _budget_faults(budgets)


def _listed(text: str) -> list[tuple[str, str]] | None:
    rows = []
    for line in text.splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (assets/\S(?:.*\S)?)", line)
        if not match:
            return None
        rows.append((match.group(2), match.group(1)))
    return rows


def lint(task_dir: Path) -> list[dict[str, str]]:
    """Every fault of the task folder ``task_dir``, each ``{code, message}`` with ``code`` a ``RULES`` name, in a
    fixed order; empty when it passes."""
    faults: list[tuple[str, str]] = []
    every = sorted(p.relative_to(task_dir).as_posix() for p in task_dir.rglob("*") if p.is_file() or p.is_symlink())
    links = {p for p in every if (task_dir / p).is_symlink()}
    faults += [("ALE_UNEXPECTED_FILE", f"{p} is a link; a task holds files only") for p in sorted(links)]
    faults += [("ALE_UNEXPECTED_FILE", f"{p} is not part of the task layout") for p in every
               if p not in TOP_FILES and not p.startswith(TOP_PREFIXES)]
    files = [p for p in every if p not in links]
    codes = {"tests/test.sh": "ALE_VERIFIER_MISSING", "tests/verify.py": "ALE_VERIFIER_MISSING",
             "tests/assets/metric.json": "ALE_METRIC_RANGE", "solution/solve.sh": "ALE_SOLUTION_MISSING"}
    faults += [(codes.get(p, "ALE_TASK_INVALID"), f"{p} is missing") for p in sorted(TOP_FILES) if p not in files]

    def text(rel: str) -> str | None:
        try:
            return (task_dir / rel).read_text(encoding="utf-8") if rel in files else None
        except UnicodeDecodeError:
            faults.append(("ALE_TASK_INVALID", f"{rel} is not UTF-8 text"))
            return None

    if (source := text("task.toml")) is not None:
        try:
            faults += _toml_faults(tomllib.loads(source))
        except tomllib.TOMLDecodeError as error:
            faults.append(("ALE_TASK_INVALID", f"task.toml is not TOML: {error}"))
    if (source := text("environment/Dockerfile")) is not None:
        froms = [line.split()[1:] for line in source.splitlines() if line.strip().upper().startswith("FROM ")]
        if len(froms) != 1 or len(froms[0]) != 1 or not BASE_RE.fullmatch(froms[0][0]):
            faults.append(("ALE_BASE_UNPINNED", f"the Dockerfile's FROM lines are {froms}"))
    if (source := text("tests/test.sh")) is not None and not re.search(r"(?m)^\s*(exec\s+)?python3\s+verify\.py\b",
                                                                        source):
        faults.append(("ALE_VERIFIER_MISSING", "tests/test.sh does not run python3 verify.py"))
    if (source := text("tests/verify.py")) is not None:
        try:
            clocks = _clock_calls(source)
        except (SyntaxError, ValueError) as error:
            faults.append(("ALE_VERIFIER_MISSING", f"tests/verify.py does not parse: {error}"))
        else:
            if clocks:
                faults.append(("ALE_WALL_CLOCK_METRIC", f"tests/verify.py reads a clock: {', '.join(clocks)}"))
    if (source := text("tests/assets/metric.json")) is not None:
        try:
            faults += _metric_faults(json.loads(source))
        except ValueError:
            faults.append(("ALE_METRIC_RANGE", "tests/assets/metric.json is not JSON"))
    assets = {p[len("environment/"):]: p for p in files if p.startswith("environment/assets/")}
    if (source := text("environment/assets.sha256")) is not None:
        rows = _listed(source)
        if rows is None:
            faults.append(("ALE_ASSET_HASH_MISMATCH", "assets.sha256 has a line that is not '<sha256>  assets/<path>'"))
        else:
            listed = dict(rows)
            if len(listed) != len(rows):
                faults.append(("ALE_ASSET_HASH_MISMATCH", "assets.sha256 lists a path twice"))
            faults += [("ALE_ASSET_HASH_MISMATCH", f"{p} is listed and absent") for p in sorted(set(listed) - set(assets))]
            faults += [("ALE_ASSET_HASH_MISMATCH", f"{p} is present and not listed") for p in sorted(set(assets) - set(listed))]
            faults += [("ALE_ASSET_HASH_MISMATCH", f"{p}'s bytes are not its listed sha256")
                       for p in sorted(set(listed) & set(assets)) if _sha((task_dir / assets[p]).read_bytes()) != listed[p]]
    hidden = {_sha(data): p for p in files if p.startswith(("tests/", "solution/"))
              if (data := (task_dir / p).read_bytes()).strip()}
    for p in files:
        if not (p.startswith("environment/") or p in ("instruction.md", "task.toml")):
            continue
        data = (task_dir / p).read_bytes()
        if data.strip() and _sha(data) in hidden:
            faults.append(("ALE_HIDDEN_LEAK", f"{p} is the same bytes as hidden {hidden[_sha(data)]}"))
        elif HIDDEN_NAME.search(data):
            faults.append(("ALE_HIDDEN_LEAK", f"{p} names a hidden path ({HIDDEN_NAME.search(data).group().decode()})"))
    ids = sorted({p.split("/")[3] for p in files if p.startswith("tests/assets/instances/") and p.count("/") >= 4},
                 key=lambda i: (len(i), i))
    if not ids or ids != [f"i{n}" for n in range(len(ids))]:
        faults.append(("ALE_INSTANCES", f"tests/assets/instances holds {ids}, not i0..iN with no gap, at least one"))
    return [{"code": code, "message": message[:500]} for code, message in faults]


# --- the command line ---------------------------------------------------------------------------------------------


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="render ale", description="ALE task export and lint.")
    words = parser.add_subparsers(dest="command", required=True)
    exporting = words.add_parser("export", help="write tasks/<platform>/<slug>/ from a world_export .rwb")
    exporting.add_argument("bundle", type=Path, help="the task world's .rwb")
    exporting.add_argument("--version", type=int, help="the version to export (default: the bundle's head)")
    exporting.add_argument("--instance", action="append", default=[], metavar="ID=RWB",
                           help="a hidden instance: its id (i0, i1, ...) and its fork's .rwb; repeat for each")
    exporting.add_argument("--out", type=Path, required=True, help="the folder that holds tasks/")
    linting = words.add_parser("lint", help="check a task folder against ALE's rules")
    linting.add_argument("task", type=Path, help="tasks/<platform>/<slug>")
    return parser


def main(argv: Sequence[str], out: TextIO | None = None, err: TextIO | None = None) -> int:
    """``render ale export`` and ``render ale lint``: print one JSON answer; exit 0 on a pass, 2 on a fault."""
    out, err = out or sys.stdout, err or sys.stderr
    args = _parser().parse_args(list(argv))
    try:
        if args.command == "lint":
            faults = lint(args.task)
            out.write(json.dumps({"task": str(args.task), "pass": not faults, "faults": faults}, indent=2) + "\n")
            return 0 if not faults else 2
        instances = {}
        for item in args.instance:
            name, _, path = item.partition("=")
            if not path or name in instances:
                err.write(f"render: --instance {item!r} is not ID=RWB, or names {name} a second time\n")
                return 2
            instances[name] = Path(path).read_bytes()
        answer = export(args.bundle.read_bytes(), instances, args.out, version=args.version)
        out.write(json.dumps(answer, indent=2, sort_keys=True) + "\n")
        return 0
    except RenderRefusal as refusal:
        out.write(json.dumps({"error": refusal.doc()}, indent=2) + "\n")
        return 2
    except OSError as error:
        err.write(f"render: {error.filename}: {error.strerror}\n")
        return 2
