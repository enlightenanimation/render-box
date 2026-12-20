"""Lightweight, fail-safe GPU utilization sampler for render workers.

Pure standard library with zero extra pip dependencies and flat-importable inside worker images
(both ``from execution.video.render.worker import metrics`` and ``import metrics``).

Sampling rules:
- Uses ``pynvml`` (loaded dynamically via ``importlib`` if already installed in the worker image)
  and falls back to the ``nvidia-smi`` CLI when present.
- Runs in a daemon background thread at ~250ms-500ms cadence (default ``0.4s``) only during GPU op
  execution; on CPU hosts or when no GPU backend is available, starts no thread at all.
- Never raises, never blocks op completion, and returns explicit ``None`` (JSON ``null``) for every
  unmeasured numeric field — never fabricates ``0`` or ``100``.
"""

from __future__ import annotations

import importlib
import math
import shutil
import subprocess
import threading
from dataclasses import dataclass
from typing import Any, Callable

DEFAULT_INTERVAL_S = 0.4
NVIDIA_SMI_TIMEOUT_S = 2.0
MAX_SAMPLES = 10_000

_NVIDIA_SMI_ARGS = (
    "--query-gpu=utilization.gpu,memory.used",
    "--format=csv,noheader,nounits",
)


@dataclass(frozen=True)
class GpuMetrics:
    """Aggregated GPU telemetry over a single op execution window.

    All numeric telemetry fields are ``None`` when unavailable or on CPU hosts.
    """

    gpu_sm_util_pct: float | None = None
    gpu_sm_util_p95_pct: float | None = None
    gpu_mem_peak_mib: float | None = None
    samples: int = 0
    backend: str | None = None

    def to_json(self) -> dict[str, Any]:
        return {
            "gpu_sm_util_pct": self.gpu_sm_util_pct,
            "gpu_sm_util_p95_pct": self.gpu_sm_util_p95_pct,
            "gpu_mem_peak_mib": self.gpu_mem_peak_mib,
            "samples": self.samples,
            "backend": self.backend,
        }

    def to_notes(self) -> dict[str, Any]:
        """Flat scalar dict compatible with ``protocol.op_notes`` (empty when unmeasured)."""
        if self.samples <= 0 or self.gpu_sm_util_pct is None:
            return {}
        notes: dict[str, Any] = {
            "gpu_sm_util_pct": self.gpu_sm_util_pct,
            "gpu_samples": self.samples,
        }
        if self.gpu_sm_util_p95_pct is not None:
            notes["gpu_sm_util_p95_pct"] = self.gpu_sm_util_p95_pct
        if self.gpu_mem_peak_mib is not None:
            notes["gpu_mem_peak_mib"] = self.gpu_mem_peak_mib
        if self.backend:
            notes["gpu_sampler_backend"] = self.backend
        return notes


def _parse_float(raw: str) -> float | None:
    text = raw.strip()
    if not text or text.startswith("[") or text.lower() in ("n/a", "na", "none", "nan"):
        return None
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def parse_nvidia_smi_output(stdout: str) -> tuple[float, float | None] | None:
    """Parse ``nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits``.

    Returns ``(sm_util_pct, mem_used_mib)`` taking the max across visible GPUs in the tick,
    or ``None`` when no valid reading is present.
    """
    sm_values: list[float] = []
    mem_values: list[float] = []
    for line in stdout.splitlines():
        text = line.strip()
        if not text or "," not in text:
            continue
        parts = text.split(",", 1)
        sm = _parse_float(parts[0])
        if sm is None or sm < 0.0 or sm > 100.5:
            continue
        sm_values.append(min(100.0, max(0.0, sm)))
        mem = _parse_float(parts[1])
        if mem is not None and mem >= 0.0:
            mem_values.append(mem)
    if not sm_values:
        return None
    return max(sm_values), (max(mem_values) if mem_values else None)


def _try_import_pynvml() -> Any | None:
    try:
        return importlib.import_module("pynvml")
    except Exception:  # noqa: BLE001
        return None


