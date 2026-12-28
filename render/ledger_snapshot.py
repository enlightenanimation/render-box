"""Incremental ledger snapshot and WAL tail loader for ``receipts.jsonl`` (and segmented ``LedgerFiles``).

Matches the exact JSONL row format and folding semantics of ``LedgerFiles`` / ``Ledger`` in ``dispatcher.py`` while
staying completely stdlib-only and cloud-free (no circular import with ``dispatcher.py``):

- Each line is a UTF-8 JSON object carrying ``"kind"`` and the id field named by ``kinds[kind]``.
- Folding keeps ``folded[kind][key] = {**held, **row}`` (later row fields win; dict insertion order preserved).
- Rows whose ``kind`` is not in ``kinds``, whose id field is missing or not a ``str``, or whose JSON is malformed
  (e.g. a torn row after a crash) are skipped during folding.
- Snapshot boundaries only ever advance through complete ``\\n``-terminated lines, so an in-progress trailing write is
  never baked into the snapshot cursor.

On disk in the ledger directory:

- ``snapshot.v1.json.gz``: gzip-compressed JSON envelope containing the snapshot metadata header and ``folded``.
- ``snapshot.v1.json.gz.sha256``: JSON sidecar storing ``snapshot_sha256``, ``snapshot_bytes``, exact
  ``byte_offset``, ``line_count``, ``last_line_bytes``, ``last_line_sha256``, O(1) prefix probes, ``layout``,
  ``generation``, ``kinds``, and ``shape_name``.

``write_snapshot()`` streams both files to temporary siblings, fsyncs them, and atomically replaces the snapshot and
sidecar (plus best-effort directory fsync). ``load_with_tail()`` is strictly read-only: it verifies the sidecar and
compressed snapshot SHA-256, metadata agreement, ``kinds``/``shape_name``/``layout``/``generation``, file sizes,
boundary last-line SHA-256 (ending in ``b"\\n"``), and O(1) prefix probes (full prefix when ``<= PROBE_WINDOW_BYTES``,
else head + 25%/50%/75% windows). On any mismatch, truncation, rotation, compaction, or corruption, it falls back
automatically to a full JSONL replay and reports ``source="full"`` with an explicit ``fallback_reason``.

Note: because scanning a 268+ MB prefix on restart defeats the fast-load goal, ``load_with_tail()`` validates the
snapshot file in full and the ledger prefix in O(1) via size, boundary last-line SHA-256, and spot probes rather than
re-hashing the entire prefix on disk.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import tempfile
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, BinaryIO

#: Snapshot envelope and sidecar schema identifier.
SNAPSHOT_SCHEMA = "ledger.snapshot.v1"
SNAPSHOT_FILENAME = "snapshot.v1.json.gz"
SIDECAR_FILENAME = "snapshot.v1.json.gz.sha256"

#: Matches ``dispatcher.ENGINE_KINDS`` (kept local to avoid circular imports).
ENGINE_KINDS: dict[str, str] = {
    "render_call": "call_id",
    "worker": "name",
    "batch_job": "job_id",
    "render_session": "session_id",
}

#: Matches ``dispatcher.SEGMENT_RE`` / ``dispatcher.DONE_RE`` for segmented ``LedgerFiles`` directories.
_SEGMENT_RE = re.compile(r"^g(\d{6})-(\d{6})\.jsonl$")
_DONE_RE = re.compile(r"^g(\d{6})\.done$")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

#: Fast compression keeps snapshot writes cheap while shrinking JSONL drastically.
DEFAULT_COMPRESS_LEVEL = 1
#: Window size for O(1) prefix spot probes (exact full prefix check when ``byte_offset <= PROBE_WINDOW_BYTES``).
PROBE_WINDOW_BYTES = 4096
#: SHA-256 of ``b""`` (used as ``last_line_sha256`` when ``line_count == 0``).
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()
#: Chunk size when hashing the compressed snapshot file without loading it whole into memory.
_HASH_CHUNK_BYTES = 1024 * 1024

#: Default ``should_snapshot()`` cadence policy thresholds.
DEFAULT_MIN_LEDGER_BYTES = 1 * 1024 * 1024
DEFAULT_MIN_TAIL_BYTES = 8 * 1024 * 1024
DEFAULT_MIN_TAIL_LINES = 10_000
DEFAULT_MAX_AGE_S = 300.0
DEFAULT_MIN_INTERVAL_S = 30.0
DEFAULT_MAX_TAIL_RATIO = 0.25


@dataclass(frozen=True)
class PrefixProbe:
    """One byte window inside a snapshotted ledger file used for O(1) boundary validation."""

    offset: int
    length: int
    sha256: str

    def to_dict(self) -> dict[str, Any]:
        return {"offset": self.offset, "length": self.length, "sha256": self.sha256}


@dataclass(frozen=True)
class FileCursor:
    """Exact prefix boundary for one ledger file."""

    name: str
    byte_offset: int
    line_count: int
    last_line_bytes: int
    last_line_sha256: str
    probes: tuple[PrefixProbe, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "byte_offset": self.byte_offset,
            "line_count": self.line_count,
            "last_line_bytes": self.last_line_bytes,
            "last_line_sha256": self.last_line_sha256,
            "probes": [p.to_dict() for p in self.probes],
        }


@dataclass(frozen=True)
class SnapshotMeta:
    """Validated metadata stored in the SHA-256 sidecar (and mirrored inside the gzip header)."""

    schema: str
    snapshot_file: str
    snapshot_sha256: str
    snapshot_bytes: int
    layout: str
    generation: int
    byte_offset: int
    line_count: int
    last_line_bytes: int
    last_line_sha256: str
    files: tuple[FileCursor, ...]
    kinds: dict[str, str]
    shape_name: str | None
    record_count: int
    skipped_bad_lines: int
    created_at: float

    def header_dict(self) -> dict[str, Any]:
        """The subset embedded inside ``snapshot.v1.json.gz`` (excludes hashes of the compressed bytes)."""
        return {
            "schema": self.schema,
            "layout": self.layout,
            "generation": self.generation,
            "byte_offset": self.byte_offset,
            "line_count": self.line_count,
            "last_line_bytes": self.last_line_bytes,
            "last_line_sha256": self.last_line_sha256,
            "files": [f.to_dict() for f in self.files],
            "kinds": dict(self.kinds),
            "shape_name": self.shape_name,
            "record_count": self.record_count,
            "skipped_bad_lines": self.skipped_bad_lines,
            "created_at": self.created_at,
        }

    def sidecar_dict(self) -> dict[str, Any]:
        return {
            **self.header_dict(),
            "snapshot_file": self.snapshot_file,
            "snapshot_sha256": self.snapshot_sha256,
            "snapshot_bytes": self.snapshot_bytes,
        }


@dataclass
class LoadResult:
    """Outcome of ``load_with_tail()``."""

    folded: dict[str, dict[str, dict[str, Any]]]
    source: str
    fallback_reason: str | None
    meta: SnapshotMeta | None
    cursor: tuple[FileCursor, ...] | None
    layout: str
    generation: int
    byte_offset: int
    line_count: int
    replayed_bytes: int
    replayed_lines: int
    skipped_bad_lines: int
    elapsed_s: float


class _HashingWriter:
    """File wrapper that computes SHA-256 and exact byte count while streaming compressed output."""

    def __init__(self, handle: BinaryIO) -> None:
        self._handle = handle
        self._digest = hashlib.sha256()
        self.bytes_written = 0

    def write(self, data: bytes | bytearray | memoryview) -> int:
        view = memoryview(data)
        self._digest.update(view)
        written = self._handle.write(view)
        self.bytes_written += len(view)
        return written

    def flush(self) -> None:
        self._handle.flush()

    def hexdigest(self) -> str:
        return self._digest.hexdigest()


class _Fallback(Exception):
    """Internal control flow signalling that the snapshot cannot be trusted and full replay is required."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_safe_rel_name(name: Any) -> bool:
    if not isinstance(name, str) or not name or name.startswith("/") or "\\" in name:
        return False
    parts = PurePosixPath(name).parts
    return bool(parts) and all(part not in ("", ".", "..") for part in parts)


