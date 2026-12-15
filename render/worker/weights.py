"""A worker machine's weights, pulled the first time a call needs them and kept on its disk while it lives.

No large weight is in the image. A set is one manifest (``images/weights/<name>.json``); the engine mirrors its files
once and each call of an operation that needs the set carries a signed read link for every file
(``WorkerCall.weights``: ``{set, path, sha256, bytes, url}``). The driver, which holds the links, calls ``prepare``
before the operation starts; the operation, which holds none, reaches its folder through its own small function::

    def _weights_dir(name): from . import weights; return weights.ensure(name)

``ensure(name)`` returns the folder holding the set's files, each checked by hash, or raises ``WeightsUnavailable``;
the operation answers that with the plain refusal ``WEIGHTS_NOT_MIRRORED:<name>``.

The cache is one folder, the setting ``RENDER_WEIGHTS_DIR`` (default ``/work/weights``, the worker's scratch disk):
``<set>/<path>`` for the files, ``<set>/.verified.json`` for what was checked (hash, size and modification time, so a
warm call does not hash gigabytes again), ``<set>/.used`` touched at each use, ``.locks/<set>.lock``. A pull holds the
set's lock, writes each file under another name, checks its size and hash and renames it into place, so two calls
asking at once pull once and neither reads a half file. ``RENDER_WEIGHTS_BUDGET_BYTES`` (default 64 GiB) is the disk
budget: before a pull, the sets used longest ago are dropped until the new one fits; a set a running call holds
(``prepare`` keeps a shared lock until ``release``) is never dropped.

Only the standard library is imported.

Public API: ``WeightsUnavailable``; ``cache_root()``; ``ensure(name, files=None, *, root=None, budget=None,
fetch=None)``; ``prepare(entries, ...) -> Held`` (``.dirs``, ``.pulled_bytes``, ``.let_go()``); ``env(root)``.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterator, Mapping, Sequence

try:
    import fcntl
except ImportError:   # a native Windows host: one process a machine, so no lock is taken
    fcntl = None  # type: ignore[assignment]

DIR_ENV, BUDGET_ENV = "RENDER_WEIGHTS_DIR", "RENDER_WEIGHTS_BUDGET_BYTES"
DEFAULT_DIR = "/work/weights"
DEFAULT_BUDGET = 64 * 2**30
VERIFIED, USED, LOCKS = ".verified.json", ".used", ".locks"
CHUNK = 4 * 2**20
FETCH_TRIES, FETCH_TIMEOUT_S = 3, 120.0
#: The manifests, where this checkout carries them beside the worker (a machine may not: the call's list stands).
MANIFESTS = Path(__file__).resolve().parent.parent / "images" / "weights"

Fetch = Callable[[str, Path], None]


class WeightsUnavailable(Exception):
    """The set is not on this machine and cannot be put there (no link, a wrong hash, no room)."""


def cache_root(root: Any = None) -> Path:
    return Path(root or os.environ.get(DIR_ENV) or DEFAULT_DIR)


def env(root: Any = None) -> dict[str, str]:
    """What the operation's environment carries so its ``ensure`` reads the same cache."""
    return {DIR_ENV: str(cache_root(root))}


def _budget(budget: int | None) -> int:
    if budget is not None:
        return int(budget)
    try:
        return int(os.environ.get(BUDGET_ENV) or DEFAULT_BUDGET)
    except ValueError:
        return DEFAULT_BUDGET


def _safe(path: Any) -> bool:
    if not isinstance(path, str) or not path or "\\" in path or path.startswith("/"):
        return False
    parts = PurePosixPath(path).parts
    return "/".join(parts) == path and all(p not in (".", "..") and not p.startswith(".") for p in parts)


def _name_ok(name: Any) -> bool:
    return isinstance(name, str) and bool(name) and _safe(name) and "/" not in name


