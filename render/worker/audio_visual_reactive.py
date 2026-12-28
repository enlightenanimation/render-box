"""Pure NumPy/SciPy audio-reactive curve extractor and headless visualizer/VJ engine.

Provides two cloud-free, zero-extra-dependency modes:
1. ``reactive_curves``: frame-locked extraction of 6-band energy envelopes with
   asymmetric attack/release ballistics and p5-p95 robust normalization, Schmitt-trigger
   onset/kick impulses, autocorrelation BPM/beat/bar-phase tracking, median-filtered STFT
   HPSS (harmonic vs percussive split), spectral centroid/flux/rolloff/flatness, stereo
   width and L/R correlation, RMS loudness, a Harding-style PSE flash-risk advisory
   estimator (> 3 flashes/sec), and ready-to-consume exports for Blender keyframes,
   GLSL/ISF uniforms, Manim/Lottie keyframes, and DMX/OSC cues.
2. ``visualize``: deterministic headless PNG (pure stdlib ``zlib``/``struct`` writer)
   and SVG renderer supporting ``waveform``, ``spectrum_bars``, ``radial_spectrum``,
   ``goniometer``, ``oscilloscope``, ``spectrogram``, ``cymatics`` (Chladni square-plate
   nodal interference driven by audio dominant frequencies/bands), and multi-panel
   ``contact_sheet`` output.

100% cloud-free, zero internal imports, and zero external binary or image-library deps.
"""

from __future__ import annotations

import hashlib
import json
import math
import struct
import sys
import wave
import zlib
from pathlib import Path
from typing import Any, Mapping, Sequence
from xml.sax.saxutils import escape as _xml_escape

import numpy as np
from scipy import ndimage

REACTIVE_BANDS: tuple[tuple[str, float, float], ...] = (
    ("sub", 20.0, 60.0),
    ("bass", 60.0, 250.0),
    ("low_mid", 250.0, 1000.0),
    ("high_mid", 1000.0, 4000.0),
    ("presence", 4000.0, 10000.0),
    ("air", 10000.0, 20000.0),
)

VISUAL_STYLES: tuple[str, ...] = (
    "waveform",
    "spectrum_bars",
    "radial_spectrum",
    "goniometer",
    "oscilloscope",
    "spectrogram",
    "cymatics",
)
ALL_VISUAL_MODES: tuple[str, ...] = (*VISUAL_STYLES, "contact_sheet")

_CLI_VERBS: tuple[str, ...] = ("reactive_curves", "visualize")
_EPS = 1e-12
_PSE_LIMIT_HZ = 3.0

# Theme palette (R, G, B) in 0..255.
_BG_RGB = (11, 14, 20)
_PANEL_BG_RGB = (15, 20, 29)
_GRID_RGB = (30, 39, 56)
_MUTED_RGB = (100, 116, 139)
_TEXT_RGB = (226, 232, 240)
_CYAN_RGB = (56, 189, 248)
_VIOLET_RGB = (167, 139, 250)
_INDIGO_RGB = (129, 140, 248)
_EMERALD_RGB = (52, 211, 153)
_AMBER_RGB = (251, 191, 36)
_ROSE_RGB = (251, 113, 133)
_GOLD_RGB = (253, 224, 71)
_BAND_COLORS: tuple[tuple[int, int, int], ...] = (
    _VIOLET_RGB,
    _INDIGO_RGB,
    _CYAN_RGB,
    _EMERALD_RGB,
    _AMBER_RGB,
    _ROSE_RGB,
)

# Minimal 5x7 uppercase/symbol bitmap glyphs for self-contained headless panel labels.
_FONT_5X7: dict[str, tuple[str, ...]] = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


# ---------------------------------------------------------------------------
# Validation and stdlib WAV I/O
# ---------------------------------------------------------------------------

def _validate_sr(sr: float) -> int:
    sr_f = float(sr)
    if not math.isfinite(sr_f) or sr_f <= 0.0:
        raise ValueError(f"sample rate must be finite and positive, got {sr!r}")
    return int(round(sr_f))


def _validate_fps(fps: float) -> float:
    fps_f = float(fps)
    if not math.isfinite(fps_f) or fps_f <= 0.0:
        raise ValueError(f"fps must be finite and positive, got {fps!r}")
    return fps_f


def _as_audio_2d(audio: np.ndarray, *, name: str = "audio") -> tuple[np.ndarray, int]:
    arr = np.asarray(audio, dtype=np.float64)
    if arr.ndim == 1:
        out = arr[:, np.newaxis]
    elif arr.ndim == 2:
        out = arr
    else:
        raise ValueError(f"{name} must be 1-D (N,) or 2-D (N, C), got shape {arr.shape}")
    if out.shape[1] not in (1, 2):
        raise ValueError(f"{name} must be mono or stereo (1 or 2 channels), got {out.shape[1]}")
    if out.size > 0 and not np.all(np.isfinite(out)):
        raise ValueError(f"{name} contains NaN or Inf values")
    return out, int(out.shape[1])