class _PynvmlSession:
    """Short-lived NVML handle wrapper that initializes on open and shuts down cleanly."""

    def __init__(self, nvml: Any) -> None:
        self._nvml = nvml
        self._handles: list[Any] = []
        self._open = False

    def open(self) -> bool:
        try:
            self._nvml.nvmlInit()
            self._open = True
            count = int(self._nvml.nvmlDeviceGetCount())
            if count <= 0:
                self.close()
                return False
            self._handles = [self._nvml.nvmlDeviceGetHandleByIndex(i) for i in range(count)]
            return True
        except Exception:  # noqa: BLE001
            self.close()
            return False

    def sample(self) -> tuple[float, float | None] | None:
        if not self._open or not self._handles:
            return None
        sm_values: list[float] = []
        mem_values: list[float] = []
        for handle in self._handles:
            try:
                rates = self._nvml.nvmlDeviceGetUtilizationRates(handle)
                sm = float(rates.gpu)
                if math.isfinite(sm) and 0.0 <= sm <= 100.5:
                    sm_values.append(min(100.0, max(0.0, sm)))
            except Exception:  # noqa: BLE001
                continue
            try:
                info = self._nvml.nvmlDeviceGetMemoryInfo(handle)
                mem_mib = float(info.used) / (1024.0 * 1024.0)
                if math.isfinite(mem_mib) and mem_mib >= 0.0:
                    mem_values.append(mem_mib)
            except Exception:  # noqa: BLE001
                pass
        if not sm_values:
            return None
        return max(sm_values), (max(mem_values) if mem_values else None)

    def close(self) -> None:
        if self._open:
            self._open = False
            self._handles = []
            try:
                self._nvml.nvmlShutdown()
            except Exception:  # noqa: BLE001
                pass


def _sample_nvidia_smi(binary: str, *, timeout_s: float = NVIDIA_SMI_TIMEOUT_S) -> tuple[float, float | None] | None:
    try:
        proc = subprocess.run(
            [binary, *_NVIDIA_SMI_ARGS],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=timeout_s,
            check=False,
        )
    except Exception:  # noqa: BLE001
        return None
    if proc.returncode != 0 or not proc.stdout:
        return None
    return parse_nvidia_smi_output(proc.stdout)


def detect_gpu_backend() -> str | None:
    """Return ``"pynvml"``, ``"nvidia-smi"``, or ``None`` when no GPU telemetry tool is available."""
    nvml = _try_import_pynvml()
    if nvml is not None:
        session = _PynvmlSession(nvml)
        if session.open():
            session.close()
            return "pynvml"
    if shutil.which("nvidia-smi"):
        return "nvidia-smi"
    return None


def sample_gpu_once(*, backend: str | None = None) -> tuple[float, float | None] | None:
    """Read a single ``(gpu_sm_util_pct, gpu_mem_used_mib)`` sample, or ``None`` when unavailable."""
    chosen = backend or detect_gpu_backend()
    if chosen == "pynvml":
        nvml = _try_import_pynvml()
        if nvml is None:
            return None
        session = _PynvmlSession(nvml)
        if not session.open():
            return None
        try:
            return session.sample()
        finally:
            session.close()
    if chosen == "nvidia-smi":
        binary = shutil.which("nvidia-smi")
        if not binary:
            return None
        return _sample_nvidia_smi(binary)
    return None


def _percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    n = len(ordered)
    if n == 1:
        return ordered[0]
    pos = (n - 1) * (pct / 100.0)
    lo = int(math.floor(pos))
    hi = min(n - 1, lo + 1)
    frac = pos - lo
    return ordered[lo] + (ordered[hi] - ordered[lo]) * frac