def _resolve_shape_name(
    shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None,
    shape_name: str | None,
) -> str | None:
    if shape is None:
        if shape_name is not None:
            raise ValueError("shape_name cannot be set when shape is None")
        return None
    if shape_name is not None:
        if not isinstance(shape_name, str) or not shape_name:
            raise ValueError("shape_name must be a non-empty string")
        return shape_name
    module = getattr(shape, "__module__", "")
    qualname = getattr(shape, "__qualname__", type(shape).__name__)
    return f"{module}.{qualname}" if module else qualname


def _ledger_layout(
    directory: Path,
    files: Any = None,
    segment_bytes: int | None = None,
) -> tuple[str, int, list[Path]]:
    """Resolve ``(layout, generation, ordered_files)`` matching ``LedgerFiles`` without importing ``dispatcher``."""
    if files is not None:
        seg = getattr(files, "segment_bytes", None)
        if seg is None:
            receipts = Path(getattr(files, "path", directory / "receipts.jsonl"))
            return "single", 0, [receipts] if receipts.exists() else []
        generation = int(files.generation())
        return "segmented", generation, [Path(p) for p in files.files()]

    if segment_bytes is None:
        receipts = directory / "receipts.jsonl"
        return "single", 0, [receipts] if receipts.exists() else []

    segments_dir = directory / "ledger"
    done: set[int] = set()
    segments: list[tuple[int, int, Path]] = []
    if segments_dir.is_dir():
        for entry in segments_dir.iterdir():
            done_match = _DONE_RE.match(entry.name)
            if done_match:
                done.add(int(done_match.group(1)))
                continue
            seg_match = _SEGMENT_RE.match(entry.name)
            if seg_match:
                segments.append((int(seg_match.group(1)), int(seg_match.group(2)), entry))
    generation = max(done | {0})
    receipts = directory / "receipts.jsonl"
    old = [receipts] if generation == 0 and receipts.exists() else []
    ordered = old + [path for gen, _n, path in sorted(segments) if gen == generation]
    return "segmented", generation, ordered


def _flush_if_writer(files: Any) -> None:
    if files is not None and not getattr(files, "reader", False):
        flush = getattr(files, "flush", None)
        if callable(flush):
            flush()


