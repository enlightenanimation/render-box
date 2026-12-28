"""Pure NumPy/SciPy pro sound mixing console, mastering processors, and mix diagnostics.

Provides:
- Exact RBJ Audio EQ Cookbook biquad filters and parametric EQ chains.
- Lossless Mid/Side encoding/decoding, stereo width control, and Linkwitz-Riley sub-bass mono maker.
- Dynamics: stereo-linked bus compressor, external-key sidechain ducker, 3-band Linkwitz-Riley
  multiband compressor, and 4x oversampled lookahead brickwall true-peak limiter.
- Algorithmic Schroeder/Freeverb reverb, tempo-synced (optionally ping-pong) delay, and a multi-stem
  mixing console with gain, pan, HPF, EQ, compression, sidechain routing, send buses, auto gain
  staging, and master bus chain.
- ITU-R BS.1770-4 / EBU R128 loudness metering (generalized to arbitrary sample rates) and full
  stereo mix/master diagnostics including phase correlation, mono compatibility, sub-bass stereo
  leak, crest factor, 6-band spectral balance, and inter-stem 1/3-octave frequency masking detection.
- Minimal stdlib ``wave`` PCM (16/24/32-bit) read/write helpers.

100% cloud-free, zero internal imports, and zero external binary dependencies.
"""

from __future__ import annotations

import json
import math
import re
import sys
import wave
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import ndimage, signal

BIQUAD_KINDS = ("lowpass", "highpass", "bandpass", "notch", "peaking", "lowshelf", "highshelf")

SPECTRAL_BANDS: tuple[tuple[str, float, float], ...] = (
    ("sub", 20.0, 60.0),
    ("bass", 60.0, 250.0),
    ("low_mid", 250.0, 500.0),
    ("mid", 500.0, 2000.0),
    ("high_mid", 2000.0, 6000.0),
    ("air", 6000.0, 20000.0),
)

_THIRD_OCTAVE_CENTERS_HZ: tuple[float, ...] = (
    31.5, 40.0, 50.0, 63.0, 80.0, 100.0, 125.0, 160.0, 200.0, 250.0,
    315.0, 400.0, 500.0, 630.0, 800.0, 1000.0, 1250.0, 1600.0, 2000.0, 2500.0,
    3150.0, 4000.0, 5000.0, 6300.0, 8000.0, 10000.0, 12500.0, 16000.0,
)

# ITU-R BS.1770-4 K-weighting analog prototype constants (exact 48 kHz table match).
_BS1770_SHELF_F0 = 1681.974450955533
_BS1770_SHELF_G_DB = 3.999843853973347
_BS1770_SHELF_Q = 0.7071752369554196
_BS1770_HP_F0 = 38.13547087602444
_BS1770_HP_Q = 0.5003270373238773

_BS1770_BLOCK_S = 0.4
_BS1770_SHORT_TERM_S = 3.0
_BS1770_HOP_S = 0.1
_BS1770_ABS_GATE_LUFS = -70.0
_BS1770_REL_GATE_LU = -10.0
_EBU_LRA_REL_GATE_LU = -20.0

_EPS = 1e-12
_DIVISION_RE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*(\.|t|T)?\s*$")

# Freeverb base tuning delays at 44.1 kHz (scaled for arbitrary sample rate).
_COMB_DELAYS_44K = (1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617)
_ALLPASS_DELAYS_44K = (556, 441, 341, 225)
_STEREO_SPREAD_44K = 23


# ---------------------------------------------------------------------------
# Validation, conversion, and stdlib WAV helpers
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


def _as_stereo(stereo: np.ndarray, *, name: str = "stereo") -> np.ndarray:
    arr, was_1d = _as_audio_2d(stereo, name=name)
    if was_1d or arr.shape[1] != 2:
        raise ValueError(f"{name} must have shape (N, 2), got {np.asarray(stereo).shape}")
    return arr


def _restore_shape(arr_2d: np.ndarray, was_1d: bool) -> np.ndarray:
    return arr_2d[:, 0].copy() if was_1d else arr_2d.copy()


