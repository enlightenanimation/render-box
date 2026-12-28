"""Weight sets pulled on demand: the manifests, and the engine's side of them.

A large model's weights are in no worker image. Each set is one manifest, ``images/weights/<name>.json``::

    {"name", "publisher", "licence", "licence_url", "operations": ["video.x"], "total_bytes",
     "files": [{"path", "url", "sha256", "bytes"}]}

The hashes and sizes are the publisher's own published values. The remote build mirrors each file once into the
engine's weights store (``images/mirror_weights.py``), a prefix of the store the engine already has, keyed by hash:
``weights/sha256/<sha256>``. When the engine dispatches an operation a manifest names, the worker's call carries a
signed read link for each file of the set (``WorkerCall.weights``); the worker keeps them on its own disk
(``worker/weights.py``). A set that is not mirrored is refused before any machine starts.

Only the standard library is imported, so the bake's preflight and the mirror step read this file alone.

Public API: ``MANIFESTS``; ``manifest_faults(doc, stem=None)``; ``load(folder=MANIFESTS)``; ``folder_faults(folder)``;
``by_operation(sets)``; ``blob(sha256)``; ``safe_path(path)``; ``NotMirrored``; ``WeightStore(store, sets=None)``
with ``sets_of(op)``, ``pull_bytes(op)``, ``missing(name)``, ``require(op)``, ``links(op, ttl_s)``, ``facts(op)``.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Mapping

MANIFESTS = Path(__file__).resolve().parent / "images" / "weights"
#: Where a mirrored file is held in the engine's store, by its own hash.
PREFIX = "weights/sha256/"
FIELDS = frozenset({"name", "publisher", "licence", "licence_url", "operations", "total_bytes", "files", "published"})
#: ``published``: when the weights were first published, from the primary source (``docs/index/first_published.py``):
#: ``{first_published, precision, basis, source}``, or ``{first_published: null, unknown: <reason>}``. Never guessed.
PRECISIONS = ("day", "month", "year")
DATE_RE = re.compile(r"\d{4}(-\d\d(-\d\d)?)?")
FILE_FIELDS = frozenset({"path", "url", "sha256", "bytes"})
NAME_RE = re.compile(r"[a-z0-9][a-z0-9_.-]{0,62}")
SHA_RE = re.compile(r"[0-9a-f]{64}")
OP_RE = re.compile(r"[a-z0-9_]+(\.[a-z0-9_]+)+")
#: A licence line that names one of these is not admitted (the engine's licence rule); OpenRAIL is.
REFUSED_LICENCE = re.compile(r"non[- ]?commercial|research[- ]only|\bagpl|\bcc[- ]by[- ]nc|\bnc\b", re.I)
#: How long an answer that a set is not mirrored stands before the store is asked again.
MISSING_TTL_S = 60.0


def safe_path(path: Any) -> bool:
    """A file's place inside its set's folder: relative, forward slashes, no ``..``, no hidden first part."""
    if not isinstance(path, str) or not path or len(path) > 300 or "\\" in path or path.startswith("/"):
        return False
    parts = PurePosixPath(path).parts
    return bool(parts) and "/".join(parts) == path and all(p not in ("", ".", "..") and not p.startswith(".") for p in parts)


def _https(url: Any) -> bool:
    return isinstance(url, str) and url.startswith("https://") and len(url) > 12 and not re.search(r"\s", url)


def _whole(value: Any) -> bool:
    return type(value) is int and value > 0


def published_faults(published: Any, label: str) -> list[str]:
    """Why ``published`` is neither a sourced first-publication date nor a stated unknown; none when it is one."""
    if not isinstance(published, dict):
        return [f"{label}: published is missing (a date with its source, or an unknown with its reason)"]
    day = published.get("first_published")
    if day is None:
        return [] if isinstance(published.get("unknown"), str) and published["unknown"].strip() else \
            [f"{label}: published has no date and no reason it is unknown"]
    faults = []
    if not isinstance(day, str) or not DATE_RE.fullmatch(day):
        faults.append(f"{label}: published.first_published is an ISO date")
    if published.get("precision") not in PRECISIONS:
        faults.append(f"{label}: published.precision is day, month or year")
    if not _https(published.get("source")):
        faults.append(f"{label}: published.source is an https address that shows the date")
    return faults


def manifest_faults(doc: Any, stem: str | None = None) -> list[str]:
    """Why ``doc`` is not a weight-set manifest, in plain lines; none when it is. ``stem`` is its file's name without
    ``.json``, which the set's name must equal. A manifest without a hash, a size, a licence or an address is refused."""
    if not isinstance(doc, dict):
        return ["the manifest is not an object"]
    label = str(doc.get("name") or stem or "?")[:63]
    faults = []
    if set(doc) != FIELDS:
        odd = sorted(set(doc) ^ FIELDS)
        faults.append(f"{label}: its fields are not exactly {sorted(FIELDS)} (differs in {odd})")
    name = doc.get("name")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        faults.append(f"{label}: name is 1-63 of [a-z0-9_.-]")
    elif stem is not None and name != stem:
        faults.append(f"{label}: the file is {stem}.json, so name is {stem}")
    for field in ("publisher", "licence"):
        if not isinstance(doc.get(field), str) or not doc[field].strip():
            faults.append(f"{label}: {field} is missing")
    if isinstance(doc.get("licence"), str) and REFUSED_LICENCE.search(doc["licence"]):
        faults.append(f"{label}: licence {doc['licence'][:80]!r} is non-commercial, research-only or AGPL")
    if not _https(doc.get("licence_url")):
        faults.append(f"{label}: licence_url is an https address")
    faults += published_faults(doc.get("published"), label)
    ops = doc.get("operations")
    if not isinstance(ops, list) or not ops or not all(isinstance(o, str) and OP_RE.fullmatch(o) for o in ops) \
            or len(set(ops)) != len(ops):
        faults.append(f"{label}: operations is a list of one or more distinct operation names")
    files = doc.get("files")
    if not isinstance(files, list) or not files:
        return [*faults, f"{label}: files is missing"]
    seen: set[str] = set()
    total = 0
    for k, item in enumerate(files):
        where = f"{label}: files[{k}]"
        if not isinstance(item, dict) or set(item) != FILE_FIELDS:
            faults.append(f"{where} is not exactly {{path, url, sha256, bytes}}")
            continue
        if not safe_path(item["path"]):
            faults.append(f"{where} has no safe relative path")
        elif item["path"] in seen:
            faults.append(f"{where} repeats the path {item['path']}")
        seen.add(str(item["path"]))
        if not _https(item["url"]):
            faults.append(f"{where} has no https address")
        if not isinstance(item["sha256"], str) or not SHA_RE.fullmatch(item["sha256"]):
            faults.append(f"{where} has no sha256 (64 lower-case hex digits)")
        if not _whole(item["bytes"]):
            faults.append(f"{where} has no size in bytes")
        else:
            total += item["bytes"]
    if not _whole(doc.get("total_bytes")):
        faults.append(f"{label}: total_bytes is missing")
    elif not any("size in bytes" in f for f in faults) and doc["total_bytes"] != total:
        faults.append(f"{label}: total_bytes is {doc['total_bytes']}, and its files add up to {total}")
    return faults