def _build_probes(handle: BinaryIO, end_offset: int, last_line_bytes: int) -> tuple[PrefixProbe, ...]:
    """Build O(1) prefix probes within ``[0, end_offset]`` on an already-open binary handle."""
    if end_offset <= 0:
        return ()
    if end_offset <= PROBE_WINDOW_BYTES:
        handle.seek(0)
        data = handle.read(end_offset)
        if len(data) != end_offset:
            raise OSError("ledger file shortened while building snapshot probes")
        return (PrefixProbe(0, end_offset, hashlib.sha256(data).hexdigest()),)

    interior_end = max(PROBE_WINDOW_BYTES, end_offset - last_line_bytes)
    windows: list[tuple[int, int]] = [(0, PROBE_WINDOW_BYTES)]
    seen_offsets = {0}
    for frac_num in (1, 2, 3):
        candidate = (end_offset * frac_num) // 4
        if candidate < PROBE_WINDOW_BYTES or candidate >= interior_end:
            continue
        length = min(PROBE_WINDOW_BYTES, interior_end - candidate)
        if length <= 0 or candidate in seen_offsets:
            continue
        if windows and candidate < windows[-1][0] + windows[-1][1]:
            continue
        windows.append((candidate, length))
        seen_offsets.add(candidate)

    probes: list[PrefixProbe] = []
    for offset, length in windows:
        handle.seek(offset)
        data = handle.read(length)
        if len(data) != length:
            raise OSError("ledger file shortened while building snapshot probes")
        probes.append(PrefixProbe(offset, length, hashlib.sha256(data).hexdigest()))
    return tuple(probes)


def _fold_row(
    folded: dict[str, dict[str, dict[str, Any]]],
    kinds: Mapping[str, str],
    row: Any,
    shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None,
) -> None:
    if not isinstance(row, dict):
        return
    kind = row.get("kind")
    field = kinds.get(kind) if isinstance(kind, str) else None
    key = row.get(field) if field is not None else None
    if field is None or not isinstance(key, str):
        return
    held = folded[kind].get(key)
    doc = {**held, **row} if held is not None else dict(row)
    if shape is not None:
        thin = shape(kind, doc)
        doc = doc if thin is doc else dict(thin)
    folded[kind][key] = doc


def _replay_file(
    handle: BinaryIO,
    start_offset: int,
    base_name: str,
    folded: dict[str, dict[str, dict[str, Any]]],
    kinds: Mapping[str, str],
    shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None,
    *,
    visit: Callable[[dict[str, Any]], None] | None = None,
    include_unterminated: bool = False,
    prior_line_count: int = 0,
    prior_last_line_bytes: int = 0,
    prior_last_line_sha256: str = EMPTY_SHA256,
    prior_probes: tuple[PrefixProbe, ...] | None = None,
) -> tuple[FileCursor, int, int, int, bool]:
    """Stream one file from ``start_offset`` to EOF, returning cursor + stats.

    Only complete ``\\n``-terminated lines advance ``FileCursor``. When ``include_unterminated`` is True (for
    ``load_with_tail`` matching ``Ledger._pass``), a trailing line without ``\\n`` is still parsed and folded if it is
    valid JSON; ``folded_unterminated`` is then returned as True so callers know ``cursor`` does not include it.
    """
    handle.seek(start_offset)
    byte_offset = start_offset
    line_count = prior_line_count
    last_line = b""
    last_line_bytes = prior_last_line_bytes
    last_line_sha256 = prior_last_line_sha256
    replayed_bytes = 0
    replayed_lines = 0
    skipped_bad_lines = 0
    folded_unterminated = False

    for raw in handle:
        if not raw:
            continue
        terminated = raw.endswith(b"\n")
        if terminated:
            byte_offset += len(raw)
            line_count += 1
            last_line = raw
            replayed_bytes += len(raw)
            replayed_lines += 1
        elif not include_unterminated:
            continue

        try:
            row = json.loads(raw)
        except ValueError:
            skipped_bad_lines += 1
            continue

        if not isinstance(row, dict):
            continue
        if not terminated:
            folded_unterminated = True
        if visit is not None:
            visit(row)
        _fold_row(folded, kinds, row, shape)

    if last_line:
        last_line_bytes = len(last_line)
        last_line_sha256 = hashlib.sha256(last_line).hexdigest()
    probes = (
        prior_probes
        if replayed_bytes == 0 and prior_probes is not None
        else _build_probes(handle, byte_offset, last_line_bytes)
    )
    cursor = FileCursor(
        name=base_name,
        byte_offset=byte_offset,
        line_count=line_count,
        last_line_bytes=last_line_bytes,
        last_line_sha256=last_line_sha256,
        probes=probes,
    )
    return cursor, replayed_bytes, replayed_lines, skipped_bad_lines, folded_unterminated


def _parse_probe(raw: Any) -> PrefixProbe:
    if not isinstance(raw, dict):
        raise _Fallback("sidecar_corrupt")
    offset = raw.get("offset")
    length = raw.get("length")
    digest = raw.get("sha256")
    if not (_is_int(offset) and _is_int(length) and offset >= 0 and length > 0):
        raise _Fallback("sidecar_corrupt")
    if not isinstance(digest, str) or not _HEX64_RE.match(digest):
        raise _Fallback("sidecar_corrupt")
    return PrefixProbe(offset=offset, length=length, sha256=digest)


