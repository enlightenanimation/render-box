"""Pure NumPy/SciPy meme FX, radio drama/storytelling mixer, and environmental soundscape engine.

Provides three deterministic, cloud-free CLI modes:
- ``meme_fx``: Ear-safe bass-boost / deep-fry (harmonic saturation, missing-fundamental boost,
  4x oversampled soft clipping, BS.1770 K-weighted loudness normalization, strict <= -1.0 dBTP
  true-peak ceiling), varispeed ``nightcore`` / ``slowed_reverb``, formant-shifted character
  voices (``chipmunk``, ``demon``, ``robot``), YTP beat-locked stutter / hard-cut timing, and
  procedural meme stingers (``vine_boom``, ``record_scratch``, ``dramatic_braam``, ``metal_pipe``,
  ``airhorn``).
- ``story_mix``: Multi-character radio drama / audiobook / podcast scene assembler with timed
  (overlapping) dialogue turns, L/C/R stage panning, distance air-absorption low-pass filtering
  and reverb send, lookahead voice-over music-bed sidechain ducking, 7 diegetic space filters
  (``telephone``, ``walkie_talkie``, ``pa_intercom``, ``car_interior``, ``underwater``,
  ``behind_door``, ``cathedral``), chapter stingers, and ACX / podcast / EBU R128 loudness
  compliance audit.
- ``soundscape``: Generative environmental & acoustic-ecology composer synthesizing 16 emitters
  across geophony (``wind``, ``rain``, ``ocean_surf``, ``thunder``, ``fireplace``, ``brook``),
  biophony (``birds``, ``crickets``, ``cicadas``, ``frogs``, ``whales``), and anthrophony
  (``city_hum``, ``cafe_murmur``, ``train_rumble``, ``room_tone``, ``neon_buzz``), with ITD/ILD
  binaural panning, distance air absorption, Doppler pass-by trajectories, circadian/weather
  crossfade automation, seamless zero-click equal-power loop wrap, NDSI-style band balance, and
  listening comfort report.

Uses only the Python standard library, NumPy, and SciPy. Zero ``execution.*`` imports and zero
external binary dependencies.
"""

from __future__ import annotations

import fractions
import hashlib
import json
import math
import sys
import wave
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import ndimage, signal

# ---------------------------------------------------------------------------
# Constants and public registries
# ---------------------------------------------------------------------------

_EPS = 1e-12
_SPEED_OF_SOUND_MPS = 343.0
_HEAD_RADIUS_M = 0.0875

# ITU-R BS.1770-4 K-weighting analog prototype constants.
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

# Freeverb base tuning delays at 44.1 kHz.
_COMB_DELAYS_44K = (1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617)
_ALLPASS_DELAYS_44K = (556, 441, 341, 225)
_STEREO_SPREAD_44K = 23

CLI_MODES = ("meme_fx", "story_mix", "soundscape")

MEME_STINGERS = ("vine_boom", "record_scratch", "dramatic_braam", "metal_pipe", "airhorn")
VOICE_PRESETS = ("chipmunk", "demon", "robot")
MEME_PRESETS = (
    "deep_fry",
    "bass_boost",
    "nightcore",
    "slowed_reverb",
    "chipmunk",
    "demon",
    "robot",
    "stutter",
    "ytp",
    "stinger",
)

DIEGETIC_SPACES = (
    "telephone",
    "walkie_talkie",
    "pa_intercom",
    "car_interior",
    "underwater",
    "behind_door",
    "cathedral",
)

CHAPTER_STINGERS = ("chime", "swoosh", "brass_hit", "harp_swell", "soft_ping") + MEME_STINGERS

COMPLIANCE_TARGETS: dict[str, dict[str, Any]] = {
    "acx": {
        "mode": "rms",
        "rms_min_dbfs": -23.0,
        "rms_max_dbfs": -18.0,
        "true_peak_max_dbtp": -3.0,
        "noise_floor_max_dbfs": -60.0,
    },
    "podcast_stereo": {
        "mode": "lufs",
        "target_lufs": -16.0,
        "lufs_tolerance_lu": 1.0,
        "true_peak_max_dbtp": -1.0,
    },
    "podcast_mono": {
        "mode": "lufs",
        "target_lufs": -19.0,
        "lufs_tolerance_lu": 1.0,
        "true_peak_max_dbtp": -1.0,
    },
    "ebu_r128": {
        "mode": "lufs",
        "target_lufs": -23.0,
        "lufs_tolerance_lu": 1.0,
        "true_peak_max_dbtp": -1.0,
    },
}

GEOPHONY_EMITTERS = ("wind", "rain", "ocean_surf", "thunder", "fireplace", "brook")
BIOPHONY_EMITTERS = ("birds", "crickets", "cicadas", "frogs", "whales")
ANTHROPHONY_EMITTERS = ("city_hum", "cafe_murmur", "train_rumble", "room_tone", "neon_buzz")
SOUNDSCAPE_EMITTERS = GEOPHONY_EMITTERS + BIOPHONY_EMITTERS + ANTHROPHONY_EMITTERS

_EMITTER_CATEGORY: dict[str, str] = {
    **{name: "geophony" for name in GEOPHONY_EMITTERS},
    **{name: "biophony" for name in BIOPHONY_EMITTERS},
    **{name: "anthrophony" for name in ANTHROPHONY_EMITTERS},
}

_STAGE_PAN_LABELS: dict[str, float] = {
    "l": -0.75,
    "left": -0.75,
    "hl": -1.0,
    "hard_left": -1.0,
    "cl": -0.35,
    "center_left": -0.35,
    "c": 0.0,
    "center": 0.0,
    "centre": 0.0,
    "cr": 0.35,
    "center_right": 0.35,
    "r": 0.75,
    "right": 0.75,
    "hr": 1.0,
    "hard_right": 1.0,
}

_CIRCADIAN_WEIGHTS: dict[str, dict[str, float]] = {
    "dawn": {
        "birds": 1.0, "crickets": 0.25, "cicadas": 0.1, "frogs": 0.35, "whales": 0.6,
        "wind": 0.7, "rain": 0.6, "ocean_surf": 0.85, "thunder": 0.4, "fireplace": 0.4, "brook": 0.9,
        "city_hum": 0.55, "cafe_murmur": 0.35, "train_rumble": 0.6, "room_tone": 0.9, "neon_buzz": 0.4,
    },
    "day": {
        "birds": 0.85, "crickets": 0.05, "cicadas": 0.95, "frogs": 0.15, "whales": 0.8,
        "wind": 0.9, "rain": 0.8, "ocean_surf": 1.0, "thunder": 0.7, "fireplace": 0.3, "brook": 1.0,
        "city_hum": 1.0, "cafe_murmur": 1.0, "train_rumble": 0.95, "room_tone": 1.0, "neon_buzz": 0.3,
    },
    "dusk": {
        "birds": 0.55, "crickets": 0.7, "cicadas": 0.6, "frogs": 0.85, "whales": 0.9,
        "wind": 0.75, "rain": 0.75, "ocean_surf": 0.9, "thunder": 0.6, "fireplace": 0.8, "brook": 0.95,
        "city_hum": 0.8, "cafe_murmur": 0.7, "train_rumble": 0.75, "room_tone": 0.95, "neon_buzz": 0.8,
    },
    "night": {
        "birds": 0.08, "crickets": 1.0, "cicadas": 0.1, "frogs": 1.0, "whales": 1.0,
        "wind": 0.65, "rain": 0.85, "ocean_surf": 0.95, "thunder": 0.7, "fireplace": 1.0, "brook": 0.85,
        "city_hum": 0.4, "cafe_murmur": 0.15, "train_rumble": 0.45, "room_tone": 1.0, "neon_buzz": 1.0,
    },
}

_WEATHER_WEIGHTS: dict[str, dict[str, float]] = {
    "clear": {"wind": 0.4, "rain": 0.0, "thunder": 0.0, "birds": 1.0, "crickets": 1.0, "cicadas": 1.0},
    "breeze": {"wind": 0.75, "rain": 0.05, "thunder": 0.0, "birds": 0.85, "crickets": 0.9, "cicadas": 0.9},
    "drizzle": {"wind": 0.65, "rain": 0.55, "thunder": 0.1, "birds": 0.4, "crickets": 0.6, "cicadas": 0.4},
    "storm": {"wind": 1.0, "rain": 1.0, "thunder": 1.0, "birds": 0.1, "crickets": 0.15, "cicadas": 0.05},
}


# ---------------------------------------------------------------------------
# Validation, conversion, strict JSON, and stdlib WAV helpers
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


def _to_stereo(audio: np.ndarray, *, name: str = "audio") -> np.ndarray:
    arr, _ = _as_audio_2d(audio, name=name)
    if arr.shape[1] == 1:
        return np.repeat(arr, 2, axis=1)
    if arr.shape[1] == 2:
        return arr.copy()
    return arr[:, :2].copy()


def _to_mono(audio: np.ndarray, *, name: str = "audio") -> np.ndarray:
    arr, _ = _as_audio_2d(audio, name=name)
    return np.mean(arr, axis=1)


def _restore_shape(arr_2d: np.ndarray, was_1d: bool) -> np.ndarray:
    return arr_2d[:, 0].copy() if was_1d else arr_2d.copy()


def _db_to_lin(db: float) -> float:
    return float(10.0 ** (float(db) / 20.0))


def _lin_to_db(val: float, floor_db: float = -180.0) -> float:
    v = float(val)
    if not math.isfinite(v) or v <= 0.0:
        return float(floor_db)
    return float(max(floor_db, 20.0 * math.log10(v)))


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        v = float(obj)
        if not math.isfinite(v):
            return None
        return round(v, 6)
    if isinstance(obj, np.ndarray):
        return [_json_safe(x) for x in obj.tolist()]
    if isinstance(obj, Mapping):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(x) for x in obj]
    return obj