def _read(folder: Path) -> tuple[dict[str, dict], list[str]]:
    sets: dict[str, dict] = {}
    faults: list[str] = []
    for path in sorted(Path(folder).glob("*.json")) if Path(folder).is_dir() else ():
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError) as error:
            faults.append(f"{path.name}: unreadable ({type(error).__name__})")
            continue
        found = manifest_faults(doc, path.stem)
        faults += found
        if not found:
            sets[doc["name"]] = doc
    return sets, faults


def folder_faults(folder: Path = MANIFESTS) -> list[str]:
    """Every fault of every manifest in ``folder`` (the bake's preflight refuses on any)."""
    return _read(folder)[1]


def load(folder: Path = MANIFESTS) -> dict[str, dict]:
    """``{name: manifest}`` of ``folder``; a faulty manifest raises ``ValueError`` (no engine starts on one)."""
    sets, faults = _read(folder)
    if faults:
        raise ValueError("weight manifests: " + "; ".join(faults)[:1000])
    return sets


def uses_mirrored_weights(op: str, params: Mapping[str, Any]) -> bool:
    """Only the hosted conversion method needs extra weights. A WAV-only call keeps its baked converter."""
    return op != "audio.voice_convert" or params.get("method") == "chatterbox"


def by_operation(sets: Mapping[str, Mapping[str, Any]]) -> dict[str, tuple[str, ...]]:
    """``{operation: the names of the sets it needs}``, from each manifest's ``operations``."""
    out: dict[str, list[str]] = {}
    for name in sorted(sets):
        for op in sets[name]["operations"]:
            out.setdefault(op, []).append(name)
    return {op: tuple(names) for op, names in out.items()}