def _parse_cursor(raw: Any) -> FileCursor:
    if not isinstance(raw, dict):
        raise _Fallback("sidecar_corrupt")
    name = raw.get("name")
    byte_offset = raw.get("byte_offset")
    line_count = raw.get("line_count")
    last_line_bytes = raw.get("last_line_bytes")
    last_line_sha256 = raw.get("last_line_sha256")
    probes_raw = raw.get("probes", [])
    if not _is_safe_rel_name(name):
        raise _Fallback("sidecar_corrupt")
    if not (
        _is_int(byte_offset)
        and _is_int(line_count)
        and _is_int(last_line_bytes)
        and byte_offset >= 0
        and line_count >= 0
        and last_line_bytes >= 0
        and last_line_bytes <= byte_offset
    ):
        raise _Fallback("sidecar_corrupt")
    if line_count == 0 and (byte_offset != 0 or last_line_bytes != 0):
        raise _Fallback("sidecar_corrupt")
    if line_count > 0 and (byte_offset == 0 or last_line_bytes == 0):
        raise _Fallback("sidecar_corrupt")
    if not isinstance(last_line_sha256, str) or not _HEX64_RE.match(last_line_sha256):
        raise _Fallback("sidecar_corrupt")
    if line_count == 0 and last_line_sha256 != EMPTY_SHA256:
        raise _Fallback("sidecar_corrupt")
    if not isinstance(probes_raw, list):
        raise _Fallback("sidecar_corrupt")
    probes = tuple(_parse_probe(item) for item in probes_raw)
    for probe in probes:
        if probe.offset + probe.length > byte_offset:
            raise _Fallback("sidecar_corrupt")
    if byte_offset > 0 and not probes:
        raise _Fallback("sidecar_corrupt")
    return FileCursor(
        name=name,
        byte_offset=byte_offset,
        line_count=line_count,
        last_line_bytes=last_line_bytes,
        last_line_sha256=last_line_sha256,
        probes=probes,
    )


