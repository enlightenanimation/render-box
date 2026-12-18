"""Cross-process POSIX ``fcntl.flock`` semaphore for GPU-backed render calls.

Limits concurrent GPU callers on one host to ``slots`` (default 1; 2 on G4 /
>=80 GiB VRAM hosts or when ``RENDER_GPU_SLOTS`` is set) using ``N`` lock files
``slot-0.lock`` .. ``slot-(N-1).lock`` under ``RENDER_GPU_LOCK_DIR`` (default
``/tmp/render-gpu-gate``). Because each holder owns its own open file
description, ``flock`` serializes both separate processes and concurrent threads
in one process, and the OS drops the lock immediately if a holder raises or
crashes. On non-POSIX platforms or when ``slots <= 0``, acquiring is a no-op.
"""
from __future__ import annotations

import contextlib
import errno
import os
import time
from pathlib import Path
from typing import Iterator, Mapping

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX platforms (e.g. Windows)
    fcntl = None  # type: ignore[assignment]

DEFAULT_LOCK_DIR = "/tmp/render-gpu-gate"
ENV_SLOTS = "RENDER_GPU_SLOTS"
ENV_LOCK_DIR = "RENDER_GPU_LOCK_DIR"
ENV_VRAM_GIB = "RENDER_GPU_VRAM_GIB"
HIGH_VRAM_GIB = 80.0
_SKU_ENV_KEYS = (
    "RENDER_GPU_SKU",
    "RENDER_GPU_MACHINE",
    "RENDER_GPU_TIER",
    "RENDER_GPU_MODEL",
    "RENDER_MACHINE_TYPE",
)
_HIGH_VRAM_HINTS = ("rtx pro 6000", "h100", "a100-80", "a100_80", "a100 80")


def _is_g4_or_high_vram_sku(value: str) -> bool:
    text = value.strip().lower()
    if not text:
        return False
    if text == "g4" or text.startswith(("g4-", "g4_", "g4 ")) or any(
        tok in text for tok in ("-g4", "_g4", " g4")
    ):
        return True
    return any(hint in text for hint in _HIGH_VRAM_HINTS)


def gpu_slots_from_env(
    env: Mapping[str, str] | None = None,
    *,
    vram_gib: float | None = None,
) -> int:
    """Resolve GPU concurrency slots from environment and optional VRAM hint.

    Rules:
    - ``RENDER_GPU_SLOTS`` when explicitly set: integer value; ``<= 0`` returns
      ``0`` (disables gating / no-op).
    - Otherwise, ``2`` when ``vram_gib >= 80`` (or ``RENDER_GPU_VRAM_GIB >= 80``
      or a G4 / >=80 GiB SKU hint is present in ``env``).
    - Otherwise, ``1``.
    """
    source = os.environ if env is None else env
    raw = source.get(ENV_SLOTS)
    if raw is not None and str(raw).strip() != "":
        try:
            parsed = int(str(raw).strip())
        except ValueError:
            parsed = None
        if parsed is not None:
            return 0 if parsed <= 0 else parsed

    resolved_vram = vram_gib
    if resolved_vram is None:
        raw_vram = source.get(ENV_VRAM_GIB)
        if raw_vram is not None and str(raw_vram).strip() != "":
            try:
                resolved_vram = float(str(raw_vram).strip())
            except ValueError:
                resolved_vram = None
    if resolved_vram is not None and resolved_vram >= HIGH_VRAM_GIB:
        return 2

    for key in _SKU_ENV_KEYS:
        hint = source.get(key)
        if hint and _is_g4_or_high_vram_sku(hint):
            return 2

    return 1


def gpu_lock_dir_from_env(env: Mapping[str, str] | None = None) -> Path:
    """Resolve the lock directory from ``RENDER_GPU_LOCK_DIR``."""
    source = os.environ if env is None else env
    raw = (source.get(ENV_LOCK_DIR) or "").strip()
    return Path(raw) if raw else Path(DEFAULT_LOCK_DIR)


class GpuGate:
    """POSIX ``fcntl.flock`` semaphore backed by ``slot-0.lock`` .. ``slot-(N-1).lock``."""

    def __init__(
        self,
        slots: int | None = None,
        lock_dir: Path | str | None = None,
        *,
        poll_s: float = 0.005,
    ) -> None:
        resolved_slots = gpu_slots_from_env() if slots is None else int(slots)
        self.slots = max(0, resolved_slots)
        self.lock_dir = gpu_lock_dir_from_env() if lock_dir is None else Path(lock_dir)
        self.poll_s = max(0.001, float(poll_s))

    @classmethod
    def from_env(
        cls,
        env: Mapping[str, str] | None = None,
        *,
        vram_gib: float | None = None,
    ) -> GpuGate:
        return cls(
            slots=gpu_slots_from_env(env, vram_gib=vram_gib),
            lock_dir=gpu_lock_dir_from_env(env),
        )

    @property
    def enabled(self) -> bool:
        return self.slots > 0 and fcntl is not None

    def slot_path(self, index: int) -> Path:
        return self.lock_dir / f"slot-{index}.lock"

    def _try_lock(self, index: int, *, blocking: bool = False) -> int | None:
        assert fcntl is not None
        path = self.slot_path(index)
        fd = os.open(str(path), os.O_CREAT | os.O_RDWR, 0o666)
        flags = fcntl.LOCK_EX if blocking else (fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            fcntl.flock(fd, flags)
        except OSError as error:
            try:
                os.close(fd)
            except OSError:
                pass
            if not blocking and error.errno in (errno.EAGAIN, errno.EWOULDBLOCK, errno.EACCES):
                return None
            raise
        except BaseException:
            try:
                os.close(fd)
            except OSError:
                pass
            raise
        return fd

    @staticmethod
    def _unlock(fd: int) -> None:
        try:
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_UN)
        except OSError:
            pass
        finally:
            try:
                os.close(fd)
            except OSError:
                pass

    @contextlib.contextmanager
    def acquire(self, timeout_s: float | None = None) -> Iterator[float]:
        """Acquire one GPU slot, yielding seconds waited, and unlock on exit."""
        if not self.enabled:
            yield 0.0
            return

        self.lock_dir.mkdir(parents=True, exist_ok=True)
        started = time.monotonic()
        deadline = None if timeout_s is None else started + max(0.0, float(timeout_s))
        fd: int | None = None

        if self.slots == 1 and deadline is None:
            fd = self._try_lock(0, blocking=True)
        else:
            while True:
                for idx in range(self.slots):
                    fd = self._try_lock(idx, blocking=False)
                    if fd is not None:
                        break
                if fd is not None:
                    break
                if deadline is not None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0.0:
                        raise TimeoutError(
                            f"timed out after {timeout_s} s waiting for a GPU slot"
                        )
                    time.sleep(min(self.poll_s, remaining))
                else:
                    time.sleep(self.poll_s)

        assert fd is not None
        wait_s = max(0.0, time.monotonic() - started)
        try:
            yield wait_s
        finally:
            self._unlock(fd)