def _write_json(path: Path, payload: Mapping[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n"
    path.write_text(text, encoding="utf-8")
    return path


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _resolve_input_path(raw: str | Path, base_dir: Path) -> Path:
    p = Path(raw)
    if p.is_absolute():
        return p
    cand = (base_dir / p).resolve()
    if cand.exists():
        return cand
    return Path.cwd().joinpath(p).resolve()


def _safe_out_filename(raw: Any, default: str) -> str:
    name = str(raw or default).strip()
    if not name or "/" in name or "\\" in name or name in (".", ".."):
        return default
    return name


def read_wav(path: str | Path) -> tuple[np.ndarray, int]:
    """Read a PCM WAV file (8/16/24/32-bit) into float64 array ``(N, C)`` in ``[-1, 1]``."""
    wav_path = Path(path)
    with wave.open(str(wav_path), "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
    if n_frames == 0:
        return np.zeros((0, channels), dtype=np.float64), int(sr)
    if sampwidth == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif sampwidth == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sampwidth == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        signed = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        signed = np.where(signed >= 0x800000, signed - 0x1000000, signed)
        data = signed.astype(np.float64) / 8388608.0
    elif sampwidth == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"unsupported WAV sample width {sampwidth} bytes in {wav_path}")
    return data.reshape(n_frames, channels), int(sr)


def quantize_pcm(audio: np.ndarray, bit_depth: int = 24) -> np.ndarray:
    """Round-trip float64 audio through exact integer PCM quantization limits."""
    arr, was_1d = _as_audio_2d(audio)
    if bit_depth == 16:
        scale = 32768.0
        q = np.clip(np.round(arr * scale), -32768, 32767) / scale
    elif bit_depth == 24:
        scale = 8388608.0
        q = np.clip(np.round(arr * scale), -8388608, 8388607) / scale
    elif bit_depth == 32:
        scale = 2147483648.0
        q = np.clip(np.round(arr * scale), -2147483648, 2147483647) / scale
    else:
        raise ValueError(f"bit_depth must be 16, 24, or 32, got {bit_depth}")
    return _restore_shape(q, was_1d)


def write_wav(path: str | Path, audio: np.ndarray, sr: int | float, bit_depth: int = 24) -> Path:
    """Write float64 audio ``(N,)`` or ``(N, C)`` as PCM WAV."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sr_i = int(round(_validate_sr(sr)))
    arr, _ = _as_audio_2d(audio)
    n, ch = arr.shape
    if bit_depth == 16:
        pcm = np.clip(np.round(arr * 32768.0), -32768, 32767).astype("<i2")
        payload = pcm.tobytes()
        sampwidth = 2
    elif bit_depth == 24:
        vals = np.clip(np.round(arr * 8388608.0), -8388608, 8388607).astype(np.int32)
        uvals = np.where(vals < 0, vals + 0x1000000, vals).astype(np.uint32)
        out_b = np.empty((n * ch, 3), dtype=np.uint8)
        flat = uvals.reshape(-1)
        out_b[:, 0] = (flat & 0xFF).astype(np.uint8)
        out_b[:, 1] = ((flat >> 8) & 0xFF).astype(np.uint8)
        out_b[:, 2] = ((flat >> 16) & 0xFF).astype(np.uint8)
        payload = out_b.tobytes()
        sampwidth = 3
    elif bit_depth == 32:
        pcm = np.clip(np.round(arr * 2147483648.0), -2147483648, 2147483647).astype("<i4")
        payload = pcm.tobytes()
        sampwidth = 4
    else:
        raise ValueError(f"bit_depth must be 16, 24, or 32, got {bit_depth}")
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(ch)
        wf.setsampwidth(sampwidth)
        wf.setframerate(sr_i)
        wf.writeframes(payload)
    return out_path


# ---------------------------------------------------------------------------
# Filters, resampling, noise generators, and algorithmic reverb
# ---------------------------------------------------------------------------

def _biquad_sos(kind: str, sr: float, freq_hz: float, q: float = 0.707, gain_db: float = 0.0) -> np.ndarray:
    """Return a single RBJ biquad second-order section ``(1, 6)``."""
    sr_f = _validate_sr(sr)
    fc = float(np.clip(freq_hz, 5.0, 0.485 * sr_f))
    q_f = max(0.05, float(q))
    w0 = 2.0 * math.pi * fc / sr_f
    cw = math.cos(w0)
    sw = math.sin(w0)
    alpha = sw / (2.0 * q_f)
    a_lin = 10.0 ** (float(gain_db) / 40.0)

    if kind == "lowpass":
        b0 = (1.0 - cw) * 0.5
        b1 = 1.0 - cw
        b2 = (1.0 - cw) * 0.5
        a0 = 1.0 + alpha
        a1 = -2.0 * cw
        a2 = 1.0 - alpha
    elif kind == "highpass":
        b0 = (1.0 + cw) * 0.5
        b1 = -(1.0 + cw)
        b2 = (1.0 + cw) * 0.5
        a0 = 1.0 + alpha
        a1 = -2.0 * cw
        a2 = 1.0 - alpha
    elif kind == "bandpass":
        b0 = alpha
        b1 = 0.0
        b2 = -alpha
        a0 = 1.0 + alpha
        a1 = -2.0 * cw
        a2 = 1.0 - alpha
    elif kind == "notch":
        b0 = 1.0
        b1 = -2.0 * cw
        b2 = 1.0
        a0 = 1.0 + alpha
        a1 = -2.0 * cw
        a2 = 1.0 - alpha
    elif kind == "peaking":
        b0 = 1.0 + alpha * a_lin
        b1 = -2.0 * cw
        b2 = 1.0 - alpha * a_lin
        a0 = 1.0 + alpha / a_lin
        a1 = -2.0 * cw
        a2 = 1.0 - alpha / a_lin
    elif kind == "lowshelf":
        sqa = 2.0 * math.sqrt(a_lin) * alpha
        b0 = a_lin * ((a_lin + 1.0) - (a_lin - 1.0) * cw + sqa)
        b1 = 2.0 * a_lin * ((a_lin - 1.0) - (a_lin + 1.0) * cw)
        b2 = a_lin * ((a_lin + 1.0) - (a_lin - 1.0) * cw - sqa)
        a0 = (a_lin + 1.0) + (a_lin - 1.0) * cw + sqa
        a1 = -2.0 * ((a_lin - 1.0) + (a_lin + 1.0) * cw)
        a2 = (a_lin + 1.0) + (a_lin - 1.0) * cw - sqa
    elif kind == "highshelf":
        sqa = 2.0 * math.sqrt(a_lin) * alpha
        b0 = a_lin * ((a_lin + 1.0) + (a_lin - 1.0) * cw + sqa)
        b1 = -2.0 * a_lin * ((a_lin - 1.0) + (a_lin + 1.0) * cw)
        b2 = a_lin * ((a_lin + 1.0) + (a_lin - 1.0) * cw - sqa)
        a0 = (a_lin + 1.0) - (a_lin - 1.0) * cw + sqa
        a1 = 2.0 * ((a_lin - 1.0) - (a_lin + 1.0) * cw)
        a2 = (a_lin + 1.0) - (a_lin - 1.0) * cw - sqa
    else:
        raise ValueError(f"unsupported biquad kind {kind!r}")
    return np.array([[b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0]], dtype=np.float64)


def _apply_sos(audio: np.ndarray, sos: np.ndarray) -> np.ndarray:
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d)
    return _restore_shape(signal.sosfilt(sos, arr, axis=0), was_1d)


def _butter_sos(kind: str, sr: float, cutoff_hz: float | tuple[float, float], order: int = 4) -> np.ndarray:
    nyq = 0.5 * _validate_sr(sr)
    if isinstance(cutoff_hz, tuple):
        lo = float(np.clip(cutoff_hz[0], 5.0, 0.94 * nyq))
        hi = float(np.clip(cutoff_hz[1], lo + 10.0, 0.97 * nyq))
        return signal.butter(order, [lo / nyq, hi / nyq], btype=kind, output="sos")
    fc = float(np.clip(cutoff_hz, 5.0, 0.97 * nyq))
    return signal.butter(order, fc / nyq, btype=kind, output="sos")


def resample_audio_rate(audio: np.ndarray, src_sr: float, dst_sr: float) -> np.ndarray:
    """Resample audio from ``src_sr`` to ``dst_sr`` with anti-aliased polyphase filtering."""
    s0 = _validate_sr(src_sr)
    s1 = _validate_sr(dst_sr)
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0 or abs(s0 - s1) < 1e-6:
        return _restore_shape(arr, was_1d)
    frac = fractions.Fraction(s1 / s0).limit_denominator(256)
    out = signal.resample_poly(arr, frac.numerator, frac.denominator, axis=0)
    return _restore_shape(out, was_1d)


def apply_varispeed(audio: np.ndarray, sr: float, speed_ratio: float) -> np.ndarray:
    """Change playback speed (and pitch) by ``speed_ratio`` via 4x oversampled interpolation."""
    _validate_sr(sr)
    ratio = float(speed_ratio)
    if not math.isfinite(ratio) or ratio <= 0.0:
        raise ValueError(f"speed_ratio must be finite and positive, got {speed_ratio!r}")
    arr, was_1d = _as_audio_2d(audio)
    n, ch = arr.shape
    if n < 2 or abs(ratio - 1.0) < 1e-9:
        return _restore_shape(arr, was_1d)

    out_len = max(1, int(round(n / ratio)))
    # Oversample 4x before linear interpolation to suppress imaging/aliasing cleanly.
    os_factor = 4
    arr_os = signal.resample_poly(arr, os_factor, 1, axis=0)
    positions = np.arange(out_len, dtype=np.float64) * (ratio * os_factor)
    max_idx = float(arr_os.shape[0] - 1)
    positions = np.clip(positions, 0.0, max_idx)
    idx0 = np.floor(positions).astype(np.int64)
    idx1 = np.minimum(idx0 + 1, arr_os.shape[0] - 1)
    frac = (positions - idx0)[:, np.newaxis]
    out = (1.0 - frac) * arr_os[idx0] + frac * arr_os[idx1]
    return _restore_shape(out, was_1d)


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Generate deterministic Voss/spectral-shaped pink noise normalized to unit RMS."""
    if n <= 0:
        return np.zeros(0, dtype=np.float64)
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0)
    scale = np.ones_like(freqs)
    nz = freqs > 0.0
    scale[nz] = 1.0 / np.sqrt(freqs[nz])
    scale[0] = 0.0
    pink = np.fft.irfft(spec * scale, n=n)
    rms = float(np.sqrt(np.mean(pink ** 2)))
    return pink / rms if rms > _EPS else pink


def _brown_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Generate leaky-integrated brown noise normalized to unit RMS."""
    if n <= 0:
        return np.zeros(0, dtype=np.float64)
    white = rng.standard_normal(n)
    b = np.array([1.0], dtype=np.float64)
    a = np.array([1.0, -0.996], dtype=np.float64)
    br = signal.lfilter(b, a, white)
    br -= np.mean(br)
    rms = float(np.sqrt(np.mean(br ** 2)))
    return br / rms if rms > _EPS else br


def _fade_edges(audio: np.ndarray, sr: float, fade_in_ms: float = 0.0, fade_out_ms: float = 0.0) -> np.ndarray:
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return _restore_shape(arr, was_1d)
    out = arr.copy()
    fi = min(n, max(0, int(round(max(0.0, fade_in_ms) * 1e-3 * sr))))
    fo = min(n, max(0, int(round(max(0.0, fade_out_ms) * 1e-3 * sr))))
    if fi > 1:
        w = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi, dtype=np.float64)))
        out[:fi] *= w[:, np.newaxis]
    if fo > 1:
        w = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo, dtype=np.float64)))
        out[n - fo:] *= w[:, np.newaxis]
    return _restore_shape(out, was_1d)


def _schroeder_comb_lfilter(sig: np.ndarray, delay: int, fb: float, damp: float) -> np.ndarray:
    """Vectorized damped Freeverb comb filter via single ``scipy.signal.lfilter`` call.

    Exact transfer function for ``y[n] = x[n] + fb * lp[n - D]`` where
    ``lp[n] = (1 - damp) * y[n] + damp * lp[n - 1]``:
    ``H(z) = (1 - damp * z^-1) / (1 - damp * z^-1 - fb * (1 - damp) * z^-D)``.
    """
    d = max(2, int(delay))
    b = np.array([1.0, -damp], dtype=np.float64)
    a = np.zeros(d + 1, dtype=np.float64)
    a[0] = 1.0
    a[1] = -damp
    a[d] = -fb * (1.0 - damp)
    return signal.lfilter(b, a, sig)


def _schroeder_allpass_lfilter(sig: np.ndarray, delay: int, g: float = 0.5) -> np.ndarray:
    """Vectorized Schroeder all-pass filter via ``scipy.signal.lfilter``."""
    d = max(2, int(delay))
    b = np.zeros(d + 1, dtype=np.float64)
    b[0] = -g
    b[d] = 1.0
    a = np.zeros(d + 1, dtype=np.float64)
    a[0] = 1.0
    a[d] = -g
    return signal.lfilter(b, a, sig)


def schroeder_reverb(
    audio: np.ndarray,
    sr: float,
    *,
    room_size: float = 0.72,
    damping: float = 0.45,
    wet: float = 0.35,
    predelay_ms: float = 12.0,
    decay_tail_s: float = 0.0,
) -> np.ndarray:
    """Fast vectorized Schroeder/Freeverb stereo reverb (zero Python sample loops)."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d)
    wet_f = float(np.clip(wet, 0.0, 1.0))
    if wet_f <= 0.0:
        return _restore_shape(arr, was_1d)
    tail_n = max(0, int(round(max(0.0, decay_tail_s) * sr_f)))
    work = np.pad(arr, ((0, tail_n), (0, 0))) if tail_n > 0 else arr
    if work.shape[1] == 1 and not was_1d:
        work = np.repeat(work, 2, axis=1)
    n, ch = work.shape
    scale = sr_f / 44100.0
    fb = float(np.clip(0.28 + 0.68 * float(np.clip(room_size, 0.0, 1.0)), 0.1, 0.96))
    damp = float(np.clip(damping, 0.05, 0.92))
    pd_n = max(0, int(round(max(0.0, predelay_ms) * 1e-3 * sr_f)))

    # Ensure stereo width when stereo output is requested.
    wet_out = np.zeros_like(work)
    mono_in = np.mean(work, axis=1)
    if pd_n > 0 and pd_n < n:
        excited = np.concatenate((np.zeros(pd_n, dtype=np.float64), mono_in[: n - pd_n]))
    elif pd_n >= n:
        excited = np.zeros(n, dtype=np.float64)
    else:
        excited = mono_in

    for c in range(ch):
        offset = int(round(_STEREO_SPREAD_44K * scale)) if (c % 2 == 1) else 0
        acc = np.zeros(n, dtype=np.float64)
        for base_d in _COMB_DELAYS_44K:
            acc += _schroeder_comb_lfilter(excited, max(4, int(round(base_d * scale)) + offset), fb, damp)
        acc /= float(len(_COMB_DELAYS_44K))
        for base_ap in _ALLPASS_DELAYS_44K:
            acc = _schroeder_allpass_lfilter(acc, max(4, int(round(base_ap * scale)) + offset), 0.5)
        wet_out[:, c] = acc * 0.65

    out = (1.0 - wet_f) * work + wet_f * wet_out
    return _restore_shape(out, was_1d)


# ---------------------------------------------------------------------------
# ITU-R BS.1770-4 loudness metering & 4x oversampled true-peak limiter
# ---------------------------------------------------------------------------

def _k_weighting_sos(sr: float) -> np.ndarray:
    """Exact ITU-R BS.1770-4 two-stage K-weighting SOS matrix."""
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


def measure_true_peak_lin(audio: np.ndarray, oversample: int = 4) -> float:
    """Return 4x oversampled linear true peak magnitude."""
    arr, _ = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return 0.0
    sp = float(np.max(np.abs(arr)))
    os_f = max(1, int(oversample))
    if os_f == 1 or arr.shape[0] < 2:
        return sp
    os_sig = signal.resample_poly(arr, os_f, 1, axis=0)
    return max(sp, float(np.max(np.abs(os_sig))))


def measure_loudness(audio: np.ndarray, sr: float, *, oversample: int = 4) -> dict[str, Any]:
    """Measure ITU-R BS.1770-4 integrated LUFS, LRA, RMS dBFS, sample peak, and true peak dBTP."""
    sr_f = _validate_sr(sr)
    if sr_f <= 2.0 * _BS1770_SHELF_F0:
        raise ValueError(f"sample rate must exceed {2.0 * _BS1770_SHELF_F0:.0f} Hz for BS.1770-4, got {sr_f}")
    arr, _ = _as_audio_2d(audio)
    n, n_ch = arr.shape
    if n == 0:
        return {
            "integrated_lufs": -180.0,
            "momentary_max_lufs": -180.0,
            "short_term_max_lufs": -180.0,
            "lra_lu": 0.0,
            "true_peak_dbtp": -180.0,
            "sample_peak_dbfs": -180.0,
            "rms_dbfs": -180.0,
            "crest_factor_db": 0.0,
            "is_silent": True,
        }

    sp = float(np.max(np.abs(arr)))
    tp = measure_true_peak_lin(arr, max(1, int(oversample)))
    rms = float(np.sqrt(np.mean(arr ** 2)))
    sample_peak_dbfs = _lin_to_db(sp, floor_db=-180.0)
    true_peak_dbtp = _lin_to_db(tp, floor_db=-180.0)
    rms_dbfs = _lin_to_db(rms, floor_db=-180.0)
    crest_db = max(0.0, sample_peak_dbfs - rms_dbfs) if rms > _EPS else 0.0

    k_sos = _k_weighting_sos(sr_f)
    k_sig = signal.sosfilt(k_sos, arr, axis=0)
    weights = _bs1770_channel_weights(n_ch)
    weighted_sq = np.sum((k_sig ** 2) * weights[np.newaxis, :], axis=1)

    m_block = max(1, int(round(_BS1770_BLOCK_S * sr_f)))
    s_block = max(1, int(round(_BS1770_SHORT_TERM_S * sr_f)))
    hop = max(1, int(round(_BS1770_HOP_S * sr_f)))

    m_energy = (
        np.array([float(np.mean(weighted_sq))], dtype=np.float64)
        if n < m_block
        else _sliding_block_energy(weighted_sq, m_block, hop)
    )
    m_lufs = np.where(
        m_energy > 0.0,
        -0.691 + 10.0 * np.log10(np.maximum(m_energy, 1e-30)),
        -180.0,
    )

    abs_mask = m_lufs > _BS1770_ABS_GATE_LUFS
    if np.any(abs_mask):
        z_abs = float(np.mean(m_energy[abs_mask]))
        rel_gate = -0.691 + 10.0 * math.log10(max(z_abs, 1e-30)) + _BS1770_REL_GATE_LU
        rel_mask = abs_mask & (m_lufs > rel_gate)
        if np.any(rel_mask):
            integrated_lufs = -0.691 + 10.0 * math.log10(max(float(np.mean(m_energy[rel_mask])), 1e-30))
        else:
            integrated_lufs = -180.0
    else:
        integrated_lufs = -180.0

    if n >= s_block:
        st_energy = _sliding_block_energy(weighted_sq, s_block, hop)
        st_lufs = np.where(
            st_energy > 0.0,
            -0.691 + 10.0 * np.log10(np.maximum(st_energy, 1e-30)),
            -180.0,
        )
        st_max = float(np.max(st_lufs))
        st_abs = st_lufs > _BS1770_ABS_GATE_LUFS
        if np.any(st_abs):
            st_z = float(np.mean(st_energy[st_abs]))
            st_rel_gate = -0.691 + 10.0 * math.log10(max(st_z, 1e-30)) - 20.0
            gated_st = st_lufs[st_abs & (st_lufs > st_rel_gate)]
            lra_lu = float(np.percentile(gated_st, 95) - np.percentile(gated_st, 10)) if gated_st.size >= 2 else 0.0
        else:
            lra_lu = 0.0
    else:
        st_max = float(np.max(m_lufs)) if m_lufs.size else -180.0
        lra_lu = 0.0

    return {
        "integrated_lufs": float(integrated_lufs),
        "momentary_max_lufs": float(np.max(m_lufs)) if m_lufs.size else -180.0,
        "short_term_max_lufs": float(st_max),
        "lra_lu": float(lra_lu),
        "true_peak_dbtp": float(true_peak_dbtp),
        "sample_peak_dbfs": float(sample_peak_dbfs),
        "rms_dbfs": float(rms_dbfs),
        "crest_factor_db": float(crest_db),
        "is_silent": bool(sp < 1e-8),
    }


def _per_sample_true_peak(arr_2d: np.ndarray, oversample: int) -> np.ndarray:
    n = arr_2d.shape[0]
    sample_abs = np.max(np.abs(arr_2d), axis=1)
    if oversample <= 1 or n < 2:
        return sample_abs
    os_sig = signal.resample_poly(arr_2d, oversample, 1, axis=0)
    target_len = n * oversample
    if os_sig.shape[0] < target_len:
        os_sig = np.pad(os_sig, ((0, target_len - os_sig.shape[0]), (0, 0)))
    else:
        os_sig = os_sig[:target_len]
    os_abs = np.max(np.abs(os_sig), axis=1).reshape(n, oversample)
    return np.maximum(sample_abs, np.max(os_abs, axis=1))


def true_peak_limit(
    audio: np.ndarray,
    sr: float,
    ceiling_dbtp: float = -1.0,
    *,
    oversample: int = 4,
    lookahead_ms: float = 5.0,
    release_ms: float = 80.0,
    cyclic: bool = False,
) -> np.ndarray:
    """Lookahead 4x-oversampled brickwall true-peak limiter guaranteeing ``<= ceiling_dbtp``."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return _restore_shape(arr, was_1d)
    ceil_db = float(ceiling_dbtp)
    ceil_lin = _db_to_lin(ceil_db)
    check_os = max(4, int(oversample))

    if measure_true_peak_lin(arr, check_os) <= ceil_lin:
        return _restore_shape(arr, was_1d)

    # Optionally wrap-pad so seamless loops never get edge-click gain jumps.
    pad_n = min(n, max(16, int(round(0.05 * sr_f)))) if cyclic and n > 32 else 0
    out = np.concatenate((arr[-pad_n:], arr, arr[:pad_n]), axis=0) if pad_n > 0 else arr.copy()
    work_ceil = _db_to_lin(ceil_db - 0.12)
    rel_s = max(0.001, float(release_ms) * 1e-3)
    rel_c = math.exp(-1.0 / max(1.0, rel_s * sr_f))
    one_m_rel = 1.0 - rel_c
    la_n = max(1, int(round(max(0.0, float(lookahead_ms)) * 1e-3 * sr_f)))

    for _ in range(4):
        tp = _per_sample_true_peak(out, check_os)
        g_req = np.minimum(1.0, work_ceil / np.maximum(tp, _EPS))
        if float(np.min(g_req)) >= 1.0 - 1e-12:
            break
        # Fast release-smoothed gain follower.
        g_rel = [1.0] * out.shape[0]
        state = 1.0
        for i, tg in enumerate(g_req.tolist()):
            if tg < state:
                state = tg
            else:
                state = rel_c * state + one_m_rel * tg
                if state > tg:
                    state = tg
            g_rel[i] = state
        g_arr = np.asarray(g_rel, dtype=np.float64)
        if la_n > 1 and out.shape[0] >= 2:
            padded = np.pad(g_arr, (0, la_n - 1), constant_values=1.0)
            win_min = ndimage.minimum_filter1d(padded, size=la_n, origin=-(la_n // 2))[: out.shape[0]]
            win_min = np.minimum(win_min, g_arr)
            left_pad = np.pad(win_min, (la_n - 1, 0), mode="edge")
            csum = np.concatenate(([0.0], np.cumsum(left_pad)))
            g_smooth = (csum[la_n:] - csum[:-la_n]) / float(la_n)
            g_arr = np.minimum(g_smooth, g_arr)
        out = out * g_arr[:, np.newaxis]
        tp_check = measure_true_peak_lin(out[pad_n : pad_n + n] if pad_n > 0 else out, check_os)
        if tp_check <= ceil_lin:
            break

    if pad_n > 0:
        out = out[pad_n : pad_n + n]
    final_tp = measure_true_peak_lin(out, check_os)
    if final_tp > _db_to_lin(ceil_db - 0.02):
        out = out * (_db_to_lin(ceil_db - 0.05) / max(final_tp, _EPS))
    return _restore_shape(out, was_1d)


def normalize_loudness_and_limit(
    audio: np.ndarray,
    sr: float,
    target_lufs: float = -14.0,
    ceiling_dbtp: float = -1.0,
    *,
    max_gain_db: float = 36.0,
    oversample: int = 4,
    cyclic: bool = False,
) -> np.ndarray:
    """Normalize BS.1770-4 integrated LUFS toward ``target_lufs`` and brickwall limit to ``ceiling_dbtp``."""
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d)
    info = measure_loudness(arr, sr, oversample=oversample)
    if info["is_silent"] or info["integrated_lufs"] <= -120.0:
        return _restore_shape(arr, was_1d)
    gain_db = float(np.clip(float(target_lufs) - info["integrated_lufs"], -36.0, float(max_gain_db)))
    out = arr * _db_to_lin(gain_db)
    out = true_peak_limit(out, sr, ceiling_dbtp=ceiling_dbtp, oversample=oversample, cyclic=cyclic)
    return _restore_shape(out, was_1d)


def _enforce_pcm_safe_ceiling(
    audio: np.ndarray,
    sr: float,
    ceiling_dbtp: float,
    bit_depth: int = 24,
) -> np.ndarray:
    """Guarantee that quantized PCM output stays strictly ``<= ceiling_dbtp``."""
    arr, was_1d = _as_audio_2d(audio)
    out = true_peak_limit(arr, sr, ceiling_dbtp=ceiling_dbtp - 0.05, oversample=4)
    q = quantize_pcm(out, bit_depth=bit_depth)
    tp = measure_true_peak_lin(q, oversample=4)
    ceil_lin = _db_to_lin(ceiling_dbtp - 0.02)
    if tp > ceil_lin:
        out = out * (ceil_lin / max(tp, _EPS))
    return _restore_shape(out, was_1d)


# ---------------------------------------------------------------------------
# Mode 1: meme_fx (ear-safe deep-fry, varispeed, voices, stutter, stingers)
# ---------------------------------------------------------------------------

def deep_fry_bass_boost(
    audio: np.ndarray,
    sr: float,
    *,
    drive_db: float = 16.0,
    bass_boost_db: float = 10.0,
    bass_freq_hz: float = 90.0,
    missing_fundamental_mix: float = 0.45,
    presence_db: float = 4.5,
    crush_bits: int | None = None,
    target_lufs: float = -14.0,
    ceiling_dbtp: float = -1.0,
) -> np.ndarray:
    """Ear-safe deep-fry / bass-boost with missing-fundamental harmonics and 4x oversampled soft-clip."""
    sr_f = _validate_sr(sr)
    safe_ceil = min(float(ceiling_dbtp), -1.0)
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d)

    # 1. Remove sub-audible DC rumble that wastes headroom.
    x = _apply_sos(arr, _butter_sos("highpass", sr_f, 25.0, order=2))

    # 2. Missing-fundamental harmonic generator (creates 2nd/3rd harmonics of sub-bass).
    mf_mix = float(np.clip(missing_fundamental_mix, 0.0, 1.5))
    if mf_mix > 0.0:
        sub = _apply_sos(x, _butter_sos("lowpass", sr_f, 125.0, order=2))
        sub_norm = sub / max(float(np.max(np.abs(sub))), 1e-4)
        harm = np.tanh(2.4 * sub_norm) + 0.35 * (sub_norm ** 2 - np.mean(sub_norm ** 2, axis=0, keepdims=True))
        harm = _apply_sos(harm, _butter_sos("bandpass", sr_f, (115.0, min(420.0, 0.45 * sr_f)), order=2))
        rms_sub = float(np.sqrt(np.mean(sub ** 2)))
        rms_harm = float(np.sqrt(np.mean(harm ** 2)))
        if rms_harm > _EPS and rms_sub > _EPS:
            harm *= (rms_sub / rms_harm) * mf_mix
        x = x + harm

    # 3. Bass low-shelf + optional upper-mid bite for classic deep-fried crunch.
    sos_eq = np.vstack([
        _biquad_sos("lowshelf", sr_f, float(bass_freq_hz), q=0.707, gain_db=float(bass_boost_db)),
        _biquad_sos("peaking", sr_f, 2400.0, q=1.1, gain_db=float(presence_db)),
    ])
    x = _apply_sos(x, sos_eq)

    # 4. 4x oversampled asymmetric soft-clip saturation (prevents harsh Nyquist aliasing).
    os_factor = 4
    drive_lin = _db_to_lin(float(np.clip(drive_db, 0.0, 48.0)))
    x_os = signal.resample_poly(x, os_factor, 1, axis=0)
    # Normalize peak softly before wave-shaping so quiet files actually saturate.
    in_rms = float(np.sqrt(np.mean(x_os ** 2)))
    pre = (x_os / max(in_rms * 3.0, 1e-4)) * drive_lin if in_rms > _EPS else x_os
    bias = 0.08
    sat_os = (np.tanh(pre + bias) - math.tanh(bias)) / max(1.0 - abs(math.tanh(bias)) * 0.5, 0.5)
    if crush_bits is not None:
        bits = int(np.clip(crush_bits, 3, 16))
        levels = float(2 ** (bits - 1))
        sat_os = np.round(sat_os * levels) / levels
    sat = signal.resample_poly(sat_os, 1, os_factor, axis=0)[: arr.shape[0]]
    if sat.shape[0] < arr.shape[0]:
        sat = np.pad(sat, ((0, arr.shape[0] - sat.shape[0]), (0, 0)))

    # 5. Gentle DC block + BS.1770 K-weighted loudness norm + strict true-peak limiter.
    sat = _apply_sos(sat, _butter_sos("highpass", sr_f, 24.0, order=1))
    out = normalize_loudness_and_limit(sat, sr_f, target_lufs=float(target_lufs), ceiling_dbtp=safe_ceil)
    return _restore_shape(out, was_1d)


def _phase_vocoder_stretch(mono: np.ndarray, stretch_ratio: float, n_fft: int = 1024, hop_a: int = 256) -> np.ndarray:
    """Time-stretch a mono signal by ``stretch_ratio`` via phase vocoder (no pitch change)."""
    n = mono.shape[0]
    if n < n_fft:
        return np.interp(np.linspace(0, max(0, n - 1), max(1, int(round(n * stretch_ratio)))), np.arange(n), mono)
    hop_s = max(1, int(round(hop_a * stretch_ratio)))
    win = np.hanning(n_fft)
    pad = np.pad(mono, (n_fft // 2, n_fft // 2))
    n_frames = max(1, 1 + (pad.shape[0] - n_fft) // hop_a)
    omega = 2.0 * math.pi * np.arange(n_fft // 2 + 1) * hop_a / float(n_fft)

    out_len = (n_frames - 1) * hop_s + n_fft
    out = np.zeros(out_len, dtype=np.float64)
    norm = np.zeros(out_len, dtype=np.float64)
    phase_acc = np.zeros(n_fft // 2 + 1, dtype=np.float64)
    prev_phase = np.zeros(n_fft // 2 + 1, dtype=np.float64)

    for k in range(n_frames):
        s_a = k * hop_a
        frame = pad[s_a : s_a + n_fft] * win
        spec = np.fft.rfft(frame)
        mag = np.abs(spec)
        ph = np.angle(spec)
        if k == 0:
            phase_acc = ph.copy()
        else:
            dph = ph - prev_phase - omega
            dph -= 2.0 * math.pi * np.round(dph / (2.0 * math.pi))
            true_freq = omega + dph
            phase_acc += true_freq * (hop_s / float(hop_a))
        prev_phase = ph
        syn = np.fft.irfft(mag * np.exp(1j * phase_acc), n=n_fft) * win
        s_out = k * hop_s
        out[s_out : s_out + n_fft] += syn
        norm[s_out : s_out + n_fft] += win ** 2

    nz = norm > 1e-8
    out[nz] /= norm[nz]
    start = n_fft // 2
    target_n = max(1, int(round(n * stretch_ratio)))
    trimmed = out[start : start + target_n]
    if trimmed.shape[0] < target_n:
        trimmed = np.pad(trimmed, (0, target_n - trimmed.shape[0]))
    return trimmed


def _cepstral_formant_warp(mono: np.ndarray, sr: float, formant_ratio: float, n_fft: int = 1024, hop: int = 256) -> np.ndarray:
    """Warp the vocal spectral envelope by ``formant_ratio`` while preserving fine pitch."""
    if abs(formant_ratio - 1.0) < 1e-3 or mono.shape[0] < n_fft:
        return mono.copy()
    n = mono.shape[0]
    win = np.hanning(n_fft)
    pad = np.pad(mono, (n_fft // 2, n_fft // 2))
    n_frames = max(1, 1 + (pad.shape[0] - n_fft) // hop)
    out = np.zeros(pad.shape[0], dtype=np.float64)
    norm = np.zeros(pad.shape[0], dtype=np.float64)
    lifter_bins = max(8, min(n_fft // 4, int(round(sr / 550.0))))
    lifter = np.zeros(n_fft, dtype=np.float64)
    lifter[:lifter_bins] = 1.0
    lifter[-lifter_bins + 1 :] = 1.0
    bins = np.arange(n_fft // 2 + 1, dtype=np.float64)
    src_bins = np.clip(bins / float(formant_ratio), 0.0, float(n_fft // 2))

    for k in range(n_frames):
        s = k * hop
        frame = pad[s : s + n_fft] * win
        spec = np.fft.rfft(frame)
        mag = np.abs(spec)
        log_mag = np.log(np.maximum(mag, 1e-6))
        ceps = np.fft.irfft(log_mag, n=n_fft)
        env_log = np.fft.rfft(ceps * lifter, n=n_fft).real
        env_warped = np.interp(src_bins, bins, env_log)
        gain = np.exp(np.clip(env_warped - env_log, -2.1, 2.1))
        syn = np.fft.irfft(spec * gain, n=n_fft) * win
        out[s : s + n_fft] += syn
        norm[s : s + n_fft] += win ** 2

    nz = norm > 1e-8
    out[nz] /= norm[nz]
    return out[n_fft // 2 : n_fft // 2 + n]


def _pitch_formant_shift(audio: np.ndarray, sr: float, pitch_st: float, formant_st: float) -> np.ndarray:
    arr, was_1d = _as_audio_2d(audio)
    n, ch = arr.shape
    pitch_ratio = 2.0 ** (float(pitch_st) / 12.0)
    formant_ratio = 2.0 ** (float(formant_st) / 12.0)
    n_fft = 1024 if sr <= 32000 else 2048
    hop = n_fft // 4
    out = np.zeros_like(arr)
    for c in range(ch):
        x = arr[:, c]
        if abs(pitch_ratio - 1.0) > 1e-3:
            stretched = _phase_vocoder_stretch(x, pitch_ratio, n_fft=n_fft, hop_a=hop)
            shifted = apply_varispeed(stretched, sr, pitch_ratio)
            if shifted.shape[0] < n:
                shifted = np.pad(shifted, (0, n - shifted.shape[0]))
            else:
                shifted = shifted[:n]
        else:
            shifted = x.copy()
        rel_formant = formant_ratio / pitch_ratio
        if abs(rel_formant - 1.0) > 1e-3:
            shifted = _cepstral_formant_warp(shifted, sr, rel_formant, n_fft=n_fft, hop=hop)
        out[:, c] = shifted
    return _restore_shape(out, was_1d)


def apply_voice_preset(
    audio: np.ndarray,
    sr: float,
    preset: str,
    *,
    pitch_semitones: float | None = None,
    formant_semitones: float | None = None,
    carrier_hz: float = 115.0,
    vocoder_bands: int = 16,
) -> tuple[np.ndarray, float]:
    """Apply formant-shifted character voice preset (``chipmunk``, ``demon``, ``robot``)."""
    sr_f = _validate_sr(sr)
    name = preset.lower().strip()
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d), 0.0

    if name == "chipmunk":
        pst = 7.0 if pitch_semitones is None else float(pitch_semitones)
        fst = 5.0 if formant_semitones is None else float(formant_semitones)
        out = _pitch_formant_shift(arr, sr_f, pst, fst)
        out = _apply_sos(out, _biquad_sos("highshelf", sr_f, 3800.0, q=0.707, gain_db=2.5))
        return _restore_shape(out, was_1d), pst

    if name == "demon":
        pst = -6.0 if pitch_semitones is None else float(pitch_semitones)
        fst = -5.0 if formant_semitones is None else float(formant_semitones)
        main = _pitch_formant_shift(arr, sr_f, pst, fst)
        sub = _pitch_formant_shift(arr, sr_f, pst - 6.0, fst - 2.0)
        blended = main + 0.35 * sub
        blended = np.tanh(blended * 1.45) / math.tanh(1.45)
        blended = _apply_sos(blended, _biquad_sos("lowshelf", sr_f, 160.0, q=0.707, gain_db=4.0))
        blended = schroeder_reverb(blended, sr_f, room_size=0.68, damping=0.55, wet=0.22, predelay_ms=14.0)
        return _restore_shape(blended, was_1d), pst

    if name == "robot":
        n, ch = arr.shape
        t = np.arange(n, dtype=np.float64) / sr_f
        fc = max(30.0, float(carrier_hz))
        # Rich metallic buzz carrier (fundamental + odd/even harmonics).
        carrier = (
            0.55 * np.sin(2.0 * math.pi * fc * t)
            + 0.30 * signal.sawtooth(2.0 * math.pi * fc * t)
            + 0.15 * np.sin(2.0 * math.pi * 2.0 * fc * t)
        )
        # Channel-bank vocoder for intelligible robotic voice.
        n_bands = max(6, int(vocoder_bands))
        edges = np.geomspace(140.0, min(6500.0, 0.45 * sr_f), n_bands + 1)
        env_lp = _butter_sos("lowpass", sr_f, 38.0, order=2)
        voc_out = np.zeros_like(arr)
        for bi in range(n_bands):
            bp = _butter_sos("bandpass", sr_f, (float(edges[bi]), float(edges[bi + 1])), order=2)
            car_b = signal.sosfilt(bp, carrier)
            for c in range(ch):
                mod_b = signal.sosfilt(bp, arr[:, c])
                env = signal.sosfilt(env_lp, np.abs(mod_b))
                voc_out[:, c] += car_b * env * 3.8
        # Blend with subtle ring-modulation + crisp 6 ms metallic comb resonance.
        ring_mod = arr * np.sin(2.0 * math.pi * (fc * 0.5) * t)[:, np.newaxis]
        mixed = 0.72 * voc_out + 0.28 * ring_mod
        comb_d = max(4, int(round(0.006 * sr_f)))
        comb = np.zeros_like(mixed)
        for c in range(ch):
            comb[:, c] = _schroeder_allpass_lfilter(mixed[:, c], comb_d, 0.45)
        out = 0.65 * mixed + 0.35 * comb
        in_rms = float(np.sqrt(np.mean(arr ** 2)))
        out_rms = float(np.sqrt(np.mean(out ** 2)))
        if out_rms > _EPS and in_rms > _EPS:
            out *= in_rms / out_rms
        pst = 0.0 if pitch_semitones is None else float(pitch_semitones)
        return _restore_shape(out, was_1d), pst

    raise ValueError(f"unsupported voice preset {preset!r}; expected one of {VOICE_PRESETS}")


def apply_ytp_stutter(
    audio: np.ndarray,
    sr: float,
    *,
    bpm: float = 120.0,
    division_beats: float = 0.25,
    repeats: int = 4,
    start_s: float = 0.0,
    reverse_alternate: bool = False,
    pitch_ramp_semitones: float = 0.0,
    hard_cut_gaps: Sequence[Mapping[str, Any]] | None = None,
    micro_fade_ms: float = 2.0,
) -> np.ndarray:
    """Apply beat-locked slice repeat stutter and comedic hard-cut silence drops."""
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return _restore_shape(arr, was_1d)

    out = arr.copy()
    rep = max(1, int(repeats))
    if rep > 1:
        bpm_f = max(20.0, float(bpm))
        slice_n = max(64, int(round((60.0 / bpm_f) * max(0.03125, float(division_beats)) * sr_f)))
        s0 = int(np.clip(round(float(start_s) * sr_f), 0, max(0, n - 1)))
        s1 = min(n, s0 + slice_n)
        chunk = arr[s0:s1]
        if chunk.shape[0] > 0:
            pieces: list[np.ndarray] = []
            for idx in range(rep):
                seg = chunk[::-1].copy() if (reverse_alternate and idx % 2 == 1) else chunk.copy()
                if abs(float(pitch_ramp_semitones)) > 1e-4 and idx > 0:
                    ratio = 2.0 ** ((float(pitch_ramp_semitones) * idx) / 12.0)
                    seg = apply_varispeed(seg, sr_f, ratio)
                    if seg.shape[0] < chunk.shape[0]:
                        seg = np.pad(seg, ((0, chunk.shape[0] - seg.shape[0]), (0, 0)))
                    else:
                        seg = seg[: chunk.shape[0]]
                if micro_fade_ms > 0.0:
                    seg = _fade_edges(seg, sr_f, micro_fade_ms, micro_fade_ms)
                pieces.append(seg)
            stutter_block = np.concatenate(pieces, axis=0)
            out = np.concatenate((arr[:s0], stutter_block, arr[s1:]), axis=0)

    if hard_cut_gaps:
        mf_n = max(0, int(round(max(0.0, micro_fade_ms) * 1e-3 * sr_f)))
        for gap in hard_cut_gaps:
            gs = int(np.clip(round(float(gap.get("start_s", 0.0)) * sr_f), 0, out.shape[0]))
            ge = int(np.clip(round((float(gap.get("start_s", 0.0)) + float(gap.get("duration_s", 0.15))) * sr_f), gs, out.shape[0]))
            if ge <= gs:
                continue
            out[gs:ge] = 0.0
            if mf_n > 1:
                if gs >= mf_n:
                    w = np.linspace(1.0, 0.0, mf_n, dtype=np.float64)[:, np.newaxis]
                    out[gs - mf_n : gs] *= w
                if ge + mf_n <= out.shape[0]:
                    w = np.linspace(0.0, 1.0, mf_n, dtype=np.float64)[:, np.newaxis]
                    out[ge : ge + mf_n] *= w

    return _restore_shape(out, was_1d)


def synthesize_meme_stinger(
    name: str,
    sr: float = 48000.0,
    *,
    duration_s: float | None = None,
    seed: int = 0,
    pitch_hz: float | None = None,
) -> np.ndarray:
    """Synthesize a deterministic stereo meme stinger waveform."""
    sr_f = _validate_sr(sr)
    rng = np.random.default_rng(int(seed))
    key = name.lower().strip()

    if key == "vine_boom":
        dur = 1.6 if duration_s is None else max(0.2, float(duration_s))
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        f0 = 96.0 if pitch_hz is None else float(pitch_hz)
        f_inst = 32.0 + (f0 - 32.0) * np.exp(-t * 4.5)
        phase = 2.0 * math.pi * np.cumsum(f_inst) / sr_f
        sub = np.sin(phase) * np.exp(-t * 2.4)
        click = rng.standard_normal(n) * np.exp(-t * 55.0)
        click = _apply_sos(click, _butter_sos("lowpass", sr_f, 900.0, order=2))
        boom = np.tanh((sub * 2.6 + click * 0.45)) * 0.85
        boom = _apply_sos(boom, _butter_sos("highpass", sr_f, 24.0, order=2))
        stereo = np.column_stack((boom, boom * 0.995))
        stereo = schroeder_reverb(stereo, sr_f, room_size=0.72, damping=0.68, wet=0.28, predelay_ms=10.0)
        return _fade_edges(stereo, sr_f, 1.5, 60.0)

    if key == "record_scratch":
        dur = 0.72 if duration_s is None else max(0.2, float(duration_s))
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        u = t / dur
        # Rapid forward/backward vinyl scrub trajectory.
        pos = (
            0.22 * np.sin(2.0 * math.pi * 5.2 * t)
            + 0.14 * np.sin(2.0 * math.pi * 11.4 * t + 0.5)
            + 0.55 * u * (1.0 - 0.65 * u)
        )
        vel = np.gradient(pos, t)
        inst_f = 320.0 + np.abs(vel) * 420.0
        phase = 2.0 * math.pi * np.cumsum(inst_f) / sr_f
        vinyl_tone = (
            0.45 * np.sin(phase)
            + 0.35 * np.sin(2.0 * phase + 0.3)
            + 0.25 * np.sign(np.sin(phase)) * 0.5
        )
        hiss = _apply_sos(rng.standard_normal(n), _butter_sos("bandpass", sr_f, (900.0, 5200.0), order=2))
        env = np.sin(np.clip(u, 0.0, 1.0) * math.pi) ** 0.45
        env *= 0.45 + 0.55 * np.clip(np.abs(vel) / max(float(np.max(np.abs(vel))), _EPS), 0.0, 1.0)
        sig = (vinyl_tone + 0.22 * hiss) * env
        sig = _apply_sos(sig, _biquad_sos("peaking", sr_f, 1900.0, q=2.0, gain_db=6.0))
        sig = np.tanh(sig * 1.6) * 0.75
        pan_l = 0.55 + 0.35 * np.sin(2.0 * math.pi * 3.0 * t)
        pan_r = 1.1 - pan_l
        return _fade_edges(np.column_stack((sig * pan_l, sig * pan_r)), sr_f, 2.0, 25.0)

    if key == "dramatic_braam":
        dur = 2.8 if duration_s is None else max(0.5, float(duration_s))
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        root = 36.71 if pitch_hz is None else float(pitch_hz)  # D1
        chord = (root, root * 2.0, root * 2.9966, root * 4.0)
        detunes = (-11.0, 0.0, 11.0)
        l_acc = np.zeros(n, dtype=np.float64)
        r_acc = np.zeros(n, dtype=np.float64)
        for freq in chord:
            for d_cents in detunes:
                f = freq * (2.0 ** (d_cents / 1200.0))
                # Gentle menacing pitch sag after impact.
                f_curve = f * (1.0 + 0.025 * np.exp(-t * 10.0) - 0.015 * (t / dur))
                ph = 2.0 * math.pi * np.cumsum(f_curve) / sr_f
                saw = signal.sawtooth(ph)
                if d_cents <= 0.0:
                    l_acc += saw
                if d_cents >= 0.0:
                    r_acc += saw
        brass = np.column_stack((l_acc, r_acc)) / float(len(chord) * 2)
        env = np.minimum(1.0, t / 0.04) * np.exp(-np.maximum(0.0, t - 0.35) * 0.95)
        # Dynamic brass brightness swell using 2-band crossfade filter approximation.
        bright = _apply_sos(brass, _butter_sos("lowpass", sr_f, 2800.0, order=3))
        dark = _apply_sos(brass, _butter_sos("lowpass", sr_f, 420.0, order=3))
        filt_mix = np.clip(np.exp(-((t - 0.18) ** 2) / 0.14) + 0.15, 0.0, 1.0)[:, np.newaxis]
        body = (filt_mix * bright + (1.0 - filt_mix) * dark) * env[:, np.newaxis]
        sub_hit = np.sin(2.0 * math.pi * np.cumsum(80.0 * np.exp(-t * 6.0) + 32.0) / sr_f) * np.exp(-t * 2.2)
        mix = np.tanh((body * 1.9 + sub_hit[:, np.newaxis] * 0.55)) * 0.78
        mix = schroeder_reverb(mix, sr_f, room_size=0.88, damping=0.45, wet=0.38, predelay_ms=22.0)
        return _fade_edges(mix, sr_f, 2.0, 120.0)

    if key == "metal_pipe":
        dur = 2.2 if duration_s is None else max(0.3, float(duration_s))
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        base = 520.0 if pitch_hz is None else float(pitch_hz)
        # Inharmonic hollow-steel pipe modal ratios.
        ratios = (
            1.00, 1.59, 2.136, 2.295, 2.653, 2.917, 3.156, 3.599, 4.083, 4.621,
            5.18, 5.79, 6.42, 7.11, 7.88, 8.71, 9.65, 10.62, 11.74, 13.05,
        )
        l_acc = np.zeros(n, dtype=np.float64)
        r_acc = np.zeros(n, dtype=np.float64)
        nyq = 0.47 * sr_f
        for idx, r in enumerate(ratios):
            f = base * r * (1.0 + float(rng.uniform(-0.004, 0.004)))
            if f >= nyq:
                continue
            decay = 1.65 + 0.35 * idx + 0.00045 * f
            amp = (0.7 ** (idx * 0.38)) * float(rng.uniform(0.65, 1.0))
            ph0 = float(rng.uniform(0.0, 2.0 * math.pi))
            mode = amp * np.sin(2.0 * math.pi * f * t + ph0) * np.exp(-t * decay)
            pan = 0.35 + 0.30 * math.sin(idx * 1.7)
            l_acc += mode * (1.0 - pan * 0.4)
            r_acc += mode * (0.6 + pan * 0.4)
        # Crisp steel clang impact burst.
        clang = _apply_sos(rng.standard_normal(n), _butter_sos("highpass", sr_f, 1800.0, order=2))
        clang *= np.exp(-t * 95.0) * 0.65
        sig = np.column_stack((l_acc + clang, r_acc + clang * 0.9))
        sig /= max(float(np.max(np.abs(sig))), _EPS)
        sig *= 0.85
        sig = schroeder_reverb(sig, sr_f, room_size=0.86, damping=0.35, wet=0.42, predelay_ms=16.0)
        return _fade_edges(sig, sr_f, 0.5, 100.0)

    if key == "airhorn":
        dur = 1.45 if duration_s is None else max(0.3, float(duration_s))
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        base = 466.16 if pitch_hz is None else float(pitch_hz)  # Bb4 classic airhorn
        chord = (base, base * 1.4983, base * 2.0, base * 2.5198)
        # Triple staccato hype blast envelope scaled to duration.
        u = t / dur
        env = np.zeros(n, dtype=np.float64)
        blasts = ((0.0, 0.14), (0.17, 0.31), (0.34, 0.94))
        for b0, b1 in blasts:
            m = (u >= b0) & (u < b1)
            local = (u[m] - b0) / max(b1 - b0, 1e-4)
            atk = np.minimum(1.0, local / 0.06)
            rel = np.minimum(1.0, (1.0 - local) / 0.09)
            env[m] = np.maximum(env[m], atk * rel)
        l_acc = np.zeros(n, dtype=np.float64)
        r_acc = np.zeros(n, dtype=np.float64)
        for freq in chord:
            for d_cents in (-18.0, -5.0, 7.0, 19.0):
                f = freq * (2.0 ** (d_cents / 1200.0))
                saw = signal.sawtooth(2.0 * math.pi * f * t + float(rng.uniform(0.0, 2.0 * math.pi)))
                if d_cents < 0:
                    l_acc += saw
                else:
                    r_acc += saw
        horn = np.column_stack((l_acc, r_acc)) / float(len(chord) * 2)
        horn = _apply_sos(horn, _butter_sos("bandpass", sr_f, (420.0, min(6000.0, 0.45 * sr_f)), order=2))
        horn = _apply_sos(horn, _biquad_sos("peaking", sr_f, 1850.0, q=1.5, gain_db=6.0))
        sig = np.tanh(horn * env[:, np.newaxis] * 2.2) * 0.72
        sig = schroeder_reverb(sig, sr_f, room_size=0.62, damping=0.50, wet=0.20, predelay_ms=12.0)
        return _fade_edges(sig, sr_f, 1.5, 45.0)

    raise ValueError(f"unsupported meme stinger {name!r}; expected one of {MEME_STINGERS}")


def _synth_test_voice(sr: float, duration_s: float = 1.6, f0_hz: float = 165.0, seed: int = 0) -> np.ndarray:
    """Synthesize a deterministic formant-modulated speech-like phrase (mono) for previews/tests."""
    rng = np.random.default_rng(int(seed))
    n = max(64, int(round(duration_s * sr)))
    t = np.arange(n, dtype=np.float64) / sr
    # Syllable envelope + natural pitch intonation contour.
    syll_env = np.clip(0.5 + 0.55 * np.sin(2.0 * math.pi * 3.8 * t - 0.4), 0.0, 1.0) ** 1.3
    syll_env *= np.clip(0.65 + 0.35 * np.sin(2.0 * math.pi * 1.1 * t + float(rng.uniform(0.0, 3.0))), 0.15, 1.0)
    f0 = f0_hz * (1.0 + 0.12 * np.sin(2.0 * math.pi * 1.3 * t) + 0.04 * np.sin(2.0 * math.pi * 4.7 * t))
    ph = 2.0 * math.pi * np.cumsum(f0) / sr
    glottal = signal.sawtooth(ph)
    # Two-formant vocal tract coloring (vowel-ish /a/-/e/-/o/ contour).
    f1 = _apply_sos(glottal, _biquad_sos("bandpass", sr, 620.0, q=4.5))
    f2 = _apply_sos(glottal, _biquad_sos("bandpass", sr, 1550.0, q=5.0))
    f3 = _apply_sos(glottal, _biquad_sos("bandpass", sr, 2600.0, q=6.0))
    breath = _apply_sos(rng.standard_normal(n), _butter_sos("bandpass", sr, (1800.0, 4800.0), order=2)) * 0.06
    sig = (f1 * 1.0 + f2 * 0.65 + f3 * 0.35 + breath) * syll_env
    rms = float(np.sqrt(np.mean(sig ** 2)))
    if rms > _EPS:
        sig *= 0.18 / rms
    return _fade_edges(sig, sr, 15.0, 30.0)


def process_meme_fx(spec: Mapping[str, Any], spec_dir: Path | None = None) -> tuple[np.ndarray, int, dict[str, Any]]:
    """Run ``meme_fx`` pipeline according to ``spec`` and return ``(stereo_audio, sr, meta)``."""
    base_dir = spec_dir or Path.cwd()
    sr = int(round(float(spec.get("sr", 48000))))
    bit_depth = int(spec.get("bit_depth", 24))
    seed = int(spec.get("seed", 0))
    preset = str(spec.get("preset", "")).lower().strip()
    effects_applied: list[str] = []
    speed_ratio = 1.0
    semitones = 0.0
    stinger_name: str | None = None

    # Load input audio or synthesize requested stinger / preview signal.
    if spec.get("audio"):
        audio, in_sr = read_wav(_resolve_input_path(spec["audio"], base_dir))
        if in_sr != sr:
            audio = resample_audio_rate(audio, in_sr, sr)
        audio = _to_stereo(audio)
    elif spec.get("stinger") or preset == "stinger":
        st_cfg = spec.get("stinger", "vine_boom")
        if isinstance(st_cfg, Mapping):
            stinger_name = str(st_cfg.get("name", "vine_boom"))
            st_dur = st_cfg.get("duration_s")
            st_pitch = st_cfg.get("pitch_hz")
            st_seed = int(st_cfg.get("seed", seed))
        else:
            stinger_name = str(st_cfg)
            st_dur = spec.get("duration_s")
            st_pitch = spec.get("pitch_hz")
            st_seed = seed
        audio = synthesize_meme_stinger(
            stinger_name,
            sr,
            duration_s=float(st_dur) if st_dur is not None else None,
            seed=st_seed,
            pitch_hz=float(st_pitch) if st_pitch is not None else None,
        )
        effects_applied.append(f"stinger:{stinger_name}")
    else:
        dur = float(spec.get("duration_s", 1.5))
        audio = _to_stereo(_synth_test_voice(sr, duration_s=dur, f0_hz=170.0, seed=seed))

    # Build ordered operations list from preset + explicit fields.
    if preset in ("deep_fry", "bass_boost"):
        df_cfg = dict(spec.get("deep_fry", {}))
        drive_db = float(df_cfg.get("drive_db", spec.get("drive_db", 22.0 if preset == "deep_fry" else 12.0)))
        bass_boost_db = float(df_cfg.get("bass_boost_db", spec.get("bass_boost_db", 12.0 if preset == "deep_fry" else 10.0)))
        crush_bits = df_cfg.get("crush_bits", spec.get("crush_bits", 8 if preset == "deep_fry" else None))
        target_lufs = float(spec.get("target_lufs", -13.0))
        safe_ceil = min(float(spec.get("ceiling_dbtp", -1.0)), -1.0)
        audio = deep_fry_bass_boost(
            audio,
            sr,
            drive_db=drive_db,
            bass_boost_db=bass_boost_db,
            bass_freq_hz=float(df_cfg.get("bass_freq_hz", 90.0)),
            missing_fundamental_mix=float(df_cfg.get("missing_fundamental_mix", 0.55)),
            presence_db=float(df_cfg.get("presence_db", 6.0 if preset == "deep_fry" else 2.5)),
            crush_bits=int(crush_bits) if crush_bits is not None else None,
            target_lufs=target_lufs,
            ceiling_dbtp=safe_ceil,
        )
        effects_applied.append(preset)
    elif preset == "nightcore":
        speed_ratio = float(spec.get("speed_ratio", 1.25))
        semitones = 12.0 * math.log2(speed_ratio)
        audio = apply_varispeed(audio, sr, speed_ratio)
        audio = _apply_sos(audio, _biquad_sos("highshelf", sr, 6000.0, q=0.707, gain_db=2.0))
        effects_applied.append("nightcore")
    elif preset == "slowed_reverb":
        speed_ratio = float(spec.get("speed_ratio", 0.80))
        semitones = 12.0 * math.log2(speed_ratio)
        audio = apply_varispeed(audio, sr, speed_ratio)
        rv = spec.get("reverb", {}) if isinstance(spec.get("reverb"), Mapping) else {}
        audio = schroeder_reverb(
            audio,
            sr,
            room_size=float(rv.get("room_size", 0.84)),
            damping=float(rv.get("damping", 0.42)),
            wet=float(rv.get("wet", 0.42)),
            predelay_ms=float(rv.get("predelay_ms", 18.0)),
            decay_tail_s=float(rv.get("decay_tail_s", 1.0)),
        )
        effects_applied.append("slowed_reverb")
    elif preset in VOICE_PRESETS:
        v_cfg = spec.get("voice", {}) if isinstance(spec.get("voice"), Mapping) else {}
        audio, v_st = apply_voice_preset(
            audio,
            sr,
            preset,
            pitch_semitones=v_cfg.get("pitch_semitones", spec.get("pitch_semitones")),
            formant_semitones=v_cfg.get("formant_semitones", spec.get("formant_semitones")),
            carrier_hz=float(v_cfg.get("carrier_hz", spec.get("carrier_hz", 115.0))),
            vocoder_bands=int(v_cfg.get("vocoder_bands", 16)),
        )
        semitones += v_st
        effects_applied.append(f"voice:{preset}")
    elif preset in ("stutter", "ytp"):
        st = spec.get("stutter", {}) if isinstance(spec.get("stutter"), Mapping) else {}
        audio = apply_ytp_stutter(
            audio,
            sr,
            bpm=float(st.get("bpm", spec.get("bpm", 120.0))),
            division_beats=float(st.get("division_beats", spec.get("division_beats", 0.25))),
            repeats=int(st.get("repeats", spec.get("repeats", 4))),
            start_s=float(st.get("start_s", spec.get("start_s", 0.0))),
            reverse_alternate=bool(st.get("reverse_alternate", preset == "ytp")),
            pitch_ramp_semitones=float(st.get("pitch_ramp_semitones", 1.0 if preset == "ytp" else 0.0)),
            hard_cut_gaps=spec.get("hard_cut_gaps"),
            micro_fade_ms=float(st.get("micro_fade_ms", 2.0)),
        )
        effects_applied.append(preset)

    # Allow composable extra stages regardless of preset.
    if spec.get("varispeed") is not None and preset not in ("nightcore", "slowed_reverb"):
        r = float(spec["varispeed"])
        audio = apply_varispeed(audio, sr, r)
        speed_ratio *= r
        semitones += 12.0 * math.log2(r)
        effects_applied.append("varispeed")
    if spec.get("voice") and preset not in VOICE_PRESETS:
        v_cfg = spec["voice"] if isinstance(spec["voice"], Mapping) else {"preset": str(spec["voice"])}
        v_name = str(v_cfg.get("preset", "chipmunk"))
        audio, v_st = apply_voice_preset(
            audio,
            sr,
            v_name,
            pitch_semitones=v_cfg.get("pitch_semitones"),
            formant_semitones=v_cfg.get("formant_semitones"),
            carrier_hz=float(v_cfg.get("carrier_hz", 115.0)),
        )
        semitones += v_st
        effects_applied.append(f"voice:{v_name}")
    if spec.get("stutter") and preset not in ("stutter", "ytp"):
        st = spec["stutter"] if isinstance(spec["stutter"], Mapping) else {}
        audio = apply_ytp_stutter(
            audio,
            sr,
            bpm=float(st.get("bpm", 120.0)),
            division_beats=float(st.get("division_beats", 0.25)),
            repeats=int(st.get("repeats", 4)),
            start_s=float(st.get("start_s", 0.0)),
            reverse_alternate=bool(st.get("reverse_alternate", False)),
            pitch_ramp_semitones=float(st.get("pitch_ramp_semitones", 0.0)),
            hard_cut_gaps=spec.get("hard_cut_gaps"),
        )
        effects_applied.append("stutter")
    elif spec.get("hard_cut_gaps") and preset not in ("stutter", "ytp"):
        audio = apply_ytp_stutter(audio, sr, repeats=1, hard_cut_gaps=spec["hard_cut_gaps"])
        effects_applied.append("hard_cuts")
    if spec.get("deep_fry") and preset not in ("deep_fry", "bass_boost"):
        df_cfg = spec["deep_fry"] if isinstance(spec["deep_fry"], Mapping) else {}
        audio = deep_fry_bass_boost(
            audio,
            sr,
            drive_db=float(df_cfg.get("drive_db", 18.0)),
            bass_boost_db=float(df_cfg.get("bass_boost_db", 10.0)),
            missing_fundamental_mix=float(df_cfg.get("missing_fundamental_mix", 0.5)),
            crush_bits=int(df_cfg["crush_bits"]) if df_cfg.get("crush_bits") is not None else None,
            target_lufs=float(spec.get("target_lufs", -14.0)),
            ceiling_dbtp=min(float(spec.get("ceiling_dbtp", -1.0)), -1.0),
        )
        effects_applied.append("deep_fry")
    # Optional stinger overlay when input audio was also provided.
    if spec.get("stinger") and spec.get("audio"):
        st_cfg = spec["stinger"]
        st_name = str(st_cfg.get("name", "vine_boom")) if isinstance(st_cfg, Mapping) else str(st_cfg)
        st_at = float(st_cfg.get("start_s", 0.0)) if isinstance(st_cfg, Mapping) else 0.0
        st_gain = _db_to_lin(float(st_cfg.get("gain_db", -2.0)) if isinstance(st_cfg, Mapping) else -2.0)
        st_sig = synthesize_meme_stinger(st_name, sr, seed=seed) * st_gain
        pos = max(0, int(round(st_at * sr)))
        total_len = max(audio.shape[0], pos + st_sig.shape[0])
        canvas = np.zeros((total_len, 2), dtype=np.float64)
        canvas[: audio.shape[0]] += audio
        canvas[pos : pos + st_sig.shape[0]] += st_sig
        audio = canvas
        stinger_name = st_name
        effects_applied.append(f"overlay_stinger:{st_name}")

    # Mandatory ear-safe true-peak ceiling <= -1.0 dBTP!
    safe_ceil = min(float(spec.get("ceiling_dbtp", -1.0)), -1.0)
    if bool(spec.get("normalize", True)):
        target_lufs = float(spec.get("target_lufs", -14.0))
        audio = normalize_loudness_and_limit(audio, sr, target_lufs=target_lufs, ceiling_dbtp=safe_ceil)
    audio = _enforce_pcm_safe_ceiling(audio, sr, ceiling_dbtp=safe_ceil, bit_depth=bit_depth)
    audio_q = quantize_pcm(audio, bit_depth=bit_depth)
    meter = measure_loudness(audio_q, sr, oversample=4)

    meta: dict[str, Any] = {
        "mode": "meme_fx",
        "preset": preset or "custom",
        "sample_rate": sr,
        "channels": int(audio.shape[1]),
        "frames": int(audio.shape[0]),
        "duration_s": audio.shape[0] / float(sr),
        "integrated_lufs": meter["integrated_lufs"],
        "true_peak_dbtp": meter["true_peak_dbtp"],
        "sample_peak_dbfs": meter["sample_peak_dbfs"],
        "rms_dbfs": meter["rms_dbfs"],
        "ceiling_dbtp": safe_ceil,
        "speed_ratio": float(speed_ratio),
        "semitones": float(semitones),
        "stinger": stinger_name,
        "effects_applied": effects_applied,
        "bit_depth": bit_depth,
    }
    return audio, sr, meta


# ---------------------------------------------------------------------------
# Mode 2: story_mix (radio drama, 7 diegetic filters, ducking, compliance)
# ---------------------------------------------------------------------------

def apply_diegetic_space(audio: np.ndarray, sr: float, space: str, *, mix: float = 1.0, seed: int = 0) -> np.ndarray:
    """Apply one of 7 diegetic acoustic space filters to mono or stereo audio."""
    sr_f = _validate_sr(sr)
    name = space.lower().strip()
    arr, was_1d = _as_audio_2d(audio)
    if arr.shape[0] == 0:
        return _restore_shape(arr, was_1d)
    wet_mix = float(np.clip(mix, 0.0, 1.0))
    if wet_mix <= 0.0:
        return _restore_shape(arr, was_1d)
    rng = np.random.default_rng(int(seed))
    n, ch = arr.shape
    in_rms = float(np.sqrt(np.mean(arr ** 2)))

    if name == "telephone":
        bp = _butter_sos("bandpass", sr_f, (300.0, min(3400.0, 0.45 * sr_f)), order=4)
        proc = _apply_sos(arr, bp)
        proc = _apply_sos(proc, _biquad_sos("peaking", sr_f, 1400.0, q=1.8, gain_db=5.5))
        proc = np.tanh(proc * 1.9) / math.tanh(1.9)
        hiss = rng.standard_normal((n, ch)) * max(in_rms * 0.012, 1e-5)
        hiss = _apply_sos(hiss, bp)
        proc = proc + hiss
    elif name == "walkie_talkie":
        bp = _butter_sos("bandpass", sr_f, (480.0, min(2850.0, 0.45 * sr_f)), order=4)
        proc = _apply_sos(arr, bp)
        proc = _apply_sos(proc, _biquad_sos("peaking", sr_f, 1650.0, q=2.6, gain_db=8.5))
        proc = np.tanh(proc * 3.4) * 0.72
        squelch = _apply_sos(rng.standard_normal((n, ch)), bp) * max(in_rms * 0.045, 2e-5)
        proc = proc + squelch
        # Brief end-of-transmission roger squelch burst.
        tail_n = min(n // 8, max(8, int(round(0.035 * sr_f))))
        if tail_n > 8:
            burst = _apply_sos(rng.standard_normal((tail_n, ch)), _butter_sos("bandpass", sr_f, (1200.0, min(3200.0, 0.45 * sr_f)), order=2))
            proc[-tail_n:] += burst * max(in_rms * 0.16, 1e-4) * np.linspace(1.0, 0.0, tail_n)[:, np.newaxis]
    elif name == "pa_intercom":
        bp = _butter_sos("bandpass", sr_f, (360.0, min(4200.0, 0.45 * sr_f)), order=3)
        proc = _apply_sos(arr, bp)
        horn = np.vstack([
            _biquad_sos("peaking", sr_f, 1080.0, q=2.4, gain_db=7.5),
            _biquad_sos("peaking", sr_f, 2450.0, q=2.1, gain_db=5.5),
        ])
        proc = _apply_sos(proc, horn)
        proc = np.tanh(proc * 1.65) * 0.80
        # Slapback hallway reflections.
        slap = np.zeros_like(proc)
        for d_ms, g in ((72.0, 0.34), (155.0, 0.22), (265.0, 0.14)):
            d = int(round(d_ms * 1e-3 * sr_f))
            if 0 < d < n:
                slap[d:] += proc[: n - d] * g
        proc = proc + slap
    elif name == "car_interior":
        eq = np.vstack([
            _biquad_sos("lowshelf", sr_f, 110.0, q=0.8, gain_db=4.5),
            _biquad_sos("peaking", sr_f, 340.0, q=1.8, gain_db=3.0),
            _biquad_sos("lowpass", sr_f, min(9200.0, 0.45 * sr_f), q=0.707),
        ])
        proc = _apply_sos(arr, eq)
        refl = np.zeros_like(proc)
        for d_ms, g in ((6.0, 0.24), (11.5, 0.18), (18.0, 0.12), (26.0, 0.08)):
            d = int(round(d_ms * 1e-3 * sr_f))
            if 0 < d < n:
                refl[d:] += proc[: n - d] * g
        proc = proc + refl
    elif name == "underwater":
        lp = _butter_sos("lowpass", sr_f, 380.0, order=4)
        proc = _apply_sos(arr, lp)
        # Slow submerged LFO pitch/filter wobble via modulated short delay.
        t = np.arange(n, dtype=np.float64) / sr_f
        delay_samps = (0.006 + 0.003 * np.sin(2.0 * math.pi * 0.38 * t)) * sr_f
        idx = np.clip(np.arange(n, dtype=np.float64) - delay_samps, 0.0, float(n - 1))
        i0 = np.floor(idx).astype(np.int64)
        i1 = np.minimum(i0 + 1, n - 1)
        fr = (idx - i0)[:, np.newaxis]
        proc = (1.0 - fr) * proc[i0] + fr * proc[i1]
        proc = schroeder_reverb(proc, sr_f, room_size=0.86, damping=0.82, wet=0.45, predelay_ms=15.0)
        proc = _apply_sos(proc, _butter_sos("lowpass", sr_f, 520.0, order=2))
    elif name == "behind_door":
        lp = _butter_sos("lowpass", sr_f, 520.0, order=4)
        proc = _apply_sos(arr, lp)
        proc = _apply_sos(proc, _biquad_sos("peaking", sr_f, 185.0, q=2.2, gain_db=4.5))
        proc *= _db_to_lin(-5.5)
        proc = schroeder_reverb(proc, sr_f, room_size=0.45, damping=0.72, wet=0.28, predelay_ms=9.0)
    elif name == "cathedral":
        proc = _apply_sos(arr, _biquad_sos("lowpass", sr_f, min(7200.0, 0.45 * sr_f), q=0.707))
        proc = schroeder_reverb(
            proc,
            sr_f,
            room_size=0.96,
            damping=0.28,
            wet=0.68,
            predelay_ms=42.0,
        )
    else:
        raise ValueError(f"unsupported diegetic space {space!r}; expected one of {DIEGETIC_SPACES}")

    out = (1.0 - wet_mix) * arr + wet_mix * proc
    return _restore_shape(out, was_1d)


def _resolve_pan(pan: Any) -> float:
    if isinstance(pan, str):
        key = pan.lower().strip()
        if key in _STAGE_PAN_LABELS:
            return _STAGE_PAN_LABELS[key]
        return float(np.clip(float(key), -1.0, 1.0))
    return float(np.clip(float(pan), -1.0, 1.0))


def _pan_stereo(arr_2d: np.ndarray, pan: float) -> np.ndarray:
    p = float(np.clip(pan, -1.0, 1.0))
    if arr_2d.shape[1] == 1:
        ang = (p + 1.0) * (math.pi * 0.25)
        return np.column_stack((arr_2d[:, 0] * math.cos(ang), arr_2d[:, 0] * math.sin(ang)))
    left_g = math.cos(max(0.0, p) * math.pi * 0.5)
    right_g = math.cos(max(0.0, -p) * math.pi * 0.5)
    return np.column_stack((arr_2d[:, 0] * left_g, arr_2d[:, 1] * right_g))


def lookahead_sidechain_duck(
    bed: np.ndarray,
    key: np.ndarray,
    sr: float,
    *,
    threshold_db: float = -30.0,
    ratio: float = 6.0,
    max_reduction_db: float = 12.0,
    lookahead_ms: float = 80.0,
    attack_ms: float = 25.0,
    release_ms: float = 350.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Duck ``bed`` smoothly under ``key`` speech using a lookahead envelope detector."""
    sr_f = _validate_sr(sr)
    bed_2d, was_1d = _as_audio_2d(bed, name="bed")
    key_2d, _ = _as_audio_2d(key, name="key")
    n = bed_2d.shape[0]
    if n != key_2d.shape[0]:
        raise ValueError(f"bed ({n}) and key ({key_2d.shape[0]}) lengths must match")
    if n == 0:
        return _restore_shape(bed_2d, was_1d), np.zeros(0, dtype=np.float64)

    det = np.max(np.abs(key_2d), axis=1)
    la_n = max(0, int(round(max(0.0, lookahead_ms) * 1e-3 * sr_f)))
    if la_n > 0:
        padded = np.pad(det, (0, la_n), constant_values=0.0)
        det_la = ndimage.maximum_filter1d(padded, size=la_n + 1, origin=-((la_n + 1) // 2))[:n]
        det_la = np.maximum(det_la, det)
    else:
        det_la = det

    # RMS-like smoothing via fast attack / slow release envelope.
    atk_c = math.exp(-1.0 / max(1.0, max(1.0, attack_ms) * 1e-3 * sr_f))
    rel_c = math.exp(-1.0 / max(1.0, max(5.0, release_ms) * 1e-3 * sr_f))
    oa, or_ = 1.0 - atk_c, 1.0 - rel_c
    env = [0.0] * n
    s = 0.0
    for i, v in enumerate(det_la.tolist()):
        if v > s:
            s = atk_c * s + oa * v
        else:
            s = rel_c * s + or_ * v
        env[i] = s
    env_db = 20.0 * np.log10(np.maximum(np.asarray(env, dtype=np.float64), _EPS))
    over = np.maximum(0.0, env_db - float(threshold_db))
    gr_db = -over * (1.0 - 1.0 / max(1.0, float(ratio)))
    gr_db = np.maximum(gr_db, -abs(float(max_reduction_db)))
    gain_lin = np.power(10.0, gr_db / 20.0)
    out = bed_2d * gain_lin[:, np.newaxis]
    return _restore_shape(out, was_1d), gr_db


def synthesize_chapter_stinger(name: str, sr: float = 48000.0, seed: int = 0) -> np.ndarray:
    """Synthesize a clean podcast/radio-drama chapter transition stinger (or meme stinger)."""
    sr_f = _validate_sr(sr)
    key = name.lower().strip()
    if key in MEME_STINGERS:
        return synthesize_meme_stinger(key, sr_f, seed=seed)
    rng = np.random.default_rng(int(seed))

    if key == "chime":
        dur = 1.35
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        notes = (523.25, 659.25, 783.99, 1046.5)
        l_acc = np.zeros(n, dtype=np.float64)
        r_acc = np.zeros(n, dtype=np.float64)
        for i, f in enumerate(notes):
            t0 = i * 0.11
            dt = np.maximum(0.0, t - t0)
            active = (t >= t0).astype(np.float64)
            tone = active * (np.sin(2.0 * math.pi * f * dt) + 0.25 * np.sin(4.0 * math.pi * f * dt)) * np.exp(-dt * 3.8)
            pan = i / max(1, len(notes) - 1)
            l_acc += tone * math.cos(pan * math.pi * 0.5)
            r_acc += tone * math.sin(pan * math.pi * 0.5)
        sig = np.column_stack((l_acc, r_acc)) * 0.35
        return schroeder_reverb(sig, sr_f, room_size=0.72, damping=0.45, wet=0.32, predelay_ms=15.0)

    if key == "soft_ping":
        dur = 0.85
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        tone = (np.sin(2.0 * math.pi * 880.0 * t) + 0.15 * np.sin(2.0 * math.pi * 1760.0 * t)) * np.exp(-t * 5.2)
        sig = np.column_stack((tone, tone)) * 0.42
        return schroeder_reverb(_fade_edges(sig, sr_f, 3.0, 20.0), sr_f, room_size=0.6, damping=0.5, wet=0.25)

    if key == "swoosh":
        dur = 0.9
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        noise = rng.standard_normal(n)
        lo = _apply_sos(noise, _butter_sos("bandpass", sr_f, (180.0, 900.0), order=2))
        hi = _apply_sos(noise, _butter_sos("bandpass", sr_f, (1400.0, min(6000.0, 0.45 * sr_f)), order=2))
        u = t / dur
        env = np.sin(u * math.pi) ** 1.4
        sig = (lo * (1.0 - u) + hi * u) * env * 0.65
        return np.column_stack((sig * (1.0 - 0.5 * u), sig * (0.5 + 0.5 * u)))

    if key == "brass_hit":
        return synthesize_meme_stinger("dramatic_braam", sr_f, duration_s=1.8, seed=seed, pitch_hz=55.0)

    if key == "harp_swell":
        dur = 1.6
        n = int(round(dur * sr_f))
        t = np.arange(n, dtype=np.float64) / sr_f
        freqs = (261.63, 329.63, 392.00, 493.88, 587.33, 659.25)
        l_acc = np.zeros(n, dtype=np.float64)
        r_acc = np.zeros(n, dtype=np.float64)
        for i, f in enumerate(freqs):
            t0 = i * 0.08
            dt = np.maximum(0.0, t - t0)
            active = (t >= t0).astype(np.float64)
            pluck = active * (np.sin(2.0 * math.pi * f * dt) + 0.3 * np.sin(4.0 * math.pi * f * dt)) * np.exp(-dt * 2.5)
            p = i / max(1, len(freqs) - 1)
            l_acc += pluck * (1.0 - 0.4 * p)
            r_acc += pluck * (0.6 + 0.4 * p)
        return schroeder_reverb(np.column_stack((l_acc, r_acc)) * 0.25, sr_f, room_size=0.82, damping=0.40, wet=0.42)

    raise ValueError(f"unsupported chapter stinger {name!r}; expected one of {CHAPTER_STINGERS}")


def _estimate_noise_floor_dbfs(audio: np.ndarray, sr: float, window_ms: float = 50.0) -> float:
    """Estimate acoustic noise floor via 10th-percentile interior RMS frame level."""
    arr, _ = _as_audio_2d(audio)
    n = arr.shape[0]
    if n == 0:
        return -180.0
    win = max(16, int(round(window_ms * 1e-3 * sr)))
    hop = max(8, win // 2)
    if n < win:
        return _lin_to_db(float(np.sqrt(np.mean(arr ** 2))), floor_db=-180.0)
    sq = np.mean(arr ** 2, axis=1)
    csum = np.concatenate(([0.0], np.cumsum(sq)))
    starts = np.arange(0, n - win + 1, hop)
    rms_vals = np.sqrt((csum[starts + win] - csum[starts]) / float(win))
    db_vals = np.array([_lin_to_db(float(r), floor_db=-180.0) for r in rms_vals], dtype=np.float64)
    # Trim pure digital-silence outer lead/tail frames (<-120 dBFS) when estimating real noise floor.
    active_idx = np.where(db_vals > -120.0)[0]
    if active_idx.size >= 3:
        interior = db_vals[active_idx[0] : active_idx[-1] + 1]
    else:
        interior = db_vals
    return float(np.percentile(interior, 10))


def audit_story_compliance(
    audio: np.ndarray,
    sr: float,
    target: str = "podcast_stereo",
) -> dict[str, Any]:
    """Audit audio against ``acx``, ``podcast_stereo``, ``podcast_mono``, or ``ebu_r128``."""
    tgt = target.lower().strip()
    if tgt not in COMPLIANCE_TARGETS:
        raise ValueError(f"unsupported compliance target {target!r}; expected one of {tuple(COMPLIANCE_TARGETS)}")
    spec = COMPLIANCE_TARGETS[tgt]
    meter = measure_loudness(audio, sr, oversample=4)
    noise_floor_dbfs = _estimate_noise_floor_dbfs(audio, sr)
    checks: dict[str, dict[str, Any]] = {}

    if spec["mode"] == "rms":
        rms_db = meter["rms_dbfs"]
        rms_ok = spec["rms_min_dbfs"] <= rms_db <= spec["rms_max_dbfs"]
        checks["rms_range"] = {
            "passed": bool(rms_ok),
            "measured": rms_db,
            "min": spec["rms_min_dbfs"],
            "max": spec["rms_max_dbfs"],
            "unit": "dBFS",
        }
        tp_ok = meter["true_peak_dbtp"] <= spec["true_peak_max_dbtp"]
        checks["true_peak"] = {
            "passed": bool(tp_ok),
            "measured": meter["true_peak_dbtp"],
            "max": spec["true_peak_max_dbtp"],
            "unit": "dBTP",
        }
        nf_ok = noise_floor_dbfs <= spec["noise_floor_max_dbfs"]
        checks["noise_floor"] = {
            "passed": bool(nf_ok),
            "measured": noise_floor_dbfs,
            "max": spec["noise_floor_max_dbfs"],
            "unit": "dBFS",
        }
    else:
        lufs_err = abs(meter["integrated_lufs"] - spec["target_lufs"])
        lufs_ok = lufs_err <= spec["lufs_tolerance_lu"]
        checks["integrated_lufs"] = {
            "passed": bool(lufs_ok),
            "measured": meter["integrated_lufs"],
            "target": spec["target_lufs"],
            "tolerance_lu": spec["lufs_tolerance_lu"],
            "delta_lu": meter["integrated_lufs"] - spec["target_lufs"],
            "unit": "LUFS",
        }
        tp_ok = meter["true_peak_dbtp"] <= spec["true_peak_max_dbtp"]
        checks["true_peak"] = {
            "passed": bool(tp_ok),
            "measured": meter["true_peak_dbtp"],
            "max": spec["true_peak_max_dbtp"],
            "unit": "dBTP",
        }

    failed_checks = [k for k, v in checks.items() if not v["passed"]]
    return {
        "target": tgt,
        "passed": len(failed_checks) == 0,
        "failed_checks": failed_checks,
        "checks": checks,
        "measured": {
            "integrated_lufs": meter["integrated_lufs"],
            "rms_dbfs": meter["rms_dbfs"],
            "true_peak_dbtp": meter["true_peak_dbtp"],
            "sample_peak_dbfs": meter["sample_peak_dbfs"],
            "noise_floor_dbfs": noise_floor_dbfs,
            "lra_lu": meter["lra_lu"],
            "crest_factor_db": meter["crest_factor_db"],
        },
    }


def _place_clip(buf: np.ndarray, clip: np.ndarray, start_idx: int) -> None:
    if start_idx >= buf.shape[0] or clip.shape[0] == 0:
        return
    if start_idx < 0:
        clip = clip[-start_idx:]
        start_idx = 0
    end_idx = min(buf.shape[0], start_idx + clip.shape[0])
    if end_idx > start_idx:
        buf[start_idx:end_idx] += clip[: end_idx - start_idx]


def process_story_mix(
    spec: Mapping[str, Any],
    spec_dir: Path | None = None,
) -> tuple[np.ndarray, int, dict[str, Any], dict[str, Any]]:
    """Assemble radio drama / audiobook / podcast scene and run loudness compliance audit."""
    base_dir = spec_dir or Path.cwd()
    sr = int(round(float(spec.get("sr", 48000))))
    bit_depth = int(spec.get("bit_depth", 24))
    seed = int(spec.get("seed", 0))
    target = str(spec.get("target", "podcast_stereo")).lower().strip()
    if target not in COMPLIANCE_TARGETS:
        raise ValueError(f"unsupported compliance target {target!r}; expected one of {tuple(COMPLIANCE_TARGETS)}")
    out_channels = 1 if target == "podcast_mono" else int(spec.get("channels", 2))
    out_channels = 1 if out_channels == 1 else 2

    turns = list(spec.get("turns", spec.get("dialogue", [])))
    chapters = list(spec.get("chapters", []))
    sfx_items = list(spec.get("sfx", []))
    music_cfg = spec.get("music_bed")

    # Preload and process dialogue turns (preserving overlaps via explicit start_s!).
    loaded_turns: list[tuple[int, np.ndarray, dict[str, Any]]] = []
    max_len = int(round(float(spec.get("duration_s", 0.0)) * sr))
    cursor_s = 0.0
    for idx, turn in enumerate(turns):
        if "audio" in turn and turn["audio"]:
            clip, in_sr = read_wav(_resolve_input_path(turn["audio"], base_dir))
            if in_sr != sr:
                clip = resample_audio_rate(clip, in_sr, sr)
        else:
            dur = float(turn.get("duration_s", 1.2))
            f0 = float(turn.get("pitch_hz", 145.0 + 38.0 * (idx % 4)))
            clip = _synth_test_voice(sr, duration_s=dur, f0_hz=f0, seed=seed + idx + 1)

        clip_st = _to_stereo(clip)
        if turn.get("space"):
            clip_st = apply_diegetic_space(
                clip_st,
                sr,
                str(turn["space"]),
                mix=float(turn.get("space_mix", 1.0)),
                seed=seed + idx * 17,
            )

        distance_m = max(0.0, float(turn.get("distance_m", 0.0)))
        if distance_m > 0.0:
            cutoff = float(np.clip(18000.0 / (1.0 + 0.14 * distance_m), 900.0, 18000.0))
            clip_st = _apply_sos(clip_st, _butter_sos("lowpass", sr, cutoff, order=2))
            atten = 1.0 / (1.0 + 0.18 * distance_m)
            clip_st *= max(atten, _db_to_lin(-18.0))

        clip_st *= _db_to_lin(float(turn.get("gain_db", 0.0)))
        clip_st = _fade_edges(
            clip_st,
            sr,
            float(turn.get("fade_in_ms", 8.0)),
            float(turn.get("fade_out_ms", 12.0)),
        )
        pan = _resolve_pan(turn.get("pan", 0.0))
        clip_st = _pan_stereo(clip_st, pan)

        start_s = float(turn["start_s"]) if "start_s" in turn and turn["start_s"] is not None else cursor_s
        start_idx = max(0, int(round(start_s * sr)))
        end_idx = start_idx + clip_st.shape[0]
        cursor_s = end_idx / float(sr) + float(turn.get("gap_s", 0.08))
        max_len = max(max_len, end_idx)

        rv_send = float(np.clip(turn.get("reverb_send", 0.0 + min(0.75, 0.045 * distance_m)), 0.0, 1.0))
        loaded_turns.append((
            start_idx,
            clip_st,
            {
                "speaker": str(turn.get("speaker", f"speaker_{idx}")),
                "start_s": start_s,
                "duration_s": clip_st.shape[0] / float(sr),
                "pan": pan,
                "distance_m": distance_m,
                "space": turn.get("space"),
                "reverb_send": rv_send,
            },
        ))

    # Prepare chapter stingers.
    loaded_chapters: list[tuple[int, np.ndarray, dict[str, Any]]] = []
    for idx, ch_item in enumerate(chapters):
        if ch_item.get("audio"):
            st_clip, in_sr = read_wav(_resolve_input_path(ch_item["audio"], base_dir))
            if in_sr != sr:
                st_clip = resample_audio_rate(st_clip, in_sr, sr)
            st_clip = _to_stereo(st_clip)
        else:
            st_name = str(ch_item.get("stinger", "chime"))
            st_clip = synthesize_chapter_stinger(st_name, sr, seed=seed + 100 + idx)
        st_clip = _pan_stereo(st_clip * _db_to_lin(float(ch_item.get("gain_db", -6.0))), _resolve_pan(ch_item.get("pan", 0.0)))
        start_s = float(ch_item.get("start_s", 0.0))
        start_idx = max(0, int(round(start_s * sr)))
        max_len = max(max_len, start_idx + st_clip.shape[0])
        loaded_chapters.append((start_idx, st_clip, {"title": str(ch_item.get("title", f"chapter_{idx}")), "start_s": start_s}))

    # Prepare SFX clips.
    loaded_sfx: list[tuple[int, np.ndarray, dict[str, Any]]] = []
    for idx, sfx in enumerate(sfx_items):
        if sfx.get("audio"):
            sc, in_sr = read_wav(_resolve_input_path(sfx["audio"], base_dir))
            if in_sr != sr:
                sc = resample_audio_rate(sc, in_sr, sr)
            sc = _to_stereo(sc)
        else:
            continue
        if sfx.get("space"):
            sc = apply_diegetic_space(sc, sr, str(sfx["space"]), seed=seed + 200 + idx)
        sc = _pan_stereo(sc * _db_to_lin(float(sfx.get("gain_db", -8.0))), _resolve_pan(sfx.get("pan", 0.0)))
        start_s = float(sfx.get("start_s", 0.0))
        start_idx = max(0, int(round(start_s * sr)))
        max_len = max(max_len, start_idx + sc.shape[0])
        loaded_sfx.append((start_idx, sc, {"name": str(sfx.get("name", f"sfx_{idx}")), "start_s": start_s}))

    if max_len == 0:
        max_len = sr

    dialogue_bus = np.zeros((max_len, 2), dtype=np.float64)
    reverb_send_bus = np.zeros((max_len, 2), dtype=np.float64)
    for start_idx, clip_st, info in loaded_turns:
        _place_clip(dialogue_bus, clip_st, start_idx)
        if info["reverb_send"] > 0.0:
            _place_clip(reverb_send_bus, clip_st * info["reverb_send"], start_idx)

    if float(np.max(np.abs(reverb_send_bus))) > 1e-8:
        scene_room = float(spec.get("room_size", 0.62))
        reverb_wet = schroeder_reverb(reverb_send_bus, sr, room_size=scene_room, damping=0.50, wet=1.0, predelay_ms=14.0)
        dialogue_bus += reverb_wet * 0.55

    # Music bed + lookahead voice-over sidechain ducking.
    duck_summary: dict[str, Any] = {
        "enabled": False,
        "min_gr_db": 0.0,
        "mean_gr_db_during_speech": 0.0,
        "max_duck_db": 0.0,
    }
    music_bus = np.zeros((max_len, 2), dtype=np.float64)
    if isinstance(music_cfg, Mapping) and music_cfg.get("audio"):
        m_clip, in_sr = read_wav(_resolve_input_path(music_cfg["audio"], base_dir))
        if in_sr != sr:
            m_clip = resample_audio_rate(m_clip, in_sr, sr)
        m_clip = _to_stereo(m_clip) * _db_to_lin(float(music_cfg.get("gain_db", -10.0)))
        m_start = max(0, int(round(float(music_cfg.get("start_s", 0.0)) * sr)))
        if bool(music_cfg.get("loop", True)) and m_clip.shape[0] > 0:
            needed = max(0, max_len - m_start)
            reps = (needed + m_clip.shape[0] - 1) // m_clip.shape[0]
            m_full = np.tile(m_clip, (reps, 1))[:needed]
            _place_clip(music_bus, m_full, m_start)
        else:
            _place_clip(music_bus, m_clip, m_start)
        music_bus = _fade_edges(
            music_bus,
            sr,
            float(music_cfg.get("fade_in_ms", 100.0)),
            float(music_cfg.get("fade_out_ms", 300.0)),
        )
        duck_cfg = music_cfg.get("duck", spec.get("ducking", {}))
        if duck_cfg is not False:
            d_cfg = duck_cfg if isinstance(duck_cfg, Mapping) else {}
            music_bus, gr_db = lookahead_sidechain_duck(
                music_bus,
                dialogue_bus,
                sr,
                threshold_db=float(d_cfg.get("threshold_db", -30.0)),
                ratio=float(d_cfg.get("ratio", 6.0)),
                max_reduction_db=float(d_cfg.get("max_reduction_db", 12.0)),
                lookahead_ms=float(d_cfg.get("lookahead_ms", 80.0)),
                attack_ms=float(d_cfg.get("attack_ms", 25.0)),
                release_ms=float(d_cfg.get("release_ms", 350.0)),
            )
            speech_mask = np.max(np.abs(dialogue_bus), axis=1) > _db_to_lin(-35.0)
            duck_summary = {
                "enabled": True,
                "min_gr_db": float(np.min(gr_db)) if gr_db.size else 0.0,
                "mean_gr_db_during_speech": float(np.mean(gr_db[speech_mask])) if np.any(speech_mask) else 0.0,
                "max_duck_db": float(-np.min(gr_db)) if gr_db.size else 0.0,
            }

    stinger_bus = np.zeros((max_len, 2), dtype=np.float64)
    for start_idx, st_clip, _ in loaded_chapters:
        _place_clip(stinger_bus, st_clip, start_idx)

    sfx_bus = np.zeros((max_len, 2), dtype=np.float64)
    for start_idx, sc, _ in loaded_sfx:
        _place_clip(sfx_bus, sc, start_idx)

    mix = dialogue_bus + music_bus + stinger_bus + sfx_bus
    if out_channels == 1:
        mix = np.mean(mix, axis=1, keepdims=True)

    # Raw audit before optional target mastering/normalization.
    raw_compliance = audit_story_compliance(mix, sr, target=target)
    t_spec = COMPLIANCE_TARGETS[target]
    if bool(spec.get("normalize", True)):
        if t_spec["mode"] == "rms":
            target_rms = 0.5 * (t_spec["rms_min_dbfs"] + t_spec["rms_max_dbfs"])
            cur_rms = raw_compliance["measured"]["rms_dbfs"]
            if cur_rms > -120.0:
                mix = mix * _db_to_lin(float(np.clip(target_rms - cur_rms, -36.0, 36.0)))
            mix = true_peak_limit(mix, sr, ceiling_dbtp=t_spec["true_peak_max_dbtp"] - 0.1, oversample=4)
        else:
            mix = normalize_loudness_and_limit(
                mix,
                sr,
                target_lufs=t_spec["target_lufs"],
                ceiling_dbtp=t_spec["true_peak_max_dbtp"] - 0.05,
            )

    mix_q = quantize_pcm(mix, bit_depth=bit_depth)
    compliance = audit_story_compliance(mix_q, sr, target=target)
    compliance["raw_measured"] = raw_compliance["measured"]
    compliance["raw_passed"] = raw_compliance["passed"]

    meta: dict[str, Any] = {
        "mode": "story_mix",
        "target": target,
        "sample_rate": sr,
        "channels": int(mix.shape[1]),
        "frames": int(mix.shape[0]),
        "duration_s": mix.shape[0] / float(sr),
        "turn_count": len(loaded_turns),
        "chapter_count": len(loaded_chapters),
        "sfx_count": len(loaded_sfx),
        "turns": [info for _, _, info in loaded_turns],
        "chapters": [info for _, _, info in loaded_chapters],
        "ducking": duck_summary,
        "compliance_passed": compliance["passed"],
        "measured": compliance["measured"],
        "bit_depth": bit_depth,
    }
    return mix, sr, compliance, meta


# ---------------------------------------------------------------------------
# Mode 3: soundscape (16 emitters, ITD/ILD, Doppler, loop wrap, NDSI)
# ---------------------------------------------------------------------------

def _synthesize_emitter(name: str, n: int, sr: float, rng: np.random.Generator, params: Mapping[str, Any]) -> np.ndarray:
    """Synthesize a single deterministic mono environmental emitter of length ``n``."""
    key = name.lower().strip()
    t = np.arange(n, dtype=np.float64) / sr

    if key == "tone":
        # Internal helper for acoustic/Doppler tests if caller specifies emitter="tone".
        freq = float(params.get("freq_hz", 440.0))
        return 0.4 * np.sin(2.0 * math.pi * freq * t)

    if key == "wind":
        gust_rate = float(params.get("gust_rate_hz", 0.22))
        pink = _pink_noise(n, rng)
        brown = _brown_noise(n, rng)
        low_rumble = _apply_sos(brown, _butter_sos("bandpass", sr, (45.0, 210.0), order=2))
        mid_howl = _apply_sos(pink, _butter_sos("bandpass", sr, (260.0, 820.0), order=2))
        hi_whistle = _apply_sos(pink, _butter_sos("bandpass", sr, (850.0, min(2200.0, 0.45 * sr)), order=2))
        g1 = 0.55 + 0.45 * np.sin(2.0 * math.pi * gust_rate * t + float(rng.uniform(0, 6.28)))
        g2 = 0.5 + 0.5 * np.sin(2.0 * math.pi * (gust_rate * 0.43) * t + float(rng.uniform(0, 6.28)))
        g3 = np.clip(_apply_sos(rng.standard_normal(n), _butter_sos("lowpass", sr, 0.6, order=2)) * 12.0 + 0.5, 0.05, 1.3)
        sig = low_rumble * (0.65 * g1) + mid_howl * (0.55 * g1 * g2) + hi_whistle * (0.28 * g3 ** 2)
        return sig * 0.55

    if key == "rain":
        intensity = float(np.clip(params.get("intensity", 0.7), 0.1, 1.5))
        pink = _pink_noise(n, rng)
        wash = _apply_sos(pink, _butter_sos("bandpass", sr, (350.0, min(9500.0, 0.46 * sr)), order=2))
        sub = _apply_sos(_brown_noise(n, rng), _butter_sos("lowpass", sr, 280.0, order=2)) * 0.35
        drops = np.zeros(n, dtype=np.float64)
        n_drops = max(8, int(round((n / sr) * 140.0 * intensity)))
        d_idx = rng.integers(0, max(1, n - 64), size=n_drops)
        drop_len = max(24, int(round(0.012 * sr)))
        dt = np.arange(drop_len, dtype=np.float64) / sr
        for pos in d_idx:
            f = float(rng.uniform(1200.0, min(6800.0, 0.44 * sr)))
            amp = float(rng.uniform(0.08, 0.35))
            pip = amp * np.sin(2.0 * math.pi * f * dt) * np.exp(-dt * float(rng.uniform(220.0, 520.0)))
            end = min(n, int(pos) + drop_len)
            drops[int(pos) : end] += pip[: end - int(pos)]
        return (wash * 0.42 + sub + drops * 0.65) * intensity

    if key == "ocean_surf":
        wave_rate = float(params.get("wave_rate_hz", 0.14))
        pink = _pink_noise(n, rng)
        brown = _brown_noise(n, rng)
        swell = 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2.0 * math.pi * wave_rate * t - 0.8)) ** 2.2
        crest = np.maximum(0.0, np.sin(2.0 * math.pi * wave_rate * t - 0.2)) ** 4.0
        body = _apply_sos(brown, _butter_sos("lowpass", sr, 420.0, order=2)) * swell
        foam = _apply_sos(pink, _butter_sos("bandpass", sr, (900.0, min(7500.0, 0.45 * sr)), order=2)) * (0.2 + 0.85 * crest)
        return (body * 0.72 + foam * 0.45) * 0.8

    if key == "thunder":
        dur = n / sr
        sig = np.zeros(n, dtype=np.float64)
        n_claps = max(1, int(params.get("claps", max(1, int(round(dur / 3.5))))))
        for i in range(n_claps):
            t0 = (0.12 + 0.68 * (i / max(1, n_claps)) + float(rng.uniform(-0.04, 0.04))) * dur
            pos = int(np.clip(round(t0 * sr), 0, max(0, n - 1)))
            span = n - pos
            lt = np.arange(span, dtype=np.float64) / sr
            crack = _apply_sos(rng.standard_normal(span), _butter_sos("bandpass", sr, (600.0, min(4200.0, 0.45 * sr)), order=2))
            crack *= np.exp(-lt * 11.0) * 0.55
            rumble = _apply_sos(_brown_noise(span, rng), _butter_sos("lowpass", sr, 185.0, order=3))
            mod = 0.55 + 0.45 * np.sin(2.0 * math.pi * float(rng.uniform(1.4, 3.2)) * lt)
            rumble *= np.exp(-lt * 0.85) * (1.0 - np.exp(-lt * 18.0)) * mod * 1.4
            sig[pos:] += crack + rumble
        return np.tanh(sig) * 0.85

    if key == "fireplace":
        roar = _apply_sos(_brown_noise(n, rng), _butter_sos("bandpass", sr, (55.0, 340.0), order=2))
        flicker = 0.65 + 0.35 * np.sin(2.0 * math.pi * 1.7 * t) * np.sin(2.0 * math.pi * 0.6 * t + 0.9)
        sig = roar * flicker * 0.55
        n_pops = max(4, int(round((n / sr) * 14.0)))
        for pos in rng.integers(0, max(1, n - 128), size=n_pops):
            p_len = max(16, int(round(0.008 * sr)))
            lt = np.arange(p_len, dtype=np.float64) / sr
            snap = rng.standard_normal(p_len) * np.exp(-lt * 480.0)
            snap = _apply_sos(snap, _butter_sos("bandpass", sr, (1400.0, min(6800.0, 0.45 * sr)), order=2))
            amp = float(rng.uniform(0.35, 1.15))
            end = min(n, int(pos) + p_len)
            sig[int(pos) : end] += snap[: end - int(pos)] * amp
        return sig

    if key == "brook":
        bed = _apply_sos(_pink_noise(n, rng), _butter_sos("bandpass", sr, (320.0, min(4200.0, 0.45 * sr)), order=2))
        bed *= 0.65 + 0.35 * np.sin(2.0 * math.pi * 0.9 * t)
        bubbles = np.zeros(n, dtype=np.float64)
        n_bub = max(10, int(round((n / sr) * 48.0)))
        for pos in rng.integers(0, max(1, n - 128), size=n_bub):
            b_len = max(32, int(round(0.032 * sr)))
            lt = np.arange(b_len, dtype=np.float64) / sr
            f0 = float(rng.uniform(420.0, 1600.0))
            f_chirp = f0 * (1.0 + 1.15 * (lt / max(lt[-1], 1e-4)))
            ph = 2.0 * math.pi * np.cumsum(f_chirp) / sr
            bub = np.sin(ph) * np.exp(-lt * 95.0) * (1.0 - np.exp(-lt * 600.0)) * float(rng.uniform(0.15, 0.42))
            end = min(n, int(pos) + b_len)
            bubbles[int(pos) : end] += bub[: end - int(pos)]
        return bed * 0.35 + bubbles * 0.72

    if key == "birds":
        sig = np.zeros(n, dtype=np.float64)
        n_calls = max(2, int(round((n / sr) * 2.2)))
        for pos in rng.integers(0, max(1, n - int(0.25 * sr)), size=n_calls):
            sylls = int(rng.integers(2, 5))
            cursor = int(pos)
            f_base = float(rng.uniform(2100.0, min(5800.0, 0.42 * sr)))
            for _ in range(sylls):
                s_dur = float(rng.uniform(0.06, 0.14))
                s_len = min(n - cursor, max(24, int(round(s_dur * sr))))
                if s_len <= 12:
                    break
                lt = np.arange(s_len, dtype=np.float64) / sr
                u = lt / max(s_dur, 1e-4)
                sweep = f_base * (1.0 + float(rng.uniform(-0.22, 0.32)) * u + 0.08 * np.sin(2.0 * math.pi * 24.0 * lt))
                ph = 2.0 * math.pi * np.cumsum(sweep) / sr
                env = np.sin(np.clip(u, 0.0, 1.0) * math.pi) ** 1.15
                sig[cursor : cursor + s_len] += (np.sin(ph) + 0.15 * np.sin(2.0 * ph)) * env * 0.32
                cursor += s_len + int(round(float(rng.uniform(0.04, 0.11)) * sr))
        return sig

    if key == "crickets":
        sig = np.zeros(n, dtype=np.float64)
        fc = float(params.get("freq_hz", 4450.0))
        pulse_rate = 29.0
        carrier = np.sin(2.0 * math.pi * min(fc, 0.44 * sr) * t)
        chirp_env = np.zeros(n, dtype=np.float64)
        step = max(0.35, float(rng.uniform(0.55, 0.85)))
        t0 = 0.05
        while t0 < n / sr - 0.15:
            c_dur = 0.22
            i0 = int(round(t0 * sr))
            i1 = min(n, i0 + int(round(c_dur * sr)))
            lt = np.arange(i1 - i0, dtype=np.float64) / sr
            pulses = np.maximum(0.0, np.sin(2.0 * math.pi * pulse_rate * lt)) ** 1.8
            win = np.sin(np.linspace(0.0, math.pi, i1 - i0)) ** 0.7
            chirp_env[i0:i1] = np.maximum(chirp_env[i0:i1], pulses * win)
            t0 += step + float(rng.uniform(-0.08, 0.12))
        sig = carrier * chirp_env * 0.36
        return sig

    if key == "cicadas":
        noise = rng.standard_normal(n)
        buzz_carrier = _apply_sos(noise, _butter_sos("bandpass", sr, (4400.0, min(7800.0, 0.46 * sr)), order=3))
        shimmer = 0.55 + 0.45 * np.sin(2.0 * math.pi * 16.5 * t)
        swell = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2.0 * math.pi * 0.26 * t + float(rng.uniform(0, 6.28))))
        tone = np.sin(2.0 * math.pi * min(5400.0, 0.44 * sr) * t) * 0.22
        return (buzz_carrier * 0.6 + tone) * shimmer * swell * 0.5

    if key == "frogs":
        sig = np.zeros(n, dtype=np.float64)
        dur = n / sr
        t0 = 0.1
        while t0 < dur - 0.18:
            c_dur = float(rng.uniform(0.22, 0.34))
            i0 = int(round(t0 * sr))
            i1 = min(n, i0 + int(round(c_dur * sr)))
            lt = np.arange(i1 - i0, dtype=np.float64) / sr
            f_mod = 340.0 + 180.0 * (lt / max(c_dur, 1e-4))
            pulse = signal.sawtooth(2.0 * math.pi * 42.0 * lt)
            croak = np.sin(2.0 * math.pi * np.cumsum(f_mod) / sr) * (0.55 + 0.45 * np.maximum(0.0, pulse))
            croak = _apply_sos(croak, _biquad_sos("bandpass", sr, 680.0, q=3.2))
            env = np.sin(np.linspace(0.0, math.pi, i1 - i0)) ** 0.9
            sig[i0:i1] += croak * env * 0.65
            t0 += float(rng.uniform(0.55, 1.25))
        return sig

    if key == "whales":
        dur = n / sr
        f_base = float(params.get("freq_hz", 240.0))
        # Haunting slow whale song contours.
        f_contour = f_base * (
            1.0
            + 0.42 * np.sin(2.0 * math.pi * (0.18 / max(0.3, min(1.0, dur / 4.0))) * t)
            + 0.04 * np.sin(2.0 * math.pi * 4.2 * t)
        )
        ph = 2.0 * math.pi * np.cumsum(f_contour) / sr
        env = 0.25 + 0.75 * np.maximum(0.0, np.sin(2.0 * math.pi * 0.22 * t + 0.4)) ** 1.3
        song = (np.sin(ph) + 0.4 * np.sin(2.0 * ph) + 0.18 * np.sin(3.0 * ph)) * env * 0.42
        song = _apply_sos(song, _butter_sos("lowpass", sr, 1200.0, order=2))
        return schroeder_reverb(song, sr, room_size=0.92, damping=0.68, wet=0.48, predelay_ms=25.0)

    if key == "city_hum":
        traffic = _apply_sos(_brown_noise(n, rng), _butter_sos("lowpass", sr, 340.0, order=2))
        swell = 0.72 + 0.28 * np.sin(2.0 * math.pi * 0.17 * t + 0.5)
        tire_wash = _apply_sos(_pink_noise(n, rng), _butter_sos("bandpass", sr, (400.0, 1600.0), order=2)) * 0.22
        mains = (0.07 * np.sin(2.0 * math.pi * 60.0 * t) + 0.04 * np.sin(2.0 * math.pi * 120.0 * t))
        return traffic * swell * 0.55 + tire_wash * (0.5 + 0.5 * swell) + mains

    if key == "cafe_murmur":
        sig = np.zeros(n, dtype=np.float64)
        for v in range(6):
            n_v = _pink_noise(n, rng)
            fc = 380.0 + v * 280.0
            formant = _apply_sos(n_v, _butter_sos("bandpass", sr, (fc * 0.65, min(fc * 1.45, 0.45 * sr)), order=2))
            cadence = np.clip(0.5 + 0.6 * np.sin(2.0 * math.pi * (2.2 + 0.37 * v) * t + float(rng.uniform(0, 6.28))), 0.0, 1.0)
            sig += formant * cadence * 0.14
        # Occasional gentle cup/saucer clink.
        n_clinks = max(1, int(round((n / sr) * 0.6)))
        for pos in rng.integers(0, max(1, n - 256), size=n_clinks):
            c_len = max(64, int(round(0.08 * sr)))
            lt = np.arange(c_len, dtype=np.float64) / sr
            f_cl = float(rng.uniform(2600.0, min(4600.0, 0.44 * sr)))
            clink = (np.sin(2.0 * math.pi * f_cl * lt) + 0.4 * np.sin(2.0 * math.pi * f_cl * 1.47 * lt)) * np.exp(-lt * 48.0) * 0.16
            end = min(n, int(pos) + c_len)
            sig[int(pos) : end] += clink[: end - int(pos)]
        return sig

    if key == "train_rumble":
        bogie = _apply_sos(_brown_noise(n, rng), _butter_sos("lowpass", sr, 240.0, order=2)) * 0.65
        hiss = _apply_sos(_pink_noise(n, rng), _butter_sos("bandpass", sr, (450.0, 1900.0), order=2)) * 0.18
        sig = bogie + hiss
        period_s = float(params.get("clack_period_s", 0.95))
        t0 = 0.08
        while t0 < n / sr - 0.12:
            for dt_s in (0.0, 0.13):
                pos = int(round((t0 + dt_s) * sr))
                c_len = max(16, int(round(0.04 * sr)))
                end = min(n, pos + c_len)
                if end > pos:
                    lt = np.arange(end - pos, dtype=np.float64) / sr
                    clack = _apply_sos(rng.standard_normal(end - pos), _butter_sos("bandpass", sr, (120.0, 950.0), order=2))
                    sig[pos:end] += clack * np.exp(-lt * 65.0) * 0.55
            t0 += period_s
        return sig

    if key == "room_tone":
        tone = _apply_sos(_pink_noise(n, rng), _butter_sos("bandpass", sr, (55.0, 1400.0), order=2))
        air = _apply_sos(_brown_noise(n, rng), _butter_sos("lowpass", sr, 220.0, order=1)) * 0.45
        return (tone * 0.35 + air) * 0.08

    if key == "neon_buzz":
        hum_f = float(params.get("mains_hz", 120.0))
        flicker = 0.88 + 0.12 * np.sign(np.sin(2.0 * math.pi * 6.5 * t) + 0.7)
        hum = (
            0.35 * np.sin(2.0 * math.pi * hum_f * t)
            + 0.25 * np.sin(2.0 * math.pi * (2.0 * hum_f) * t)
            + 0.22 * np.sin(2.0 * math.pi * (3.0 * hum_f) * t)
            + 0.14 * np.sin(2.0 * math.pi * (5.0 * hum_f) * t)
            + 0.10 * np.sin(2.0 * math.pi * (7.0 * hum_f) * t)
        )
        grit = _apply_sos(rng.standard_normal(n), _butter_sos("bandpass", sr, (1400.0, 3800.0), order=2)) * 0.08
        return (hum + grit) * flicker * 0.32

    raise ValueError(f"unsupported soundscape emitter {name!r}; expected one of {SOUNDSCAPE_EMITTERS}")