def _parse_header_fields(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise _Fallback("sidecar_corrupt")
    if raw.get("schema") != SNAPSHOT_SCHEMA:
        raise _Fallback("sidecar_corrupt")
    layout = raw.get("layout")
    generation = raw.get("generation")
    byte_offset = raw.get("byte_offset")
    line_count = raw.get("line_count")
    last_line_bytes = raw.get("last_line_bytes")
    last_line_sha256 = raw.get("last_line_sha256")
    files_raw = raw.get("files")
    kinds_raw = raw.get("kinds")
    shape_name = raw.get("shape_name")
    record_count = raw.get("record_count")
    skipped_bad_lines = raw.get("skipped_bad_lines")
    created_at = raw.get("created_at")

    if layout not in ("single", "segmented"):
        raise _Fallback("sidecar_corrupt")
    if not (_is_int(generation) and generation >= 0):
        raise _Fallback("sidecar_corrupt")
    if not (
        _is_int(byte_offset)
        and _is_int(line_count)
        and _is_int(last_line_bytes)
        and byte_offset >= 0
        and line_count >= 0
        and last_line_bytes >= 0
    ):
        raise _Fallback("sidecar_corrupt")
    if not isinstance(last_line_sha256, str) or not _HEX64_RE.match(last_line_sha256):
        raise _Fallback("sidecar_corrupt")
    if not isinstance(files_raw, list):
        raise _Fallback("sidecar_corrupt")
    cursors = tuple(_parse_cursor(item) for item in files_raw)
    if sum(c.byte_offset for c in cursors) != byte_offset or sum(c.line_count for c in cursors) != line_count:
        raise _Fallback("sidecar_corrupt")
    if cursors:
        if cursors[-1].last_line_bytes != last_line_bytes or cursors[-1].last_line_sha256 != last_line_sha256:
            raise _Fallback("sidecar_corrupt")
    elif byte_offset != 0 or line_count != 0 or last_line_bytes != 0 or last_line_sha256 != EMPTY_SHA256:
        raise _Fallback("sidecar_corrupt")
    if len({c.name for c in cursors}) != len(cursors):
        raise _Fallback("sidecar_corrupt")
    if not isinstance(kinds_raw, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in kinds_raw.items()
    ):
        raise _Fallback("sidecar_corrupt")
    if shape_name is not None and not isinstance(shape_name, str):
        raise _Fallback("sidecar_corrupt")
    if not (_is_int(record_count) and record_count >= 0):
        raise _Fallback("sidecar_corrupt")
    if not (_is_int(skipped_bad_lines) and skipped_bad_lines >= 0):
        raise _Fallback("sidecar_corrupt")
    if not _is_number(created_at):
        raise _Fallback("sidecar_corrupt")
    return {
        "schema": SNAPSHOT_SCHEMA,
        "layout": layout,
        "generation": generation,
        "byte_offset": byte_offset,
        "line_count": line_count,
        "last_line_bytes": last_line_bytes,
        "last_line_sha256": last_line_sha256,
        "files": cursors,
        "kinds": dict(kinds_raw),
        "shape_name": shape_name,
        "record_count": record_count,
        "skipped_bad_lines": skipped_bad_lines,
        "created_at": float(created_at),
    }


def _parse_sidecar(raw: Any, expected_snapshot_name: str) -> SnapshotMeta:
    fields = _parse_header_fields(raw)
    snapshot_file = raw.get("snapshot_file")
    snapshot_sha256 = raw.get("snapshot_sha256")
    snapshot_bytes = raw.get("snapshot_bytes")
    if not _is_safe_rel_name(snapshot_file) or snapshot_file != expected_snapshot_name:
        raise _Fallback("sidecar_corrupt")
    if not isinstance(snapshot_sha256, str) or not _HEX64_RE.match(snapshot_sha256):
        raise _Fallback("sidecar_corrupt")
    if not (_is_int(snapshot_bytes) and snapshot_bytes > 0):
        raise _Fallback("sidecar_corrupt")
    return SnapshotMeta(
        snapshot_file=snapshot_file,
        snapshot_sha256=snapshot_sha256,
        snapshot_bytes=snapshot_bytes,
        **fields,
    )


def read_sidecar(
    directory: str | Path,
    *,
    sidecar_name: str = SIDECAR_FILENAME,
    snapshot_name: str = SNAPSHOT_FILENAME,
) -> SnapshotMeta | None:
    """Read and validate the snapshot sidecar without reading the snapshot payload; returns None if missing/invalid."""
    sidecar_path = Path(directory) / sidecar_name
    if not sidecar_path.is_file():
        return None
    try:
        raw = json.loads(sidecar_path.read_text(encoding="utf-8"))
        return _parse_sidecar(raw, snapshot_name)
    except (OSError, ValueError, _Fallback):
        return None


def should_snapshot(
    meta: SnapshotMeta | None,
    ledger_bytes: int,
    *,
    tail_lines: int | None = None,
    now: float | None = None,
    min_ledger_bytes: int = DEFAULT_MIN_LEDGER_BYTES,
    min_tail_bytes: int = DEFAULT_MIN_TAIL_BYTES,
    min_tail_lines: int = DEFAULT_MIN_TAIL_LINES,
    max_age_s: float = DEFAULT_MAX_AGE_S,
    min_interval_s: float = DEFAULT_MIN_INTERVAL_S,
    max_tail_ratio: float = DEFAULT_MAX_TAIL_RATIO,
) -> bool:
    """Return True when writing a fresh snapshot is warranted by tail growth, line count, ratio, or age."""
    if ledger_bytes < min_ledger_bytes:
        return False
    if meta is None:
        return True
    if ledger_bytes < meta.byte_offset:
        return True

    tail_bytes = ledger_bytes - meta.byte_offset
    lines_added = max(0, tail_lines) if tail_lines is not None else 0
    if tail_bytes == 0 and lines_added == 0:
        return False

    current = time.time() if now is None else now
    if current >= meta.created_at and (current - meta.created_at) < min_interval_s:
        return False
    if tail_bytes >= min_tail_bytes:
        return True
    if tail_lines is not None and lines_added >= min_tail_lines:
        return True
    if meta.byte_offset > 0 and tail_bytes >= meta.byte_offset * max_tail_ratio:
        return True
    if current >= meta.created_at and (current - meta.created_at) >= max_age_s:
        return True
    return False


def _fsync_directory(directory: Path) -> None:
    try:
        dir_fd = os.open(directory, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(dir_fd)
    except OSError:
        pass
    finally:
        os.close(dir_fd)


def _aggregate_cursors(cursors: tuple[FileCursor, ...]) -> tuple[int, int, int, str]:
    byte_offset = sum(c.byte_offset for c in cursors)
    line_count = sum(c.line_count for c in cursors)
    if cursors:
        return byte_offset, line_count, cursors[-1].last_line_bytes, cursors[-1].last_line_sha256
    return 0, 0, 0, EMPTY_SHA256


def _validate_cursor_handle(handle: BinaryIO, cursor: FileCursor, *, exact_size: bool) -> None:
    try:
        size = os.fstat(handle.fileno()).st_size
    except OSError as exc:
        raise _Fallback("file_missing") from exc
    if size < cursor.byte_offset:
        raise _Fallback("file_truncated")
    if exact_size and size != cursor.byte_offset:
        raise _Fallback("earlier_file_changed")
    if cursor.byte_offset == 0:
        return

    try:
        for probe in cursor.probes:
            handle.seek(probe.offset)
            sample = handle.read(probe.length)
            if len(sample) != probe.length or hashlib.sha256(sample).hexdigest() != probe.sha256:
                raise _Fallback("prefix_probe_mismatch")
        handle.seek(cursor.byte_offset - cursor.last_line_bytes)
        boundary = handle.read(cursor.last_line_bytes)
    except OSError as exc:
        raise _Fallback("file_missing") from exc

    if (
        len(boundary) != cursor.last_line_bytes
        or not boundary.endswith(b"\n")
        or hashlib.sha256(boundary).hexdigest() != cursor.last_line_sha256
    ):
        raise _Fallback("boundary_mismatch")


def _validate_file_cursor(path: Path, cursor: FileCursor, *, exact_size: bool) -> None:
    try:
        handle = open(path, "rb")
    except OSError as exc:
        raise _Fallback("file_missing") from exc
    with handle:
        _validate_cursor_handle(handle, cursor, exact_size=exact_size)


def _verify_and_read_snapshot(
    snap_path: Path,
    meta: SnapshotMeta,
    kinds: Mapping[str, str],
) -> dict[str, dict[str, dict[str, Any]]]:
    try:
        actual_size = snap_path.stat().st_size
    except FileNotFoundError as exc:
        raise _Fallback("snapshot_missing") from exc
    if actual_size != meta.snapshot_bytes:
        raise _Fallback("snapshot_size_mismatch")

    digest = hashlib.sha256()
    try:
        with open(snap_path, "rb") as raw_handle:
            while chunk := raw_handle.read(_HASH_CHUNK_BYTES):
                digest.update(chunk)
    except OSError as exc:
        raise _Fallback("snapshot_missing") from exc
    if digest.hexdigest() != meta.snapshot_sha256:
        raise _Fallback("snapshot_checksum_mismatch")

    try:
        with gzip.open(snap_path, "rb") as gz_handle:
            payload = json.loads(gz_handle.read().decode("utf-8"))
    except (OSError, ValueError) as exc:
        raise _Fallback("snapshot_corrupt") from exc

    if not isinstance(payload, dict) or "folded" not in payload:
        raise _Fallback("snapshot_corrupt")

    try:
        header = _parse_header_fields({k: v for k, v in payload.items() if k != "folded"})
    except _Fallback as exc:
        raise _Fallback("snapshot_corrupt") from exc

    norm_header = SnapshotMeta(
        snapshot_file=meta.snapshot_file,
        snapshot_sha256=meta.snapshot_sha256,
        snapshot_bytes=meta.snapshot_bytes,
        **header,
    ).header_dict()
    if norm_header != meta.header_dict():
        raise _Fallback("metadata_mismatch")

    folded_raw = payload["folded"]
    if not isinstance(folded_raw, dict):
        raise _Fallback("snapshot_corrupt")
    folded: dict[str, dict[str, dict[str, Any]]] = {}
    record_count = 0
    for kind in kinds:
        bucket = folded_raw.get(kind)
        if not isinstance(bucket, dict):
            raise _Fallback("snapshot_corrupt")
        clean_bucket: dict[str, dict[str, Any]] = {}
        for key, doc in bucket.items():
            if not isinstance(key, str) or not isinstance(doc, dict):
                raise _Fallback("snapshot_corrupt")
            clean_bucket[key] = doc
        record_count += len(clean_bucket)
        folded[kind] = clean_bucket
    if set(folded_raw.keys()) != set(kinds.keys()) or record_count != meta.record_count:
        raise _Fallback("metadata_mismatch")
    return folded


def _full_replay(
    directory: Path,
    layout: str,
    generation: int,
    ordered_files: list[Path],
    kinds: Mapping[str, str],
    shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None,
    *,
    visit: Callable[[dict[str, Any]], None] | None = None,
    fallback_reason: str | None = None,
    started_at: float,
) -> LoadResult:
    folded: dict[str, dict[str, dict[str, Any]]] = {kind: {} for kind in kinds}
    cursors: list[FileCursor] = []
    replayed_bytes = 0
    replayed_lines = 0
    skipped_bad = 0
    folded_unterminated = False

    for path in ordered_files:
        rel_name = path.relative_to(directory).as_posix()
        try:
            handle = open(path, "rb")
        except FileNotFoundError:
            continue
        with handle:
            cursor, r_bytes, r_lines, skipped, unterminated = _replay_file(
                handle,
                0,
                rel_name,
                folded,
                kinds,
                shape,
                visit=visit,
                include_unterminated=True,
            )
        cursors.append(cursor)
        replayed_bytes += r_bytes
        replayed_lines += r_lines
        skipped_bad += skipped
        folded_unterminated = folded_unterminated or unterminated

    cursor_tuple = tuple(cursors)
    byte_offset, line_count, _last_len, _last_sha = _aggregate_cursors(cursor_tuple)
    return LoadResult(
        folded=folded,
        source="full",
        fallback_reason=fallback_reason,
        meta=None,
        cursor=None if folded_unterminated else cursor_tuple,
        layout=layout,
        generation=generation,
        byte_offset=byte_offset,
        line_count=line_count,
        replayed_bytes=replayed_bytes,
        replayed_lines=replayed_lines,
        skipped_bad_lines=skipped_bad,
        elapsed_s=time.monotonic() - started_at,
    )


def write_snapshot(
    directory: str | Path,
    *,
    kinds: Mapping[str, str] = ENGINE_KINDS,
    shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None = None,
    shape_name: str | None = None,
    files: Any = None,
    segment_bytes: int | None = None,
    folded: Mapping[str, Mapping[str, Mapping[str, Any]]] | None = None,
    cursor: tuple[FileCursor, ...] | list[FileCursor] | None = None,
    clock: Callable[[], float] = time.time,
    compresslevel: int = DEFAULT_COMPRESS_LEVEL,
    snapshot_name: str = SNAPSHOT_FILENAME,
    sidecar_name: str = SIDECAR_FILENAME,
) -> SnapshotMeta:
    """Atomically write ``snapshot.v1.json.gz`` and its SHA-256 sidecar for the ledger in ``directory``.

    When ``folded`` and ``cursor`` are both omitted, streams the ledger once from disk, folds records identically to
    ``Ledger._pass()``, and stops strictly at the last ``\\n``-terminated line per file. Pass both ``folded`` and a
    clean ``cursor`` (e.g. from ``LoadResult.cursor``) to persist an already-loaded state without re-reading the prefix.
    """
    if files is not None and getattr(files, "reader", False):
        raise RuntimeError("a reader of another gateway's ledger never writes snapshots into it")
    if (folded is None) != (cursor is None):
        raise ValueError("folded and cursor must be provided together")
    if not _is_safe_rel_name(snapshot_name) or not _is_safe_rel_name(sidecar_name):
        raise ValueError("snapshot_name and sidecar_name must be safe relative names")

    target_dir = Path(directory)
    target_dir.mkdir(parents=True, exist_ok=True)
    _flush_if_writer(files)
    layout, generation, ordered_files = _ledger_layout(target_dir, files=files, segment_bytes=segment_bytes)
    resolved_shape = _resolve_shape_name(shape, shape_name)
    kinds_dict = dict(kinds)

    skipped_bad = 0
    if folded is None:
        state: dict[str, dict[str, dict[str, Any]]] = {kind: {} for kind in kinds_dict}
        built_cursors: list[FileCursor] = []
        for path in ordered_files:
            rel_name = path.relative_to(target_dir).as_posix()
            try:
                handle = open(path, "rb")
            except FileNotFoundError:
                continue
            with handle:
                file_cursor, _r_bytes, _r_lines, skipped, _unterminated = _replay_file(
                    handle,
                    0,
                    rel_name,
                    state,
                    kinds_dict,
                    shape,
                    include_unterminated=False,
                )
            built_cursors.append(file_cursor)
            skipped_bad += skipped
        cursors = tuple(built_cursors)
    else:
        state = {kind: dict(folded.get(kind, {})) for kind in kinds_dict}
        cursors = tuple(cursor)

    byte_offset, line_count, last_line_bytes, last_line_sha256 = _aggregate_cursors(cursors)
    record_count = sum(len(bucket) for bucket in state.values())
    created_at = float(clock())

    header = SnapshotMeta(
        schema=SNAPSHOT_SCHEMA,
        snapshot_file=snapshot_name,
        snapshot_sha256=EMPTY_SHA256,
        snapshot_bytes=0,
        layout=layout,
        generation=generation,
        byte_offset=byte_offset,
        line_count=line_count,
        last_line_bytes=last_line_bytes,
        last_line_sha256=last_line_sha256,
        files=cursors,
        kinds=kinds_dict,
        shape_name=resolved_shape,
        record_count=record_count,
        skipped_bad_lines=skipped_bad,
        created_at=created_at,
    ).header_dict()

    snap_path = target_dir / snapshot_name
    sidecar_path = target_dir / sidecar_name
    tmp_snap: Path | None = None
    tmp_sidecar: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=target_dir, prefix=f".{snapshot_name}.", suffix=".tmp", delete=False
        ) as raw_tmp:
            tmp_snap = Path(raw_tmp.name)
            hasher = _HashingWriter(raw_tmp)
            with gzip.GzipFile(
                filename="",
                mode="wb",
                fileobj=hasher,
                compresslevel=compresslevel,
                mtime=0,
            ) as gz_out:
                prefix = json.dumps(header, separators=(",", ":"), default=str)[:-1]
                gz_out.write((prefix + ',"folded":{').encode("utf-8"))
                for kind_idx, (kind, bucket) in enumerate(state.items()):
                    if kind_idx:
                        gz_out.write(b",")
                    gz_out.write((json.dumps(kind) + ":{").encode("utf-8"))
                    for rec_idx, (key, doc) in enumerate(bucket.items()):
                        if rec_idx:
                            gz_out.write(b",")
                        entry = json.dumps(key) + ":" + json.dumps(doc, separators=(",", ":"), default=str)
                        gz_out.write(entry.encode("utf-8"))
                    gz_out.write(b"}")
                gz_out.write(b"}}")
            hasher.flush()
            os.fsync(raw_tmp.fileno())
            snapshot_sha256 = hasher.hexdigest()
            snapshot_bytes = hasher.bytes_written

        meta = SnapshotMeta(
            schema=SNAPSHOT_SCHEMA,
            snapshot_file=snapshot_name,
            snapshot_sha256=snapshot_sha256,
            snapshot_bytes=snapshot_bytes,
            layout=layout,
            generation=generation,
            byte_offset=byte_offset,
            line_count=line_count,
            last_line_bytes=last_line_bytes,
            last_line_sha256=last_line_sha256,
            files=cursors,
            kinds=kinds_dict,
            shape_name=resolved_shape,
            record_count=record_count,
            skipped_bad_lines=skipped_bad,
            created_at=created_at,
        )

        sidecar_bytes = (json.dumps(meta.sidecar_dict(), separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
        with tempfile.NamedTemporaryFile(
            dir=target_dir, prefix=f".{sidecar_name}.", suffix=".tmp", delete=False
        ) as side_tmp:
            tmp_sidecar = Path(side_tmp.name)
            side_tmp.write(sidecar_bytes)
            side_tmp.flush()
            os.fsync(side_tmp.fileno())

        os.replace(tmp_snap, snap_path)
        tmp_snap = None
        os.replace(tmp_sidecar, sidecar_path)
        tmp_sidecar = None
        _fsync_directory(target_dir)
        return meta
    finally:
        if tmp_snap is not None:
            tmp_snap.unlink(missing_ok=True)
        if tmp_sidecar is not None:
            tmp_sidecar.unlink(missing_ok=True)


def load_with_tail(
    directory: str | Path,
    *,
    kinds: Mapping[str, str] = ENGINE_KINDS,
    shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None = None,
    shape_name: str | None = None,
    files: Any = None,
    segment_bytes: int | None = None,
    visit: Callable[[dict[str, Any]], None] | None = None,
    snapshot_name: str = SNAPSHOT_FILENAME,
    sidecar_name: str = SIDECAR_FILENAME,
) -> LoadResult:
    """Load folded ledger state from snapshot + tail replay, falling back to full JSONL replay on any anomaly.

    Strictly read-only with respect to both the ledger files and the snapshot files.
    """
    started_at = time.monotonic()
    target_dir = Path(directory)
    _flush_if_writer(files)
    layout, generation, ordered_files = _ledger_layout(target_dir, files=files, segment_bytes=segment_bytes)
    kinds_dict = dict(kinds)
    resolved_shape = _resolve_shape_name(shape, shape_name)

    if visit is not None:
        return _full_replay(
            target_dir,
            layout,
            generation,
            ordered_files,
            kinds_dict,
            shape,
            visit=visit,
            fallback_reason="visit_requires_full_scan",
            started_at=started_at,
        )

    try:
        sidecar_path = target_dir / sidecar_name
        if not sidecar_path.is_file():
            raise _Fallback("sidecar_missing")
        try:
            sidecar_raw = json.loads(sidecar_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise _Fallback("sidecar_corrupt") from exc
        meta = _parse_sidecar(sidecar_raw, snapshot_name)

        if meta.kinds != kinds_dict:
            raise _Fallback("kinds_mismatch")
        if meta.shape_name is not None and meta.shape_name != resolved_shape:
            raise _Fallback("shape_mismatch")
        if meta.layout != layout:
            raise _Fallback("layout_mismatch")
        if meta.generation != generation:
            raise _Fallback("generation_changed")

        current_by_rel = [(path.relative_to(target_dir).as_posix(), path) for path in ordered_files]
        snap_names = [cursor.name for cursor in meta.files]
        current_names = [rel for rel, _path in current_by_rel]
        if len(current_names) < len(snap_names):
            raise _Fallback("file_missing")
        if current_names[: len(snap_names)] != snap_names:
            raise _Fallback("file_order_changed")

        last_handle: BinaryIO | None = None
        try:
            for idx, cursor in enumerate(meta.files):
                _rel, path = current_by_rel[idx]
                is_last_snap = idx == len(meta.files) - 1
                if not is_last_snap:
                    _validate_file_cursor(path, cursor, exact_size=True)
                    continue
                try:
                    last_handle = open(path, "rb")
                except OSError as exc:
                    raise _Fallback("file_missing") from exc
                _validate_cursor_handle(last_handle, cursor, exact_size=False)

            folded = _verify_and_read_snapshot(target_dir / snapshot_name, meta, kinds_dict)

            # If the snapshot was unshaped and the caller asked for a shape function, apply it now before tail replay.
            if meta.shape_name is None and shape is not None:
                for kind, bucket in folded.items():
                    for key, doc in list(bucket.items()):
                        thin = shape(kind, doc)
                        if thin is not doc:
                            bucket[key] = dict(thin)

            replayed_bytes = 0
            replayed_lines = 0
            skipped_bad = meta.skipped_bad_lines
            folded_unterminated = False
            new_cursors = list(meta.files)

            if meta.files and last_handle is not None:
                last_idx = len(meta.files) - 1
                last_cursor = meta.files[last_idx]
                last_rel = current_by_rel[last_idx][0]
                tail_cursor, r_bytes, r_lines, skipped, unterminated = _replay_file(
                    last_handle,
                    last_cursor.byte_offset,
                    last_rel,
                    folded,
                    kinds_dict,
                    shape,
                    include_unterminated=True,
                    prior_line_count=last_cursor.line_count,
                    prior_last_line_bytes=last_cursor.last_line_bytes,
                    prior_last_line_sha256=last_cursor.last_line_sha256,
                    prior_probes=last_cursor.probes,
                )
                new_cursors[last_idx] = tail_cursor
                replayed_bytes += r_bytes
                replayed_lines += r_lines
                skipped_bad += skipped
                folded_unterminated = folded_unterminated or unterminated
                tail_start_idx = len(meta.files)
            else:
                tail_start_idx = 0
        finally:
            if last_handle is not None:
                last_handle.close()

        for rel_name, path in current_by_rel[tail_start_idx:]:
            try:
                handle = open(path, "rb")
            except FileNotFoundError:
                continue
            with handle:
                file_cursor, r_bytes, r_lines, skipped, unterminated = _replay_file(
                    handle,
                    0,
                    rel_name,
                    folded,
                    kinds_dict,
                    shape,
                    include_unterminated=True,
                )
            new_cursors.append(file_cursor)
            replayed_bytes += r_bytes
            replayed_lines += r_lines
            skipped_bad += skipped
            folded_unterminated = folded_unterminated or unterminated

        cursor_tuple = tuple(new_cursors)
        byte_offset, line_count, _last_len, _last_sha = _aggregate_cursors(cursor_tuple)
        return LoadResult(
            folded=folded,
            source="snapshot",
            fallback_reason=None,
            meta=meta,
            cursor=None if folded_unterminated else cursor_tuple,
            layout=layout,
            generation=generation,
            byte_offset=byte_offset,
            line_count=line_count,
            replayed_bytes=replayed_bytes,
            replayed_lines=replayed_lines,
            skipped_bad_lines=skipped_bad,
            elapsed_s=time.monotonic() - started_at,
        )
    except _Fallback as fb:
        return _full_replay(
            target_dir,
            layout,
            generation,
            ordered_files,
            kinds_dict,
            shape,
            fallback_reason=fb.reason,
            started_at=started_at,
        )