def _db_to_lin(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def _lin_to_db(val: float, floor_db: float = -240.0) -> float:
    if val <= 0.0:
        return -math.inf if floor_db is None else float(floor_db)
    return float(20.0 * math.log10(val))


def _lin_to_db_or_neginf(val: float) -> float:
    if val <= 0.0:
        return -math.inf
    return float(20.0 * math.log10(val))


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
# 1. Exact RBJ biquad filters & parametric EQ
# ---------------------------------------------------------------------------

def biquad_coeffs(
    kind: str,
    sr: float,
    freq_hz: float,
    q: float = 0.707,
    gain_db: float = 0.0,
) -> np.ndarray:
    """Compute exact RBJ Audio EQ Cookbook biquad coefficients as one normalized SOS row.

    Returns ``np.ndarray([b0, b1, b2, 1.0, a1, a2], dtype=float64)`` suitable for
    ``scipy.signal.sosfilt`` and ``scipy.signal.sosfreqz``.
    """
    if kind not in BIQUAD_KINDS:
        raise ValueError(f"unsupported biquad kind {kind!r}; expected one of {BIQUAD_KINDS}")
    sr_f = _validate_sr(sr)
    f = float(freq_hz)
    q_f = float(q)
    g_db = float(gain_db)
    if not math.isfinite(f) or not (0.0 < f < 0.5 * sr_f):
        raise ValueError(f"freq_hz must be in (0, sr/2), got {freq_hz!r} for sr={sr_f}")
    if not math.isfinite(q_f) or q_f <= 0.0:
        raise ValueError(f"q must be finite and positive, got {q!r}")
    if not math.isfinite(g_db):
        raise ValueError(f"gain_db must be finite, got {gain_db!r}")

    w0 = 2.0 * math.pi * f / sr_f
    cos_w0 = math.cos(w0)
    sin_w0 = math.sin(w0)
    alpha = sin_w0 / (2.0 * q_f)
    amp = 10.0 ** (g_db / 40.0)

    if kind == "lowpass":
        b0 = (1.0 - cos_w0) * 0.5
        b1 = 1.0 - cos_w0
        b2 = b0
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha
    elif kind == "highpass":
        b0 = (1.0 + cos_w0) * 0.5
        b1 = -(1.0 + cos_w0)
        b2 = b0
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha
    elif kind == "bandpass":
        # Constant 0 dB peak gain BPF.
        b0 = alpha
        b1 = 0.0
        b2 = -alpha
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha
    elif kind == "notch":
        b0 = 1.0
        b1 = -2.0 * cos_w0
        b2 = 1.0
        a0 = 1.0 + alpha
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha
    elif kind == "peaking":
        b0 = 1.0 + alpha * amp
        b1 = -2.0 * cos_w0
        b2 = 1.0 - alpha * amp
        a0 = 1.0 + alpha / amp
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha / amp
    elif kind == "lowshelf":
        two_sqrt_a_alpha = 2.0 * math.sqrt(amp) * alpha
        b0 = amp * ((amp + 1.0) - (amp - 1.0) * cos_w0 + two_sqrt_a_alpha)
        b1 = 2.0 * amp * ((amp - 1.0) - (amp + 1.0) * cos_w0)
        b2 = amp * ((amp + 1.0) - (amp - 1.0) * cos_w0 - two_sqrt_a_alpha)
        a0 = (amp + 1.0) + (amp - 1.0) * cos_w0 + two_sqrt_a_alpha
        a1 = -2.0 * ((amp - 1.0) + (amp + 1.0) * cos_w0)
        a2 = (amp + 1.0) + (amp - 1.0) * cos_w0 - two_sqrt_a_alpha
    else:  # highshelf
        two_sqrt_a_alpha = 2.0 * math.sqrt(amp) * alpha
        b0 = amp * ((amp + 1.0) + (amp - 1.0) * cos_w0 + two_sqrt_a_alpha)
        b1 = -2.0 * amp * ((amp - 1.0) + (amp + 1.0) * cos_w0)
        b2 = amp * ((amp + 1.0) + (amp - 1.0) * cos_w0 - two_sqrt_a_alpha)
        a0 = (amp + 1.0) - (amp - 1.0) * cos_w0 + two_sqrt_a_alpha
        a1 = 2.0 * ((amp - 1.0) - (amp + 1.0) * cos_w0)
        a2 = (amp + 1.0) - (amp - 1.0) * cos_w0 - two_sqrt_a_alpha

    return np.array([b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0], dtype=np.float64)


def biquad_response_db(
    kind: str,
    sr: float,
    freq_hz: float,
    eval_freqs_hz: Sequence[float] | np.ndarray,
    q: float = 0.707,
    gain_db: float = 0.0,
) -> np.ndarray:
    """Evaluate exact RBJ biquad magnitude response in dB at ``eval_freqs_hz``."""
    sr_f = _validate_sr(sr)
    sos = biquad_coeffs(kind, sr_f, freq_hz, q=q, gain_db=gain_db)[np.newaxis, :]
    freqs = np.asarray(eval_freqs_hz, dtype=np.float64)
    if freqs.size == 0:
        return np.zeros(0, dtype=np.float64)
    _, h = signal.sosfreqz(sos, worN=freqs, fs=sr_f)
    return 20.0 * np.log10(np.maximum(np.abs(h), _EPS))


def apply_parametric_eq(
    audio: np.ndarray,
    sr: float,
    bands: Sequence[Mapping[str, Any]],
) -> np.ndarray:
    """Apply a cascaded series of RBJ biquad bands to mono ``(N,)`` or multi-channel ``(N, C)`` audio."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0 or not bands:
        return _restore_shape(arr, was_1d)

    rows: list[np.ndarray] = []
    for band in bands:
        if not band.get("enabled", True):
            continue
        kind = str(band.get("kind", "peaking"))
        freq_hz = float(band["freq_hz"])
        q = float(band.get("q", 0.707))
        gain_db = float(band.get("gain_db", 0.0))
        stages = int(band.get("stages", 1))
        if stages < 1:
            raise ValueError(f"band stages must be >= 1, got {stages!r}")
        row = biquad_coeffs(kind, sr_f, freq_hz, q=q, gain_db=gain_db)
        rows.extend([row] * stages)

    if not rows:
        return _restore_shape(arr, was_1d)
    sos = np.vstack(rows)
    out = signal.sosfilt(sos, arr, axis=0)
    return _restore_shape(out, was_1d)


# ---------------------------------------------------------------------------
# 2. Mid/Side matrix, stereo width, and Linkwitz-Riley sub-bass mono maker
# ---------------------------------------------------------------------------

def encode_mid_side(stereo: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Encode stereo ``(N, 2)`` into ``(mid, side)`` using ``M = (L+R)/2, S = (L-R)/2``."""
    arr = _as_stereo(stereo)
    mid = 0.5 * (arr[:, 0] + arr[:, 1])
    side = 0.5 * (arr[:, 0] - arr[:, 1])
    return mid, side


def decode_mid_side(mid: np.ndarray, side: np.ndarray) -> np.ndarray:
    """Decode ``(mid, side)`` back into stereo ``(N, 2)`` via ``L = M+S, R = M-S``."""
    m = np.asarray(mid, dtype=np.float64)
    s = np.asarray(side, dtype=np.float64)
    if m.ndim != 1 or s.ndim != 1 or m.shape[0] != s.shape[0]:
        raise ValueError(f"mid and side must be 1-D arrays of equal length, got {m.shape} and {s.shape}")
    if m.size > 0 and (not np.all(np.isfinite(m)) or not np.all(np.isfinite(s))):
        raise ValueError("mid or side contains NaN or Inf values")
    return np.column_stack((m + s, m - s))


def stereo_width(stereo: np.ndarray, width: float = 1.0) -> np.ndarray:
    """Scale stereo side energy: ``0.0`` is mono, ``1.0`` unchanged, ``>1.0`` wider."""
    w = float(width)
    if not math.isfinite(w) or w < 0.0:
        raise ValueError(f"width must be finite and >= 0, got {width!r}")
    arr = _as_stereo(stereo)
    if arr.shape[0] == 0:
        return arr.copy()
    mid, side = encode_mid_side(arr)
    return decode_mid_side(mid, side * w)


def _butter_sos(sr: float, cutoff_hz: float, btype: str, proto_order: int) -> np.ndarray:
    return signal.butter(proto_order, cutoff_hz, btype=btype, fs=sr, output="sos")


def _linkwitz_riley_split(
    x: np.ndarray,
    sr: float,
    cutoff_hz: float,
    *,
    lr_order: int = 4,
    zero_phase: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Split signal with a power-complementary Linkwitz-Riley crossover of even order ``lr_order``."""
    if lr_order < 2 or lr_order % 2 != 0:
        raise ValueError(f"lr_order must be an even integer >= 2, got {lr_order!r}")
    proto_order = lr_order // 2
    lp_sos = _butter_sos(sr, cutoff_hz, "lowpass", proto_order)
    hp_sos = _butter_sos(sr, cutoff_hz, "highpass", proto_order)
    default_padlen = 3 * (2 * lp_sos.shape[0] + 1)
    if zero_phase and x.shape[0] > default_padlen:
        padlen = min(x.shape[0] - 1, max(default_padlen, int(round(8.0 * sr / cutoff_hz))))
        low = signal.sosfiltfilt(lp_sos, x, axis=0, padlen=padlen)
        high = signal.sosfiltfilt(hp_sos, x, axis=0, padlen=padlen)
    else:
        low = signal.sosfilt(np.vstack([lp_sos, lp_sos]), x, axis=0)
        high = signal.sosfilt(np.vstack([hp_sos, hp_sos]), x, axis=0)
    return low, high


def mono_below_hz(
    stereo: np.ndarray,
    sr: float,
    cutoff_hz: float = 120.0,
    *,
    lr_order: int = 8,
) -> np.ndarray:
    """Collapse stereo side energy below ``cutoff_hz`` using a zero-phase Linkwitz-Riley filter.

    Leaves the Mid channel untouched (exact 0.0 dB mono-sum preservation across all frequencies)
    while high-passing the Side channel with Linkwitz-Riley order ``lr_order`` (default LR8 =
    48 dB/oct, achieving >45 dB side attenuation at 60 Hz for a 120 Hz cutoff). Falls back to
    causal cascaded Linkwitz-Riley filtering on very short buffers.
    """
    sr_f = _validate_sr(sr)
    fc = float(cutoff_hz)
    if not math.isfinite(fc) or not (0.0 < fc < 0.5 * sr_f):
        raise ValueError(f"cutoff_hz must be in (0, sr/2), got {cutoff_hz!r}")
    arr = _as_stereo(stereo)
    if arr.shape[0] == 0:
        return arr.copy()
    mid, side = encode_mid_side(arr)
    _, side_high = _linkwitz_riley_split(side, sr_f, fc, lr_order=lr_order, zero_phase=True)
    return decode_mid_side(mid, side_high)


# ---------------------------------------------------------------------------
# 3. Dynamics: bus compressor, sidechain ducking, multiband, true-peak limiter
# ---------------------------------------------------------------------------

def _static_gain_reduction_db(
    level_db: np.ndarray,
    threshold_db: float,
    ratio: float,
    knee_db: float,
) -> np.ndarray:
    """Compute soft-knee compressor gain reduction in dB (values ``<= 0.0``)."""
    slope = (1.0 / ratio) - 1.0
    over = level_db - threshold_db
    gr = np.zeros_like(level_db, dtype=np.float64)
    if knee_db > 0.0:
        half = 0.5 * knee_db
        in_knee = np.abs(over) <= half
        above = over > half
        gr[in_knee] = slope * ((over[in_knee] + half) ** 2) / (2.0 * knee_db)
        gr[above] = slope * over[above]
    else:
        above = over > 0.0
        gr[above] = slope * over[above]
    return gr


def _smooth_gr_db(target_gr_db: np.ndarray, sr: float, attack_ms: float, release_ms: float) -> np.ndarray:
    """Smooth a negative-or-zero gain-reduction curve with asymmetric attack/recovery ballistics."""
    if target_gr_db.size == 0:
        return target_gr_db.copy()
    atk_s = max(0.0, float(attack_ms)) * 1e-3
    rel_s = max(0.0, float(release_ms)) * 1e-3
    atk_c = 0.0 if atk_s <= 0.0 else math.exp(-1.0 / max(1.0, atk_s * sr))
    rel_c = 0.0 if rel_s <= 0.0 else math.exp(-1.0 / max(1.0, rel_s * sr))

    out = [0.0] * target_gr_db.size
    state = 0.0
    one_m_atk = 1.0 - atk_c
    one_m_rel = 1.0 - rel_c
    for i, tgt in enumerate(target_gr_db.tolist()):
        if tgt < state:
            state = atk_c * state + one_m_atk * tgt
        else:
            state = rel_c * state + one_m_rel * tgt
        out[i] = state
    return np.asarray(out, dtype=np.float64)


def _peak_envelope(detector: np.ndarray, sr: float, attack_ms: float, release_ms: float) -> np.ndarray:
    """Smooth linear peak envelope follower with asymmetric attack/recovery constants."""
    if detector.size == 0:
        return detector.copy()
    atk_s = max(0.0, float(attack_ms)) * 1e-3
    rel_s = max(0.0, float(release_ms)) * 1e-3
    atk_c = 0.0 if atk_s <= 0.0 else math.exp(-1.0 / max(1.0, atk_s * sr))
    rel_c = 0.0 if rel_s <= 0.0 else math.exp(-1.0 / max(1.0, rel_s * sr))

    out = [0.0] * detector.size
    env = 0.0
    one_m_atk = 1.0 - atk_c
    one_m_rel = 1.0 - rel_c
    for i, sample in enumerate(detector.tolist()):
        if sample > env:
            env = atk_c * env + one_m_atk * sample
        else:
            env = rel_c * env + one_m_rel * sample
        out[i] = env
    return np.asarray(out, dtype=np.float64)


def compress_bus(
    audio: np.ndarray,
    sr: float,
    threshold_db: float = -18.0,
    ratio: float = 4.0,
    attack_ms: float = 10.0,
    release_ms: float = 100.0,
    *,
    knee_db: float = 6.0,
    makeup_db: float = 0.0,
    return_gr: bool = False,
) -> np.ndarray | tuple[np.ndarray, np.ndarray]:
    """Stereo-linked soft-knee feedforward bus compressor.

    When ``return_gr=True``, returns ``(audio_out, gr_db)`` where ``gr_db <= 0.0`` is the applied
    gain reduction in dB at each sample (excluding ``makeup_db``).
    """
    sr_f = _validate_sr(sr)
    if float(ratio) < 1.0:
        raise ValueError(f"ratio must be >= 1.0, got {ratio!r}")
    if float(knee_db) < 0.0:
        raise ValueError(f"knee_db must be >= 0.0, got {knee_db!r}")
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        empty_out = _restore_shape(arr, was_1d)
        return (empty_out, np.zeros(0, dtype=np.float64)) if return_gr else empty_out

    detector = np.max(np.abs(arr), axis=1)
    level_db = 20.0 * np.log10(np.maximum(detector, _EPS))
    target_gr = _static_gain_reduction_db(level_db, float(threshold_db), float(ratio), float(knee_db))
    gr_db = _smooth_gr_db(target_gr, sr_f, attack_ms, release_ms)
    gain_lin = np.power(10.0, (gr_db + float(makeup_db)) / 20.0)
    out = arr * gain_lin[:, np.newaxis]
    restored = _restore_shape(out, was_1d)
    return (restored, gr_db) if return_gr else restored


def sidechain_duck(
    target: np.ndarray,
    key_signal: np.ndarray,
    sr: float,
    threshold_db: float = -24.0,
    ratio: float = 8.0,
    attack_ms: float = 5.0,
    release_ms: float = 150.0,
    *,
    knee_db: float = 3.0,
    max_reduction_db: float | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply external-key sidechain ducking to ``target`` driven by ``key_signal``.

    Returns ``(ducked_audio, gr_db)`` where ``gr_db <= 0.0`` gives the exact applied attenuation
    in dB per sample (e.g. ``-12.0`` means 12 dB of ducking).
    """
    sr_f = _validate_sr(sr)
    if float(ratio) < 1.0:
        raise ValueError(f"ratio must be >= 1.0, got {ratio!r}")
    if float(knee_db) < 0.0:
        raise ValueError(f"knee_db must be >= 0.0, got {knee_db!r}")
    tgt, was_1d = _as_audio_2d(target, name="target")
    key, _ = _as_audio_2d(key_signal, name="key_signal")
    if tgt.shape[0] != key.shape[0]:
        raise ValueError(f"target ({tgt.shape[0]}) and key_signal ({key.shape[0]}) must have equal length")
    if tgt.shape[0] == 0:
        return _restore_shape(tgt, was_1d), np.zeros(0, dtype=np.float64)

    key_det = np.max(np.abs(key), axis=1)
    env = _peak_envelope(key_det, sr_f, attack_ms, release_ms)
    env_db = 20.0 * np.log10(np.maximum(env, _EPS))
    gr_db = _static_gain_reduction_db(env_db, float(threshold_db), float(ratio), float(knee_db))
    if max_reduction_db is not None:
        cap = abs(float(max_reduction_db))
        gr_db = np.maximum(gr_db, -cap)
    gain_lin = np.power(10.0, gr_db / 20.0)
    out = tgt * gain_lin[:, np.newaxis]
    return _restore_shape(out, was_1d), gr_db


_DEFAULT_MULTIBAND_SETTINGS: tuple[dict[str, float], dict[str, float], dict[str, float]] = (
    {"threshold_db": -20.0, "ratio": 3.0, "attack_ms": 20.0, "release_ms": 140.0, "knee_db": 6.0, "makeup_db": 0.0},
    {"threshold_db": -18.0, "ratio": 2.5, "attack_ms": 10.0, "release_ms": 100.0, "knee_db": 6.0, "makeup_db": 0.0},
    {"threshold_db": -22.0, "ratio": 2.5, "attack_ms": 5.0, "release_ms": 70.0, "knee_db": 6.0, "makeup_db": 0.0},
)


def multiband_compress(
    audio: np.ndarray,
    sr: float,
    low_hz: float = 200.0,
    high_hz: float = 2500.0,
    bands: Sequence[Mapping[str, Any]] | None = None,
    *,
    lr_order: int = 4,
) -> np.ndarray:
    """3-band Linkwitz-Riley crossover followed by independent stereo-linked compression per band."""
    sr_f = _validate_sr(sr)
    f_low = float(low_hz)
    f_high = float(high_hz)
    if not (0.0 < f_low < f_high < 0.5 * sr_f):
        raise ValueError(f"require 0 < low_hz < high_hz < sr/2, got {low_hz}, {high_hz}, sr={sr_f}")
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d)

    band_cfgs = list(bands) if bands is not None else [dict(b) for b in _DEFAULT_MULTIBAND_SETTINGS]
    if len(band_cfgs) != 3:
        raise ValueError(f"multiband_compress requires exactly 3 band configs, got {len(band_cfgs)}")

    low_mid, high = _linkwitz_riley_split(arr, sr_f, f_high, lr_order=lr_order, zero_phase=True)
    low, mid = _linkwitz_riley_split(low_mid, sr_f, f_low, lr_order=lr_order, zero_phase=True)

    summed = np.zeros_like(arr)
    for band_sig, cfg in zip((low, mid, high), band_cfgs):
        summed += compress_bus(
            band_sig,
            sr_f,
            threshold_db=float(cfg.get("threshold_db", -18.0)),
            ratio=float(cfg.get("ratio", 2.5)),
            attack_ms=float(cfg.get("attack_ms", 10.0)),
            release_ms=float(cfg.get("release_ms", 100.0)),
            knee_db=float(cfg.get("knee_db", 6.0)),
            makeup_db=float(cfg.get("makeup_db", 0.0)),
        )
    return _restore_shape(summed, was_1d)


def _measure_true_peak_lin(arr_2d: np.ndarray, oversample: int = 4) -> float:
    if arr_2d.shape[0] == 0:
        return 0.0
    sample_peak = float(np.max(np.abs(arr_2d)))
    if oversample <= 1 or arr_2d.shape[0] < 2:
        return sample_peak
    os_sig = signal.resample_poly(arr_2d, oversample, 1, axis=0)
    return max(sample_peak, float(np.max(np.abs(os_sig))))


def _per_sample_true_peak(arr_2d: np.ndarray, oversample: int) -> np.ndarray:
    n = arr_2d.shape[0]
    sample_abs = np.max(np.abs(arr_2d), axis=1)
    if oversample <= 1 or n < 2:
        return sample_abs
    os_sig = signal.resample_poly(arr_2d, oversample, 1, axis=0)
    # Pad/trim to exact n * oversample length for safe bin reshaping.
    target_len = n * oversample
    if os_sig.shape[0] < target_len:
        os_sig = np.pad(os_sig, ((0, target_len - os_sig.shape[0]), (0, 0)))
    else:
        os_sig = os_sig[:target_len]
    os_abs = np.max(np.abs(os_sig), axis=1).reshape(n, oversample)
    return np.maximum(sample_abs, np.max(os_abs, axis=1))


def _lookahead_gain_curve(tp_per_sample: np.ndarray, ceil_lin: float, sr: float, lookahead_ms: float, release_ms: float) -> np.ndarray:
    n = tp_per_sample.size
    g_req = np.minimum(1.0, ceil_lin / np.maximum(tp_per_sample, _EPS))
    if float(np.min(g_req)) >= 1.0 - 1e-12:
        return np.ones(n, dtype=np.float64)

    rel_s = max(0.0, float(release_ms)) * 1e-3
    rel_c = 0.0 if rel_s <= 0.0 else math.exp(-1.0 / max(1.0, rel_s * sr))
    one_m_rel = 1.0 - rel_c
    g_rel = [1.0] * n
    state = 1.0
    for i, target_g in enumerate(g_req.tolist()):
        if target_g < state:
            state = target_g
        else:
            state = rel_c * state + one_m_rel * target_g
            if state > target_g:
                state = target_g
        g_rel[i] = state
    g_rel_arr = np.asarray(g_rel, dtype=np.float64)

    la_n = max(1, int(round(max(0.0, float(lookahead_ms)) * 1e-3 * sr)))
    if la_n <= 1 or n < 2:
        return g_rel_arr

    # Minimum over [i, i + la_n - 1], then causal moving average over [i - la_n + 1, i].
    # Because every term in the average is <= g_rel[i], the smoothed curve satisfies g[i] <= g_req[i].
    padded = np.pad(g_rel_arr, (0, la_n - 1), constant_values=1.0)
    win_min = ndimage.minimum_filter1d(padded, size=la_n, origin=-(la_n // 2))[:n]
    # Exact causal minimum via sliding block indices for even/odd symmetry safety:
    win_min = np.minimum(win_min, g_rel_arr)
    g_padded_left = np.pad(win_min, (la_n - 1, 0), mode="edge")
    csum = np.concatenate(([0.0], np.cumsum(g_padded_left)))
    g_smooth = (csum[la_n:] - csum[:-la_n]) / float(la_n)
    return np.minimum(g_smooth, g_rel_arr)


def true_peak_limiter(
    audio: np.ndarray,
    sr: float,
    ceiling_dbtp: float = -1.0,
    oversample: int = 4,
    *,
    lookahead_ms: float = 5.0,
    release_ms: float = 80.0,
) -> np.ndarray:
    """Oversampled lookahead brickwall true-peak limiter.

    Strictly enforces measured true peak ``<= ceiling_dbtp`` (checked at ``max(oversample, 4)x``
    oversampling), including on hot inter-sample peaks, while leaving audio below the ceiling
    unchanged.
    """
    sr_f = _validate_sr(sr)
    os_factor = int(oversample)
    if os_factor < 1:
        raise ValueError(f"oversample must be >= 1, got {oversample!r}")
    ceil_db = float(ceiling_dbtp)
    if not math.isfinite(ceil_db):
        raise ValueError(f"ceiling_dbtp must be finite, got {ceiling_dbtp!r}")
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d)

    check_os = max(os_factor, 4)
    ceil_lin = _db_to_lin(ceil_db)
    if _measure_true_peak_lin(arr, check_os) <= ceil_lin:
        return _restore_shape(arr, was_1d)

    # Small working margin keeps polyphase reconstruction cleanly below ceiling without clipping.
    work_ceil = _db_to_lin(ceil_db - 0.05)
    out = arr.copy()
    for _ in range(3):
        tp = _per_sample_true_peak(out, check_os)
        g = _lookahead_gain_curve(tp, work_ceil, sr_f, lookahead_ms, release_ms)
        out *= g[:, np.newaxis]
        if _measure_true_peak_lin(out, check_os) <= ceil_lin:
            break

    # Final hard guard if polyphase Gibbs ringing still leaves a sliver above ceiling.
    final_tp = _measure_true_peak_lin(out, check_os)
    if final_tp > ceil_lin:
        out *= (ceil_lin * (1.0 - 1e-6)) / final_tp
    return _restore_shape(out, was_1d)


# ---------------------------------------------------------------------------
# 4. Algorithmic reverb, tempo-synced delay, and multi-stem mixing console
# ---------------------------------------------------------------------------

def _comb_filter_iir(x: np.ndarray, delay: int, feedback: float, damp: float) -> np.ndarray:
    """Exact damped Freeverb comb filter implemented as a C-speed ``scipy.signal.lfilter``."""
    d = max(1, int(delay))
    b = np.zeros(d + 2, dtype=np.float64)
    b[d] = 1.0
    b[d + 1] = -damp
    a = np.zeros(d + 1, dtype=np.float64)
    a[0] = 1.0
    a[1] = -damp
    a[d] -= feedback * (1.0 - damp)
    return signal.lfilter(b, a, x)


def _allpass_filter_iir(x: np.ndarray, delay: int, gain: float = 0.5) -> np.ndarray:
    """Exact Schroeder allpass diffuser implemented via ``scipy.signal.lfilter``."""
    d = max(1, int(delay))
    b = np.zeros(d + 1, dtype=np.float64)
    b[0] = -gain
    b[d] = 1.0
    a = np.zeros(d + 1, dtype=np.float64)
    a[0] = 1.0
    a[d] = -gain
    return signal.lfilter(b, a, x)


def algorithmic_reverb(
    audio: np.ndarray,
    sr: float,
    room_size: float = 0.5,
    damping: float = 0.5,
    wet: float = 0.25,
    *,
    predelay_ms: float = 10.0,
    decay_s: float | None = None,
) -> np.ndarray:
    """Freeverb/Schroeder damped feedback comb + series allpass algorithmic reverb."""
    sr_f = _validate_sr(sr)
    room = float(np.clip(room_size, 0.0, 1.0))
    damp = float(np.clip(damping, 0.0, 0.95))
    wet_f = float(np.clip(wet, 0.0, 1.0))
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    scale = sr_f / 44100.0
    spread = int(round(_STEREO_SPREAD_44K * scale))
    predelay_n = max(0, int(round(max(0.0, float(predelay_ms)) * 1e-3 * sr_f)))
    size_scale = 0.5 + 0.7 * room

    if decay_s is not None:
        rt60 = max(0.05, float(decay_s))
        avg_delay_s = float(np.mean(_COMB_DELAYS_44K)) * size_scale / 44100.0
        fb = float(np.clip(10.0 ** (-3.0 * avg_delay_s / rt60), 0.1, 0.96))
    else:
        fb = 0.68 + 0.26 * room

    # Prepare delayed excitation mono/stereo.
    n, n_ch = arr.shape
    wet_out = np.zeros_like(arr)
    for ch in range(n_ch):
        src = arr[:, ch]
        if predelay_n > 0:
            if predelay_n >= n:
                continue
            excited = np.concatenate((np.zeros(predelay_n, dtype=np.float64), src[:-predelay_n]))
        else:
            excited = src
        offset = spread if (ch % 2 == 1) else 0
        acc = np.zeros(n, dtype=np.float64)
        for base_d in _COMB_DELAYS_44K:
            d = max(2, int(round(base_d * scale * size_scale)) + offset)
            acc += _comb_filter_iir(excited, d, fb, damp)
        acc /= float(len(_COMB_DELAYS_44K))
        for base_ap in _ALLPASS_DELAYS_44K:
            d = max(2, int(round(base_ap * scale)) + offset)
            acc = _allpass_filter_iir(acc, d, 0.5)
        wet_out[:, ch] = acc * 0.85

    out = (1.0 - wet_f) * arr + wet_f * wet_out
    return _restore_shape(out, was_1d)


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
    if num <= 0 or den <= 0:
        raise ValueError(f"division numerator and denominator must be positive, got {division!r}")
    beats = 4.0 * (num / den)
    if mod == ".":
        beats *= 1.5
    elif mod == "t":
        beats *= 2.0 / 3.0
    return beats


def tempo_sync_delay(
    audio: np.ndarray,
    sr: float,
    bpm: float = 120.0,
    division: str | float = "1/8",
    feedback: float = 0.35,
    wet: float = 0.25,
    *,
    ping_pong: bool = False,
    damping_hz: float | None = 6000.0,
) -> np.ndarray:
    """Tempo-synced feedback delay (with optional stereo ping-pong and feedback lowpass damping)."""
    sr_f = _validate_sr(sr)
    bpm_f = float(bpm)
    if not math.isfinite(bpm_f) or bpm_f <= 0.0:
        raise ValueError(f"bpm must be finite and positive, got {bpm!r}")
    fb = float(feedback)
    if not math.isfinite(fb) or abs(fb) >= 0.99:
        raise ValueError(f"feedback must be in (-0.99, 0.99), got {feedback!r}")
    wet_f = float(np.clip(wet, 0.0, 1.0))

    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0 or wet_f == 0.0:
        return _restore_shape(arr, was_1d)

    delay_s = _division_to_beats(division) * (60.0 / bpm_f)
    delay_n = max(1, int(round(delay_s * sr_f)))
    n, n_ch = arr.shape

    use_damp = damping_hz is not None and 0.0 < float(damping_hz) < 0.49 * sr_f
    damp_sos = biquad_coeffs("lowpass", sr_f, float(damping_hz), q=0.707)[np.newaxis, :] if use_damp else None

    wet_sig = np.zeros_like(arr)
    use_pp = ping_pong and n_ch == 2
    # Exact block-hop recurrence: delay_n is always constant so each chunk reads only prior outputs.
    for start in range(delay_n, n, delay_n):
        end = min(n, start + delay_n)
        span = end - start
        prev_in = arr[start - delay_n : start - delay_n + span]
        prev_fb = wet_sig[start - delay_n : start - delay_n + span]
        if use_pp:
            # Swap L/R on feedback taps for ping-pong bounces.
            fed = prev_in + fb * prev_fb[:, ::-1]
        else:
            fed = prev_in + fb * prev_fb
        if damp_sos is not None:
            fed = signal.sosfilt(damp_sos, fed, axis=0)
        wet_sig[start:end] = fed

    out = (1.0 - wet_f) * arr + wet_f * wet_sig
    return _restore_shape(out, was_1d)


def _pan_to_channels(arr_2d: np.ndarray, pan: float, channels: int) -> np.ndarray:
    if channels == 1:
        return np.mean(arr_2d, axis=1, keepdims=True)
    p = float(np.clip(pan, -1.0, 1.0))
    if arr_2d.shape[1] == 1:
        angle = (p + 1.0) * (math.pi * 0.25)
        return np.column_stack((arr_2d[:, 0] * math.cos(angle), arr_2d[:, 0] * math.sin(angle)))
    base = arr_2d[:, :2]
    # Balance law preserves centered stereo content at unity while smoothly panning toward L/R.
    left_g = math.cos(max(0.0, p) * math.pi * 0.5)
    right_g = math.cos(max(0.0, -p) * math.pi * 0.5)
    return np.column_stack((base[:, 0] * left_g, base[:, 1] * right_g))


def mix_stems(
    stems: Sequence[Mapping[str, Any]] | Mapping[str, Mapping[str, Any]],
    sr: float,
    channels: int = 2,
    master_config: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Full multi-stem mixing console with EQ, dynamics, sidechain routing, sends, and mastering."""
    sr_f = _validate_sr(sr)
    ch = int(channels)
    if ch not in (1, 2):
        raise ValueError(f"channels must be 1 or 2, got {channels!r}")

    stem_list: list[dict[str, Any]] = []
    if isinstance(stems, Mapping):
        for name, spec in stems.items():
            item = dict(spec)
            item.setdefault("name", str(name))
            stem_list.append(item)
    else:
        for idx, spec in enumerate(stems):
            item = dict(spec)
            item.setdefault("name", f"stem_{idx}")
            stem_list.append(item)

    max_len = 0
    normalized_audio: dict[str, np.ndarray] = {}
    for item in stem_list:
        name = str(item["name"])
        if name in normalized_audio:
            raise ValueError(f"duplicate stem name {name!r}")
        arr, _ = _as_audio_2d(item["audio"], name=f"stem[{name}]")
        normalized_audio[name] = arr
        if arr.shape[0] > max_len:
            max_len = arr.shape[0]

    master_cfg = dict(master_config or {})
    if not stem_list or max_len == 0:
        empty = np.zeros((0, ch), dtype=np.float64)
        return {
            "audio": empty,
            "sr": sr_f,
            "channels": ch,
            "stems_processed": {},
            "sidechain_gr_db": {},
            "gain_stage_trim_db": 0.0,
            "loudness": measure_lufs_ebu_r128(empty, sr_f),
            "audit": audit_mix_master(empty, sr_f) if ch == 2 else {},
        }

    any_solo = any(bool(item.get("solo", False)) for item in stem_list)
    active_names = {
        str(item["name"])
        for item in stem_list
        if not bool(item.get("mute", False)) and (not any_solo or bool(item.get("solo", False)))
    }

    # Pass 1: pad, gain, pan, HPF, parametric EQ, per-stem compression (keys stay ready for sidechain).
    pre_sc: dict[str, np.ndarray] = {}
    specs_by_name: dict[str, dict[str, Any]] = {}
    for item in stem_list:
        name = str(item["name"])
        specs_by_name[name] = item
        arr = normalized_audio[name]
        if arr.shape[0] < max_len:
            arr = np.pad(arr, ((0, max_len - arr.shape[0]), (0, 0)))
        gain = _db_to_lin(float(item.get("gain_db", 0.0)))
        sig = _pan_to_channels(arr * gain, float(item.get("pan", 0.0)), ch)
        hpf_hz = item.get("hpf_hz")
        if hpf_hz is not None:
            hp_row = biquad_coeffs("highpass", sr_f, float(hpf_hz), q=0.707)[np.newaxis, :]
            sig = signal.sosfilt(np.vstack([hp_row, hp_row]), sig, axis=0)
        eq_bands = item.get("eq_bands")
        if eq_bands:
            sig = apply_parametric_eq(sig, sr_f, eq_bands)
        comp = item.get("compressor")
        if comp:
            sig = compress_bus(
                sig,
                sr_f,
                threshold_db=float(comp.get("threshold_db", -18.0)),
                ratio=float(comp.get("ratio", 4.0)),
                attack_ms=float(comp.get("attack_ms", 10.0)),
                release_ms=float(comp.get("release_ms", 100.0)),
                knee_db=float(comp.get("knee_db", 6.0)),
                makeup_db=float(comp.get("makeup_db", 0.0)),
            )
        pre_sc[name] = sig

    # Pass 2: external-key sidechain routing + dry/send summing.
    processed: dict[str, np.ndarray] = {}
    sc_traces: dict[str, np.ndarray] = {}
    dry_bus = np.zeros((max_len, ch), dtype=np.float64)
    reverb_bus = np.zeros((max_len, ch), dtype=np.float64)
    delay_bus = np.zeros((max_len, ch), dtype=np.float64)
    has_reverb_send = False
    has_delay_send = False

    for name, item in specs_by_name.items():
        if name not in active_names:
            continue
        sig = pre_sc[name]
        sc_cfg = item.get("sidechain")
        if sc_cfg:
            key_name = str(sc_cfg["key"])
            if key_name not in pre_sc:
                raise ValueError(f"stem {name!r} references missing sidechain key {key_name!r}")
            sig, gr_db = sidechain_duck(
                sig,
                pre_sc[key_name],
                sr_f,
                threshold_db=float(sc_cfg.get("threshold_db", -24.0)),
                ratio=float(sc_cfg.get("ratio", 8.0)),
                attack_ms=float(sc_cfg.get("attack_ms", 5.0)),
                release_ms=float(sc_cfg.get("release_ms", 150.0)),
                knee_db=float(sc_cfg.get("knee_db", 3.0)),
                max_reduction_db=sc_cfg.get("max_reduction_db"),
            )
            sc_traces[name] = gr_db
        processed[name] = sig
        dry_bus += sig
        rev_send = float(item.get("reverb_send", 0.0))
        if rev_send > 0.0:
            reverb_bus += sig * rev_send
            has_reverb_send = True
        dly_send = float(item.get("delay_send", 0.0))
        if dly_send > 0.0:
            delay_bus += sig * dly_send
            has_delay_send = True

    master = dry_bus
    if has_reverb_send:
        rev_cfg = dict(master_cfg.get("reverb") or {})
        master += algorithmic_reverb(
            reverb_bus,
            sr_f,
            room_size=float(rev_cfg.get("room_size", 0.55)),
            damping=float(rev_cfg.get("damping", 0.45)),
            wet=float(rev_cfg.get("wet", 1.0)),
            predelay_ms=float(rev_cfg.get("predelay_ms", 15.0)),
            decay_s=rev_cfg.get("decay_s"),
        )
    if has_delay_send:
        dly_cfg = dict(master_cfg.get("delay") or {})
        master += tempo_sync_delay(
            delay_bus,
            sr_f,
            bpm=float(dly_cfg.get("bpm", 120.0)),
            division=dly_cfg.get("division", "1/8"),
            feedback=float(dly_cfg.get("feedback", 0.35)),
            wet=float(dly_cfg.get("wet", 1.0)),
            ping_pong=bool(dly_cfg.get("ping_pong", ch == 2)),
            damping_hz=dly_cfg.get("damping_hz", 6000.0),
        )

    # Automatic gain staging before master bus chain (preserves headroom without clipping or boosting silence).
    trim_db = 0.0
    if bool(master_cfg.get("auto_gain_stage", False)):
        headroom_dbfs = float(master_cfg.get("headroom_dbfs", -6.0))
        peak = float(np.max(np.abs(master)))
        if peak > _EPS:
            target_lin = _db_to_lin(headroom_dbfs)
            if peak > target_lin:
                trim_db = _lin_to_db(target_lin / peak)
                master = master * (target_lin / peak)

    if master_cfg.get("eq_bands"):
        master = apply_parametric_eq(master, sr_f, master_cfg["eq_bands"])
    if ch == 2 and master_cfg.get("mono_below_hz") is not None:
        master = mono_below_hz(master, sr_f, float(master_cfg["mono_below_hz"]))
    if ch == 2 and master_cfg.get("stereo_width") is not None:
        master = stereo_width(master, float(master_cfg["stereo_width"]))
    if master_cfg.get("bus_compressor"):
        bc = dict(master_cfg["bus_compressor"])
        master = compress_bus(
            master,
            sr_f,
            threshold_db=float(bc.get("threshold_db", -16.0)),
            ratio=float(bc.get("ratio", 2.5)),
            attack_ms=float(bc.get("attack_ms", 15.0)),
            release_ms=float(bc.get("release_ms", 120.0)),
            knee_db=float(bc.get("knee_db", 6.0)),
            makeup_db=float(bc.get("makeup_db", 0.0)),
        )
    if master_cfg.get("multiband_compressor"):
        mb = dict(master_cfg["multiband_compressor"])
        master = multiband_compress(
            master,
            sr_f,
            low_hz=float(mb.get("low_hz", 200.0)),
            high_hz=float(mb.get("high_hz", 2500.0)),
            bands=mb.get("bands"),
        )
    if master_cfg.get("target_lufs") is not None:
        pre_lufs = measure_lufs_ebu_r128(master, sr_f)["integrated_lufs"]
        if math.isfinite(pre_lufs):
            delta_db = float(master_cfg["target_lufs"]) - pre_lufs
            master = master * _db_to_lin(delta_db)
            trim_db += delta_db
    if master_cfg.get("limiter") is not None:
        lim = dict(master_cfg["limiter"])
        master = true_peak_limiter(
            master,
            sr_f,
            ceiling_dbtp=float(lim.get("ceiling_dbtp", -1.0)),
            oversample=int(lim.get("oversample", 4)),
            lookahead_ms=float(lim.get("lookahead_ms", 5.0)),
            release_ms=float(lim.get("release_ms", 80.0)),
        )

    loudness = measure_lufs_ebu_r128(master, sr_f)
    audit = audit_mix_master(master, sr_f, stems=processed) if ch == 2 else {}
    return {
        "audio": master,
        "sr": sr_f,
        "channels": ch,
        "stems_processed": processed,
        "sidechain_gr_db": sc_traces,
        "gain_stage_trim_db": trim_db,
        "loudness": loudness,
        "audit": audit,
    }


# ---------------------------------------------------------------------------
# 5. ITU-R BS.1770-4 / EBU R128 loudness meter and mix master diagnostics
# ---------------------------------------------------------------------------

def _k_weighting_sos(sr: float) -> np.ndarray:
    """Exact ITU-R BS.1770-4 two-stage K-weighting SOS matrix for arbitrary sample rate ``sr``."""
    # Stage 1: acoustic head high-shelf.
    k1 = math.tan(math.pi * _BS1770_SHELF_F0 / sr)
    vh = 10.0 ** (_BS1770_SHELF_G_DB / 20.0)
    vb = vh ** 0.4996667741545416
    a0_1 = 1.0 + k1 / _BS1770_SHELF_Q + k1 * k1
    s1 = np.array([
        (vh + vb * k1 / _BS1770_SHELF_Q + k1 * k1) / a0_1,
        2.0 * (k1 * k1 - vh) / a0_1,
        (vh - vb * k1 / _BS1770_SHELF_Q + k1 * k1) / a0_1,
        1.0,
        2.0 * (k1 * k1 - 1.0) / a0_1,
        (1.0 - k1 / _BS1770_SHELF_Q + k1 * k1) / a0_1,
    ], dtype=np.float64)

    # Stage 2: RLB high-pass.
    k2 = math.tan(math.pi * _BS1770_HP_F0 / sr)
    a0_2 = 1.0 + k2 / _BS1770_HP_Q + k2 * k2
    s2 = np.array([
        1.0,
        -2.0,
        1.0,
        1.0,
        2.0 * (k2 * k2 - 1.0) / a0_2,
        (1.0 - k2 / _BS1770_HP_Q + k2 * k2) / a0_2,
    ], dtype=np.float64)
    return np.vstack((s1, s2))


def _bs1770_channel_weights(n_channels: int) -> np.ndarray:
    if n_channels <= 3:
        return np.ones(n_channels, dtype=np.float64)
    if n_channels == 4:
        return np.array([1.0, 1.0, 1.41, 1.41], dtype=np.float64)
    if n_channels == 5:
        return np.array([1.0, 1.0, 1.0, 1.41, 1.41], dtype=np.float64)
    if n_channels == 6:
        return np.array([1.0, 1.0, 1.0, 0.0, 1.41, 1.41], dtype=np.float64)
    weights = np.ones(n_channels, dtype=np.float64)
    weights[3] = 0.0
    return weights


def _sliding_block_energy(weighted_sq: np.ndarray, block_n: int, hop_n: int) -> np.ndarray:
    n = weighted_sq.shape[0]
    if n < block_n or block_n <= 0:
        return np.zeros(0, dtype=np.float64)
    csum = np.concatenate(([0.0], np.cumsum(weighted_sq)))
    starts = np.arange(0, n - block_n + 1, hop_n)
    return (csum[starts + block_n] - csum[starts]) / float(block_n)


def measure_lufs_ebu_r128(audio: np.ndarray, sr: float, *, oversample: int = 4) -> dict[str, Any]:
    """Measure ITU-R BS.1770-4 / EBU R128 loudness, LRA, sample peak, and oversampled true peak."""
    sr_f = _validate_sr(sr)
    if sr_f <= 2.0 * _BS1770_SHELF_F0:
        raise ValueError(f"sample rate must exceed {2.0 * _BS1770_SHELF_F0:.0f} Hz for BS.1770-4 K-weighting, got {sr_f}")
    arr, _ = _as_audio_2d(audio)
    n, n_ch = arr.shape
    if n == 0:
        return {
            "integrated_lufs": -math.inf,
            "momentary_max_lufs": -math.inf,
            "short_term_max_lufs": -math.inf,
            "lra_lu": 0.0,
            "true_peak_dbtp": -math.inf,
            "sample_peak_dbfs": -math.inf,
            "momentary_lufs": np.zeros(0, dtype=np.float64),
            "short_term_lufs": np.zeros(0, dtype=np.float64),
            "block_count": 0,
            "is_empty": True,
            "short_clip": False,
        }

    sample_peak_lin = float(np.max(np.abs(arr)))
    true_peak_lin = _measure_true_peak_lin(arr, max(1, int(oversample)))
    k_sos = _k_weighting_sos(sr_f)
    k_sig = signal.sosfilt(k_sos, arr, axis=0)
    weights = _bs1770_channel_weights(n_ch)
    weighted_sq = np.sum((k_sig ** 2) * weights[np.newaxis, :], axis=1)

    m_block = max(1, int(round(_BS1770_BLOCK_S * sr_f)))
    s_block = max(1, int(round(_BS1770_SHORT_TERM_S * sr_f)))
    hop = max(1, int(round(_BS1770_HOP_S * sr_f)))

    short_clip = n < m_block
    if short_clip:
        m_energy = np.array([float(np.mean(weighted_sq))], dtype=np.float64)
    else:
        m_energy = _sliding_block_energy(weighted_sq, m_block, hop)

    with np.errstate(divide="ignore"):
        m_lufs = np.where(m_energy > 0.0, -0.691 + 10.0 * np.log10(np.maximum(m_energy, 1e-30)), -math.inf)

    # Double gating (BS.1770-4): -70 LUFS absolute gate, then -10 LU relative gate.
    abs_mask = m_lufs > _BS1770_ABS_GATE_LUFS
    if np.any(abs_mask):
        z_abs = float(np.mean(m_energy[abs_mask]))
        rel_gate = -0.691 + 10.0 * math.log10(max(z_abs, 1e-30)) + _BS1770_REL_GATE_LU
        rel_mask = abs_mask & (m_lufs > rel_gate)
        if np.any(rel_mask):
            integrated_lufs = -0.691 + 10.0 * math.log10(max(float(np.mean(m_energy[rel_mask])), 1e-30))
        else:
            integrated_lufs = -math.inf
    else:
        integrated_lufs = -math.inf

    if n < s_block:
        st_energy = np.array([], dtype=np.float64)
        st_lufs = np.zeros(0, dtype=np.float64)
        st_max = float(np.max(m_lufs)) if m_lufs.size else -math.inf
        lra_lu = 0.0
    else:
        st_energy = _sliding_block_energy(weighted_sq, s_block, hop)
        with np.errstate(divide="ignore"):
            st_lufs = np.where(st_energy > 0.0, -0.691 + 10.0 * np.log10(np.maximum(st_energy, 1e-30)), -math.inf)
        st_max = float(np.max(st_lufs))
        st_abs = st_lufs > _BS1770_ABS_GATE_LUFS
        if np.any(st_abs):
            st_z = float(np.mean(st_energy[st_abs]))
            st_rel_gate = -0.691 + 10.0 * math.log10(max(st_z, 1e-30)) + _EBU_LRA_REL_GATE_LU
            gated_st = st_lufs[st_abs & (st_lufs > st_rel_gate)]
            lra_lu = float(np.percentile(gated_st, 95) - np.percentile(gated_st, 10)) if gated_st.size >= 2 else 0.0
        else:
            lra_lu = 0.0

    return {
        "integrated_lufs": float(integrated_lufs),
        "momentary_max_lufs": float(np.max(m_lufs)) if m_lufs.size else -math.inf,
        "short_term_max_lufs": float(st_max),
        "lra_lu": float(lra_lu),
        "true_peak_dbtp": _lin_to_db_or_neginf(true_peak_lin),
        "sample_peak_dbfs": _lin_to_db_or_neginf(sample_peak_lin),
        "momentary_lufs": m_lufs,
        "short_term_lufs": st_lufs,
        "block_count": int(m_lufs.size),
        "is_empty": False,
        "short_clip": bool(short_clip),
    }


def _spectrum_power(arr_2d: np.ndarray, sr: float) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(freqs_hz, mean_power_per_bin)`` normalized so sum across bins equals mean square."""
    mono_ref = np.mean(arr_2d, axis=1) if arr_2d.shape[1] > 1 else arr_2d[:, 0]
    n = mono_ref.shape[0]
    if n < 2:
        return np.zeros(0, dtype=np.float64), np.zeros(0, dtype=np.float64)
    win = np.hanning(n)
    win_energy = float(np.sum(win ** 2))
    if win_energy <= 0.0:
        return np.zeros(0, dtype=np.float64), np.zeros(0, dtype=np.float64)
    spec = np.fft.rfft(mono_ref * win)
    mag2 = (np.abs(spec) ** 2) / win_energy
    if n % 2 == 0:
        mag2[1:-1] *= 2.0
    else:
        mag2[1:] *= 2.0
    # Convert total energy into mean-square amplitude per bin (matches RMS^2).
    power = mag2 / float(n)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    return freqs, power


def _band_rms_dbfs(freqs: np.ndarray, power: np.ndarray, low_hz: float, high_hz: float) -> float:
    if freqs.size == 0 or high_hz <= low_hz:
        return -math.inf
    mask = (freqs >= low_hz) & (freqs < high_hz)
    if not np.any(mask):
        return -math.inf
    p_sum = float(np.sum(power[mask]))
    if p_sum <= 0.0:
        return -math.inf
    return float(10.0 * math.log10(p_sum))


def _detect_masking_clashes(stems: Mapping[str, np.ndarray], sr: float) -> list[dict[str, Any]]:
    """Detect inter-stem frequency masking clashes across ISO 1/3-octave critical bands."""
    if len(stems) < 2:
        return []
    nyq = 0.5 * sr
    half_third = 2.0 ** (1.0 / 6.0)
    spectra: dict[str, tuple[np.ndarray, np.ndarray, float]] = {}
    for name, raw in stems.items():
        arr, _ = _as_audio_2d(raw, name=f"stem[{name}]")
        if arr.shape[0] < 4:
            continue
        freqs, pwr = _spectrum_power(arr, sr)
        total_p = float(np.sum(pwr))
        if total_p <= _EPS:
            continue
        spectra[str(name)] = (freqs, pwr, total_p)

    names = sorted(spectra.keys())
    clashes: list[dict[str, Any]] = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            na, nb = names[i], names[j]
            fa, pa, ta = spectra[na]
            fb, pb, tb = spectra[nb]
            # Use common peak band normalization per stem so quiet background noise doesn't trigger.
            for fc in _THIRD_OCTAVE_CENTERS_HZ:
                lo = fc / half_third
                hi = fc * half_third
                if lo >= nyq:
                    continue
                hi = min(hi, nyq)
                db_a = _band_rms_dbfs(fa, pa, lo, hi)
                db_b = _band_rms_dbfs(fb, pb, lo, hi)
                if db_a < -45.0 or db_b < -45.0:
                    continue
                share_a = (10.0 ** (db_a / 10.0)) / ta
                share_b = (10.0 ** (db_b / 10.0)) / tb
                if share_a < 0.08 or share_b < 0.08:
                    continue
                diff_db = abs(db_a - db_b)
                if diff_db > 12.0:
                    continue
                overlap_score = float(min(share_a, share_b) * (1.0 - diff_db / 18.0))
                if overlap_score < 0.05:
                    continue
                if overlap_score >= 0.25:
                    severity = "high"
                elif overlap_score >= 0.12:
                    severity = "medium"
                else:
                    severity = "low"
                clashes.append({
                    "stem_a": na,
                    "stem_b": nb,
                    "band_hz": float(fc),
                    "low_hz": float(lo),
                    "high_hz": float(hi),
                    "stem_a_dbfs": float(db_a),
                    "stem_b_dbfs": float(db_b),
                    "overlap_score": overlap_score,
                    "severity": severity,
                })
    clashes.sort(key=lambda c: (-c["overlap_score"], c["band_hz"], c["stem_a"], c["stem_b"]))
    return clashes


def audit_mix_master(
    stereo: np.ndarray,
    sr: float,
    stems: Mapping[str, np.ndarray] | None = None,
    *,
    sub_cutoff_hz: float = 120.0,
) -> dict[str, Any]:
    """Audit a stereo master for loudness, phase coherence, mono compatibility, sub leak, and masking."""
    sr_f = _validate_sr(sr)
    arr = _as_stereo(stereo)
    loudness = measure_lufs_ebu_r128(arr, sr_f)
    if arr.shape[0] == 0:
        return {
            "loudness": loudness,
            "phase_correlation": 0.0,
            "min_window_correlation": 0.0,
            "mono_compat_loss_db": 0.0,
            "mono_sum_delta_db": 0.0,
            "sub_bass_stereo_leak_db": -math.inf,
            "crest_factor_db": 0.0,
            "spectral_balance_db": {name: -math.inf for name, _, _ in SPECTRAL_BANDS},
            "spectral_share_pct": {name: 0.0 for name, _, _ in SPECTRAL_BANDS},
            "masking_clashes": [],
            "warnings": [],
            "is_empty": True,
        }

    left = arr[:, 0]
    right = arr[:, 1]
    e_l = float(np.sum(left ** 2))
    e_r = float(np.sum(right ** 2))
    denom = math.sqrt(e_l * e_r)
    corr = float(np.clip(float(np.sum(left * right)) / denom, -1.0, 1.0)) if denom > _EPS else 0.0

    # Worst 100 ms window phase correlation.
    win_n = max(16, int(round(0.1 * sr_f)))
    if arr.shape[0] >= win_n:
        min_corr = corr
        for start in range(0, arr.shape[0] - win_n + 1, max(1, win_n // 2)):
            wl = left[start : start + win_n]
            wr = right[start : start + win_n]
            wd = math.sqrt(float(np.sum(wl ** 2)) * float(np.sum(wr ** 2)))
            if wd > 1e-8:
                wc = float(np.clip(float(np.sum(wl * wr)) / wd, -1.0, 1.0))
                if wc < min_corr:
                    min_corr = wc
    else:
        min_corr = corr

    mid, side = encode_mid_side(arr)
    rms_lr = math.sqrt(0.5 * (float(np.mean(left ** 2)) + float(np.mean(right ** 2))))
    rms_mono = math.sqrt(float(np.mean(mid ** 2)))
    if rms_lr > _EPS:
        mono_delta_db = _lin_to_db(rms_mono / rms_lr, floor_db=-120.0)
        mono_loss_db = max(0.0, -mono_delta_db)
        peak = float(np.max(np.abs(arr)))
        crest_db = max(0.0, _lin_to_db(peak / rms_lr, floor_db=0.0))
    else:
        mono_delta_db = 0.0
        mono_loss_db = 0.0
        crest_db = 0.0

    # Sub-bass stereo leak: side RMS relative to total sub RMS (<= 0 dB, -inf for pure mono sub).
    fc = min(float(sub_cutoff_hz), 0.45 * sr_f)
    mid_sub, _ = _linkwitz_riley_split(mid, sr_f, fc, lr_order=4, zero_phase=True)
    side_sub, _ = _linkwitz_riley_split(side, sr_f, fc, lr_order=4, zero_phase=True)
    p_mid_sub = float(np.mean(mid_sub ** 2))
    p_side_sub = float(np.mean(side_sub ** 2))
    p_tot_sub = p_mid_sub + p_side_sub
    if p_tot_sub <= 1e-20 or p_side_sub <= 1e-20:
        sub_leak_db = -math.inf
    else:
        sub_leak_db = float(10.0 * math.log10(p_side_sub / p_tot_sub))

    # 6-band spectral balance using stereo average power spectrum.
    fl, pl = _spectrum_power(arr[:, :1], sr_f)
    _, pr = _spectrum_power(arr[:, 1:2], sr_f)
    p_avg = 0.5 * (pl + pr)
    band_db: dict[str, float] = {}
    band_p: dict[str, float] = {}
    nyq = 0.49 * sr_f
    for bname, lo, hi in SPECTRAL_BANDS:
        hi_eff = min(hi, nyq)
        if lo >= hi_eff:
            band_db[bname] = -math.inf
            band_p[bname] = 0.0
        else:
            b_db = _band_rms_dbfs(fl, p_avg, lo, hi_eff)
            band_db[bname] = b_db
            band_p[bname] = 0.0 if not math.isfinite(b_db) else float(10.0 ** (b_db / 10.0))
    total_band_p = sum(band_p.values())
    band_pct = {
        bname: (100.0 * band_p[bname] / total_band_p if total_band_p > 0.0 else 0.0)
        for bname, _, _ in SPECTRAL_BANDS
    }

    masking = _detect_masking_clashes(stems, sr_f) if stems else []
    warnings: list[str] = []
    if corr < -0.5:
        warnings.append("PHASE_INVERTED")
    elif corr < 0.0:
        warnings.append("LOW_PHASE_CORRELATION")
    if math.isfinite(sub_leak_db) and sub_leak_db > -20.0:
        warnings.append("SUB_BASS_STEREO_LEAK")
    if math.isfinite(loudness["true_peak_dbtp"]) and loudness["true_peak_dbtp"] > -0.1:
        warnings.append("TRUE_PEAK_OVER")
    if any(c["severity"] == "high" for c in masking):
        warnings.append("STEM_MASKING")

    return {
        "loudness": loudness,
        "phase_correlation": corr,
        "min_window_correlation": min_corr,
        "mono_compat_loss_db": mono_loss_db,
        "mono_sum_delta_db": mono_delta_db,
        "sub_bass_stereo_leak_db": sub_leak_db,
        "crest_factor_db": crest_db,
        "spectral_balance_db": band_db,
        "spectral_share_pct": band_pct,
        "masking_clashes": masking,
        "warnings": warnings,
        "is_empty": False,
    }


_CLI_VERBS = ("eq", "sidechain", "master", "audit", "mix_stems")


def _safe_out_filename(raw: Any, default: str) -> str:
    if raw is None:
        return default
    name = str(raw).strip()
    if not name or "/" in name or "\\" in name or name in (".", "..") or name.startswith("."):
        raise ValueError(f"output filename must be a plain filename inside out_dir, got {raw!r}")
    return name


def _safe_stem_filename(name: str, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(name)).strip("._-")
    return f"{cleaned or fallback}.wav"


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


def _audit_for_output(audio: np.ndarray, sr: int, *, stems: Mapping[str, np.ndarray] | None = None, sub_cutoff_hz: float = 120.0) -> dict[str, Any]:
    arr, was_1d = _as_audio_2d(audio)
    promoted = False
    if was_1d or arr.shape[1] == 1:
        stereo = np.repeat(arr[:, :1], 2, axis=1)
        promoted = True
    elif arr.shape[1] == 2:
        stereo = arr
    else:
        raise ValueError(f"audit expects mono or stereo audio, got {arr.shape[1]} channels")
    result = audit_mix_master(stereo, float(sr), stems=stems, sub_cutoff_hz=sub_cutoff_hz)
    result["sample_rate"] = int(sr)
    result["input_channels"] = 1 if promoted else 2
    result["promoted_from_mono"] = promoted
    return result


def _compact_loudness(loudness: Mapping[str, Any]) -> dict[str, Any]:
    return {
        k: v
        for k, v in loudness.items()
        if k not in ("momentary_lufs", "short_term_lufs")
    }


def _collect_master_config(spec: Mapping[str, Any]) -> dict[str, Any]:
    cfg: dict[str, Any] = dict(spec.get("master_config") or {})
    for key in (
        "eq_bands",
        "mono_below_hz",
        "stereo_width",
        "bus_compressor",
        "multiband_compressor",
        "target_lufs",
        "limiter",
        "auto_gain_stage",
        "headroom_dbfs",
        "reverb",
        "delay",
    ):
        if key in spec and key not in cfg:
            cfg[key] = spec[key]
    if "ceiling_dbtp" in spec and "limiter" not in cfg:
        cfg["limiter"] = {"ceiling_dbtp": float(spec["ceiling_dbtp"])}
    return cfg


def _load_stems_spec(raw_stems: Any, spec_dir: Path) -> tuple[list[dict[str, Any]], int]:
    items: list[dict[str, Any]] = []
    if isinstance(raw_stems, Mapping):
        for name, cfg in raw_stems.items():
            if not isinstance(cfg, Mapping) or "audio" not in cfg:
                raise ValueError(f"stem {name!r} must be an object containing 'audio'")
            row = dict(cfg)
            row.setdefault("name", str(name))
            items.append(row)
    elif isinstance(raw_stems, list):
        for idx, cfg in enumerate(raw_stems):
            if not isinstance(cfg, Mapping) or "audio" not in cfg:
                raise ValueError(f"stem {idx} must be an object containing 'audio'")
            row = dict(cfg)
            row.setdefault("name", f"stem_{idx}")
            items.append(row)
    else:
        raise ValueError("stems must be a non-empty list or object")

    if not items:
        raise ValueError("stems must be non-empty")

    common_sr: int | None = None
    loaded: list[dict[str, Any]] = []
    for row in items:
        audio, sr = read_wav(_resolve_audio_path(row["audio"], spec_dir))
        if common_sr is None:
            common_sr = sr
        elif sr != common_sr:
            raise ValueError(f"stem sample rate mismatch: expected {common_sr} Hz, got {sr} Hz for {row['name']!r}")
        row["audio"] = audio
        loaded.append(row)
    return loaded, int(common_sr or 48000)


def _cli_eq(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "audio" not in spec:
        raise ValueError("eq spec requires 'audio' WAV path")
    bands = spec.get("bands")
    if not isinstance(bands, list):
        raise ValueError("eq spec requires a 'bands' list")
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
    out = apply_parametric_eq(audio, float(sr), bands)
    arr2, _ = _as_audio_2d(out)
    if arr2.shape[1] == 2:
        if spec.get("mono_below_hz") is not None:
            out = mono_below_hz(out, float(sr), float(spec["mono_below_hz"]))
        if spec.get("stereo_width") is not None:
            out = stereo_width(out, float(spec["stereo_width"]))
    out_wav = write_wav(out_dir / wav_name, out, sr, bit_depth=bit_depth)
    audit = _audit_for_output(out, sr)
    _write_json(out_dir / "audit.json", audit)
    out2, _ = _as_audio_2d(out)
    return {
        "verb": "eq",
        "source": str(spec["audio"]),
        "sample_rate": sr,
        "frames": int(out2.shape[0]),
        "channels": int(out2.shape[1]),
        "duration_s": round(out2.shape[0] / float(sr), 6),
        "band_count": len(bands),
        "loudness": _compact_loudness(audit["loudness"]),
        "warnings": audit["warnings"],
        "audit_file": "audit.json",
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }


def _cli_sidechain(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "target" not in spec or "key" not in spec:
        raise ValueError("sidechain spec requires 'target' and 'key' WAV paths")
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    target, sr_t = read_wav(_resolve_audio_path(spec["target"], spec_dir))
    key_sig, sr_k = read_wav(_resolve_audio_path(spec["key"], spec_dir))
    if sr_t != sr_k:
        raise ValueError(f"sample rate mismatch: target={sr_t} Hz vs key={sr_k} Hz")
    ducked, gr_db = sidechain_duck(
        target,
        key_sig,
        float(sr_t),
        threshold_db=float(spec.get("threshold_db", -24.0)),
        ratio=float(spec.get("ratio", 8.0)),
        attack_ms=float(spec.get("attack_ms", 5.0)),
        release_ms=float(spec.get("release_ms", 150.0)),
        knee_db=float(spec.get("knee_db", 3.0)),
        max_reduction_db=spec.get("max_reduction_db"),
    )
    out_wav = write_wav(out_dir / wav_name, ducked, sr_t, bit_depth=bit_depth)
    audit = _audit_for_output(ducked, sr_t)
    _write_json(out_dir / "audit.json", audit)
    out2, _ = _as_audio_2d(ducked)
    return {
        "verb": "sidechain",
        "sample_rate": sr_t,
        "frames": int(out2.shape[0]),
        "channels": int(out2.shape[1]),
        "duration_s": round(out2.shape[0] / float(sr_t), 6),
        "min_gr_db": float(np.min(gr_db)) if gr_db.size else 0.0,
        "mean_gr_db": float(np.mean(gr_db)) if gr_db.size else 0.0,
        "loudness": _compact_loudness(audit["loudness"]),
        "warnings": audit["warnings"],
        "audit_file": "audit.json",
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }


def _cli_master(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "audio" not in spec:
        raise ValueError("master spec requires 'audio' WAV path")
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
    arr2, _ = _as_audio_2d(audio)
    channels = 2 if arr2.shape[1] >= 2 else int(spec.get("channels", 2))
    master_cfg = _collect_master_config(spec)
    res = mix_stems([{"name": "master", "audio": audio}], float(sr), channels=channels, master_config=master_cfg)
    out_wav = write_wav(out_dir / wav_name, res["audio"], sr, bit_depth=bit_depth)
    audit = res["audit"] if res["audit"] else _audit_for_output(res["audio"], sr)
    _write_json(out_dir / "audit.json", audit)
    out2, _ = _as_audio_2d(res["audio"])
    return {
        "verb": "master",
        "source": str(spec["audio"]),
        "sample_rate": sr,
        "frames": int(out2.shape[0]),
        "channels": int(out2.shape[1]),
        "duration_s": round(out2.shape[0] / float(sr), 6),
        "gain_stage_trim_db": res["gain_stage_trim_db"],
        "loudness": _compact_loudness(res["loudness"]),
        "warnings": audit.get("warnings", []),
        "audit_file": "audit.json",
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }


def _cli_audit(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "audio" not in spec:
        raise ValueError("audit spec requires 'audio' WAV path")
    audio, sr = read_wav(_resolve_audio_path(spec["audio"], spec_dir))
    stems_map: dict[str, np.ndarray] | None = None
    raw_stems = spec.get("stems")
    if raw_stems is not None:
        stems_map = {}
        if isinstance(raw_stems, Mapping):
            for name, path_val in raw_stems.items():
                stem_audio, stem_sr = read_wav(_resolve_audio_path(path_val, spec_dir))
                if stem_sr != sr:
                    raise ValueError(f"stem {name!r} sample rate {stem_sr} Hz does not match master {sr} Hz")
                stems_map[str(name)] = stem_audio
        elif isinstance(raw_stems, list):
            for idx, item in enumerate(raw_stems):
                if not isinstance(item, Mapping) or "audio" not in item:
                    raise ValueError(f"stem {idx} must be an object containing 'audio'")
                name = str(item.get("name", f"stem_{idx}"))
                stem_audio, stem_sr = read_wav(_resolve_audio_path(item["audio"], spec_dir))
                if stem_sr != sr:
                    raise ValueError(f"stem {name!r} sample rate {stem_sr} Hz does not match master {sr} Hz")
                stems_map[name] = stem_audio
        else:
            raise ValueError("audit 'stems' must be a list or object")

    audit = _audit_for_output(audio, sr, stems=stems_map, sub_cutoff_hz=float(spec.get("sub_cutoff_hz", 120.0)))
    _write_json(out_dir / "audit.json", audit)
    return {
        "verb": "audit",
        "source": str(spec["audio"]),
        "sample_rate": sr,
        "input_channels": audit["input_channels"],
        "promoted_from_mono": audit["promoted_from_mono"],
        "loudness": _compact_loudness(audit["loudness"]),
        "phase_correlation": audit["phase_correlation"],
        "min_window_correlation": audit["min_window_correlation"],
        "mono_compat_loss_db": audit["mono_compat_loss_db"],
        "sub_bass_stereo_leak_db": audit["sub_bass_stereo_leak_db"],
        "crest_factor_db": audit["crest_factor_db"],
        "masking_clash_count": len(audit["masking_clashes"]),
        "warnings": audit["warnings"],
        "audit_file": "audit.json",
    }


def _cli_mix_stems(spec: Mapping[str, Any], spec_dir: Path, out_dir: Path) -> dict[str, Any]:
    if "stems" not in spec:
        raise ValueError("mix_stems spec requires 'stems'")
    loaded, sr = _load_stems_spec(spec["stems"], spec_dir)
    channels = int(spec.get("channels", 2))
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    bit_depth = int(spec.get("bit_depth", 24))
    master_cfg = _collect_master_config(spec)
    res = mix_stems(loaded, float(sr), channels=channels, master_config=master_cfg)
    out_wav = write_wav(out_dir / wav_name, res["audio"], sr, bit_depth=bit_depth)
    audit = res["audit"] if res["audit"] else _audit_for_output(res["audio"], sr)
    _write_json(out_dir / "audit.json", audit)
    out2, _ = _as_audio_2d(res["audio"])
    sc_summary = {
        name: {
            "min_gr_db": float(np.min(gr)) if gr.size else 0.0,
            "mean_gr_db": float(np.mean(gr)) if gr.size else 0.0,
        }
        for name, gr in res["sidechain_gr_db"].items()
    }
    report: dict[str, Any] = {
        "verb": "mix_stems",
        "sample_rate": sr,
        "frames": int(out2.shape[0]),
        "channels": int(out2.shape[1]),
        "duration_s": round(out2.shape[0] / float(sr), 6),
        "stem_count": len(loaded),
        "stems_active": sorted(res["stems_processed"].keys()),
        "gain_stage_trim_db": res["gain_stage_trim_db"],
        "sidechain_summary": sc_summary,
        "loudness": _compact_loudness(res["loudness"]),
        "masking_clash_count": len(audit.get("masking_clashes", [])),
        "warnings": audit.get("warnings", []),
        "audit_file": "audit.json",
        "wav": {"file": wav_name, "bit_depth": bit_depth, "bytes": int(out_wav.stat().st_size)},
    }
    if bool(spec.get("write_stems", False)):
        stems_dir = out_dir / "stems"
        stem_files: dict[str, str] = {}
        for idx, (name, stem_audio) in enumerate(res["stems_processed"].items()):
            fname = _safe_stem_filename(name, f"stem_{idx}")
            write_wav(stems_dir / fname, stem_audio, sr, bit_depth=bit_depth)
            stem_files[name] = f"stems/{fname}"
        report["stems"] = stem_files
    return report


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint: ``sound_mixing.py eq|sidechain|master|audit|mix_stems <spec.json> <out_dir>``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3 or args[0] not in _CLI_VERBS:
        print(
            f"usage: sound_mixing.py <{'|'.join(_CLI_VERBS)}> <spec.json> <out_dir>",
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
        if verb == "eq":
            report = _cli_eq(spec, spec_dir, out_dir)
        elif verb == "sidechain":
            report = _cli_sidechain(spec, spec_dir, out_dir)
        elif verb == "master":
            report = _cli_master(spec, spec_dir, out_dir)
        elif verb == "audit":
            report = _cli_audit(spec, spec_dir, out_dir)
        else:
            report = _cli_mix_stems(spec, spec_dir, out_dir)
        _write_json(out_dir / "report.json", report)
    except Exception as exc:
        print(f"sound_mixing {verb} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