def _fractional_delay(mono: np.ndarray, delay_samples: np.ndarray | float) -> np.ndarray:
    """Delay mono signal by scalar or per-sample fractional samples (linear interpolation)."""
    n = mono.shape[0]
    if n == 0:
        return mono.copy()
    idx = np.arange(n, dtype=np.float64) - delay_samples
    idx = np.clip(idx, 0.0, float(n - 1))
    i0 = np.floor(idx).astype(np.int64)
    i1 = np.minimum(i0 + 1, n - 1)
    frac = idx - i0
    return (1.0 - frac) * mono[i0] + frac * mono[i1]


def binaural_itd_ild_pan(mono: np.ndarray, sr: float, azimuth_deg: float, *, distance_m: float = 1.0) -> np.ndarray:
    """Spatialize a mono signal with Woodworth ITD, head-shadow ILD, and air-absorption LPF."""
    sr_f = _validate_sr(sr)
    sig = _to_mono(mono)
    n = sig.shape[0]
    if n == 0:
        return np.zeros((0, 2), dtype=np.float64)
    d = max(0.25, float(distance_m))
    # Distance inverse falloff + air-absorption HF rolloff.
    atten = 1.0 / (1.0 + 0.22 * max(0.0, d - 1.0))
    lp_hz = float(np.clip(18000.0 / (1.0 + 0.085 * max(0.0, d - 1.0)), 650.0, 18000.0))
    sig_d = _apply_sos(sig * atten, _butter_sos("lowpass", sr_f, lp_hz, order=2))

    az = float(np.clip(azimuth_deg, -90.0, 90.0))
    theta = math.radians(abs(az))
    itd_s = (_HEAD_RADIUS_M / _SPEED_OF_SOUND_MPS) * (theta + math.sin(theta))
    itd_samps = itd_s * sr_f

    # Head-shadow ILD shelf on the contralateral ear (up to -8 dB above 1.2 kHz).
    shadow_db = -8.0 * math.sin(theta)
    shadow_sig = _apply_sos(sig_d, _biquad_sos("highshelf", sr_f, 1200.0, q=0.707, gain_db=shadow_db))
    contralat_gain = 10.0 ** (-2.5 * math.sin(theta) / 20.0)

    if az >= 0.0:
        # Source on right: delay & shadow left ear.
        left = _fractional_delay(shadow_sig * contralat_gain, itd_samps)
        right = sig_d
    else:
        left = sig_d
        right = _fractional_delay(shadow_sig * contralat_gain, itd_samps)
    return np.column_stack((left, right))


