"""Where the driver reads and writes pipeline records: a folder for tests, or an engine world. Driver side only.

Both stores share one contract (``Store``): ``read(path)`` answers the bytes or None, ``file_ref(path)`` the
``{path, sha256, bytes}`` of a file without reading it (None when absent), ``version()`` the integer head
and ``write(changes, if_version)`` lands a set of writes (bytes) and deletes (None) as one new version. With
``if_version`` the write is guarded on the paths it names, as a world's ``if_version`` is: it is refused with
``Conflict`` when one of them changed since that version (someone else wrote it: re-plan), and with ``LostRace`` when
no named path changed but the write could not land (send it again).
"""
from __future__ import annotations

import base64
import json
import threading
import urllib.request
from collections.abc import Callable, Mapping
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

from .canon import sha256_bytes, sha256_file
from .records import INLINE_MAX_BYTES

#: The answer of an engine verb: its document, or a refusal carried as ``{"error": {code, message, ...}}``.
Call = Callable[[str, Mapping[str, Any]], Mapping[str, Any]]


class Conflict(Exception):
    """A guarded write named paths that changed since its ``if_version``: re-plan before writing again."""

    def __init__(self, paths: list[str]) -> None:
        super().__init__(f"changed since the version read: {', '.join(paths)}")
        self.paths = paths


class LostRace(Exception):
    """A guarded write lost a race that touched none of its paths: sending it again can succeed."""


class Store(Protocol):
    """What the driver needs of a place that holds ``pipeline/`` records."""

    def read(self, path: str) -> bytes | None: ...

    def file_ref(self, path: str) -> dict[str, Any] | None: ...

    def write(self, changes: dict[str, bytes | None], if_version: int | None) -> int: ...

    def version(self) -> int: ...


def _safe(path: str) -> str:
    """``path`` when it is a relative path with no ``..`` segment, so a record path can never leave its store."""
    parts = PurePosixPath(path).parts
    if not parts or path.startswith("/") or ".." in parts:
        raise ValueError(f"not a store path: {path!r}")
    return path


class DirStore:
    """A folder as a store, for tests and local runs. Its version and the version each path last changed at live in
    ``.dirstore.json`` at the root, so a second ``DirStore`` on the same folder sees the same history."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _state(self) -> dict[str, Any]:
        meta = self.root / ".dirstore.json"
        return json.loads(meta.read_text()) if meta.exists() else {"version": 0, "touched": {}}

    def version(self) -> int:
        with self._lock:
            return int(self._state()["version"])

    def read(self, path: str) -> bytes | None:
        file = self.root / _safe(path)
        return file.read_bytes() if file.is_file() else None

    def file_ref(self, path: str) -> dict[str, Any] | None:
        file = self.root / _safe(path)
        return {"path": path, "sha256": sha256_file(file), "bytes": file.stat().st_size} if file.is_file() else None

    def write(self, changes: dict[str, bytes | None], if_version: int | None) -> int:
        with self._lock:
            state = self._state()
            if if_version is not None:
                if if_version > state["version"]:
                    raise LostRace(f"version {if_version} is above the head {state['version']}")
                moved = sorted(p for p in changes if state["touched"].get(p, 0) > if_version)
                if moved:
                    raise Conflict(moved)
            state["version"] += 1
            for path, data in changes.items():
                file = self.root / _safe(path)
                if data is None:
                    file.unlink(missing_ok=True)
                else:
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_bytes(data)
                state["touched"][path] = state["version"]
            (self.root / ".dirstore.json").write_text(json.dumps(state, sort_keys=True))
            return int(state["version"])


def _fetch(url: str) -> bytes:
    """The bytes behind a world read link."""
    with urllib.request.urlopen(url, timeout=60) as answer:  # noqa: S310 - a link the engine signed
        return answer.read()


def _refusal(doc: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """The refusal a verb answered, or None for an answer."""
    error = doc.get("error")
    return error if isinstance(error, Mapping) else None


class WorldStore:
    """An engine world as a store, through an injected ``call(verb_name, body)`` (the HTTP client or an MCP
    session), so this module imports no engine code. Records are small: each write goes inline."""

    def __init__(self, call: Call, world_id: str, *, actor: str = "studio-driver",
                 fetch: Callable[[str], bytes] = _fetch) -> None:
        self.call, self.world_id, self.actor, self.fetch = call, world_id, actor, fetch

    def version(self) -> int:
        doc = self.call("world_files", {"world_id": self.world_id, "version": "head", "prefix": "pipeline/"})
        if _refusal(doc):
            raise RuntimeError(f"world_files refused: {_refusal(doc)}")
        return int(doc["version"])

    def _file(self, path: str) -> Mapping[str, Any] | None:
        """The world's ``{path, sha256, bytes, url}`` answer for one head file, or None when the head lacks it."""
        doc = self.call("world_files", {"world_id": self.world_id, "version": "head", "path": _safe(path)})
        refused = _refusal(doc)
        if refused is not None:
            if refused.get("code") == "WORLD_PATH_MISSING":
                return None
            raise RuntimeError(f"world_files refused: {refused}")
        return doc

    def file_ref(self, path: str) -> dict[str, Any] | None:
        doc = self._file(path)
        if doc is None:
            return None
        return {"path": path, "sha256": doc["sha256"], **({"bytes": doc["bytes"]} if "bytes" in doc else {})}

    def read(self, path: str) -> bytes | None:
        doc = self._file(path)
        if doc is None:
            return None
        data = self.fetch(doc["url"])
        if sha256_bytes(data) != doc["sha256"]:
            raise RuntimeError(f"{path}: the bytes read are not the world's sha256")
        return data

    def write(self, changes: dict[str, bytes | None], if_version: int | None) -> int:
        rows = []
        for path, data in sorted((p, d) for p, d in changes.items() if d is not None):
            if len(data) > INLINE_MAX_BYTES:
                raise ValueError(f"{path} is over the world's inline limit; name it by link instead")
            rows.append({"path": _safe(path), "content_base64": base64.b64encode(data).decode()})
        body: dict[str, Any] = {"world_id": self.world_id, "actor": self.actor, "write": rows}
        deletes = sorted(_safe(p) for p, d in changes.items() if d is None)
        if deletes:
            body["delete"] = deletes
        if if_version is not None:
            body["if_version"] = if_version
        doc = self.call("world_change", body)
        refused = _refusal(doc)
        if refused is None:
            return int(doc["version"])
        if refused.get("code") == "WORLD_MOVED":
            if refused.get("paths"):
                raise Conflict(list(refused["paths"]))
            raise LostRace(str(refused.get("message") or "the world moved"))
        raise RuntimeError(f"world_change refused: {refused}")