class GpuSampler:
    """Fail-safe background GPU sampler context manager for worker op execution.

    Usage::

        with GpuSampler(interval_s=0.4) as sampler:
            ...  # execute op subprocess
        summary = sampler.summary()  # GpuMetrics (all numeric fields None on CPU/unavailable)
    """

    def __init__(
        self,
        interval_s: float = DEFAULT_INTERVAL_S,
        *,
        enabled: bool | None = None,
        max_samples: int = MAX_SAMPLES,
        sample_fn: Callable[[], tuple[float, float | None] | None] | None = None,
        backend: str | None = None,
        join_timeout_s: float = 1.0,
    ) -> None:
        self.interval_s = max(0.005, float(interval_s)) if math.isfinite(interval_s) and interval_s > 0 else DEFAULT_INTERVAL_S
        self._enabled_override = enabled
        self._max_samples = max(1, int(max_samples))
        self._custom_sample_fn = sample_fn
        self._backend_hint = backend
        self._join_timeout_s = max(0.05, float(join_timeout_s))

        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._nvml_session: _PynvmlSession | None = None
        self._backend: str | None = None
        self._sm_samples: list[float] = []
        self._mem_peak_mib: float | None = None

    def _resolve_sampler(self) -> tuple[str | None, Callable[[], tuple[float, float | None] | None] | None]:
        if self._enabled_override is False:
            return None, None
        if self._custom_sample_fn is not None:
            return (self._backend_hint or "custom"), self._custom_sample_fn
        if self._backend_hint in (None, "pynvml"):
            nvml = _try_import_pynvml()
            if nvml is not None:
                session = _PynvmlSession(nvml)
                if session.open():
                    self._nvml_session = session
                    return "pynvml", session.sample
        if self._backend_hint in (None, "nvidia-smi"):
            binary = shutil.which("nvidia-smi")
            if binary:
                return "nvidia-smi", (lambda: _sample_nvidia_smi(binary))
        return None, None

    def start(self) -> "GpuSampler":
        """Start the background sampling thread if a GPU backend is available (no-op otherwise)."""
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return self
            self._stop.clear()
            self._sm_samples.clear()
            self._mem_peak_mib = None
            backend, fn = self._resolve_sampler()
            self._backend = backend
            if fn is None:
                return self
            thread = threading.Thread(
                target=self._loop,
                args=(fn,),
                name="render-gpu-metrics",
                daemon=True,
            )
            self._thread = thread
            thread.start()
        return self

    def _record_tick(self, reading: tuple[float, float | None] | None) -> None:
        if reading is None:
            return
        sm, mem = reading
        if not isinstance(sm, (int, float)) or isinstance(sm, bool) or not math.isfinite(sm):
            return
        if sm < 0.0 or sm > 100.5:
            return
        sm_clamped = min(100.0, max(0.0, float(sm)))
        mem_clean: float | None = None
        if mem is not None and not isinstance(mem, bool) and isinstance(mem, (int, float)) and math.isfinite(mem) and mem >= 0.0:
            mem_clean = float(mem)
        with self._lock:
            if len(self._sm_samples) < self._max_samples:
                self._sm_samples.append(sm_clamped)
            if mem_clean is not None:
                self._mem_peak_mib = (
                    mem_clean if self._mem_peak_mib is None else max(self._mem_peak_mib, mem_clean)
                )

    def _loop(self, fn: Callable[[], tuple[float, float | None] | None]) -> None:
        try:
            while not self._stop.is_set():
                try:
                    reading = fn()
                except Exception:  # noqa: BLE001 - sampling must never crash worker
                    reading = None
                self._record_tick(reading)
                if self._stop.wait(self.interval_s):
                    break
        finally:
            self._close_nvml()

    def _close_nvml(self) -> None:
        session = self._nvml_session
        self._nvml_session = None
        if session is not None:
            session.close()

    def stop(self) -> GpuMetrics:
        """Stop sampling cleanly without blocking op completion and return aggregated ``GpuMetrics``."""
        self._stop.set()
        thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(timeout=self._join_timeout_s)
        self._thread = None
        if thread is None or not thread.is_alive():
            self._close_nvml()
        return self.summary()

    def summary(self) -> GpuMetrics:
        """Return current aggregated ``GpuMetrics`` (explicit ``None`` fields when 0 samples)."""
        with self._lock:
            samples = list(self._sm_samples)
            mem_peak = self._mem_peak_mib
            backend = self._backend
        if not samples:
            return GpuMetrics(
                gpu_sm_util_pct=None,
                gpu_sm_util_p95_pct=None,
                gpu_mem_peak_mib=None,
                samples=0,
                backend=None,
            )
        mean_pct = sum(samples) / len(samples)
        p95_pct = _percentile(samples, 95.0)
        return GpuMetrics(
            gpu_sm_util_pct=round(mean_pct, 3),
            gpu_sm_util_p95_pct=round(p95_pct, 3) if p95_pct is not None else None,
            gpu_mem_peak_mib=round(mem_peak, 2) if mem_peak is not None else None,
            samples=len(samples),
            backend=backend,
        )

    def __enter__(self) -> "GpuSampler":
        return self.start()

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.stop()
        return False
