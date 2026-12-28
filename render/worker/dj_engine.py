"""DJ beatmatching, harmonic mixing, and transitions engine (pure NumPy/SciPy + stdlib ``wave``).

All audio helpers accept time-major floating arrays:
- mono: shape ``(n_samples,)``
- multi-channel: shape ``(n_samples, n_channels)``

Functions validate finite samples, positive sample rates, and non-empty audio explicitly
(raising ``ValueError`` rather than propagating NaN/Inf). Pure-silence inputs return
structured low-confidence analysis dicts rather than crashing.
"""

from __future__ import annotations

import json
import math
import sys
import wave
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import signal

#: Supported DJ transition styles for ``render_dj_transition`` and ``build_dj_mix``.
TRANSITION_STYLES = (
    "equal_power",
    "bass_swap",
    "filter_sweep",
    "echo_out",
    "fast_cut",
    "backspin",
    "stem_mashup",
)

#: Pitch-class names in canonical sharp form, indexed 0 (C) through 11 (B).
PITCH_CLASSES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")

#: Krumhansl-Kessler (1982) major and minor key-profile weights (C through B).
KRUMHANSL_MAJOR = np.array(
    [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
    dtype=np.float64,
)
KRUMHANSL_MINOR = np.array(
    [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17],
    dtype=np.float64,
)

#: Enharmonic note-name mapping to pitch class index (0..11).
_NOTE_TO_PC: dict[str, int] = {
    "C": 0,
    "B#": 0,
    "C#": 1,
    "DB": 1,
    "D": 2,
    "D#": 3,
    "EB": 3,
    "E": 4,
    "FB": 4,
    "F": 5,
    "E#": 5,
    "F#": 6,
    "GB": 6,
    "G": 7,
    "G#": 8,
    "AB": 8,
    "A": 9,
    "A#": 10,
    "BB": 10,
    "B": 11,
    "CB": 11,
}

#: Complete Camelot Wheel mapping: ``(pitch_class_index, mode) -> "1A".."12B"``.
_PC_MODE_TO_CAMELOT: dict[tuple[int, str], str] = {
    # Minor ring (A)
    (8, "minor"): "1A",   # G# / Ab minor
    (3, "minor"): "2A",   # D# / Eb minor
    (10, "minor"): "3A",  # A# / Bb minor
    (5, "minor"): "4A",   # F minor
    (0, "minor"): "5A",   # C minor
    (7, "minor"): "6A",   # G minor
    (2, "minor"): "7A",   # D minor
    (9, "minor"): "8A",   # A minor
    (4, "minor"): "9A",   # E minor
    (11, "minor"): "10A", # B minor
    (6, "minor"): "11A",  # F# / Gb minor
    (1, "minor"): "12A",  # C# / Db minor
    # Major ring (B)
    (11, "major"): "1B",  # B major
    (6, "major"): "2B",   # F# / Gb major
    (1, "major"): "3B",   # C# / Db major
    (8, "major"): "4B",   # G# / Ab major
    (3, "major"): "5B",   # D# / Eb major
    (10, "major"): "6B",  # A# / Bb major
    (5, "major"): "7B",   # F major
    (0, "major"): "8B",   # C major
    (7, "major"): "9B",   # G major
    (2, "major"): "10B",  # D major
    (9, "major"): "11B",  # A major
    (4, "major"): "12B",  # E major
}

_CAMELOT_TO_PC_MODE: dict[str, tuple[int, str]] = {v: k for k, v in _PC_MODE_TO_CAMELOT.items()}

_EPS = 1e-12
_SILENCE_RMS = 1e-9


# ---------------------------------------------------------------------------
# Array validation, channel handling, and WAV I/O
# ---------------------------------------------------------------------------


def _validate_sr(sr: int | float) -> int:
    if isinstance(sr, bool) or not isinstance(sr, (int, float)) or not math.isfinite(sr) or sr <= 0:
        raise ValueError(f"sample rate must be finite and positive, got {sr!r}")
    return int(round(sr))


def _to_2d(audio: Any, *, allow_empty: bool = False) -> tuple[np.ndarray, bool]:
    arr = np.asarray(audio, dtype=np.float64)
    if arr.ndim == 1:
        was_mono = True
        arr2 = arr[:, None]
    elif arr.ndim == 2:
        was_mono = False
        arr2 = arr
    else:
        raise ValueError(f"audio must be 1D (samples,) or 2D (samples, channels), got shape {arr.shape}")
    if arr2.shape[1] < 1:
        raise ValueError(f"audio must have at least one channel, got shape {arr.shape}")
    if not allow_empty and arr2.shape[0] == 0:
        raise ValueError("audio must be non-empty")
    if arr2.size and not np.all(np.isfinite(arr2)):
        raise ValueError("audio contains NaN or Inf values")
    return arr2.copy(), was_mono


def _restore_shape(arr2: np.ndarray, was_mono: bool) -> np.ndarray:
    return arr2[:, 0].copy() if was_mono else arr2.copy()


def _to_mono(arr2: np.ndarray) -> np.ndarray:
    return arr2[:, 0] if arr2.shape[1] == 1 else np.mean(arr2, axis=1)


def _match_channels(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray, bool]:
    """Promote mono to stereo when the sibling deck is multi-channel."""
    ca, cb = a.shape[1], b.shape[1]
    if ca == cb:
        return a, b, (ca == 1)
    if ca == 1 and cb > 1:
        return np.repeat(a, cb, axis=1), b, False
    if cb == 1 and ca > 1:
        return a, np.repeat(b, ca, axis=1), False
    raise ValueError(f"incompatible channel counts: {ca} vs {cb}")


def _db(value: float) -> float:
    return float(20.0 * math.log10(max(abs(value), _EPS)))


def _rms(arr: np.ndarray) -> float:
    if arr.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(np.square(arr, dtype=np.float64))))


def _peak(arr: np.ndarray) -> float:
    if arr.size == 0:
        return 0.0
    return float(np.max(np.abs(arr)))


def _safe_peak_limit(arr: np.ndarray, max_peak: float) -> np.ndarray:
    if max_peak <= 0 or not math.isfinite(max_peak):
        raise ValueError(f"max_peak must be finite and positive, got {max_peak!r}")
    p = _peak(arr)
    if p > max_peak:
        arr = arr * (max_peak / p)
    return arr


def read_wav(path: str | Path) -> tuple[np.ndarray, int]:
    """Read an uncompressed PCM WAV file via stdlib ``wave`` as float64 in ``[-1, 1]``."""
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
    if sampwidth == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif sampwidth == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sampwidth == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        vals = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        vals = np.where(vals >= 0x800000, vals - 0x1000000, vals)
        data = vals.astype(np.float64) / 8388608.0
    elif sampwidth == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"unsupported WAV sample width: {sampwidth} bytes")
    if channels == 1:
        return data, sr
    return data.reshape(-1, channels), sr


def write_wav(path: str | Path, audio: Any, sr: int, *, bit_depth: int = 24) -> Path:
    """Write float audio ``[-1, 1]`` to an uncompressed PCM WAV file via stdlib ``wave``."""
    rate = _validate_sr(sr)
    arr2, _ = _to_2d(audio, allow_empty=True)
    clipped = np.clip(arr2, -1.0, 1.0)
    if bit_depth == 16:
        pcm = np.round(clipped * 32767.0).astype("<i2").tobytes()
        sampwidth = 2
    elif bit_depth == 24:
        ints = np.round(clipped * 8388607.0).astype(np.int32).reshape(-1)
        u = np.where(ints < 0, ints + 0x1000000, ints).astype(np.uint32)
        b = np.empty((u.size, 3), dtype=np.uint8)
        b[:, 0] = u & 0xFF
        b[:, 1] = (u >> 8) & 0xFF
        b[:, 2] = (u >> 16) & 0xFF
        pcm = b.tobytes()
        sampwidth = 3
    elif bit_depth == 32:
        pcm = np.round(clipped * 2147483647.0).astype("<i4").tobytes()
        sampwidth = 4
    else:
        raise ValueError(f"bit_depth must be 16, 24, or 32, got {bit_depth}")
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(arr2.shape[1])
        wf.setsampwidth(sampwidth)
        wf.setframerate(rate)
        wf.writeframes(pcm)
    return out_path


# ---------------------------------------------------------------------------
# 1. Beat grid, BPM, downbeat phase, and phrase segmentation
# ---------------------------------------------------------------------------


def _next_pow2(n: int) -> int:
    return 1 << max(0, (n - 1).bit_length())