@contextlib.contextmanager
def _lock(root: Path, name: str, *, shared: bool = False, wait: bool = True) -> Iterator[bool]:
    """The set's lock, across processes. Yields whether it was taken (``wait=False`` may not take it)."""
    if fcntl is None:
        yield True
        return
    (root / LOCKS).mkdir(parents=True, exist_ok=True)
    handle = open(root / LOCKS / f"{name}.lock", "a+")
    try:
        try:
            fcntl.flock(handle, (fcntl.LOCK_SH if shared else fcntl.LOCK_EX) | (0 if wait else fcntl.LOCK_NB))
        except OSError:
            yield False
            return
        yield True
    finally:
        handle.close()   # closing drops the lock


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as source:
        for block in iter(lambda: source.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch_link(url: str, target: Path) -> None:
    """One file from its signed link to ``target``, streamed (never held whole), a few tries."""
    context = None
    try:
        from render import protocol
        context = protocol.tls_roots()
    except Exception:  # noqa: BLE001 - the machine's own roots serve
        context = None
    last: BaseException | None = None
    for attempt in range(FETCH_TRIES):
        try:
            with urllib.request.urlopen(url, timeout=FETCH_TIMEOUT_S, context=context) as response, \
                    open(target, "wb") as out:
                shutil.copyfileobj(response, out, CHUNK)
            return
        except (urllib.error.URLError, OSError, TimeoutError) as error:
            last = error
            time.sleep(min(2 ** attempt, 8))
    raise WeightsUnavailable(f"could not read a weight file from the engine's store: {type(last).__name__}")


def _marker(folder: Path) -> dict[str, dict[str, Any]]:
    try:
        doc = json.loads((folder / VERIFIED).read_text())
        return doc if isinstance(doc, dict) else {}
    except (OSError, ValueError):
        return {}


def _stands(folder: Path, path: str, row: Any, sha256: str | None = None, size: int | None = None) -> bool:
    """The file is the one checked before: same size and modification time as its marker row (and the hash asked)."""
    if not isinstance(row, dict):
        return False
    try:
        stat = (folder / path).stat()
    except OSError:
        return False
    return (stat.st_size == row.get("bytes") and stat.st_mtime_ns == row.get("mtime_ns")
            and (sha256 is None or row.get("sha256") == sha256) and (size is None or stat.st_size == size))


def _manifest_hashes(name: str) -> dict[str, str] | None:
    try:
        doc = json.loads((MANIFESTS / f"{name}.json").read_text())
        return {f["path"]: f["sha256"] for f in doc["files"]}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _touch(folder: Path) -> None:
    with contextlib.suppress(OSError):   # the operation's own user may not write here: the driver touched it
        (folder / USED).touch()


def _size(folder: Path) -> int:
    total = 0
    for base, _dirs, files in os.walk(folder):
        for item in files:
            with contextlib.suppress(OSError):
                total += os.lstat(os.path.join(base, item)).st_size
    return total


def _used_at(folder: Path) -> float:
    try:
        return (folder / USED).stat().st_mtime
    except OSError:
        return 0.0


def make_room(root: Path, name: str, need: int, budget: int) -> list[str]:
    """Drop the sets used longest ago until ``need`` more bytes fit the budget; the names dropped. Set ``name`` and
    a set another call holds are kept. Raises when the room cannot be made."""
    if need > budget:
        raise WeightsUnavailable(f"weight set {name} needs {need} bytes, over this machine's budget of {budget}")
    others = sorted((p for p in root.iterdir() if p.is_dir() and p.name not in (LOCKS, name)), key=_used_at) \
        if root.is_dir() else []
    sizes = {p.name: _size(p) for p in others}
    mine = _size(root / name) if (root / name).is_dir() else 0
    held = sum(sizes.values()) + mine
    dropped: list[str] = []
    for folder in others:
        if held - mine + need <= budget:
            break
        with _lock(root, folder.name, wait=False) as taken:
            if not taken:
                continue
            shutil.rmtree(folder, ignore_errors=True)
        held -= sizes[folder.name]
        dropped.append(folder.name)
    if held - mine + need > budget:
        raise WeightsUnavailable(f"no room for weight set {name}: {need} bytes asked, budget {budget}, and the sets "
                                 "that remain are in use")
    return dropped


def _checked(name: str, files: Any) -> list[dict[str, Any]]:
    rows = [dict(f) for f in files] if isinstance(files, (list, tuple)) else []
    if not rows or not all(_safe(f.get("path")) and isinstance(f.get("sha256"), str) and len(f["sha256"]) == 64
                           and type(f.get("bytes")) is int and f["bytes"] > 0 for f in rows):
        raise WeightsUnavailable(f"weight set {name}: the call's file list is not {{path, sha256, bytes, url}} rows")
    listed = _manifest_hashes(name)
    if listed is not None and {f["path"]: f["sha256"] for f in rows} != listed:
        raise WeightsUnavailable(f"weight set {name}: the call's files are not the manifest's")
    return rows


def ensure(name: str, files: Sequence[Mapping[str, Any]] | None = None, *, root: Any = None,
           budget: int | None = None, fetch: Fetch | None = None, pulled: list[int] | None = None) -> Path:
    """The folder holding set ``name``'s files, each checked by hash. With ``files`` (the call's rows, each with its
    link) whatever is absent or wrong is pulled; without, the set must already be whole here."""
    if not _name_ok(name):
        raise WeightsUnavailable(f"{name!r} is not a weight set's name")
    base = cache_root(root)
    folder = base / name
    if files is None:
        marker = _marker(folder)
        listed = _manifest_hashes(name)
        if not marker or not all(_stands(folder, path, row) for path, row in marker.items()) \
                or (listed is not None and {p: r.get("sha256") for p, r in marker.items()} != listed):
            raise WeightsUnavailable(f"weight set {name} is not on this machine")
        _touch(folder)
        return folder
    rows = _checked(name, files)
    fetch = fetch or fetch_link
    with _lock(base, name):
        marker = _marker(folder)
        todo = []
        for row in rows:
            target = folder / row["path"]
            if _stands(folder, row["path"], marker.get(row["path"]), row["sha256"], row["bytes"]):
                continue
            if target.is_file() and target.stat().st_size == row["bytes"] and _sha256(target) == row["sha256"]:
                marker[row["path"]] = {"sha256": row["sha256"], "bytes": row["bytes"], "mtime_ns": target.stat().st_mtime_ns}
                continue
            with contextlib.suppress(OSError):
                target.unlink()
            marker.pop(row["path"], None)
            todo.append(row)
        if todo:
            make_room(base, name, sum(r["bytes"] for r in rows), _budget(budget))
        for row in todo:
            if not row.get("url"):
                raise WeightsUnavailable(f"weight set {name}: {row['path']} is not here and the call carries no link")
            target = folder / row["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            partial = target.with_name(f".{target.name}.{os.getpid()}.part")
            try:
                fetch(row["url"], partial)
                size = partial.stat().st_size
                if size != row["bytes"] or _sha256(partial) != row["sha256"]:
                    raise WeightsUnavailable(f"weight set {name}: {row['path']} arrived with the wrong size or hash")
                os.chmod(partial, 0o644)
                partial.replace(target)
            finally:
                with contextlib.suppress(OSError):
                    partial.unlink()
            if pulled is not None:
                pulled.append(row["bytes"])
            marker[row["path"]] = {"sha256": row["sha256"], "bytes": row["bytes"], "mtime_ns": target.stat().st_mtime_ns}
        kept = {row["path"]: marker[row["path"]] for row in rows}
        if todo or kept != _marker(folder):
            folder.mkdir(parents=True, exist_ok=True)
            partial = folder / f"{VERIFIED}.{os.getpid()}.part"
            partial.write_text(json.dumps(kept, sort_keys=True))
            os.chmod(partial, 0o644)
            partial.replace(folder / VERIFIED)
        _touch(folder)
    return folder


class Held:
    """The sets one call holds: ``dirs`` ``{set: folder}``, ``pulled_bytes``, and a shared lock on each until
    ``release`` so no other call's pull drops them while the operation reads."""

    def __init__(self) -> None:
        self.dirs: dict[str, Path] = {}
        self.pulled_bytes = 0
        self._stack = contextlib.ExitStack()

    def let_go(self) -> None:
        self._stack.close()


def prepare(entries: Sequence[Mapping[str, Any]], *, root: Any = None, budget: int | None = None,
            fetch: Fetch | None = None) -> Held:
    """The driver's step before an operation that needs weights: ``entries`` are the call's rows
    ``{set, path, sha256, bytes, url}``. Each set is made whole and held."""
    by_set: dict[str, list[Mapping[str, Any]]] = {}
    for entry in entries:
        by_set.setdefault(str(entry.get("set")), []).append(entry)
    held, base = Held(), cache_root(root)
    try:
        for name, rows in by_set.items():
            pulled: list[int] = []
            held.dirs[name] = ensure(name, rows, root=base, budget=budget, fetch=fetch, pulled=pulled)
            held.pulled_bytes += sum(pulled)
            held._stack.enter_context(_lock(base, name, shared=True))
    except BaseException:
        held.let_go()
        raise
    return held
