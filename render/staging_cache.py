"""Content-addressed staging cache with atomic hardlink deduplication and LRU+TTL eviction.

This module is strictly local, standard-library only, and cloud-free: it performs no network or cloud calls and is
OFF unless the caller opts in (``CachePolicy(enabled=True)`` or ``RENDER_STAGING_CACHE_ENABLED=1`` via ``from_env``).
It aligns its logical kinds and default TTLs with the staging lifecycle (1 day for transient inputs) and world
retention ages (7 days for intermediate world checkpoints, 30 days for shared/unused assets).

Physical blobs are stored content-addressed under ``<root>/blobs/<sha[:2]>/<sha256>`` so identical bytes share one
inode via atomic hardlink + ``os.replace`` across concurrent jobs. Logical references for ``input`` and
``world_checkpoint`` entries are scoped to ``(tenant, scope)`` so one caller cannot probe or materialize another
scope's entry by hash alone without supplying the bytes; ``shared_asset`` entries are readable across scopes.

Public API:
- ``CACHE_ENV_VAR``, ``CACHE_DIR_ENV_VAR``, ``DEFAULT_ENABLED``, ``KINDS``, ``CODECS``
- ``CacheError``, ``CacheDisabledError``, ``CacheIntegrityError``, ``CacheNotFoundError``
- ``CachePolicy``, ``CacheEntry``, ``CacheResult``, ``EvictionReport``, ``TransferEstimate``
- ``estimate_transfer_bytes(size_bytes, *, mime_type="", filename="", codec="zstd", sample_bytes=None)``
- ``StagingDedupCache(root, policy=None, *, clock=time.time)``
- ``from_env(env=None, *, clock=time.time)``
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import mimetypes
import os
import re
import shutil
import tempfile
import threading
import time
import zlib
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping

CACHE_ENV_VAR = "RENDER_STAGING_CACHE_ENABLED"
CACHE_DIR_ENV_VAR = "RENDER_STAGING_CACHE_DIR"
DEFAULT_ENABLED = False

KIND_INPUT = "input"
KIND_SHARED_ASSET = "shared_asset"
KIND_WORLD_CHECKPOINT = "world_checkpoint"
KINDS = (KIND_INPUT, KIND_SHARED_ASSET, KIND_WORLD_CHECKPOINT)

CODECS = ("zstd", "gzip", "none")
TTL_MODES = ("creation", "idle")

SHARED_TENANT = "__shared__"
SHARED_SCOPE = "global"

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_SCOPE_RE = re.compile(r"^(?!\.{1,2}\Z)[A-Za-z0-9_.-]{1,63}$")
_INDEX_SCHEMA = "render.staging_cache.v1"
_COPY_CHUNK_BYTES = 1024 * 1024
_ZSTD_OVER_GZIP_FACTOR = 0.88
_MIN_SAMPLE_BYTES = 64

_EXTRA_MIME_TYPES: dict[str, str] = {
    ".gltf": "model/gltf+json",
    ".glb": "model/gltf-binary",
    ".jsonl": "application/x-ndjson",
    ".md": "text/markdown",
    ".mjcf": "application/xml",
    ".mtl": "text/plain",
    ".npz": "application/octet-stream",
    ".obj": "text/plain",
    ".onnx": "application/octet-stream",
    ".ply": "application/octet-stream",
    ".pt": "application/octet-stream",
    ".pth": "application/octet-stream",
    ".rwb": "application/octet-stream",
    ".safetensors": "application/octet-stream",
    ".sdf": "application/xml",
    ".stl": "application/octet-stream",
    ".toml": "application/toml",
    ".urdf": "application/xml",
    ".usd": "application/octet-stream",
    ".usda": "text/plain",
    ".usdc": "application/octet-stream",
    ".usdz": "application/zip",
    ".yaml": "application/yaml",
    ".yml": "application/yaml",
    ".zst": "application/zstd",
    ".zstd": "application/zstd",
}

_COMPRESSIBLE_MIME_RATIOS: dict[str, float] = {
    "application/javascript": 0.30,
    "application/json": 0.24,
    "application/toml": 0.36,
    "application/x-ndjson": 0.22,
    "application/x-python-code": 0.35,
    "application/x-sh": 0.38,
    "application/xml": 0.22,
    "application/yaml": 0.30,
    "image/svg+xml": 0.28,
    "model/gltf+json": 0.26,
    "text/csv": 0.28,
    "text/css": 0.28,
    "text/html": 0.28,
    "text/javascript": 0.30,
    "text/markdown": 0.38,
    "text/plain": 0.35,
    "text/tab-separated-values": 0.28,
    "text/xml": 0.22,
}

_INCOMPRESSIBLE_PREFIXES = ("video/", "image/", "audio/", "font/")
_INCOMPRESSIBLE_EXACT = frozenset({
    "application/gzip",
    "application/octet-stream",
    "application/vnd.rar",
    "application/x-7z-compressed",
    "application/x-bzip2",
    "application/x-gzip",
    "application/x-tar",
    "application/x-xz",
    "application/zip",
    "application/zstd",
    "model/gltf-binary",
})

_TRUTHY = frozenset({"1", "true", "yes", "on"})


class CacheError(RuntimeError):
    """Base error for local staging cache failures."""


class CacheDisabledError(CacheError):
    """Raised when a mutating cache operation is attempted while the cache is opted off."""


class CacheIntegrityError(CacheError):
    """Raised when content bytes do not match their declared SHA-256 digest."""


class CacheNotFoundError(CacheError):
    """Raised when an expected content-addressed blob or scoped reference is absent."""


@dataclass(frozen=True)
class CachePolicy:
    """Configuration for ``StagingDedupCache``. Disabled unless ``enabled=True``."""

    enabled: bool = DEFAULT_ENABLED
    max_bytes: int = 10 * 1024**3
    default_ttl_s: float = 24 * 3600.0
    world_checkpoint_ttl_s: float = 7 * 24 * 3600.0
    shared_asset_ttl_s: float = 30 * 24 * 3600.0
    ttl_mode: str = "creation"
    egress_cost_per_gib: float = 0.087
    compression_codec: str = "zstd"
    fsync: bool = False
    persist_index: bool = True

    def __post_init__(self) -> None:
        if self.max_bytes < 0:
            raise ValueError("max_bytes must be >= 0")
        for field_name in ("default_ttl_s", "world_checkpoint_ttl_s", "shared_asset_ttl_s"):
            val = float(getattr(self, field_name))
            if val < 0:
                raise ValueError(f"{field_name} must be >= 0")
        if self.ttl_mode not in TTL_MODES:
            raise ValueError(f"ttl_mode must be one of {TTL_MODES}, got {self.ttl_mode!r}")
        if self.compression_codec not in CODECS:
            raise ValueError(f"compression_codec must be one of {CODECS}, got {self.compression_codec!r}")
        if self.egress_cost_per_gib < 0:
            raise ValueError("egress_cost_per_gib must be >= 0")

    def ttl_for(self, kind: str) -> float:
        if kind == KIND_WORLD_CHECKPOINT:
            return float(self.world_checkpoint_ttl_s)
        if kind == KIND_SHARED_ASSET:
            return float(self.shared_asset_ttl_s)
        return float(self.default_ttl_s)


@dataclass(frozen=True)
class TransferEstimate:
    """Estimated wire transfer size for an artifact under a compression codec."""

    raw_bytes: int
    estimated_wire_bytes: int
    savings_bytes: int
    ratio: float
    codec: str
    compressible: bool
    mime_type: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CacheEntry:
    """Tracked metadata for one content-addressed blob in the cache index."""

    sha256: str
    size_bytes: int
    kind: str
    mime_type: str
    created_at: float
    last_access_at: float
    last_access_seq: int
    ttl_s: float
    scopes: list[str]
    ref_jobs: list[str]
    logical_refs: int = 1
    hit_count: int = 0
    world_tag: str = ""

    @property
    def refcount(self) -> int:
        return len(self.ref_jobs)

    def to_dict(self) -> dict[str, Any]:
        return {
            "sha256": self.sha256,
            "size_bytes": self.size_bytes,
            "kind": self.kind,
            "mime_type": self.mime_type,
            "created_at": self.created_at,
            "last_access_at": self.last_access_at,
            "last_access_seq": self.last_access_seq,
            "ttl_s": self.ttl_s,
            "scopes": list(self.scopes),
            "ref_jobs": list(self.ref_jobs),
            "logical_refs": self.logical_refs,
            "hit_count": self.hit_count,
            "world_tag": self.world_tag,
        }


@dataclass(frozen=True)
class CacheResult:
    """Result returned by cache put/ingest/materialize operations."""

    sha256: str
    size_bytes: int
    hit: bool
    deduped: bool
    kind: str
    blob_path: str
    dest_path: str | None
    hardlinked: bool
    refcount: int
    transfer_estimate: TransferEstimate

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["transfer_estimate"] = self.transfer_estimate.to_dict()
        return data


@dataclass(frozen=True)
class EvictionReport:
    """Summary of one TTL + LRU eviction sweep."""

    evicted_entries: int
    evicted_bytes: int
    expired_entries: int
    lru_entries: int
    remaining_entries: int
    remaining_bytes: int
    skipped_pinned: int
    over_budget: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _normalize_mime(mime_type: str, filename: str) -> str:
    raw = (mime_type or "").split(";", 1)[0].strip().lower()
    if raw:
        return raw
    if filename:
        suffix = Path(filename).suffix.lower()
        if suffix in _EXTRA_MIME_TYPES:
            return _EXTRA_MIME_TYPES[suffix]
        guessed, _ = mimetypes.guess_type(filename)
        if guessed:
            return guessed.lower()
    return "application/octet-stream"


def _validate_sha256(digest: str) -> str:
    value = str(digest).strip().lower()
    if not _SHA256_RE.match(value):
        raise ValueError(f"invalid sha256 digest: {digest!r}")
    return value


def _validate_kind(kind: str) -> str:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}, got {kind!r}")
    return kind


def _validate_segment(label: str, value: str) -> str:
    if not _SCOPE_RE.match(value):
        raise ValueError(f"invalid {label}: {value!r}")
    return value


def _scope_key(kind: str, tenant: str, scope: str) -> str:
    if kind == KIND_SHARED_ASSET:
        return f"{SHARED_TENANT}/{SHARED_SCOPE}"
    return f"{_validate_segment('tenant', tenant)}/{_validate_segment('scope', scope)}"


def estimate_transfer_bytes(
    size_bytes: int,
    *,
    mime_type: str = "",
    filename: str = "",
    codec: str = "zstd",
    sample_bytes: bytes | None = None,
) -> TransferEstimate:
    """Estimate wire transfer bytes for ``gzip`` or ``zstd`` without requiring third-party codecs.

    When ``sample_bytes`` (>= 64 bytes) is supplied for a compressible MIME type, ``zlib.compress`` measures the real
    gzip ratio and applies a conservative zstd multiplier (0.88x of gzip, clamped to [0.05, 1.0]).
    """
    if size_bytes < 0:
        raise ValueError("size_bytes must be >= 0")
    if codec not in CODECS:
        raise ValueError(f"codec must be one of {CODECS}, got {codec!r}")
    resolved_mime = _normalize_mime(mime_type, filename)
    if size_bytes == 0:
        return TransferEstimate(0, 0, 0, 1.0, codec, False, resolved_mime, "empty")
    if codec == "none":
        return TransferEstimate(size_bytes, size_bytes, 0, 1.0, codec, False, resolved_mime, "codec_disabled")

    compressible = False
    base_gzip_ratio = 1.0
    reason = "incompressible_default"
    if resolved_mime in _COMPRESSIBLE_MIME_RATIOS:
        compressible = True
        base_gzip_ratio = _COMPRESSIBLE_MIME_RATIOS[resolved_mime]
        reason = "compressible_mime"
    elif resolved_mime.startswith("text/") or resolved_mime.endswith(("+json", "+xml")):
        compressible = True
        base_gzip_ratio = 0.34
        reason = "compressible_suffix"
    elif resolved_mime in _INCOMPRESSIBLE_EXACT or resolved_mime.startswith(_INCOMPRESSIBLE_PREFIXES):
        compressible = False
        reason = "already_compressed_or_binary"

    if not compressible:
        return TransferEstimate(size_bytes, size_bytes, 0, 1.0, codec, False, resolved_mime, reason)

    if sample_bytes is not None and len(sample_bytes) >= _MIN_SAMPLE_BYTES:
        compressed_len = len(zlib.compress(sample_bytes, level=6))
        gzip_ratio = max(0.05, min(1.0, compressed_len / len(sample_bytes)))
        reason = "measured_zlib_sample"
    else:
        gzip_ratio = base_gzip_ratio

    ratio = gzip_ratio if codec == "gzip" else max(0.05, min(1.0, gzip_ratio * _ZSTD_OVER_GZIP_FACTOR))
    wire_bytes = int(round(size_bytes * ratio))
    wire_bytes = max(1, min(size_bytes, wire_bytes))
    savings = size_bytes - wire_bytes
    if savings <= 0:
        return TransferEstimate(size_bytes, size_bytes, 0, 1.0, codec, False, resolved_mime, "no_gain")
    return TransferEstimate(
        raw_bytes=size_bytes,
        estimated_wire_bytes=wire_bytes,
        savings_bytes=savings,
        ratio=round(wire_bytes / size_bytes, 4),
        codec=codec,
        compressible=True,
        mime_type=resolved_mime,
        reason=reason,
    )


def _sha256_file(path: Path) -> tuple[str, int]:
    hasher = hashlib.sha256()
    total = 0
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(_COPY_CHUNK_BYTES)
            if not chunk:
                break
            hasher.update(chunk)
            total += len(chunk)
    return hasher.hexdigest(), total


class StagingDedupCache:
    """Thread-safe local content-addressed staging cache with hardlink refcounting and LRU+TTL eviction."""

    def __init__(
        self,
        root: str | os.PathLike[str],
        policy: CachePolicy | None = None,
        *,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.root = Path(root)
        self.policy = policy if policy is not None else CachePolicy()
        self._clock = clock
        self._lock = threading.RLock()
        self._blobs_dir = self.root / "blobs"
        self._tmp_dir = self.root / ".tmp"
        self._index_path = self.root / "index.json"

        self._entries: dict[str, CacheEntry] = {}
        self._seq = 0
        self._hits = 0
        self._misses = 0
        self._bytes_deduped = 0
        self._egress_saved_bytes = 0
        self._compressed_egress_saved_bytes = 0
        self._evictions = 0
        self._bytes_evicted = 0
        self._hardlink_count = 0
        self._copy_fallback_count = 0
        self._total_bytes = 0
        self._logical_bytes = 0

        if self.policy.enabled:
            self._blobs_dir.mkdir(parents=True, exist_ok=True)
            self._tmp_dir.mkdir(parents=True, exist_ok=True)
            if self.policy.persist_index and self._index_path.is_file():
                self._load_index()

    @property
    def enabled(self) -> bool:
        return self.policy.enabled

    def _require_enabled(self) -> None:
        if not self.policy.enabled:
            raise CacheDisabledError("staging dedup cache is disabled; opt in with CachePolicy(enabled=True)")

    def _next_seq(self) -> int:
        self._seq += 1
        return self._seq

    def _blob_path(self, sha256: str) -> Path:
        return self._blobs_dir / sha256[:2] / sha256

    def _recompute_totals_locked(self) -> None:
        self._total_bytes = sum(e.size_bytes for e in self._entries.values())
        self._logical_bytes = sum(e.size_bytes * max(1, e.logical_refs) for e in self._entries.values())

    def _load_index(self) -> None:
        with self._lock:
            try:
                raw = json.loads(self._index_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return
            if not isinstance(raw, Mapping) or raw.get("schema") != _INDEX_SCHEMA:
                return
            items = raw.get("entries")
            if not isinstance(items, Mapping):
                return
            loaded: dict[str, CacheEntry] = {}
            max_seq = 0
            for sha, data in items.items():
                if not isinstance(data, Mapping) or not _SHA256_RE.match(str(sha)):
                    continue
                blob = self._blob_path(sha)
                if not blob.is_file():
                    continue
                size_bytes = int(data.get("size_bytes", 0))
                if blob.stat().st_size != size_bytes:
                    continue
                seq = int(data.get("last_access_seq", 0))
                max_seq = max(max_seq, seq)
                loaded[sha] = CacheEntry(
                    sha256=sha,
                    size_bytes=size_bytes,
                    kind=str(data.get("kind", KIND_INPUT)) if data.get("kind") in KINDS else KIND_INPUT,
                    mime_type=str(data.get("mime_type", "application/octet-stream")),
                    created_at=float(data.get("created_at", 0.0)),
                    last_access_at=float(data.get("last_access_at", 0.0)),
                    last_access_seq=seq,
                    ttl_s=float(data.get("ttl_s", self.policy.default_ttl_s)),
                    scopes=[str(s) for s in (data.get("scopes") or [])],
                    ref_jobs=[str(j) for j in (data.get("ref_jobs") or [])],
                    logical_refs=max(1, int(data.get("logical_refs", 1))),
                    hit_count=max(0, int(data.get("hit_count", 0))),
                    world_tag=str(data.get("world_tag", "")),
                )
            self._entries = loaded
            self._seq = max(max_seq, int(raw.get("seq", 0)))
            stats = raw.get("stats") or {}
            if isinstance(stats, Mapping):
                self._hits = int(stats.get("hits", 0))
                self._misses = int(stats.get("misses", 0))
                self._bytes_deduped = int(stats.get("bytes_deduped", 0))
                self._egress_saved_bytes = int(stats.get("egress_saved_bytes", 0))
                self._compressed_egress_saved_bytes = int(stats.get("compressed_egress_saved_bytes", 0))
                self._evictions = int(stats.get("evictions", 0))
                self._bytes_evicted = int(stats.get("bytes_evicted", 0))
            self._recompute_totals_locked()

    def _save_index_locked(self) -> None:
        if not self.policy.persist_index:
            return
        payload = {
            "schema": _INDEX_SCHEMA,
            "seq": self._seq,
            "stats": {
                "hits": self._hits,
                "misses": self._misses,
                "bytes_deduped": self._bytes_deduped,
                "egress_saved_bytes": self._egress_saved_bytes,
                "compressed_egress_saved_bytes": self._compressed_egress_saved_bytes,
                "evictions": self._evictions,
                "bytes_evicted": self._bytes_evicted,
            },
            "entries": {sha: entry.to_dict() for sha, entry in sorted(self._entries.items())},
        }
        data = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        fd, tmp_name = tempfile.mkstemp(prefix=".index-", suffix=".tmp", dir=str(self._tmp_dir))
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                if self.policy.fsync:
                    os.fsync(handle.fileno())
            os.replace(tmp_name, self._index_path)
        except Exception:
            with contextlib.suppress(OSError):
                os.unlink(tmp_name)
            raise

    def _write_blob_atomic(self, sha256: str, data: bytes) -> Path:
        blob = self._blob_path(sha256)
        if blob.is_file():
            return blob
        blob.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=f".{sha256[:8]}-", suffix=".tmp", dir=str(blob.parent))
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                if self.policy.fsync:
                    os.fsync(handle.fileno())
            os.replace(tmp_name, blob)
        except Exception:
            with contextlib.suppress(OSError):
                os.unlink(tmp_name)
            raise
        return blob

    def _ingest_file_atomic(self, src: Path, sha256: str) -> Path:
        blob = self._blob_path(sha256)
        if blob.is_file():
            return blob
        blob.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=f".{sha256[:8]}-", suffix=".tmp", dir=str(blob.parent))
        os.close(fd)
        try:
            try:
                os.unlink(tmp_name)
                os.link(src, tmp_name)
            except OSError:
                with src.open("rb") as inp, open(tmp_name, "wb") as out:
                    shutil.copyfileobj(inp, out, length=_COPY_CHUNK_BYTES)
                    out.flush()
                    if self.policy.fsync:
                        os.fsync(out.fileno())
            os.replace(tmp_name, blob)
        except Exception:
            with contextlib.suppress(OSError):
                os.unlink(tmp_name)
            raise
        return blob

    def _link_atomic(self, blob: Path, dest: Path) -> bool:
        dest.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=".link-", suffix=".tmp", dir=str(dest.parent))
        os.close(fd)
        try:
            os.unlink(tmp_name)
            try:
                os.link(blob, tmp_name)
                os.replace(tmp_name, dest)
                self._hardlink_count += 1
                return True
            except OSError:
                shutil.copy2(blob, tmp_name)
                os.replace(tmp_name, dest)
                self._copy_fallback_count += 1
                return False
        except Exception:
            with contextlib.suppress(OSError):
                os.unlink(tmp_name)
            raise

    def _is_expired(self, entry: CacheEntry, now: float) -> bool:
        if entry.ttl_s <= 0:
            return False
        anchor = entry.last_access_at if self.policy.ttl_mode == "idle" else entry.created_at
        return (now - anchor) >= entry.ttl_s

    def _register_or_touch_locked(
        self,
        *,
        sha256: str,
        size_bytes: int,
        kind: str,
        mime_type: str,
        skey: str,
        job_id: str | None,
        ttl_s: float | None,
        world_tag: str,
        now: float,
    ) -> tuple[CacheEntry, bool]:
        entry = self._entries.get(sha256)
        deduped = entry is not None
        if entry is None:
            entry = CacheEntry(
                sha256=sha256,
                size_bytes=size_bytes,
                kind=kind,
                mime_type=mime_type,
                created_at=now,
                last_access_at=now,
                last_access_seq=self._next_seq(),
                ttl_s=self.policy.ttl_for(kind) if ttl_s is None else float(ttl_s),
                scopes=[skey],
                ref_jobs=[job_id] if job_id else [],
                logical_refs=1,
                hit_count=0,
                world_tag=world_tag,
            )
            self._entries[sha256] = entry
            self._misses += 1
            self._recompute_totals_locked()
        else:
            entry.last_access_at = now
            entry.last_access_seq = self._next_seq()
            entry.hit_count += 1
            entry.logical_refs += 1
            if skey not in entry.scopes:
                entry.scopes.append(skey)
            if job_id and job_id not in entry.ref_jobs:
                entry.ref_jobs.append(job_id)
            if world_tag and not entry.world_tag:
                entry.world_tag = world_tag
            if kind == KIND_SHARED_ASSET and entry.kind != KIND_SHARED_ASSET:
                entry.kind = KIND_SHARED_ASSET
            if ttl_s is not None:
                entry.ttl_s = max(entry.ttl_s, float(ttl_s))
            self._hits += 1
            self._bytes_deduped += size_bytes
            self._egress_saved_bytes += size_bytes
            self._recompute_totals_locked()
        return entry, deduped

    def put_bytes(
        self,
        data: bytes,
        *,
        kind: str = KIND_INPUT,
        tenant: str = "default",
        scope: str = "default",
        job_id: str | None = None,
        mime_type: str = "",
        filename: str = "",
        expected_sha256: str | None = None,
        ttl_s: float | None = None,
        world_tag: str = "",
        dest_path: str | os.PathLike[str] | None = None,
    ) -> CacheResult:
        """Store raw bytes in the content-addressed cache, deduplicating identical SHA-256 content."""
        self._require_enabled()
        _validate_kind(kind)
        skey = _scope_key(kind, tenant, scope)
        digest = hashlib.sha256(data).hexdigest()
        if expected_sha256 is not None:
            want = _validate_sha256(expected_sha256)
            if digest != want:
                raise CacheIntegrityError(f"sha256 mismatch: expected {want}, got {digest}")
        size_bytes = len(data)
        sample = data[: min(len(data), 65536)] if size_bytes >= _MIN_SAMPLE_BYTES else None
        estimate = estimate_transfer_bytes(
            size_bytes,
            mime_type=mime_type,
            filename=filename,
            codec=self.policy.compression_codec,
            sample_bytes=sample,
        )
        with self._lock:
            now = float(self._clock())
            blob = self._write_blob_atomic(digest, data)
            entry, deduped = self._register_or_touch_locked(
                sha256=digest,
                size_bytes=size_bytes,
                kind=kind,
                mime_type=estimate.mime_type,
                skey=skey,
                job_id=job_id,
                ttl_s=ttl_s,
                world_tag=world_tag,
                now=now,
            )
            if estimate.compressible:
                self._compressed_egress_saved_bytes += estimate.savings_bytes
            hardlinked = False
            dest_str: str | None = None
            if dest_path is not None:
                dest = Path(dest_path)
                hardlinked = self._link_atomic(blob, dest)
                dest_str = str(dest)
            self._evict_locked(now)
            self._save_index_locked()
            return CacheResult(
                sha256=digest,
                size_bytes=size_bytes,
                hit=deduped,
                deduped=deduped,
                kind=entry.kind,
                blob_path=str(blob),
                dest_path=dest_str,
                hardlinked=hardlinked,
                refcount=entry.refcount,
                transfer_estimate=estimate,
            )

    def put_file(
        self,
        src_path: str | os.PathLike[str],
        *,
        kind: str = KIND_INPUT,
        tenant: str = "default",
        scope: str = "default",
        job_id: str | None = None,
        mime_type: str = "",
        expected_sha256: str | None = None,
        ttl_s: float | None = None,
        world_tag: str = "",
        dest_path: str | os.PathLike[str] | None = None,
    ) -> CacheResult:
        """Ingest a local file by content hash, hardlinking into the cache store without copying when possible."""
        self._require_enabled()
        _validate_kind(kind)
        src = Path(src_path)
        if not src.is_file():
            raise CacheNotFoundError(f"source file not found: {src}")
        skey = _scope_key(kind, tenant, scope)
        digest, size_bytes = _sha256_file(src)
        if expected_sha256 is not None:
            want = _validate_sha256(expected_sha256)
            if digest != want:
                raise CacheIntegrityError(f"sha256 mismatch for {src}: expected {want}, got {digest}")
        sample: bytes | None = None
        if size_bytes >= _MIN_SAMPLE_BYTES:
            with src.open("rb") as handle:
                sample = handle.read(65536)
        estimate = estimate_transfer_bytes(
            size_bytes,
            mime_type=mime_type,
            filename=src.name,
            codec=self.policy.compression_codec,
            sample_bytes=sample,
        )
        with self._lock:
            now = float(self._clock())
            blob = self._ingest_file_atomic(src, digest)
            entry, deduped = self._register_or_touch_locked(
                sha256=digest,
                size_bytes=size_bytes,
                kind=kind,
                mime_type=estimate.mime_type,
                skey=skey,
                job_id=job_id,
                ttl_s=ttl_s,
                world_tag=world_tag,
                now=now,
            )
            if estimate.compressible:
                self._compressed_egress_saved_bytes += estimate.savings_bytes
            hardlinked = False
            dest_str: str | None = None
            if dest_path is not None:
                dest = Path(dest_path)
                hardlinked = self._link_atomic(blob, dest)
                dest_str = str(dest)
            self._evict_locked(now)
            self._save_index_locked()
            return CacheResult(
                sha256=digest,
                size_bytes=size_bytes,
                hit=deduped,
                deduped=deduped,
                kind=entry.kind,
                blob_path=str(blob),
                dest_path=dest_str,
                hardlinked=hardlinked,
                refcount=entry.refcount,
                transfer_estimate=estimate,
            )

    def lookup(
        self,
        sha256: str,
        *,
        kind: str = KIND_INPUT,
        tenant: str = "default",
        scope: str = "default",
        record_miss: bool = True,
    ) -> CacheEntry | None:
        """Look up a scoped entry by SHA-256. Returns ``None`` if absent, expired, or outside the caller's scope."""
        if not self.policy.enabled:
            return None
        digest = _validate_sha256(sha256)
        _validate_kind(kind)
        skey = _scope_key(kind, tenant, scope)
        with self._lock:
            now = float(self._clock())
            entry = self._entries.get(digest)
            blob = self._blob_path(digest)
            allowed = entry is not None and (entry.kind == KIND_SHARED_ASSET or skey in entry.scopes)
            if entry is None or not allowed or not blob.is_file() or self._is_expired(entry, now):
                if record_miss:
                    self._misses += 1
                    self._save_index_locked()
                return None
            entry.last_access_at = now
            entry.last_access_seq = self._next_seq()
            entry.hit_count += 1
            self._hits += 1
            self._egress_saved_bytes += entry.size_bytes
            self._save_index_locked()
            return CacheEntry(**entry.to_dict())

    def materialize(
        self,
        sha256: str,
        dest_path: str | os.PathLike[str],
        *,
        kind: str = KIND_INPUT,
        tenant: str = "default",
        scope: str = "default",
        job_id: str | None = None,
    ) -> CacheResult:
        """Atomically hardlink a cached blob into ``dest_path``, recording egress saved and optional job pin."""
        self._require_enabled()
        digest = _validate_sha256(sha256)
        _validate_kind(kind)
        skey = _scope_key(kind, tenant, scope)
        with self._lock:
            now = float(self._clock())
            entry = self._entries.get(digest)
            blob = self._blob_path(digest)
            allowed = entry is not None and (entry.kind == KIND_SHARED_ASSET or skey in entry.scopes)
            if entry is None or not allowed or not blob.is_file():
                self._misses += 1
                self._save_index_locked()
                raise CacheNotFoundError(f"cache miss for {digest} in scope {skey}")
            if self._is_expired(entry, now) and entry.refcount == 0:
                self._remove_entry_locked(digest, expired=True)
                self._misses += 1
                self._save_index_locked()
                raise CacheNotFoundError(f"cache entry expired for {digest}")
            dest = Path(dest_path)
            hardlinked = self._link_atomic(blob, dest)
            entry.last_access_at = now
            entry.last_access_seq = self._next_seq()
            entry.hit_count += 1
            if job_id and job_id not in entry.ref_jobs:
                entry.ref_jobs.append(job_id)
            self._hits += 1
            self._bytes_deduped += entry.size_bytes
            self._egress_saved_bytes += entry.size_bytes
            estimate = estimate_transfer_bytes(
                entry.size_bytes,
                mime_type=entry.mime_type,
                codec=self.policy.compression_codec,
            )
            self._save_index_locked()
            return CacheResult(
                sha256=digest,
                size_bytes=entry.size_bytes,
                hit=True,
                deduped=True,
                kind=entry.kind,
                blob_path=str(blob),
                dest_path=str(dest),
                hardlinked=hardlinked,
                refcount=entry.refcount,
                transfer_estimate=estimate,
            )

    def acquire_pin(self, sha256: str, job_id: str) -> int:
        """Pin an entry on behalf of ``job_id`` so eviction cannot remove it. Idempotent per ``job_id``."""
        self._require_enabled()
        digest = _validate_sha256(sha256)
        if not job_id:
            raise ValueError("job_id must be non-empty")
        with self._lock:
            entry = self._entries.get(digest)
            if entry is None:
                raise CacheNotFoundError(f"cannot pin absent entry {digest}")
            if job_id not in entry.ref_jobs:
                entry.ref_jobs.append(job_id)
                entry.last_access_at = float(self._clock())
                entry.last_access_seq = self._next_seq()
                self._save_index_locked()
            return entry.refcount

    def unpin(self, sha256: str, job_id: str) -> int:
        """Remove ``job_id``'s active pin from an entry. Idempotent and never drops refcount below 0."""
        if not self.policy.enabled:
            return 0
        digest = _validate_sha256(sha256)
        with self._lock:
            entry = self._entries.get(digest)
            if entry is None:
                return 0
            if job_id in entry.ref_jobs:
                entry.ref_jobs.remove(job_id)
                self._save_index_locked()
            return entry.refcount

    def unpin_job(self, job_id: str) -> int:
        """Remove ``job_id``'s active pin from every cached entry it holds. Returns count of entries unpinned."""
        if not self.policy.enabled:
            return 0
        removed = 0
        with self._lock:
            for entry in self._entries.values():
                if job_id in entry.ref_jobs:
                    entry.ref_jobs.remove(job_id)
                    removed += 1
            if removed:
                self._save_index_locked()
        return removed

    @contextlib.contextmanager
    def pin(self, sha256: str, job_id: str) -> Iterator[Path]:
        """Context manager holding an active pin on ``sha256`` for ``job_id`` and yielding the blob path."""
        self.acquire_pin(sha256, job_id)
        try:
            yield self._blob_path(_validate_sha256(sha256))
        finally:
            self.unpin(sha256, job_id)

    def _remove_entry_locked(self, sha256: str, *, expired: bool) -> int:
        entry = self._entries.pop(sha256, None)
        if entry is None:
            return 0
        blob = self._blob_path(sha256)
        with contextlib.suppress(OSError):
            blob.unlink()
        self._evictions += 1
        self._bytes_evicted += entry.size_bytes
        self._recompute_totals_locked()
        _ = expired
        return entry.size_bytes

    def _evict_locked(self, now: float) -> EvictionReport:
        expired_count = 0
        lru_count = 0
        evicted_bytes = 0
        skipped_pinned = 0

        # Pass 1: TTL expiry (never evict entries with refcount > 0).
        for sha in list(self._entries):
            entry = self._entries[sha]
            if self._is_expired(entry, now):
                if entry.refcount > 0:
                    skipped_pinned += 1
                    continue
                evicted_bytes += self._remove_entry_locked(sha, expired=True)
                expired_count += 1

        # Pass 2: LRU byte-budget eviction (never evict entries with refcount > 0).
        if self._total_bytes > self.policy.max_bytes:
            candidates = sorted(
                self._entries.values(),
                key=lambda item: (item.last_access_at, item.last_access_seq, item.sha256),
            )
            for entry in candidates:
                if self._total_bytes <= self.policy.max_bytes:
                    break
                if entry.refcount > 0:
                    skipped_pinned += 1
                    continue
                evicted_bytes += self._remove_entry_locked(entry.sha256, expired=False)
                lru_count += 1

        return EvictionReport(
            evicted_entries=expired_count + lru_count,
            evicted_bytes=evicted_bytes,
            expired_entries=expired_count,
            lru_entries=lru_count,
            remaining_entries=len(self._entries),
            remaining_bytes=self._total_bytes,
            skipped_pinned=skipped_pinned,
            over_budget=self._total_bytes > self.policy.max_bytes,
        )

    def evict(self) -> EvictionReport:
        """Run a TTL + LRU eviction sweep now, preserving all pinned entries (refcount > 0)."""
        if not self.policy.enabled:
            return EvictionReport(0, 0, 0, 0, 0, 0, 0, False)
        with self._lock:
            report = self._evict_locked(float(self._clock()))
            if report.evicted_entries:
                self._save_index_locked()
            return report

    def telemetry(self) -> dict[str, Any]:
        """Return exact cache telemetry snapshot."""
        with self._lock:
            lookups = self._hits + self._misses
            hit_rate = round(self._hits / lookups, 6) if lookups > 0 else 0.0
            dedup_ratio = round(self._logical_bytes / self._total_bytes, 4) if self._total_bytes > 0 else 1.0
            egress_gib = self._egress_saved_bytes / (1024**3)
            return {
                "enabled": self.policy.enabled,
                "hits": self._hits,
                "misses": self._misses,
                "bytes_deduped": self._bytes_deduped,
                "egress_saved_bytes": self._egress_saved_bytes,
                "compressed_egress_saved_bytes": self._compressed_egress_saved_bytes,
                "estimated_egress_saved_usd": round(egress_gib * self.policy.egress_cost_per_gib, 6),
                "evictions": self._evictions,
                "bytes_evicted": self._bytes_evicted,
                "hit_rate": hit_rate,
                "entries": len(self._entries),
                "total_bytes": self._total_bytes,
                "logical_bytes": self._logical_bytes,
                "dedup_ratio": dedup_ratio,
                "active_pins": sum(e.refcount for e in self._entries.values()),
                "hardlink_count": self._hardlink_count,
                "copy_fallback_count": self._copy_fallback_count,
                "max_bytes": self.policy.max_bytes,
                "over_budget": self._total_bytes > self.policy.max_bytes,
            }

    def list_entries(self) -> list[dict[str, Any]]:
        """Return a deterministic copy of all tracked entries sorted by SHA-256."""
        with self._lock:
            return [self._entries[sha].to_dict() for sha in sorted(self._entries)]


def from_env(
    env: Mapping[str, str] | None = None,
    *,
    clock: Callable[[], float] = time.time,
) -> StagingDedupCache | None:
    """Opt-in helper returning ``None`` unless ``RENDER_STAGING_CACHE_ENABLED`` is truthy and a directory is set."""
    source = os.environ if env is None else env
    if str(source.get(CACHE_ENV_VAR, "")).strip().lower() not in _TRUTHY:
        return None
    directory = str(source.get(CACHE_DIR_ENV_VAR, "")).strip()
    if not directory:
        return None
    return StagingDedupCache(directory, policy=CachePolicy(enabled=True), clock=clock)