def read_wav(path: str | Path) -> tuple[np.ndarray, int]:
    """Read an uncompressed PCM WAV file (8/16/24/32-bit) into float64 in ``[-1, 1]``."""
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
    if n_channels not in (1, 2):
        raise ValueError(f"expected mono or stereo WAV, got {n_channels} channels")
    if n_frames == 0:
        return np.zeros((0, n_channels), dtype=np.float64), int(sr)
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
    return (arr[:, 0] if n_channels == 1 else arr), int(sr)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = (max(0, min(255, int(c))) for c in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def _r(val: float, digits: int = 6) -> float:
    f = float(val)
    if not math.isfinite(f):
        return 0.0
    out = round(f, digits)
    return 0.0 if out == 0.0 else out


def _r_list(arr: np.ndarray, digits: int = 6) -> list[float]:
    return [_r(v, digits) for v in np.asarray(arr, dtype=np.float64).ravel()]


# ---------------------------------------------------------------------------
# Pure-DSP building blocks
# ---------------------------------------------------------------------------

def _choose_n_fft(sr: int) -> int:
    if sr >= 32000:
        return 4096
    if sr >= 16000:
        return 2048
    return 1024


def _extract_centered_windows(
    mono: np.ndarray,
    centers: np.ndarray,
    win_len: int,
    chunk_size: int = 256,
) -> tuple[np.ndarray, int]:
    """Yield ``(chunk_start, windows[B, win_len])`` zero-padded around ``centers``."""
    n_samples = int(mono.shape[0])
    n_frames = int(centers.shape[0])
    half = win_len // 2
    padded = np.pad(mono, (half, win_len - half), mode="constant", constant_values=0.0)
    offsets = np.arange(win_len, dtype=np.int64)
    start = 0
    while start < n_frames:
        end = min(n_frames, start + chunk_size)
        c = np.clip(centers[start:end], 0, max(0, n_samples - 1))
        idx = c[:, np.newaxis] + offsets[np.newaxis, :]
        yield start, padded[idx]
        start = end


def _frame_locked_stft_mag(
    mono: np.ndarray,
    sr: int,
    centers: np.ndarray,
    n_fft: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute magnitude STFT ``(n_frames, n_fft//2+1)`` centered at exact sample positions."""
    n_frames = int(centers.shape[0])
    n_bins = n_fft // 2 + 1
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / float(sr))
    if n_frames == 0 or mono.shape[0] == 0:
        return np.zeros((n_frames, n_bins), dtype=np.float64), freqs
    window = np.hanning(n_fft).astype(np.float64)
    win_sum = float(np.sum(window))
    scale = 2.0 / max(win_sum, _EPS)
    mag = np.empty((n_frames, n_bins), dtype=np.float64)
    for start, block in _extract_centered_windows(mono, centers, n_fft, chunk_size=256):
        end = start + block.shape[0]
        spec = np.fft.rfft(block * window[np.newaxis, :], n=n_fft, axis=1)
        m = np.abs(spec) * scale
        m[:, 0] *= 0.5
        if n_fft % 2 == 0:
            m[:, -1] *= 0.5
        mag[start:end] = m
    return mag, freqs


def _apply_attack_release(
    values: np.ndarray,
    fps: float,
    attack_s: float = 0.015,
    release_s: float = 0.120,
) -> np.ndarray:
    """Apply asymmetric one-pole attack/release ballistics across frames."""
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0:
        return arr.copy()
    dt = 1.0 / fps
    a_att = 1.0 if attack_s <= 0.0 else float(1.0 - math.exp(-dt / attack_s))
    a_rel = 1.0 if release_s <= 0.0 else float(1.0 - math.exp(-dt / release_s))
    out = np.empty_like(arr)
    y = 0.0
    for i in range(arr.size):
        x = float(arr[i])
        coeff = a_att if x > y else a_rel
        y += coeff * (x - y)
        out[i] = y
    return out


def _robust_normalize(
    values: np.ndarray,
    *,
    floor_abs: float = 1e-6,
    ref_peak: float = 0.0,
    sparse_fallback: bool = False,
) -> tuple[np.ndarray, dict[str, float]]:
    """Normalize envelope into ``[0.0, 1.0]`` using p5-p95 robust bounds."""
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0:
        return np.zeros((0,), dtype=np.float64), {"p5": 0.0, "p95": 0.0, "max": 0.0}
    arr = np.where(np.isfinite(arr), np.maximum(0.0, arr), 0.0)
    vmax = float(np.max(arr))
    p5 = float(np.percentile(arr, 5.0))
    p95 = float(np.percentile(arr, 95.0))
    eff_floor = max(floor_abs, ref_peak * 1e-3)
    if vmax <= eff_floor:
        return np.zeros_like(arr), {"p5": _r(p5), "p95": _r(p95), "max": _r(vmax)}
    span = p95 - p5
    if sparse_fallback and (p95 <= eff_floor or span <= vmax * 0.05):
        norm = np.clip(arr / max(vmax, _EPS), 0.0, 1.0)
    elif p95 <= eff_floor:
        norm = np.clip(arr / max(vmax, _EPS), 0.0, 1.0)
    elif span <= max(1e-9, p95 * 1e-6):
        norm = np.clip(arr / max(p95, _EPS), 0.0, 1.0)
    else:
        norm = np.clip((arr - p5) / span, 0.0, 1.0)
    return norm, {"p5": _r(p5), "p95": _r(p95), "max": _r(vmax)}


def _schmitt_triggers(
    curve: np.ndarray,
    times_s: np.ndarray,
    *,
    high_thresh: float = 0.55,
    low_thresh: float = 0.25,
    refractory_s: float = 0.16,
    decay_s: float = 0.14,
    fps: float = 30.0,
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    """Detect hysteresis-gated impulses and synthesize a smooth exponential decay envelope."""
    n = int(curve.size)
    triggers = np.zeros(n, dtype=np.float64)
    hit_times: list[float] = []
    if n == 0:
        return triggers, np.zeros(0, dtype=np.float64), hit_times
    armed = True
    last_t = -1e9
    for i in range(n):
        v = float(curve[i])
        t = float(times_s[i])
        if armed and v >= high_thresh and (t - last_t) >= refractory_s:
            triggers[i] = 1.0
            hit_times.append(_r(t))
            armed = False
            last_t = t
        elif (not armed) and v <= low_thresh:
            armed = True
    decay = 0.0 if decay_s <= 0.0 else math.exp(-1.0 / (fps * decay_s))
    env = np.zeros(n, dtype=np.float64)
    level = 0.0
    for i in range(n):
        if triggers[i] > 0.5:
            level = 1.0
        else:
            level *= decay
        env[i] = level
    return triggers, env, hit_times


def _onset_envelope_hi_res(
    mono: np.ndarray,
    sr: int,
    target_hz: float = 100.0,
) -> tuple[np.ndarray, float]:
    """Compute a ~100 Hz half-wave spectral flux onset curve for tempo tracking."""
    n_samples = int(mono.shape[0])
    hop = max(1, int(round(sr / target_hz)))
    env_fps = float(sr) / float(hop)
    n_fft = 1024 if sr >= 16000 else 512
    if n_samples < 32:
        return np.zeros((0,), dtype=np.float64), env_fps
    centers = np.arange(0, n_samples, hop, dtype=np.int64)
    mag, _ = _frame_locked_stft_mag(mono, sr, centers, n_fft)
    log_mag = np.log1p(10.0 * mag)
    diff = np.diff(log_mag, axis=0, prepend=log_mag[:1])
    flux = np.sum(np.maximum(0.0, diff), axis=1)
    # Emphasize sharp transient peaks relative to local floor.
    if flux.size >= 7:
        local = ndimage.uniform_filter1d(flux, size=min(11, flux.size), mode="nearest")
        flux = np.maximum(0.0, flux - 0.85 * local)
    peak = float(np.max(flux)) if flux.size else 0.0
    if peak <= 1e-6:
        return np.zeros_like(flux), env_fps
    return flux / peak, env_fps


def _estimate_tempo_and_phase(
    mono: np.ndarray,
    sr: int,
    times_s: np.ndarray,
    *,
    bpm_override: float | None = None,
    phase_override_s: float | None = None,
    beats_per_bar: int = 4,
    bpm_min: float = 60.0,
    bpm_max: float = 200.0,
) -> dict[str, Any]:
    """Estimate BPM, optimal beat alignment offset, and per-frame beat/bar phases."""
    n_frames = int(times_s.size)
    duration_s = float(mono.shape[0]) / float(sr) if sr > 0 else 0.0
    bpb = int(beats_per_bar)
    if bpb < 1:
        raise ValueError(f"beats_per_bar must be >= 1, got {beats_per_bar!r}")
    if bpm_override is not None:
        bpm_o = float(bpm_override)
        if not math.isfinite(bpm_o) or bpm_o <= 0.0:
            raise ValueError(f"bpm override must be finite and positive, got {bpm_override!r}")

    onset_env, env_fps = _onset_envelope_hi_res(mono, sr, target_hz=100.0)
    energy_present = bool(onset_env.size >= 8 and float(np.max(onset_env)) > 0.0)

    if bpm_override is not None:
        bpm = float(bpm_override)
        confidence = 1.0 if energy_present else 0.0
    elif not energy_present:
        return {
            "bpm": 0.0,
            "bpm_confidence": 0.0,
            "beat_period_s": 0.0,
            "phase_offset_s": 0.0,
            "beats_per_bar": bpb,
            "beat_times_s": [],
            "beat_phase": np.zeros(n_frames, dtype=np.float64),
            "bar_phase": np.zeros(n_frames, dtype=np.float64),
            "beat_index": np.zeros(n_frames, dtype=np.int64),
            "bar_index": np.zeros(n_frames, dtype=np.int64),
        }
    else:
        sig = onset_env - float(np.mean(onset_env))
        n = int(sig.size)
        n_fft = 1 << (2 * n - 1).bit_length()
        spec = np.fft.rfft(sig, n=n_fft)
        acf = np.fft.irfft(spec * np.conj(spec), n=n_fft)[:n]
        zero_lag = float(acf[0])
        if zero_lag <= _EPS:
            bpm = 120.0
            confidence = 0.0
        else:
            acf_norm = acf / zero_lag
            min_lag = max(2, int(math.floor(env_fps * 60.0 / bpm_max)))
            max_lag = min(n - 2, int(math.ceil(env_fps * 60.0 / bpm_min)))
            if max_lag <= min_lag:
                bpm = 120.0
                confidence = 0.0
            else:
                lags = np.arange(min_lag, max_lag + 1, dtype=np.float64)
                bpms = 60.0 * env_fps / lags
                # Gentle log-tempo prior centered at 120 BPM to discourage octave flips.
                prior = np.exp(-0.5 * ((np.log2(bpms / 120.0)) / 1.15) ** 2)
                scores = np.maximum(0.0, acf_norm[min_lag : max_lag + 1]) * prior
                rel_idx = int(np.argmax(scores))
                best_lag = float(min_lag + rel_idx)
                raw_conf = float(np.clip(acf_norm[int(best_lag)], 0.0, 1.0))
                if 0 < rel_idx < scores.size - 1:
                    y0 = float(scores[rel_idx - 1])
                    y1 = float(scores[rel_idx])
                    y2 = float(scores[rel_idx + 1])
                    denom = y0 - 2.0 * y1 + y2
                    if abs(denom) > _EPS:
                        delta = float(np.clip(0.5 * (y0 - y2) / denom, -0.5, 0.5))
                        best_lag += delta
                bpm = float(np.clip(60.0 * env_fps / max(best_lag, 1.0), bpm_min, bpm_max))
                confidence = raw_conf

    period_s = 60.0 / bpm
    if phase_override_s is not None:
        phase_offset_s = float(phase_override_s) % period_s
    elif energy_present:
        # Align beat phase 0.0 directly to the strongest periodic onset comb.
        n_candidates = 100
        offsets = np.linspace(0.0, period_s, n_candidates, endpoint=False)
        env_times = np.arange(onset_env.size, dtype=np.float64) / env_fps
        best_score = -1.0
        best_off = 0.0
        sigma_s = max(0.015, period_s * 0.05)
        k_max = int(math.ceil(duration_s / period_s)) + 1
        k_grid = np.arange(k_max, dtype=np.float64)
        for off in offsets:
            beat_t = off + k_grid * period_s
            beat_t = beat_t[beat_t <= duration_s]
            if beat_t.size == 0:
                continue
            # Sample onset energy with narrow Gaussian kernel around candidate beat times.
            idx = np.rint(beat_t * env_fps).astype(np.int64)
            idx = np.clip(idx, 0, onset_env.size - 1)
            win = max(1, int(round(sigma_s * env_fps)))
            score = 0.0
            for ci in idx:
                lo = max(0, int(ci) - win)
                hi = min(onset_env.size, int(ci) + win + 1)
                dt = env_times[lo:hi] - env_times[int(ci)]
                w = np.exp(-0.5 * (dt / sigma_s) ** 2)
                score += float(np.sum(onset_env[lo:hi] * w))
            score /= float(beat_t.size)
            if score > best_score:
                best_score = score
                best_off = float(off)
        phase_offset_s = best_off
    else:
        phase_offset_s = 0.0

    rel_beats = (times_s - phase_offset_s) / period_s
    beat_phase = np.mod(rel_beats, 1.0)
    bar_phase = np.mod(rel_beats / float(bpb), 1.0)
    beat_index = np.floor(rel_beats + 1e-9).astype(np.int64)
    bar_index = np.floor(rel_beats / float(bpb) + 1e-9).astype(np.int64)

    beat_times: list[float] = []
    t_cur = phase_offset_s
    while t_cur <= duration_s + 1e-9:
        if t_cur >= -1e-9:
            beat_times.append(_r(max(0.0, t_cur)))
        t_cur += period_s

    return {
        "bpm": _r(bpm, 3),
        "bpm_confidence": _r(confidence, 4),
        "beat_period_s": _r(period_s, 6),
        "phase_offset_s": _r(phase_offset_s, 6),
        "beats_per_bar": bpb,
        "beat_times_s": beat_times,
        "beat_phase": beat_phase,
        "bar_phase": bar_phase,
        "beat_index": beat_index,
        "bar_index": bar_index,
    }


def _hpss_energy_split(
    mag: np.ndarray,
    fps: float,
    *,
    power: float = 2.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Median-filtered STFT harmonic/percussive separation returning per-frame energies."""
    n_frames, n_bins = mag.shape
    if n_frames == 0 or n_bins == 0:
        z = np.zeros((n_frames,), dtype=np.float64)
        return z, z, z
    t_win = max(3, min(17, int(round(0.35 * fps)) | 1))
    if t_win > n_frames:
        t_win = max(1, n_frames if n_frames % 2 == 1 else n_frames - 1)
    f_win = max(3, min(17, int(round(n_bins / 128.0)) | 1))
    if f_win > n_bins:
        f_win = max(1, n_bins if n_bins % 2 == 1 else n_bins - 1)
    h_spec = ndimage.median_filter(mag, size=(t_win, 1), mode="nearest") if t_win >= 3 else mag
    p_spec = ndimage.median_filter(mag, size=(1, f_win), mode="nearest") if f_win >= 3 else mag
    hp = np.power(np.maximum(h_spec, 0.0), power)
    pp = np.power(np.maximum(p_spec, 0.0), power)
    denom = hp + pp + _EPS
    mask_h = hp / denom
    mask_p = pp / denom
    h_e = np.sqrt(np.sum((mag * mask_h) ** 2, axis=1))
    p_e = np.sqrt(np.sum((mag * mask_p) ** 2, axis=1))
    total = h_e**2 + p_e**2
    ratio = np.where(total > 1e-12, (h_e**2) / np.maximum(total, _EPS), 0.0)
    return h_e, p_e, np.clip(ratio, 0.0, 1.0)


def estimate_pse_flash_risk(
    luminance_curve: np.ndarray,
    times_s: np.ndarray,
    *,
    trigger_curve: np.ndarray | None = None,
    delta_threshold: float = 0.20,
    limit_hz: float = _PSE_LIMIT_HZ,
) -> dict[str, Any]:
    """Harding-style PSE flash-risk advisory estimator counting rapid flashes (> 3/sec)."""
    lum = np.asarray(luminance_curve, dtype=np.float64)
    ts = np.asarray(times_s, dtype=np.float64)
    n = int(lum.size)
    if n < 2 or ts.size != n:
        return {
            "advisory_only": True,
            "method": "harding_style_transition_proxy",
            "max_flash_rate_hz": 0.0,
            "mean_flash_rate_hz": 0.0,
            "threshold_hz": _r(limit_hz, 3),
            "exceeds_3hz": False,
            "flash_event_count": 0,
            "unsafe_window_count": 0,
            "unsafe_times_s": [],
            "risk_level": "low",
            "recommended_safe_cap_hz": _r(_PSE_LIMIT_HZ, 3),
            "warning": None,
        }

    # Count full upward-then-downward luminance swing pairs exceeding delta_threshold.
    flash_times: list[float] = []
    min_val = float(lum[0])
    max_val = float(lum[0])
    direction = 0  # 0=init, 1=rising, -1=falling
    for i in range(1, n):
        v = float(lum[i])
        t = float(ts[i])
        if direction >= 0:
            if v >= max_val:
                max_val = v
                if direction == 0 and (max_val - min_val) >= delta_threshold:
                    direction = 1
            elif (max_val - v) >= delta_threshold:
                if direction == 1:
                    flash_times.append(t)
                direction = -1
                min_val = v
            elif direction == 0 and v < min_val:
                min_val = v
                max_val = v
        else:
            if v <= min_val:
                min_val = v
            elif (v - min_val) >= delta_threshold:
                direction = 1
                max_val = v

    # Also track explicit strobe/kick trigger pulses if present.
    trig_times: list[float] = []
    if trigger_curve is not None and trigger_curve.size == n:
        trig_times = [float(ts[i]) for i in range(n) if float(trigger_curve[i]) >= 0.5]

    def _max_sliding_rate(events: Sequence[float]) -> tuple[float, list[float]]:
        if not events:
            return 0.0, []
        ev = np.asarray(events, dtype=np.float64)
        max_count = 0
        unsafe_ts: list[float] = []
        left = 0
        for right in range(ev.size):
            # Half-open 1.0 s window [t, t + 1.0) prevents counting both exact endpoints.
            while ev[right] - ev[left] >= 1.0 - 1e-9:
                left += 1
            cnt = right - left + 1
            if cnt > max_count:
                max_count = cnt
            if cnt > limit_hz:
                unsafe_ts.append(_r(float(ev[right]), 4))
        return float(max_count), unsafe_ts

    rate_lum, unsafe_lum = _max_sliding_rate(flash_times)
    rate_trig, unsafe_trig = _max_sliding_rate(trig_times)
    use_trig = rate_trig > rate_lum
    max_rate = max(rate_lum, rate_trig)
    unsafe_times = unsafe_trig if use_trig else unsafe_lum
    duration_s = max(float(ts[-1] - ts[0]), 1.0)
    event_count = len(trig_times) if use_trig else len(flash_times)
    mean_rate = float(event_count) / duration_s
    exceeds = bool(max_rate > limit_hz)
    if exceeds:
        risk_level = "high"
        warning: str | None = (
            f"PSE advisory: estimated flash rate {max_rate:.1f} Hz exceeds "
            f"{limit_hz:.1f} Hz limit; throttle strobe depth or rate before rendering."
        )
    elif max_rate >= 2.5:
        risk_level = "advisory"
        warning = (
            f"PSE advisory: estimated flash rate {max_rate:.1f} Hz is approaching "
            f"the {limit_hz:.1f} Hz safety threshold."
        )
    else:
        risk_level = "low"
        warning = None

    return {
        "advisory_only": True,
        "method": "harding_style_transition_proxy",
        "max_flash_rate_hz": _r(max_rate, 3),
        "mean_flash_rate_hz": _r(mean_rate, 3),
        "threshold_hz": _r(limit_hz, 3),
        "exceeds_3hz": exceeds,
        "flash_event_count": int(event_count),
        "unsafe_window_count": int(len(unsafe_times)),
        "unsafe_times_s": unsafe_times[:64],
        "risk_level": risk_level,
        "recommended_safe_cap_hz": _r(_PSE_LIMIT_HZ, 3),
        "warning": warning,
    }


def _dmx_u8(curve: np.ndarray) -> list[int]:
    return [int(max(0, min(255, int(round(float(v) * 255.0))))) for v in curve]


def extract_reactive_curves(
    audio: np.ndarray,
    sr: int,
    *,
    fps: float = 30.0,
    attack_ms: float = 15.0,
    release_ms: float = 120.0,
    kick_high_thresh: float = 0.55,
    kick_low_thresh: float = 0.25,
    kick_refractory_s: float = 0.14,
    onset_high_thresh: float = 0.50,
    onset_low_thresh: float = 0.20,
    onset_refractory_s: float = 0.10,
    rolloff_percent: float = 0.85,
    bpm_override: float | None = None,
    phase_override_s: float | None = None,
    beats_per_bar: int = 4,
    osc_prefix: str = "/vj",
) -> dict[str, Any]:
    """Extract frame-locked audio-reactive curves and multi-host exports."""
    sr_i = _validate_sr(sr)
    fps_f = _validate_fps(fps)
    arr2, channels = _as_audio_2d(audio)
    n_samples = int(arr2.shape[0])
    duration_s = float(n_samples) / float(sr_i)
    frame_count = int(round(duration_s * fps_f))

    mono = np.mean(arr2, axis=1) if n_samples > 0 else np.zeros((0,), dtype=np.float64)
    times_s = np.arange(frame_count, dtype=np.float64) / fps_f
    centers = (
        np.clip(np.rint(times_s * sr_i).astype(np.int64), 0, max(0, n_samples - 1))
        if frame_count > 0
        else np.zeros((0,), dtype=np.int64)
    )

    n_fft = _choose_n_fft(sr_i)
    mag, freqs = _frame_locked_stft_mag(mono, sr_i, centers, n_fft)
    power = mag * mag
    nyquist = float(sr_i) * 0.5

    # 6-band energy envelopes with asymmetric attack/release + p5-p95 normalization.
    raw_bands: dict[str, np.ndarray] = {}
    band_peaks: list[float] = []
    for idx, (name, lo, hi) in enumerate(REACTIVE_BANDS):
        hi_clamped = min(hi, nyquist)
        if frame_count == 0 or lo >= nyquist:
            raw = np.zeros((frame_count,), dtype=np.float64)
        else:
            if idx == len(REACTIVE_BANDS) - 1:
                mask = (freqs >= lo) & (freqs <= hi_clamped)
            else:
                mask = (freqs >= lo) & (freqs < hi_clamped)
            if not np.any(mask):
                nearest = int(np.argmin(np.abs(freqs - 0.5 * (lo + hi_clamped))))
                raw = mag[:, nearest].copy()
            else:
                raw = np.sqrt(np.sum(power[:, mask], axis=1))
        raw_bands[name] = raw
        if raw.size:
            band_peaks.append(float(np.max(raw)))
    global_band_peak = max(band_peaks, default=0.0)

    attack_s = max(0.0, float(attack_ms) / 1000.0)
    release_s = max(0.0, float(release_ms) / 1000.0)
    bands_norm: dict[str, np.ndarray] = {}
    bands_raw_stats: dict[str, dict[str, float]] = {}
    for name, _, _ in REACTIVE_BANDS:
        env = _apply_attack_release(raw_bands[name], fps_f, attack_s=attack_s, release_s=release_s)
        norm, stats = _robust_normalize(env, floor_abs=1e-6, ref_peak=global_band_peak)
        bands_norm[name] = norm
        bands_raw_stats[name] = stats

    # Spectral descriptors.
    if frame_count == 0:
        mag_sum = np.zeros((0,), dtype=np.float64)
        pow_sum = np.zeros((0,), dtype=np.float64)
        centroid_hz = np.zeros((0,), dtype=np.float64)
        rolloff_hz = np.zeros((0,), dtype=np.float64)
        flatness = np.zeros((0,), dtype=np.float64)
        flux_raw = np.zeros((0,), dtype=np.float64)
        kick_raw = np.zeros((0,), dtype=np.float64)
    else:
        mag_sum = np.sum(mag, axis=1)
        pow_sum = np.sum(power, axis=1)
        centroid_hz = np.where(
            mag_sum > 1e-9,
            np.sum(mag * freqs[np.newaxis, :], axis=1) / np.maximum(mag_sum, _EPS),
            0.0,
        )
        cum_pow = np.cumsum(power, axis=1)
        target_pow = float(np.clip(rolloff_percent, 0.05, 0.999)) * pow_sum
        rolloff_idx = np.argmax(cum_pow >= target_pow[:, np.newaxis], axis=1)
        rolloff_hz = np.where(pow_sum > 1e-12, freqs[rolloff_idx], 0.0)
        # Wiener entropy (geometric / arithmetic mean of power spectrum).
        p_pos = np.maximum(power[:, 1:], 1e-20)
        geo = np.exp(np.mean(np.log(p_pos), axis=1))
        ari = np.mean(p_pos, axis=1)
        flatness = np.where(pow_sum > 1e-12, np.clip(geo / np.maximum(ari, _EPS), 0.0, 1.0), 0.0)
        # Half-wave rectified spectral flux.
        diff_all = np.diff(mag, axis=0, prepend=mag[:1])
        flux_raw = np.sum(np.maximum(0.0, diff_all), axis=1)
        # Kick-band novelty: sub/bass rise + low-frequency flux.
        low_mask = (freqs >= 20.0) & (freqs <= min(180.0, nyquist))
        if np.any(low_mask):
            low_diff = np.diff(mag[:, low_mask], axis=0, prepend=mag[:1, low_mask])
            low_flux = np.sum(np.maximum(0.0, low_diff), axis=1)
        else:
            low_flux = np.zeros((frame_count,), dtype=np.float64)
        low_energy = np.sqrt(raw_bands["sub"] ** 2 + raw_bands["bass"] ** 2)
        low_rise = np.diff(low_energy, prepend=low_energy[:1])
        kick_raw = np.maximum(0.0, low_flux) + 1.5 * np.maximum(0.0, low_rise)
        if frame_count > 0 and low_energy[0] > 0.0:
            kick_raw[0] = max(kick_raw[0], low_energy[0])

    flux_norm, _ = _robust_normalize(flux_raw, floor_abs=1e-6, sparse_fallback=True)
    kick_strength, _ = _robust_normalize(kick_raw, floor_abs=1e-6, sparse_fallback=True)

    # Schmitt-trigger onset and kick impulses.
    onset_triggers, onset_env, onset_times_s = _schmitt_triggers(
        flux_norm,
        times_s,
        high_thresh=onset_high_thresh,
        low_thresh=onset_low_thresh,
        refractory_s=onset_refractory_s,
        decay_s=0.10,
        fps=fps_f,
    )
    kick_triggers, kick_env, kick_times_s = _schmitt_triggers(
        kick_strength,
        times_s,
        high_thresh=kick_high_thresh,
        low_thresh=kick_low_thresh,
        refractory_s=kick_refractory_s,
        decay_s=0.14,
        fps=fps_f,
    )

    # Harmonic vs percussive STFT HPSS split.
    h_raw, p_raw, h_ratio = _hpss_energy_split(mag, fps_f)
    h_peak = float(np.max(h_raw)) if h_raw.size else 0.0
    p_peak = float(np.max(p_raw)) if p_raw.size else 0.0
    hp_ref = max(h_peak, p_peak)
    harmonic_norm, _ = _robust_normalize(
        _apply_attack_release(h_raw, fps_f, attack_s=attack_s, release_s=release_s),
        floor_abs=1e-6,
        ref_peak=hp_ref,
    )
    percussive_norm, _ = _robust_normalize(
        _apply_attack_release(p_raw, fps_f, attack_s=0.008, release_s=0.090),
        floor_abs=1e-6,
        ref_peak=hp_ref,
    )

    # Frame-locked RMS loudness, stereo width, and L/R correlation.
    rms_win = max(2, int(round(sr_i / fps_f)))
    rms_raw = np.zeros((frame_count,), dtype=np.float64)
    stereo_width = np.zeros((frame_count,), dtype=np.float64)
    lr_corr = np.zeros((frame_count,), dtype=np.float64)
    if frame_count > 0 and n_samples > 0:
        for start, block in _extract_centered_windows(mono, centers, rms_win, chunk_size=512):
            end = start + block.shape[0]
            rms_raw[start:end] = np.sqrt(np.mean(block * block, axis=1))
        if channels == 2:
            left = arr2[:, 0]
            right = arr2[:, 1]
            for (start, b_l), (_, b_r) in zip(
                _extract_centered_windows(left, centers, rms_win, chunk_size=512),
                _extract_centered_windows(right, centers, rms_win, chunk_size=512),
            ):
                end = start + b_l.shape[0]
                mid = 0.5 * (b_l + b_r)
                side = 0.5 * (b_l - b_r)
                m_rms = np.sqrt(np.mean(mid * mid, axis=1))
                s_rms = np.sqrt(np.mean(side * side, axis=1))
                stereo_width[start:end] = np.where(
                    (m_rms + s_rms) > 1e-9,
                    np.clip(s_rms / np.maximum(m_rms + s_rms, _EPS), 0.0, 1.0),
                    0.0,
                )
                l2 = np.sum(b_l * b_l, axis=1)
                r2 = np.sum(b_r * b_r, axis=1)
                denom = np.sqrt(l2 * r2)
                lr_corr[start:end] = np.where(
                    denom > 1e-12,
                    np.clip(np.sum(b_l * b_r, axis=1) / np.maximum(denom, _EPS), -1.0, 1.0),
                    0.0,
                )
        else:
            lr_corr[:] = np.where(rms_raw > 1e-9, 1.0, 0.0)
    rms_norm, _ = _robust_normalize(
        _apply_attack_release(rms_raw, fps_f, attack_s=attack_s, release_s=release_s),
        floor_abs=1e-6,
    )
    rms_db = np.where(rms_raw > 1e-6, 20.0 * np.log10(np.maximum(rms_raw, 1e-6)), -120.0)

    # BPM, beat phase, bar phase.
    tempo = _estimate_tempo_and_phase(
        mono,
        sr_i,
        times_s,
        bpm_override=bpm_override,
        phase_override_s=phase_override_s,
        beats_per_bar=beats_per_bar,
    )
    beat_phase = tempo["beat_phase"]
    bar_phase = tempo["bar_phase"]

    # Convenience composite macro bands.
    mid_norm = np.clip(0.5 * (bands_norm["low_mid"] + bands_norm["high_mid"]), 0.0, 1.0)
    high_norm = np.clip(0.5 * (bands_norm["presence"] + bands_norm["air"]), 0.0, 1.0)
    centroid_norm = np.clip(centroid_hz / max(nyquist, _EPS), 0.0, 1.0)
    rolloff_norm = np.clip(rolloff_hz / max(nyquist, _EPS), 0.0, 1.0)

    # PSE Harding-style flash-risk advisory on strobe luminance proxy.
    strobe_lum = np.clip(0.55 * kick_env + 0.30 * high_norm + 0.15 * flux_norm, 0.0, 1.0)
    pse = estimate_pse_flash_risk(
        strobe_lum,
        times_s,
        trigger_curve=kick_triggers,
        delta_threshold=0.20,
        limit_hz=_PSE_LIMIT_HZ,
    )

    # Host-ready exports.
    blender_channels_src: dict[str, np.ndarray] = {
        "sub": bands_norm["sub"],
        "bass": bands_norm["bass"],
        "low_mid": bands_norm["low_mid"],
        "high_mid": bands_norm["high_mid"],
        "presence": bands_norm["presence"],
        "air": bands_norm["air"],
        "kick": kick_env,
        "kick_trigger": kick_triggers,
        "onset": onset_env,
        "rms": rms_norm,
        "harmonic": harmonic_norm,
        "percussive": percussive_norm,
        "spectral_centroid": centroid_norm,
        "spectral_flux": flux_norm,
        "beat_phase": beat_phase,
        "bar_phase": bar_phase,
    }
    blender_keyframes = {
        "fps": _r(fps_f, 4),
        "frame_start": 1,
        "frame_count": frame_count,
        "channels": {
            name: [[i + 1, _r(float(arr[i]))] for i in range(frame_count)]
            for name, arr in blender_channels_src.items()
        },
    }

    glsl_isf_uniforms = {
        "fps": _r(fps_f, 4),
        "frame_count": frame_count,
        "uniforms": {
            "u_time": _r_list(times_s),
            "u_sub": _r_list(bands_norm["sub"]),
            "u_bass": _r_list(bands_norm["bass"]),
            "u_low_mid": _r_list(bands_norm["low_mid"]),
            "u_mid": _r_list(mid_norm),
            "u_high_mid": _r_list(bands_norm["high_mid"]),
            "u_high": _r_list(high_norm),
            "u_presence": _r_list(bands_norm["presence"]),
            "u_air": _r_list(bands_norm["air"]),
            "u_kick": _r_list(kick_env),
            "u_kick_trigger": _r_list(kick_triggers, 1),
            "u_onset": _r_list(onset_env),
            "u_flux": _r_list(flux_norm),
            "u_centroid": _r_list(centroid_norm),
            "u_rolloff": _r_list(rolloff_norm),
            "u_flatness": _r_list(flatness),
            "u_rms": _r_list(rms_norm),
            "u_harmonic": _r_list(harmonic_norm),
            "u_percussive": _r_list(percussive_norm),
            "u_stereo_width": _r_list(stereo_width),
            "u_lr_corr": _r_list(lr_corr),
            "u_beat_phase": _r_list(beat_phase),
            "u_bar_phase": _r_list(bar_phase),
        },
    }

    lottie_scale = np.clip(1.0 + 0.35 * kick_env + 0.15 * bands_norm["bass"], 0.0, 2.0)
    lottie_opacity = np.clip(0.25 + 0.75 * rms_norm, 0.0, 1.0)
    lottie_rot = bar_phase * 360.0
    manim_lottie_curves = {
        "fps": _r(fps_f, 4),
        "frame_count": frame_count,
        "duration_s": _r(duration_s, 6),
        "keyframes": {
            "scale_pulse": [{"t": i, "s": [_r(float(lottie_scale[i]), 5)]} for i in range(frame_count)],
            "opacity_flash": [{"t": i, "s": [_r(float(lottie_opacity[i]), 5)]} for i in range(frame_count)],
            "bar_rotation_deg": [{"t": i, "s": [_r(float(lottie_rot[i]), 4)]} for i in range(frame_count)],
            "energy_bass": [{"t": i, "s": [_r(float(bands_norm["bass"][i]), 5)]} for i in range(frame_count)],
            "energy_mid": [{"t": i, "s": [_r(float(mid_norm[i]), 5)]} for i in range(frame_count)],
            "energy_high": [{"t": i, "s": [_r(float(high_norm[i]), 5)]} for i in range(frame_count)],
            "harmonic_mix": [{"t": i, "s": [_r(float(h_ratio[i]), 5)]} for i in range(frame_count)],
        },
    }

    prefix = "/" + str(osc_prefix).strip().strip("/")
    if prefix == "/":
        prefix = "/vj"
    osc_streams = {
        f"{prefix}/band/sub": _r_list(bands_norm["sub"], 4),
        f"{prefix}/band/bass": _r_list(bands_norm["bass"], 4),
        f"{prefix}/band/low_mid": _r_list(bands_norm["low_mid"], 4),
        f"{prefix}/band/high_mid": _r_list(bands_norm["high_mid"], 4),
        f"{prefix}/band/presence": _r_list(bands_norm["presence"], 4),
        f"{prefix}/band/air": _r_list(bands_norm["air"], 4),
        f"{prefix}/kick": _r_list(kick_env, 4),
        f"{prefix}/onset": _r_list(onset_env, 4),
        f"{prefix}/flux": _r_list(flux_norm, 4),
        f"{prefix}/rms": _r_list(rms_norm, 4),
        f"{prefix}/beat_phase": _r_list(beat_phase, 4),
        f"{prefix}/bar_phase": _r_list(bar_phase, 4),
    }
    dmx_osc_cues = {
        "dmx_universe": 1,
        "dmx_channels": {
            "ch1_sub_dimmer": _dmx_u8(bands_norm["sub"]),
            "ch2_bass_dimmer": _dmx_u8(bands_norm["bass"]),
            "ch3_mid_wash": _dmx_u8(mid_norm),
            "ch4_high_shimmer": _dmx_u8(high_norm),
            "ch5_kick_strobe": _dmx_u8(kick_env),
            "ch6_flux_fx": _dmx_u8(flux_norm),
            "ch7_bar_chase": _dmx_u8(bar_phase),
            "ch8_master_rms": _dmx_u8(rms_norm),
        },
        "strobe_advisory": bool(pse["exceeds_3hz"]),
        "pse_safe_max_hz": _r(_PSE_LIMIT_HZ, 3),
        "osc_prefix": prefix,
        "osc_addresses": sorted(osc_streams.keys()),
        "osc_streams": osc_streams,
    }

    return {
        "schema_version": "1.0",
        "fps": _r(fps_f, 4),
        "duration_s": _r(duration_s, 6),
        "frame_count": frame_count,
        "sample_rate": sr_i,
        "channels": channels,
        "times_s": _r_list(times_s),
        "bands": {name: _r_list(bands_norm[name]) for name, _, _ in REACTIVE_BANDS},
        "bands_raw_stats": bands_raw_stats,
        "features": {
            "rms": _r_list(rms_norm),
            "rms_db": _r_list(rms_db, 3),
            "spectral_centroid_hz": _r_list(centroid_hz, 2),
            "spectral_centroid": _r_list(centroid_norm),
            "spectral_flux": _r_list(flux_norm),
            "spectral_rolloff_hz": _r_list(rolloff_hz, 2),
            "spectral_rolloff": _r_list(rolloff_norm),
            "spectral_flatness": _r_list(flatness),
            "harmonic_energy": _r_list(harmonic_norm),
            "percussive_energy": _r_list(percussive_norm),
            "harmonic_ratio": _r_list(h_ratio),
            "stereo_width": _r_list(stereo_width),
            "lr_correlation": _r_list(lr_corr),
            "onset_strength": _r_list(flux_norm),
            "onset_triggers": _r_list(onset_triggers, 1),
            "onset_times_s": onset_times_s,
            "kick_strength": _r_list(kick_strength),
            "kick_triggers": _r_list(kick_triggers, 1),
            "kick_env": _r_list(kick_env),
            "kick_times_s": kick_times_s,
        },
        "tempo": {
            "bpm": tempo["bpm"],
            "bpm_confidence": tempo["bpm_confidence"],
            "beat_period_s": tempo["beat_period_s"],
            "phase_offset_s": tempo["phase_offset_s"],
            "beats_per_bar": tempo["beats_per_bar"],
            "beat_times_s": tempo["beat_times_s"],
            "beat_phase": _r_list(beat_phase),
            "bar_phase": _r_list(bar_phase),
            "beat_index": [int(x) for x in tempo["beat_index"].tolist()],
            "bar_index": [int(x) for x in tempo["bar_index"].tolist()],
        },
        "pse_flash_risk": pse,
        "blender_keyframes": blender_keyframes,
        "glsl_isf_uniforms": glsl_isf_uniforms,
        "manim_lottie_curves": manim_lottie_curves,
        "dmx_osc_cues": dmx_osc_cues,
    }


# ---------------------------------------------------------------------------
# Headless PNG writer (pure stdlib zlib + struct) & float RGBA canvas
# ---------------------------------------------------------------------------

def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def encode_png(image: np.ndarray, *, color_mode: str = "rgba") -> bytes:
    """Encode an ``(H, W, 3)`` or ``(H, W, 4)`` uint8 array into valid deterministic PNG bytes."""
    arr = np.asarray(image, dtype=np.uint8)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ValueError(f"PNG image must have shape (H, W, 3|4), got {arr.shape}")
    height, width, ch = arr.shape
    if width < 1 or height < 1:
        raise ValueError(f"PNG dimensions must be positive, got {width}x{height}")
    mode = color_mode.lower()
    if mode == "rgb":
        payload = arr[:, :, :3]
        color_type = 2
    elif mode == "rgba":
        if ch == 3:
            alpha = np.full((height, width, 1), 255, dtype=np.uint8)
            payload = np.concatenate([arr, alpha], axis=2)
        else:
            payload = arr
        color_type = 6
    else:
        raise ValueError(f"color_mode must be 'rgb' or 'rgba', got {color_mode!r}")

    # Prepend filter type 0 (None) to each scanline.
    raw = np.concatenate(
        [np.zeros((height, 1), dtype=np.uint8), payload.reshape(height, -1)],
        axis=1,
    ).tobytes()
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    idat = zlib.compress(raw, level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def _make_colormap_lut() -> np.ndarray:
    """Build a deterministic 256x3 perceptual aurora/magma RGB lookup table (float 0..1)."""
    stops = np.array(
        [
            [0.00, 11, 14, 24],
            [0.20, 44, 28, 92],
            [0.45, 98, 56, 178],
            [0.68, 34, 168, 214],
            [0.86, 98, 234, 176],
            [1.00, 253, 236, 140],
        ],
        dtype=np.float64,
    )
    x = np.linspace(0.0, 1.0, 256)
    lut = np.empty((256, 3), dtype=np.float32)
    for c in range(3):
        lut[:, c] = np.interp(x, stops[:, 0], stops[:, c + 1] / 255.0).astype(np.float32)
    return lut


_COLORMAP_LUT = _make_colormap_lut()


def _lerp_color(c0: tuple[int, int, int], c1: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    u = max(0.0, min(1.0, float(t)))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * u)),
        int(round(c0[1] + (c1[1] - c0[1]) * u)),
        int(round(c0[2] + (c1[2] - c0[2]) * u)),
    )


def _band_gradient_color(t: float) -> tuple[int, int, int]:
    u = max(0.0, min(1.0, float(t))) * (len(_BAND_COLORS) - 1)
    i = min(len(_BAND_COLORS) - 2, int(u))
    return _lerp_color(_BAND_COLORS[i], _BAND_COLORS[i + 1], u - i)


class _RasterCanvas:
    """Minimal float32 RGB accumulator with anti-aliased NumPy SDF drawing primitives."""

    def __init__(self, width: int, height: int, bg_rgb: tuple[int, int, int] = _BG_RGB) -> None:
        self.width = int(width)
        self.height = int(height)
        self.buf = np.empty((self.height, self.width, 3), dtype=np.float32)
        self.buf[..., 0] = bg_rgb[0] / 255.0
        self.buf[..., 1] = bg_rgb[1] / 255.0
        self.buf[..., 2] = bg_rgb[2] / 255.0

    def _color_f(self, rgb: tuple[int, int, int]) -> np.ndarray:
        return np.array([rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0], dtype=np.float32)

    def fill_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        rgb: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        ix0 = max(0, int(math.floor(min(x0, x1))))
        iy0 = max(0, int(math.floor(min(y0, y1))))
        ix1 = min(self.width, int(math.ceil(max(x0, x1))))
        iy1 = min(self.height, int(math.ceil(max(y0, y1))))
        if ix1 <= ix0 or iy1 <= iy0 or alpha <= 0.0:
            return
        a = float(min(1.0, alpha))
        col = self._color_f(rgb)
        self.buf[iy0:iy1, ix0:ix1] = self.buf[iy0:iy1, ix0:ix1] * (1.0 - a) + col * a

    def stroke_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        rgb: tuple[int, int, int],
        thickness: float = 1.0,
        alpha: float = 1.0,
    ) -> None:
        self.draw_line(x0, y0, x1, y0, rgb, thickness=thickness, alpha=alpha)
        self.draw_line(x1, y0, x1, y1, rgb, thickness=thickness, alpha=alpha)
        self.draw_line(x1, y1, x0, y1, rgb, thickness=thickness, alpha=alpha)
        self.draw_line(x0, y1, x0, y0, rgb, thickness=thickness, alpha=alpha)

    def draw_line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        rgb: tuple[int, int, int],
        thickness: float = 1.5,
        alpha: float = 1.0,
    ) -> None:
        if alpha <= 0.0:
            return
        r = max(0.5, float(thickness) * 0.5)
        pad = r + 1.5
        ix0 = max(0, int(math.floor(min(x0, x1) - pad)))
        iy0 = max(0, int(math.floor(min(y0, y1) - pad)))
        ix1 = min(self.width, int(math.ceil(max(x0, x1) + pad)))
        iy1 = min(self.height, int(math.ceil(max(y0, y1) + pad)))
        if ix1 <= ix0 or iy1 <= iy0:
            return
        yy, xx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
        vx = float(x1 - x0)
        vy = float(y1 - y0)
        denom = vx * vx + vy * vy
        if denom <= 1e-6:
            dist = np.hypot(xx - float(x0), yy - float(y0))
        else:
            t = np.clip(((xx - float(x0)) * vx + (yy - float(y0)) * vy) / denom, 0.0, 1.0)
            px = float(x0) + t * vx
            py = float(y0) + t * vy
            dist = np.hypot(xx - px, yy - py)
        cov = np.clip(r + 0.5 - dist, 0.0, 1.0) * float(min(1.0, alpha))
        col = self._color_f(rgb)
        region = self.buf[iy0:iy1, ix0:ix1]
        self.buf[iy0:iy1, ix0:ix1] = region * (1.0 - cov[..., np.newaxis]) + col * cov[..., np.newaxis]

    def draw_circle(
        self,
        cx: float,
        cy: float,
        radius: float,
        rgb: tuple[int, int, int],
        *,
        fill: bool = False,
        thickness: float = 1.5,
        alpha: float = 1.0,
    ) -> None:
        if radius <= 0.0 or alpha <= 0.0:
            return
        pad = radius + thickness + 2.0
        ix0 = max(0, int(math.floor(cx - pad)))
        iy0 = max(0, int(math.floor(cy - pad)))
        ix1 = min(self.width, int(math.ceil(cx + pad)))
        iy1 = min(self.height, int(math.ceil(cy + pad)))
        if ix1 <= ix0 or iy1 <= iy0:
            return
        yy, xx = np.mgrid[iy0:iy1, ix0:ix1].astype(np.float32)
        dist = np.hypot(xx - float(cx), yy - float(cy))
        if fill:
            cov = np.clip(float(radius) + 0.5 - dist, 0.0, 1.0)
        else:
            r = max(0.5, float(thickness) * 0.5)
            cov = np.clip(r + 0.5 - np.abs(dist - float(radius)), 0.0, 1.0)
        cov *= float(min(1.0, alpha))
        col = self._color_f(rgb)
        region = self.buf[iy0:iy1, ix0:ix1]
        self.buf[iy0:iy1, ix0:ix1] = region * (1.0 - cov[..., np.newaxis]) + col * cov[..., np.newaxis]

    def add_glow_layer(
        self,
        layer: np.ndarray,
        rgb: tuple[int, int, int],
        *,
        x0: int,
        y0: int,
        sigma: float = 2.5,
        gain: float = 0.8,
    ) -> None:
        h, w = layer.shape
        blurred = ndimage.gaussian_filter(layer.astype(np.float32), sigma=sigma)
        peak = float(np.max(blurred))
        if peak > 1e-6:
            blurred = blurred / peak
        comb = np.clip(layer.astype(np.float32) + blurred * float(gain), 0.0, 1.0)
        col = self._color_f(rgb)
        self.buf[y0 : y0 + h, x0 : x0 + w] = np.clip(
            self.buf[y0 : y0 + h, x0 : x0 + w] + comb[..., np.newaxis] * col,
            0.0,
            1.0,
        )

    def draw_text(
        self,
        x: float,
        y: float,
        text: str,
        rgb: tuple[int, int, int] = _TEXT_RGB,
        *,
        scale: int = 1,
        alpha: float = 0.9,
    ) -> None:
        sc = max(1, int(scale))
        cx = int(round(x))
        cy = int(round(y))
        for ch in text.upper():
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(
                            cx + gx * sc,
                            cy + gy * sc,
                            cx + (gx + 1) * sc,
                            cy + (gy + 1) * sc,
                            rgb,
                            alpha=alpha,
                        )
            cx += 6 * sc

    def to_rgba_u8(self) -> np.ndarray:
        rgb = np.clip(np.rint(self.buf * 255.0), 0, 255).astype(np.uint8)
        alpha = np.full((self.height, self.width, 1), 255, dtype=np.uint8)
        return np.concatenate([rgb, alpha], axis=2)


# ---------------------------------------------------------------------------
# Visualization style data & dual PNG/SVG renderers
# ---------------------------------------------------------------------------

def _pick_active_window_center(mono: np.ndarray, sr: int, time_s: float | None, win_s: float = 0.25) -> tuple[int, float]:
    n = int(mono.shape[0])
    if n == 0:
        return 0, 0.0
    if time_s is not None:
        t = float(time_s)
        if not math.isfinite(t) or t < 0.0:
            raise ValueError(f"time_s must be finite and >= 0, got {time_s!r}")
        idx = int(np.clip(round(t * sr), 0, n - 1))
        return idx, float(idx) / float(sr)
    # Pick the highest-energy window so leading silence doesn't yield a blank frame.
    block = max(1, min(n, int(round(win_s * sr))))
    hop = max(1, block // 2)
    best_e = -1.0
    best_center = n // 2
    pos = 0
    while pos < n:
        end = min(n, pos + block)
        seg = mono[pos:end]
        e = float(np.mean(seg * seg))
        if e > best_e:
            best_e = e
            best_center = (pos + end) // 2
        pos += hop
    return best_center, float(best_center) / float(sr)


def _compute_log_spectrum_bars(
    mono: np.ndarray,
    sr: int,
    center: int,
    n_bars: int = 48,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return ``(bar_levels[0..1], freqs_hz, peak_freqs_top3)`` for a window centered at ``center``."""
    n_fft = _choose_n_fft(sr)
    mag, freqs = _frame_locked_stft_mag(mono, sr, np.array([center], dtype=np.int64), n_fft)
    spec = mag[0]
    nyq = float(sr) * 0.5
    f_lo = 20.0
    f_hi = max(f_lo * 2.0, nyq * 0.98)
    edges = np.geomspace(f_lo, f_hi, n_bars + 1)
    bar_vals = np.zeros(n_bars, dtype=np.float64)
    centers = np.sqrt(edges[:-1] * edges[1:])
    for i in range(n_bars):
        mask = (freqs >= edges[i]) & (freqs < edges[i + 1])
        if np.any(mask):
            bar_vals[i] = float(np.max(spec[mask]))
        else:
            nearest = int(np.argmin(np.abs(freqs - centers[i])))
            bar_vals[i] = float(spec[nearest])
    db = 20.0 * np.log10(np.maximum(bar_vals, 1e-6))
    peak_db = float(np.max(db)) if db.size else -120.0
    if peak_db <= -110.0:
        levels = np.zeros_like(bar_vals)
    else:
        floor_db = peak_db - 60.0
        levels = np.clip((db - floor_db) / 60.0, 0.0, 1.0)
    # Identify top spectral peak frequencies for Chladni modal excitation.
    work = spec.copy()
    work[freqs < 25.0] = 0.0
    top_freqs: list[float] = []
    guard_bins = max(2, n_fft // 256)
    for _ in range(3):
        pk = int(np.argmax(work))
        if work[pk] <= 1e-8:
            break
        top_freqs.append(float(freqs[pk]))
        work[max(0, pk - guard_bins) : min(work.size, pk + guard_bins + 1)] = 0.0
    return levels, centers, np.asarray(top_freqs, dtype=np.float64)


def _chladni_modes_from_audio(
    levels: np.ndarray,
    top_freqs: np.ndarray,
    sr: int,
) -> tuple[int, int, int, int, float, float]:
    """Map dominant audio frequencies and band balance to distinct Chladni ``(n, m, p, q)`` modes."""
    nyq = max(float(sr) * 0.5, 1.0)
    f0 = float(top_freqs[0]) if top_freqs.size >= 1 else 220.0
    f1 = float(top_freqs[1]) if top_freqs.size >= 2 else f0 * 1.5
    # Log-frequency mapping into clear visual eigenmodes 1..9 with n != m.
    l0 = float(np.clip(math.log2(max(f0, 30.0) / 30.0) / math.log2(max(nyq / 30.0, 2.0)), 0.0, 1.0))
    l1 = float(np.clip(math.log2(max(f1, 30.0) / 30.0) / math.log2(max(nyq / 30.0, 2.0)), 0.0, 1.0))
    n = 1 + int(round(l0 * 6.0))
    m = 2 + int(round(l1 * 6.0))
    if n == m:
        m = m + 1 if m < 8 else m - 1
    third = max(1, levels.size // 3)
    low_e = float(np.mean(levels[:third])) if levels.size else 0.3
    high_e = float(np.mean(levels[2 * third :])) if levels.size else 0.2
    p = max(1, min(9, n + 2))
    q = max(1, min(9, m + (1 if high_e >= low_e else -1)))
    if p == q:
        q = q + 1 if q < 9 else q - 1
    a_weight = 0.72 + 0.28 * low_e
    b_weight = 0.22 + 0.48 * high_e
    return n, m, p, q, a_weight, b_weight


def _eval_chladni_field(
    grid_n: int,
    grid_m: int,
    params: tuple[int, int, int, int, float, float],
) -> np.ndarray:
    n, m, p, q, a, b = params
    xs = np.linspace(-1.0, 1.0, grid_m, dtype=np.float64)[np.newaxis, :]
    ys = np.linspace(-1.0, 1.0, grid_n, dtype=np.float64)[:, np.newaxis]
    z1 = np.cos(n * math.pi * xs) * np.cos(m * math.pi * ys) - np.cos(m * math.pi * xs) * np.cos(n * math.pi * ys)
    z2 = np.cos(p * math.pi * xs) * np.cos(q * math.pi * ys) + np.cos(q * math.pi * xs) * np.cos(p * math.pi * ys)
    field = a * z1 + b * z2
    peak = float(np.max(np.abs(field)))
    return field / max(peak, _EPS)


def _marching_squares_segments(
    field: np.ndarray,
    x0: float,
    y0: float,
    w: float,
    h: float,
) -> list[tuple[float, float, float, float]]:
    """Extract zero-level contour segments from a 2-D scalar field for crisp SVG cymatics."""
    rows, cols = field.shape
    segs: list[tuple[float, float, float, float]] = []
    if rows < 2 or cols < 2:
        return segs
    dx = w / float(cols - 1)
    dy = h / float(rows - 1)

    def _interp(va: float, vb: float) -> float:
        denom = vb - va
        if abs(denom) < 1e-12:
            return 0.5
        return float(np.clip(-va / denom, 0.0, 1.0))

    # Lookup edge pairs per 4-bit case (TL=8, TR=4, BR=2, BL=1); edges: 0=T, 1=R, 2=B, 3=L.
    lut: dict[int, tuple[tuple[int, int], ...]] = {
        1: ((3, 2),), 2: ((2, 1),), 3: ((3, 1),), 4: ((0, 1),),
        5: ((0, 3), (2, 1)), 6: ((0, 2),), 7: ((0, 3),), 8: ((0, 3),),
        9: ((0, 2),), 10: ((0, 1), (3, 2)), 11: ((0, 1),), 12: ((3, 1),),
        13: ((2, 1),), 14: ((3, 2),),
    }
    for r in range(rows - 1):
        for c in range(cols - 1):
            tl = float(field[r, c])
            tr = float(field[r, c + 1])
            br = float(field[r + 1, c + 1])
            bl = float(field[r + 1, c])
            code = (8 if tl > 0 else 0) | (4 if tr > 0 else 0) | (2 if br > 0 else 0) | (1 if bl > 0 else 0)
            pairs = lut.get(code)
            if not pairs:
                continue
            px = x0 + c * dx
            py = y0 + r * dy
            pts = (
                (px + _interp(tl, tr) * dx, py),
                (px + dx, py + _interp(tr, br) * dy),
                (px + _interp(bl, br) * dx, py + dy),
                (px, py + _interp(tl, bl) * dy),
            )
            for e0, e1 in pairs:
                segs.append((pts[e0][0], pts[e0][1], pts[e1][0], pts[e1][1]))
    return segs


def _fmt_svg(v: float) -> str:
    f = float(v)
    if not math.isfinite(f):
        return "0"
    return f"{f:.2f}"


def _render_panel(
    style: str,
    canvas: _RasterCanvas,
    x0: float,
    y0: float,
    pw: float,
    ph: float,
    *,
    arr2: np.ndarray,
    mono: np.ndarray,
    sr: int,
    center: int,
    curves: Mapping[str, Any] | None = None,
    label: str | None = None,
) -> list[str]:
    """Render one visualization style into a canvas sub-rectangle and return SVG primitives."""
    svg: list[str] = []
    ix0, iy0 = int(round(x0)), int(round(y0))
    iw, ih = max(16, int(round(pw))), max(16, int(round(ph)))
    canvas.fill_rect(ix0, iy0, ix0 + iw, iy0 + ih, _PANEL_BG_RGB, alpha=1.0)
    canvas.stroke_rect(ix0 + 0.5, iy0 + 0.5, ix0 + iw - 0.5, iy0 + ih - 0.5, _GRID_RGB, thickness=1.0, alpha=0.9)
    svg.append(
        f'<rect x="{_fmt_svg(ix0)}" y="{_fmt_svg(iy0)}" width="{_fmt_svg(iw)}" height="{_fmt_svg(ih)}" '
        f'fill="{_rgb_to_hex(_PANEL_BG_RGB)}" stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-width="1"/>'
    )

    pad_x = max(8.0, iw * 0.045)
    pad_top = max(16.0, ih * 0.09)
    pad_bot = max(8.0, ih * 0.055)
    rx = ix0 + pad_x
    ry = iy0 + pad_top
    rw = max(8.0, iw - 2.0 * pad_x)
    rh = max(8.0, ih - pad_top - pad_bot)
    title = (label or style).upper().replace("_", " ")
    canvas.draw_text(ix0 + pad_x, iy0 + 6.0, title, _MUTED_RGB, scale=1, alpha=0.95)
    svg.append(
        f'<text x="{_fmt_svg(ix0 + pad_x)}" y="{_fmt_svg(iy0 + 13.0)}" fill="{_rgb_to_hex(_TEXT_RGB)}" '
        f'font-family="monospace" font-size="11" opacity="0.85">{_xml_escape(title)}</text>'
    )

    if style == "waveform":
        mid_y = ry + rh * 0.5
        canvas.draw_line(rx, mid_y, rx + rw, mid_y, _GRID_RGB, thickness=1.0, alpha=0.9)
        svg.append(
            f'<line x1="{_fmt_svg(rx)}" y1="{_fmt_svg(mid_y)}" x2="{_fmt_svg(rx + rw)}" y2="{_fmt_svg(mid_y)}" '
            f'stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-width="1"/>'
        )
        # Draw beat markers from tempo metadata when available.
        if curves is not None:
            dur = max(float(curves.get("duration_s", 0.0)), _EPS)
            for bt in curves.get("tempo", {}).get("beat_times_s", [])[:64]:
                bx = rx + (float(bt) / dur) * rw
                canvas.draw_line(bx, ry, bx, ry + rh, _AMBER_RGB, thickness=1.0, alpha=0.22)
                svg.append(
                    f'<line x1="{_fmt_svg(bx)}" y1="{_fmt_svg(ry)}" x2="{_fmt_svg(bx)}" y2="{_fmt_svg(ry + rh)}" '
                    f'stroke="{_rgb_to_hex(_AMBER_RGB)}" stroke-width="1" stroke-opacity="0.25"/>'
                )
        n_cols = max(16, min(280, int(rw)))
        n = int(mono.shape[0])
        peak = float(np.max(np.abs(mono))) if n > 0 else 0.0
        scale_v = (rh * 0.44) / max(peak, 1e-4)
        top_pts: list[str] = []
        bot_pts: list[str] = []
        for i in range(n_cols):
            if n == 0:
                hi_v = lo_v = rms_v = 0.0
            else:
                s0 = int(i * n / n_cols)
                s1 = max(s0 + 1, int((i + 1) * n / n_cols))
                seg = mono[s0:min(n, s1)]
                hi_v = float(np.max(seg)) * scale_v
                lo_v = float(np.min(seg)) * scale_v
                rms_v = float(np.sqrt(np.mean(seg * seg))) * scale_v
            px = rx + (i + 0.5) * (rw / n_cols)
            canvas.draw_line(px, mid_y - hi_v, px, mid_y - lo_v, _CYAN_RGB, thickness=1.5, alpha=0.72)
            canvas.draw_line(px, mid_y - rms_v, px, mid_y + rms_v, _EMERALD_RGB, thickness=1.4, alpha=0.95)
            top_pts.append(f"{_fmt_svg(px)},{_fmt_svg(mid_y - hi_v)}")
            bot_pts.append(f"{_fmt_svg(px)},{_fmt_svg(mid_y - lo_v)}")
        poly = " ".join(top_pts + list(reversed(bot_pts)))
        svg.append(
            f'<polygon points="{poly}" fill="{_rgb_to_hex(_CYAN_RGB)}" fill-opacity="0.45" '
            f'stroke="{_rgb_to_hex(_CYAN_RGB)}" stroke-width="1"/>'
        )

    elif style == "spectrum_bars":
        n_bars = 48 if rw >= 260 else 28
        levels, _, _ = _compute_log_spectrum_bars(mono, sr, center, n_bars=n_bars)
        gap = max(1.0, rw / n_bars * 0.22)
        bw = max(1.5, (rw - gap * (n_bars - 1)) / n_bars)
        for g in (0.25, 0.5, 0.75, 1.0):
            gy = ry + rh * (1.0 - g)
            canvas.draw_line(rx, gy, rx + rw, gy, _GRID_RGB, thickness=1.0, alpha=0.65)
            svg.append(
                f'<line x1="{_fmt_svg(rx)}" y1="{_fmt_svg(gy)}" x2="{_fmt_svg(rx + rw)}" y2="{_fmt_svg(gy)}" '
                f'stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-width="1"/>'
            )
        for i in range(n_bars):
            val = float(levels[i])
            bh = max(2.0, val * rh * 0.94)
            bx = rx + i * (bw + gap)
            by = ry + rh - bh
            col = _band_gradient_color(i / max(1, n_bars - 1))
            canvas.fill_rect(bx, by, bx + bw, ry + rh, col, alpha=0.92)
            canvas.fill_rect(bx, max(ry, by - 3.0), bx + bw, max(ry + 1.0, by - 1.0), _TEXT_RGB, alpha=0.85)
            svg.append(
                f'<rect x="{_fmt_svg(bx)}" y="{_fmt_svg(by)}" width="{_fmt_svg(bw)}" height="{_fmt_svg(bh)}" '
                f'rx="1.5" fill="{_rgb_to_hex(col)}"/>'
            )

    elif style == "radial_spectrum":
        n_bars = 96 if min(rw, rh) >= 220 else 56
        levels, _, _ = _compute_log_spectrum_bars(mono, sr, center, n_bars=n_bars)
        cx = rx + rw * 0.5
        cy = ry + rh * 0.5
        outer_r = min(rw, rh) * 0.46
        bass_boost = float(np.mean(levels[: max(1, n_bars // 8)])) if levels.size else 0.0
        inner_r = outer_r * (0.34 + 0.08 * bass_boost)
        for ring_s in (0.45, 0.72, 1.0):
            canvas.draw_circle(cx, cy, outer_r * ring_s, _GRID_RGB, thickness=1.0, alpha=0.7)
            svg.append(
                f'<circle cx="{_fmt_svg(cx)}" cy="{_fmt_svg(cy)}" r="{_fmt_svg(outer_r * ring_s)}" '
                f'fill="none" stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-width="1"/>'
            )
        canvas.draw_circle(cx, cy, inner_r, _VIOLET_RGB, thickness=2.0, alpha=0.9)
        svg.append(
            f'<circle cx="{_fmt_svg(cx)}" cy="{_fmt_svg(cy)}" r="{_fmt_svg(inner_r)}" '
            f'fill="none" stroke="{_rgb_to_hex(_VIOLET_RGB)}" stroke-width="2"/>'
        )
        for i in range(n_bars):
            ang = -math.pi * 0.5 + (2.0 * math.pi * i) / n_bars
            val = float(levels[i])
            r1 = inner_r + 3.0 + val * (outer_r - inner_r - 3.0)
            px0 = cx + math.cos(ang) * (inner_r + 2.0)
            py0 = cy + math.sin(ang) * (inner_r + 2.0)
            px1 = cx + math.cos(ang) * r1
            py1 = cy + math.sin(ang) * r1
            col = _band_gradient_color(i / max(1, n_bars - 1))
            canvas.draw_line(px0, py0, px1, py1, col, thickness=max(1.8, outer_r * 0.025), alpha=0.94)
            svg.append(
                f'<line x1="{_fmt_svg(px0)}" y1="{_fmt_svg(py0)}" x2="{_fmt_svg(px1)}" y2="{_fmt_svg(py1)}" '
                f'stroke="{_rgb_to_hex(col)}" stroke-width="2.2" stroke-linecap="round"/>'
            )

    elif style == "goniometer":
        cx = rx + rw * 0.5
        cy = ry + rh * 0.5
        rad = min(rw, rh) * 0.45
        # Reference diamond (L/R/M/S axes).
        diamond = [(cx, cy - rad), (cx + rad, cy), (cx, cy + rad), (cx - rad, cy)]
        for i in range(4):
            a, b = diamond[i], diamond[(i + 1) % 4]
            canvas.draw_line(a[0], a[1], b[0], b[1], _GRID_RGB, thickness=1.0, alpha=0.85)
        canvas.draw_line(cx, cy - rad, cx, cy + rad, _GRID_RGB, thickness=1.0, alpha=0.75)
        canvas.draw_line(cx - rad, cy, cx + rad, cy, _GRID_RGB, thickness=1.0, alpha=0.75)
        d_str = " ".join(f"{_fmt_svg(px)},{_fmt_svg(py)}" for px, py in diamond)
        svg.append(
            f'<polygon points="{d_str}" fill="none" stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-width="1"/>'
            f'<line x1="{_fmt_svg(cx)}" y1="{_fmt_svg(cy - rad)}" x2="{_fmt_svg(cx)}" y2="{_fmt_svg(cy + rad)}" stroke="{_rgb_to_hex(_GRID_RGB)}"/>'
            f'<line x1="{_fmt_svg(cx - rad)}" y1="{_fmt_svg(cy)}" x2="{_fmt_svg(cx + rad)}" y2="{_fmt_svg(cy)}" stroke="{_rgb_to_hex(_GRID_RGB)}"/>'
        )
        win = max(64, min(int(round(0.08 * sr)), max(1, arr2.shape[0])))
        s0 = max(0, min(max(0, arr2.shape[0] - win), center - win // 2))
        seg = arr2[s0 : s0 + win]
        if seg.shape[0] > 0:
            left = seg[:, 0]
            right = seg[:, 1] if seg.shape[1] == 2 else seg[:, 0]
            inv_s2 = 1.0 / math.sqrt(2.0)
            gx = (right - left) * inv_s2
            gy = (left + right) * inv_s2
            peak = float(max(np.max(np.abs(gx)), np.max(np.abs(gy)), 1e-4))
            gx_n = np.clip(gx / peak, -1.0, 1.0)
            gy_n = np.clip(gy / peak, -1.0, 1.0)
            layer = np.zeros((ih, iw), dtype=np.float32)
            px = np.clip(np.rint(cx + gx_n * rad * 0.92 - ix0).astype(np.int64), 0, iw - 1)
            py = np.clip(np.rint(cy - gy_n * rad * 0.92 - iy0).astype(np.int64), 0, ih - 1)
            np.add.at(layer, (py, px), 1.0)
            if float(np.max(layer)) > 0:
                layer = np.log1p(layer) / float(np.max(np.log1p(layer)))
            canvas.add_glow_layer(layer, _EMERALD_RGB, x0=ix0, y0=iy0, sigma=2.2, gain=1.15)
            # Downsampled SVG trace path.
            step = max(1, seg.shape[0] // 220)
            pts = [
                f"{_fmt_svg(cx + float(gx_n[k]) * rad * 0.92)},{_fmt_svg(cy - float(gy_n[k]) * rad * 0.92)}"
                for k in range(0, seg.shape[0], step)
            ]
            svg.append(
                f'<polyline points="{" ".join(pts)}" fill="none" stroke="{_rgb_to_hex(_EMERALD_RGB)}" '
                f'stroke-width="1.2" stroke-opacity="0.8"/>'
            )

    elif style == "oscilloscope":
        mid_y = ry + rh * 0.5
        for frac in (0.25, 0.5, 0.75):
            gx = rx + rw * frac
            gy = ry + rh * frac
            canvas.draw_line(gx, ry, gx, ry + rh, _GRID_RGB, thickness=1.0, alpha=0.6)
            canvas.draw_line(rx, gy, rx + rw, gy, _GRID_RGB, thickness=1.0, alpha=0.6)
            svg.append(
                f'<line x1="{_fmt_svg(gx)}" y1="{_fmt_svg(ry)}" x2="{_fmt_svg(gx)}" y2="{_fmt_svg(ry + rh)}" stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-opacity="0.7"/>'
                f'<line x1="{_fmt_svg(rx)}" y1="{_fmt_svg(gy)}" x2="{_fmt_svg(rx + rw)}" y2="{_fmt_svg(gy)}" stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-opacity="0.7"/>'
            )
        win = max(64, min(int(round(0.025 * sr)), max(1, mono.shape[0])))
        s0 = max(0, min(max(0, mono.shape[0] - win), center - win // 2))
        seg = mono[s0 : s0 + win]
        # Rising zero-crossing trigger for stable phase-locked scope trace.
        if seg.size > 8:
            search = seg[: max(4, seg.size // 3)]
            zc = np.where((search[:-1] <= 0.0) & (search[1:] > 0.0))[0]
            if zc.size > 0:
                offset = int(zc[0])
                seg = mono[s0 + offset : min(mono.shape[0], s0 + offset + win)]
        if seg.size >= 2:
            peak = float(max(np.max(np.abs(seg)), 1e-4))
            norm = np.clip(seg / peak, -1.0, 1.0)
            n_pts = min(240, norm.size)
            idx = np.linspace(0, norm.size - 1, n_pts)
            vals = np.interp(idx, np.arange(norm.size), norm)
            xs = rx + np.linspace(0.0, rw, n_pts)
            ys = mid_y - vals * rh * 0.42
            for k in range(n_pts - 1):
                canvas.draw_line(xs[k], ys[k], xs[k + 1], ys[k + 1], _CYAN_RGB, thickness=4.5, alpha=0.22)
                canvas.draw_line(xs[k], ys[k], xs[k + 1], ys[k + 1], (205, 244, 255), thickness=1.7, alpha=0.98)
            pts = " ".join(f"{_fmt_svg(xs[k])},{_fmt_svg(ys[k])}" for k in range(n_pts))
            svg.append(
                f'<polyline points="{pts}" fill="none" stroke="{_rgb_to_hex(_CYAN_RGB)}" stroke-width="2.2" '
                f'stroke-linejoin="round" stroke-linecap="round"/>'
            )

    elif style == "spectrogram":
        n_cols = max(24, min(200, int(rw)))
        n_rows = max(24, min(140, int(rh)))
        n_fft = 1024 if sr >= 16000 else 512
        n_samples = int(mono.shape[0])
        if n_samples > 0:
            centers = np.linspace(0, max(0, n_samples - 1), n_cols).astype(np.int64)
            mag, freqs = _frame_locked_stft_mag(mono, sr, centers, n_fft)
            nyq = float(sr) * 0.5
            row_freqs = np.geomspace(20.0, max(40.0, nyq * 0.98), n_rows)[::-1]
            # Interpolate magnitude onto log-frequency rows.
            grid = np.empty((n_rows, n_cols), dtype=np.float64)
            for c_idx in range(n_cols):
                grid[:, c_idx] = np.interp(row_freqs, freqs, mag[c_idx])
            db = 20.0 * np.log10(np.maximum(grid, 1e-6))
            peak_db = float(np.max(db))
            norm = np.zeros_like(db) if peak_db <= -110.0 else np.clip((db - (peak_db - 60.0)) / 60.0, 0.0, 1.0)
        else:
            norm = np.zeros((n_rows, n_cols), dtype=np.float64)
        idx_lut = np.clip(np.rint(norm * 255.0).astype(np.int64), 0, 255)
        rgb_small = _COLORMAP_LUT[idx_lut]
        tr_h = max(1, int(round(rh)))
        tr_w = max(1, int(round(rw)))
        ry_i = max(0, min(canvas.height - tr_h, int(round(ry))))
        rx_i = max(0, min(canvas.width - tr_w, int(round(rx))))
        yi = np.clip((np.arange(tr_h) * n_rows) // tr_h, 0, n_rows - 1)
        xi = np.clip((np.arange(tr_w) * n_cols) // tr_w, 0, n_cols - 1)
        canvas.buf[ry_i : ry_i + tr_h, rx_i : rx_i + tr_w] = rgb_small[yi[:, np.newaxis], xi[np.newaxis, :]]
        # SVG compact cell grid representation so vector output is authentic & lightweight.
        svg_cols = min(32, n_cols)
        svg_rows = min(20, n_rows)
        cw = rw / svg_cols
        ch = rh / svg_rows
        for sr_i in range(svg_rows):
            src_r = int(sr_i * n_rows / svg_rows)
            for sc_i in range(svg_cols):
                src_c = int(sc_i * n_cols / svg_cols)
                v = float(norm[src_r, src_c])
                rgb = tuple(int(round(float(c) * 255.0)) for c in _COLORMAP_LUT[min(255, int(v * 255.0))])
                svg.append(
                    f'<rect x="{_fmt_svg(rx + sc_i * cw)}" y="{_fmt_svg(ry + sr_i * ch)}" '
                    f'width="{_fmt_svg(cw + 0.5)}" height="{_fmt_svg(ch + 0.5)}" fill="{_rgb_to_hex(rgb)}"/>'
                )

    elif style == "cymatics":
        # Square Chladni plate centered inside the panel, driven by dominant audio frequencies & bands.
        side = min(rw, rh) * 0.90
        sx0 = rx + (rw - side) * 0.5
        sy0 = ry + (rh - side) * 0.5
        levels, _, top_freqs = _compute_log_spectrum_bars(mono, sr, center, n_bars=36)
        params = _chladni_modes_from_audio(levels, top_freqs, sr)
        grid_px = max(32, int(round(side)))
        field = _eval_chladni_field(grid_px, grid_px, params)
        energy = float(np.mean(levels)) if levels.size else 0.25
        nodal_width = 0.085 + 0.045 * (1.0 - energy)
        sand = np.exp(-((field / nodal_width) ** 2))
        # Subtle circular plate vignette fading corners while preserving square nodal geometry.
        yy, xx = np.mgrid[0:grid_px, 0:grid_px].astype(np.float64)
        ux = (xx / max(1, grid_px - 1)) * 2.0 - 1.0
        uy = (yy / max(1, grid_px - 1)) * 2.0 - 1.0
        rad = np.hypot(ux, uy)
        vign = np.clip(1.22 - 0.32 * rad * rad, 0.25, 1.0)
        intensity = sand * vign
        # Two-tone Chladni coloring: warm gold nodal ridges + cyan harmonic glow.
        c_main = np.array([_GOLD_RGB[0] / 255.0, _GOLD_RGB[1] / 255.0, _GOLD_RGB[2] / 255.0], dtype=np.float32)
        c_glow = np.array([_CYAN_RGB[0] / 255.0, _CYAN_RGB[1] / 255.0, _CYAN_RGB[2] / 255.0], dtype=np.float32)
        glow = ndimage.gaussian_filter(intensity.astype(np.float32), sigma=2.2)
        ix_s = max(0, min(canvas.width - grid_px, int(round(sx0))))
        iy_s = max(0, min(canvas.height - grid_px, int(round(sy0))))
        patch = canvas.buf[iy_s : iy_s + grid_px, ix_s : ix_s + grid_px]
        patch = np.clip(
            patch
            + (intensity.astype(np.float32)[..., np.newaxis] * 0.92 * c_main)
            + (glow[..., np.newaxis] * 0.42 * c_glow),
            0.0,
            1.0,
        )
        canvas.buf[iy_s : iy_s + grid_px, ix_s : ix_s + grid_px] = patch
        canvas.stroke_rect(ix_s, iy_s, ix_s + grid_px, iy_s + grid_px, _GRID_RGB, thickness=1.2, alpha=0.9)
        svg.append(
            f'<rect x="{_fmt_svg(sx0)}" y="{_fmt_svg(sy0)}" width="{_fmt_svg(side)}" height="{_fmt_svg(side)}" '
            f'fill="none" stroke="{_rgb_to_hex(_GRID_RGB)}" stroke-width="1.2"/>'
        )
        svg_field = _eval_chladni_field(56, 56, params)
        segs = _marching_squares_segments(svg_field, sx0, sy0, side, side)
        if segs:
            d = " ".join(
                f"M{_fmt_svg(ax)},{_fmt_svg(ay)}L{_fmt_svg(bx)},{_fmt_svg(by)}"
                for ax, ay, bx, by in segs[:2400]
            )
            svg.append(
                f'<path d="{d}" fill="none" stroke="{_rgb_to_hex(_GOLD_RGB)}" stroke-width="1.4" stroke-linecap="round"/>'
            )

    elif style == "telemetry" and curves is not None:
        # Compact 8th panel in contact_sheet: 6-band envelopes + PSE flash-rate indicator.
        bands = curves.get("bands", {})
        band_names = [name for name, _, _ in REACTIVE_BANDS]
        row_h = rh / max(1, len(band_names))
        for b_idx, b_name in enumerate(band_names):
            vals = bands.get(b_name, [])
            col = _BAND_COLORS[b_idx]
            by0 = ry + b_idx * row_h + 2.0
            bh = max(4.0, row_h - 4.0)
            canvas.fill_rect(rx, by0, rx + rw, by0 + bh, _BG_RGB, alpha=0.7)
            svg.append(
                f'<rect x="{_fmt_svg(rx)}" y="{_fmt_svg(by0)}" width="{_fmt_svg(rw)}" height="{_fmt_svg(bh)}" '
                f'fill="{_rgb_to_hex(_BG_RGB)}"/>'
            )
            if vals:
                n_pts = min(120, len(vals))
                idx = np.linspace(0, len(vals) - 1, n_pts).astype(np.int64)
                xs = rx + np.linspace(0.0, rw, n_pts)
                ys = by0 + bh - np.clip(np.asarray([vals[i] for i in idx]), 0.0, 1.0) * bh
                for k in range(n_pts - 1):
                    canvas.draw_line(xs[k], ys[k], xs[k + 1], ys[k + 1], col, thickness=1.5, alpha=0.92)
                pts = " ".join(f"{_fmt_svg(xs[k])},{_fmt_svg(ys[k])}" for k in range(n_pts))
                svg.append(
                    f'<polyline points="{pts}" fill="none" stroke="{_rgb_to_hex(col)}" stroke-width="1.4"/>'
                )
        pse_hz = float(curves.get("pse_flash_risk", {}).get("max_flash_rate_hz", 0.0))
        pse_col = _ROSE_RGB if pse_hz > _PSE_LIMIT_HZ else _EMERALD_RGB
        badge = f"PSE {pse_hz:.1f}HZ"
        canvas.draw_text(rx + rw - 72.0, iy0 + 6.0, badge, pse_col, scale=1, alpha=0.95)
        svg.append(
            f'<text x="{_fmt_svg(rx + rw)}" y="{_fmt_svg(iy0 + 13.0)}" text-anchor="end" '
            f'fill="{_rgb_to_hex(pse_col)}" font-family="monospace" font-size="10">{_xml_escape(badge)}</text>'
        )

    return svg


def render_visualization(
    audio: np.ndarray,
    sr: int,
    *,
    style: str = "waveform",
    width: int | None = None,
    height: int | None = None,
    time_s: float | None = None,
    fps: float = 30.0,
    color_mode: str = "rgba",
) -> dict[str, Any]:
    """Render deterministic PNG + SVG visualization for one style or ``contact_sheet``."""
    style_l = str(style).strip().lower()
    if style_l not in ALL_VISUAL_MODES:
        raise ValueError(f"unsupported style {style!r}; expected one of {ALL_VISUAL_MODES}")
    sr_i = _validate_sr(sr)
    fps_f = _validate_fps(fps)
    arr2, channels = _as_audio_2d(audio)
    mono = np.mean(arr2, axis=1) if arr2.shape[0] > 0 else np.zeros((0,), dtype=np.float64)
    duration_s = float(arr2.shape[0]) / float(sr_i)

    default_w, default_h = (1280, 720) if style_l == "contact_sheet" else (960, 540)
    w = int(default_w if width is None else width)
    h = int(default_h if height is None else height)
    if not (64 <= w <= 4096 and 64 <= h <= 4096):
        raise ValueError(f"dimensions must be within [64, 4096], got {w}x{h}")

    center, chosen_time_s = _pick_active_window_center(mono, sr_i, time_s)
    curves = extract_reactive_curves(arr2, sr_i, fps=fps_f)
    pse = curves["pse_flash_risk"]

    canvas = _RasterCanvas(w, h, _BG_RGB)
    svg_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" fill="{_rgb_to_hex(_BG_RGB)}"/>',
    ]

    if style_l == "contact_sheet":
        cols, rows = 4, 2
        gap = 10.0
        cw = (w - gap * (cols + 1)) / cols
        ch = (h - gap * (rows + 1)) / rows
        panels = (*VISUAL_STYLES, "telemetry")
        for idx, p_style in enumerate(panels):
            r_idx, c_idx = divmod(idx, cols)
            px = gap + c_idx * (cw + gap)
            py = gap + r_idx * (ch + gap)
            p_label = "6-BAND / PSE" if p_style == "telemetry" else p_style
            svg_parts.extend(
                _render_panel(
                    p_style,
                    canvas,
                    px,
                    py,
                    cw,
                    ch,
                    arr2=arr2,
                    mono=mono,
                    sr=sr_i,
                    center=center,
                    curves=curves,
                    label=p_label,
                )
            )
    else:
        margin = max(8.0, min(w, h) * 0.025)
        svg_parts.extend(
            _render_panel(
                style_l,
                canvas,
                margin,
                margin,
                w - 2.0 * margin,
                h - 2.0 * margin,
                arr2=arr2,
                mono=mono,
                sr=sr_i,
                center=center,
                curves=curves,
                label=style_l,
            )
        )

    svg_parts.append("</svg>")
    svg_text = "\n".join(svg_parts) + "\n"
    rgba = canvas.to_rgba_u8()
    png_bytes = encode_png(rgba, color_mode=color_mode)

    rgb_f = rgba[..., :3].astype(np.float64)
    pixel_variance = float(np.var(rgb_f))
    return {
        "png_bytes": png_bytes,
        "svg_text": svg_text,
        "metadata": {
            "style": style_l,
            "width": w,
            "height": h,
            "color_mode": color_mode.lower(),
            "sample_rate": sr_i,
            "channels": channels,
            "duration_s": _r(duration_s, 6),
            "fps": _r(fps_f, 4),
            "frame_index": int(round(chosen_time_s * fps_f)),
            "time_s": _r(chosen_time_s, 6),
            "pixel_variance": _r(pixel_variance, 4),
            "non_blank": bool(pixel_variance > 1.0),
            "pse_flash_rate_hz": pse["max_flash_rate_hz"],
            "pse_flash_risk": pse,
            "png_sha256": _sha256_bytes(png_bytes),
            "svg_sha256": _sha256_bytes(svg_text.encode("utf-8")),
        },
    }


# ---------------------------------------------------------------------------
# CLI helpers & entrypoint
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
    if isinstance(value, np.floating):
        f = float(value)
        if not math.isfinite(f):
            raise ValueError(f"non-finite float in JSON output: {value!r}")
        return f
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"non-finite float in JSON output: {value!r}")
    return value


def _write_json(path: Path, payload: Mapping[str, Any]) -> bytes:
    text = json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n"
    raw = text.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return raw


def _cli_reactive_curves(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "audio" not in spec:
        raise ValueError("reactive_curves spec requires 'audio'")
    audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
    curves_name = _safe_out_filename(spec.get("output_curves"), "curves.json")
    curves = extract_reactive_curves(
        audio,
        sr,
        fps=float(spec.get("fps", 30.0)),
        attack_ms=float(spec.get("attack_ms", 15.0)),
        release_ms=float(spec.get("release_ms", 120.0)),
        kick_high_thresh=float(spec.get("kick_high_thresh", 0.55)),
        kick_low_thresh=float(spec.get("kick_low_thresh", 0.25)),
        kick_refractory_s=float(spec.get("kick_refractory_s", 0.14)),
        onset_high_thresh=float(spec.get("onset_high_thresh", 0.50)),
        onset_low_thresh=float(spec.get("onset_low_thresh", 0.20)),
        onset_refractory_s=float(spec.get("onset_refractory_s", 0.10)),
        rolloff_percent=float(spec.get("rolloff_percent", 0.85)),
        bpm_override=spec.get("bpm"),
        phase_override_s=spec.get("beat_offset_s"),
        beats_per_bar=int(spec.get("beats_per_bar", 4)),
        osc_prefix=str(spec.get("osc_prefix", "/vj")),
    )
    curves_bytes = _write_json(out_dir / curves_name, curves)
    feats = curves["features"]
    h_ratios = feats["harmonic_ratio"]
    widths = feats["stereo_width"]
    corrs = feats["lr_correlation"]
    dbs = feats["rms_db"]
    return {
        "verb": "reactive_curves",
        "curves_file": curves_name,
        "curves_sha256": _sha256_bytes(curves_bytes),
        "fps": curves["fps"],
        "duration_s": curves["duration_s"],
        "frame_count": curves["frame_count"],
        "sample_rate": curves["sample_rate"],
        "channels": curves["channels"],
        "bpm": curves["tempo"]["bpm"],
        "bpm_confidence": curves["tempo"]["bpm_confidence"],
        "beat_count": len(curves["tempo"]["beat_times_s"]),
        "kick_count": len(feats["kick_times_s"]),
        "onset_count": len(feats["onset_times_s"]),
        "harmonic_ratio_mean": _r(float(np.mean(h_ratios)) if h_ratios else 0.0, 4),
        "stereo_width_mean": _r(float(np.mean(widths)) if widths else 0.0, 4),
        "lr_correlation_mean": _r(float(np.mean(corrs)) if corrs else 0.0, 4),
        "rms_mean_db": _r(float(np.mean(dbs)) if dbs else -120.0, 3),
        "pse_flash_rate_hz": curves["pse_flash_risk"]["max_flash_rate_hz"],
        "pse_flash_risk": curves["pse_flash_risk"],
    }


def _cli_visualize(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "audio" not in spec:
        raise ValueError("visualize spec requires 'audio'")
    audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
    png_name = _safe_out_filename(spec.get("output_png"), "visual.png")
    svg_name = _safe_out_filename(spec.get("output_svg"), "visual.svg")
    fps = float(spec.get("fps", 30.0))
    time_s: float | None = spec.get("time_s")
    if time_s is None and spec.get("frame_index") is not None:
        time_s = float(spec["frame_index"]) / _validate_fps(fps)
    res = render_visualization(
        audio,
        sr,
        style=str(spec.get("style", "waveform")),
        width=spec.get("width"),
        height=spec.get("height"),
        time_s=time_s,
        fps=fps,
        color_mode=str(spec.get("color_mode", "rgba")),
    )
    (out_dir / png_name).write_bytes(res["png_bytes"])
    (out_dir / svg_name).write_text(res["svg_text"], encoding="utf-8")
    report = dict(res["metadata"])
    report["verb"] = "visualize"
    report["png_file"] = png_name
    report["svg_file"] = svg_name
    report["png_bytes"] = len(res["png_bytes"])
    report["svg_bytes"] = len(res["svg_text"].encode("utf-8"))
    return report


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint: ``audio_visual_reactive.py reactive_curves|visualize <spec.json> <out_dir>``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3 or args[0] not in _CLI_VERBS:
        print(
            f"usage: audio_visual_reactive.py <{'|'.join(_CLI_VERBS)}> <spec.json> <out_dir>",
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
        if verb == "reactive_curves":
            report = _cli_reactive_curves(spec, spec_dir, out_dir)
        else:
            report = _cli_visualize(spec, spec_dir, out_dir)
        _write_json(out_dir / "report.json", report)
    except Exception as exc:
        print(f"audio_visual_reactive {verb} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
