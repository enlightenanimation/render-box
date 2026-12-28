"""Pure NumPy/SciPy resampling, SFZ v2 builder, and creative audio FX engine.

Provides two CLI modes (``resample`` and ``fx_chain``) with deterministic seeded execution,
stdlib WAV (16/24/32-bit PCM) I/O, peak-safe output trimming, and strict JSON reporting:

1. ``resample``:
   - Spectral-flux onset/transient beat slicer with zero-crossing snap and pattern resequencing.
   - Granular cloud / freeze / pitch-shift engine (Hann/Gaussian windows, jitter, density, spray).
   - Vintage varispeed & lo-fi emulations: ``sp1200_12bit`` (26.04 kHz / 12-bit), ``mpc60_12bit``
     (40 kHz / 12-bit), ``tape_stop`` pitch-drop curve, and ``vinyl_wow_flutter`` (wow/flutter +
     surface crackle).
   - Auto-SFZ v2 multi-sample instrument builder with FFT-accelerated YIN F0 pitch estimation,
     rising zero-crossing sustain loop finder, contiguous ``lokey``/``hikey`` mapping, sliced WAVs
     under ``out/samples/``, and ``out/instrument.sfz``.

2. ``fx_chain``:
   - Uniformly partitioned FFT overlap-add convolution reverb with deterministic synthetic IRs
     (``hall``, ``plate``, ``spring``, ``room``).
   - 4-line / 8-line orthogonal Hadamard FDN reverb with pitch-shifted shimmer send.
   - BBD chorus, flanger, and 6-stage cascaded 1st-order all-pass phaser.
   - Channel-bank spectral vocoder (configurable bandpass filter bank + envelope followers).
   - Ring/AM modulation, West-Coast wavefolder (1st-order ADAA + oversampling), and
     bitcrusher/decimator (fractional bit depth + zero-order hold).
   - Tempo-synced ping-pong & reverse delay, and Haas / binaural ITD+ILD+head-shadow panner.

100% cloud-free, zero internal imports, and zero external binary dependencies.
"""

from __future__ import annotations

import json
import math
import re
import sys
import wave
from fractions import Fraction
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import fft, signal

_EPS = 1e-12
_DIVISION_RE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*(\.|t|T)?\s*$")
_NOTE_NAMES = ("C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B")
_CLI_VERBS = ("resample", "fx_chain")
IR_TYPES = ("hall", "plate", "spring", "room")
VINTAGE_PRESETS = ("sp1200_12bit", "mpc60_12bit", "tape_stop", "vinyl_wow_flutter", "varispeed")
_FDN_PRIMES_4_44K = (1117, 1559, 1999, 2503)
_FDN_PRIMES_8_44K = (1013, 1289, 1559, 1871, 2179, 2503, 2861, 3253)


# ---------------------------------------------------------------------------
# Validation, conversion, metering, and stdlib WAV helpers
# ---------------------------------------------------------------------------


def _validate_sr(sr: float) -> float:
    sr_f = float(sr)
    if not math.isfinite(sr_f) or sr_f <= 0.0:
        raise ValueError(f"sample rate must be finite and positive, got {sr!r}")
    return sr_f


def _as_audio_2d(audio: np.ndarray, *, name: str = "audio") -> tuple[np.ndarray, bool]:
    arr = np.asarray(audio, dtype=np.float64)
    if arr.ndim == 1:
        was_1d = True
        out = arr[:, np.newaxis]
    elif arr.ndim == 2:
        was_1d = False
        out = arr
    else:
        raise ValueError(f"{name} must be 1-D (N,) or 2-D (N, C), got shape {arr.shape}")
    if out.shape[1] == 0:
        raise ValueError(f"{name} must have at least one channel")
    if out.size > 0 and not np.all(np.isfinite(out)):
        raise ValueError(f"{name} contains NaN or Inf values")
    return out, was_1d


def _restore_shape(arr_2d: np.ndarray, was_1d: bool) -> np.ndarray:
    return arr_2d[:, 0].copy() if was_1d else arr_2d.copy()


def _db_to_lin(db: float) -> float:
    return float(10.0 ** (float(db) / 20.0))


def _lin_to_db(val: float, floor_db: float = -120.0) -> float:
    if val <= 0.0 or not math.isfinite(val):
        return float(floor_db)
    return float(20.0 * math.log10(val))


def _measure_levels(audio: np.ndarray) -> tuple[float, float]:
    """Return ``(peak_dbfs, rms_dbfs)`` for mono or multi-channel audio."""
    arr, _ = _as_audio_2d(audio)
    if arr.size == 0:
        return -120.0, -120.0
    peak = float(np.max(np.abs(arr)))
    rms = float(np.sqrt(np.mean(arr * arr)))
    return _lin_to_db(peak), _lin_to_db(rms)


def _peak_safe(audio: np.ndarray, ceiling_dbfs: float = -0.5) -> tuple[np.ndarray, float]:
    """Trim signal downward only if peak exceeds ``ceiling_dbfs``; returns ``(audio, trim_db)``."""
    arr, was_1d = _as_audio_2d(audio)
    if arr.size == 0:
        return _restore_shape(arr, was_1d), 0.0
    peak = float(np.max(np.abs(arr)))
    ceil_lin = _db_to_lin(ceiling_dbfs)
    if peak <= ceil_lin or peak <= _EPS:
        return _restore_shape(arr, was_1d), 0.0
    scale = ceil_lin / peak
    return _restore_shape(arr * scale, was_1d), _lin_to_db(scale)


def _division_to_beats(division: str | float) -> float:
    if isinstance(division, (int, float)) and not isinstance(division, bool):
        val = float(division)
        if not math.isfinite(val) or val <= 0.0:
            raise ValueError(f"division must be positive, got {division!r}")
        return val
    m = _DIVISION_RE.match(str(division))
    if not m:
        raise ValueError(f"unsupported note division {division!r}; expected e.g. '1/4', '1/8.', '1/8t'")
    num = float(m.group(1))
    den = float(m.group(2))
    mod = (m.group(3) or "").lower()
    if num <= 0.0 or den <= 0.0:
        raise ValueError(f"division numerator and denominator must be positive, got {division!r}")
    beats = 4.0 * (num / den)
    if mod == ".":
        beats *= 1.5
    elif mod == "t":
        beats *= 2.0 / 3.0
    return beats


def _lp_sos(sr: float, cutoff_hz: float, order: int = 2) -> np.ndarray:
    fc = float(np.clip(cutoff_hz, 10.0, 0.48 * sr))
    return signal.butter(order, fc, btype="lowpass", fs=sr, output="sos")


def _hp_sos(sr: float, cutoff_hz: float, order: int = 2) -> np.ndarray:
    fc = float(np.clip(cutoff_hz, 10.0, 0.48 * sr))
    return signal.butter(order, fc, btype="highpass", fs=sr, output="sos")


def _bp_sos(sr: float, low_hz: float, high_hz: float, order: int = 2) -> np.ndarray:
    lo = float(np.clip(low_hz, 10.0, 0.45 * sr))
    hi = float(np.clip(high_hz, lo * 1.05, 0.48 * sr))
    return signal.butter(order, [lo, hi], btype="bandpass", fs=sr, output="sos")


def _resample_to_len(arr_2d: np.ndarray, target_len: int) -> np.ndarray:
    if target_len <= 0:
        return np.zeros((0, arr_2d.shape[1]), dtype=np.float64)
    n_in = arr_2d.shape[0]
    if n_in == 0:
        return np.zeros((target_len, arr_2d.shape[1]), dtype=np.float64)
    if n_in == target_len:
        return arr_2d.copy()
    if n_in == 1:
        return np.repeat(arr_2d, target_len, axis=0)
    x_in = np.arange(n_in, dtype=np.float64)
    x_out = np.linspace(0.0, float(n_in - 1), target_len, dtype=np.float64)
    out = np.empty((target_len, arr_2d.shape[1]), dtype=np.float64)
    for ch in range(arr_2d.shape[1]):
        out[:, ch] = np.interp(x_out, x_in, arr_2d[:, ch])
    return out


def _resample_rate(arr_2d: np.ndarray, src_sr: float, dst_sr: float) -> np.ndarray:
    if arr_2d.shape[0] == 0 or abs(src_sr - dst_sr) < 1e-6:
        return arr_2d.copy()
    frac = Fraction(float(dst_sr) / float(src_sr)).limit_denominator(500)
    up, down = max(1, frac.numerator), max(1, frac.denominator)
    if up <= 500 and down <= 500 and arr_2d.shape[0] >= 8:
        return np.asarray(signal.resample_poly(arr_2d, up, down, axis=0), dtype=np.float64)
    target_len = max(1, int(round(arr_2d.shape[0] * dst_sr / src_sr)))
    return _resample_to_len(arr_2d, target_len)


def _apply_edge_fade(arr_2d: np.ndarray, fade_samples: int) -> np.ndarray:
    n = arr_2d.shape[0]
    f = min(int(fade_samples), n // 4)
    if f <= 1:
        return arr_2d
    out = arr_2d.copy()
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, f, dtype=np.float64)))
    out[:f] *= ramp[:, np.newaxis]
    out[-f:] *= ramp[::-1, np.newaxis]
    return out


def _hadamard(size: int) -> np.ndarray:
    if size not in (4, 8):
        raise ValueError(f"FDN line count must be 4 or 8, got {size!r}")
    h = np.array([[1.0]], dtype=np.float64)
    while h.shape[0] < size:
        h = np.block([[h, h], [h, -h]])
    return h / math.sqrt(float(size))


def _match_channels(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if a.shape[1] == b.shape[1]:
        return a, b
    if a.shape[1] == 1 and b.shape[1] == 2:
        return np.repeat(a, 2, axis=1), b
    if a.shape[1] == 2 and b.shape[1] == 1:
        return a, np.repeat(b, 2, axis=1)
    n_ch = max(a.shape[1], b.shape[1])
    aa = np.repeat(a[:, :1], n_ch, axis=1) if a.shape[1] == 1 else a[:, :n_ch]
    bb = np.repeat(b[:, :1], n_ch, axis=1) if b.shape[1] == 1 else b[:, :n_ch]
    return aa, bb


def read_wav(path: str | Path) -> tuple[np.ndarray, int]:
    """Read an uncompressed PCM WAV file (8/16/24/32-bit) into float64 in ``[-1, 1]``."""
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
    if n_frames == 0:
        return np.zeros((0, n_channels), dtype=np.float64), sr
    if sampwidth == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif sampwidth == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sampwidth == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        signed = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        signed = np.where(signed & 0x800000, signed - 0x1000000, signed)
        data = signed.astype(np.float64) / 8388608.0
    elif sampwidth == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"unsupported PCM sample width: {sampwidth} bytes")
    arr = data.reshape(n_frames, n_channels)
    return (arr[:, 0] if n_channels == 1 else arr), sr


def write_wav(path: str | Path, audio: np.ndarray, sr: int, bit_depth: int = 24) -> Path:
    """Write float audio in ``[-1, 1]`` to an uncompressed PCM WAV file (16/24/32-bit)."""
    sr_i = int(round(_validate_sr(sr)))
    arr, _ = _as_audio_2d(audio)
    if bit_depth not in (16, 24, 32):
        raise ValueError(f"bit_depth must be 16, 24, or 32, got {bit_depth!r}")
    clipped = np.clip(arr, -1.0, 1.0)
    if bit_depth == 16:
        pcm = np.clip(np.rint(clipped * 32767.0), -32768, 32767).astype("<i2")
        raw = pcm.tobytes()
        sampwidth = 2
    elif bit_depth == 24:
        scaled = np.clip(np.rint(clipped * 8388607.0), -8388608, 8388607).astype("<i4").ravel()
        packed = np.empty((scaled.size, 3), dtype=np.uint8)
        packed[:, 0] = scaled & 0xFF
        packed[:, 1] = (scaled >> 8) & 0xFF
        packed[:, 2] = (scaled >> 16) & 0xFF
        raw = packed.tobytes()
        sampwidth = 3
    else:
        pcm = np.clip(np.rint(clipped * 2147483647.0), -2147483648, 2147483647).astype("<i4")
        raw = pcm.tobytes()
        sampwidth = 4
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(arr.shape[1])
        wf.setsampwidth(sampwidth)
        wf.setframerate(sr_i)
        wf.writeframes(raw)
    return out_path


# ---------------------------------------------------------------------------
# 1A. Onset / transient beat slicer with zero-crossing snap & resequencing
# ---------------------------------------------------------------------------


def _snap_to_zero_crossing(mono: np.ndarray, idx: int, max_window: int) -> int:
    n = mono.shape[0]
    if n < 2:
        return 0
    center = int(np.clip(idx, 0, n - 1))
    lo = max(1, center - max_window)
    hi = min(n - 1, center + max_window)
    if lo >= hi:
        return center
    prev = mono[lo - 1 : hi]
    curr = mono[lo : hi + 1]
    crossings = np.flatnonzero((prev <= 0.0) & (curr > 0.0) | (prev >= 0.0) & (curr < 0.0))
    if crossings.size > 0:
        cand = lo + crossings
        scores = np.abs(mono[cand]) + 0.002 * np.abs(cand - center) / max(1.0, float(max_window))
        best = int(cand[int(np.argmin(scores))])
        if abs(mono[best - 1]) < abs(mono[best]):
            return best - 1
        return best
    window = np.abs(mono[lo : hi + 1])
    return int(lo + int(np.argmin(window)))