def apply_doppler_passby(
    mono: np.ndarray,
    sr: float,
    *,
    speed_mps: float = 22.0,
    closest_distance_m: float = 5.0,
    pass_time_s: float | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Apply physical 2D Doppler pass-by delay, 1/r attenuation, air absorption, and ITD/ILD pan."""
    sr_f = _validate_sr(sr)
    sig = _to_mono(mono)
    n = sig.shape[0]
    if n < 2:
        return np.zeros((n, 2), dtype=np.float64), {"max_approach_ratio": 1.0, "min_recede_ratio": 1.0}
    dur = n / sr_f
    t = np.arange(n, dtype=np.float64) / sr_f
    t0 = dur * 0.5 if pass_time_s is None else float(pass_time_s)
    v = float(speed_mps)
    d_min = max(0.5, float(closest_distance_m))

    x = v * (t - t0)
    r = np.sqrt(x * x + d_min * d_min)
    # Pad tail/head slightly so retarded time reads cleanly without boundary stalling.
    tau_samps = (r / _SPEED_OF_SOUND_MPS) * sr_f
    # Subtract max delay so retarded index starts cleanly at 0 without head stalling.
    tau_rel = tau_samps - float(np.max(tau_samps))
    emitted = _fractional_delay(sig, tau_rel)

    # Radial velocity v_r = dr/dt -> exact Doppler pitch ratio reporting.
    v_r = (v * x) / np.maximum(r, _EPS)
    ratios = _SPEED_OF_SOUND_MPS / np.maximum(_SPEED_OF_SOUND_MPS + v_r, 10.0)

    # Smooth air-absorption blend between near (bright) and far (dull).
    near_sig = emitted
    far_sig = _apply_sos(emitted, _butter_sos("lowpass", sr_f, 1800.0, order=2))
    far_blend = np.clip((r - d_min) / max(d_min * 3.0, 8.0), 0.0, 1.0)
    dist_sig = ((1.0 - far_blend) * near_sig + far_blend * far_sig) * (d_min / np.maximum(r, d_min))

    # Time-varying ITD & ILD stereo pan along trajectory azimuth.
    az_rad = np.arctan2(x, d_min)
    theta = np.abs(az_rad)
    itd_samps = ((_HEAD_RADIUS_M / _SPEED_OF_SOUND_MPS) * (theta + np.sin(theta))) * sr_f
    left_delay = np.where(az_rad > 0.0, itd_samps, 0.0)
    right_delay = np.where(az_rad < 0.0, itd_samps, 0.0)
    left_g = np.where(az_rad > 0.0, 10.0 ** (-4.0 * np.sin(theta) / 20.0), 1.0)
    right_g = np.where(az_rad < 0.0, 10.0 ** (-4.0 * np.sin(theta) / 20.0), 1.0)
    left = _fractional_delay(dist_sig, left_delay) * left_g
    right = _fractional_delay(dist_sig, right_delay) * right_g

    info = {
        "speed_mps": v,
        "closest_distance_m": d_min,
        "pass_time_s": t0,
        "max_approach_ratio": float(np.max(ratios)),
        "min_recede_ratio": float(np.min(ratios)),
    }
    return np.column_stack((left, right)), info


def apply_seamless_loop_wrap(audio: np.ndarray, sr: float, crossfade_s: float = 0.8) -> tuple[np.ndarray, dict[str, Any]]:
    """Fold trailing ``crossfade_s`` onto head with equal-power sin/cos crossfade for zero-click loops.

    Input buffer length must be ``target_n + xfade_n``; output length is ``target_n`` such that
    ``out[0] == raw[target_n]`` immediately follows ``out[-1] == raw[target_n - 1]``.
    """
    sr_f = _validate_sr(sr)
    arr, was_1d = _as_audio_2d(audio)
    total_n = arr.shape[0]
    xfade_n = max(4, min(total_n // 3, int(round(max(0.01, float(crossfade_s)) * sr_f))))
    target_n = total_n - xfade_n
    if target_n <= xfade_n:
        raise ValueError("audio too short for requested loop crossfade")

    u = np.linspace(0.0, 1.0, xfade_n, endpoint=False, dtype=np.float64)[:, np.newaxis]
    w_in = np.sin(0.5 * math.pi * u)
    w_out = np.cos(0.5 * math.pi * u)
    out = arr[:target_n].copy()
    out[:xfade_n] = arr[:xfade_n] * w_in + arr[target_n : target_n + xfade_n] * w_out

    step_diffs = np.max(np.abs(np.diff(out, axis=0)), axis=1) if target_n > 1 else np.zeros(1)
    boundary_jump = float(np.max(np.abs(out[0] - out[-1])))
    median_step = float(np.median(step_diffs))
    max_interior_step = float(np.max(step_diffs))
    info = {
        "loop_seamless": True,
        "crossfade_s": xfade_n / sr_f,
        "boundary_jump": boundary_jump,
        "boundary_jump_dbfs": _lin_to_db(boundary_jump, floor_db=-180.0),
        "median_sample_step": median_step,
        "max_interior_step": max_interior_step,
    }
    return _restore_shape(out, was_1d), info


def compute_acoustic_ecology_metrics(
    audio: np.ndarray,
    sr: float,
    category_energies: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Compute NDSI-style biophony vs anthrophony band balance and listening comfort metrics."""
    sr_f = _validate_sr(sr)
    arr, _ = _as_audio_2d(audio)
    mono = np.mean(arr, axis=1)
    n = mono.shape[0]
    if n < 8:
        return {"ndsi": 0.0, "comfort_rating": "comfortable", "recommendations": []}

    win = np.hanning(n)
    spec = np.fft.rfft(mono * win)
    mag2 = np.abs(spec) ** 2
    freqs = np.fft.rfftfreq(n, d=1.0 / sr_f)

    def _band_pwr(lo: float, hi: float) -> float:
        m = (freqs >= lo) & (freqs < min(hi, 0.49 * sr_f))
        return float(np.sum(mag2[m])) if np.any(m) else 0.0

    geo_p = _band_pwr(20.0, 1000.0)
    anthro_p = _band_pwr(1000.0, 2000.0)
    bio_p = _band_pwr(2000.0, 8000.0)
    air_p = _band_pwr(8000.0, 20000.0)
    rumble_p = _band_pwr(20.0, 80.0)
    sharp_p = _band_pwr(4000.0, 20000.0)
    total_p = max(float(np.sum(mag2)), _EPS)

    ndsi_denom = bio_p + anthro_p
    ndsi = (bio_p - anthro_p) / ndsi_denom if ndsi_denom > _EPS else 0.0

    meter = measure_loudness(arr, sr_f, oversample=4)
    sharp_ratio = sharp_p / total_p
    rumble_ratio = rumble_p / total_p

    recommendations: list[str] = []
    if sharp_ratio > 0.45:
        recommendations.append("Reduce high-frequency (>4 kHz) energy for longer listening comfort.")
    if rumble_ratio > 0.55:
        recommendations.append("High-pass sub-80 Hz rumble gently to prevent ear fatigue on small speakers.")
    if meter["crest_factor_db"] > 22.0:
        recommendations.append("Peak transients are sharp relative to average bed; consider softer dynamics.")

    if sharp_ratio > 0.55 or meter["true_peak_dbtp"] > -1.0:
        comfort = "fatiguing"
    elif sharp_ratio > 0.35 or rumble_ratio > 0.55 or meter["crest_factor_db"] > 22.0:
        comfort = "moderate"
    else:
        comfort = "comfortable"

    cat_shares: dict[str, float] = {}
    if category_energies:
        tot_cat = sum(max(0.0, float(v)) for v in category_energies.values())
        for cat in ("geophony", "biophony", "anthrophony"):
            cat_shares[cat] = (float(category_energies.get(cat, 0.0)) / tot_cat) if tot_cat > _EPS else 0.0

    return {
        "ndsi": float(np.clip(ndsi, -1.0, 1.0)),
        "band_ratios": {
            "geophony_20_1000hz": geo_p / total_p,
            "anthrophony_1k_2khz": anthro_p / total_p,
            "biophony_2k_8khz": bio_p / total_p,
            "air_8k_plus": air_p / total_p,
            "sharpness_4k_plus": sharp_ratio,
            "low_rumble_sub_80hz": rumble_ratio,
        },
        "category_shares": cat_shares,
        "comfort": {
            "rating": comfort,
            "integrated_lufs": meter["integrated_lufs"],
            "true_peak_dbtp": meter["true_peak_dbtp"],
            "rms_dbfs": meter["rms_dbfs"],
            "crest_factor_db": meter["crest_factor_db"],
            "recommendations": recommendations,
        },
    }


def _build_automation_envelope(
    n: int,
    sr: float,
    emitter: str,
    spec: Mapping[str, Any],
    layer: Mapping[str, Any],
) -> np.ndarray:
    """Compute smooth circadian/weather/keyframe gain automation envelope of length ``n``."""
    t = np.arange(n, dtype=np.float64) / sr
    dur = n / sr
    env = np.ones(n, dtype=np.float64)

    # Circadian crossfade (e.g. {"from": "dawn", "to": "night"} or "night").
    circ = spec.get("circadian")
    if isinstance(circ, str) and circ.lower() in _CIRCADIAN_WEIGHTS:
        env *= _CIRCADIAN_WEIGHTS[circ.lower()].get(emitter, 1.0)
    elif isinstance(circ, Mapping):
        w0 = _CIRCADIAN_WEIGHTS.get(str(circ.get("from", "day")).lower(), {}).get(emitter, 1.0)
        w1 = _CIRCADIAN_WEIGHTS.get(str(circ.get("to", "night")).lower(), {}).get(emitter, 1.0)
        u = np.clip(t / max(dur, _EPS), 0.0, 1.0)
        env *= w0 + (w1 - w0) * (0.5 - 0.5 * np.cos(math.pi * u))

    # Weather crossfade (e.g. {"from": "clear", "to": "storm"}).
    weather = spec.get("weather")
    if isinstance(weather, str) and weather.lower() in _WEATHER_WEIGHTS:
        env *= _WEATHER_WEIGHTS[weather.lower()].get(emitter, 1.0)
    elif isinstance(weather, Mapping):
        w0 = _WEATHER_WEIGHTS.get(str(weather.get("from", "clear")).lower(), {}).get(emitter, 1.0)
        w1 = _WEATHER_WEIGHTS.get(str(weather.get("to", "storm")).lower(), {}).get(emitter, 1.0)
        u = np.clip(t / max(dur, _EPS), 0.0, 1.0)
        env *= w0 + (w1 - w0) * (0.5 - 0.5 * np.cos(math.pi * u))

    # Explicit per-emitter keyframes (either global automation or layer.keyframes).
    kfs = layer.get("keyframes")
    if not kfs and isinstance(spec.get("automation"), Mapping):
        kfs = spec["automation"].get(emitter)
    if kfs:
        pts = sorted(((float(p["t_s"]), float(p["gain"])) for p in kfs), key=lambda z: z[0])
        xs = np.array([p[0] for p in pts], dtype=np.float64)
        ys = np.array([p[1] for p in pts], dtype=np.float64)
        env *= np.interp(t, xs, ys)
    return env


def process_soundscape(spec: Mapping[str, Any]) -> tuple[np.ndarray, int, dict[str, Any]]:
    """Compose a stereo environmental soundscape with spatial motion, seamless loop, and NDSI report."""
    sr = int(round(float(spec.get("sr", 48000))))
    bit_depth = int(spec.get("bit_depth", 24))
    dur_s = max(0.5, float(spec.get("duration_s", 4.0)))
    seed = int(spec.get("seed", 0))
    loop_seamless = bool(spec.get("loop_seamless", True))
    xfade_s = float(spec.get("crossfade_s", min(0.8, 0.2 * dur_s))) if loop_seamless else 0.0

    target_n = max(64, int(round(dur_s * sr)))
    xfade_n = max(0, int(round(xfade_s * sr))) if loop_seamless else 0
    gen_n = target_n + xfade_n

    layers = list(spec.get("layers", []))
    if not layers:
        layers = [
            {"emitter": "wind", "gain_db": -14.0, "azimuth_deg": -25.0, "distance_m": 4.0},
            {"emitter": "birds", "gain_db": -12.0, "azimuth_deg": 35.0, "distance_m": 6.0},
            {"emitter": "room_tone", "gain_db": -22.0, "azimuth_deg": 0.0, "distance_m": 1.0},
        ]

    mix = np.zeros((gen_n, 2), dtype=np.float64)
    category_energies: dict[str, float] = {"geophony": 0.0, "biophony": 0.0, "anthrophony": 0.0}
    layer_reports: list[dict[str, Any]] = []
    doppler_reports: list[dict[str, Any]] = []

    for idx, layer in enumerate(layers):
        emitter = str(layer.get("emitter", "")).lower().strip()
        rng = np.random.default_rng(seed + (idx + 1) * 997)
        mono = _synthesize_emitter(emitter, gen_n, float(sr), rng, layer)
        env = _build_automation_envelope(gen_n, float(sr), emitter, spec, layer)
        mono = mono * env * _db_to_lin(float(layer.get("gain_db", -6.0)))

        if isinstance(layer.get("doppler"), Mapping):
            dp = layer["doppler"]
            stereo, d_info = apply_doppler_passby(
                mono,
                float(sr),
                speed_mps=float(dp.get("speed_mps", 22.0)),
                closest_distance_m=float(dp.get("closest_distance_m", 5.0)),
                pass_time_s=float(dp["pass_time_s"]) if dp.get("pass_time_s") is not None else None,
            )
            d_info["emitter"] = emitter
            doppler_reports.append(d_info)
        else:
            az = float(layer["azimuth_deg"]) if "azimuth_deg" in layer else _resolve_pan(layer.get("pan", 0.0)) * 90.0
            dist_m = float(layer.get("distance_m", 1.0))
            stereo = binaural_itd_ild_pan(mono, float(sr), az, distance_m=dist_m)

        mix += stereo
        cat = _EMITTER_CATEGORY.get(emitter)
        if cat:
            category_energies[cat] += float(np.mean(stereo ** 2))
        layer_reports.append({
            "emitter": emitter,
            "category": cat or "custom",
            "rms_dbfs": _lin_to_db(float(np.sqrt(np.mean(stereo ** 2))), floor_db=-180.0),
        })

    if loop_seamless and xfade_n >= 4:
        mix, loop_info = apply_seamless_loop_wrap(mix, float(sr), crossfade_s=xfade_s)
    else:
        step_diffs = np.max(np.abs(np.diff(mix, axis=0)), axis=1) if mix.shape[0] > 1 else np.zeros(1)
        boundary_jump = float(np.max(np.abs(mix[0] - mix[-1]))) if mix.shape[0] > 1 else 0.0
        loop_info = {
            "loop_seamless": False,
            "crossfade_s": 0.0,
            "boundary_jump": boundary_jump,
            "boundary_jump_dbfs": _lin_to_db(boundary_jump, floor_db=-180.0),
            "median_sample_step": float(np.median(step_diffs)),
            "max_interior_step": float(np.max(step_diffs)),
        }

    # Normalize & limit cyclically so seamless loop wrap stays continuous!
    safe_ceil = min(float(spec.get("ceiling_dbtp", -1.0)), -1.0)
    if bool(spec.get("normalize", True)):
        target_lufs = float(spec.get("target_lufs", -20.0))
        mix = normalize_loudness_and_limit(mix, float(sr), target_lufs=target_lufs, ceiling_dbtp=safe_ceil, cyclic=loop_seamless)
    else:
        mix = true_peak_limit(mix, float(sr), ceiling_dbtp=safe_ceil, cyclic=loop_seamless)

    # Recompute exact loop continuity after normalization/limiting.
    if mix.shape[0] > 1:
        step_diffs = np.max(np.abs(np.diff(mix, axis=0)), axis=1)
        loop_info["boundary_jump"] = float(np.max(np.abs(mix[0] - mix[-1])))
        loop_info["boundary_jump_dbfs"] = _lin_to_db(loop_info["boundary_jump"], floor_db=-180.0)
        loop_info["median_sample_step"] = float(np.median(step_diffs))
        loop_info["max_interior_step"] = float(np.max(step_diffs))

    mix_q = quantize_pcm(mix, bit_depth=bit_depth)
    ecology = compute_acoustic_ecology_metrics(mix_q, float(sr), category_energies=category_energies)

    meta: dict[str, Any] = {
        "mode": "soundscape",
        "sample_rate": sr,
        "channels": 2,
        "frames": int(mix.shape[0]),
        "duration_s": mix.shape[0] / float(sr),
        "emitter_count": len(layer_reports),
        "emitters": [r["emitter"] for r in layer_reports],
        "layers": layer_reports,
        "doppler": doppler_reports,
        "loop": loop_info,
        "ecology": ecology,
        "bit_depth": bit_depth,
    }
    return mix, sr, meta


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint: ``audio_story_env.py <meme_fx|story_mix|soundscape> <spec.json> <out_dir>``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3 or args[0] not in CLI_MODES:
        print(f"usage: audio_story_env.py <{'|'.join(CLI_MODES)}> <spec.json> <out_dir>", file=sys.stderr)
        return 2

    mode, spec_arg, out_arg = args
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
        wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
        bit_depth = int(spec.get("bit_depth", 24))

        if mode == "meme_fx":
            audio, sr, report = process_meme_fx(spec, spec_dir)
            out_wav = write_wav(out_dir / wav_name, audio, sr, bit_depth=bit_depth)
        elif mode == "story_mix":
            audio, sr, compliance, report = process_story_mix(spec, spec_dir)
            out_wav = write_wav(out_dir / wav_name, audio, sr, bit_depth=bit_depth)
            _write_json(out_dir / "compliance.json", compliance)
            report["compliance_file"] = "compliance.json"
        else:
            audio, sr, report = process_soundscape(spec)
            out_wav = write_wav(out_dir / wav_name, audio, sr, bit_depth=bit_depth)

        report["wav"] = {
            "file": wav_name,
            "bit_depth": bit_depth,
            "bytes": int(out_wav.stat().st_size),
            "sha256": _sha256_file(out_wav),
        }
        _write_json(out_dir / "report.json", report)
    except Exception as exc:
        print(f"audio_story_env {mode} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