def blob(sha256: str) -> str:
    return PREFIX + sha256


class NotMirrored(Exception):
    """An operation's weight set is not whole in the engine's store. ``name`` is the set."""

    def __init__(self, op: str, name: str, missing: int, of: int) -> None:
        super().__init__(f"{op}: WEIGHTS_NOT_MIRRORED:{name} ({missing} of {of} files are not in the engine's weights "
                         "store; the remote build mirrors a set once, images/mirror_weights.py)")
        self.op, self.name = op, name


class WeightStore:
    """The engine's weights store: ``store`` is the keyed store the engine already has (``world.WorldStore``:
    ``held(name) -> bytes | None`` and ``link(name, ttl_s)``), read under ``weights/sha256/``. A file is held or not
    for good (its name is its hash), so a set found whole is never asked about again."""

    def __init__(self, store: Any, sets: Mapping[str, Mapping[str, Any]] | None = None, *,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.store, self.clock = store, clock
        self.sets = dict(load() if sets is None else sets)
        self.needs = by_operation(self.sets)
        self._whole: set[str] = set()
        self._short: dict[str, tuple[float, list[str]]] = {}

    def sets_of(self, op: Any) -> tuple[str, ...]:
        return self.needs.get(op, ()) if isinstance(op, str) else ()

    def pull_bytes(self, op: Any) -> int:
        """The bytes the first call of ``op`` on a fresh machine pulls before it runs."""
        return sum(self.sets[name]["total_bytes"] for name in self.sets_of(op))

    def missing(self, name: str) -> list[str]:
        """The paths of set ``name`` the store does not hold at their manifest size."""
        if name in self._whole:
            return []
        seen = self._short.get(name)
        if seen is not None and self.clock() - seen[0] < MISSING_TTL_S:
            return list(seen[1])
        short = [f["path"] for f in self.sets[name]["files"] if self.store.held(blob(f["sha256"])) != f["bytes"]]
        if short:
            self._short[name] = (self.clock(), short)
        else:
            self._whole.add(name)
            self._short.pop(name, None)
        return short

    def require(self, op: Any) -> None:
        """Raise ``NotMirrored`` when a set ``op`` needs is not whole in the store: before any machine starts."""
        for name in self.sets_of(op):
            short = self.missing(name)
            if short:
                raise NotMirrored(op, name, len(short), len(self.sets[name]["files"]))

    def links(self, op: Any, ttl_s: int) -> list[dict[str, Any]]:
        """What the worker's call carries for ``op``: ``{set, path, sha256, bytes, url}`` for each file of each set
        it needs, the link signed to read for ``ttl_s``."""
        self.require(op)
        return [{"set": name, "path": f["path"], "sha256": f["sha256"], "bytes": f["bytes"],
                 "url": self.store.link(blob(f["sha256"]), int(ttl_s))}
                for name in self.sets_of(op) for f in self.sets[name]["files"]]

    def facts(self, op: Any) -> dict[str, Any] | None:
        """What a listing and a quote say of ``op``'s weights, or None when it needs none: its sets with licence and
        size, whether they are mirrored here, and the bytes a first call on a fresh machine also pulls."""
        names = self.sets_of(op)
        if not names:
            return None
        total = self.pull_bytes(op)
        return {"sets": [{"name": n, "licence": self.sets[n]["licence"], "bytes": self.sets[n]["total_bytes"]} for n in names],
                "mirrored": all(not self.missing(n) for n in names), "first_call_pull_bytes": total,
                "note": f"the first call on a fresh machine also pulls {total} bytes of weights "
                        f"({total / 1e9:.2f} GB) before it runs; later calls on that machine read them from its disk"}