def _onset_envelopes(mono: np.ndarray, sr: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Return ``(sharp_onset, smooth_onset, low_sharp, fps)`` combining spectral flux and low-band novelty."""
    # ~5 ms hop keeps frame quantization around ±0.25 BPM even at 170 BPM
    hop = max(1, int(round(sr * 0.005)))
    win = max(256, min(_next_pow2(max(256, int(round(sr * 0.024)))), 2048))
    if len(mono) < win:
        win = max(64, _next_pow2(len(mono)) // 2)
        if win < 16 or len(mono) < win:
            empty = np.zeros(0, dtype=np.float64)
            return empty, empty, empty, sr / max(hop, 1)
    noverlap = max(0, win - hop)
    _, _, stft_mat = signal.stft(
        mono,
        fs=sr,
        window="hann",
        nperseg=win,
        noverlap=noverlap,
        boundary="zeros",
        padded=True,
    )
    mag = np.abs(stft_mat)
    log_mag = np.log1p(100.0 * mag)
    flux = np.sum(np.maximum(0.0, np.diff(log_mag, axis=1, prepend=log_mag[:, :1])), axis=0)

    # Low-frequency energy novelty (40-180 Hz) accents kick drums under busy hi-hats/pads.
    nyq = 0.5 * sr
    low_env = np.zeros_like(flux)
    low_energy_ratio = 0.0
    if nyq > 200.0 and len(mono) > 32:
        sos = signal.butter(4, [min(40.0, nyq * 0.1) / nyq, min(180.0, nyq * 0.85) / nyq], btype="band", output="sos")
        low_sig = signal.sosfiltfilt(sos, mono)
        mono_rms = _rms(mono)
        low_energy_ratio = (_rms(low_sig) / mono_rms) if mono_rms > _EPS else 0.0
        sq = low_sig * low_sig
        kernel_len = max(1, hop * 2)
        n_frames = len(flux)
        centers = np.arange(n_frames) * hop
        cs = np.concatenate(([0.0], np.cumsum(sq)))
        half = kernel_len // 2
        starts = np.clip(centers - half, 0, len(sq))
        ends = np.clip(centers + half, 0, len(sq))
        widths = np.maximum(ends - starts, 1)
        rms_frames = np.sqrt((cs[ends] - cs[starts]) / widths)
        low_env = np.maximum(0.0, np.diff(rms_frames, prepend=rms_frames[:1]))

    def _norm(v: np.ndarray) -> np.ndarray:
        hi = float(np.percentile(v, 99.0)) if v.size else 0.0
        if hi <= _EPS:
            return np.zeros_like(v)
        return np.clip(v / hi, 0.0, 2.5)

    norm_flux = _norm(flux)
    norm_low = _norm(low_env)
    combined = 0.6 * norm_flux + 0.4 * norm_low
    # Remove slow local baseline via ~0.2 s boxcar and half-wave rectify
    fps = sr / float(hop)
    ma_len = max(3, int(round(0.2 * fps)))
    if ma_len % 2 == 0:
        ma_len += 1
    if len(combined) > ma_len:
        kernel = np.ones(ma_len, dtype=np.float64) / ma_len
        baseline = np.convolve(combined, kernel, mode="same")
        sharp = np.maximum(0.0, combined - 0.65 * baseline)
        low_base = np.convolve(norm_low, kernel, mode="same")
        low_sharp = np.maximum(0.0, norm_low - 0.65 * low_base)
    else:
        sharp = np.maximum(0.0, combined)
        low_sharp = np.maximum(0.0, norm_low)

    # Zero out low_sharp when signal carries negligible sub/kick content (e.g., pure high clicks)
    if low_energy_ratio < 0.15:
        low_sharp = np.zeros_like(sharp)

    # Mild Gaussian smoothing (~8 ms sigma) turns 1-frame click spikes into smooth peaks for autocorrelation
    sigma = max(1.0, 0.008 * fps)
    radius = max(2, int(round(3.0 * sigma)))
    gx = np.arange(-radius, radius + 1, dtype=np.float64)
    gauss = np.exp(-0.5 * (gx / sigma) ** 2)
    gauss /= np.sum(gauss)
    smooth = np.convolve(sharp, gauss, mode="same")
    return sharp, smooth, low_sharp, fps


def _autocorrelation(env: np.ndarray) -> np.ndarray:
    """Overlap-normalized autocorrelation via FFT."""
    n = len(env)
    if n < 4:
        return np.zeros(0, dtype=np.float64)
    x = env - float(np.mean(env))
    if float(np.sum(x * x)) <= _EPS:
        return np.zeros(n, dtype=np.float64)
    n_fft = _next_pow2(2 * n)
    spec = np.fft.rfft(x, n=n_fft)
    ac = np.fft.irfft(spec * np.conj(spec), n=n_fft)[:n]
    counts = np.arange(n, 0, -1, dtype=np.float64)
    ac = ac / np.maximum(counts, 1.0)
    if ac[0] > _EPS:
        ac = ac / ac[0]
    return np.maximum(0.0, ac)


def _interp_ac(ac: np.ndarray, lag: float) -> float:
    if lag < 0 or lag >= len(ac) - 1:
        return 0.0
    i = int(math.floor(lag))
    frac = lag - i
    return float((1.0 - frac) * ac[i] + frac * ac[i + 1])


def _parabolic_peak(values: np.ndarray, idx: int) -> float:
    if idx <= 0 or idx >= len(values) - 1:
        return float(idx)
    y0, y1, y2 = float(values[idx - 1]), float(values[idx]), float(values[idx + 1])
    denom = y0 - 2.0 * y1 + y2
    if abs(denom) <= _EPS:
        return float(idx)
    shift = 0.5 * (y0 - y2) / denom
    return float(idx + max(-0.5, min(0.5, shift)))


def _estimate_bpm_from_onset(
    sharp: np.ndarray,
    smooth: np.ndarray,
    fps: float,
    min_bpm: float,
    max_bpm: float,
) -> tuple[float, float]:
    """Return ``(bpm, confidence)`` with harmonic-comb and octave disambiguation."""
    ac = _autocorrelation(smooth)
    n = len(ac)
    if n < 16 or float(np.max(ac[1:])) <= _EPS:
        return 120.0, 0.0

    # Evaluate autocorrelation over a dense log-BPM grid (0.25 BPM resolution)
    bpm_grid = np.arange(min_bpm, max_bpm + 0.001, 0.25, dtype=np.float64)
    lags = 60.0 * fps / bpm_grid
    valid = (lags >= 2.0) & (lags < n * 0.6)
    if not np.any(valid):
        return 120.0, 0.0
    bpm_grid = bpm_grid[valid]
    lags = lags[valid]

    scores = np.zeros_like(bpm_grid)
    raw_ac = np.zeros_like(bpm_grid)
    for i, lag in enumerate(lags):
        a1 = _interp_ac(ac, float(lag))
        raw_ac[i] = a1
        a2 = _interp_ac(ac, float(2.0 * lag)) if 2.0 * lag < n * 0.85 else 0.0
        a3 = _interp_ac(ac, float(3.0 * lag)) if 3.0 * lag < n * 0.85 else 0.0
        a4 = _interp_ac(ac, float(4.0 * lag)) if 4.0 * lag < n * 0.85 else 0.0
        # Weighted harmonic comb reinforces true metrical period and its bar multiples
        w_sum = 1.0
        comb = a1
        if 2.0 * lag < n * 0.85:
            comb += 0.50 * a2
            w_sum += 0.50
        if 3.0 * lag < n * 0.85:
            comb += 0.25 * a3
            w_sum += 0.25
        if 4.0 * lag < n * 0.85:
            comb += 0.25 * a4
            w_sum += 0.25
        comb /= w_sum
        # Gentle log-normal tempo prior centered around 124 BPM breaks exact octave ties
        prior = math.exp(-0.5 * (math.log2(float(bpm_grid[i]) / 124.0) / 0.85) ** 2)
        scores[i] = comb * (0.78 + 0.22 * prior)

    best_idx = int(np.argmax(scores))
    best_bpm = float(bpm_grid[best_idx])

    # Octave disambiguation: if 2*BPM lies in range and shows strong pulse at lag/2,
    # prefer the true fundamental beat rate instead of locking to half-time bars.
    for _ in range(2):
        double_bpm = best_bpm * 2.0
        if double_bpm <= max_bpm:
            lag_double = 60.0 * fps / double_bpm
            lag_curr = 60.0 * fps / best_bpm
            if lag_double >= 2.0 and _interp_ac(ac, lag_double) >= 0.78 * max(_interp_ac(ac, lag_curr), _EPS):
                best_bpm = double_bpm
                continue
        break

    # Sub-frame parabolic refinement directly on the autocorrelation lag peak
    lag_est = 60.0 * fps / best_bpm
    lag_int = int(round(lag_est))
    search_lo = max(2, lag_int - 3)
    search_hi = min(n - 2, lag_int + 4)
    if search_hi > search_lo:
        local_peak = search_lo + int(np.argmax(ac[search_lo:search_hi]))
        refined_lag = _parabolic_peak(ac, local_peak)
        if refined_lag > 0:
            cand_bpm = 60.0 * fps / refined_lag
            if min_bpm <= cand_bpm <= max_bpm:
                best_bpm = cand_bpm

    # Phase-comb fine sweep around best_bpm (±1.0% at 0.05 BPM step) using sharp onset peaks
    fine_bpms = np.linspace(max(min_bpm, best_bpm * 0.99), min(max_bpm, best_bpm * 1.01), 41)
    best_comb_score = -1.0
    refined_bpm = best_bpm
    env_len = len(sharp)
    for cand in fine_bpms:
        period_f = 60.0 * fps / float(cand)
        if period_f < 2.0:
            continue
        # Test 24 phase offsets spanning one beat period
        n_phases = min(24, max(8, int(round(period_f))))
        phases = np.linspace(0.0, period_f, n_phases, endpoint=False)
        max_p_score = 0.0
        for ph in phases:
            idxs = np.round(np.arange(ph, env_len, period_f)).astype(np.int64)
            idxs = idxs[(idxs >= 0) & (idxs < env_len)]
            if idxs.size:
                val = float(np.mean(sharp[idxs]))
                if val > max_p_score:
                    max_p_score = val
        if max_p_score > best_comb_score:
            best_comb_score = max_p_score
            refined_bpm = float(cand)

    median_score = float(np.median(scores)) + _EPS
    peak_score = float(scores[best_idx])
    snr_ratio = peak_score / median_score
    raw_strength = _interp_ac(ac, 60.0 * fps / refined_bpm)
    confidence = float(np.clip(0.55 * raw_strength + 0.45 * min(1.0, (snr_ratio - 1.0) / 3.0), 0.0, 1.0))
    return refined_bpm, confidence


def _label_phrase(idx: int, total: int, energy_norm: float) -> str:
    if idx == 0 and energy_norm < 0.72:
        return "intro"
    if idx == total - 1 and total > 1 and energy_norm < 0.72:
        return "outro"
    if energy_norm >= 0.82:
        return "peak"
    if energy_norm >= 0.58:
        return "groove"
    if energy_norm >= 0.35:
        return "buildup"
    return "breakdown"


def analyze_track_grid(
    audio: Any,
    sr: int,
    *,
    min_bpm: float = 60.0,
    max_bpm: float = 180.0,
    beats_per_bar: int = 4,
    phrase_bars: int = 8,
) -> dict[str, Any]:
    """Detect BPM, beat grid timestamps, downbeat phase, and bar/phrase energy segmentation."""
    rate = _validate_sr(sr)
    if min_bpm <= 0 or max_bpm <= min_bpm or not (math.isfinite(min_bpm) and math.isfinite(max_bpm)):
        raise ValueError(f"invalid BPM bounds: min_bpm={min_bpm}, max_bpm={max_bpm}")
    if beats_per_bar < 1:
        raise ValueError(f"beats_per_bar must be >= 1, got {beats_per_bar}")
    if phrase_bars < 1:
        raise ValueError(f"phrase_bars must be >= 1, got {phrase_bars}")

    arr2, _ = _to_2d(audio)
    mono = _to_mono(arr2)
    duration_s = float(len(mono) / rate)

    if _rms(mono) < _SILENCE_RMS:
        return {
            "sample_rate": rate,
            "duration_s": duration_s,
            "is_silent": True,
            "tempo_bpm": None,
            "bpm_confidence": 0.0,
            "beat_period_s": None,
            "beats_per_bar": int(beats_per_bar),
            "first_beat_s": None,
            "beat_times_s": [],
            "downbeat_phase": 0,
            "downbeat_times_s": [],
            "bar_times_s": [],
            "bar_energies": [],
            "phrase_bars": int(phrase_bars),
            "phrases": [],
        }

    sharp, smooth, low_sharp, fps = _onset_envelopes(mono, rate)
    if sharp.size < 8:
        return {
            "sample_rate": rate,
            "duration_s": duration_s,
            "is_silent": False,
            "tempo_bpm": None,
            "bpm_confidence": 0.0,
            "beat_period_s": None,
            "beats_per_bar": int(beats_per_bar),
            "first_beat_s": None,
            "beat_times_s": [],
            "downbeat_phase": 0,
            "downbeat_times_s": [],
            "bar_times_s": [],
            "bar_energies": [],
            "phrase_bars": int(phrase_bars),
            "phrases": [],
        }

    bpm, confidence = _estimate_bpm_from_onset(sharp, smooth, fps, float(min_bpm), float(max_bpm))
    beat_period_s = 60.0 / bpm
    period_f = beat_period_s * fps

    # Lock grid phase to low-band kick onsets when present so offbeat hi-hats do not shift the grid by half a beat.
    phase_env = (0.8 * low_sharp + 0.2 * sharp) if float(np.max(low_sharp)) > _EPS else sharp
    n_offsets = max(16, int(math.ceil(period_f * 2.0)))
    offsets = np.linspace(0.0, period_f, n_offsets, endpoint=False)
    best_offset = 0.0
    best_strength = -1.0
    env_len = len(phase_env)
    for off in offsets:
        idxs = np.round(np.arange(off, env_len, period_f)).astype(np.int64)
        idxs = idxs[(idxs >= 0) & (idxs < env_len)]
        if idxs.size:
            strength = float(np.sum(phase_env[idxs]))
            if strength > best_strength:
                best_strength = strength
                best_offset = float(off)

    first_beat_s = best_offset / fps
    beat_times: list[float] = []
    t = first_beat_s
    while t < duration_s:
        beat_times.append(round(float(t), 6))
        t += beat_period_s

    # Downbeat phase selection: maximize combined onset strength + low-end energy at bar starts
    win_half = max(1, int(round(0.04 * rate)))
    nyq = 0.5 * rate
    if nyq > 200.0 and len(mono) > 32:
        sos = signal.butter(4, min(180.0, nyq * 0.85) / nyq, btype="low", output="sos")
        low_mono = signal.sosfiltfilt(sos, mono)
    else:
        low_mono = mono

    phase_scores: list[float] = []
    for phase in range(beats_per_bar):
        score = 0.0
        count = 0
        for bt in beat_times[phase::beats_per_bar]:
            fi = int(round(bt * fps))
            onset_val = float(np.max(sharp[max(0, fi - 1):min(env_len, fi + 2)])) if 0 <= fi < env_len else 0.0
            si = int(round(bt * rate))
            seg = low_mono[max(0, si):min(len(low_mono), si + win_half * 2)]
            low_rms = _rms(seg)
            score += onset_val + 2.0 * low_rms
            count += 1
        phase_scores.append(score / max(count, 1))

    downbeat_phase = max(range(beats_per_bar), key=lambda p: (phase_scores[p], -p)) if beat_times else 0
    downbeat_times = beat_times[downbeat_phase::beats_per_bar]

    bar_energies: list[float] = []
    for idx, bar_start in enumerate(downbeat_times):
        bar_end = downbeat_times[idx + 1] if idx + 1 < len(downbeat_times) else duration_s
        s0 = max(0, int(round(bar_start * rate)))
        s1 = min(len(mono), max(s0 + 1, int(round(bar_end * rate))))
        bar_energies.append(round(_rms(mono[s0:s1]), 6))

    phrases: list[dict[str, Any]] = []
    if downbeat_times:
        n_bars = len(downbeat_times)
        n_phrases = int(math.ceil(n_bars / phrase_bars))
        raw_phrase_rms: list[float] = []
        raw_ranges: list[tuple[int, int, float, float]] = []
        for p_idx in range(n_phrases):
            b0 = p_idx * phrase_bars
            b1 = min(n_bars, b0 + phrase_bars)
            t0 = downbeat_times[b0]
            t1 = downbeat_times[b1] if b1 < n_bars else duration_s
            s0 = max(0, int(round(t0 * rate)))
            s1 = min(len(mono), max(s0 + 1, int(round(t1 * rate))))
            seg = mono[s0:s1]
            raw_phrase_rms.append(_rms(seg))
            raw_ranges.append((b0, b1, t0, t1))
        max_p_rms = max(raw_phrase_rms) if raw_phrase_rms else 0.0
        for p_idx, ((b0, b1, t0, t1), p_rms) in enumerate(zip(raw_ranges, raw_phrase_rms)):
            s0 = max(0, int(round(t0 * rate)))
            s1 = min(len(mono), max(s0 + 1, int(round(t1 * rate))))
            e_norm = (p_rms / max_p_rms) if max_p_rms > _EPS else 0.0
            phrases.append({
                "phrase_index": p_idx,
                "start_bar": b0,
                "end_bar": b1,
                "start_s": round(float(t0), 6),
                "end_s": round(float(t1), 6),
                "rms": round(float(p_rms), 6),
                "peak": round(_peak(mono[s0:s1]), 6),
                "energy_norm": round(float(e_norm), 4),
                "label": _label_phrase(p_idx, n_phrases, e_norm),
            })

    return {
        "sample_rate": rate,
        "duration_s": round(duration_s, 6),
        "is_silent": False,
        "tempo_bpm": round(float(bpm), 3),
        "bpm_confidence": round(float(confidence), 4),
        "beat_period_s": round(float(beat_period_s), 6),
        "beats_per_bar": int(beats_per_bar),
        "first_beat_s": round(float(first_beat_s), 6),
        "beat_times_s": beat_times,
        "downbeat_phase": int(downbeat_phase),
        "downbeat_times_s": downbeat_times,
        "bar_times_s": downbeat_times,
        "bar_energies": bar_energies,
        "phrase_bars": int(phrase_bars),
        "phrases": phrases,
    }


# ---------------------------------------------------------------------------
# 2. Musical key detection, Camelot Wheel, and harmonic setlist ordering
# ---------------------------------------------------------------------------


def _parse_key_mode(key: str, mode: str | None = None) -> tuple[int, str]:
    text = key.strip()
    if not text:
        raise ValueError("key must be non-empty")
    resolved_mode = mode.strip().lower() if mode is not None else None
    parts = text.replace("-", " ").split()
    note_token = parts[0]
    if resolved_mode is None:
        if len(parts) >= 2:
            resolved_mode = parts[1].lower()
        elif len(note_token) >= 2 and note_token.endswith("m") and not note_token.lower().endswith("dim"):
            resolved_mode = "minor"
            note_token = note_token[:-1]
        else:
            resolved_mode = "major"
    if resolved_mode in ("maj", "major", "m_maj", "ionian"):
        norm_mode = "major"
    elif resolved_mode in ("min", "minor", "m", "aeolian"):
        norm_mode = "minor"
    else:
        raise ValueError(f"unsupported mode {resolved_mode!r}; expected 'major' or 'minor'")
    norm_note = note_token[0].upper() + note_token[1:].upper()
    if norm_note not in _NOTE_TO_PC:
        raise ValueError(f"unrecognized key tonic {note_token!r}")
    return _NOTE_TO_PC[norm_note], norm_mode


def camelot_code(key: str, mode: str | None = None) -> str:
    """Map a musical key/mode (e.g. ``('A', 'minor')``, ``'C major'``, ``'F#m'``) to Camelot ``'1A'..'12B'``."""
    pc, norm_mode = _parse_key_mode(key, mode)
    return _PC_MODE_TO_CAMELOT[(pc, norm_mode)]


def _parse_camelot(code: str) -> tuple[int, str]:
    text = code.strip().upper()
    if len(text) not in (2, 3) or text[-1] not in ("A", "B"):
        raise ValueError(f"invalid Camelot code {code!r}; expected '1A'..'12B'")
    num_str = text[:-1]
    if not num_str.isdigit():
        raise ValueError(f"invalid Camelot code {code!r}; expected '1A'..'12B'")
    num = int(num_str)
    if not 1 <= num <= 12:
        raise ValueError(f"invalid Camelot number in {code!r}; expected 1..12")
    return num, text[-1]


def harmonic_compatibility(code_a: str, code_b: str) -> dict[str, Any]:
    """Score Camelot Wheel compatibility symmetrically across all ``1A..12A`` / ``1B..12B`` pairs."""
    num_a, letter_a = _parse_camelot(code_a)
    num_b, letter_b = _parse_camelot(code_b)
    norm_a = f"{num_a}{letter_a}"
    norm_b = f"{num_b}{letter_b}"
    same_mode = letter_a == letter_b
    cw = (num_b - num_a) % 12
    dist = min(cw, 12 - cw)
    signed_step = cw if cw <= 6 else cw - 12

    if dist == 0 and same_mode:
        score, relation = 1.00, "exact"
    elif dist == 0 and not same_mode:
        score, relation = 0.95, "relative"
    elif dist == 1 and same_mode:
        score, relation = 0.90, "adjacent"
    elif dist == 2 and same_mode:
        score = 0.80
        relation = "energy_boost" if cw == 2 else "energy_drop"
    elif dist == 5 and same_mode:
        score = 0.72
        relation = "energy_jump" if cw == 7 else "energy_step_down"
    elif dist == 1 and not same_mode:
        score, relation = 0.70, "diagonal"
    elif dist == 2 and not same_mode:
        score, relation = 0.50, "distant_cross"
    elif dist == 3 and same_mode:
        score, relation = 0.45, "minor_third"
    elif dist == 3 and not same_mode:
        score, relation = 0.45, "parallel_shift"
    elif dist == 4 and same_mode:
        score, relation = 0.35, "major_third"
    elif dist == 4 and not same_mode:
        score, relation = 0.30, "distant_cross"
    elif dist == 5 and not same_mode:
        score, relation = 0.25, "semitone_cross"
    else:
        score, relation = 0.10, "tritone_clash"

    return {
        "code_a": norm_a,
        "code_b": norm_b,
        "score": round(score, 4),
        "relation": relation,
        "delta_steps": int(signed_step),
        "directed_step": int(cw),
        "distance": int(dist),
        "same_mode": same_mode,
        "compatible": score >= 0.70,
    }


def _compute_chromagram(mono: np.ndarray, sr: int) -> np.ndarray:
    """Compute a normalized 12-bin chromagram (C..B) using high-resolution Hann STFT."""
    # Target <= 3 Hz/bin so low bass fundamentals (65-130 Hz) resolve cleanly
    desired = max(4096, int(round(sr / 2.7)))
    n_fft = min(32768, _next_pow2(desired))
    nperseg = min(len(mono), min(n_fft, max(1024, _next_pow2(int(round(sr * 0.2))))))
    if nperseg < 64:
        nperseg = len(mono)
    n_fft = max(n_fft, _next_pow2(nperseg))
    hop = max(64, nperseg // 4)
    noverlap = max(0, nperseg - hop)

    freqs, _, stft_mat = signal.stft(
        mono,
        fs=sr,
        window="hann",
        nperseg=nperseg,
        noverlap=noverlap,
        nfft=n_fft,
        boundary="zeros",
        padded=True,
    )
    mag = np.mean(np.abs(stft_mat), axis=1)
    band = (freqs >= 55.0) & (freqs <= min(3000.0, 0.45 * sr))
    if not np.any(band):
        return np.zeros(12, dtype=np.float64)
    bf = freqs[band]
    bm = mag[band]
    midi = 69.0 + 12.0 * np.log2(bf / 440.0)
    # Fold fractional semitone into [0, 12) and apply smooth Gaussian bin kernel
    chroma = np.zeros(12, dtype=np.float64)
    for pc in range(12):
        diff = ((midi - pc + 6.0) % 12.0) - 6.0
        weights = np.exp(-0.5 * (diff / 0.22) ** 2)
        chroma[pc] = float(np.sum(bm * weights))
    total = float(np.sum(chroma))
    if total > _EPS:
        chroma /= total
    return chroma


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - float(np.mean(a))
    bc = b - float(np.mean(b))
    denom = float(np.linalg.norm(ac) * np.linalg.norm(bc))
    if denom <= _EPS:
        return 0.0
    return float(np.dot(ac, bc) / denom)


def detect_musical_key(audio: Any, sr: int) -> dict[str, Any]:
    """Estimate musical key, mode, and Camelot code using chromagram + Krumhansl-Schmuckler profiles."""
    rate = _validate_sr(sr)
    arr2, _ = _to_2d(audio)
    mono = _to_mono(arr2)
    if _rms(mono) < _SILENCE_RMS:
        return {
            "key": None,
            "mode": None,
            "label": None,
            "camelot": None,
            "confidence": 0.0,
            "correlation": 0.0,
            "runner_up": None,
            "chroma": [0.0] * 12,
        }
    chroma = _compute_chromagram(mono, rate)
    if float(np.sum(chroma)) <= _EPS:
        return {
            "key": None,
            "mode": None,
            "label": None,
            "camelot": None,
            "confidence": 0.0,
            "correlation": 0.0,
            "runner_up": None,
            "chroma": [0.0] * 12,
        }
    candidates: list[tuple[float, int, str]] = []
    for pc in range(12):
        candidates.append((_pearson(chroma, np.roll(KRUMHANSL_MAJOR, pc)), pc, "major"))
        candidates.append((_pearson(chroma, np.roll(KRUMHANSL_MINOR, pc)), pc, "minor"))
    candidates.sort(key=lambda item: item[0], reverse=True)
    best_r, best_pc, best_mode = candidates[0]
    ru_r, ru_pc, ru_mode = candidates[1]
    margin = max(0.0, best_r - ru_r)
    confidence = float(np.clip(0.55 * max(0.0, best_r) + 0.45 * min(1.0, margin / 0.25), 0.0, 1.0))
    tonic = PITCH_CLASSES[best_pc]
    ru_tonic = PITCH_CLASSES[ru_pc]
    return {
        "key": tonic,
        "mode": best_mode,
        "label": f"{tonic} {best_mode}",
        "camelot": _PC_MODE_TO_CAMELOT[(best_pc, best_mode)],
        "confidence": round(confidence, 4),
        "correlation": round(float(best_r), 4),
        "runner_up": {
            "key": ru_tonic,
            "mode": ru_mode,
            "camelot": _PC_MODE_TO_CAMELOT[(ru_pc, ru_mode)],
            "correlation": round(float(ru_r), 4),
        },
        "chroma": [round(float(v), 5) for v in chroma],
    }


def _track_camelot(track: Mapping[str, Any]) -> str | None:
    if track.get("camelot"):
        num, letter = _parse_camelot(str(track["camelot"]))
        return f"{num}{letter}"
    key = track.get("key")
    if key:
        return camelot_code(str(key), track.get("mode"))
    return None


def _pair_transition_affinity(
    a: Mapping[str, Any],
    b: Mapping[str, Any],
    bpm_weight: float,
    energy_weight: float,
) -> float:
    code_a = _track_camelot(a)
    code_b = _track_camelot(b)
    has_h = code_a is not None and code_b is not None
    h_score = harmonic_compatibility(code_a, code_b)["score"] if has_h else 0.5

    bpm_a, bpm_b = a.get("bpm"), b.get("bpm")
    has_bpm = bpm_a is not None and bpm_b is not None and float(bpm_a) > 0 and float(bpm_b) > 0
    t_score = 0.0
    if has_bpm:
        ba, bb = float(bpm_a), float(bpm_b)
        oct_diff = min(
            abs(math.log2(bb / ba)),
            abs(math.log2((2.0 * bb) / ba)),
            abs(math.log2(bb / (2.0 * ba))),
        )
        t_score = math.exp(-((oct_diff / 0.12) ** 2))

    en_a, en_b = a.get("energy"), b.get("energy")
    has_en = en_a is not None and en_b is not None
    e_score = 0.0
    if has_en:
        delta = float(en_b) - float(en_a)
        # Prefer smooth continuity or gentle upward build
        e_score = float(np.clip(1.0 - abs(delta) + (0.08 if 0.0 <= delta <= 0.25 else 0.0), 0.0, 1.0))

    hw = max(0.0, 1.0 - bpm_weight - energy_weight) if has_h else 0.0
    bw = bpm_weight if has_bpm else 0.0
    ew = energy_weight if has_en else 0.0
    w_tot = hw + bw + ew
    if w_tot <= _EPS:
        return h_score
    return (hw * h_score + bw * t_score + ew * e_score) / w_tot


def order_harmonic_setlist(
    tracks: Sequence[Mapping[str, Any]],
    *,
    bpm_weight: float = 0.30,
    energy_weight: float = 0.10,
    start_index: int | None = None,
) -> list[dict[str, Any]]:
    """Order tracks to maximize cumulative Camelot harmonic (and optional BPM/energy) flow.

    Uses exact Held-Karp dynamic programming for ``<= 10`` tracks and multi-start greedy
    with 2-opt refinement for larger crates. Does not mutate input dicts.
    """
    n = len(tracks)
    if n == 0:
        return []
    if n == 1:
        return [dict(tracks[0])]
    if start_index is not None and not (0 <= start_index < n):
        raise ValueError(f"start_index {start_index} out of range for {n} tracks")

    mat = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(n):
            if i != j:
                mat[i, j] = _pair_transition_affinity(tracks[i], tracks[j], bpm_weight, energy_weight)

    def _path_score(order: Sequence[int]) -> float:
        return float(sum(mat[order[k], order[k + 1]] for k in range(len(order) - 1)))

    if n <= 10:
        full_mask = (1 << n) - 1
        dp = np.full((1 << n, n), -1e18, dtype=np.float64)
        parent = np.full((1 << n, n), -1, dtype=np.int32)
        starts = [start_index] if start_index is not None else list(range(n))
        for s in starts:
            dp[1 << s, s] = 0.0
        for mask in range(1, full_mask + 1):
            for last in range(n):
                cur = dp[mask, last]
                if cur < -1e17:
                    continue
                rem = full_mask ^ mask
                while rem:
                    lsb = rem & -rem
                    nxt = lsb.bit_length() - 1
                    rem ^= lsb
                    nmask = mask | lsb
                    cand = cur + mat[last, nxt]
                    if cand > dp[nmask, nxt] + 1e-12:
                        dp[nmask, nxt] = cand
                        parent[nmask, nxt] = last
        best_last = int(np.argmax(dp[full_mask]))
        order_rev: list[int] = []
        mask = full_mask
        cur_node = best_last
        while cur_node != -1:
            order_rev.append(cur_node)
            prev = int(parent[mask, cur_node])
            mask ^= 1 << cur_node
            cur_node = prev
        best_order = order_rev[::-1]
    else:
        starts = [start_index] if start_index is not None else list(range(min(n, 48)))
        best_order = list(range(n))
        best_val = -1e18
        for s in starts:
            remaining = set(range(n)) - {s}
            route = [s]
            while remaining:
                cur = route[-1]
                nxt = max(remaining, key=lambda idx: (mat[cur, idx], -idx))
                route.append(nxt)
                remaining.remove(nxt)
            # 2-opt segment reversal refinement
            improved = True
            while improved:
                improved = False
                cur_score = _path_score(route)
                for i in range(1 if start_index is not None else 0, n - 1):
                    for j in range(i + 1, n):
                        cand_route = route[:i] + route[i:j + 1][::-1] + route[j + 1:]
                        cand_score = _path_score(cand_route)
                        if cand_score > cur_score + 1e-9:
                            route = cand_route
                            cur_score = cand_score
                            improved = True
            val = _path_score(route)
            if val > best_val + 1e-12:
                best_val = val
                best_order = route

    return [dict(tracks[i]) for i in best_order]


# ---------------------------------------------------------------------------
# 3. STFT phase vocoder time-stretch, pitch shift, and beatmatching
# ---------------------------------------------------------------------------


def _wrap_pi(phase: np.ndarray) -> np.ndarray:
    return (phase + np.pi) % (2.0 * np.pi) - np.pi


def _find_spectral_peaks(mag: np.ndarray) -> np.ndarray:
    """Return sorted bin indices of local spectral maxima."""
    if mag.size < 3:
        return np.zeros(0, dtype=np.int64)
    is_peak = (mag[1:-1] >= mag[:-2]) & (mag[1:-1] > mag[2:])
    peaks = np.nonzero(is_peak)[0] + 1
    if peaks.size == 0:
        return np.array([int(np.argmax(mag))], dtype=np.int64)
    return peaks


def time_stretch_phase_vocoder(
    audio: Any,
    rate: float,
    *,
    n_fft: int = 2048,
    hop_length: int | None = None,
    phase_lock: bool = True,
) -> np.ndarray:
    """Time-stretch audio via STFT phase vocoder with optional identity phase locking.

    ``rate > 1.0`` speeds up (shorter output: ``len_out ≈ len_in / rate``).
    ``rate < 1.0`` slows down (longer output: ``len_out ≈ len_in / rate``).
    Preserves pitch and stereo phase relationships across channels.
    """
    if not math.isfinite(rate) or rate <= 0.0:
        raise ValueError(f"stretch rate must be finite and positive, got {rate!r}")
    if n_fft < 16 or (n_fft & (n_fft - 1)) != 0:
        raise ValueError(f"n_fft must be a power of 2 >= 16, got {n_fft}")
    arr2, was_mono = _to_2d(audio)
    n_in, n_ch = arr2.shape
    if abs(rate - 1.0) < 1e-9:
        return _restore_shape(arr2, was_mono)

    expected_len = max(1, int(round(n_in / rate)))
    # Clamp FFT window cleanly on very short inputs
    fft_n = n_fft
    while fft_n > 32 and n_in < fft_n // 2:
        fft_n //= 2
    ha = hop_length if hop_length is not None else fft_n // 4
    ha = max(1, min(ha, fft_n // 2))
    hs = ha

    # Periodic Hann window for exact WOLA / COLA normalization
    win = np.hanning(fft_n + 1)[:-1].astype(np.float64)
    pad = fft_n // 2
    padded = np.pad(arr2, ((pad, pad + fft_n), (0, 0)), mode="constant")
    n_frames_in = 1 + (padded.shape[0] - fft_n) // ha
    if n_frames_in < 2:
        return _restore_shape(np.resize(arr2, (expected_len, n_ch)), was_mono)

    # Vectorized analysis STFT per channel: shape (n_ch, n_bins, n_frames_in)
    n_bins = fft_n // 2 + 1
    idx_frames = np.arange(n_frames_in) * ha
    stft_all = np.empty((n_ch, n_bins, n_frames_in), dtype=np.complex128)
    for c in range(n_ch):
        windows = np.lib.stride_tricks.sliding_window_view(padded[:, c], fft_n)[idx_frames]
        stft_all[c] = np.fft.rfft(windows * win[None, :], axis=1).T

    omega = (2.0 * np.pi * np.arange(n_bins, dtype=np.float64)) / float(fft_n)
    n_frames_out = max(1, int(math.ceil((expected_len + pad + fft_n) / float(hs))))
    out_buf_len = (n_frames_out - 1) * hs + fft_n
    out_buf = np.zeros((out_buf_len, n_ch), dtype=np.float64)
    win_sq = win * win
    norm_buf = np.zeros(out_buf_len, dtype=np.float64)

    syn_phase = np.angle(stft_all[:, :, 0])
    bins_idx = np.arange(n_bins, dtype=np.int64)
    max_t = float(n_frames_in - 1)

    for m in range(n_frames_out):
        t = min(m * rate * (hs / float(ha)), max_t)
        k = min(int(math.floor(t)), n_frames_in - 2)
        frac = t - k
        x0 = stft_all[:, :, k]
        x1 = stft_all[:, :, k + 1]
        mag = (1.0 - frac) * np.abs(x0) + frac * np.abs(x1)

        if m > 0:
            dphi = np.angle(x1) - np.angle(x0)
            delta = _wrap_pi(dphi - omega[None, :] * ha)
            omega_inst = omega[None, :] + delta / float(ha)
            raw_phase = syn_phase + omega_inst * hs

            if phase_lock:
                # Joint peak detection keeps stereo image phase-coherent
                mag_joint = np.sqrt(np.mean(mag * mag, axis=0))
                peaks = _find_spectral_peaks(mag_joint)
                if peaks.size > 0:
                    # Assign every bin to its nearest peak via midpoints
                    midpoints = 0.5 * (peaks[:-1] + peaks[1:])
                    nearest = peaks[np.searchsorted(midpoints, bins_idx)]
                    orig_phase = np.angle(x0) if frac < 0.5 else np.angle(x1)
                    locked = np.empty_like(raw_phase)
                    for c in range(n_ch):
                        locked[c] = raw_phase[c, nearest] + (orig_phase[c] - orig_phase[c, nearest])
                    syn_phase = locked
                else:
                    syn_phase = raw_phase
            else:
                syn_phase = raw_phase

        pos = m * hs
        norm_buf[pos:pos + fft_n] += win_sq
        for c in range(n_ch):
            spec = mag[c] * np.exp(1j * syn_phase[c])
            frame_td = np.fft.irfft(spec, n=fft_n) * win
            out_buf[pos:pos + fft_n, c] += frame_td

    safe_norm = np.where(norm_buf > 1e-8, norm_buf, 1.0)
    out_buf /= safe_norm[:, None]
    sliced = out_buf[pad:pad + expected_len]
    if sliced.shape[0] < expected_len:
        sliced = np.pad(sliced, ((0, expected_len - sliced.shape[0]), (0, 0)), mode="constant")
    return _restore_shape(sliced, was_mono)


def _resample_exact(arr2: np.ndarray, target_len: int) -> np.ndarray:
    """High-quality length-exact resampling using reflect-padded polyphase/FFT resampling."""
    n_in, n_ch = arr2.shape
    if target_len <= 0:
        raise ValueError(f"target_len must be positive, got {target_len}")
    if target_len == n_in:
        return arr2.copy()
    if n_in < 4:
        x_old = np.linspace(0.0, 1.0, n_in)
        x_new = np.linspace(0.0, 1.0, target_len)
        return np.column_stack([np.interp(x_new, x_old, arr2[:, c]) for c in range(n_ch)])

    # Reflect-pad edges to eliminate wrap-around ringing when using Fourier resampling
    pad_in = min(n_in - 1, 256)
    ratio = target_len / float(n_in)
    pad_out = int(round(pad_in * ratio))
    # Ensure exact integer target length by passing explicit total target count
    padded = np.pad(arr2, ((pad_in, pad_in), (0, 0)), mode="reflect")
    total_target = target_len + 2 * pad_out
    res = signal.resample(padded, total_target, axis=0)
    return res[pad_out:pad_out + target_len].copy()


def pitch_shift_semitones(
    audio: Any,
    sr: int,
    semitones: float,
    *,
    n_fft: int = 2048,
    hop_length: int | None = None,
) -> np.ndarray:
    """Shift pitch by ``semitones`` while keeping original duration unchanged."""
    _validate_sr(sr)
    if not math.isfinite(semitones):
        raise ValueError(f"semitones must be finite, got {semitones!r}")
    if abs(semitones) > 36.0:
        raise ValueError(f"semitones out of supported range [-36, 36], got {semitones}")
    arr2, was_mono = _to_2d(audio)
    if abs(semitones) < 1e-9:
        return _restore_shape(arr2, was_mono)
    factor = 2.0 ** (semitones / 12.0)
    # Time-stretch by 1/factor (duration * factor), then resample back to original length
    stretched = time_stretch_phase_vocoder(arr2, 1.0 / factor, n_fft=n_fft, hop_length=hop_length, phase_lock=True)
    shifted = _resample_exact(stretched, arr2.shape[0])
    return _restore_shape(shifted, was_mono)


def beatmatch_deck(
    deck_b: Any,
    sr: int,
    src_bpm: float,
    target_bpm: float,
    *,
    key_lock: bool = True,
    semitone_shift: float = 0.0,
    n_fft: int = 2048,
    hop_length: int | None = None,
) -> np.ndarray:
    """Match ``deck_b`` tempo from ``src_bpm`` to ``target_bpm`` (and optional key shift).

    When ``key_lock=True``, uses the STFT phase vocoder so tempo changes without pitch shift.
    When ``key_lock=False``, performs classic turntable varispeed resampling.
    """
    rate_hz = _validate_sr(sr)
    if not (math.isfinite(src_bpm) and src_bpm > 0):
        raise ValueError(f"src_bpm must be finite and positive, got {src_bpm!r}")
    if not (math.isfinite(target_bpm) and target_bpm > 0):
        raise ValueError(f"target_bpm must be finite and positive, got {target_bpm!r}")
    if not math.isfinite(semitone_shift):
        raise ValueError(f"semitone_shift must be finite, got {semitone_shift!r}")
    arr2, was_mono = _to_2d(deck_b)
    stretch_rate = float(target_bpm) / float(src_bpm)

    if key_lock:
        matched = time_stretch_phase_vocoder(arr2, stretch_rate, n_fft=n_fft, hop_length=hop_length, phase_lock=True)
    else:
        target_len = max(1, int(round(arr2.shape[0] / stretch_rate)))
        matched = _resample_exact(arr2, target_len)

    if abs(semitone_shift) > 1e-9:
        matched = pitch_shift_semitones(matched, rate_hz, semitone_shift, n_fft=n_fft, hop_length=hop_length)
    return _restore_shape(matched, was_mono)


# ---------------------------------------------------------------------------
# 4. 4th-order Linkwitz-Riley phase-coherent 3-band DJ isolator
# ---------------------------------------------------------------------------


def _lr4_sos(sr: int, cutoff_hz: float, btype: str) -> np.ndarray:
    """Build a 4th-order Linkwitz-Riley SOS filter by cascading two 2nd-order Butterworth sections."""
    nyq = 0.5 * sr
    wn = float(cutoff_hz) / nyq
    if not (0.0 < wn < 1.0):
        raise ValueError(f"crossover frequency {cutoff_hz} Hz must lie in (0, {nyq}) Hz")
    b2 = signal.butter(2, wn, btype=btype, output="sos")
    return np.vstack([b2, b2])


def _split_lr4_bands(arr2: np.ndarray, sr: int, low_hz: float, high_hz: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Split audio into phase-aligned ``(low, mid, high)`` bands whose sum is exact unit-magnitude allpass.

    Passing ``low`` through the complementary LR4 split at ``high_hz`` (i.e. ``LP2 + HP2 = AP2``)
    keeps ``low`` phase-aligned with ``mid + high``, so unity gains yield 0.000 dB ripple everywhere.
    """
    if not (0.0 < low_hz < high_hz < 0.5 * sr):
        raise ValueError(f"require 0 < low_hz < high_hz < Nyquist ({0.5 * sr}), got {low_hz}, {high_hz}")
    lp_lo = _lr4_sos(sr, low_hz, "low")
    hp_lo = _lr4_sos(sr, low_hz, "high")
    lp_hi = _lr4_sos(sr, high_hz, "low")
    hp_hi = _lr4_sos(sr, high_hz, "high")

    low_raw = signal.sosfilt(lp_lo, arr2, axis=0)
    mid_high = signal.sosfilt(hp_lo, arr2, axis=0)

    low_aligned = signal.sosfilt(lp_hi, low_raw, axis=0) + signal.sosfilt(hp_hi, low_raw, axis=0)
    mid = signal.sosfilt(lp_hi, mid_high, axis=0)
    high = signal.sosfilt(hp_hi, mid_high, axis=0)
    return low_aligned, mid, high


def dj_isolator_3band(
    audio: Any,
    sr: int,
    low_gain: float | np.ndarray = 1.0,
    mid_gain: float | np.ndarray = 1.0,
    high_gain: float | np.ndarray = 1.0,
    *,
    low_hz: float = 250.0,
    high_hz: float = 2500.0,
) -> np.ndarray:
    """Apply a phase-coherent 4th-order Linkwitz-Riley 3-band DJ isolator with true full-kill (``0.0``).

    Each band gain may be a non-negative scalar (``0.0`` = full kill, ``1.0`` = unity)
    or a 1D per-sample envelope matching audio length.
    """
    rate = _validate_sr(sr)
    arr2, was_mono = _to_2d(audio)
    low, mid, high = _split_lr4_bands(arr2, rate, float(low_hz), float(high_hz))

    def _gain_col(g: float | np.ndarray, name: str) -> float | np.ndarray:
        if isinstance(g, (int, float, np.number)):
            gf = float(g)
            if not math.isfinite(gf) or gf < 0.0:
                raise ValueError(f"{name} must be finite and >= 0, got {g!r}")
            return gf
        ga = np.asarray(g, dtype=np.float64)
        if ga.shape != (arr2.shape[0],) or not np.all(np.isfinite(ga)) or np.any(ga < 0.0):
            raise ValueError(f"{name} envelope must be finite non-negative 1D of length {arr2.shape[0]}")
        return ga[:, None]

    gl = _gain_col(low_gain, "low_gain")
    gm = _gain_col(mid_gain, "mid_gain")
    gh = _gain_col(high_gain, "high_gain")
    out = low * gl + mid * gm + high * gh
    return _restore_shape(out, was_mono)


# ---------------------------------------------------------------------------
# 5. DJ transitions and multi-track mix builder
# ---------------------------------------------------------------------------


def _cosine_ramp(n: int, up: bool = True) -> np.ndarray:
    if n <= 0:
        return np.zeros(0, dtype=np.float64)
    u = np.linspace(0.0, 1.0, n, endpoint=True)
    curve = 0.5 - 0.5 * np.cos(np.pi * u)
    return curve if up else (1.0 - curve)


def _sweep_filter(arr2: np.ndarray, sr: int, start_hz: float, end_hz: float, btype: str) -> np.ndarray:
    """Click-free time-varying Butterworth filter sweep via Hann overlap-add blocks."""
    n_samples, n_ch = arr2.shape
    if n_samples < 32:
        return arr2.copy()
    nyq = 0.5 * sr
    f0 = max(20.0, min(start_hz, nyq * 0.92))
    f1 = max(20.0, min(end_hz, nyq * 0.92))
    # 50%-overlapping Hann blocks (~80 ms) give C1 continuity across changing cutoffs
    n_blocks = max(6, min(48, int(round(n_samples / max(sr * 0.04, 64.0)))))
    hop = max(16, int(math.ceil(n_samples / float(n_blocks))))
    win_len = hop * 2
    win = np.hanning(win_len + 1)[:-1].astype(np.float64)
    pad = win_len
    padded = np.pad(arr2, ((pad, pad + win_len), (0, 0)), mode="reflect")
    out = np.zeros_like(padded)
    wsum = np.zeros(padded.shape[0], dtype=np.float64)

    n_steps = int(math.ceil((n_samples + win_len) / float(hop)))
    for b in range(n_steps):
        pos = max(0, pad - hop + b * hop)
        if pos + win_len > padded.shape[0]:
            break
        center_sample = pos + hop - pad
        u = float(np.clip(center_sample / max(n_samples - 1, 1), 0.0, 1.0))
        cutoff = f0 * ((f1 / f0) ** u)
        sos = signal.butter(2, cutoff / nyq, btype=btype, output="sos")
        # Include short leading context so IIR transients settle before the Hann window opens
        ctx = min(pos, 256)
        chunk = padded[pos - ctx:pos + win_len]
        filtered = signal.sosfilt(sos, chunk, axis=0)[ctx:]
        out[pos:pos + win_len] += filtered * win[:, None]
        wsum[pos:pos + win_len] += win

    valid = np.where(wsum > 1e-8, wsum, 1.0)
    out /= valid[:, None]
    return out[pad:pad + n_samples].copy()


def _echo_tail(tail: np.ndarray, sr: int, delay_s: float, total_len: int, feedback: float = 0.55) -> np.ndarray:
    """Tempo-synced damped feedback echo wash extending ``tail`` over ``total_len`` samples."""
    delay_n = max(1, int(round(delay_s * sr)))
    n_ch = tail.shape[1]
    buf = np.zeros((max(total_len, tail.shape[0]), n_ch), dtype=np.float64)
    buf[:tail.shape[0]] = tail
    # Mild LPF damping inside feedback loop prevents harsh high-frequency buildup
    nyq = 0.5 * sr
    sos = signal.butter(2, min(4200.0, nyq * 0.8) / nyq, btype="low", output="sos")
    cur = buf[:tail.shape[0]].copy()
    write_pos = delay_n
    tap_gain = feedback
    while write_pos < buf.shape[0] and tap_gain > 0.02:
        cur = signal.sosfilt(sos, cur, axis=0) * feedback
        end = min(buf.shape[0], write_pos + cur.shape[0])
        buf[write_pos:end] += cur[:end - write_pos]
        write_pos += delay_n
        tap_gain *= feedback
    return buf[:total_len]


def _backspin_segment(src: np.ndarray, sr: int, spin_len: int) -> np.ndarray:
    """Accelerating reversed turntable spinback with cosine amplitude taper."""
    spin_len = max(16, min(spin_len, src.shape[0]))
    chunk = src[-spin_len:]
    u = np.linspace(0.0, 1.0, spin_len, endpoint=True)
    # Speed ramps quickly from 0.8x to 3.8x then tapers softly, reading backwards from end
    speed = 0.8 + 3.0 * np.sin(np.pi * u) ** 0.7
    walk = np.cumsum(speed)
    walk = walk / max(walk[-1], _EPS) * (spin_len - 1)
    read_idx = np.clip((spin_len - 1) - walk, 0.0, float(spin_len - 1))
    base_idx = np.arange(spin_len, dtype=np.float64)
    out = np.column_stack([np.interp(read_idx, base_idx, chunk[:, c]) for c in range(src.shape[1])])
    fade = _cosine_ramp(spin_len, up=False) ** 1.2
    return out * fade[:, None]


def _resolve_tempo(
    deck_a: np.ndarray,
    deck_b: np.ndarray,
    sr: int,
    bpm: float | None,
    src_bpm_a: float | None,
    src_bpm_b: float | None,
) -> tuple[float | None, float | None, float | None]:
    target_bpm = float(bpm) if bpm is not None else (float(src_bpm_a) if src_bpm_a is not None else None)
    detected_a = float(src_bpm_a) if src_bpm_a is not None else None
    detected_b = float(src_bpm_b) if src_bpm_b is not None else None
    if target_bpm is None and deck_a.shape[0] >= sr * 2:
        grid_a = analyze_track_grid(deck_a, sr)
        if grid_a["tempo_bpm"] is not None and grid_a["bpm_confidence"] >= 0.35:
            detected_a = grid_a["tempo_bpm"]
            target_bpm = detected_a
    if detected_b is None and target_bpm is not None and deck_b.shape[0] >= sr * 2:
        grid_b = analyze_track_grid(deck_b, sr)
        if grid_b["tempo_bpm"] is not None and grid_b["bpm_confidence"] >= 0.35:
            detected_b = grid_b["tempo_bpm"]
    return target_bpm, detected_a, detected_b


def _blend_region(
    a_ov: np.ndarray,
    b_ov: np.ndarray,
    sr: int,
    style: str,
    bpm: float,
    low_hz: float,
    high_hz: float,
) -> np.ndarray:
    n = a_ov.shape[0]
    u = np.linspace(0.0, 1.0, n, endpoint=True)
    beat_s = 60.0 / max(bpm, 30.0)

    if style == "equal_power":
        ga = np.cos(0.5 * np.pi * u)
        gb = np.sin(0.5 * np.pi * u)
        return a_ov * ga[:, None] + b_ov * gb[:, None]

    if style == "bass_swap":
        mid_pt = n // 2
        swap_n = max(4, min(mid_pt, n - mid_pt, int(round(beat_s * sr * 0.5))))
        low_a = np.ones(n, dtype=np.float64)
        low_b = np.zeros(n, dtype=np.float64)
        s0 = max(0, mid_pt - swap_n // 2)
        s1 = min(n, s0 + swap_n)
        ramp_dn = _cosine_ramp(s1 - s0, up=False)
        ramp_up = _cosine_ramp(s1 - s0, up=True)
        low_a[s0:s1] = ramp_dn
        low_a[s1:] = 0.0
        low_b[s0:s1] = ramp_up
        low_b[s1:] = 1.0

        # Bring B highs/mids up smoothly in first half, drop A highs/mids in second half
        hi_a = np.ones(n, dtype=np.float64)
        hi_b = np.zeros(n, dtype=np.float64)
        hi_b[:mid_pt] = _cosine_ramp(mid_pt, up=True)
        hi_b[mid_pt:] = 1.0
        hi_a[mid_pt:] = _cosine_ramp(n - mid_pt, up=False)

        a_proc = dj_isolator_3band(a_ov, sr, low_a, hi_a, hi_a, low_hz=low_hz, high_hz=high_hz)
        b_proc = dj_isolator_3band(b_ov, sr, low_b, hi_b, hi_b, low_hz=low_hz, high_hz=high_hz)
        return a_proc + b_proc

    if style == "filter_sweep":
        a_filt = _sweep_filter(a_ov, sr, 40.0, 3600.0, "high")
        b_filt = _sweep_filter(b_ov, sr, 180.0, min(0.45 * sr, 16000.0), "low")
        ga = np.cos(0.5 * np.pi * u)
        gb = np.sin(0.5 * np.pi * u)
        return a_filt * ga[:, None] + b_filt * gb[:, None]

    if style == "echo_out":
        cut = max(1, n // 2)
        fade = max(4, min(cut, int(round(0.02 * sr))))
        dry_a = a_ov[:cut].copy()
        dry_a[-fade:] *= _cosine_ramp(fade, up=False)[:, None]
        delay_s = beat_s * 0.75
        echo_a = _echo_tail(dry_a, sr, delay_s, n, feedback=0.55)
        # Attenuate dry tail gently once echo kicks in
        echo_env = np.ones(n, dtype=np.float64)
        echo_env[cut:] = _cosine_ramp(n - cut, up=False)
        gb = np.zeros(n, dtype=np.float64)
        gb[:cut] = _cosine_ramp(cut, up=True) * 0.45
        b_entry = max(4, min(n - cut, int(round(0.03 * sr))))
        gb[cut:cut + b_entry] = np.linspace(0.45, 1.0, b_entry)
        gb[cut + b_entry:] = 1.0
        return echo_a * echo_env[:, None] + b_ov * gb[:, None]

    if style == "fast_cut":
        cut = n // 2
        xf = max(2, min(cut, n - cut, int(round(0.01 * sr))))
        out = np.empty_like(a_ov)
        out[:cut - xf] = a_ov[:cut - xf]
        ramp = _cosine_ramp(2 * xf, up=True)[:, None]
        out[cut - xf:cut + xf] = a_ov[cut - xf:cut + xf] * (1.0 - ramp) + b_ov[cut - xf:cut + xf] * ramp
        out[cut + xf:] = b_ov[cut + xf:]
        return out

    if style == "backspin":
        cut = max(1, n // 2)
        spin_len = max(16, min(cut, int(round(beat_s * 2.0 * sr))))
        out = np.zeros_like(a_ov)
        out[:cut - spin_len] = a_ov[:cut - spin_len]
        out[cut - spin_len:cut] = _backspin_segment(a_ov[:cut], sr, spin_len)
        xf = max(2, min(n - cut, int(round(0.008 * sr))))
        b_env = _cosine_ramp(xf, up=True)[:, None]
        out[cut:cut + xf] += b_ov[:xf] * b_env
        out[cut + xf:] = b_ov[xf:n - cut]
        return out

    if style == "stem_mashup":
        # Hold A's mid/high melody/vocal while bringing B's low-end groove up underneath,
        # then resolve smoothly to B across the back half.
        mid_pt = n // 2
        low_a = np.concatenate([_cosine_ramp(mid_pt, up=False), np.zeros(n - mid_pt, dtype=np.float64)])
        low_b = np.concatenate([_cosine_ramp(mid_pt, up=True), np.ones(n - mid_pt, dtype=np.float64)])
        mid_a = np.concatenate([np.ones(mid_pt, dtype=np.float64), _cosine_ramp(n - mid_pt, up=False)])
        mid_b = np.concatenate([0.25 * _cosine_ramp(mid_pt, up=True), np.linspace(0.25, 1.0, n - mid_pt)])
        high_a = np.cos(0.5 * np.pi * u)
        high_b = np.sin(0.5 * np.pi * u)
        a_proc = dj_isolator_3band(a_ov, sr, low_a, mid_a, high_a, low_hz=low_hz, high_hz=high_hz)
        b_proc = dj_isolator_3band(b_ov, sr, low_b, mid_b, high_b, low_hz=low_hz, high_hz=high_hz)
        return a_proc + b_proc

    raise ValueError(f"unknown transition style {style!r}; expected one of {TRANSITION_STYLES}")


def render_dj_transition(
    deck_a: Any,
    deck_b: Any,
    sr: int,
    *,
    style: str = "equal_power",
    bars: float = 8.0,
    bpm: float | None = None,
    src_bpm_a: float | None = None,
    src_bpm_b: float | None = None,
    beats_per_bar: int = 4,
    key_lock: bool = True,
    semitone_shift_b: float = 0.0,
    low_hz: float = 250.0,
    high_hz: float = 2500.0,
    max_peak: float = 0.98,
) -> dict[str, Any]:
    """Render a beat-locked, bar-aligned DJ transition between ``deck_a`` and ``deck_b``."""
    rate = _validate_sr(sr)
    if style not in TRANSITION_STYLES:
        raise ValueError(f"unknown transition style {style!r}; expected one of {TRANSITION_STYLES}")
    if not math.isfinite(bars) or bars <= 0:
        raise ValueError(f"bars must be finite and positive, got {bars!r}")
    if beats_per_bar < 1:
        raise ValueError(f"beats_per_bar must be >= 1, got {beats_per_bar}")
    if not math.isfinite(max_peak) or max_peak <= 0:
        raise ValueError(f"max_peak must be finite and positive, got {max_peak!r}")

    a2, _ = _to_2d(deck_a)
    b2, _ = _to_2d(deck_b)
    a2, b2, was_mono = _match_channels(a2, b2)

    target_bpm, _, det_bpm_b = _resolve_tempo(a2, b2, rate, bpm, src_bpm_a, src_bpm_b)
    if target_bpm is not None and det_bpm_b is not None and abs(det_bpm_b - target_bpm) > 0.1:
        b2 = beatmatch_deck(b2, rate, det_bpm_b, target_bpm, key_lock=key_lock, semitone_shift=semitone_shift_b)
        if b2.ndim == 1:
            b2 = b2[:, None]
    elif abs(semitone_shift_b) > 1e-9:
        b2 = pitch_shift_semitones(b2, rate, semitone_shift_b)
        if b2.ndim == 1:
            b2 = b2[:, None]

    eff_bpm = target_bpm if target_bpm is not None else 120.0
    requested_s = float(bars) * float(beats_per_bar) * 60.0 / eff_bpm
    trans_len = max(16, int(round(requested_s * rate)))
    trans_len = min(trans_len, a2.shape[0], b2.shape[0])

    # Align transition end to A's tail and start to B's head
    a_head = a2[:-trans_len]
    a_ov = a2[-trans_len:]
    b_ov = b2[:trans_len]
    b_tail = b2[trans_len:]

    blended = _blend_region(a_ov, b_ov, rate, style, eff_bpm, float(low_hz), float(high_hz))
    full = np.vstack([a_head, blended, b_tail])
    full = _safe_peak_limit(full, float(max_peak))

    if not np.all(np.isfinite(full)):
        raise ValueError("transition output contained non-finite samples")

    peak_val = _peak(full)
    rms_val = _rms(full)
    trans_start_s = a_head.shape[0] / float(rate)
    trans_dur_s = trans_len / float(rate)
    return {
        "audio": _restore_shape(full, was_mono),
        "sample_rate": rate,
        "style": style,
        "bpm": round(float(target_bpm), 3) if target_bpm is not None else None,
        "transition_start_s": round(trans_start_s, 6),
        "transition_end_s": round(trans_start_s + trans_dur_s, 6),
        "transition_duration_s": round(trans_dur_s, 6),
        "bars": round(float(bars), 3),
        "peak": round(peak_val, 6),
        "rms": round(rms_val, 6),
        "clipped": bool(peak_val > 1.0 + 1e-9),
        "key_lock": bool(key_lock),
        "semitone_shift_b": float(semitone_shift_b),
    }


def _track_key_code(track: Mapping[str, Any], audio2: np.ndarray, sr: int) -> str | None:
    code = _track_camelot(track)
    if code is not None:
        return code
    if audio2.shape[0] >= sr:
        detected = detect_musical_key(audio2, sr)
        return detected["camelot"]
    return None


def _track_bpm_val(track: Mapping[str, Any], audio2: np.ndarray, sr: int) -> float | None:
    if track.get("bpm") is not None:
        val = float(track["bpm"])
        if not math.isfinite(val) or val <= 0:
            raise ValueError(f"track bpm must be finite and positive, got {val!r}")
        return val
    if audio2.shape[0] >= sr * 2:
        grid = analyze_track_grid(audio2, sr)
        if grid["tempo_bpm"] is not None and grid["bpm_confidence"] >= 0.35:
            return float(grid["tempo_bpm"])
    return None


def build_dj_mix(
    tracks: Sequence[Mapping[str, Any]],
    transitions: Sequence[Mapping[str, Any]] | None,
    sr: int,
    *,
    max_peak: float = 0.98,
) -> dict[str, Any]:
    """Build a multi-track beatmatched DJ mix and emit a timestamped cue sheet."""
    rate = _validate_sr(sr)
    if not tracks:
        raise ValueError("tracks must be non-empty")
    if not math.isfinite(max_peak) or max_peak <= 0:
        raise ValueError(f"max_peak must be finite and positive, got {max_peak!r}")
    expected_t = max(0, len(tracks) - 1)
    if transitions is None:
        trans_specs: list[Mapping[str, Any]] = [{} for _ in range(expected_t)]
    else:
        trans_specs = list(transitions)
        if len(trans_specs) != expected_t:
            raise ValueError(f"expected {expected_t} transition specs for {len(tracks)} tracks, got {len(trans_specs)}")

    # Pre-load and determine channel layout across all tracks
    parsed_audio: list[np.ndarray] = []
    max_ch = 1
    for idx, t in enumerate(tracks):
        if "audio" not in t:
            raise ValueError(f"track {idx} missing 'audio' key")
        a2, _ = _to_2d(t["audio"])
        parsed_audio.append(a2)
        max_ch = max(max_ch, a2.shape[1])

    def _promote(a2: np.ndarray) -> np.ndarray:
        if a2.shape[1] == max_ch:
            return a2
        if a2.shape[1] == 1:
            return np.repeat(a2, max_ch, axis=1)
        raise ValueError(f"cannot combine channel counts {a2.shape[1]} and {max_ch}")

    norm_audio = [_promote(a) for a in parsed_audio]
    was_mono = max_ch == 1

    first_bpm = _track_bpm_val(tracks[0], norm_audio[0], rate)
    first_camelot = _track_key_code(tracks[0], norm_audio[0], rate)
    mix_buf = norm_audio[0].copy()
    prev_bpm = first_bpm
    prev_camelot = first_camelot
    prev_len = norm_audio[0].shape[0]

    cue_sheet: list[dict[str, Any]] = [
        {
            "index": 0,
            "track_id": str(tracks[0].get("id", "track_0")),
            "title": str(tracks[0].get("title", tracks[0].get("id", "Track 1"))),
            "start_s": 0.0,
            "end_s": round(norm_audio[0].shape[0] / float(rate), 6),
            "duration_s": round(norm_audio[0].shape[0] / float(rate), 6),
            "bpm": round(first_bpm, 3) if first_bpm is not None else None,
            "src_bpm": round(first_bpm, 3) if first_bpm is not None else None,
            "bpm_delta": 0.0 if first_bpm is not None else None,
            "camelot": first_camelot,
            "camelot_delta": 0 if first_camelot is not None else None,
            "harmonic_score": None,
            "harmonic_relation": None,
            "transition_style": None,
            "transition_start_s": None,
            "transition_end_s": None,
            "transition_duration_s": 0.0,
            "bars": 0.0,
            "peak": round(_peak(norm_audio[0]), 6),
            "rms": round(_rms(norm_audio[0]), 6),
        }
    ]
    trans_summary: list[dict[str, Any]] = []

    for i in range(expected_t):
        spec = trans_specs[i]
        trk = tracks[i + 1]
        style = str(spec.get("style", "equal_power"))
        if style not in TRANSITION_STYLES:
            raise ValueError(f"unknown transition style {style!r}; expected one of {TRANSITION_STYLES}")
        bars = float(spec.get("bars", 8.0))
        beats_per_bar = int(spec.get("beats_per_bar", trk.get("beats_per_bar", 4)))
        key_lock = bool(spec.get("key_lock", True))
        semi_shift = float(spec.get("semitone_shift_b", 0.0))
        low_hz = float(spec.get("low_hz", 250.0))
        high_hz = float(spec.get("high_hz", 2500.0))

        src_bpm_b = _track_bpm_val(trk, norm_audio[i + 1], rate)
        target_bpm = float(spec["bpm"]) if spec.get("bpm") is not None else (prev_bpm if prev_bpm is not None else src_bpm_b)
        b_audio = norm_audio[i + 1]
        if target_bpm is not None and src_bpm_b is not None and abs(src_bpm_b - target_bpm) > 0.1:
            b_audio = beatmatch_deck(b_audio, rate, src_bpm_b, target_bpm, key_lock=key_lock, semitone_shift=semi_shift)
            if b_audio.ndim == 1:
                b_audio = b_audio[:, None]
        elif abs(semi_shift) > 1e-9:
            b_audio = pitch_shift_semitones(b_audio, rate, semi_shift)
            if b_audio.ndim == 1:
                b_audio = b_audio[:, None]

        cur_camelot = _track_key_code(trk, b_audio, rate)
        h_info = harmonic_compatibility(prev_camelot, cur_camelot) if (prev_camelot and cur_camelot) else None
        eff_bpm = target_bpm if target_bpm is not None else 120.0
        req_len = max(16, int(round(bars * beats_per_bar * 60.0 / eff_bpm * rate)))
        trans_len = min(req_len, prev_len, b_audio.shape[0])

        a_head = mix_buf[:-trans_len]
        a_ov = mix_buf[-trans_len:]
        b_ov = b_audio[:trans_len]
        b_tail = b_audio[trans_len:]

        blended = _blend_region(a_ov, b_ov, rate, style, eff_bpm, low_hz, high_hz)
        trans_start_s = a_head.shape[0] / float(rate)
        trans_dur_s = trans_len / float(rate)
        trans_end_s = trans_start_s + trans_dur_s
        mix_buf = np.vstack([a_head, blended, b_tail])
        bpm_delta = round(target_bpm - prev_bpm, 3) if (target_bpm is not None and prev_bpm is not None) else None
        # For display: update previous track's end_s to where its outgoing overlap finishes
        cue_sheet[-1]["end_s"] = round(trans_end_s, 6)
        cue_sheet[-1]["duration_s"] = round(cue_sheet[-1]["end_s"] - cue_sheet[-1]["start_s"], 6)

        cue_sheet.append({
            "index": i + 1,
            "track_id": str(trk.get("id", f"track_{i + 1}")),
            "title": str(trk.get("title", trk.get("id", f"Track {i + 2}"))),
            "start_s": round(trans_start_s, 6),
            "end_s": round(mix_buf.shape[0] / float(rate), 6),
            "duration_s": round((mix_buf.shape[0] - a_head.shape[0]) / float(rate), 6),
            "bpm": round(target_bpm, 3) if target_bpm is not None else None,
            "src_bpm": round(src_bpm_b, 3) if src_bpm_b is not None else None,
            "bpm_delta": bpm_delta,
            "camelot": cur_camelot,
            "camelot_delta": h_info["delta_steps"] if h_info else None,
            "harmonic_score": h_info["score"] if h_info else None,
            "harmonic_relation": h_info["relation"] if h_info else None,
            "transition_style": style,
            "transition_start_s": round(trans_start_s, 6),
            "transition_end_s": round(trans_end_s, 6),
            "transition_duration_s": round(trans_dur_s, 6),
            "bars": round(bars, 3),
            "peak": round(_peak(b_audio), 6),
            "rms": round(_rms(b_audio), 6),
        })
        trans_summary.append({
            "from_index": i,
            "to_index": i + 1,
            "style": style,
            "start_s": round(trans_start_s, 6),
            "end_s": round(trans_end_s, 6),
            "duration_s": round(trans_dur_s, 6),
            "bars": round(bars, 3),
            "bpm_from": round(prev_bpm, 3) if prev_bpm is not None else None,
            "bpm_to": round(target_bpm, 3) if target_bpm is not None else None,
            "bpm_delta": bpm_delta,
            "camelot_from": prev_camelot,
            "camelot_to": cur_camelot,
            "camelot_delta": h_info["delta_steps"] if h_info else None,
            "harmonic_score": h_info["score"] if h_info else None,
            "harmonic_relation": h_info["relation"] if h_info else None,
        })

        prev_bpm = target_bpm if target_bpm is not None else prev_bpm
        prev_camelot = cur_camelot
        prev_len = b_audio.shape[0]

    mix_buf = _safe_peak_limit(mix_buf, float(max_peak))
    if not np.all(np.isfinite(mix_buf)):
        raise ValueError("mix output contained non-finite samples")
    peak_val = _peak(mix_buf)
    rms_val = _rms(mix_buf)

    return {
        "audio": _restore_shape(mix_buf, was_mono),
        "sample_rate": rate,
        "duration_s": round(mix_buf.shape[0] / float(rate), 6),
        "track_count": len(tracks),
        "peak": round(peak_val, 6),
        "peak_db": round(_db(peak_val), 3),
        "rms": round(rms_val, 6),
        "rms_db": round(_db(rms_val), 3),
        "clipped": bool(peak_val > 1.0 + 1e-9),
        "cue_sheet": cue_sheet,
        "transitions": trans_summary,
    }


__all__ = [
    "KRUMHANSL_MAJOR",
    "KRUMHANSL_MINOR",
    "PITCH_CLASSES",
    "TRANSITION_STYLES",
    "analyze_track_grid",
    "beatmatch_deck",
    "build_dj_mix",
    "camelot_code",
    "detect_musical_key",
    "dj_isolator_3band",
    "harmonic_compatibility",
    "order_harmonic_setlist",
    "pitch_shift_semitones",
    "read_wav",
    "render_dj_transition",
    "time_stretch_phase_vocoder",
    "write_wav",
]


_CLI_VERBS = ("analyze", "beatmatch", "transition", "mix")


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
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, (float, np.floating)):
        fv = float(value)
        return fv if math.isfinite(fv) else None
    return value


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _cli_analyze(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    min_bpm = float(spec.get("min_bpm", 60.0))
    max_bpm = float(spec.get("max_bpm", 180.0))
    beats_per_bar = int(spec.get("beats_per_bar", 4))
    phrase_bars = int(spec.get("phrase_bars", 8))
    want_key = bool(spec.get("detect_key", True))

    if "audio" in spec and spec["audio"] is not None:
        audio_path = _resolve_audio_path(spec["audio"], spec_dir)
        audio, sr = read_wav(audio_path)
        grid = analyze_track_grid(
            audio,
            sr,
            min_bpm=min_bpm,
            max_bpm=max_bpm,
            beats_per_bar=beats_per_bar,
            phrase_bars=phrase_bars,
        )
        key_info = detect_musical_key(audio, sr) if want_key else None
        grid_doc: dict[str, Any] = {"source": str(spec["audio"]), **grid}
        if key_info is not None:
            grid_doc["key"] = key_info
        ordered: list[dict[str, Any]] | None = None
        if isinstance(spec.get("crate"), list) and spec["crate"]:
            ordered = order_harmonic_setlist(
                spec["crate"],
                bpm_weight=float(spec.get("bpm_weight", 0.30)),
                energy_weight=float(spec.get("energy_weight", 0.10)),
                start_index=spec.get("start_index"),
            )
            grid_doc["harmonic_order"] = ordered
        _write_json(out_dir / "grid.json", grid_doc)
        report: dict[str, Any] = {
            "verb": "analyze",
            "source": str(spec["audio"]),
            "sample_rate": grid["sample_rate"],
            "duration_s": grid["duration_s"],
            "is_silent": grid["is_silent"],
            "tempo_bpm": grid["tempo_bpm"],
            "bpm_confidence": grid["bpm_confidence"],
            "beat_count": len(grid["beat_times_s"]),
            "phrase_count": len(grid["phrases"]),
            "key": key_info["label"] if key_info else None,
            "camelot": key_info["camelot"] if key_info else None,
            "key_confidence": key_info["confidence"] if key_info else None,
            "grid_file": "grid.json",
        }
        if ordered is not None:
            report["ordered_setlist"] = ordered
        return report

    tracks = spec.get("tracks")
    if isinstance(tracks, list) and tracks:
        analyzed: list[dict[str, Any]] = []
        crate_rows: list[dict[str, Any]] = []
        for idx, item in enumerate(tracks):
            if not isinstance(item, Mapping):
                raise ValueError(f"track entry {idx} must be an object")
            entry: dict[str, Any] = {k: v for k, v in item.items() if k != "audio"}
            entry.setdefault("id", f"track_{idx}")
            if "audio" in item and item["audio"] is not None:
                audio, sr = read_wav(_resolve_audio_path(item["audio"], spec_dir))
                grid = analyze_track_grid(
                    audio,
                    sr,
                    min_bpm=min_bpm,
                    max_bpm=max_bpm,
                    beats_per_bar=beats_per_bar,
                    phrase_bars=phrase_bars,
                )
                key_info = detect_musical_key(audio, sr) if want_key else None
                entry["source"] = str(item["audio"])
                entry["grid"] = grid
                if key_info is not None:
                    entry["key_info"] = key_info
                crate_row = dict(item)
                crate_row.pop("audio", None)
                crate_row.setdefault("id", entry["id"])
                if crate_row.get("bpm") is None and grid["tempo_bpm"] is not None:
                    crate_row["bpm"] = grid["tempo_bpm"]
                if key_info is not None and not crate_row.get("camelot") and not crate_row.get("key"):
                    if key_info["camelot"] is not None:
                        crate_row["camelot"] = key_info["camelot"]
                crate_rows.append(crate_row)
            else:
                crate_rows.append(dict(entry))
            analyzed.append(entry)
        ordered = order_harmonic_setlist(
            crate_rows,
            bpm_weight=float(spec.get("bpm_weight", 0.30)),
            energy_weight=float(spec.get("energy_weight", 0.10)),
            start_index=spec.get("start_index"),
        )
        _write_json(out_dir / "grid.json", {"tracks": analyzed, "harmonic_order": ordered})
        return {
            "verb": "analyze",
            "track_count": len(analyzed),
            "ordered_setlist": ordered,
            "grid_file": "grid.json",
        }

    raise ValueError("analyze spec requires 'audio' WAV path or non-empty 'tracks' list")


def _cli_beatmatch(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "audio" not in spec:
        raise ValueError("beatmatch spec requires 'audio' WAV path")
    if "target_bpm" not in spec or spec["target_bpm"] is None:
        raise ValueError("beatmatch spec requires 'target_bpm'")
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
    target_bpm = float(spec["target_bpm"])
    if spec.get("src_bpm") is not None:
        src_bpm = float(spec["src_bpm"])
    else:
        grid = analyze_track_grid(audio, sr)
        if grid["tempo_bpm"] is None:
            raise ValueError("could not detect src_bpm from audio; pass 'src_bpm' explicitly")
        src_bpm = float(grid["tempo_bpm"])
    key_lock = bool(spec.get("key_lock", True))
    semitone_shift = float(spec.get("semitone_shift", 0.0))
    n_fft = int(spec.get("n_fft", 2048))
    hop_length = int(spec["hop_length"]) if spec.get("hop_length") is not None else None
    matched = beatmatch_deck(
        audio,
        sr,
        src_bpm,
        target_bpm,
        key_lock=key_lock,
        semitone_shift=semitone_shift,
        n_fft=n_fft,
        hop_length=hop_length,
    )
    out_wav = write_wav(out_dir / wav_name, matched, sr, bit_depth=bit_depth)
    arr2, _ = _to_2d(matched, allow_empty=True)
    duration_s = round(arr2.shape[0] / float(sr), 6)
    grid_doc = {
        "source": str(spec["audio"]),
        "sample_rate": sr,
        "src_bpm": src_bpm,
        "target_bpm": target_bpm,
        "stretch_rate": round(target_bpm / src_bpm, 6),
        "key_lock": key_lock,
        "semitone_shift": semitone_shift,
        "frames": int(arr2.shape[0]),
        "channels": int(arr2.shape[1]),
        "duration_s": duration_s,
    }
    _write_json(out_dir / "grid.json", grid_doc)
    return {
        "verb": "beatmatch",
        **grid_doc,
        "peak": round(_peak(arr2), 6),
        "rms": round(_rms(arr2), 6),
        "grid_file": "grid.json",
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }


def _cli_transition(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "deck_a" not in spec or "deck_b" not in spec:
        raise ValueError("transition spec requires 'deck_a' and 'deck_b' WAV paths")
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    deck_a, sr_a = read_wav(_resolve_audio_path(spec["deck_a"], spec_dir))
    deck_b, sr_b = read_wav(_resolve_audio_path(spec["deck_b"], spec_dir))
    if sr_a != sr_b:
        raise ValueError(f"deck sample rate mismatch: deck_a={sr_a} Hz vs deck_b={sr_b} Hz")
    res = render_dj_transition(
        deck_a,
        deck_b,
        sr_a,
        style=str(spec.get("style", "equal_power")),
        bars=float(spec.get("bars", 8.0)),
        bpm=float(spec["bpm"]) if spec.get("bpm") is not None else None,
        src_bpm_a=float(spec["src_bpm_a"]) if spec.get("src_bpm_a") is not None else None,
        src_bpm_b=float(spec["src_bpm_b"]) if spec.get("src_bpm_b") is not None else None,
        beats_per_bar=int(spec.get("beats_per_bar", 4)),
        key_lock=bool(spec.get("key_lock", True)),
        semitone_shift_b=float(spec.get("semitone_shift_b", 0.0)),
        low_hz=float(spec.get("low_hz", 250.0)),
        high_hz=float(spec.get("high_hz", 2500.0)),
        max_peak=float(spec.get("max_peak", 0.98)),
    )
    out_wav = write_wav(out_dir / wav_name, res["audio"], sr_a, bit_depth=bit_depth)
    arr2, _ = _to_2d(res["audio"], allow_empty=True)
    meta = {k: v for k, v in res.items() if k != "audio"}
    cue_doc = {
        "deck_a": str(spec["deck_a"]),
        "deck_b": str(spec["deck_b"]),
        "frames": int(arr2.shape[0]),
        "channels": int(arr2.shape[1]),
        "duration_s": round(arr2.shape[0] / float(sr_a), 6),
        **meta,
    }
    _write_json(out_dir / "cue_sheet.json", cue_doc)
    return {
        "verb": "transition",
        **cue_doc,
        "cue_sheet_file": "cue_sheet.json",
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }


def _cli_mix(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    raw_tracks = spec.get("tracks")
    if not isinstance(raw_tracks, list) or not raw_tracks:
        raise ValueError("mix spec requires a non-empty 'tracks' list")
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    loaded: list[dict[str, Any]] = []
    common_sr: int | None = None
    for idx, item in enumerate(raw_tracks):
        if not isinstance(item, Mapping) or "audio" not in item:
            raise ValueError(f"track {idx} must be an object containing 'audio'")
        audio, sr = read_wav(_resolve_audio_path(item["audio"], spec_dir))
        if common_sr is None:
            common_sr = sr
        elif sr != common_sr:
            raise ValueError(f"track sample rate mismatch: track 0={common_sr} Hz vs track {idx}={sr} Hz")
        row = dict(item)
        row["audio"] = audio
        loaded.append(row)

    transitions = spec.get("transitions")
    if transitions is None and bool(spec.get("order_harmonically", False)) and len(loaded) > 1:
        lite = [{k: v for k, v in t.items() if k != "audio"} for t in loaded]
        for idx, t in enumerate(loaded):
            lite[idx]["_orig_idx"] = idx
        ordered = order_harmonic_setlist(
            lite,
            bpm_weight=float(spec.get("bpm_weight", 0.30)),
            energy_weight=float(spec.get("energy_weight", 0.10)),
            start_index=spec.get("start_index"),
        )
        loaded = [loaded[int(row["_orig_idx"])] for row in ordered]

    res = build_dj_mix(loaded, transitions, int(common_sr or 48000), max_peak=float(spec.get("max_peak", 0.98)))
    out_wav = write_wav(out_dir / wav_name, res["audio"], res["sample_rate"], bit_depth=bit_depth)
    arr2, _ = _to_2d(res["audio"], allow_empty=True)
    cue_doc = {
        "sample_rate": res["sample_rate"],
        "duration_s": res["duration_s"],
        "track_count": res["track_count"],
        "cue_sheet": res["cue_sheet"],
        "transitions": res["transitions"],
    }
    _write_json(out_dir / "cue_sheet.json", cue_doc)
    return {
        "verb": "mix",
        "sample_rate": res["sample_rate"],
        "duration_s": res["duration_s"],
        "frames": int(arr2.shape[0]),
        "channels": int(arr2.shape[1]),
        "track_count": res["track_count"],
        "peak": res["peak"],
        "peak_db": res["peak_db"],
        "rms": res["rms"],
        "rms_db": res["rms_db"],
        "clipped": res["clipped"],
        "transition_count": len(res["transitions"]),
        "cue_sheet_file": "cue_sheet.json",
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint: ``dj_engine.py analyze|beatmatch|transition|mix <spec.json> <out_dir>``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3 or args[0] not in _CLI_VERBS:
        print(
            f"usage: dj_engine.py <{'|'.join(_CLI_VERBS)}> <spec.json> <out_dir>",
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
        if verb == "analyze":
            report = _cli_analyze(spec, spec_dir, out_dir)
        elif verb == "beatmatch":
            report = _cli_beatmatch(spec, spec_dir, out_dir)
        elif verb == "transition":
            report = _cli_transition(spec, spec_dir, out_dir)
        else:
            report = _cli_mix(spec, spec_dir, out_dir)
        _write_json(out_dir / "report.json", report)
    except Exception as exc:
        print(f"dj_engine {verb} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

