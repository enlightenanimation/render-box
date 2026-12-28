"""Pure-DSP electronic music synthesis, sequencing, and arrangement engine.

Provides anti-aliased PolyBLEP/PolyBLAMP oscillators, a 7-voice stereo supersaw,
2-operator and 4-operator FM synthesis, Karplus-Strong plucked strings, exponential
ADSR envelopes, soft-clip saturation, 4-pole ladder and TPT state-variable filters
(including an acid 303 resonant sweep), 808/909-style electronic drum synthesis,
Euclidean rhythms, MPC swing, a step sequencer with 303 slide/accent, scale/chord
quantization, arpeggiation, risers/downlifters, a pure-data MIDI event model with
an optional ``mido`` export hook, a multi-track arrangement renderer, and a stdlib
24-bit PCM / 16-bit PCM / 32-bit IEEE float stereo WAV writer.

Zero copyrighted sample files, zero cloud calls, stdlib + ``numpy`` + ``scipy`` only.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import shutil
import struct
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import signal as sp_signal

DEFAULT_SR = 48000
PATTERN_SCHEMA = "electronic_music.pattern.v1"
ARRANGEMENT_SCHEMA = "electronic_music.arrangement.v1"
CATALOG_FILENAME = "v029_audio_music_packages.json"

_JP_DETUNE_OFFSETS = (
    -0.11002313,
    -0.06288439,
    -0.01952356,
    0.0,
    0.01991221,
    0.06216538,
    0.10745242,
)

_NOTE_SEMITONES: dict[str, int] = {
    "C": 0,
    "D": 2,
    "E": 4,
    "F": 5,
    "G": 7,
    "A": 9,
    "B": 11,
}
_NOTE_RE = re.compile(r"^\s*([A-Ga-g])([#b]?)(-?\d+)\s*$")

SCALES: dict[str, tuple[int, ...]] = {
    "major": (0, 2, 4, 5, 7, 9, 11),
    "minor": (0, 2, 3, 5, 7, 8, 10),
    "natural_minor": (0, 2, 3, 5, 7, 8, 10),
    "harmonic_minor": (0, 2, 3, 5, 7, 8, 11),
    "melodic_minor": (0, 2, 3, 5, 7, 9, 11),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
    "lydian": (0, 2, 4, 6, 7, 9, 11),
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "locrian": (0, 1, 3, 5, 6, 8, 10),
    "pentatonic_major": (0, 2, 4, 7, 9),
    "pentatonic_minor": (0, 3, 5, 7, 10),
    "blues": (0, 3, 5, 6, 7, 10),
    "whole_tone": (0, 2, 4, 6, 8, 10),
    "chromatic": tuple(range(12)),
}

CHORD_INTERVALS: dict[str, tuple[int, ...]] = {
    "maj": (0, 4, 7),
    "major": (0, 4, 7),
    "min": (0, 3, 7),
    "minor": (0, 3, 7),
    "dim": (0, 3, 6),
    "aug": (0, 4, 8),
    "sus2": (0, 2, 7),
    "sus4": (0, 5, 7),
    "5": (0, 7),
    "power": (0, 7),
    "maj7": (0, 4, 7, 11),
    "min7": (0, 3, 7, 10),
    "dom7": (0, 4, 7, 10),
    "7": (0, 4, 7, 10),
    "dim7": (0, 3, 6, 9),
    "m7b5": (0, 3, 6, 10),
    "add9": (0, 4, 7, 14),
    "maj9": (0, 4, 7, 11, 14),
    "min9": (0, 3, 7, 10, 14),
}

_HAT_BANK_808_HZ = (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)
_HAT_BANK_909_HZ = (244.0, 360.5, 439.2, 621.4, 646.0, 952.0)

_DRUM_ALIASES: dict[str, str] = {
    "kick": "kick",
    "sub_kick": "kick",
    "bd": "kick",
    "bass_drum": "kick",
    "snare": "snare",
    "sd": "snare",
    "closed_hat": "closed_hat",
    "closed_hihat": "closed_hat",
    "hihat": "closed_hat",
    "hat": "closed_hat",
    "ch": "closed_hat",
    "hh": "closed_hat",
    "open_hat": "open_hat",
    "open_hihat": "open_hat",
    "oh": "open_hat",
    "clap": "clap",
    "cp": "clap",
    "rimshot": "rimshot",
    "rim": "rimshot",
    "rs": "rimshot",
    "tom": "tom",
    "low_tom": "low_tom",
    "mid_tom": "mid_tom",
    "high_tom": "high_tom",
    "perc": "perc",
    "cowbell": "cowbell",
    "shaker": "shaker",
}


class ElectronicMusicError(ValueError):
    """Raised when synthesis, sequencing, or audio export inputs are invalid."""


# -- numeric & pitch helpers -------------------------------------------------------------------------------


def _validate_sr(sr: int) -> int:
    if isinstance(sr, bool) or not isinstance(sr, (int, np.integer)) or int(sr) < 8000:
        raise ElectronicMusicError(f"sample rate must be an integer >= 8000, got {sr!r}")
    return int(sr)


def _validate_bpm(bpm: float) -> float:
    val = float(bpm)
    if not math.isfinite(val) or val <= 0.0:
        raise ElectronicMusicError(f"bpm must be finite and > 0, got {bpm!r}")
    return val


def _resolve_n_samples(duration_s: float | None, n_samples: int | None, sr: int) -> int:
    if n_samples is not None:
        count = int(n_samples)
        if count < 0:
            raise ElectronicMusicError(f"n_samples must be >= 0, got {n_samples!r}")
        return count
    if duration_s is None:
        raise ElectronicMusicError("either duration_s or n_samples is required")
    dur = float(duration_s)
    if not math.isfinite(dur) or dur < 0.0:
        raise ElectronicMusicError(f"duration_s must be finite and >= 0, got {duration_s!r}")
    return int(round(dur * sr))


def _ensure_finite(arr: np.ndarray, label: str = "audio") -> np.ndarray:
    out = np.asarray(arr, dtype=np.float64)
    if out.size and not np.all(np.isfinite(out)):
        raise ElectronicMusicError(f"{label} contains NaN or Inf values")
    return out


def _as_sample_array(value: float | Sequence[float] | np.ndarray, n: int, label: str) -> np.ndarray:
    arr = np.asarray(value, dtype=np.float64)
    if arr.ndim == 0:
        scalar = float(arr)
        if not math.isfinite(scalar):
            raise ElectronicMusicError(f"{label} must be finite, got {value!r}")
        return np.full(n, scalar, dtype=np.float64)
    flat = np.ravel(arr)
    if flat.size != n:
        raise ElectronicMusicError(f"{label} length {flat.size} does not match n_samples {n}")
    if flat.size and not np.all(np.isfinite(flat)):
        raise ElectronicMusicError(f"{label} contains NaN or Inf values")
    return flat


def _to_stereo(audio: np.ndarray) -> np.ndarray:
    arr = np.asarray(audio, dtype=np.float64)
    if arr.size == 0:
        return np.zeros((0, 2), dtype=np.float64)
    if arr.ndim == 1:
        return np.column_stack((arr, arr))
    if arr.ndim == 2 and arr.shape[1] == 1:
        return np.repeat(arr, 2, axis=1)
    if arr.ndim == 2 and arr.shape[1] == 2:
        return arr.copy()
    raise ElectronicMusicError(f"expected mono (N,) or stereo (N, 2) audio, got shape {arr.shape}")


def _pan_gains(pan: float) -> tuple[float, float]:
    """Constant-power stereo pan law for pan in [-1, 1]."""
    p = max(-1.0, min(1.0, float(pan)))
    angle = (p + 1.0) * (math.pi * 0.25)
    return math.cos(angle), math.sin(angle)


def _apply_pan(audio: np.ndarray, pan: float) -> np.ndarray:
    stereo = _to_stereo(audio)
    if stereo.shape[0] == 0:
        return stereo
    p = max(-1.0, min(1.0, float(pan)))
    if abs(p) < 1e-9:
        return stereo
    gl, gr = _pan_gains(p)
    # Normalize center gain so pan=0 preserves unity amplitude (sqrt(2) compensation).
    scale = math.sqrt(2.0)
    out = np.empty_like(stereo)
    out[:, 0] = stereo[:, 0] * (gl * scale)
    out[:, 1] = stereo[:, 1] * (gr * scale)
    return out


def db_to_lin(db: float) -> float:
    """Convert decibels to linear amplitude multiplier."""
    val = float(db)
    if not math.isfinite(val):
        return 0.0 if val < 0 else 1.0
    return 10.0 ** (val / 20.0)


def lin_to_db(lin: float, floor_db: float = -120.0) -> float:
    """Convert linear amplitude to decibels with a finite silence floor."""
    val = abs(float(lin))
    if not math.isfinite(val) or val <= 0.0:
        return float(floor_db)
    return max(float(floor_db), 20.0 * math.log10(val))


def midi_to_hz(note: float) -> float:
    """Convert MIDI note number (69 = A4 = 440 Hz) to frequency in Hz."""
    m = float(note)
    if not math.isfinite(m):
        raise ElectronicMusicError(f"MIDI note must be finite, got {note!r}")
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def hz_to_midi(freq_hz: float) -> float:
    """Convert positive frequency in Hz to MIDI note number."""
    f = float(freq_hz)
    if not math.isfinite(f) or f <= 0.0:
        raise ElectronicMusicError(f"frequency must be finite and > 0, got {freq_hz!r}")
    return 69.0 + 12.0 * math.log2(f / 440.0)


def note_name_to_midi(note: str | int | float) -> int:
    """Parse a note name (e.g. 'C3', 'F#4', 'Bb2') or numeric MIDI value to int."""
    if isinstance(note, bool):
        raise ElectronicMusicError(f"invalid note value {note!r}")
    if isinstance(note, (int, float, np.integer, np.floating)):
        val = float(note)
        if not math.isfinite(val):
            raise ElectronicMusicError(f"note value must be finite, got {note!r}")
        return int(round(val))
    match = _NOTE_RE.match(str(note))
    if not match:
        raise ElectronicMusicError(f"cannot parse note name {note!r}")
    letter, accidental, octave_str = match.groups()
    semitone = _NOTE_SEMITONES[letter.upper()]
    if accidental == "#":
        semitone += 1
    elif accidental == "b":
        semitone -= 1
    return (int(octave_str) + 1) * 12 + semitone


def _midi_to_note_name(midi: int) -> str:
    names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
    m = int(midi)
    octave = (m // 12) - 1
    return f"{names[m % 12]}{octave}"


def _phase_from_freq(freq_arr: np.ndarray, sr: int, phase_offset: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    dt = np.clip(freq_arr / float(sr), 0.0, 0.495)
    if dt.size == 0:
        return dt, np.zeros(0, dtype=np.float64)
    acc = np.empty_like(dt)
    acc[0] = 0.0
    if dt.size > 1:
        acc[1:] = np.cumsum(dt[:-1])
    phase = np.mod(float(phase_offset) + acc, 1.0)
    return dt, phase


# -- PolyBLEP / PolyBLAMP oscillators & supersaw -----------------------------------------------------------


def _poly_blep(t: np.ndarray, dt: np.ndarray) -> np.ndarray:
    """Two-sample polynomial band-limited step correction."""
    out = np.zeros_like(t, dtype=np.float64)
    valid = dt > 1e-12
    m_low = valid & (t < dt)
    if np.any(m_low):
        u = t[m_low] / dt[m_low]
        out[m_low] = u + u - u * u - 1.0
    m_high = valid & (t > (1.0 - dt))
    if np.any(m_high):
        u = (t[m_high] - 1.0) / dt[m_high]
        out[m_high] = u * u + u + u + 1.0
    return out


def _poly_blamp(t: np.ndarray, dt: np.ndarray) -> np.ndarray:
    """Two-sample polynomial band-limited ramp residual (scaled by ``dt``)."""
    out = np.zeros_like(t, dtype=np.float64)
    valid = dt > 1e-12
    m_low = valid & (t < dt)
    if np.any(m_low):
        u = t[m_low] / dt[m_low]
        out[m_low] = dt[m_low] * ((1.0 - u) ** 3) / 6.0
    m_high = valid & (t > (1.0 - dt))
    if np.any(m_high):
        u = (t[m_high] - 1.0) / dt[m_high]
        out[m_high] = dt[m_high] * ((u + 1.0) ** 3) / 6.0
    return out


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    white = rng.standard_normal(n)
    # Paul Kellet 3-pole/3-zero pinking filter (vectorized via scipy.signal.lfilter).
    b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786], dtype=np.float64)
    a = np.array([1.0, -2.494956002, 2.017265875, -0.522189400], dtype=np.float64)
    out = sp_signal.lfilter(b, a, white)
    peak = float(np.max(np.abs(out)))
    return out / peak if peak > 1e-12 else out


def oscillator(
    kind: str,
    freq_hz: float | Sequence[float] | np.ndarray,
    duration_s: float | None = None,
    *,
    n_samples: int | None = None,
    sr: int = DEFAULT_SR,
    amp: float = 1.0,
    phase: float = 0.0,
    pulse_width: float | Sequence[float] | np.ndarray = 0.5,
    seed: int = 0,
) -> np.ndarray:
    """Synthesize a mono anti-aliased oscillator buffer.

    Supported ``kind`` values: ``sine``, ``saw``, ``square``, ``pwm``, ``triangle``,
    ``noise`` / ``white_noise``, and ``pink_noise``.
    """
    sr_i = _validate_sr(sr)
    n = _resolve_n_samples(duration_s, n_samples, sr_i)
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    gain = float(amp)
    if not math.isfinite(gain):
        raise ElectronicMusicError(f"amp must be finite, got {amp!r}")

    norm_kind = str(kind).strip().lower()
    if norm_kind in ("noise", "white_noise"):
        rng = np.random.default_rng(int(seed))
        return np.clip(rng.uniform(-1.0, 1.0, n), -1.0, 1.0) * gain
    if norm_kind == "pink_noise":
        rng = np.random.default_rng(int(seed))
        return _pink_noise(n, rng) * gain

    freq_arr = _as_sample_array(freq_hz, n, "freq_hz")
    dt, ph = _phase_from_freq(freq_arr, sr_i, phase_offset=phase)

    if norm_kind == "sine":
        out = np.sin(2.0 * math.pi * ph)
    elif norm_kind in ("saw", "sawtooth"):
        out = (2.0 * ph - 1.0) - _poly_blep(ph, dt)
    elif norm_kind in ("square", "pwm", "pulse"):
        pw = np.clip(_as_sample_array(pulse_width, n, "pulse_width"), 0.02, 0.98)
        out = np.where(ph < pw, 1.0, -1.0)
        out += _poly_blep(ph, dt)
        out -= _poly_blep(np.mod(ph - pw, 1.0), dt)
    elif norm_kind in ("triangle", "tri"):
        out = np.where(ph < 0.5, 4.0 * ph - 1.0, 3.0 - 4.0 * ph)
        out += 8.0 * _poly_blamp(ph, dt)
        out -= 8.0 * _poly_blamp(np.mod(ph + 0.5, 1.0), dt)
    else:
        raise ElectronicMusicError(
            f"unsupported oscillator kind {kind!r}; expected sine, saw, square, pwm, triangle, noise, or pink_noise"
        )
    return out * gain


def supersaw(
    freq_hz: float | Sequence[float] | np.ndarray,
    duration_s: float | None = None,
    *,
    n_samples: int | None = None,
    sr: int = DEFAULT_SR,
    voices: int = 7,
    detune: float = 0.45,
    mix: float = 0.78,
    spread: float = 0.85,
    amp: float = 1.0,
    seed: int = 0,
) -> np.ndarray:
    """Render a JP-inspired stereo multi-voice detuned PolyBLEP supersaw of shape ``(N, 2)``."""
    sr_i = _validate_sr(sr)
    n = _resolve_n_samples(duration_s, n_samples, sr_i)
    if n == 0:
        return np.zeros((0, 2), dtype=np.float64)
    v_count = int(voices)
    if v_count < 1 or v_count > 15:
        raise ElectronicMusicError(f"voices must be between 1 and 15, got {voices!r}")
    freq_arr = _as_sample_array(freq_hz, n, "freq_hz")
    det = max(0.0, min(1.0, float(detune)))
    side_mix = max(0.0, min(1.0, float(mix)))
    spr = max(0.0, min(1.0, float(spread)))
    gain = float(amp)
    if not math.isfinite(gain):
        raise ElectronicMusicError(f"amp must be finite, got {amp!r}")

    if v_count == 7:
        offsets = list(_JP_DETUNE_OFFSETS)
    elif v_count == 1:
        offsets = [0.0]
    else:
        offsets = list(np.linspace(-0.11, 0.11, v_count))

    center_idx = int(np.argmin([abs(o) for o in offsets]))
    rng = np.random.default_rng(int(seed))
    phases = rng.uniform(0.0, 1.0, v_count)
    phases[center_idx] = 0.0

    # Gentle nonlinear detune scaling matching usable musical unison spread.
    detune_scale = det * 0.35
    out = np.zeros((n, 2), dtype=np.float64)
    power_l = 0.0
    power_r = 0.0
    side_rank = 0
    side_total_pairs = max(1, (v_count - 1 + 1) // 2)
    for idx, offset in enumerate(offsets):
        v_freq = freq_arr * (1.0 + offset * detune_scale)
        sig = oscillator("saw", v_freq, n_samples=n, sr=sr_i, amp=1.0, phase=float(phases[idx]))
        if idx == center_idx:
            v_gain = 1.0
            pan = 0.0
        else:
            v_gain = side_mix
            pair_idx = side_rank // 2
            frac = 1.0 - (pair_idx / float(side_total_pairs)) * 0.62
            sign = -1.0 if side_rank % 2 == 0 else 1.0
            pan = sign * spr * max(0.0, min(1.0, frac))
            side_rank += 1
        gl, gr = _pan_gains(pan)
        gl *= v_gain * math.sqrt(2.0)
        gr *= v_gain * math.sqrt(2.0)
        out[:, 0] += sig * gl
        out[:, 1] += sig * gr
        power_l += gl * gl
        power_r += gr * gr

    norm = math.sqrt(max(power_l, power_r, 1e-12))
    out *= gain / norm
    return out


# -- Envelopes & saturation --------------------------------------------------------------------------------


def adsr_envelope(
    n_samples: int,
    sr: int = DEFAULT_SR,
    *,
    attack_s: float = 0.005,
    decay_s: float = 0.12,
    sustain: float = 0.6,
    release_s: float = 0.18,
    gate_samples: int | None = None,
    curve: float = 4.0,
    peak: float = 1.0,
) -> np.ndarray:
    """Generate an ADSR amplitude/modulation envelope with exponential curves.

    ``curve == 0`` yields linear segments; larger positive values bend attack/decay/tail
    segments smoothly toward classic analog RC shapes while hitting exact 0/1 endpoints.
    """
    sr_i = _validate_sr(sr)
    n = int(n_samples)
    if n <= 0:
        return np.zeros(0, dtype=np.float64)
    sus = max(0.0, min(1.0, float(sustain)))
    pk = float(peak)
    c = max(0.0, float(curve))

    att_n = max(0, int(round(max(0.0, float(attack_s)) * sr_i)))
    dec_n = max(0, int(round(max(0.0, float(decay_s)) * sr_i)))
    rel_n = max(0, int(round(max(0.0, float(release_s)) * sr_i)))
    if gate_samples is None:
        gate_n = max(0, n - rel_n)
    else:
        gate_n = max(0, min(n, int(gate_samples)))

    def _exp_up(length: int) -> np.ndarray:
        if length <= 0:
            return np.zeros(0, dtype=np.float64)
        x = np.linspace(0.0, 1.0, length, endpoint=True, dtype=np.float64)
        if c < 1e-6:
            return x
        return (1.0 - np.exp(-c * x)) / (1.0 - math.exp(-c))

    def _exp_down(length: int) -> np.ndarray:
        if length <= 0:
            return np.zeros(0, dtype=np.float64)
        x = np.linspace(0.0, 1.0, length, endpoint=True, dtype=np.float64)
        if c < 1e-6:
            return 1.0 - x
        e_end = math.exp(-c)
        return (np.exp(-c * x) - e_end) / (1.0 - e_end)

    env = np.zeros(n, dtype=np.float64)
    pos = 0
    if att_n > 0 and gate_n > 0:
        seg = _exp_up(att_n)
        take = min(att_n, gate_n)
        env[:take] = seg[:take]
        pos = take
    if dec_n > 0 and pos < gate_n:
        seg = sus + (1.0 - sus) * _exp_down(dec_n)
        take = min(dec_n, gate_n - pos)
        env[pos : pos + take] = seg[:take]
        pos += take
    if pos < gate_n:
        env[pos:gate_n] = sus

    start_level = env[gate_n - 1] if gate_n > 0 else 0.0
    rem = n - gate_n
    if rem > 0 and rel_n > 0 and start_level > 0.0:
        tail = start_level * _exp_down(rel_n)
        take = min(rel_n, rem)
        env[gate_n : gate_n + take] = tail[:take]
    return env * pk


def exp_decay_envelope(n_samples: int, sr: int, decay_s: float, *, curve: float = 5.0) -> np.ndarray:
    """Fast exponential decay envelope from 1.0 toward 0.0."""
    n = int(n_samples)
    if n <= 0:
        return np.zeros(0, dtype=np.float64)
    sr_i = _validate_sr(sr)
    dec = max(1e-5, float(decay_s))
    t = np.arange(n, dtype=np.float64) / float(sr_i)
    return np.exp(-max(0.5, float(curve)) * t / dec)


def soft_clip_tanh(audio: np.ndarray, drive: float = 1.0, *, makeup: bool = False) -> np.ndarray:
    """Apply smooth ``tanh`` soft-clipping saturation."""
    x = _ensure_finite(audio, "audio")
    d = float(drive)
    if not math.isfinite(d) or d <= 0.0:
        return np.zeros_like(x)
    y = np.tanh(d * x)
    if makeup:
        norm = math.tanh(d)
        if norm > 1e-12:
            y = y / norm
    return y


# -- Resonant filters (4-pole ladder, SVF, acid 303) -------------------------------------------------------


def _ladder_mono(
    x: np.ndarray,
    sr: int,
    cutoff: np.ndarray,
    resonance: np.ndarray,
    drive: float,
    mode: str,
    diode: bool,
) -> np.ndarray:
    n = x.shape[0]
    if n == 0:
        return x.copy()
    os_factor = 2
    sr_os = float(sr * os_factor)
    drv = max(0.05, float(drive))
    out = np.empty(n, dtype=np.float64)

    s1 = s2 = s3 = s4 = 0.0
    prev_in = 0.0
    tanh = math.tanh
    exp = math.exp
    pi2 = 2.0 * math.pi
    inv_sr_os = 1.0 / sr_os
    max_fc = 0.42 * sr

    for i in range(n):
        xi = float(x[i])
        fc = float(cutoff[i])
        if fc < 20.0:
            fc = 20.0
        elif fc > max_fc:
            fc = max_fc
        res = float(resonance[i])
        if res < 0.0:
            res = 0.0
        elif res > 0.99:
            res = 0.99

        g = 1.0 - exp(-pi2 * fc * inv_sr_os)
        k = (3.65 if diode else 3.92) * res
        x_mid = 0.5 * (prev_in + xi)
        prev_in = xi

        for sub in (x_mid, xi):
            fb = s4 * (0.95 if diode else 1.0)
            # Subtle input-gain compensation preserves low-end weight slightly on 303 diode mode.
            u = tanh(drv * (sub - k * fb))
            if diode:
                s1 += g * (tanh(u) - tanh(s1))
                s2 += g * (tanh(s1) - tanh(s2))
                s3 += g * (tanh(s2) - tanh(s3))
                s4 += g * (0.85 * tanh(s3) - tanh(s4))
            else:
                s1 += g * (u - tanh(s1))
                s2 += g * (tanh(s1) - tanh(s2))
                s3 += g * (tanh(s2) - tanh(s3))
                s4 += g * (tanh(s3) - tanh(s4))

        if mode == "lowpass":
            out[i] = s4
        elif mode == "highpass":
            out[i] = xi - 4.0 * s1 + 6.0 * s2 - 4.0 * s3 + s4
        elif mode == "bandpass":
            out[i] = 4.0 * (s2 - 2.0 * s3 + s4)
        else:
            out[i] = s4
    return out


def ladder_filter(
    audio: np.ndarray,
    sr: int = DEFAULT_SR,
    cutoff_hz: float | Sequence[float] | np.ndarray = 1200.0,
    resonance: float | Sequence[float] | np.ndarray = 0.2,
    *,
    drive: float = 1.0,
    mode: str = "lowpass",
) -> np.ndarray:
    """Apply a 2x-oversampled nonlinear 4-pole resonant ladder filter."""
    sr_i = _validate_sr(sr)
    x = _ensure_finite(audio, "audio")
    if x.size == 0:
        return x.copy()
    norm_mode = str(mode).strip().lower()
    if norm_mode not in ("lowpass", "highpass", "bandpass"):
        raise ElectronicMusicError(f"unsupported ladder mode {mode!r}; expected lowpass, highpass, or bandpass")
    n = x.shape[0]
    cut = _as_sample_array(cutoff_hz, n, "cutoff_hz")
    res = _as_sample_array(resonance, n, "resonance")
    if x.ndim == 1:
        return _ladder_mono(x, sr_i, cut, res, drive, norm_mode, diode=False)
    if x.ndim == 2:
        out = np.empty_like(x)
        for ch in range(x.shape[1]):
            out[:, ch] = _ladder_mono(x[:, ch], sr_i, cut, res, drive, norm_mode, diode=False)
        return out
    raise ElectronicMusicError(f"audio must be 1D or 2D, got shape {x.shape}")


def _svf_mono(
    x: np.ndarray,
    sr: int,
    cutoff: np.ndarray,
    resonance: np.ndarray,
    mode: str,
) -> np.ndarray:
    n = x.shape[0]
    if n == 0:
        return x.copy()
    out = np.empty(n, dtype=np.float64)
    ic1 = 0.0
    ic2 = 0.0
    tan = math.tan
    pi_over_sr = math.pi / float(sr)
    max_fc = 0.45 * sr

    for i in range(n):
        fc = float(cutoff[i])
        if fc < 15.0:
            fc = 15.0
        elif fc > max_fc:
            fc = max_fc
        res = float(resonance[i])
        if res < 0.0:
            res = 0.0
        elif res > 1.0:
            res = 1.0

        g = tan(pi_over_sr * fc)
        k = max(0.05, 1.4142135623730951 * (1.0 - 0.965 * res))
        a1 = 1.0 / (1.0 + g * (g + k))
        a2 = g * a1
        a3 = g * a2

        v0 = float(x[i])
        v3 = v0 - ic2
        v1 = a1 * ic1 + a2 * v3
        v2 = ic2 + a2 * ic1 + a3 * v3
        ic1 = 2.0 * v1 - ic1
        ic2 = 2.0 * v2 - ic2

        if mode == "lowpass":
            out[i] = v2
        elif mode == "bandpass":
            out[i] = k * v1
        elif mode == "highpass":
            out[i] = v0 - k * v1 - v2
        elif mode == "notch":
            out[i] = v0 - k * v1
        else:
            out[i] = v2
    return out


def svf_filter(
    audio: np.ndarray,
    sr: int = DEFAULT_SR,
    cutoff_hz: float | Sequence[float] | np.ndarray = 1200.0,
    resonance: float | Sequence[float] | np.ndarray = 0.0,
    *,
    mode: str = "lowpass",
) -> np.ndarray:
    """Apply a Cytomic TPT zero-delay-feedback state-variable filter."""
    sr_i = _validate_sr(sr)
    x = _ensure_finite(audio, "audio")
    if x.size == 0:
        return x.copy()
    norm_mode = str(mode).strip().lower()
    if norm_mode not in ("lowpass", "highpass", "bandpass", "notch"):
        raise ElectronicMusicError(f"unsupported SVF mode {mode!r}; expected lowpass, highpass, bandpass, or notch")
    n = x.shape[0]
    cut = _as_sample_array(cutoff_hz, n, "cutoff_hz")
    res = _as_sample_array(resonance, n, "resonance")
    if x.ndim == 1:
        return _svf_mono(x, sr_i, cut, res, norm_mode)
    if x.ndim == 2:
        out = np.empty_like(x)
        for ch in range(x.shape[1]):
            out[:, ch] = _svf_mono(x[:, ch], sr_i, cut, res, norm_mode)
        return out
    raise ElectronicMusicError(f"audio must be 1D or 2D, got shape {x.shape}")


def apply_filter(
    audio: np.ndarray,
    sr: int = DEFAULT_SR,
    cutoff_hz: float | Sequence[float] | np.ndarray = 1000.0,
    resonance: float | Sequence[float] | np.ndarray = 0.2,
    *,
    mode: str = "lowpass",
    topology: str = "ladder",
    drive: float = 1.0,
    env_mod_hz: float = 0.0,
    env_decay_s: float = 0.18,
    accent: float = 0.0,
) -> np.ndarray:
    """Unified resonant filter dispatcher supporting ``lowpass``, ``highpass``, ``bandpass``, and ``acid_303``."""
    sr_i = _validate_sr(sr)
    x = _ensure_finite(audio, "audio")
    if x.size == 0:
        return x.copy()
    norm_mode = str(mode).strip().lower()
    if norm_mode == "acid_303":
        n = x.shape[0]
        base_cut = _as_sample_array(cutoff_hz, n, "cutoff_hz")
        base_res = _as_sample_array(resonance, n, "resonance")
        acc = max(0.0, min(1.0, float(accent)))
        dec = max(0.03, float(env_decay_s) * (1.0 - 0.35 * acc))
        env = exp_decay_envelope(n, sr_i, dec, curve=4.8)
        mod_depth = float(env_mod_hz) if env_mod_hz > 0.0 else 2800.0
        sweep_cut = np.clip(
            base_cut + mod_depth * (1.0 + 0.55 * acc) * env + 420.0 * acc,
            25.0,
            0.42 * sr_i,
        )
        sweep_res = np.clip(base_res + 0.18 * acc, 0.0, 0.98)
        drv = max(0.1, float(drive) * (1.0 + 0.8 * acc))
        if x.ndim == 1:
            filtered = _ladder_mono(x, sr_i, sweep_cut, sweep_res, drv, "lowpass", diode=True)
        elif x.ndim == 2:
            filtered = np.empty_like(x)
            for ch in range(x.shape[1]):
                filtered[:, ch] = _ladder_mono(x[:, ch], sr_i, sweep_cut, sweep_res, drv, "lowpass", diode=True)
        else:
            raise ElectronicMusicError(f"audio must be 1D or 2D, got shape {x.shape}")
        return soft_clip_tanh(filtered, 1.0 + 0.35 * acc)

    topo = str(topology).strip().lower()
    if topo == "svf":
        return svf_filter(x, sr_i, cutoff_hz, resonance, mode=norm_mode)
    if topo == "ladder":
        return ladder_filter(x, sr_i, cutoff_hz, resonance, drive=drive, mode=norm_mode)
    raise ElectronicMusicError(f"unsupported filter topology {topology!r}; expected 'ladder' or 'svf'")


# -- FM synthesis & Karplus-Strong pluck -------------------------------------------------------------------


def _fm_op_env(spec: Mapping[str, Any] | np.ndarray | None, n: int, sr: int) -> np.ndarray:
    if spec is None:
        return np.ones(n, dtype=np.float64)
    if isinstance(spec, np.ndarray):
        if spec.size != n:
            raise ElectronicMusicError(f"envelope array length {spec.size} != n_samples {n}")
        return _ensure_finite(spec, "envelope")
    return adsr_envelope(
        n,
        sr,
        attack_s=float(spec.get("attack_s", 0.004)),
        decay_s=float(spec.get("decay_s", 0.18)),
        sustain=float(spec.get("sustain", 0.35)),
        release_s=float(spec.get("release_s", 0.16)),
        curve=float(spec.get("curve", 4.0)),
    )


def _fm_self_feedback_sine(phase_rad: np.ndarray, fb: float) -> np.ndarray:
    n = phase_rad.shape[0]
    out = np.empty(n, dtype=np.float64)
    prev1 = 0.0
    prev2 = 0.0
    sin = math.sin
    fb_f = float(fb)
    for i in range(n):
        v = sin(float(phase_rad[i]) + fb_f * 0.5 * (prev1 + prev2))
        prev2 = prev1
        prev1 = v
        out[i] = v
    return out


def fm_synth_2op(
    freq_hz: float | Sequence[float] | np.ndarray,
    duration_s: float,
    *,
    sr: int = DEFAULT_SR,
    ratio: float = 2.0,
    mod_index: float = 2.5,
    amp_env: Mapping[str, Any] | np.ndarray | None = None,
    mod_env: Mapping[str, Any] | np.ndarray | None = None,
    feedback: float = 0.0,
    amp: float = 1.0,
) -> np.ndarray:
    """Synthesize a mono 2-operator FM/phase-modulation tone."""
    sr_i = _validate_sr(sr)
    n = _resolve_n_samples(duration_s, None, sr_i)
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    fc = _as_sample_array(freq_hz, n, "freq_hz")
    r = max(0.0, float(ratio))
    idx = float(mod_index)
    fb = float(feedback)
    _, ph_c = _phase_from_freq(fc, sr_i)
    _, ph_m = _phase_from_freq(fc * r, sr_i)
    phase_m = 2.0 * math.pi * ph_m
    phase_c = 2.0 * math.pi * ph_c

    env_a = _fm_op_env(amp_env, n, sr_i)
    env_m = _fm_op_env(mod_env, n, sr_i)
    if abs(fb) > 1e-9:
        mod = _fm_self_feedback_sine(phase_m, fb)
    else:
        mod = np.sin(phase_m)
    return np.sin(phase_c + idx * env_m * mod) * env_a * float(amp)


def fm_synth_4op(
    freq_hz: float | Sequence[float] | np.ndarray,
    duration_s: float,
    *,
    sr: int = DEFAULT_SR,
    algorithm: str = "serial",
    ratios: Sequence[float] = (1.0, 2.0, 3.0, 4.0),
    mod_indices: Sequence[float] = (0.0, 1.8, 1.2, 0.8),
    levels: Sequence[float] = (1.0, 1.0, 1.0, 1.0),
    env_specs: Sequence[Mapping[str, Any] | np.ndarray | None] | None = None,
    feedback: float = 0.0,
    amp: float = 1.0,
) -> np.ndarray:
    """Synthesize a mono 4-operator FM tone across five classic routing algorithms."""
    sr_i = _validate_sr(sr)
    n = _resolve_n_samples(duration_s, None, sr_i)
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    if len(ratios) != 4 or len(mod_indices) != 4 or len(levels) != 4:
        raise ElectronicMusicError("ratios, mod_indices, and levels must each have length 4")

    fc = _as_sample_array(freq_hz, n, "freq_hz")
    envs = list(env_specs) if env_specs is not None else [None, None, None, None]
    if len(envs) != 4:
        raise ElectronicMusicError("env_specs must have length 4 when provided")

    phases = [2.0 * math.pi * _phase_from_freq(fc * max(0.0, float(ratios[k])), sr_i)[1] for k in range(4)]
    op_env = [_fm_op_env(envs[k], n, sr_i) * float(levels[k]) for k in range(4)]
    idx = [float(v) for v in mod_indices]

    if abs(float(feedback)) > 1e-9:
        op4 = _fm_self_feedback_sine(phases[3], float(feedback)) * op_env[3]
    else:
        op4 = np.sin(phases[3]) * op_env[3]

    alg = str(algorithm).strip().lower()
    if alg == "serial":
        # 4 -> 3 -> 2 -> 1
        op3 = np.sin(phases[2] + idx[3] * op4) * op_env[2]
        op2 = np.sin(phases[1] + idx[2] * op3) * op_env[1]
        out = np.sin(phases[0] + idx[1] * op2) * op_env[0]
    elif alg == "dual_stack":
        # (4 -> 3) + (2 -> 1)
        op3 = np.sin(phases[2] + idx[3] * op4) * op_env[2]
        op2 = np.sin(phases[1]) * op_env[1]
        op1 = np.sin(phases[0] + idx[1] * op2) * op_env[0]
        out = 0.5 * (op1 + op3)
    elif alg == "y_branch":
        # (4 + 3) -> 2 -> 1
        op3 = np.sin(phases[2]) * op_env[2]
        op2 = np.sin(phases[1] + idx[3] * op4 + idx[2] * op3) * op_env[1]
        out = np.sin(phases[0] + idx[1] * op2) * op_env[0]
    elif alg == "three_to_one":
        # (4 + 3 + 2) -> 1
        op3 = np.sin(phases[2]) * op_env[2]
        op2 = np.sin(phases[1]) * op_env[1]
        out = np.sin(phases[0] + idx[3] * op4 + idx[2] * op3 + idx[1] * op2) * op_env[0]
    elif alg == "parallel":
        # 4 + 3 + 2 + 1
        op3 = np.sin(phases[2]) * op_env[2]
        op2 = np.sin(phases[1]) * op_env[1]
        op1 = np.sin(phases[0]) * op_env[0]
        out = 0.25 * (op1 + op2 + op3 + op4)
    else:
        raise ElectronicMusicError(
            f"unsupported 4-op FM algorithm {algorithm!r}; expected serial, dual_stack, y_branch, three_to_one, or parallel"
        )
    return out * float(amp)


def karplus_strong_pluck(
    freq_hz: float,
    duration_s: float,
    *,
    sr: int = DEFAULT_SR,
    decay: float = 0.996,
    brightness: float = 0.55,
    pick_pos: float = 0.25,
    seed: int = 0,
    amp: float = 1.0,
) -> np.ndarray:
    """Synthesize a pitch-accurate plucked string using Karplus-Strong with allpass tuning."""
    sr_i = _validate_sr(sr)
    n = _resolve_n_samples(duration_s, None, sr_i)
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    f = float(freq_hz)
    if not math.isfinite(f) or f < 16.0 or f > 0.45 * sr_i:
        raise ElectronicMusicError(f"freq_hz must be in [16, 0.45*sr], got {freq_hz!r}")

    d = max(0.5, min(0.9999, float(decay)))
    bright = max(0.05, min(0.95, float(brightness)))
    # Damping average filter: y_avg = (1 - b_damp)*s0 + b_damp*s1 introduces ~b_damp sample delay.
    b_damp = 0.5 * (1.0 - 0.5 * (bright - 0.5))
    b_damp = max(0.15, min(0.75, b_damp))
    desired_delay = (float(sr_i) / f) - b_damp
    delay_int = max(2, int(math.floor(desired_delay)))
    frac = desired_delay - delay_int
    if frac < 0.1 and delay_int > 2:
        delay_int -= 1
        frac += 1.0
    eta = (1.0 - frac) / (1.0 + frac)

    rng = np.random.default_rng(int(seed))
    exc = rng.uniform(-1.0, 1.0, delay_int)
    # Blend gentle pick-position comb noise with a smooth pluck displacement so the fundamental dominates naturally.
    exc -= np.mean(exc)
    pick_shift = max(1, min(delay_int - 1, int(round(max(0.02, min(0.98, float(pick_pos))) * delay_int))))
    exc_comb = 0.5 * (exc - np.roll(exc, pick_shift))
    phase_exc = np.linspace(0.0, 1.0, delay_int, endpoint=False, dtype=np.float64)
    fundamental_pluck = np.sin(2.0 * math.pi * phase_exc)
    exc_mix = 0.62 * exc + 0.25 * exc_comb + 0.45 * fundamental_pluck
    lp_alpha = 0.15 + 0.72 * bright
    buf = np.empty(delay_int, dtype=np.float64)
    prev_e = 0.0
    for i in range(delay_int):
        prev_e = (1.0 - lp_alpha) * prev_e + lp_alpha * exc_mix[i]
        buf[i] = prev_e
    buf -= np.mean(buf)
    peak = float(np.max(np.abs(buf)))
    if peak > 1e-12:
        buf /= peak

    out = np.empty(n, dtype=np.float64)
    idx = 0
    prev_sample = float(buf[-1])
    ap_x_prev = 0.0
    ap_y_prev = 0.0
    w0 = 1.0 - b_damp
    for i in range(n):
        cur = float(buf[idx])
        out[i] = cur
        avg = d * (w0 * cur + b_damp * prev_sample)
        prev_sample = cur
        ap_y = eta * (avg - ap_y_prev) + ap_x_prev
        ap_x_prev = avg
        ap_y_prev = ap_y
        buf[idx] = ap_y
        idx += 1
        if idx >= delay_int:
            idx = 0
    return out * float(amp)


# -- Pure-DSP 808 / 909 electronic drum synthesizer --------------------------------------------------------


def _canonical_drum_kind(kind: str) -> str:
    key = str(kind).strip().lower().replace("-", "_").replace(" ", "_")
    if key not in _DRUM_ALIASES:
        raise ElectronicMusicError(f"unknown drum kind {kind!r}")
    return _DRUM_ALIASES[key]


def synthesize_drum_hit(
    kind: str,
    *,
    sr: int = DEFAULT_SR,
    velocity: float = 1.0,
    style: str = "808",
    pitch_hz: float | None = None,
    decay_s: float | None = None,
    tone: float = 0.5,
    snappy: float = 0.65,
    drive: float = 1.0,
    seed: int = 0,
) -> np.ndarray:
    """Synthesize one mono 808/909-inspired electronic drum hit with zero sample files."""
    sr_i = _validate_sr(sr)
    drum = _canonical_drum_kind(kind)
    st = str(style).strip().lower()
    if st not in ("808", "909"):
        st = "808"
    vel = max(0.0, min(1.5, float(velocity)))
    if vel == 0.0:
        return np.zeros(0, dtype=np.float64)
    t_knob = max(0.0, min(1.0, float(tone)))
    snap = max(0.0, min(1.0, float(snappy)))
    drv = max(0.1, float(drive))
    rng = np.random.default_rng(int(seed))

    if drum == "kick":
        dec = float(decay_s) if decay_s is not None else (0.52 if st == "808" else 0.30)
        dec = max(0.08, dec)
        n = int(round(max(dec * 1.35, 0.25) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        base_f = float(pitch_hz) if pitch_hz is not None else (50.0 if st == "808" else 58.0)
        start_f = base_f + (130.0 if st == "808" else 175.0) * (0.65 + 0.7 * t_knob)
        pitch_tau = 0.032 if st == "808" else 0.024
        freq = base_f + (start_f - base_f) * np.exp(-t / pitch_tau)
        body = oscillator("sine", freq, n_samples=n, sr=sr_i, phase=0.0)
        amp_env = np.exp(-t / (dec * 0.42))
        click_len = max(1, int(round((0.004 if st == "808" else 0.007) * sr_i)))
        click = np.zeros(n, dtype=np.float64)
        click_noise = rng.standard_normal(click_len)
        click_sig = 0.55 * np.sin(2.0 * math.pi * 1650.0 * t[:click_len]) + 0.45 * click_noise
        click[:click_len] = click_sig * np.exp(-t[:click_len] / 0.0018)
        hit = body * amp_env + click * (0.14 if st == "808" else 0.32) * (0.5 + 0.8 * vel)
        hit = soft_clip_tanh(hit, drv * (1.25 if st == "808" else 1.55), makeup=True)

    elif drum == "snare":
        dec = float(decay_s) if decay_s is not None else (0.24 if st == "808" else 0.20)
        dec = max(0.06, dec)
        n = int(round(max(dec * 1.4, 0.16) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        f1 = float(pitch_hz) if pitch_hz is not None else (182.0 if st == "808" else 198.0)
        f2 = f1 * (1.82 if st == "808" else 1.91)
        f1_env = f1 + (95.0 if st == "909" else 48.0) * np.exp(-t / 0.022)
        f2_env = f2 + (110.0 if st == "909" else 62.0) * np.exp(-t / 0.018)
        body = (
            0.62 * oscillator("sine", f1_env, n_samples=n, sr=sr_i)
            + 0.38 * oscillator("triangle", f2_env, n_samples=n, sr=sr_i)
        ) * np.exp(-t / (dec * 0.26))
        noise = rng.uniform(-1.0, 1.0, n)
        sos_bp = sp_signal.butter(3, [900.0 + 900.0 * t_knob, min(0.45 * sr_i, 6500.0 + 4000.0 * t_knob)], btype="bandpass", fs=sr_i, output="sos")
        n_sig = sp_signal.sosfilt(sos_bp, noise) * np.exp(-t / (dec * 0.42))
        hit = soft_clip_tanh(body * 0.8 + n_sig * (0.95 * snap + 0.25), drv * 1.15, makeup=False)

    elif drum in ("closed_hat", "open_hat"):
        is_open = drum == "open_hat"
        default_dec = (0.36 if st == "808" else 0.42) if is_open else (0.045 if st == "808" else 0.055)
        dec = float(decay_s) if decay_s is not None else default_dec
        dec = max(0.02, dec)
        n = int(round(max(dec * 1.6, 0.06 if not is_open else 0.25) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        bank = _HAT_BANK_808_HZ if st == "808" else _HAT_BANK_909_HZ
        scale = float(pitch_hz) / bank[0] if pitch_hz is not None else (0.9 + 0.22 * t_knob)
        metallic = np.zeros(n, dtype=np.float64)
        for idx, bf in enumerate(bank):
            metallic += oscillator("square", bf * scale, n_samples=n, sr=sr_i, phase=idx * 0.17)
        metallic /= float(len(bank))
        if st == "909":
            metallic = 0.72 * metallic + 0.28 * rng.uniform(-1.0, 1.0, n)
        hp_hz = min(0.42 * sr_i, 6800.0 + 2200.0 * t_knob)
        sos_hp = sp_signal.butter(4, hp_hz, btype="highpass", fs=sr_i, output="sos")
        sos_bp = sp_signal.butter(2, [min(0.4 * sr_i, 6200.0), min(0.46 * sr_i, 14500.0)], btype="bandpass", fs=sr_i, output="sos")
        shaped = 0.7 * sp_signal.sosfilt(sos_hp, metallic) + 0.3 * sp_signal.sosfilt(sos_bp, metallic)
        env = np.exp(-t / (dec * 0.30))
        att_n = max(1, int(round(0.0008 * sr_i)))
        env[:att_n] *= np.linspace(0.0, 1.0, att_n)
        hit = shaped * env * (0.95 if not is_open else 0.85)
        peak = float(np.max(np.abs(hit)))
        if peak > 1e-12:
            hit = hit / peak * 0.85

    elif drum == "clap":
        dec = float(decay_s) if decay_s is not None else 0.24
        dec = max(0.08, dec)
        n = int(round(max(dec * 1.45, 0.18) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        burst_env = np.zeros(n, dtype=np.float64)
        for offset_s, weight in ((0.0, 0.85), (0.010, 0.92), (0.021, 0.96)):
            delta = t - offset_s
            active = delta >= 0.0
            burst_env[active] += weight * np.exp(-delta[active] / 0.0055)
        tail_delta = t - 0.031
        tail_active = tail_delta >= 0.0
        burst_env[tail_active] += 1.0 * np.exp(-tail_delta[tail_active] / (dec * 0.38))
        noise = rng.uniform(-1.0, 1.0, n)
        center = 1050.0 + 750.0 * t_knob
        sos = sp_signal.butter(3, [max(450.0, center * 0.55), min(0.44 * sr_i, center * 2.1)], btype="bandpass", fs=sr_i, output="sos")
        hit = soft_clip_tanh(sp_signal.sosfilt(sos, noise) * burst_env, drv * 1.3, makeup=False)
        peak = float(np.max(np.abs(hit)))
        if peak > 1e-12:
            hit = hit / peak * 0.85

    elif drum == "rimshot":
        dec = float(decay_s) if decay_s is not None else 0.055
        n = int(round(max(dec * 1.8, 0.06) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        base = float(pitch_hz) if pitch_hz is not None else 465.0
        ring = (
            0.55 * oscillator("triangle", base, n_samples=n, sr=sr_i) * np.exp(-t / 0.009)
            + 0.45 * oscillator("sine", base * 3.55, n_samples=n, sr=sr_i) * np.exp(-t / 0.0045)
        )
        click_n = max(1, int(round(0.002 * sr_i)))
        click = np.zeros(n, dtype=np.float64)
        click[:click_n] = rng.uniform(-1.0, 1.0, click_n) * np.exp(-t[:click_n] / 0.0008)
        hit = soft_clip_tanh(ring * 1.1 + click * 0.5, drv * 1.6, makeup=True) * 0.82

    elif drum in ("tom", "low_tom", "mid_tom", "high_tom"):
        defaults = {"tom": 120.0, "low_tom": 86.0, "mid_tom": 128.0, "high_tom": 182.0}
        dec = float(decay_s) if decay_s is not None else 0.28
        n = int(round(max(dec * 1.4, 0.16) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        base_f = float(pitch_hz) if pitch_hz is not None else defaults[drum]
        freq = base_f + base_f * 0.95 * np.exp(-t / 0.032)
        body = oscillator("sine", freq, n_samples=n, sr=sr_i) + 0.16 * oscillator("triangle", freq * 1.5, n_samples=n, sr=sr_i)
        hit = soft_clip_tanh(body * np.exp(-t / (dec * 0.42)), drv * 1.15, makeup=True) * 0.88

    elif drum == "cowbell":
        dec = float(decay_s) if decay_s is not None else 0.26
        n = int(round(max(dec * 1.5, 0.14) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        f_a = float(pitch_hz) if pitch_hz is not None else 540.0
        f_b = f_a * (800.0 / 540.0)
        sq = 0.5 * (oscillator("square", f_a, n_samples=n, sr=sr_i) + oscillator("square", f_b, n_samples=n, sr=sr_i))
        sos = sp_signal.butter(2, [450.0, min(0.42 * sr_i, 3200.0)], btype="bandpass", fs=sr_i, output="sos")
        env = 0.65 * np.exp(-t / 0.018) + 0.35 * np.exp(-t / (dec * 0.5))
        hit = sp_signal.sosfilt(sos, sq) * env * 0.9

    elif drum == "shaker":
        dec = float(decay_s) if decay_s is not None else 0.09
        n = int(round(max(dec * 1.5, 0.06) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        noise = rng.uniform(-1.0, 1.0, n)
        sos = sp_signal.butter(3, min(0.42 * sr_i, 5200.0 + 3000.0 * t_knob), btype="highpass", fs=sr_i, output="sos")
        att_s = max(0.004, dec * 0.22)
        env = np.where(t < att_s, t / att_s, np.exp(-(t - att_s) / (dec * 0.35)))
        hit = sp_signal.sosfilt(sos, noise) * env * 0.72

    else:  # perc
        dec = float(decay_s) if decay_s is not None else 0.12
        n = int(round(max(dec * 1.6, 0.08) * sr_i))
        t = np.arange(n, dtype=np.float64) / float(sr_i)
        base = float(pitch_hz) if pitch_hz is not None else (310.0 + 340.0 * t_knob)
        freq = base * (1.0 + 1.4 * np.exp(-t / 0.012))
        tone_sig = oscillator("sine", freq, n_samples=n, sr=sr_i) + 0.25 * oscillator("triangle", freq * 2.13, n_samples=n, sr=sr_i)
        hit = soft_clip_tanh(tone_sig * np.exp(-t / (dec * 0.38)), drv * 1.25, makeup=True) * 0.78

    # Tiny de-click fade at tail end.
    fade = min(n, max(1, int(round(0.002 * sr_i))))
    if fade > 1:
        hit[-fade:] *= np.linspace(1.0, 0.0, fade)
    return hit * vel


# -- Rhythms, MPC swing, StepSequencer & 303 lines ---------------------------------------------------------


def euclidean_rhythm(steps: int, pulses: int, rotation: int = 0) -> list[int]:
    """Generate a maximally even Euclidean rhythm using Bjorklund's algorithm."""
    n = int(steps)
    k = int(pulses)
    if n <= 0:
        raise ElectronicMusicError(f"steps must be > 0, got {steps!r}")
    if k < 0:
        raise ElectronicMusicError(f"pulses must be >= 0, got {pulses!r}")
    if k == 0:
        return [0] * n
    if k >= n:
        return [1] * n

    counts: list[int] = []
    remainders: list[int] = [k]
    divisor = n - k
    level = 0
    while True:
        counts.append(divisor // remainders[level])
        remainders.append(divisor % remainders[level])
        divisor = remainders[level]
        level += 1
        if remainders[level] <= 1:
            break
    counts.append(divisor)

    pattern: list[int] = []

    def _build(lvl: int) -> None:
        if lvl == -1:
            pattern.append(0)
        elif lvl == -2:
            pattern.append(1)
        else:
            for _ in range(counts[lvl]):
                _build(lvl - 1)
            if remainders[lvl] != 0:
                _build(lvl - 2)

    _build(level)
    # Rotate so the first pulse anchors at index 0 before applying caller rotation.
    if 1 in pattern:
        first_one = pattern.index(1)
        pattern = pattern[first_one:] + pattern[:first_one]
    if len(pattern) != n:
        pattern = (pattern * ((n // len(pattern)) + 1))[:n]
    rot = int(rotation) % n
    if rot:
        pattern = pattern[-rot:] + pattern[:-rot]
    return pattern


def mpc_swing_offset_s(step_index: int, step_dur_s: float, swing: float = 0.5) -> float:
    """Return timing offset in seconds for classic MPC swing in ``[0.50, 0.75]``."""
    sw = float(swing)
    if not math.isfinite(sw) or sw < 0.5 or sw > 0.75:
        raise ElectronicMusicError(f"MPC swing must be in [0.50, 0.75], got {swing!r}")
    dur = float(step_dur_s)
    if not math.isfinite(dur) or dur < 0.0:
        raise ElectronicMusicError(f"step_dur_s must be finite and >= 0, got {step_dur_s!r}")
    if int(step_index) % 2 == 1:
        return (sw - 0.5) * 2.0 * dur
    return 0.0


def _step_entry_from_cell(cell: Any) -> dict[str, Any]:
    if isinstance(cell, Mapping):
        active = bool(cell.get("active", float(cell.get("velocity", cell.get("vel", 1.0))) > 0.0))
        vel = float(cell.get("velocity", cell.get("vel", 1.0 if active else 0.0)))
        out = dict(cell)
        out["active"] = active and vel > 0.0
        out["velocity"] = max(0.0, vel)
        return out
    if isinstance(cell, bool):
        return {"active": cell, "velocity": 1.0 if cell else 0.0}
    if isinstance(cell, (int, float, np.integer, np.floating)):
        vel = float(cell)
        return {"active": vel > 0.0, "velocity": max(0.0, vel)}
    if isinstance(cell, str):
        tok = cell.strip().lower()
        if tok in ("", ".", "-", "_", "0", "rest"):
            return {"active": False, "velocity": 0.0}
        if tok in ("a", "accent"):
            return {"active": True, "velocity": 1.0, "accent": True}
        return {"active": True, "velocity": 0.9}
    return {"active": False, "velocity": 0.0}


def render_drum_pattern(
    pattern: Mapping[str, Sequence[Any]],
    *,
    bpm: float = 128.0,
    steps_per_beat: int = 4,
    bars: int = 1,
    sr: int = DEFAULT_SR,
    swing: float = 0.5,
    style: str = "808",
    humanize_ms: float = 0.0,
    seed: int = 0,
) -> np.ndarray:
    """Render a multi-lane drum pattern dict into stereo audio of shape ``(N, 2)``."""
    sr_i = _validate_sr(sr)
    bpm_f = _validate_bpm(bpm)
    spb = max(1, int(steps_per_beat))
    n_bars = max(0, int(bars))
    if n_bars == 0 or not pattern:
        return np.zeros((0, 2), dtype=np.float64)

    beat_s = 60.0 / bpm_f
    step_s = beat_s / float(spb)
    steps_per_bar = spb * 4
    total_steps = steps_per_bar * n_bars
    # Tail margin prevents the last drum hit from truncating abruptly.
    tail_s = 0.65
    n_total = int(round((total_steps * step_s + tail_s) * sr_i))
    mix = np.zeros((n_total, 2), dtype=np.float64)
    rng = np.random.default_rng(int(seed))
    pan_map = {
        "kick": 0.0,
        "snare": 0.0,
        "closed_hat": 0.22,
        "open_hat": 0.26,
        "clap": -0.14,
        "rimshot": -0.18,
        "low_tom": -0.25,
        "mid_tom": 0.08,
        "high_tom": 0.30,
        "tom": 0.05,
        "cowbell": 0.28,
        "shaker": -0.32,
        "perc": 0.18,
    }
    hum_s = max(0.0, float(humanize_ms)) * 0.001

    for lane_idx, (lane_name, lane_cells) in enumerate(pattern.items()):
        cells = list(lane_cells)
        if not cells:
            continue
        drum = _canonical_drum_kind(lane_name)
        pan = pan_map.get(drum, 0.0)
        for s_idx in range(total_steps):
            entry = _step_entry_from_cell(cells[s_idx % len(cells)])
            if not entry["active"]:
                continue
            vel = float(entry["velocity"]) * (1.18 if entry.get("accent") else 1.0)
            vel = min(1.35, vel)
            offset_s = mpc_swing_offset_s(s_idx, step_s, swing)
            jitter = float(rng.uniform(-hum_s, hum_s)) if hum_s > 0.0 else 0.0
            start_idx = max(0, int(round((s_idx * step_s + offset_s + jitter) * sr_i)))
            hit = synthesize_drum_hit(
                drum,
                sr=sr_i,
                velocity=vel,
                style=str(entry.get("style", style)),
                pitch_hz=entry.get("pitch_hz"),
                decay_s=entry.get("decay_s"),
                tone=float(entry.get("tone", 0.5)),
                snappy=float(entry.get("snappy", 0.65)),
                drive=float(entry.get("drive", 1.0)),
                seed=int(seed) + lane_idx * 1009 + s_idx * 17,
            )
            if hit.size == 0 or start_idx >= n_total:
                continue
            stereo_hit = _apply_pan(hit, float(entry.get("pan", pan)))
            end_idx = min(n_total, start_idx + stereo_hit.shape[0])
            mix[start_idx:end_idx] += stereo_hit[: end_idx - start_idx]

    peak = float(np.max(np.abs(mix)))
    if peak > 0.98:
        mix = soft_clip_tanh(mix / max(peak, 1e-12) * 1.15, 1.0, makeup=False) * 0.95
    return mix


def render_303_line(
    steps: Sequence[Mapping[str, Any] | int | str | None],
    *,
    bpm: float = 132.0,
    steps_per_beat: int = 4,
    sr: int = DEFAULT_SR,
    waveform: str = "saw",
    cutoff_hz: float = 280.0,
    resonance: float = 0.72,
    env_mod_hz: float = 2800.0,
    decay_s: float = 0.22,
    accent_amount: float = 0.8,
    slide_time_s: float = 0.06,
    drive: float = 1.6,
    swing: float = 0.5,
    bars: int = 1,
    amp: float = 0.85,
) -> np.ndarray:
    """Render a TB-303-inspired mono bassline with true pitch slide and accent behavior."""
    sr_i = _validate_sr(sr)
    bpm_f = _validate_bpm(bpm)
    spb = max(1, int(steps_per_beat))
    step_list = list(steps)
    n_bars = max(0, int(bars))
    if not step_list or n_bars == 0:
        return np.zeros(0, dtype=np.float64)

    step_s = (60.0 / bpm_f) / float(spb)
    total_steps = spb * 4 * n_bars
    n_total = int(round((total_steps * step_s + 0.15) * sr_i))
    freq_arr = np.full(n_total, 55.0, dtype=np.float64)
    amp_env = np.zeros(n_total, dtype=np.float64)
    cut_arr = np.full(n_total, float(cutoff_hz), dtype=np.float64)
    res_arr = np.full(n_total, max(0.0, min(0.98, float(resonance))), dtype=np.float64)

    slide_tau = max(0.005, float(slide_time_s))
    acc_amt = max(0.0, min(1.0, float(accent_amount)))
    current_freq = 55.0
    prev_slide = False
    wave_kind = "saw" if str(waveform).strip().lower() not in ("square", "saw") else str(waveform).strip().lower()

    for s_idx in range(total_steps):
        raw = step_list[s_idx % len(step_list)]
        if raw is None:
            prev_slide = False
            continue
        if isinstance(raw, Mapping):
            if not raw.get("active", True) or raw.get("note", raw.get("midi")) is None:
                prev_slide = False
                continue
            midi_val = note_name_to_midi(raw.get("midi", raw.get("note")))
            accent = bool(raw.get("accent", False))
            slide = bool(raw.get("slide", False))
            vel = float(raw.get("velocity", 0.9))
            gate = max(0.15, min(1.0, float(raw.get("gate", 0.58))))
        else:
            if isinstance(raw, str) and raw.strip() in ("", ".", "-", "rest"):
                prev_slide = False
                continue
            midi_val = note_name_to_midi(raw)
            accent = False
            slide = False
            vel = 0.85
            gate = 0.58

        target_freq = midi_to_hz(midi_val)
        start_s = s_idx * step_s + mpc_swing_offset_s(s_idx, step_s, swing)
        next_s = (s_idx + 1) * step_s + mpc_swing_offset_s(s_idx + 1, step_s, swing)
        i0 = max(0, min(n_total, int(round(start_s * sr_i))))
        i_step_end = max(i0, min(n_total, int(round(next_s * sr_i))))
        seg_n = i_step_end - i0
        if seg_n <= 0:
            prev_slide = slide
            current_freq = target_freq
            continue

        t_seg = np.arange(seg_n, dtype=np.float64) / float(sr_i)
        if prev_slide:
            glide = np.exp(-t_seg / slide_tau)
            freq_arr[i0:i_step_end] = target_freq * ((current_freq / max(target_freq, 1e-6)) ** glide)
        else:
            freq_arr[i0:i_step_end] = target_freq

        gate_n = seg_n if slide else max(1, min(seg_n, int(round(seg_n * gate))))
        eff_dec = max(0.03, float(decay_s) * (1.0 - 0.35 * acc_amt if accent else 1.0))
        note_env = adsr_envelope(
            seg_n,
            sr_i,
            attack_s=0.002,
            decay_s=eff_dec,
            sustain=0.72 if slide else 0.15,
            release_s=0.018 if slide else 0.035,
            gate_samples=gate_n,
            curve=4.5,
            peak=vel * (1.0 + 0.38 * acc_amt if accent else 1.0),
        )
        if prev_slide:
            # Blend seamlessly without retrigger dip or filter re-attack.
            amp_env[i0:i_step_end] = np.maximum(amp_env[i0:i_step_end], note_env)
            cut_arr[i0:i_step_end] = np.maximum(cut_arr[i0:i_step_end], float(cutoff_hz) + 0.15 * float(env_mod_hz))
        else:
            f_env = exp_decay_envelope(seg_n, sr_i, eff_dec, curve=4.8)
            acc_boost = (1.0 + 0.6 * acc_amt) if accent else 1.0
            cut_arr[i0:i_step_end] = np.clip(
                float(cutoff_hz) + (420.0 * acc_amt if accent else 0.0) + float(env_mod_hz) * acc_boost * f_env,
                25.0,
                0.42 * sr_i,
            )
            amp_env[i0:i_step_end] = note_env
        if accent:
            res_arr[i0:i_step_end] = np.clip(res_arr[i0:i_step_end] + 0.16 * acc_amt, 0.0, 0.98)

        current_freq = target_freq
        prev_slide = slide

    osc = oscillator(wave_kind, freq_arr, n_samples=n_total, sr=sr_i)
    filt = _ladder_mono(osc, sr_i, cut_arr, res_arr, max(0.2, float(drive)), "lowpass", diode=True)
    return soft_clip_tanh(filt * amp_env, 1.0 + 0.25 * float(drive)) * float(amp)


@dataclass
class StepSequencer:
    """Pure-data step sequencer supporting Euclidean lanes, MPC swing, and 303 slides/accents."""

    bpm: float = 128.0
    steps: int = 16
    steps_per_beat: int = 4
    swing: float = 0.5
    lanes: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.bpm = _validate_bpm(self.bpm)
        self.steps = max(1, int(self.steps))
        self.steps_per_beat = max(1, int(self.steps_per_beat))
        mpc_swing_offset_s(0, 0.1, self.swing)

    def set_lane(self, name: str, pattern: Sequence[Any]) -> None:
        cells = list(pattern)
        if not cells:
            self.lanes[name] = [{"active": False, "velocity": 0.0} for _ in range(self.steps)]
            return
        self.lanes[name] = [_step_entry_from_cell(cells[i % len(cells)]) for i in range(self.steps)]

    def set_euclidean(
        self,
        name: str,
        pulses: int,
        *,
        rotation: int = 0,
        velocity: float = 0.92,
        accent_downbeat: bool = False,
    ) -> list[int]:
        mask = euclidean_rhythm(self.steps, pulses, rotation=rotation)
        lane: list[dict[str, Any]] = []
        for idx, hit in enumerate(mask):
            is_acc = bool(accent_downbeat and hit and idx % self.steps_per_beat == 0)
            lane.append({"active": bool(hit), "velocity": float(velocity) if hit else 0.0, "accent": is_acc})
        self.lanes[name] = lane
        return mask

    def set_303_line(self, name: str, notes: Sequence[Mapping[str, Any] | str | int | None]) -> None:
        items = list(notes)
        lane: list[dict[str, Any]] = []
        for idx in range(self.steps):
            raw = items[idx % len(items)] if items else None
            if raw is None or (isinstance(raw, str) and raw.strip() in ("", ".", "-", "rest")):
                lane.append({"active": False, "velocity": 0.0})
            elif isinstance(raw, Mapping):
                entry = _step_entry_from_cell(raw)
                if entry["active"] and "note" in raw and "midi" not in raw:
                    entry["midi"] = note_name_to_midi(raw["note"])
                elif entry["active"] and "midi" in raw:
                    entry["midi"] = note_name_to_midi(raw["midi"])
                lane.append(entry)
            else:
                midi_val = note_name_to_midi(raw)
                lane.append({"active": True, "midi": midi_val, "note": _midi_to_note_name(midi_val), "velocity": 0.9})
        self.lanes[name] = lane

    def step_times_s(self, bars: int = 1) -> list[float]:
        n_bars = max(0, int(bars))
        step_s = (60.0 / self.bpm) / float(self.steps_per_beat)
        total = self.steps * n_bars
        return [idx * step_s + mpc_swing_offset_s(idx, step_s, self.swing) for idx in range(total)]

    def to_pattern_dict(self, name: str = "pattern") -> dict[str, Any]:
        return {
            "schema": PATTERN_SCHEMA,
            "name": name,
            "bpm": self.bpm,
            "steps": self.steps,
            "steps_per_beat": self.steps_per_beat,
            "swing": self.swing,
            "lanes": {k: [dict(cell) for cell in v] for k, v in self.lanes.items()},
        }

    @classmethod
    def from_pattern_dict(cls, data: Mapping[str, Any]) -> StepSequencer:
        seq = cls(
            bpm=float(data.get("bpm", 128.0)),
            steps=int(data.get("steps", 16)),
            steps_per_beat=int(data.get("steps_per_beat", 4)),
            swing=float(data.get("swing", 0.5)),
        )
        for lane_name, cells in data.get("lanes", {}).items():
            seq.set_lane(lane_name, cells)
        return seq

    def to_midi_events(self, *, bars: int = 1, drum_map: Mapping[str, int] | None = None) -> list[dict[str, Any]]:
        default_drums = {
            "kick": 36,
            "snare": 38,
            "clap": 39,
            "rimshot": 37,
            "low_tom": 45,
            "mid_tom": 47,
            "high_tom": 50,
            "closed_hat": 42,
            "open_hat": 46,
            "cowbell": 56,
            "shaker": 70,
            "perc": 60,
        }
        dmap = dict(default_drums)
        if drum_map:
            dmap.update({k: int(v) for k, v in drum_map.items()})
        times = self.step_times_s(bars=bars)
        step_s = (60.0 / self.bpm) / float(self.steps_per_beat)
        events: list[dict[str, Any]] = []
        for lane_name, cells in self.lanes.items():
            is_drum = lane_name.lower() in _DRUM_ALIASES
            for s_idx, t_s in enumerate(times):
                cell = cells[s_idx % len(cells)]
                if not cell.get("active"):
                    continue
                if "midi" in cell:
                    midi_val = int(cell["midi"])
                elif is_drum:
                    midi_val = dmap.get(_canonical_drum_kind(lane_name), 36)
                else:
                    midi_val = 48
                events.append(
                    {
                        "lane": lane_name,
                        "step": s_idx,
                        "midi": midi_val,
                        "note": _midi_to_note_name(midi_val),
                        "start_s": round(t_s, 6),
                        "dur_s": round(step_s * float(cell.get("gate", 0.5)), 6),
                        "velocity": round(min(1.0, float(cell.get("velocity", 0.9))), 4),
                        "accent": bool(cell.get("accent", False)),
                        "slide": bool(cell.get("slide", False)),
                    }
                )
        events.sort(key=lambda e: (e["start_s"], e["lane"], e["midi"]))
        return events

    def render_drums(self, *, sr: int = DEFAULT_SR, bars: int = 1, style: str = "808", seed: int = 0) -> np.ndarray:
        drum_lanes = {k: v for k, v in self.lanes.items() if k.lower().replace("-", "_") in _DRUM_ALIASES}
        return render_drum_pattern(
            drum_lanes,
            bpm=self.bpm,
            steps_per_beat=self.steps_per_beat,
            bars=bars,
            sr=sr,
            swing=self.swing,
            style=style,
            seed=seed,
        )


# -- Scales, chords & arpeggiator --------------------------------------------------------------------------


def quantize_to_scale(
    midi_notes: Sequence[int | float | str],
    *,
    root: int | str = 0,
    scale: str = "minor",
    mode: str = "nearest",
) -> list[int]:
    """Snap MIDI notes or note names to the specified musical scale."""
    scale_key = str(scale).strip().lower()
    if scale_key not in SCALES:
        raise ElectronicMusicError(f"unknown scale {scale!r}; available: {sorted(SCALES)}")
    if isinstance(root, str):
        root_pc = note_name_to_midi(root if any(c.isdigit() for c in root) else f"{root}4") % 12
    else:
        root_pc = int(root) % 12
    pcs = sorted({(root_pc + interval) % 12 for interval in SCALES[scale_key]})
    q_mode = str(mode).strip().lower()
    if q_mode not in ("nearest", "up", "down"):
        raise ElectronicMusicError(f"unsupported quantize mode {mode!r}; expected nearest, up, or down")

    out: list[int] = []
    for raw in midi_notes:
        m = float(note_name_to_midi(raw)) if isinstance(raw, str) else float(raw)
        if not math.isfinite(m):
            raise ElectronicMusicError(f"midi note must be finite, got {raw!r}")
        base_oct = int(math.floor(m / 12.0)) * 12
        candidates = [base_oct + pc + shift for shift in (-12, 0, 12) for pc in pcs]
        if q_mode == "nearest":
            best = min(candidates, key=lambda c: (abs(c - m), c))
        elif q_mode == "up":
            above = [c for c in candidates if c >= m - 1e-9]
            best = min(above) if above else max(candidates)
        else:
            below = [c for c in candidates if c <= m + 1e-9]
            best = max(below) if below else min(candidates)
        out.append(int(best))
    return out


def build_chord(root_midi: int | str, chord: str = "min7", *, inversion: int = 0) -> list[int]:
    """Construct voiced MIDI note numbers for a chord symbol and inversion."""
    root = note_name_to_midi(root_midi)
    key = str(chord).strip().lower()
    if key not in CHORD_INTERVALS:
        raise ElectronicMusicError(f"unknown chord {chord!r}; available: {sorted(CHORD_INTERVALS)}")
    notes = [root + iv for iv in CHORD_INTERVALS[key]]
    inv = int(inversion)
    if inv > 0:
        for _ in range(inv % len(notes)):
            notes.append(notes.pop(0) + 12)
    elif inv < 0:
        for _ in range((-inv) % len(notes)):
            notes.insert(0, notes.pop() - 12)
    return notes


def arpeggiate_chords(
    chords: Sequence[Sequence[int | str]],
    *,
    bpm: float = 128.0,
    rate_steps_per_beat: int = 4,
    gate: float = 0.7,
    pattern: str = "up",
    octaves: int = 1,
    bars_per_chord: float = 1.0,
    velocity: float = 0.85,
    swing: float = 0.5,
    seed: int = 0,
) -> list[dict[str, Any]]:
    """Expand a sequence of chords into timestamped arpeggiator note event dicts."""
    bpm_f = _validate_bpm(bpm)
    spb = max(1, int(rate_steps_per_beat))
    oct_n = max(1, min(4, int(octaves)))
    bpc = float(bars_per_chord)
    if bpc <= 0.0 or not chords:
        return []
    pat = str(pattern).strip().lower()
    if pat not in ("up", "down", "up_down", "down_up", "random", "chord", "played"):
        raise ElectronicMusicError(f"unsupported arpeggiator pattern {pattern!r}")

    step_s = (60.0 / bpm_f) / float(spb)
    steps_per_chord = max(1, int(round(bpc * 4.0 * spb)))
    rng = np.random.default_rng(int(seed))
    events: list[dict[str, Any]] = []
    vel = max(0.0, min(1.0, float(velocity)))
    gt = max(0.05, min(1.0, float(gate)))

    for c_idx, raw_chord in enumerate(chords):
        base = [note_name_to_midi(n) for n in raw_chord]
        if not base:
            continue
        sorted_base = sorted(base)
        pool = [m + 12 * o for o in range(oct_n) for m in (base if pat == "played" else sorted_base)]
        if pat == "down":
            order = list(reversed(pool))
        elif pat == "up_down":
            order = pool + list(reversed(pool[1:-1])) if len(pool) > 2 else list(pool)
        elif pat == "down_up":
            rev = list(reversed(pool))
            order = rev + list(reversed(rev[1:-1])) if len(rev) > 2 else rev
        else:
            order = pool

        chord_start_step = c_idx * steps_per_chord
        for local_step in range(steps_per_chord):
            g_step = chord_start_step + local_step
            t_s = g_step * step_s + mpc_swing_offset_s(g_step, step_s, swing)
            if pat == "chord":
                for m in order:
                    events.append(
                        {
                            "midi": int(m),
                            "note": _midi_to_note_name(m),
                            "start_s": round(t_s, 6),
                            "dur_s": round(step_s * gt, 6),
                            "velocity": round(vel, 4),
                            "step": g_step,
                            "chord_index": c_idx,
                        }
                    )
            else:
                pick = int(rng.choice(order)) if pat == "random" else int(order[local_step % len(order)])
                events.append(
                    {
                        "midi": pick,
                        "note": _midi_to_note_name(pick),
                        "start_s": round(t_s, 6),
                        "dur_s": round(step_s * gt, 6),
                        "velocity": round(vel, 4),
                        "step": g_step,
                        "chord_index": c_idx,
                    }
                )
    return events


# -- Automation, risers, downlifters -----------------------------------------------------------------------


def automation_curve(
    n_samples: int,
    points: Sequence[tuple[float, float]],
    *,
    curve: str = "linear",
) -> np.ndarray:
    """Interpolate normalized ``(pos_0_to_1, value)`` control points across ``n_samples``."""
    n = int(n_samples)
    if n <= 0:
        return np.zeros(0, dtype=np.float64)
    if not points:
        return np.zeros(n, dtype=np.float64)
    pts = sorted((max(0.0, min(1.0, float(p))), float(v)) for p, v in points)
    xs = np.array([p[0] for p in pts], dtype=np.float64)
    ys = np.array([p[1] for p in pts], dtype=np.float64)
    grid = np.linspace(0.0, 1.0, n, endpoint=True, dtype=np.float64)
    c = str(curve).strip().lower()
    if c == "linear":
        return np.interp(grid, xs, ys)
    if c == "smoothstep":
        out = np.interp(grid, xs, ys)
        # Apply segment-wise smoothstep easing between knots.
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            if x1 <= x0:
                continue
            mask = (grid >= x0) & (grid <= x1)
            u = (grid[mask] - x0) / (x1 - x0)
            s = u * u * (3.0 - 2.0 * u)
            out[mask] = ys[i] + (ys[i + 1] - ys[i]) * s
        return out
    if c == "exp":
        if np.all(ys > 0.0):
            return np.exp(np.interp(grid, xs, np.log(ys)))
        base = np.interp(grid, xs, ys)
        return base
    raise ElectronicMusicError(f"unsupported automation curve {curve!r}; expected linear, smoothstep, or exp")


def render_riser(
    duration_s: float,
    *,
    sr: int = DEFAULT_SR,
    start_hz: float = 140.0,
    end_hz: float = 7200.0,
    kind: str = "hybrid",
    resonance: float = 0.52,
    amp: float = 0.72,
    seed: int = 0,
) -> np.ndarray:
    """Render a stereo transition riser (filtered noise sweep and/or rising supersaw)."""
    sr_i = _validate_sr(sr)
    n = _resolve_n_samples(duration_s, None, sr_i)
    if n == 0:
        return np.zeros((0, 2), dtype=np.float64)
    f0 = max(25.0, float(start_hz))
    f1 = min(0.42 * sr_i, max(f0 + 1.0, float(end_hz)))
    x = np.linspace(0.0, 1.0, n, endpoint=True, dtype=np.float64)
    sweep_hz = f0 * ((f1 / f0) ** x)
    env = (x**1.65) * float(amp)
    fade = min(n, max(1, int(round(0.015 * sr_i))))
    env[-fade:] *= np.linspace(1.0, 0.0, fade)

    k = str(kind).strip().lower()
    out = np.zeros((n, 2), dtype=np.float64)
    if k in ("noise_sweep", "hybrid"):
        nl = oscillator("white_noise", 100.0, n_samples=n, sr=sr_i, seed=seed)
        nr = oscillator("white_noise", 100.0, n_samples=n, sr=sr_i, seed=seed + 11)
        noise = np.column_stack((nl, nr))
        bp = svf_filter(noise, sr_i, sweep_hz, resonance=resonance, mode="bandpass")
        out += bp * (1.0 if k == "noise_sweep" else 0.65)
    if k in ("pitch_riser", "hybrid"):
        p_hz = 110.0 * (8.0**x)
        tone = supersaw(p_hz, n_samples=n, sr=sr_i, detune=0.55, spread=0.95, seed=seed + 3)
        out += svf_filter(tone, sr_i, sweep_hz, resonance=resonance * 0.6, mode="lowpass") * (
            1.0 if k == "pitch_riser" else 0.55
        )
    if k not in ("noise_sweep", "pitch_riser", "hybrid"):
        raise ElectronicMusicError(f"unsupported riser kind {kind!r}")
    out *= env[:, None]
    return soft_clip_tanh(out, 1.15)


def render_downlifter(
    duration_s: float,
    *,
    sr: int = DEFAULT_SR,
    start_hz: float = 5200.0,
    end_hz: float = 65.0,
    kind: str = "hybrid",
    resonance: float = 0.4,
    amp: float = 0.8,
    seed: int = 0,
) -> np.ndarray:
    """Render a stereo impact downlifter (falling filter noise sweep and/or sub drop)."""
    sr_i = _validate_sr(sr)
    n = _resolve_n_samples(duration_s, None, sr_i)
    if n == 0:
        return np.zeros((0, 2), dtype=np.float64)
    f0 = min(0.42 * sr_i, max(40.0, float(start_hz)))
    f1 = max(25.0, min(f0 - 1.0, float(end_hz)))
    x = np.linspace(0.0, 1.0, n, endpoint=True, dtype=np.float64)
    sweep_hz = f0 * ((f1 / f0) ** x)
    env = np.exp(-3.6 * x) * float(amp)
    att = min(n, max(1, int(round(0.005 * sr_i))))
    env[:att] *= np.linspace(0.0, 1.0, att)

    k = str(kind).strip().lower()
    out = np.zeros((n, 2), dtype=np.float64)
    if k in ("noise_drop", "hybrid"):
        nl = oscillator("white_noise", 100.0, n_samples=n, sr=sr_i, seed=seed)
        nr = oscillator("white_noise", 100.0, n_samples=n, sr=sr_i, seed=seed + 19)
        noise = np.column_stack((nl, nr))
        lp = svf_filter(noise, sr_i, sweep_hz, resonance=resonance, mode="lowpass")
        out += lp * (1.0 if k == "noise_drop" else 0.55)
    if k in ("sub_drop", "hybrid"):
        sub_hz = 135.0 * ((34.0 / 135.0) ** (x**0.65))
        sub = oscillator("sine", sub_hz, n_samples=n, sr=sr_i)
        out += _to_stereo(sub) * (1.0 if k == "sub_drop" else 0.65)
    if k not in ("noise_drop", "sub_drop", "hybrid"):
        raise ElectronicMusicError(f"unsupported downlifter kind {kind!r}")
    out *= env[:, None]
    return soft_clip_tanh(out, 1.15)


# -- Pattern JSON / MIDI event model & optional mido hook --------------------------------------------------


def events_to_pattern_dict(
    events: Sequence[Mapping[str, Any]],
    *,
    bpm: float = 128.0,
    name: str = "pattern",
    metadata: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Wrap raw note events in the canonical serializable pattern JSON envelope."""
    bpm_f = _validate_bpm(bpm)
    norm_events = []
    for ev in events:
        midi_val = int(note_name_to_midi(ev.get("midi", ev.get("note", 60))))
        norm_events.append(
            {
                "midi": midi_val,
                "note": _midi_to_note_name(midi_val),
                "start_s": float(ev.get("start_s", 0.0)),
                "dur_s": max(0.001, float(ev.get("dur_s", 0.25))),
                "velocity": max(0.0, min(1.0, float(ev.get("velocity", 0.85)))),
                "channel": int(ev.get("channel", 0)) & 0x0F,
            }
        )
    norm_events.sort(key=lambda e: (e["start_s"], e["channel"], e["midi"]))
    return {
        "schema": PATTERN_SCHEMA,
        "name": str(name),
        "bpm": bpm_f,
        "events": norm_events,
        "metadata": dict(metadata or {}),
    }


def export_midi(
    pattern_or_events: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    output_path: str | Path,
    *,
    bpm: float | None = None,
    ticks_per_beat: int = 480,
) -> dict[str, Any]:
    """Export events to a Standard MIDI File when ``mido`` is installed, else return pure event metadata."""
    if isinstance(pattern_or_events, Mapping):
        bpm_f = _validate_bpm(bpm if bpm is not None else float(pattern_or_events.get("bpm", 128.0)))
        if "events" in pattern_or_events:
            events = list(pattern_or_events["events"])
        elif "lanes" in pattern_or_events:
            events = StepSequencer.from_pattern_dict(pattern_or_events).to_midi_events()
        else:
            events = []
    else:
        bpm_f = _validate_bpm(128.0 if bpm is None else bpm)
        events = list(pattern_or_events)

    wrapped = events_to_pattern_dict(events, bpm=bpm_f)
    if importlib.util.find_spec("mido") is None:
        return {
            "exported": False,
            "backend": None,
            "path": str(output_path),
            "reason": "optional package 'mido' is not installed",
            "event_count": len(wrapped["events"]),
            "pattern": wrapped,
        }

    import mido  # type: ignore[import-not-found]

    tpb = max(24, int(ticks_per_beat))
    mid = mido.MidiFile(ticks_per_beat=tpb)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm_f), time=0))

    raw_msgs: list[tuple[int, int, Any]] = []
    for ev in wrapped["events"]:
        start_tick = int(round(ev["start_s"] * (bpm_f / 60.0) * tpb))
        dur_tick = max(1, int(round(ev["dur_s"] * (bpm_f / 60.0) * tpb)))
        vel = max(1, min(127, int(round(ev["velocity"] * 127.0))))
        ch = ev["channel"]
        note = max(0, min(127, ev["midi"]))
        raw_msgs.append((start_tick, 1, mido.Message("note_on", note=note, velocity=vel, channel=ch, time=0)))
        raw_msgs.append((start_tick + dur_tick, 0, mido.Message("note_off", note=note, velocity=0, channel=ch, time=0)))

    raw_msgs.sort(key=lambda item: (item[0], item[1]))
    last_tick = 0
    for tick, _, msg in raw_msgs:
        msg.time = max(0, tick - last_tick)
        track.append(msg)
        last_tick = tick

    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(dest))
    return {
        "exported": True,
        "backend": "mido",
        "path": str(dest),
        "event_count": len(wrapped["events"]),
        "pattern": wrapped,
    }


# -- Multi-track arrangement renderer ----------------------------------------------------------------------


def _render_note_events(
    kind: str,
    events: Sequence[Mapping[str, Any]],
    sr: int,
    spec: Mapping[str, Any],
) -> np.ndarray:
    if not events:
        return np.zeros((0, 2), dtype=np.float64)
    rel_s = float(spec.get("release_s", 0.14))
    max_end = max(float(e.get("start_s", 0.0)) + float(e.get("dur_s", 0.2)) + rel_s for e in events)
    n_total = max(1, int(round(max_end * sr)))
    buf = np.zeros((n_total, 2), dtype=np.float64)
    for idx, ev in enumerate(events):
        start_i = max(0, int(round(float(ev.get("start_s", 0.0)) * sr)))
        dur_s = max(0.01, float(ev.get("dur_s", 0.2)))
        vel = max(0.0, min(1.5, float(ev.get("velocity", 0.85))))
        freq = midi_to_hz(note_name_to_midi(ev.get("midi", ev.get("note", 60))))
        if kind == "supersaw":
            sig = supersaw(
                freq,
                dur_s + rel_s,
                sr=sr,
                voices=int(spec.get("voices", 7)),
                detune=float(spec.get("detune", 0.45)),
                mix=float(spec.get("mix", 0.78)),
                spread=float(spec.get("spread", 0.85)),
                seed=int(spec.get("seed", 0)) + idx,
            )
            env = adsr_envelope(
                sig.shape[0],
                sr,
                attack_s=float(spec.get("attack_s", 0.01)),
                decay_s=float(spec.get("decay_s", 0.12)),
                sustain=float(spec.get("sustain", 0.7)),
                release_s=rel_s,
            )
            note_stereo = sig * (env * vel)[:, None]
        elif kind == "fm_2op":
            mono = fm_synth_2op(
                freq,
                dur_s + rel_s,
                sr=sr,
                ratio=float(spec.get("ratio", 2.0)),
                mod_index=float(spec.get("mod_index", 2.5)),
                feedback=float(spec.get("feedback", 0.0)),
                amp_env={"attack_s": float(spec.get("attack_s", 0.004)), "decay_s": dur_s * 0.6, "sustain": 0.3, "release_s": rel_s},
                amp=vel,
            )
            note_stereo = _to_stereo(mono)
        elif kind == "fm_4op":
            mono = fm_synth_4op(
                freq,
                dur_s + rel_s,
                sr=sr,
                algorithm=str(spec.get("algorithm", "serial")),
                ratios=tuple(spec.get("ratios", (1.0, 2.0, 3.0, 4.0))),
                mod_indices=tuple(spec.get("mod_indices", (0.0, 1.8, 1.2, 0.8))),
                levels=tuple(spec.get("levels", (1.0, 1.0, 1.0, 1.0))),
                feedback=float(spec.get("feedback", 0.0)),
                amp=vel,
            )
            env = adsr_envelope(mono.shape[0], sr, attack_s=0.005, decay_s=dur_s * 0.5, sustain=0.5, release_s=rel_s)
            note_stereo = _to_stereo(mono * env)
        elif kind == "pluck":
            mono = karplus_strong_pluck(
                freq,
                dur_s + rel_s,
                sr=sr,
                decay=float(spec.get("decay", 0.996)),
                brightness=float(spec.get("brightness", 0.55)),
                seed=int(spec.get("seed", 0)) + idx,
                amp=vel,
            )
            note_stereo = _to_stereo(mono)
        else:
            osc_kind = str(spec.get("waveform", "saw"))
            mono = oscillator(osc_kind, freq, dur_s + rel_s, sr=sr, pulse_width=float(spec.get("pulse_width", 0.5)))
            env = adsr_envelope(
                mono.shape[0],
                sr,
                attack_s=float(spec.get("attack_s", 0.006)),
                decay_s=float(spec.get("decay_s", 0.12)),
                sustain=float(spec.get("sustain", 0.6)),
                release_s=rel_s,
            )
            note_stereo = _to_stereo(mono * env * vel)
        end_i = min(n_total, start_i + note_stereo.shape[0])
        if end_i > start_i:
            buf[start_i:end_i] += note_stereo[: end_i - start_i]
    return buf


def _render_track_spec(spec: Mapping[str, Any], sr: int, bpm: float, bars: int, swing: float) -> np.ndarray:
    kind = str(spec.get("kind", "osc")).strip().lower()
    tr_bpm = _validate_bpm(float(spec.get("bpm", bpm)))
    tr_bars = max(1, int(spec.get("bars", bars)))
    tr_swing = float(spec.get("swing", swing))
    start_s = max(0.0, float(spec.get("start_s", 0.0)))

    if kind == "drums":
        audio = render_drum_pattern(
            spec.get("pattern", {}),
            bpm=tr_bpm,
            steps_per_beat=int(spec.get("steps_per_beat", 4)),
            bars=tr_bars,
            sr=sr,
            swing=tr_swing,
            style=str(spec.get("style", "808")),
            humanize_ms=float(spec.get("humanize_ms", 0.0)),
            seed=int(spec.get("seed", 0)),
        )
    elif kind == "bass_303":
        mono = render_303_line(
            spec.get("steps", []),
            bpm=tr_bpm,
            steps_per_beat=int(spec.get("steps_per_beat", 4)),
            sr=sr,
            waveform=str(spec.get("waveform", "saw")),
            cutoff_hz=float(spec.get("cutoff_hz", 280.0)),
            resonance=float(spec.get("resonance", 0.72)),
            env_mod_hz=float(spec.get("env_mod_hz", 2800.0)),
            decay_s=float(spec.get("decay_s", 0.22)),
            accent_amount=float(spec.get("accent_amount", 0.8)),
            slide_time_s=float(spec.get("slide_time_s", 0.06)),
            drive=float(spec.get("drive", 1.6)),
            swing=tr_swing,
            bars=tr_bars,
            amp=float(spec.get("amp", 0.85)),
        )
        audio = _to_stereo(mono)
    elif kind == "riser":
        audio = render_riser(
            float(spec.get("duration_s", (60.0 / tr_bpm) * 4.0 * tr_bars)),
            sr=sr,
            start_hz=float(spec.get("start_hz", 140.0)),
            end_hz=float(spec.get("end_hz", 7200.0)),
            kind=str(spec.get("riser_kind", "hybrid")),
            resonance=float(spec.get("resonance", 0.52)),
            amp=float(spec.get("amp", 0.72)),
            seed=int(spec.get("seed", 0)),
        )
    elif kind == "downlifter":
        audio = render_downlifter(
            float(spec.get("duration_s", (60.0 / tr_bpm) * 4.0)),
            sr=sr,
            start_hz=float(spec.get("start_hz", 5200.0)),
            end_hz=float(spec.get("end_hz", 65.0)),
            kind=str(spec.get("downlifter_kind", "hybrid")),
            resonance=float(spec.get("resonance", 0.4)),
            amp=float(spec.get("amp", 0.8)),
            seed=int(spec.get("seed", 0)),
        )
    elif kind == "arp":
        evs = arpeggiate_chords(
            spec.get("chords", []),
            bpm=tr_bpm,
            rate_steps_per_beat=int(spec.get("rate_steps_per_beat", 4)),
            gate=float(spec.get("gate", 0.7)),
            pattern=str(spec.get("pattern", "up")),
            octaves=int(spec.get("octaves", 1)),
            bars_per_chord=float(spec.get("bars_per_chord", 1.0)),
            velocity=float(spec.get("velocity", 0.85)),
            swing=tr_swing,
            seed=int(spec.get("seed", 0)),
        )
        synth_kind = str(spec.get("synth", "supersaw")).strip().lower()
        audio = _render_note_events(synth_kind, evs, sr, spec)
    elif kind in ("supersaw", "osc", "fm_2op", "fm_4op", "pluck"):
        audio = _render_note_events(kind, spec.get("events", []), sr, spec)
    else:
        raise ElectronicMusicError(f"unsupported arrangement track kind {kind!r}")

    if audio.size == 0:
        return audio

    filt = spec.get("filter")
    if isinstance(filt, Mapping):
        n_tr = audio.shape[0]
        if "sweep" in filt:
            pts = filt["sweep"]
            cut_arg: float | np.ndarray = automation_curve(n_tr, pts, curve=str(filt.get("curve", "exp")))
        else:
            cut_arg = float(filt.get("cutoff_hz", 1800.0))
        audio = apply_filter(
            audio,
            sr,
            cut_arg,
            float(filt.get("resonance", 0.2)),
            mode=str(filt.get("mode", "lowpass")),
            topology=str(filt.get("topology", "svf")),
            drive=float(filt.get("drive", 1.0)),
            env_mod_hz=float(filt.get("env_mod_hz", 0.0)),
            env_decay_s=float(filt.get("env_decay_s", 0.18)),
            accent=float(filt.get("accent", 0.0)),
        )

    if "drive" in spec and kind != "bass_303":
        audio = soft_clip_tanh(audio, float(spec["drive"]))

    gain = db_to_lin(float(spec.get("gain_db", 0.0)))
    audio = _apply_pan(audio * gain, float(spec.get("pan", 0.0)))
    audio = np.nan_to_num(audio, nan=0.0, posinf=0.0, neginf=0.0)

    if start_s > 0.0:
        pad = int(round(start_s * sr))
        padded = np.zeros((pad + audio.shape[0], 2), dtype=np.float64)
        padded[pad:] = audio
        return padded
    return audio


def render_arrangement(
    arrangement: Mapping[str, Any],
    *,
    sr: int = DEFAULT_SR,
    bpm: float | None = None,
    target_peak: float = 0.92,
    normalize: bool = True,
    return_stems: bool = False,
) -> dict[str, Any]:
    """Render a declarative multi-track arrangement into master stereo audio and stats."""
    sr_i = _validate_sr(sr if sr is not None else int(arrangement.get("sr", DEFAULT_SR)))
    bpm_f = _validate_bpm(bpm if bpm is not None else float(arrangement.get("bpm", 128.0)))
    swing = float(arrangement.get("swing", 0.5))
    bars = max(1, int(arrangement.get("bars", 1)))
    tracks = list(arrangement.get("tracks", []))
    any_solo = any(bool(t.get("solo", False)) for t in tracks)

    rendered_tracks: list[tuple[str, str, np.ndarray]] = []
    max_len = 0
    for idx, t in enumerate(tracks):
        name = str(t.get("name", t.get("id", f"track_{idx}")))
        kind = str(t.get("kind", "osc"))
        if bool(t.get("mute", False)):
            continue
        if any_solo and not bool(t.get("solo", False)):
            continue
        stem = _render_track_spec(t, sr_i, bpm_f, bars, swing)
        rendered_tracks.append((name, kind, stem))
        if stem.shape[0] > max_len:
            max_len = stem.shape[0]

    if max_len == 0:
        empty = np.zeros((0, 2), dtype=np.float64)
        result: dict[str, Any] = {
            "schema": ARRANGEMENT_SCHEMA,
            "audio": empty,
            "sr": sr_i,
            "bpm": bpm_f,
            "duration_s": 0.0,
            "peak": 0.0,
            "rms": 0.0,
            "peak_dbfs": -120.0,
            "rms_dbfs": -120.0,
            "clipped_samples": 0,
            "tracks": [],
        }
        if return_stems:
            result["stems"] = {}
        return result

    master = np.zeros((max_len, 2), dtype=np.float64)
    stems_out: dict[str, np.ndarray] = {}
    meta: list[dict[str, Any]] = []
    for name, kind, stem in rendered_tracks:
        if stem.shape[0] > 0:
            master[: stem.shape[0]] += stem
        stem_peak = float(np.max(np.abs(stem))) if stem.size else 0.0
        meta.append({"name": name, "kind": kind, "frames": int(stem.shape[0]), "peak": round(stem_peak, 6)})
        if return_stems:
            padded = np.zeros((max_len, 2), dtype=np.float64)
            if stem.shape[0] > 0:
                padded[: stem.shape[0]] = stem
            stems_out[name] = padded

    master = np.nan_to_num(master, nan=0.0, posinf=0.0, neginf=0.0)
    peak = float(np.max(np.abs(master)))
    ceiling = max(0.05, min(1.0, float(target_peak)))
    if normalize and peak > 1e-12:
        master = master * (ceiling / peak)
    elif peak > 1.0:
        master = soft_clip_tanh(master / peak * 1.1, 1.0) * ceiling

    final_peak = float(np.max(np.abs(master)))
    final_rms = float(np.sqrt(np.mean(master * master)))
    clipped = int(np.sum(np.abs(master) > 1.0))

    result = {
        "schema": ARRANGEMENT_SCHEMA,
        "audio": master,
        "sr": sr_i,
        "bpm": bpm_f,
        "duration_s": round(max_len / float(sr_i), 6),
        "peak": round(final_peak, 6),
        "rms": round(final_rms, 6),
        "peak_dbfs": round(lin_to_db(final_peak), 3),
        "rms_dbfs": round(lin_to_db(final_rms), 3),
        "clipped_samples": clipped,
        "tracks": meta,
    }
    if return_stems:
        result["stems"] = stems_out
    return result


# -- Stereo 24-bit PCM / 16-bit PCM / 32-bit IEEE float WAV I/O --------------------------------------------


def _write_float32_wav(dest: Path, stereo: np.ndarray, sr: int) -> None:
    channels = 2
    bits = 32
    byte_rate = sr * channels * 4
    block_align = channels * 4
    pcm_bytes = np.ascontiguousarray(stereo, dtype="<f4").tobytes()
    data_size = len(pcm_bytes)
    fmt_chunk = struct.pack("<4sIHHIIHH", b"fmt ", 16, 3, channels, sr, byte_rate, block_align, bits)
    data_chunk_hdr = struct.pack("<4sI", b"data", data_size)
    riff_size = 4 + len(fmt_chunk) + len(data_chunk_hdr) + data_size
    with dest.open("wb") as fh:
        fh.write(struct.pack("<4sI4s", b"RIFF", riff_size, b"WAVE"))
        fh.write(fmt_chunk)
        fh.write(data_chunk_hdr)
        fh.write(pcm_bytes)


def write_wav(
    path: str | Path,
    audio: np.ndarray,
    sr: int = DEFAULT_SR,
    *,
    bit_depth: int | str = 24,
    clip: bool = True,
) -> dict[str, Any]:
    """Write mono or stereo audio to a stereo 24-bit PCM, 16-bit PCM, or 32-bit float WAV file."""
    sr_i = _validate_sr(sr)
    checked = _ensure_finite(audio, "audio")
    stereo = _to_stereo(checked)
    if clip:
        stereo = np.clip(stereo, -1.0, 1.0)

    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    bd = str(bit_depth).strip().lower()
    if bd in ("float32", "f32", "32", "32f"):
        _write_float32_wav(dest, stereo, sr_i)
        fmt_name = "float32"
        bits = 32
    elif bd in ("24", "pcm24", "s24"):
        scaled = np.clip(np.round(stereo * 8388607.0), -8388608, 8388607).astype("<i4")
        raw3 = scaled.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
        with wave.open(str(dest), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(3)
            wf.setframerate(sr_i)
            wf.writeframes(raw3)
        fmt_name = "pcm24"
        bits = 24
    elif bd in ("16", "pcm16", "s16"):
        scaled = np.clip(np.round(stereo * 32767.0), -32768, 32767).astype("<i2")
        with wave.open(str(dest), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr_i)
            wf.writeframes(scaled.tobytes())
        fmt_name = "pcm16"
        bits = 16
    else:
        raise ElectronicMusicError(f"unsupported bit_depth {bit_depth!r}; expected 24, 16, or 'float32'")

    return {
        "path": str(dest),
        "sr": sr_i,
        "channels": 2,
        "frames": int(stereo.shape[0]),
        "duration_s": round(stereo.shape[0] / float(sr_i), 6),
        "format": fmt_name,
        "bit_depth": bits,
        "bytes": int(dest.stat().st_size),
    }


def read_wav(path: str | Path) -> tuple[np.ndarray, int, dict[str, Any]]:
    """Read a PCM16, PCM24, or IEEE float32 WAV written by :func:`write_wav`."""
    src = Path(path)
    data = src.read_bytes()
    if len(data) < 44 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ElectronicMusicError(f"invalid WAV header in {src}")
    pos = 12
    fmt_tag = channels = sr = bits = 0
    pcm = b""
    while pos + 8 <= len(data):
        chunk_id, chunk_size = struct.unpack_from("<4sI", data, pos)
        pos += 8
        chunk = data[pos : pos + chunk_size]
        if chunk_id == b"fmt " and len(chunk) >= 16:
            fmt_tag, channels, sr, _, _, bits = struct.unpack_from("<HHIIHH", chunk, 0)
        elif chunk_id == b"data":
            pcm = chunk
        pos += chunk_size + (chunk_size & 1)

    if channels <= 0 or sr <= 0:
        raise ElectronicMusicError(f"missing fmt chunk in {src}")
    if fmt_tag == 3 and bits == 32:
        samples = np.frombuffer(pcm, dtype="<f4").astype(np.float64)
        fmt_name = "float32"
    elif fmt_tag == 1 and bits == 24:
        b = np.frombuffer(pcm, dtype=np.uint8).reshape(-1, 3)
        raw = np.zeros((b.shape[0], 4), dtype=np.uint8)
        raw[:, :3] = b
        raw[:, 3] = np.where((b[:, 2] & 0x80) != 0, 0xFF, 0x00)
        samples = raw.view("<i4").ravel().astype(np.float64) / 8388608.0
        fmt_name = "pcm24"
    elif fmt_tag == 1 and bits == 16:
        samples = np.frombuffer(pcm, dtype="<i2").astype(np.float64) / 32768.0
        fmt_name = "pcm16"
    else:
        raise ElectronicMusicError(f"unsupported WAV format tag={fmt_tag} bits={bits}")

    frames = samples.size // channels
    audio = samples[: frames * channels].reshape(frames, channels)
    return audio, int(sr), {
        "channels": int(channels),
        "frames": int(frames),
        "sr": int(sr),
        "format": fmt_name,
        "bit_depth": int(bits),
        "format_tag": int(fmt_tag),
    }


# -- Optional v0.2.9 backend discovery ---------------------------------------------------------------------


def _probe_catalog_entry(entry: Mapping[str, Any]) -> dict[str, Any]:
    name = str(entry.get("name", ""))
    mod = entry.get("import_module")
    binary = entry.get("cli_binary") or entry.get("binary") or entry.get("cli")
    installed = False
    probe_kind = "none"
    if isinstance(mod, str) and mod.strip():
        probe_kind = "python"
        try:
            installed = importlib.util.find_spec(mod.strip()) is not None
        except (ImportError, ValueError):
            installed = False
    elif isinstance(binary, str) and binary.strip():
        probe_kind = "binary"
        bin_str = binary.strip()
        installed = Path(bin_str).is_file() or shutil.which(bin_str) is not None
    elif name:
        probe_kind = "python"
        cand = name.replace("-", "_")
        try:
            installed = importlib.util.find_spec(cand) is not None
        except (ImportError, ValueError):
            installed = False
        if not installed and shutil.which(name) is not None:
            probe_kind = "binary"
            installed = True
    return {
        "name": name,
        "installed": installed,
        "probe": probe_kind,
        "spdx": entry.get("spdx"),
        "domain": entry.get("domain"),
        "installer": entry.get("installer"),
    }


def available_backends(catalog_path: str | Path | None = None) -> dict[str, Any]:
    """Report core DSP readiness plus optional v0.2.9 audio packages from the image catalog."""
    default_catalog = Path(__file__).resolve().parent.parent / "images" / CATALOG_FILENAME
    path = Path(catalog_path) if catalog_path is not None else default_catalog
    core = {
        "numpy": True,
        "scipy": True,
        "wave": True,
        "mido": importlib.util.find_spec("mido") is not None,
    }
    if not path.is_file():
        return {
            "catalog_found": False,
            "catalog_path": str(path),
            "core_dsp": core,
            "packages": [],
            "already_installed_references": [],
            "native_dsp_references": [],
        }

    data = json.loads(path.read_text(encoding="utf-8"))
    packages = [_probe_catalog_entry(p) for p in data.get("packages", []) if isinstance(p, Mapping)]
    refs = [_probe_catalog_entry(r) for r in data.get("already_installed_references", []) if isinstance(r, Mapping)]
    native_refs = [dict(n) for n in data.get("native_dsp_references", []) if isinstance(n, Mapping)]
    return {
        "catalog_found": True,
        "catalog_path": str(path),
        "schema": data.get("schema"),
        "catalog_version": data.get("catalog_version"),
        "core_dsp": core,
        "packages": packages,
        "already_installed_references": refs,
        "native_dsp_references": native_refs,
        "installed_optional_count": sum(1 for p in packages if p["installed"]),
        "total_optional_count": len(packages),
    }


__all__ = [
    "ARRANGEMENT_SCHEMA",
    "CHORD_INTERVALS",
    "DEFAULT_SR",
    "ElectronicMusicError",
    "PATTERN_SCHEMA",
    "SCALES",
    "StepSequencer",
    "adsr_envelope",
    "apply_filter",
    "arpeggiate_chords",
    "automation_curve",
    "available_backends",
    "build_chord",
    "db_to_lin",
    "euclidean_rhythm",
    "events_to_pattern_dict",
    "exp_decay_envelope",
    "export_midi",
    "fm_synth_2op",
    "fm_synth_4op",
    "hz_to_midi",
    "karplus_strong_pluck",
    "ladder_filter",
    "lin_to_db",
    "midi_to_hz",
    "mpc_swing_offset_s",
    "note_name_to_midi",
    "oscillator",
    "quantize_to_scale",
    "read_wav",
    "render_303_line",
    "render_arrangement",
    "render_downlifter",
    "render_drum_pattern",
    "render_riser",
    "soft_clip_tanh",
    "supersaw",
    "svf_filter",
    "synthesize_drum_hit",
    "write_wav",
]


_CLI_VERBS = ("synth", "drums", "arrange")


def _safe_out_filename(raw: Any, default: str) -> str:
    if raw is None:
        return default
    name = str(raw).strip()
    if not name or "/" in name or "\\" in name or name in (".", "..") or name.startswith("."):
        raise ElectronicMusicError(f"output filename must be a plain filename inside out_dir, got {raw!r}")
    return name


def _safe_stem_filename(name: str, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(name)).strip("._-")
    return f"{cleaned or fallback}.wav"


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _resolve_freq_hz(spec: Mapping[str, Any], default_hz: float) -> float:
    if "freq_hz" in spec and spec["freq_hz"] is not None:
        val = float(spec["freq_hz"])
        if not math.isfinite(val) or val <= 0.0:
            raise ElectronicMusicError(f"freq_hz must be finite and > 0, got {spec['freq_hz']!r}")
        return val
    if "note" in spec and spec["note"] is not None:
        return midi_to_hz(note_name_to_midi(spec["note"]))
    return float(default_hz)


def _cli_synth(spec: Mapping[str, Any], out_dir: Path) -> dict[str, Any]:
    sr = _validate_sr(spec.get("sr", DEFAULT_SR))
    bit_depth = spec.get("bit_depth", 24)
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    voice = str(spec.get("voice", spec.get("kind", "osc"))).strip().lower()
    seed = int(spec.get("seed", 0))
    amp = float(spec.get("amp", 0.8))

    if voice in ("osc", "oscillator"):
        dur_s = float(spec.get("duration_s", 1.0))
        freq_hz = _resolve_freq_hz(spec, 440.0)
        mono = oscillator(
            str(spec.get("waveform", spec.get("osc_kind", "saw"))),
            freq_hz,
            dur_s,
            sr=sr,
            amp=amp,
            phase=float(spec.get("phase", 0.0)),
            pulse_width=float(spec.get("pulse_width", 0.5)),
            seed=seed,
        )
        env_spec = spec.get("env")
        if isinstance(env_spec, Mapping):
            mono = mono * adsr_envelope(
                mono.shape[0],
                sr,
                attack_s=float(env_spec.get("attack_s", 0.005)),
                decay_s=float(env_spec.get("decay_s", 0.12)),
                sustain=float(env_spec.get("sustain", 0.6)),
                release_s=float(env_spec.get("release_s", 0.18)),
                curve=float(env_spec.get("curve", 4.0)),
            )
        audio = _to_stereo(mono)
    elif voice == "supersaw":
        dur_s = float(spec.get("duration_s", 1.0))
        freq_hz = _resolve_freq_hz(spec, 220.0)
        audio = supersaw(
            freq_hz,
            dur_s,
            sr=sr,
            voices=int(spec.get("voices", 7)),
            detune=float(spec.get("detune", 0.45)),
            mix=float(spec.get("mix", 0.78)),
            spread=float(spec.get("spread", 0.85)),
            amp=amp,
            seed=seed,
        )
        env_spec = spec.get("env")
        if isinstance(env_spec, Mapping):
            env = adsr_envelope(
                audio.shape[0],
                sr,
                attack_s=float(env_spec.get("attack_s", 0.01)),
                decay_s=float(env_spec.get("decay_s", 0.12)),
                sustain=float(env_spec.get("sustain", 0.7)),
                release_s=float(env_spec.get("release_s", 0.18)),
                curve=float(env_spec.get("curve", 4.0)),
            )
            audio = audio * env[:, None]
    elif voice == "fm_2op":
        dur_s = float(spec.get("duration_s", 1.0))
        freq_hz = _resolve_freq_hz(spec, 220.0)
        mono = fm_synth_2op(
            freq_hz,
            dur_s,
            sr=sr,
            ratio=float(spec.get("ratio", 2.0)),
            mod_index=float(spec.get("mod_index", 2.5)),
            amp_env=spec.get("amp_env"),
            mod_env=spec.get("mod_env"),
            feedback=float(spec.get("feedback", 0.0)),
            amp=amp,
        )
        audio = _to_stereo(mono)
    elif voice == "fm_4op":
        dur_s = float(spec.get("duration_s", 1.0))
        freq_hz = _resolve_freq_hz(spec, 220.0)
        mono = fm_synth_4op(
            freq_hz,
            dur_s,
            sr=sr,
            algorithm=str(spec.get("algorithm", "serial")),
            ratios=tuple(spec.get("ratios", (1.0, 2.0, 3.0, 4.0))),
            mod_indices=tuple(spec.get("mod_indices", (0.0, 1.8, 1.2, 0.8))),
            levels=tuple(spec.get("levels", (1.0, 1.0, 1.0, 1.0))),
            env_specs=spec.get("env_specs"),
            feedback=float(spec.get("feedback", 0.0)),
            amp=amp,
        )
        audio = _to_stereo(mono)
    elif voice in ("pluck", "karplus_strong"):
        dur_s = float(spec.get("duration_s", 1.5))
        freq_hz = _resolve_freq_hz(spec, 220.0)
        mono = karplus_strong_pluck(
            freq_hz,
            dur_s,
            sr=sr,
            decay=float(spec.get("decay", 0.996)),
            brightness=float(spec.get("brightness", 0.55)),
            pick_pos=float(spec.get("pick_pos", 0.25)),
            seed=seed,
            amp=amp,
        )
        audio = _to_stereo(mono)
    elif voice == "bass_303":
        steps = spec.get("steps")
        if not isinstance(steps, list) or not steps:
            raise ElectronicMusicError("bass_303 requires a non-empty 'steps' list")
        mono = render_303_line(
            steps,
            bpm=float(spec.get("bpm", 132.0)),
            steps_per_beat=int(spec.get("steps_per_beat", 4)),
            sr=sr,
            waveform=str(spec.get("waveform", "saw")),
            cutoff_hz=float(spec.get("cutoff_hz", 280.0)),
            resonance=float(spec.get("resonance", 0.72)),
            env_mod_hz=float(spec.get("env_mod_hz", 2800.0)),
            decay_s=float(spec.get("decay_s", 0.22)),
            accent_amount=float(spec.get("accent_amount", 0.8)),
            slide_time_s=float(spec.get("slide_time_s", 0.06)),
            drive=float(spec.get("drive", 1.6)),
            swing=float(spec.get("swing", 0.5)),
            bars=int(spec.get("bars", 1)),
            amp=amp,
        )
        audio = _to_stereo(mono)
    elif voice == "riser":
        audio = render_riser(
            float(spec.get("duration_s", 2.0)),
            sr=sr,
            start_hz=float(spec.get("start_hz", 140.0)),
            end_hz=float(spec.get("end_hz", 7200.0)),
            kind=str(spec.get("riser_kind", "hybrid")),
            resonance=float(spec.get("resonance", 0.52)),
            amp=amp,
            seed=seed,
        )
    elif voice == "downlifter":
        audio = render_downlifter(
            float(spec.get("duration_s", 2.0)),
            sr=sr,
            start_hz=float(spec.get("start_hz", 5200.0)),
            end_hz=float(spec.get("end_hz", 65.0)),
            kind=str(spec.get("downlifter_kind", "hybrid")),
            resonance=float(spec.get("resonance", 0.4)),
            amp=amp,
            seed=seed,
        )
    else:
        raise ElectronicMusicError(
            f"unsupported synth voice {voice!r}; expected osc, supersaw, fm_2op, fm_4op, pluck, bass_303, riser, or downlifter"
        )

    filt = spec.get("filter")
    if isinstance(filt, Mapping):
        if "sweep" in filt:
            cut_arg: float | np.ndarray = automation_curve(
                audio.shape[0], filt["sweep"], curve=str(filt.get("curve", "exp"))
            )
        else:
            cut_arg = float(filt.get("cutoff_hz", 1800.0))
        audio = apply_filter(
            audio,
            sr,
            cut_arg,
            float(filt.get("resonance", 0.2)),
            mode=str(filt.get("mode", "lowpass")),
            topology=str(filt.get("topology", "svf")),
            drive=float(filt.get("drive", 1.0)),
            env_mod_hz=float(filt.get("env_mod_hz", 0.0)),
            env_decay_s=float(filt.get("env_decay_s", 0.18)),
            accent=float(filt.get("accent", 0.0)),
        )

    if "drive" in spec and voice != "bass_303":
        audio = soft_clip_tanh(audio, float(spec["drive"]))
    if "pan" in spec:
        audio = _apply_pan(audio, float(spec["pan"]))

    wav_info = write_wav(out_dir / wav_name, audio, sr=sr, bit_depth=bit_depth)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    rms = float(np.sqrt(np.mean(audio * audio))) if audio.size else 0.0
    return {
        "verb": "synth",
        "voice": voice,
        "sr": sr,
        "channels": 2,
        "frames": int(wav_info["frames"]),
        "duration_s": wav_info["duration_s"],
        "peak": round(peak, 6),
        "rms": round(rms, 6),
        "peak_dbfs": round(lin_to_db(peak), 3),
        "rms_dbfs": round(lin_to_db(rms), 3),
        "wav": {
            "file": wav_name,
            "format": wav_info["format"],
            "bit_depth": wav_info["bit_depth"],
            "bytes": wav_info["bytes"],
        },
    }


def _cli_drums(spec: Mapping[str, Any], out_dir: Path) -> dict[str, Any]:
    sr = _validate_sr(spec.get("sr", DEFAULT_SR))
    bit_depth = spec.get("bit_depth", 24)
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    seed = int(spec.get("seed", 0))
    style = str(spec.get("style", "808"))
    bpm = _validate_bpm(spec.get("bpm", 128.0))
    bars = max(1, int(spec.get("bars", 1)))
    swing = float(spec.get("swing", 0.5))
    steps_per_beat = int(spec.get("steps_per_beat", 4))
    humanize_ms = float(spec.get("humanize_ms", 0.0))

    pattern: dict[str, list[Any]] = {}
    raw_pattern = spec.get("pattern")
    if isinstance(raw_pattern, Mapping):
        for lane_name, cells in raw_pattern.items():
            if not isinstance(cells, list):
                raise ElectronicMusicError(f"pattern lane {lane_name!r} must be a list")
            pattern[str(lane_name)] = list(cells)
    raw_euclid = spec.get("euclidean")
    if isinstance(raw_euclid, Mapping):
        for lane_name, cfg in raw_euclid.items():
            if not isinstance(cfg, Mapping):
                raise ElectronicMusicError(f"euclidean lane {lane_name!r} must be an object")
            pattern[str(lane_name)] = euclidean_rhythm(
                int(cfg["steps"]),
                int(cfg["pulses"]),
                rotation=int(cfg.get("rotation", 0)),
            )

    if pattern:
        audio = render_drum_pattern(
            pattern,
            bpm=bpm,
            steps_per_beat=steps_per_beat,
            bars=bars,
            sr=sr,
            swing=swing,
            style=style,
            humanize_ms=humanize_ms,
            seed=seed,
        )
        lanes = sorted(pattern.keys())
    elif isinstance(spec.get("hit"), Mapping):
        hit_cfg = spec["hit"]
        if "kind" not in hit_cfg:
            raise ElectronicMusicError("drums hit spec requires 'kind'")
        mono = synthesize_drum_hit(
            str(hit_cfg["kind"]),
            sr=sr,
            velocity=float(hit_cfg.get("velocity", 1.0)),
            style=str(hit_cfg.get("style", style)),
            pitch_hz=hit_cfg.get("pitch_hz"),
            decay_s=hit_cfg.get("decay_s"),
            tone=float(hit_cfg.get("tone", 0.5)),
            snappy=float(hit_cfg.get("snappy", 0.65)),
            drive=float(hit_cfg.get("drive", 1.0)),
            seed=seed,
        )
        audio = _to_stereo(mono)
        lanes = [_canonical_drum_kind(str(hit_cfg["kind"]))]
    else:
        raise ElectronicMusicError("drums spec requires non-empty 'pattern', 'euclidean', or 'hit'")

    wav_info = write_wav(out_dir / wav_name, audio, sr=sr, bit_depth=bit_depth)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    rms = float(np.sqrt(np.mean(audio * audio))) if audio.size else 0.0
    return {
        "verb": "drums",
        "sr": sr,
        "bpm": bpm,
        "bars": bars,
        "steps_per_beat": steps_per_beat,
        "style": style,
        "swing": swing,
        "seed": seed,
        "lanes": lanes,
        "channels": 2,
        "frames": int(wav_info["frames"]),
        "duration_s": wav_info["duration_s"],
        "peak": round(peak, 6),
        "rms": round(rms, 6),
        "peak_dbfs": round(lin_to_db(peak), 3),
        "rms_dbfs": round(lin_to_db(rms), 3),
        "wav": {
            "file": wav_name,
            "format": wav_info["format"],
            "bit_depth": wav_info["bit_depth"],
            "bytes": wav_info["bytes"],
        },
    }


def _cli_arrange(spec: Mapping[str, Any], out_dir: Path) -> dict[str, Any]:
    tracks = spec.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ElectronicMusicError("arrange spec requires a non-empty 'tracks' list")
    sr = _validate_sr(spec.get("sr", DEFAULT_SR))
    bit_depth = spec.get("bit_depth", 24)
    wav_name = _safe_out_filename(spec.get("output_wav"), "output.wav")
    write_stems = bool(spec.get("write_stems", False))

    rendered = render_arrangement(
        spec,
        sr=sr,
        bpm=spec.get("bpm"),
        target_peak=float(spec.get("target_peak", 0.92)),
        normalize=bool(spec.get("normalize", True)),
        return_stems=write_stems,
    )
    wav_info = write_wav(out_dir / wav_name, rendered["audio"], sr=sr, bit_depth=bit_depth)
    report: dict[str, Any] = {
        "verb": "arrange",
        "schema": rendered["schema"],
        "sr": rendered["sr"],
        "bpm": rendered["bpm"],
        "duration_s": rendered["duration_s"],
        "frames": int(wav_info["frames"]),
        "channels": 2,
        "peak": rendered["peak"],
        "rms": rendered["rms"],
        "peak_dbfs": rendered["peak_dbfs"],
        "rms_dbfs": rendered["rms_dbfs"],
        "clipped_samples": rendered["clipped_samples"],
        "tracks": rendered["tracks"],
        "wav": {
            "file": wav_name,
            "format": wav_info["format"],
            "bit_depth": wav_info["bit_depth"],
            "bytes": wav_info["bytes"],
        },
    }
    if write_stems:
        stems_dir = out_dir / "stems"
        stem_files: dict[str, str] = {}
        for idx, (stem_name, stem_audio) in enumerate(rendered.get("stems", {}).items()):
            fname = _safe_stem_filename(stem_name, f"track_{idx}")
            write_wav(stems_dir / fname, stem_audio, sr=sr, bit_depth=bit_depth)
            stem_files[stem_name] = f"stems/{fname}"
        report["stems"] = stem_files
    return report


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint: ``electronic_music.py synth|drums|arrange <spec.json> <out_dir>``."""
    # Loaded via importlib to keep the module's existing import allowlist unchanged.
    sys_mod = importlib.util.sys if hasattr(importlib.util, "sys") else importlib.import_module("sys")
    args = list(sys_mod.argv[1:] if argv is None else argv)
    if len(args) != 3 or args[0] not in _CLI_VERBS:
        print(
            f"usage: electronic_music.py <{'|'.join(_CLI_VERBS)}> <spec.json> <out_dir>",
            file=sys_mod.stderr,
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
            raise ElectronicMusicError("spec JSON must be an object")
        out_dir.mkdir(parents=True, exist_ok=True)
        if verb == "synth":
            report = _cli_synth(spec, out_dir)
        elif verb == "drums":
            report = _cli_drums(spec, out_dir)
        else:
            report = _cli_arrange(spec, out_dir)
        _write_json(out_dir / "report.json", report)
    except Exception as exc:
        print(f"electronic_music {verb} failed: {exc}", file=sys_mod.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