def detect_onsets(
    audio: np.ndarray,
    sr: float,
    *,
    hop_ms: float = 10.0,
    frame_ms: float = 25.0,
    threshold: float = 0.25,
    min_slice_ms: float = 60.0,
    snap_zero_crossing: bool = True,
    max_snap_ms: float = 10.0,
    include_start: bool = True,
) -> np.ndarray:
    """Detect transient onsets via log-magnitude spectral flux + RMS rise with zero-crossing snap."""
    sr_f = _validate_sr(sr)
    arr, _ = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return np.zeros(0, dtype=np.int64)
    mono = np.mean(arr, axis=1)
    if float(np.max(np.abs(mono))) <= _EPS:
        return np.array([0], dtype=np.int64) if include_start else np.zeros(0, dtype=np.int64)

    hop = max(16, int(round(max(1.0, float(hop_ms)) * 1e-3 * sr_f)))
    frame = max(hop * 2, 1 << int(math.ceil(math.log2(max(64.0, float(frame_ms) * 1e-3 * sr_f)))))
    if n < frame:
        return np.array([0], dtype=np.int64) if include_start else np.zeros(0, dtype=np.int64)

    win = np.hanning(frame)
    n_frames = 1 + (n - frame) // hop
    if n_frames < 3:
        return np.array([0], dtype=np.int64) if include_start else np.zeros(0, dtype=np.int64)

    indices = np.arange(frame)[np.newaxis, :] + (np.arange(n_frames) * hop)[:, np.newaxis]
    frames = mono[indices]
    mag = np.abs(np.fft.rfft(frames * win[np.newaxis, :], axis=1))
    log_mag = np.log1p(10.0 * mag)
    flux = np.zeros(n_frames, dtype=np.float64)
    flux[1:] = np.sum(np.maximum(0.0, log_mag[1:] - log_mag[:-1]), axis=1)

    rms = np.sqrt(np.mean(frames * frames, axis=1))
    rms_diff = np.zeros(n_frames, dtype=np.float64)
    rms_diff[1:] = np.maximum(0.0, rms[1:] - rms[:-1])

    flux_norm = flux / max(float(np.max(flux)), _EPS)
    rms_norm = rms_diff / max(float(np.max(rms_diff)), _EPS)
    novelty = 0.5 * flux_norm + 0.5 * rms_norm
    if float(np.max(novelty)) > _EPS:
        novelty /= float(np.max(novelty))

    min_dist_frames = max(1, int(round(max(5.0, float(min_slice_ms)) * 1e-3 * sr_f / hop)))
    peaks, _ = signal.find_peaks(novelty, height=float(np.clip(threshold, 0.02, 0.99)), distance=min_dist_frames)
    raw_samples: list[int] = []
    for p in peaks.tolist():
        seg_lo = int(p * hop)
        seg_hi = min(n, seg_lo + frame)
        seg = np.abs(mono[seg_lo:seg_hi])
        local_peak = float(np.max(seg)) if seg.size else 0.0
        if local_peak > _EPS:
            hits = np.flatnonzero(seg >= 0.15 * local_peak)
            raw_samples.append(seg_lo + int(hits[0]) if hits.size else seg_lo + frame // 2)
        else:
            raw_samples.append(seg_lo + frame // 2)

    snap_win = max(4, int(round(max(0.5, float(max_snap_ms)) * 1e-3 * sr_f)))
    min_slice_n = max(16, int(round(max(5.0, float(min_slice_ms)) * 1e-3 * sr_f)))

    candidates: list[int] = [0] if include_start else []
    for s in raw_samples:
        pos = _snap_to_zero_crossing(mono, s, snap_win) if snap_zero_crossing else int(np.clip(s, 0, n - 1))
        if pos >= n - min_slice_n // 2:
            continue
        if candidates and pos - candidates[-1] < min_slice_n:
            continue
        candidates.append(pos)

    if not candidates and include_start:
        candidates = [0]
    return np.asarray(sorted(set(candidates)), dtype=np.int64)


def slice_and_resequence(
    audio: np.ndarray,
    sr: float,
    *,
    pattern: Sequence[int | Mapping[str, Any] | None] | None = None,
    onsets: Sequence[int] | np.ndarray | None = None,
    threshold: float = 0.25,
    min_slice_ms: float = 60.0,
    fade_ms: float = 2.0,
    snap_zero_crossing: bool = True,
    max_snap_ms: float = 10.0,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Slice audio at detected (or supplied) onsets and resequence slices per ``pattern``."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return _restore_shape(arr, was_1d), {"onset_samples": [], "onset_times_s": [], "num_slices": 0, "pattern_used": []}

    if onsets is not None:
        onset_arr = np.asarray(sorted({int(np.clip(x, 0, max(0, n - 1))) for x in onsets}), dtype=np.int64)
        if onset_arr.size == 0:
            onset_arr = np.array([0], dtype=np.int64)
    else:
        onset_arr = detect_onsets(
            arr,
            sr_f,
            threshold=threshold,
            min_slice_ms=min_slice_ms,
            snap_zero_crossing=snap_zero_crossing,
            max_snap_ms=max_snap_ms,
        )

    bounds = onset_arr.tolist() + [n]
    fade_n = max(1, int(round(max(0.0, float(fade_ms)) * 1e-3 * sr_f)))
    slices: list[np.ndarray] = []
    for start, end in zip(bounds[:-1], bounds[1:]):
        if end > start:
            slices.append(arr[start:end].copy())
    if not slices:
        slices = [arr.copy()]

    avg_len = max(1, int(round(sum(s.shape[0] for s in slices) / float(len(slices)))))
    seq: list[int | Mapping[str, Any] | None] = list(pattern) if pattern is not None else list(range(len(slices)))

    out_chunks: list[np.ndarray] = []
    pattern_used: list[dict[str, Any]] = []
    for step in seq:
        if step is None:
            out_chunks.append(np.zeros((avg_len, arr.shape[1]), dtype=np.float64))
            pattern_used.append({"rest": True, "length": avg_len})
            continue
        if isinstance(step, Mapping):
            raw_idx = step.get("index", 0)
            if raw_idx is None:
                rest_len = max(1, int(step.get("length", avg_len)))
                out_chunks.append(np.zeros((rest_len, arr.shape[1]), dtype=np.float64))
                pattern_used.append({"rest": True, "length": rest_len})
                continue
            idx = int(raw_idx) % len(slices)
            reverse = bool(step.get("reverse", False))
            gain = float(step.get("gain", _db_to_lin(float(step.get("gain_db", 0.0)))))
            rate = float(step.get("rate", 1.0))
            if "pitch_semitones" in step:
                rate *= 2.0 ** (float(step["pitch_semitones"]) / 12.0)
        else:
            idx = int(step) % len(slices)
            reverse = False
            gain = 1.0
            rate = 1.0

        seg = slices[idx].copy()
        if rate <= 0.0 or not math.isfinite(rate):
            raise ValueError(f"slice rate must be finite and positive, got {rate!r}")
        if abs(rate - 1.0) > 1e-6:
            seg = _resample_to_len(seg, max(2, int(round(seg.shape[0] / rate))))
        if reverse:
            seg = seg[::-1].copy()
        seg = _apply_edge_fade(seg * gain, fade_n)
        out_chunks.append(seg)
        pattern_used.append({"index": idx, "reverse": reverse, "gain": round(gain, 4), "rate": round(rate, 4)})

    out = np.vstack(out_chunks) if out_chunks else np.zeros((0, arr.shape[1]), dtype=np.float64)
    meta = {
        "onset_samples": [int(x) for x in onset_arr.tolist()],
        "onset_times_s": [round(float(x) / sr_f, 6) for x in onset_arr.tolist()],
        "num_slices": len(slices),
        "slice_lengths": [int(s.shape[0]) for s in slices],
        "pattern_used": pattern_used,
    }
    return _restore_shape(out, was_1d), meta


# ---------------------------------------------------------------------------
# 1B. Granular cloud / freeze / pitch-shift engine
# ---------------------------------------------------------------------------


def _grain_window(length: int, kind: str) -> np.ndarray:
    if kind == "hann":
        return np.asarray(np.hanning(length), dtype=np.float64)
    if kind == "gaussian":
        w = np.asarray(signal.windows.gaussian(length, std=max(1.0, length / 6.0)), dtype=np.float64)
        w = np.maximum(0.0, w - min(float(w[0]), float(w[-1])))
        peak = float(np.max(w))
        return w / peak if peak > _EPS else np.hanning(length)
    raise ValueError(f"unsupported grain window {kind!r}; expected 'hann' or 'gaussian'")


def granular_process(
    audio: np.ndarray,
    sr: float,
    *,
    duration_s: float | None = None,
    grain_ms: float = 60.0,
    density: float = 20.0,
    pitch_semitones: float = 0.0,
    position: float | None = None,
    position_jitter: float = 0.0,
    jitter: float = 0.15,
    spray_ms: float = 20.0,
    window: str = "hann",
    freeze: bool = False,
    freeze_pos: float = 0.5,
    stereo_spread: float = 0.35,
    reverse_prob: float = 0.0,
    amp_jitter: float = 0.0,
    output_channels: int | None = None,
    seed: int = 42,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Synthesize a granular cloud, time-frozen pad, or pitch-shifted grain stream."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n_in, in_ch = arr.shape
    out_ch = int(output_channels) if output_channels is not None else in_ch
    if out_ch not in (1, 2):
        raise ValueError(f"output_channels must be 1 or 2, got {out_ch!r}")
    out_n = int(round(max(0.01, float(duration_s)) * sr_f)) if duration_s is not None else n_in
    if n_in == 0 or out_n == 0:
        return np.zeros((out_n,) if (was_1d and out_ch == 1) else (out_n, out_ch), dtype=np.float64), {
            "grain_count": 0,
            "grain_samples": 0,
            "density_hz": float(density),
            "pitch_ratio": 1.0,
            "window": window,
            "freeze": bool(freeze),
            "seed": int(seed),
        }

    if float(density) <= 0.0 or not math.isfinite(float(density)):
        raise ValueError(f"density must be finite and positive, got {density!r}")
    if float(grain_ms) <= 1.0 or not math.isfinite(float(grain_ms)):
        raise ValueError(f"grain_ms must be > 1.0, got {grain_ms!r}")

    grain_n = max(16, int(round(float(grain_ms) * 1e-3 * sr_f)))
    if grain_n > max(out_n, n_in * 4):
        grain_n = max(16, min(out_n, n_in))
    win = _grain_window(grain_n, str(window).lower())
    pitch_ratio = float(2.0 ** (float(pitch_semitones) / 12.0))
    spray_n = max(0.0, float(spray_ms) * 1e-3 * sr_f)
    hop_n = sr_f / float(density)
    jitter_frac = float(np.clip(jitter, 0.0, 0.9))
    pos_jitter = float(np.clip(position_jitter, 0.0, 0.5))
    rev_p = float(np.clip(reverse_prob, 0.0, 1.0))
    amp_j = float(np.clip(amp_jitter, 0.0, 0.8))
    spread = float(np.clip(stereo_spread, 0.0, 1.0))

    src = arr if in_ch == out_ch else (np.repeat(arr[:, :1], 2, axis=1) if out_ch == 2 else np.mean(arr, axis=1, keepdims=True))
    out_acc = np.zeros((out_n, out_ch), dtype=np.float64)
    win_acc = np.zeros(out_n, dtype=np.float64)
    x_src = np.arange(n_in, dtype=np.float64)
    base_offsets = np.arange(grain_n, dtype=np.float64) * pitch_ratio

    rng = np.random.default_rng(int(seed))
    num_grains = max(1, int(math.ceil(out_n / max(1.0, hop_n)))) + 1
    placed = 0
    for g_idx in range(num_grains):
        nominal_start = g_idx * hop_n - 0.5 * grain_n
        time_off = rng.uniform(-jitter_frac, jitter_frac) * hop_n if jitter_frac > 0.0 else 0.0
        write_start = int(round(nominal_start + time_off))
        if write_start >= out_n:
            continue
        if write_start + grain_n <= 0:
            continue

        if freeze:
            center_frac = float(np.clip(position if position is not None else freeze_pos, 0.0, 1.0))
            read_center = center_frac * float(n_in - 1)
        elif position is not None:
            read_center = float(np.clip(position, 0.0, 1.0)) * float(n_in - 1)
        else:
            frac = float(np.clip((write_start + 0.5 * grain_n) / max(1.0, float(out_n)), 0.0, 1.0))
            read_center = frac * float(n_in - 1)

        if pos_jitter > 0.0:
            read_center += rng.uniform(-pos_jitter, pos_jitter) * float(n_in - 1)
        if spray_n > 0.0:
            read_center += rng.uniform(-spray_n, spray_n)

        read_span = (grain_n - 1) * pitch_ratio
        read_start = float(np.clip(read_center - 0.5 * read_span, 0.0, max(0.0, float(n_in - 1) - read_span)))
        read_idx = np.clip(read_start + base_offsets, 0.0, float(n_in - 1))

        grain = np.empty((grain_n, out_ch), dtype=np.float64)
        for ch in range(out_ch):
            grain[:, ch] = np.interp(read_idx, x_src, src[:, ch])
        if rev_p > 0.0 and rng.random() < rev_p:
            grain = grain[::-1]

        gain = 1.0 + (rng.uniform(-amp_j, amp_j) if amp_j > 0.0 else 0.0)
        if out_ch == 2 and spread > 0.0:
            pan = rng.uniform(-spread, spread)
            angle = (pan + 1.0) * (math.pi * 0.25)
            grain[:, 0] *= math.cos(angle) * math.sqrt(2.0)
            grain[:, 1] *= math.sin(angle) * math.sqrt(2.0)

        w_lo = max(0, write_start)
        w_hi = min(out_n, write_start + grain_n)
        g_lo = w_lo - write_start
        g_hi = g_lo + (w_hi - w_lo)
        win_seg = win[g_lo:g_hi]
        out_acc[w_lo:w_hi] += grain[g_lo:g_hi] * (win_seg * gain)[:, np.newaxis]
        win_acc[w_lo:w_hi] += win_seg
        placed += 1

    # Normalize gently where windows overlap; avoid blowing up sparse silent gaps.
    norm = np.maximum(win_acc, 0.35)[:, np.newaxis]
    out = out_acc / norm
    meta = {
        "grain_count": placed,
        "grain_samples": int(grain_n),
        "density_hz": float(density),
        "pitch_semitones": float(pitch_semitones),
        "pitch_ratio": round(pitch_ratio, 6),
        "window": str(window).lower(),
        "freeze": bool(freeze),
        "seed": int(seed),
    }
    return (_restore_shape(out, was_1d and out_ch == 1)), meta


# ---------------------------------------------------------------------------
# 1C. Vintage varispeed & lo-fi emulations
# ---------------------------------------------------------------------------


def _quantize_bits(arr_2d: np.ndarray, bits: float) -> np.ndarray:
    levels = max(1.0, (2.0 ** (float(bits) - 1.0)) - 1.0)
    return np.clip(np.round(np.clip(arr_2d, -1.0, 1.0) * levels) / levels, -1.0, 1.0)


def apply_vintage_emulation(
    audio: np.ndarray,
    sr: float,
    preset: str = "sp1200_12bit",
    *,
    semitones: float = 0.0,
    start_frac: float = 0.0,
    curve: float = 1.8,
    wow_rate_hz: float = 0.55,
    wow_depth_ms: float = 2.2,
    flutter_rate_hz: float = 6.5,
    flutter_depth_ms: float = 0.28,
    crackle_density_hz: float = 10.0,
    crackle_level: float = 0.045,
    hiss_level: float = 0.0025,
    seed: int = 1987,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Apply vintage sampler, turntable tape-stop, or vinyl wow/flutter emulation."""
    sr_f = _validate_sr(sr)
    p = str(preset).lower()
    if p not in VINTAGE_PRESETS:
        raise ValueError(f"unsupported vintage preset {preset!r}; expected one of {VINTAGE_PRESETS}")
    arr, was_1d = _as_audio_2d(audio)
    n, n_ch = arr.shape
    if n == 0:
        return _restore_shape(arr, was_1d), {"preset": p}

    if p == "sp1200_12bit":
        target_sr = 26040.0
        down = _resample_rate(arr, sr_f, target_sr) if sr_f > target_sr else arr.copy()
        if abs(semitones) > 1e-6:
            ratio = 2.0 ** (float(semitones) / 12.0)
            down = _resample_to_len(down, max(2, int(round(down.shape[0] / ratio))))
        quant = _quantize_bits(down, 12.0)
        up = _resample_to_len(_resample_rate(quant, target_sr if sr_f > target_sr else sr_f, sr_f), n)
        cutoff = min(11500.0, 0.44 * sr_f)
        if cutoff < 0.46 * sr_f:
            up = signal.sosfilt(_lp_sos(sr_f, cutoff, order=3), up, axis=0)
        return _restore_shape(up, was_1d), {"preset": p, "target_sr_hz": target_sr, "bit_depth": 12, "cutoff_hz": round(cutoff, 1)}

    if p == "mpc60_12bit":
        target_sr = 40000.0
        down = _resample_rate(arr, sr_f, target_sr) if sr_f > target_sr else arr.copy()
        if abs(semitones) > 1e-6:
            ratio = 2.0 ** (float(semitones) / 12.0)
            down = _resample_to_len(down, max(2, int(round(down.shape[0] / ratio))))
        sat = np.tanh(1.18 * down) / math.tanh(1.18)
        quant = _quantize_bits(sat, 12.0)
        up = _resample_to_len(_resample_rate(quant, target_sr if sr_f > target_sr else sr_f, sr_f), n)
        cutoff = min(17500.0, 0.44 * sr_f)
        if cutoff < 0.46 * sr_f:
            up = signal.sosfilt(_lp_sos(sr_f, cutoff, order=2), up, axis=0)
        return _restore_shape(up, was_1d), {"preset": p, "target_sr_hz": target_sr, "bit_depth": 12, "cutoff_hz": round(cutoff, 1)}

    if p == "tape_stop":
        start_n = int(np.clip(round(float(start_frac) * n), 0, max(0, n - 2)))
        out = arr.copy()
        span = n - start_n
        if span >= 2:
            u = np.linspace(0.0, 1.0, span, dtype=np.float64)
            speed = np.power(np.maximum(0.0, 1.0 - u), max(0.3, float(curve)))
            phase = float(start_n) + np.cumsum(speed)
            phase = np.clip(phase, 0.0, float(n - 1))
            x_idx = np.arange(n, dtype=np.float64)
            for ch in range(n_ch):
                out[start_n:, ch] = np.interp(phase, x_idx, arr[:, ch])
            fade_n = min(max(4, int(round(0.015 * sr_f))), span // 3)
            if fade_n > 1:
                ramp = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_n, dtype=np.float64)))
                out[-fade_n:] *= ramp[:, np.newaxis]
        return _restore_shape(out, was_1d), {"preset": p, "start_sample": start_n, "curve": float(curve)}

    if p == "varispeed":
        ratio = float(2.0 ** (float(semitones) / 12.0))
        out = _resample_to_len(arr, max(2, int(round(n / ratio))))
        return _restore_shape(out, was_1d), {"preset": p, "semitones": float(semitones), "ratio": round(ratio, 6)}

    # vinyl_wow_flutter
    t = np.arange(n, dtype=np.float64) / sr_f
    wow_n = max(0.0, float(wow_depth_ms)) * 1e-3 * sr_f
    flut_n = max(0.0, float(flutter_depth_ms)) * 1e-3 * sr_f
    rng = np.random.default_rng(int(seed))
    ph_w = float(rng.uniform(0.0, 2.0 * math.pi))
    ph_f = float(rng.uniform(0.0, 2.0 * math.pi))
    base_d = wow_n + flut_n + 1.0
    delay_n = base_d + wow_n * np.sin(2.0 * math.pi * float(wow_rate_hz) * t + ph_w) + flut_n * np.sin(
        2.0 * math.pi * float(flutter_rate_hz) * t + ph_f
    )
    read_idx = np.clip(np.arange(n, dtype=np.float64) - delay_n, 0.0, float(n - 1))
    x_idx = np.arange(n, dtype=np.float64)
    out = np.empty_like(arr)
    for ch in range(n_ch):
        out[:, ch] = np.interp(read_idx, x_idx, arr[:, ch])

    # Warm vinyl bandwidth shaping.
    out = signal.sosfilt(_hp_sos(sr_f, min(35.0, 0.2 * sr_f), order=2), out, axis=0)
    out = signal.sosfilt(_lp_sos(sr_f, min(14000.0, 0.44 * sr_f), order=2), out, axis=0)

    # Subtle deterministic vinyl hiss + crackle micro-impulses.
    crackle_count = 0
    if float(hiss_level) > 0.0:
        hiss = rng.standard_normal((n, n_ch))
        hiss = signal.sosfilt(_bp_sos(sr_f, 300.0, min(9000.0, 0.42 * sr_f), order=1), hiss, axis=0)
        hiss_rms = float(np.sqrt(np.mean(hiss * hiss))) + _EPS
        out += hiss * (float(hiss_level) / hiss_rms)
    if float(crackle_level) > 0.0 and float(crackle_density_hz) > 0.0:
        n_ticks = max(0, int(round((n / sr_f) * float(crackle_density_hz))))
        if n_ticks > 0:
            tick_len = max(4, int(round(0.0012 * sr_f)))
            env = np.exp(-np.arange(tick_len, dtype=np.float64) / max(1.0, tick_len * 0.22))
            for _ in range(n_ticks):
                pos = int(rng.integers(0, max(1, n - tick_len)))
                amp = float(rng.uniform(0.25, 1.0)) * float(crackle_level) * float(rng.choice((-1.0, 1.0)))
                spike = np.zeros(tick_len, dtype=np.float64)
                spike[0] = amp
                spike[1:] = amp * 0.35 * env[1:] * rng.standard_normal(tick_len - 1)
                out[pos : pos + tick_len] += spike[:, np.newaxis]
                crackle_count += 1
    return _restore_shape(out, was_1d), {
        "preset": p,
        "wow_rate_hz": float(wow_rate_hz),
        "flutter_rate_hz": float(flutter_rate_hz),
        "crackle_ticks": crackle_count,
        "seed": int(seed),
    }


# ---------------------------------------------------------------------------
# 1D. Auto-SFZ v2 multi-sample instrument builder (YIN F0 + sustain loop)
# ---------------------------------------------------------------------------


def hz_to_midi(freq_hz: float) -> int:
    return int(np.clip(round(69.0 + 12.0 * math.log2(max(float(freq_hz), _EPS) / 440.0)), 0, 127))


def midi_to_name(note: int) -> str:
    n = int(np.clip(note, 0, 127))
    return f"{_NOTE_NAMES[n % 12]}{(n // 12) - 1}"


def estimate_f0_yin(
    audio: np.ndarray,
    sr: float,
    *,
    fmin_hz: float = 55.0,
    fmax_hz: float = 1800.0,
    threshold: float = 0.15,
) -> tuple[float | None, float]:
    """FFT-accelerated YIN F0 estimator returning ``(f0_hz, confidence)``."""
    sr_f = _validate_sr(sr)
    arr, _ = _as_audio_2d(audio)
    mono = np.mean(arr, axis=1)
    n = mono.shape[0]
    if n < 32 or float(np.sqrt(np.mean(mono * mono))) < 1e-5:
        return None, 0.0

    # Focus on steady sustain segment when clip is long enough.
    if n >= int(0.18 * sr_f):
        s0 = int(0.15 * n)
        s1 = int(0.90 * n)
        seg = mono[s0:s1]
    else:
        seg = mono
    seg = seg - float(np.mean(seg))
    max_seg = min(seg.shape[0], int(0.25 * sr_f))
    if max_seg < 32:
        return None, 0.0
    seg = seg[:max_seg]

    lag_min = max(2, int(math.floor(sr_f / max(float(fmax_hz), 1.0))))
    lag_max = min(int(math.ceil(sr_f / max(float(fmin_hz), 1.0))), max_seg // 2 - 1)
    if lag_max <= lag_min + 2:
        return None, 0.0
    w = max_seg - lag_max

    # d(tau) = sum_{j=0}^{w-1} (x[j] - x[j+tau])^2 via FFT cross-correlation.
    n_fft = int(fft.next_fast_len(max_seg + w))
    x0 = seg[:w]
    f_x = fft.rfft(seg, n=n_fft)
    f_x0 = fft.rfft(x0, n=n_fft)
    acf = fft.irfft(f_x * np.conj(f_x0), n=n_fft)[: lag_max + 1]

    sq = seg * seg
    csum = np.concatenate(([0.0], np.cumsum(sq)))
    e0 = float(csum[w])
    taus = np.arange(lag_max + 1, dtype=np.int64)
    e_tau = csum[taus + w] - csum[taus]
    diff = np.maximum(0.0, e0 + e_tau - 2.0 * acf)

    # Cumulative mean normalized difference function (CMNDF).
    cmndf = np.ones(lag_max + 1, dtype=np.float64)
    running = np.cumsum(diff[1:])
    idx = np.arange(1, lag_max + 1, dtype=np.float64)
    denom = running / idx
    cmndf[1:] = np.where(denom > _EPS, diff[1:] / np.maximum(denom, _EPS), 1.0)

    # Pick first local minimum below threshold; fall back to global minimum in search band.
    chosen: int | None = None
    for tau in range(lag_min, lag_max):
        if cmndf[tau] < float(threshold) and cmndf[tau] <= cmndf[tau - 1] and cmndf[tau] <= cmndf[tau + 1]:
            chosen = tau
            break
    if chosen is None:
        chosen = lag_min + int(np.argmin(cmndf[lag_min : lag_max + 1]))

    # Parabolic interpolation around chosen lag.
    refined = float(chosen)
    if 0 < chosen < lag_max:
        y0, y1, y2 = float(cmndf[chosen - 1]), float(cmndf[chosen]), float(cmndf[chosen + 1])
        denom_p = y0 - 2.0 * y1 + y2
        if abs(denom_p) > _EPS:
            delta = 0.5 * (y0 - y2) / denom_p
            refined = float(np.clip(chosen + np.clip(delta, -0.5, 0.5), float(lag_min), float(lag_max)))

    f0_hz = sr_f / refined
    conf = float(np.clip(1.0 - float(cmndf[chosen]), 0.0, 1.0))
    return float(f0_hz), conf


def find_sustain_loop(
    audio: np.ndarray,
    sr: float,
    f0_hz: float | None = None,
    *,
    start_frac: float = 0.25,
    end_frac: float = 0.90,
    min_loop_ms: float = 40.0,
) -> dict[str, Any]:
    """Find click-minimal rising zero-crossing sustain loop points ``(loop_start, loop_end)``."""
    sr_f = _validate_sr(sr)
    arr, _ = _as_audio_2d(audio)
    n = arr.shape[0]
    if n < 8:
        return {"loop_start": 0, "loop_end": max(0, n - 1), "seam_jump": 0.0, "loop_length": n}

    mono = np.mean(arr, axis=1)
    s0 = int(np.clip(round(n * float(start_frac)), 1, max(1, n - 4)))
    s1 = int(np.clip(round(n * float(end_frac)), s0 + 2, n - 2))
    min_len = max(4, min(int(round(max(10.0, float(min_loop_ms)) * 1e-3 * sr_f)), max(4, (s1 - s0) // 2)))

    # Rising zero crossings match both amplitude (~0) and phase (+slope).
    cross = np.flatnonzero((mono[s0 - 1 : s1] <= 0.0) & (mono[s0 : s1 + 1] > 0.0)) + s0
    if cross.size < 2:
        ls = s0
        le = max(ls + 1, s1)
        jump = float(np.max(np.abs(arr[ls] - arr[le])))
        return {"loop_start": int(ls), "loop_end": int(le), "seam_jump": jump, "loop_length": int(le - ls + 1)}

    start_cap = cross[cross <= (s1 - min_len)]
    if start_cap.size == 0:
        start_cands = cross[:1]
    else:
        # Pick up to 8 rising crossings near the start of sustain with smallest |x[i]|.
        pool = start_cap[: min(start_cap.size, 24)]
        order = np.argsort(np.abs(mono[pool]))[: min(8, pool.size)]
        start_cands = pool[order]

    period_n = (sr_f / f0_hz) if (f0_hz is not None and f0_hz > 10.0) else None
    best_ls = int(start_cands[0])
    best_le = int(cross[-1] - 1) if cross[-1] > best_ls + 1 else int(cross[-1])
    best_score = float("inf")

    for ls_np in start_cands:
        ls = int(ls_np)
        end_cross = cross[cross >= ls + min_len]
        if end_cross.size == 0:
            continue
        if period_n is not None and period_n >= 4.0:
            # Prefer integer number of periods close to the late sustain region.
            target_len = max(float(min_len), float(end_cross[-1] - ls))
            n_periods = max(1, int(round(target_len / period_n)))
            desired_end = ls + n_periods * period_n
            near = end_cross[np.abs(end_cross - desired_end) <= max(6.0, 2.0 * period_n)]
            if near.size == 0:
                near = end_cross[-min(16, end_cross.size) :]
        else:
            near = end_cross[-min(24, end_cross.size) :]

        for ec_np in near:
            # In SFZ, playback runs ... -> arr[loop_end] -> arr[loop_start] -> ...
            le = int(ec_np) - 1
            if le <= ls + 2:
                continue
            amp_jump = float(np.max(np.abs(arr[ls] - arr[le])))
            slope_a = float(mono[ls + 1] - mono[ls]) if ls + 1 < n else 0.0
            slope_b = float(mono[le + 1] - mono[le]) if le + 1 < n else 0.0
            score = amp_jump + 0.5 * abs(slope_a - slope_b)
            if score < best_score:
                best_score = score
                best_ls = ls
                best_le = le

    seam_jump = float(np.max(np.abs(arr[best_ls] - arr[best_le])))
    return {
        "loop_start": int(best_ls),
        "loop_end": int(best_le),
        "seam_jump": seam_jump,
        "loop_length": int(best_le - best_ls + 1),
    }


def _apply_loop_xfade(arr_2d: np.ndarray, loop_start: int, loop_end: int, xfade_n: int) -> np.ndarray:
    """Blend a short cosine crossfade into ``[loop_end - xfade_n + 1 .. loop_end]`` so looping is seamless."""
    n = arr_2d.shape[0]
    xf = min(int(xfade_n), (loop_end - loop_start) // 4, loop_start)
    if xf < 4 or loop_end >= n or loop_start < xf:
        return arr_2d
    out = arr_2d.copy()
    alpha = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, xf, dtype=np.float64)))[:, np.newaxis]
    pre_start = out[loop_start - xf : loop_start]
    tail = out[loop_end - xf + 1 : loop_end + 1]
    out[loop_end - xf + 1 : loop_end + 1] = (1.0 - alpha) * tail + alpha * pre_start
    return out


def build_sfz_instrument(
    samples: Sequence[tuple[str, np.ndarray]],
    sr: int,
    out_dir: Path,
    *,
    sfz_filename: str = "instrument.sfz",
    samples_subdir: str = "samples",
    bit_depth: int = 24,
    fmin_hz: float = 55.0,
    fmax_hz: float = 1800.0,
    loop_xfade_ms: float = 4.0,
    attack_s: float = 0.005,
    release_s: float = 0.25,
    ceiling_dbfs: float = -0.5,
) -> dict[str, Any]:
    """Write sliced WAV samples and a valid SFZ v2 manifest with YIN pitch & sustain loops."""
    if not samples:
        raise ValueError("SFZ builder requires at least one sample")
    sr_f = _validate_sr(sr)
    samples_dir = out_dir / samples_subdir
    samples_dir.mkdir(parents=True, exist_ok=True)
    xfade_n = max(0, int(round(max(0.0, float(loop_xfade_ms)) * 1e-3 * sr_f)))

    records: list[dict[str, Any]] = []
    for idx, (label, raw_audio) in enumerate(samples):
        arr, _ = _as_audio_2d(raw_audio)
        arr, _ = _peak_safe(arr, ceiling_dbfs=ceiling_dbfs)
        f0_hz, conf = estimate_f0_yin(arr, sr_f, fmin_hz=fmin_hz, fmax_hz=fmax_hz)
        keycenter = hz_to_midi(f0_hz) if f0_hz is not None else 60
        loop_info = find_sustain_loop(arr, sr_f, f0_hz=f0_hz)
        ls, le = loop_info["loop_start"], loop_info["loop_end"]

        # Apply subtle tail crossfade only when raw seam jump is noticeable.
        if loop_info["seam_jump"] > 0.005 and xfade_n >= 4:
            arr = _apply_loop_xfade(arr, ls, le, xfade_n)
            loop_info["seam_jump"] = float(np.max(np.abs(arr[ls] - arr[le])))

        clean_lbl = re.sub(r"[^A-Za-z0-9_-]+", "_", str(label)).strip("_-") or f"s{idx:02d}"
        fname = f"sample_{idx:02d}_{clean_lbl}_{midi_to_name(keycenter)}.wav"
        wav_path = write_wav(samples_dir / fname, arr, sr, bit_depth=bit_depth)

        # Re-measure seam jump directly on quantized written WAV bytes for exact truth.
        written, _ = read_wav(wav_path)
        w2, _ = _as_audio_2d(written)
        written_seam = float(np.max(np.abs(w2[ls] - w2[le]))) if le < w2.shape[0] else 0.0
        records.append({
            "index": idx,
            "label": str(label),
            "sample": fname,
            "rel_path": f"{samples_subdir}/{fname}",
            "pitch_keycenter": int(keycenter),
            "note_name": midi_to_name(keycenter),
            "f0_hz": round(float(f0_hz), 3) if f0_hz is not None else None,
            "f0_confidence": round(float(conf), 4),
            "loop_mode": "loop_continuous",
            "loop_start": int(ls),
            "loop_end": int(le),
            "loop_seam_jump": round(written_seam, 6),
            "frames": int(w2.shape[0]),
            "bytes": int(wav_path.stat().st_size),
        })

    # Group by keycenter so unique pitches partition [0, 127] and duplicates split velocity layers.
    by_key: dict[int, list[dict[str, Any]]] = {}
    for rec in records:
        by_key.setdefault(rec["pitch_keycenter"], []).append(rec)
    sorted_keys = sorted(by_key.keys())

    key_ranges: dict[int, tuple[int, int]] = {}
    for i, key in enumerate(sorted_keys):
        lo = 0 if i == 0 else ((sorted_keys[i - 1] + key) // 2) + 1
        hi = 127 if i == len(sorted_keys) - 1 else (key + sorted_keys[i + 1]) // 2
        key_ranges[key] = (lo, hi)

    lines = [
        "// Generated SFZ v2 multi-sample instrument",
        "<control>",
        f"default_path={samples_subdir}/",
        "",
        "<global>",
        f"ampeg_attack={float(attack_s):.4f}",
        f"ampeg_release={float(release_s):.4f}",
        "loop_mode=loop_continuous",
        "",
        "<group>",
        "group_label=multisample",
        "",
    ]

    ordered_regions: list[dict[str, Any]] = []
    for key in sorted_keys:
        lo_key, hi_key = key_ranges[key]
        group = by_key[key]
        n_vel = len(group)
        for v_idx, rec in enumerate(group):
            lo_vel = 1 if v_idx == 0 else int(round(v_idx * 127.0 / n_vel)) + 1
            hi_vel = 127 if v_idx == n_vel - 1 else int(round((v_idx + 1) * 127.0 / n_vel))
            rec["lokey"] = int(lo_key)
            rec["hikey"] = int(hi_key)
            rec["lovel"] = int(lo_vel)
            rec["hivel"] = int(hi_vel)
            lines.extend([
                "<region>",
                f"sample={rec['sample']}",
                f"pitch_keycenter={rec['pitch_keycenter']}",
                f"lokey={rec['lokey']}",
                f"hikey={rec['hikey']}",
                f"lovel={rec['lovel']}",
                f"hivel={rec['hivel']}",
                "loop_mode=loop_continuous",
                f"loop_start={rec['loop_start']}",
                f"loop_end={rec['loop_end']}",
                "",
            ])
            ordered_regions.append(rec)

    sfz_path = out_dir / sfz_filename
    sfz_path.write_text("\n".join(lines), encoding="utf-8")
    jumps = [r["loop_seam_jump"] for r in ordered_regions]
    return {
        "sfz_file": sfz_filename,
        "samples_dir": samples_subdir,
        "region_count": len(ordered_regions),
        "regions": ordered_regions,
        "loop_seam_jump": float(max(jumps)) if jumps else 0.0,
        "mean_loop_seam_jump": float(sum(jumps) / len(jumps)) if jumps else 0.0,
    }


# ---------------------------------------------------------------------------
# 2A. Partitioned FFT overlap-add convolution reverb + synthetic IRs
# ---------------------------------------------------------------------------


def generate_synthetic_ir(
    sr: float,
    ir_type: str = "hall",
    *,
    duration_s: float | None = None,
    decay_s: float | None = None,
    predelay_ms: float | None = None,
    damping: float = 0.5,
    stereo: bool = True,
    seed: int = 42,
) -> np.ndarray:
    """Generate a deterministic synthetic impulse response (``hall``, ``plate``, ``spring``, ``room``)."""
    sr_f = _validate_sr(sr)
    kind = str(ir_type).lower()
    if kind not in IR_TYPES:
        raise ValueError(f"unsupported ir_type {ir_type!r}; expected one of {IR_TYPES}")

    defaults: dict[str, tuple[float, float]] = {
        "hall": (2.2, 24.0),
        "plate": (1.6, 4.0),
        "spring": (1.2, 2.0),
        "room": (0.45, 8.0),
    }
    def_decay, def_pre = defaults[kind]
    rt60 = max(0.05, float(decay_s) if decay_s is not None else def_decay)
    pre_ms = max(0.0, float(predelay_ms) if predelay_ms is not None else def_pre)
    dur = max(0.08, float(duration_s) if duration_s is not None else rt60 * 1.15 + pre_ms * 1e-3)
    n = max(64, int(round(dur * sr_f)))
    pre_n = min(n - 16, max(0, int(round(pre_ms * 1e-3 * sr_f))))
    n_ch = 2 if stereo else 1
    rng = np.random.default_rng(int(seed))
    damp = float(np.clip(damping, 0.0, 0.95))

    tail_len = n - pre_n
    t = np.arange(tail_len, dtype=np.float64) / sr_f
    low_env = np.exp(-6.907755 * t / rt60)
    hi_rt60 = max(0.04, rt60 * (0.28 + 0.5 * (1.0 - damp)))
    hi_env = np.exp(-6.907755 * t / hi_rt60)

    ir = np.zeros((n, n_ch), dtype=np.float64)
    split_hz = min(2200.0, 0.35 * sr_f)
    lp = _lp_sos(sr_f, split_hz, order=2)
    hp = _hp_sos(sr_f, split_hz, order=2)

    for ch in range(n_ch):
        noise = rng.standard_normal(tail_len)
        low_band = signal.sosfilt(lp, noise) * low_env
        hi_band = signal.sosfilt(hp, noise) * hi_env
        body = low_band + hi_band

        if kind == "hall":
            build_n = max(1, int(round(0.035 * sr_f)))
            ramp = np.minimum(1.0, np.arange(tail_len, dtype=np.float64) / float(build_n))
            body *= 0.25 + 0.75 * ramp
            for ms, amp in ((14.0, 0.35), (27.0, 0.28), (41.0, 0.22), (59.0, 0.16), (78.0, 0.12)):
                idx = int(round((ms + (3.1 if ch == 1 else 0.0)) * 1e-3 * sr_f))
                if 0 <= idx < tail_len:
                    body[idx] += amp * (1.0 if ch == 0 or ms > 30.0 else -0.85)
        elif kind == "plate":
            body = signal.sosfilt(_hp_sos(sr_f, min(180.0, 0.2 * sr_f), order=2), body)
            body *= 1.0 + 0.35 * np.exp(-t / 0.04)
            for delay_ms in (7.3, 13.7, 23.1):
                d = max(2, int(round(delay_ms * 1e-3 * sr_f)) + (5 if ch == 1 else 0))
                b = np.zeros(d + 1, dtype=np.float64)
                a = np.zeros(d + 1, dtype=np.float64)
                b[0], b[d], a[0], a[d] = -0.62, 1.0, 1.0, -0.62
                body = signal.lfilter(b, a, body)
        elif kind == "spring":
            body = signal.sosfilt(_bp_sos(sr_f, 350.0, min(4200.0, 0.44 * sr_f), order=2), body)
            chirp_env = np.exp(-3.5 * t / rt60)
            chirp = np.sin(2.0 * math.pi * (420.0 * t + 140.0 * t * t)) * chirp_env * 0.25
            body += chirp * (1.0 if ch == 0 else 0.92)
            for delay_ms, g in ((38.0, 0.55), (53.0, 0.42)):
                d = max(4, int(round(delay_ms * 1e-3 * sr_f)) + (7 if ch == 1 else 0))
                b = np.zeros(d + 1, dtype=np.float64)
                a = np.zeros(d + 1, dtype=np.float64)
                b[0], b[d], a[0], a[d] = -g, 1.0, 1.0, -g
                body = signal.lfilter(b, a, body)
        else:  # room
            for ms, amp in ((6.0, 0.55), (11.5, 0.40), (19.0, 0.30), (26.5, 0.22)):
                idx = int(round((ms + (1.7 if ch == 1 else 0.0)) * 1e-3 * sr_f))
                if 0 <= idx < tail_len:
                    body[idx] += amp

        fade_n = min(max(8, int(round(0.03 * sr_f))), tail_len // 4)
        body[-fade_n:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_n, dtype=np.float64)))
        ir[pre_n:, ch] = body

    energy = float(np.max(np.sqrt(np.sum(ir * ir, axis=0))))
    if energy > _EPS:
        ir *= 0.5 / energy
    return ir if stereo else ir[:, 0]


def fft_partitioned_convolve(
    audio: np.ndarray,
    ir: np.ndarray,
    *,
    block_size: int = 1024,
    wet: float = 0.35,
    dry: float | None = None,
    preserve_length: bool = True,
) -> np.ndarray:
    """Uniformly partitioned FFT overlap-add convolution (exact linear convolution)."""
    arr, was_1d = _as_audio_2d(audio)
    h_arr, h_was_1d = _as_audio_2d(ir, name="ir")
    arr, h_arr = _match_channels(arr, h_arr)
    n_in, n_ch = arr.shape
    n_ir = h_arr.shape[0]
    wet_f = float(np.clip(wet, 0.0, 1.0))
    dry_f = (1.0 - wet_f) if dry is None else float(dry)
    if n_in == 0 or n_ir == 0:
        out_len = n_in if preserve_length else max(0, n_in + n_ir - 1)
        out = np.zeros((out_len, n_ch), dtype=np.float64)
        if n_in > 0:
            out[:n_in] = dry_f * arr
        return _restore_shape(out, was_1d and h_was_1d)

    b = max(64, int(block_size))
    if n_ir < b:
        b = max(16, 1 << int(math.ceil(math.log2(max(16, n_ir)))))
    n_fft = 2 * b
    n_parts = int(math.ceil(n_ir / float(b)))
    n_blocks = int(math.ceil(n_in / float(b)))
    total_conv_len = n_in + n_ir - 1
    # Process input blocks plus trailing silent blocks to flush the IR tail cleanly.
    total_blocks = n_blocks if preserve_length else (n_blocks + n_parts)
    out_buf = np.zeros((max(total_conv_len, total_blocks * b + n_fft), n_ch), dtype=np.float64)

    # Precompute partitioned IR spectra per channel: shape (n_parts, n_bins, n_ch).
    n_bins = n_fft // 2 + 1
    h_spec = np.zeros((n_parts, n_bins, n_ch), dtype=np.complex128)
    for p in range(n_parts):
        seg = h_arr[p * b : min(n_ir, (p + 1) * b)]
        h_spec[p] = np.fft.rfft(seg, n=n_fft, axis=0)

    x_ring: list[np.ndarray] = []
    for m in range(total_blocks):
        if m < n_blocks:
            blk = arr[m * b : min(n_in, (m + 1) * b)]
            x_fft = np.fft.rfft(blk, n=n_fft, axis=0)
        else:
            x_fft = np.zeros((n_bins, n_ch), dtype=np.complex128)
        x_ring.append(x_fft)
        if len(x_ring) > n_parts:
            x_ring.pop(0)

        acc = np.zeros((n_bins, n_ch), dtype=np.complex128)
        ring_len = len(x_ring)
        for p in range(ring_len):
            acc += x_ring[ring_len - 1 - p] * h_spec[p]
        y_blk = np.fft.irfft(acc, n=n_fft, axis=0)
        pos = m * b
        out_buf[pos : pos + n_fft] += y_blk

    out_len = n_in if preserve_length else total_conv_len
    wet_sig = out_buf[:out_len]
    dry_sig = np.zeros((out_len, n_ch), dtype=np.float64)
    dry_sig[:n_in] = arr[:out_len]
    out = dry_f * dry_sig + wet_f * wet_sig
    return _restore_shape(out, was_1d and h_was_1d)


# ---------------------------------------------------------------------------
# 2B. Hadamard FDN shimmer reverb
# ---------------------------------------------------------------------------


def _pitch_shift_block_grain(buf: np.ndarray, pos: int, n_block: int, ratio: float, grain_n: int) -> np.ndarray:
    """Simple causal dual-tap Hann-windowed pitch shifter reading backward from ``pos``."""
    out = np.zeros(n_block, dtype=np.float64)
    if buf.size == 0 or abs(ratio - 1.0) < 1e-4:
        return out
    t = np.arange(n_block, dtype=np.float64)
    span = float(max(64, grain_n))
    for half in (0.0, 0.5):
        ph = ((pos + t) * abs(ratio - 1.0) / span + half) % 1.0
        win = 0.5 * (1.0 - np.cos(2.0 * math.pi * ph))
        delay = (1.0 - ph) * span if ratio > 1.0 else ph * span
        read = np.clip((pos + t) - delay, 0.0, float(buf.size - 1))
        out += np.interp(read, np.arange(buf.size, dtype=np.float64), buf) * win
    return out


def fdn_shimmer_reverb(
    audio: np.ndarray,
    sr: float,
    *,
    lines: int = 8,
    decay_s: float = 2.5,
    damping: float = 0.45,
    shimmer: float = 0.35,
    shimmer_semitones: float = 12.0,
    wet: float = 0.35,
    predelay_ms: float = 12.0,
) -> np.ndarray:
    """4-line or 8-line orthogonal Hadamard FDN reverb with bounded pitch-shifted shimmer send."""
    sr_f = _validate_sr(sr)
    n_lines = int(lines)
    if n_lines not in (4, 8):
        raise ValueError(f"FDN lines must be 4 or 8, got {lines!r}")
    rt60 = max(0.08, float(decay_s))
    damp = float(np.clip(damping, 0.0, 0.9))
    shim = float(np.clip(shimmer, 0.0, 1.0))
    wet_f = float(np.clip(wet, 0.0, 1.0))

    arr, was_1d = _as_audio_2d(audio)
    n, n_ch = arr.shape
    if n == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    base_primes = _FDN_PRIMES_4_44K if n_lines == 4 else _FDN_PRIMES_8_44K
    scale = sr_f / 44100.0
    delays = [max(32, int(round(p * scale))) for p in base_primes]
    min_d = min(delays)
    block = max(16, min(min_d, 256))
    h_mat = _hadamard(n_lines)
    gains = np.array([min(0.992, 10.0 ** (-3.0 * d / (sr_f * rt60))) for d in delays], dtype=np.float64)

    pre_n = min(max(0, n - 1), max(0, int(round(max(0.0, float(predelay_ms)) * 1e-3 * sr_f))))
    src_in = np.zeros_like(arr)
    if pre_n < n:
        src_in[pre_n:] = arr[: n - pre_n]

    mono_in = np.mean(src_in, axis=1)
    # Input injection signs decorrelate stereo channels across FDN lines.
    in_signs = np.array([1.0 if i % 2 == 0 else -1.0 for i in range(n_lines)], dtype=np.float64)
    in_scale = 1.0 / math.sqrt(float(n_lines))

    tank = np.zeros((n + block, n_lines), dtype=np.float64)
    shimmer_bus = np.zeros(n + block, dtype=np.float64)
    lp_state = np.zeros(n_lines, dtype=np.float64)
    lp_b = np.array([1.0 - damp], dtype=np.float64)
    lp_a = np.array([1.0, -damp], dtype=np.float64)

    shim_ratio = float(2.0 ** (float(shimmer_semitones) / 12.0))
    shim_grain_n = max(128, int(round(0.065 * sr_f)))
    shim_hp = _hp_sos(sr_f, min(320.0, 0.25 * sr_f), order=2)
    shim_lp = _lp_sos(sr_f, min(9500.0, 0.44 * sr_f), order=2)
    shim_hp_zi = np.zeros((shim_hp.shape[0], 2), dtype=np.float64)
    shim_lp_zi = np.zeros((shim_lp.shape[0], 2), dtype=np.float64)

    wet_out = np.zeros((n, max(2, n_ch) if n_ch == 2 else 1), dtype=np.float64)
    shim_fb_gain = 0.65 * shim
    l_idx = [i for i in range(n_lines) if i % 2 == 0]
    r_idx = [i for i in range(n_lines) if i % 2 == 1]

    for start in range(0, n, block):
        end = min(n, start + block)
        span = end - start
        delayed = np.zeros((span, n_lines), dtype=np.float64)
        for i, d in enumerate(delays):
            r_start = start - d
            r_end = r_start + span
            if r_end <= 0:
                continue
            lo = max(0, r_start)
            dst_off = lo - r_start
            delayed[dst_off:, i] = tank[lo:r_end, i]

        # Per-line 1-pole lowpass damping with continuous state.
        damped = np.empty_like(delayed)
        for i in range(n_lines):
            y_lp, zi_out = signal.lfilter(lp_b, lp_a, delayed[:, i], zi=np.array([lp_state[i]]))
            lp_state[i] = float(zi_out[0])
            damped[:, i] = y_lp * gains[i]

        mixed = damped @ h_mat.T
        mono_blk = mono_in[start:end]
        tank_tap = 0.5 * (np.mean(damped[:, l_idx], axis=1) - np.mean(damped[:, r_idx], axis=1))
        shimmer_bus[start:end] = tank_tap

        if shim > 0.0 and start > shim_grain_n // 2:
            sh = _pitch_shift_block_grain(shimmer_bus[:end], start, span, shim_ratio, shim_grain_n)
            sh, shim_hp_zi = signal.sosfilt(shim_hp, sh, zi=shim_hp_zi)
            sh, shim_lp_zi = signal.sosfilt(shim_lp, sh, zi=shim_lp_zi)
        else:
            sh = np.zeros(span, dtype=np.float64)

        inject = (mono_blk + shim_fb_gain * sh)[:, np.newaxis] * (in_signs[np.newaxis, :] * in_scale)
        # Soft saturation inside feedback guarantees strict BIBO stability even with high shimmer.
        tank[start:end] = np.tanh(mixed + inject)

        if wet_out.shape[1] == 2:
            wet_out[start:end, 0] = np.mean(damped[:, l_idx], axis=1) * 1.4
            wet_out[start:end, 1] = np.mean(damped[:, r_idx], axis=1) * 1.4
        else:
            wet_out[start:end, 0] = tank_tap * 1.4

    out = (1.0 - wet_f) * arr + wet_f * wet_out
    return _restore_shape(out, was_1d)


# ---------------------------------------------------------------------------
# 2C. BBD chorus, flanger, and 6-stage all-pass phaser
# ---------------------------------------------------------------------------


def bbd_chorus(
    audio: np.ndarray,
    sr: float,
    *,
    rate_hz: float = 0.8,
    depth_ms: float = 3.5,
    base_delay_ms: float = 12.0,
    voices: int = 2,
    feedback: float = 0.12,
    wet: float = 0.5,
) -> np.ndarray:
    """Warm BBD-style multi-voice modulated chorus with lowpass rolloff and soft saturation."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n, n_ch = arr.shape
    wet_f = float(np.clip(wet, 0.0, 1.0))
    if n == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    n_voices = max(1, min(6, int(voices)))
    base_n = max(8.0, float(base_delay_ms) * 1e-3 * sr_f)
    depth_n = min(base_n * 0.85, max(0.5, float(depth_ms) * 1e-3 * sr_f))
    fb = float(np.clip(feedback, -0.75, 0.75))

    x_idx = np.arange(n, dtype=np.float64)
    t = x_idx / sr_f
    wet_sig = np.zeros_like(arr)
    for ch in range(n_ch):
        ch_acc = np.zeros(n, dtype=np.float64)
        for v in range(n_voices):
            phase = 2.0 * math.pi * (v / float(n_voices)) + (0.5 * math.pi if ch % 2 == 1 else 0.0)
            lfo = np.sin(2.0 * math.pi * float(rate_hz) * t + phase)
            read = np.clip(x_idx - (base_n + depth_n * lfo), 0.0, float(n - 1))
            ch_acc += np.interp(read, x_idx, arr[:, ch])
        ch_acc /= float(n_voices)
        if abs(fb) > 1e-4:
            d_fb = max(4, int(round(base_n)))
            b = np.array([1.0], dtype=np.float64)
            a = np.zeros(d_fb + 1, dtype=np.float64)
            a[0], a[d_fb] = 1.0, -fb
            ch_acc = signal.lfilter(b, a, ch_acc)
        # BBD clock warmth + subtle analog saturation.
        ch_acc = np.tanh(1.15 * ch_acc) / math.tanh(1.15)
        ch_acc = signal.sosfilt(_lp_sos(sr_f, min(5500.0, 0.40 * sr_f), order=2), ch_acc)
        wet_sig[:, ch] = ch_acc

    out = (1.0 - wet_f) * arr + wet_f * wet_sig
    return _restore_shape(out, was_1d)


def flanger(
    audio: np.ndarray,
    sr: float,
    *,
    rate_hz: float = 0.35,
    depth_ms: float = 2.0,
    base_delay_ms: float = 1.5,
    feedback: float = 0.55,
    wet: float = 0.5,
    stereo_phase_deg: float = 90.0,
) -> np.ndarray:
    """Short-delay swept comb flanger with feedback and optional stereo LFO offset."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n, n_ch = arr.shape
    wet_f = float(np.clip(wet, 0.0, 1.0))
    if n == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    base_n = max(4.0, float(base_delay_ms) * 1e-3 * sr_f)
    depth_n = min(base_n * 0.9, max(0.5, float(depth_ms) * 1e-3 * sr_f))
    fb = float(np.clip(feedback, -0.90, 0.90))
    min_d = max(1, int(math.floor(base_n - depth_n)))
    t = np.arange(n, dtype=np.float64) / sr_f
    x_idx = np.arange(n, dtype=np.float64)
    st_rad = math.radians(float(stereo_phase_deg))

    wet_sig = np.zeros_like(arr)
    for ch in range(n_ch):
        phase = st_rad if ch % 2 == 1 else 0.0
        delay_curve = base_n + depth_n * np.sin(2.0 * math.pi * float(rate_hz) * t + phase)
        if abs(fb) <= 1e-5:
            read = np.clip(x_idx - delay_curve, 0.0, float(n - 1))
            wet_sig[:, ch] = np.interp(read, x_idx, arr[:, ch])
        else:
            # Exact block-hop recurrence of size min_d (reads strictly past samples).
            buf = np.zeros(n, dtype=np.float64)
            src = arr[:, ch]
            step = max(1, min_d)
            for start in range(0, n, step):
                end = min(n, start + step)
                idx = x_idx[start:end]
                read = idx - delay_curve[start:end]
                valid = read >= 0.0
                d_val = np.zeros(end - start, dtype=np.float64)
                if np.any(valid):
                    d_val[valid] = np.interp(read[valid], x_idx[:start] if start > 0 else np.zeros(1), buf[:start] if start > 0 else np.zeros(1))
                buf[start:end] = np.clip(src[start:end] + fb * d_val, -4.0, 4.0)
            wet_sig[:, ch] = buf

    out = (1.0 - wet_f) * arr + wet_f * wet_sig
    return _restore_shape(out, was_1d)


def phaser_6stage(
    audio: np.ndarray,
    sr: float,
    *,
    rate_hz: float = 0.5,
    min_freq_hz: float = 200.0,
    max_freq_hz: float = 2400.0,
    feedback: float = 0.45,
    wet: float = 0.5,
    stages: int = 6,
    stereo_phase_deg: float = 90.0,
) -> np.ndarray:
    """6-stage (configurable even count) cascaded 1st-order all-pass phaser with log-freq LFO."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n, n_ch = arr.shape
    wet_f = float(np.clip(wet, 0.0, 1.0))
    if n == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    n_stages = max(2, int(stages))
    f_lo = float(np.clip(min_freq_hz, 30.0, 0.42 * sr_f))
    f_hi = float(np.clip(max_freq_hz, f_lo * 1.1, 0.45 * sr_f))
    fb = float(np.clip(feedback, -0.85, 0.85))
    st_rad = math.radians(float(stereo_phase_deg))
    block = 32
    n_blocks = int(math.ceil(n / float(block)))
    centers = (np.arange(n_blocks, dtype=np.float64) * block + 0.5 * block) / sr_f

    wet_sig = np.zeros_like(arr)
    for ch in range(n_ch):
        phase = st_rad if ch % 2 == 1 else 0.0
        lfo = 0.5 * (1.0 + np.sin(2.0 * math.pi * float(rate_hz) * centers + phase))
        fc_curve = f_lo * np.power(f_hi / f_lo, lfo)
        tan_w = np.tan(math.pi * fc_curve / sr_f)
        a_curve = (tan_w - 1.0) / (tan_w + 1.0)

        zi = np.zeros(n_stages, dtype=np.float64)
        fb_prev = 0.0
        src = arr[:, ch]
        dst = np.zeros(n, dtype=np.float64)
        for bi in range(n_blocks):
            s = bi * block
            e = min(n, s + block)
            a_c = float(np.clip(a_curve[bi], -0.995, 0.995))
            b_ap = np.array([a_c, 1.0], dtype=np.float64)
            a_ap = np.array([1.0, a_c], dtype=np.float64)
            x_blk = src[s:e] + fb * fb_prev
            y_blk = x_blk
            for st in range(n_stages):
                y_blk, zi_out = signal.lfilter(b_ap, a_ap, y_blk, zi=np.array([zi[st]]))
                zi[st] = float(zi_out[0])
            fb_prev = float(np.clip(y_blk[-1], -2.0, 2.0))
            dst[s:e] = y_blk
        wet_sig[:, ch] = dst

    # Mix original + all-pass phase-shifted signal to carve deep moving notches.
    out = (1.0 - 0.5 * wet_f) * arr + (0.5 * wet_f) * wet_sig
    return _restore_shape(out, was_1d)


# ---------------------------------------------------------------------------
# 2D. Channel-bank spectral vocoder
# ---------------------------------------------------------------------------


def _envelope_follow_decimated(rect: np.ndarray, sr: float, attack_ms: float, release_ms: float, dec: int = 16) -> np.ndarray:
    n = rect.shape[0]
    if n == 0:
        return rect.copy()
    step = max(1, min(dec, n // 4 if n >= 4 else 1))
    ctrl = rect[::step]
    ctrl_sr = sr / float(step)
    atk_c = 0.0 if attack_ms <= 0.0 else math.exp(-1.0 / max(1.0, attack_ms * 1e-3 * ctrl_sr))
    rel_c = 0.0 if release_ms <= 0.0 else math.exp(-1.0 / max(1.0, release_ms * 1e-3 * ctrl_sr))
    one_m_atk = 1.0 - atk_c
    one_m_rel = 1.0 - rel_c
    env = 0.0
    out_ctrl = [0.0] * ctrl.size
    for i, val in enumerate(ctrl.tolist()):
        if val > env:
            env = atk_c * env + one_m_atk * val
        else:
            env = rel_c * env + one_m_rel * val
        out_ctrl[i] = env
    if step == 1:
        return np.asarray(out_ctrl, dtype=np.float64)
    x_ctrl = np.arange(len(out_ctrl), dtype=np.float64) * float(step)
    return np.interp(np.arange(n, dtype=np.float64), x_ctrl, np.asarray(out_ctrl, dtype=np.float64))


def _default_vocoder_carrier(n: int, sr: float, base_hz: float = 110.0) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / sr
    sig = np.zeros(n, dtype=np.float64)
    # Rich saw-chord carrier (root, fifth, octave) for clear formant articulation.
    for mult, gain in ((1.0, 0.45), (1.4983, 0.30), (2.0, 0.25)):
        f = float(base_hz) * mult
        ph = (f * t) % 1.0
        sig += gain * (2.0 * ph - 1.0)
    return sig * 0.6


def spectral_vocoder(
    modulator: np.ndarray,
    carrier: np.ndarray | None,
    sr: float,
    *,
    bands: int = 16,
    min_freq_hz: float = 120.0,
    max_freq_hz: float | None = None,
    q: float = 6.0,
    env_attack_ms: float = 4.0,
    env_release_ms: float = 35.0,
    carrier_freq_hz: float = 110.0,
    wet: float = 1.0,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Channel-bank spectral vocoder imparting modulator bandpass envelopes onto carrier."""
    sr_f = _validate_sr(sr)
    mod_arr, was_1d = _as_audio_2d(modulator, name="modulator")
    n = mod_arr.shape[0]
    if n == 0:
        return _restore_shape(mod_arr, was_1d), {"bands": int(bands), "centers_hz": []}

    mod_mono = np.mean(mod_arr, axis=1)
    if carrier is None:
        car_arr = _default_vocoder_carrier(n, sr_f, base_hz=carrier_freq_hz)[:, np.newaxis]
    else:
        car_raw, _ = _as_audio_2d(carrier, name="carrier")
        car_arr = _resample_to_len(car_raw, n) if car_raw.shape[0] != n else car_raw

    n_bands = max(4, min(64, int(bands)))
    f_lo = float(np.clip(min_freq_hz, 40.0, 0.2 * sr_f))
    f_hi = float(np.clip(max_freq_hz if max_freq_hz is not None else 8000.0, f_lo * 2.0, 0.44 * sr_f))
    centers = np.geomspace(f_lo, f_hi, n_bands)
    half_bw_ratio = 1.0 / (2.0 * max(1.0, float(q)))

    n_ch = max(mod_arr.shape[1], car_arr.shape[1])
    if car_arr.shape[1] < n_ch:
        car_arr = np.repeat(car_arr[:, :1], n_ch, axis=1)
    if mod_arr.shape[1] < n_ch:
        mod_arr = np.repeat(mod_arr[:, :1], n_ch, axis=1)

    wet_sig = np.zeros((n, n_ch), dtype=np.float64)
    for fc in centers:
        lo = max(20.0, float(fc) * (1.0 - half_bw_ratio))
        hi = min(0.47 * sr_f, float(fc) * (1.0 + half_bw_ratio))
        if hi <= lo * 1.02:
            continue
        sos = _bp_sos(sr_f, lo, hi, order=2)
        mod_b = signal.sosfilt(sos, mod_mono)
        env = _envelope_follow_decimated(np.abs(mod_b) * math.pi * 0.5, sr_f, env_attack_ms, env_release_ms)
        car_b = signal.sosfilt(sos, car_arr, axis=0)
        wet_sig += car_b * env[:, np.newaxis]

    # Balance vocoder output roughly against modulator RMS while avoiding noise explosion.
    mod_rms = float(np.sqrt(np.mean(mod_mono * mod_mono)))
    wet_rms = float(np.sqrt(np.mean(wet_sig * wet_sig)))
    if mod_rms > 1e-4 and wet_rms > _EPS:
        wet_sig *= min(8.0, mod_rms / wet_rms)

    wet_f = float(np.clip(wet, 0.0, 1.0))
    out = (1.0 - wet_f) * mod_arr + wet_f * wet_sig
    return _restore_shape(out, was_1d and n_ch == 1), {
        "bands": n_bands,
        "centers_hz": [round(float(c), 1) for c in centers.tolist()],
        "q": float(q),
        "internal_carrier": carrier is None,
    }


# ---------------------------------------------------------------------------
# 2E. Ring/AM modulation, West-Coast wavefolder (ADAA), bitcrusher/decimator
# ---------------------------------------------------------------------------


def ring_am_mod(
    audio: np.ndarray,
    sr: float,
    *,
    freq_hz: float = 120.0,
    depth: float = 1.0,
    mode: str = "ring",
    waveform: str = "sine",
    wet: float = 1.0,
) -> np.ndarray:
    """Ring (bipolar) or AM (unipolar) carrier modulation."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return _restore_shape(arr, was_1d)
    m_kind = str(mode).lower()
    if m_kind not in ("ring", "am"):
        raise ValueError(f"mode must be 'ring' or 'am', got {mode!r}")
    w_kind = str(waveform).lower()
    t = np.arange(n, dtype=np.float64) / sr_f
    ph = (float(freq_hz) * t) % 1.0
    if w_kind == "sine":
        carrier = np.sin(2.0 * math.pi * float(freq_hz) * t)
    elif w_kind == "triangle":
        carrier = 2.0 * np.abs(2.0 * (ph - np.floor(ph + 0.5))) - 1.0
    elif w_kind == "square":
        carrier = np.where(ph < 0.5, 1.0, -1.0)
    else:
        raise ValueError(f"unsupported waveform {waveform!r}; expected 'sine', 'triangle', or 'square'")

    d = float(np.clip(depth, 0.0, 1.0))
    mod = carrier if m_kind == "ring" else ((1.0 - d) + d * 0.5 * (1.0 + carrier))
    wet_sig = arr * mod[:, np.newaxis]
    wet_f = float(np.clip(wet, 0.0, 1.0))
    if m_kind == "ring":
        wet_sig = (1.0 - d) * arr + d * wet_sig
    out = (1.0 - wet_f) * arr + wet_f * wet_sig
    return _restore_shape(out, was_1d)


def _adaa1_sine(x: np.ndarray) -> np.ndarray:
    """1st-order ADAA for ``f(u) = sin(u)`` using exact antiderivative ``F1(u) = -cos(u)``."""
    out = np.empty_like(x)
    x_prev = np.concatenate((x[:1], x[:-1]), axis=0)
    dx = x - x_prev
    mid = 0.5 * (x + x_prev)
    small = np.abs(dx) < 1e-5
    safe_dx = np.where(small, 1.0, dx)
    ratio = (np.cos(x_prev) - np.cos(x)) / safe_dx
    out[:] = np.where(small, np.sin(mid), ratio)
    # First sample matches exact instantaneous value to avoid startup offset.
    out[0] = np.sin(x[0])
    return out


def _triangle_fold(u: np.ndarray) -> np.ndarray:
    return (2.0 / math.pi) * np.arcsin(np.sin(u))


def wavefolder(
    audio: np.ndarray,
    sr: float,
    *,
    drive: float = 3.0,
    folds: float = 2.0,
    bias: float = 0.0,
    oversample: int = 4,
    use_adaa: bool = True,
    shape: str = "sine",
    wet: float = 1.0,
) -> np.ndarray:
    """West-Coast wavefolder with oversampling and 1st-order ADAA anti-aliasing."""
    _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return _restore_shape(arr, was_1d)
    os_f = max(1, min(8, int(oversample)))
    gain = float(drive) * max(0.5, float(folds))
    sh = str(shape).lower()
    if sh not in ("sine", "triangle"):
        raise ValueError(f"wavefolder shape must be 'sine' or 'triangle', got {shape!r}")

    work = signal.resample_poly(arr, os_f, 1, axis=0) if (os_f > 1 and n >= 4) else arr.copy()
    u = work * gain + float(bias)
    if sh == "sine":
        folded = _adaa1_sine(u) if use_adaa else np.sin(u)
    else:
        folded = _triangle_fold(u)
    if os_f > 1 and n >= 4:
        folded = signal.resample_poly(folded, 1, os_f, axis=0)[:n]
        if folded.shape[0] < n:
            folded = np.pad(folded, ((0, n - folded.shape[0]), (0, 0)))

    wet_f = float(np.clip(wet, 0.0, 1.0))
    out = (1.0 - wet_f) * arr + wet_f * folded
    return _restore_shape(out, was_1d)


def bitcrusher_decimate(
    audio: np.ndarray,
    sr: float,
    *,
    bits: float = 8.0,
    downsample_factor: float = 4.0,
    wet: float = 1.0,
    dither: bool = False,
    seed: int = 0,
) -> np.ndarray:
    """Bitcrusher + zero-order-hold sample-rate decimator (supports fractional bits & factor)."""
    _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return _restore_shape(arr, was_1d)
    b = float(np.clip(bits, 1.0, 24.0))
    factor = max(1.0, float(downsample_factor))

    if factor > 1.0:
        idx = np.clip((np.floor(np.arange(n, dtype=np.float64) / factor) * factor).astype(np.int64), 0, n - 1)
        held = arr[idx]
    else:
        held = arr.copy()

    levels = max(1.0, (2.0 ** (b - 1.0)) - 1.0)
    if dither:
        rng = np.random.default_rng(int(seed))
        lsb = 1.0 / levels
        held = held + (rng.uniform(-0.5, 0.5, size=held.shape) + rng.uniform(-0.5, 0.5, size=held.shape)) * lsb
    crushed = np.clip(np.round(np.clip(held, -1.0, 1.0) * levels) / levels, -1.0, 1.0)

    wet_f = float(np.clip(wet, 0.0, 1.0))
    out = (1.0 - wet_f) * arr + wet_f * crushed
    return _restore_shape(out, was_1d)


# ---------------------------------------------------------------------------
# 2F. Tempo-synced ping-pong & reverse delay, Haas / binaural ITD panner
# ---------------------------------------------------------------------------


def tempo_ping_pong_delay(
    audio: np.ndarray,
    sr: float,
    *,
    bpm: float = 120.0,
    division: str | float = "1/8",
    feedback: float = 0.45,
    wet: float = 0.35,
    ping_pong: bool = True,
    damping_hz: float | None = 6000.0,
) -> np.ndarray:
    """Tempo-synced feedback delay with stereo ping-pong bounce and lowpass damping."""
    sr_f = _validate_sr(sr)
    bpm_f = float(bpm)
    if not math.isfinite(bpm_f) or bpm_f <= 0.0:
        raise ValueError(f"bpm must be finite and positive, got {bpm!r}")
    fb = float(np.clip(feedback, -0.95, 0.95))
    wet_f = float(np.clip(wet, 0.0, 1.0))
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    if ping_pong and arr.shape[1] == 1:
        # Place initial mono hit on left channel so bounces alternate L -> R -> L cleanly.
        stereo_in = np.column_stack((arr[:, 0], np.zeros(arr.shape[0], dtype=np.float64)))
        was_1d = False
    else:
        stereo_in = arr

    delay_s = _division_to_beats(division) * (60.0 / bpm_f)
    delay_n = max(1, int(round(delay_s * sr_f)))
    n, n_ch = stereo_in.shape
    damp_sos = _lp_sos(sr_f, float(damping_hz), order=2) if (damping_hz is not None and 0.0 < float(damping_hz) < 0.47 * sr_f) else None

    wet_sig = np.zeros_like(stereo_in)
    use_pp = ping_pong and n_ch == 2
    for start in range(delay_n, n, delay_n):
        end = min(n, start + delay_n)
        span = end - start
        prev_in = stereo_in[start - delay_n : start - delay_n + span]
        prev_fb = wet_sig[start - delay_n : start - delay_n + span]
        fed = prev_in + fb * (prev_fb[:, ::-1] if use_pp else prev_fb)
        if damp_sos is not None:
            fed = signal.sosfilt(damp_sos, fed, axis=0)
        wet_sig[start:end] = fed

    base = arr if (arr.shape[1] == stereo_in.shape[1]) else np.repeat(arr[:, :1], stereo_in.shape[1], axis=1)
    out = (1.0 - wet_f) * base + wet_f * wet_sig
    return _restore_shape(out, was_1d)


def reverse_delay(
    audio: np.ndarray,
    sr: float,
    *,
    bpm: float = 120.0,
    division: str | float = "1/4",
    feedback: float = 0.4,
    wet: float = 0.4,
    fade_ms: float = 8.0,
    damping_hz: float | None = 6000.0,
) -> np.ndarray:
    """Tempo-synced reverse grain-buffer delay with click-free raised-cosine edges."""
    sr_f = _validate_sr(sr)
    bpm_f = float(bpm)
    if not math.isfinite(bpm_f) or bpm_f <= 0.0:
        raise ValueError(f"bpm must be finite and positive, got {bpm!r}")
    fb = float(np.clip(feedback, -0.92, 0.92))
    wet_f = float(np.clip(wet, 0.0, 1.0))
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    delay_n = max(16, int(round(_division_to_beats(division) * (60.0 / bpm_f) * sr_f)))
    fade_n = max(2, int(round(max(0.5, float(fade_ms)) * 1e-3 * sr_f)))
    damp_sos = _lp_sos(sr_f, float(damping_hz), order=2) if (damping_hz is not None and 0.0 < float(damping_hz) < 0.47 * sr_f) else None

    wet_sig = np.zeros_like(arr)
    for start in range(delay_n, n, delay_n):
        end = min(n, start + delay_n)
        span = end - start
        prev_in = arr[start - delay_n : start - delay_n + span][::-1]
        prev_fb = wet_sig[start - delay_n : start - delay_n + span][::-1]
        blk = _apply_edge_fade(prev_in + fb * prev_fb, fade_n)
        if damp_sos is not None:
            blk = signal.sosfilt(damp_sos, blk, axis=0)
        wet_sig[start:end] = blk

    out = (1.0 - wet_f) * arr + wet_f * wet_sig
    return _restore_shape(out, was_1d)


def _fractional_delay_fft(sig: np.ndarray, delay_samples: float) -> np.ndarray:
    """Exact linear-phase fractional sample delay via zero-padded FFT shift."""
    n = sig.shape[0]
    if n == 0 or abs(delay_samples) < 1e-9:
        return sig.copy()
    pad = max(16, int(math.ceil(abs(delay_samples))) + 16)
    n_fft = int(fft.next_fast_len(n + pad))
    freqs = np.fft.rfftfreq(n_fft)
    phase = np.exp(-2j * math.pi * freqs * float(delay_samples))
    return np.fft.irfft(np.fft.rfft(sig, n=n_fft) * phase, n=n_fft)[:n]


def haas_itd_panner(
    audio: np.ndarray,
    sr: float,
    *,
    pan: float = 0.0,
    max_itd_ms: float = 0.65,
    ild_db: float = 4.5,
    head_shadow_hz: float = 3500.0,
    haas_mode: bool = False,
    haas_delay_ms: float = 12.0,
) -> np.ndarray:
    """Binaural ITD + ILD + head-shadow panner (or precedence-effect Haas widener)."""
    sr_f = _validate_sr(sr)
    arr, _ = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return np.zeros((0, 2), dtype=np.float64)
    p = float(np.clip(pan, -1.0, 1.0))
    mag = abs(p)
    if arr.shape[1] == 1:
        left = arr[:, 0].copy()
        right = arr[:, 0].copy()
    else:
        left = arr[:, 0].copy()
        right = arr[:, 1].copy()

    delay_ms = mag * (max(0.5, float(haas_delay_ms)) if haas_mode else max(0.0, float(max_itd_ms)))
    delay_n = delay_ms * 1e-3 * sr_f
    atten = _db_to_lin(-max(0.0, float(ild_db)) * mag)
    shadow_fc = max(500.0, float(head_shadow_hz))
    shadow_sos = _lp_sos(sr_f, shadow_fc, order=1)

    if p > 0.0:
        # Source on right: delay, attenuate, and gently shadow left ear.
        left = _fractional_delay_fft(left, delay_n) * atten
        left = (1.0 - 0.5 * mag) * left + (0.5 * mag) * signal.sosfilt(shadow_sos, left)
    elif p < 0.0:
        # Source on left: delay, attenuate, and gently shadow right ear.
        right = _fractional_delay_fft(right, delay_n) * atten
        right = (1.0 - 0.5 * mag) * right + (0.5 * mag) * signal.sosfilt(shadow_sos, right)

    return np.column_stack((left, right))


# ---------------------------------------------------------------------------
# CLI helpers & stage dispatch
# ---------------------------------------------------------------------------


def _safe_out_filename(raw: Any, default: str) -> str:
    if raw is None:
        return default
    name = str(raw).strip()
    if not name or "/" in name or "\\" in name or name in (".", "..") or name.startswith("."):
        raise ValueError(f"output filename must be a plain filename inside out_dir, got {raw!r}")
    return name


def _resolve_audio_path(raw_path: Any, spec_dir: Path) -> Path:
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ValueError(f"audio path must be a non-empty string, got {raw_path!r}")
    candidate = Path(raw_path)
    if candidate.is_absolute():
        if not candidate.is_file():
            raise FileNotFoundError(f"audio file not found: {candidate}")
        return candidate
    cwd_path = Path.cwd() / candidate
    if cwd_path.is_file():
        return cwd_path
    rel_path = spec_dir / candidate
    if rel_path.is_file():
        return rel_path
    raise FileNotFoundError(f"audio file not found: {raw_path}")


def _json_safe(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, np.ndarray):
        return _json_safe(value.tolist())
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, (float, np.floating)):
        fv = float(value)
        return fv if math.isfinite(fv) else None
    return value


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _run_fx_stage(audio: np.ndarray, sr: float, stage: Mapping[str, Any], spec_dir: Path) -> tuple[np.ndarray, dict[str, Any]]:
    kind = str(stage.get("type") or stage.get("fx") or "").lower().strip()
    if not kind:
        raise ValueError("FX stage requires 'type' field")
    wet = float(stage.get("wet", stage.get("mix", 0.5)))

    if kind in ("convolution", "conv_reverb", "ir_reverb"):
        ir_type = str(stage.get("ir_type", "hall"))
        ir_raw = stage.get("ir_audio")
        if ir_raw is not None:
            ir_sig, ir_sr = read_wav(_resolve_audio_path(ir_raw, spec_dir))
            if ir_sr != int(round(sr)):
                ir_2d, _ = _as_audio_2d(ir_sig)
                ir_sig = _resample_rate(ir_2d, float(ir_sr), sr)
        else:
            ir_sig = generate_synthetic_ir(
                sr,
                ir_type=ir_type,
                duration_s=stage.get("duration_s"),
                decay_s=stage.get("decay_s"),
                predelay_ms=stage.get("predelay_ms"),
                damping=float(stage.get("damping", 0.5)),
                stereo=bool(stage.get("stereo", True)),
                seed=int(stage.get("seed", 42)),
            )
        out = fft_partitioned_convolve(
            audio,
            ir_sig,
            block_size=int(stage.get("block_size", 1024)),
            wet=wet,
            dry=stage.get("dry"),
            preserve_length=bool(stage.get("preserve_length", True)),
        )
        return out, {"type": "conv_reverb", "ir_type": ir_type if ir_raw is None else "file", "wet": wet}

    if kind in ("shimmer", "fdn", "fdn_shimmer"):
        out = fdn_shimmer_reverb(
            audio,
            sr,
            lines=int(stage.get("lines", 8)),
            decay_s=float(stage.get("decay_s", 2.5)),
            damping=float(stage.get("damping", 0.45)),
            shimmer=float(stage.get("shimmer", 0.35)),
            shimmer_semitones=float(stage.get("shimmer_semitones", 12.0)),
            wet=wet,
            predelay_ms=float(stage.get("predelay_ms", 12.0)),
        )
        return out, {"type": "fdn_shimmer", "lines": int(stage.get("lines", 8)), "wet": wet}

    if kind in ("chorus", "bbd_chorus"):
        out = bbd_chorus(
            audio,
            sr,
            rate_hz=float(stage.get("rate_hz", 0.8)),
            depth_ms=float(stage.get("depth_ms", 3.5)),
            base_delay_ms=float(stage.get("base_delay_ms", 12.0)),
            voices=int(stage.get("voices", 2)),
            feedback=float(stage.get("feedback", 0.12)),
            wet=wet,
        )
        return out, {"type": "bbd_chorus", "voices": int(stage.get("voices", 2)), "wet": wet}

    if kind == "flanger":
        out = flanger(
            audio,
            sr,
            rate_hz=float(stage.get("rate_hz", 0.35)),
            depth_ms=float(stage.get("depth_ms", 2.0)),
            base_delay_ms=float(stage.get("base_delay_ms", 1.5)),
            feedback=float(stage.get("feedback", 0.55)),
            wet=wet,
            stereo_phase_deg=float(stage.get("stereo_phase_deg", 90.0)),
        )
        return out, {"type": "flanger", "wet": wet}

    if kind in ("phaser", "phaser_6stage"):
        out = phaser_6stage(
            audio,
            sr,
            rate_hz=float(stage.get("rate_hz", 0.5)),
            min_freq_hz=float(stage.get("min_freq_hz", 200.0)),
            max_freq_hz=float(stage.get("max_freq_hz", 2400.0)),
            feedback=float(stage.get("feedback", 0.45)),
            wet=wet,
            stages=int(stage.get("stages", 6)),
            stereo_phase_deg=float(stage.get("stereo_phase_deg", 90.0)),
        )
        return out, {"type": "phaser_6stage", "stages": int(stage.get("stages", 6)), "wet": wet}

    if kind == "vocoder":
        carrier_sig: np.ndarray | None = None
        if stage.get("carrier") is not None:
            carrier_sig, car_sr = read_wav(_resolve_audio_path(stage["carrier"], spec_dir))
            if car_sr != int(round(sr)):
                c2, _ = _as_audio_2d(carrier_sig)
                carrier_sig = _resample_rate(c2, float(car_sr), sr)
        out, meta = spectral_vocoder(
            audio,
            carrier_sig,
            sr,
            bands=int(stage.get("bands", 16)),
            min_freq_hz=float(stage.get("min_freq_hz", 120.0)),
            max_freq_hz=stage.get("max_freq_hz"),
            q=float(stage.get("q", 6.0)),
            env_attack_ms=float(stage.get("env_attack_ms", 4.0)),
            env_release_ms=float(stage.get("env_release_ms", 35.0)),
            carrier_freq_hz=float(stage.get("carrier_freq_hz", 110.0)),
            wet=float(stage.get("wet", 1.0)),
        )
        return out, {"type": "vocoder", "bands": meta["bands"], "wet": float(stage.get("wet", 1.0))}

    if kind in ("ring_mod", "am_mod", "ring_am"):
        mod_mode = "am" if kind == "am_mod" else str(stage.get("mode", "ring"))
        out = ring_am_mod(
            audio,
            sr,
            freq_hz=float(stage.get("freq_hz", 120.0)),
            depth=float(stage.get("depth", 1.0)),
            mode=mod_mode,
            waveform=str(stage.get("waveform", "sine")),
            wet=float(stage.get("wet", 1.0)),
        )
        return out, {"type": f"{mod_mode}_mod", "freq_hz": float(stage.get("freq_hz", 120.0)), "wet": float(stage.get("wet", 1.0))}

    if kind == "wavefolder":
        out = wavefolder(
            audio,
            sr,
            drive=float(stage.get("drive", 3.0)),
            folds=float(stage.get("folds", 2.0)),
            bias=float(stage.get("bias", 0.0)),
            oversample=int(stage.get("oversample", 4)),
            use_adaa=bool(stage.get("use_adaa", True)),
            shape=str(stage.get("shape", "sine")),
            wet=float(stage.get("wet", 1.0)),
        )
        return out, {"type": "wavefolder", "drive": float(stage.get("drive", 3.0)), "wet": float(stage.get("wet", 1.0))}

    if kind in ("bitcrusher", "decimator"):
        out = bitcrusher_decimate(
            audio,
            sr,
            bits=float(stage.get("bits", 8.0)),
            downsample_factor=float(stage.get("downsample_factor", 4.0)),
            wet=float(stage.get("wet", 1.0)),
            dither=bool(stage.get("dither", False)),
            seed=int(stage.get("seed", 0)),
        )
        return out, {"type": "bitcrusher", "bits": float(stage.get("bits", 8.0)), "wet": float(stage.get("wet", 1.0))}

    if kind in ("ping_pong_delay", "delay"):
        out = tempo_ping_pong_delay(
            audio,
            sr,
            bpm=float(stage.get("bpm", 120.0)),
            division=stage.get("division", "1/8"),
            feedback=float(stage.get("feedback", 0.45)),
            wet=wet,
            ping_pong=bool(stage.get("ping_pong", kind == "ping_pong_delay")),
            damping_hz=stage.get("damping_hz", 6000.0),
        )
        return out, {"type": "ping_pong_delay", "division": str(stage.get("division", "1/8")), "wet": wet}

    if kind == "reverse_delay":
        out = reverse_delay(
            audio,
            sr,
            bpm=float(stage.get("bpm", 120.0)),
            division=stage.get("division", "1/4"),
            feedback=float(stage.get("feedback", 0.4)),
            wet=wet,
            fade_ms=float(stage.get("fade_ms", 8.0)),
            damping_hz=stage.get("damping_hz", 6000.0),
        )
        return out, {"type": "reverse_delay", "division": str(stage.get("division", "1/4")), "wet": wet}

    if kind in ("haas", "itd_pan", "haas_panner", "haas_itd_panner"):
        out = haas_itd_panner(
            audio,
            sr,
            pan=float(stage.get("pan", 0.0)),
            max_itd_ms=float(stage.get("max_itd_ms", 0.65)),
            ild_db=float(stage.get("ild_db", 4.5)),
            head_shadow_hz=float(stage.get("head_shadow_hz", 3500.0)),
            haas_mode=bool(stage.get("haas_mode", kind == "haas")),
            haas_delay_ms=float(stage.get("haas_delay_ms", 12.0)),
        )
        return out, {"type": "haas_itd_panner", "pan": float(stage.get("pan", 0.0)), "haas_mode": bool(stage.get("haas_mode", kind == "haas"))}

    raise ValueError(f"unsupported FX stage type {kind!r}")


def _cli_resample(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    ceiling_dbfs = float(spec.get("ceiling_dbfs", -0.5))

    raw_samples_list = spec.get("samples")
    if "audio" in spec:
        audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
        source_label = str(spec["audio"])
    elif isinstance(raw_samples_list, list) and raw_samples_list:
        first = raw_samples_list[0]
        first_path = first["audio"] if isinstance(first, Mapping) else first
        audio, sr = read_wav(_resolve_audio_path(first_path, spec_dir))
        source_label = str(first_path)
    else:
        raise ValueError("resample spec requires 'audio' WAV path (or non-empty 'samples' list)")

    sr_f = float(sr)
    op = str(spec.get("operation", "")).lower().strip()
    ops_report: list[dict[str, Any]] = []
    cur = audio.copy()
    slice_meta: dict[str, Any] | None = None

    slice_cfg = spec.get("slice") or spec.get("slicer")
    if op == "slice" or isinstance(slice_cfg, Mapping):
        cfg = slice_cfg if isinstance(slice_cfg, Mapping) else spec
        cur, slice_meta = slice_and_resequence(
            cur,
            sr_f,
            pattern=cfg.get("pattern"),
            onsets=cfg.get("onsets"),
            threshold=float(cfg.get("threshold", 0.25)),
            min_slice_ms=float(cfg.get("min_slice_ms", 60.0)),
            fade_ms=float(cfg.get("fade_ms", 2.0)),
            snap_zero_crossing=bool(cfg.get("snap_zero_crossing", True)),
            max_snap_ms=float(cfg.get("max_snap_ms", 10.0)),
        )
        ops_report.append({"op": "slice", **slice_meta})

    gran_cfg = spec.get("granular")
    if op == "granular" or isinstance(gran_cfg, Mapping):
        cfg = gran_cfg if isinstance(gran_cfg, Mapping) else spec
        cur, g_meta = granular_process(
            cur,
            sr_f,
            duration_s=cfg.get("duration_s"),
            grain_ms=float(cfg.get("grain_ms", 60.0)),
            density=float(cfg.get("density", 20.0)),
            pitch_semitones=float(cfg.get("pitch_semitones", 0.0)),
            position=cfg.get("position"),
            position_jitter=float(cfg.get("position_jitter", 0.0)),
            jitter=float(cfg.get("jitter", 0.15)),
            spray_ms=float(cfg.get("spray_ms", 20.0)),
            window=str(cfg.get("window", "hann")),
            freeze=bool(cfg.get("freeze", False)),
            freeze_pos=float(cfg.get("freeze_pos", 0.5)),
            stereo_spread=float(cfg.get("stereo_spread", 0.35)),
            reverse_prob=float(cfg.get("reverse_prob", 0.0)),
            amp_jitter=float(cfg.get("amp_jitter", 0.0)),
            output_channels=cfg.get("output_channels"),
            seed=int(cfg.get("seed", 42)),
        )
        ops_report.append({"op": "granular", **g_meta})

    vin_cfg = spec.get("vintage")
    if op == "vintage" or isinstance(vin_cfg, Mapping):
        cfg = vin_cfg if isinstance(vin_cfg, Mapping) else spec
        cur, v_meta = apply_vintage_emulation(
            cur,
            sr_f,
            preset=str(cfg.get("preset", "sp1200_12bit")),
            semitones=float(cfg.get("semitones", 0.0)),
            start_frac=float(cfg.get("start_frac", 0.0)),
            curve=float(cfg.get("curve", 1.8)),
            wow_rate_hz=float(cfg.get("wow_rate_hz", 0.55)),
            wow_depth_ms=float(cfg.get("wow_depth_ms", 2.2)),
            flutter_rate_hz=float(cfg.get("flutter_rate_hz", 6.5)),
            flutter_depth_ms=float(cfg.get("flutter_depth_ms", 0.28)),
            crackle_density_hz=float(cfg.get("crackle_density_hz", 10.0)),
            crackle_level=float(cfg.get("crackle_level", 0.045)),
            hiss_level=float(cfg.get("hiss_level", 0.0025)),
            seed=int(cfg.get("seed", 1987)),
        )
        ops_report.append({"op": "vintage", **v_meta})

    sfz_cfg = spec.get("sfz")
    sfz_report: dict[str, Any] | None = None
    want_sfz = op == "sfz" or bool(spec.get("build_sfz", False)) or isinstance(sfz_cfg, Mapping) or bool(raw_samples_list)
    if want_sfz:
        cfg = sfz_cfg if isinstance(sfz_cfg, Mapping) else {}
        named_samples: list[tuple[str, np.ndarray]] = []
        if isinstance(raw_samples_list, list) and raw_samples_list:
            for idx, item in enumerate(raw_samples_list):
                if isinstance(item, Mapping):
                    p = _resolve_audio_path(item["audio"], spec_dir)
                    lbl = str(item.get("label") or p.stem)
                else:
                    p = _resolve_audio_path(item, spec_dir)
                    lbl = p.stem
                s_aud, s_sr = read_wav(p)
                if s_sr != sr:
                    s2, _ = _as_audio_2d(s_aud)
                    s_aud = _resample_rate(s2, float(s_sr), sr_f)
                named_samples.append((lbl or f"s{idx:02d}", s_aud))
        else:
            auto_slice = bool(cfg.get("auto_slice", True))
            arr_s, _ = _as_audio_2d(audio)
            if auto_slice:
                onsets = detect_onsets(
                    arr_s,
                    sr_f,
                    threshold=float(cfg.get("threshold", 0.25)),
                    min_slice_ms=float(cfg.get("min_slice_ms", 120.0)),
                )
                bounds = onsets.tolist() + [arr_s.shape[0]]
                for idx, (st, en) in enumerate(zip(bounds[:-1], bounds[1:])):
                    if en - st >= max(64, int(0.08 * sr_f)):
                        named_samples.append((f"slice{idx:02d}", arr_s[st:en]))
            if not named_samples:
                named_samples.append(("root", arr_s))

        sfz_report = build_sfz_instrument(
            named_samples,
            sr,
            out_dir,
            sfz_filename=_safe_out_filename(cfg.get("sfz_file"), "instrument.sfz"),
            bit_depth=bit_depth,
            fmin_hz=float(cfg.get("fmin_hz", 55.0)),
            fmax_hz=float(cfg.get("fmax_hz", 1800.0)),
            loop_xfade_ms=float(cfg.get("loop_xfade_ms", 4.0)),
            attack_s=float(cfg.get("attack_s", 0.005)),
            release_s=float(cfg.get("release_s", 0.25)),
            ceiling_dbfs=ceiling_dbfs,
        )
        ops_report.append({
            "op": "sfz",
            "sfz_file": sfz_report["sfz_file"],
            "region_count": sfz_report["region_count"],
            "loop_seam_jump": sfz_report["loop_seam_jump"],
        })

    cur, trim_db = _peak_safe(cur, ceiling_dbfs=ceiling_dbfs)
    out_wav = write_wav(out_dir / wav_name, cur, sr, bit_depth=bit_depth)
    peak_dbfs, rms_dbfs = _measure_levels(cur)
    out2, _ = _as_audio_2d(cur)
    report: dict[str, Any] = {
        "verb": "resample",
        "source": source_label,
        "sample_rate": sr,
        "frames": int(out2.shape[0]),
        "channels": int(out2.shape[1]),
        "duration_s": round(out2.shape[0] / sr_f, 6),
        "operations": ops_report,
        "peak_dbfs": round(peak_dbfs, 4),
        "rms_dbfs": round(rms_dbfs, 4),
        "gain_trim_db": round(trim_db, 4),
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }
    if sfz_report is not None:
        report["sfz"] = sfz_report
        report["loop_seam_jump"] = sfz_report["loop_seam_jump"]
    return report


def _cli_fx_chain(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "audio" not in spec:
        raise ValueError("fx_chain spec requires 'audio' WAV path")
    stages = spec.get("chain")
    if not isinstance(stages, list):
        raise ValueError("fx_chain spec requires a 'chain' list")
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    ceiling_dbfs = float(spec.get("ceiling_dbfs", -0.5))
    wet = float(np.clip(spec.get("wet", 1.0), 0.0, 1.0))
    dry = float(np.clip(spec.get("dry", 1.0 - wet), 0.0, 1.0))

    audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
    cur = audio.copy()
    stage_summaries: list[dict[str, Any]] = []
    for st in stages:
        if not isinstance(st, Mapping):
            raise ValueError("each entry in 'chain' must be an object")
        cur, summary = _run_fx_stage(cur, float(sr), st, spec_dir)
        stage_summaries.append(summary)

    # Apply global wet/dry mix if requested, matching channel counts if FX widened mono->stereo.
    dry_2d, dry_1d = _as_audio_2d(audio)
    wet_2d, wet_1d = _as_audio_2d(cur)
    dry_m, wet_m = _match_channels(dry_2d, wet_2d)
    if wet_m.shape[0] != dry_m.shape[0]:
        out_len = max(wet_m.shape[0], dry_m.shape[0])
        dry_pad = np.zeros((out_len, dry_m.shape[1]), dtype=np.float64)
        wet_pad = np.zeros((out_len, wet_m.shape[1]), dtype=np.float64)
        dry_pad[: dry_m.shape[0]] = dry_m
        wet_pad[: wet_m.shape[0]] = wet_m
        blended = dry * dry_pad + wet * wet_pad
    else:
        blended = dry * dry_m + wet * wet_m
    final = _restore_shape(blended, dry_1d and wet_1d)
    final, trim_db = _peak_safe(final, ceiling_dbfs=ceiling_dbfs)
    out_wav = write_wav(out_dir / wav_name, final, sr, bit_depth=bit_depth)
    peak_dbfs, rms_dbfs = _measure_levels(final)
    out2, _ = _as_audio_2d(final)
    return {
        "verb": "fx_chain",
        "source": str(spec["audio"]),
        "sample_rate": sr,
        "frames": int(out2.shape[0]),
        "channels": int(out2.shape[1]),
        "duration_s": round(out2.shape[0] / float(sr), 6),
        "wet": wet,
        "dry": dry,
        "chain_stages": stage_summaries,
        "peak_dbfs": round(peak_dbfs, 4),
        "rms_dbfs": round(rms_dbfs, 4),
        "gain_trim_db": round(trim_db, 4),
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint: ``audio_resample_fx.py resample|fx_chain <spec.json> <out_dir>``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3 or args[0] not in _CLI_VERBS:
        print(
            f"usage: audio_resample_fx.py <{'|'.join(_CLI_VERBS)}> <spec.json> <out_dir>",
            file=sys.stderr,
        )
        return 2

    verb, spec_arg, out_arg = args
    spec_path = Path(spec_arg)
    out_dir = Path(out_arg)
    try:
        if not spec_path.is_file():
            raise FileNotFoundError(f"spec file not found: {spec_path}")
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if not isinstance(spec, Mapping):
            raise ValueError("spec JSON must be an object")
        out_dir.mkdir(parents=True, exist_ok=True)
        spec_dir = spec_path.resolve().parent
        if verb == "resample":
            report = _cli_resample(spec, spec_dir, out_dir)
        else:
            report = _cli_fx_chain(spec, spec_dir, out_dir)
        _write_json(out_dir / "report.json", report)
    except Exception as exc:
        print(f"audio_resample_fx {verb} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
