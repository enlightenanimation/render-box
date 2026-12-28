"""Pure-DSP and symbolic scoring, orchestration, and MIDI FX engine.

Provides three deterministic CLI modes:
- ``compose``: Roman-numeral, modal, and Neo-Riemannian (PLR) chord progressions,
  SATB voice-leading solver and rule auditor (parallel 5ths/8ves, hidden 5ths/8ves,
  voice crossing, spacing, range bounds), counterpoint/melody/ostinato generator,
  multi-section cue compiler, real SMF Type 1 ``.mid`` export, MusicXML 3.1
  ``score-partwise`` export, and additive orchestral-ish stereo preview ``.wav``.
- ``symphony``: Full orchestra layout (``strings``, ``woodwinds``, ``brass``,
  ``percussion``, ``harp_choir``), playable-range auditing and transposing-instrument
  conversion (``Bb_clarinet``, ``F_horn``, ``Bb_trumpet``, ``Bb_tenor_sax``,
  ``Eb_alto_sax``, etc.), articulation keyswitches plus CC1/CC11/CC64 curves,
  film timecode hit-point tempo-map warping (solved exact integer-MPQN tempo
  segments with measured millisecond error), and Decca Tree (L/C/R delayed,
  attenuated, panned) plus spot-mic stereo preview synthesis with deterministic
  concert-hall early reflections.
- ``midi_fx``: MPE lower/upper-zone member-channel allocator (RPN 0x0006/0x0000,
  14-bit pitch bend, CC74 timbre, channel pressure), groove-template micro-timing
  humanizer (MPC swing, rubato curve, velocity jitter), arpeggiator, strummer,
  CC-LFO generator, Scala ``.scl`` microtonal parser and pitch-bend cent mapper,
  and SMF quantizer/cleaner.

Zero copyrighted sample files, zero cloud calls, zero ``execution.`` imports.
Uses Python stdlib + ``numpy`` + ``scipy`` only.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import struct
import sys
import wave
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import signal as sp_signal

DEFAULT_SR = 48000
DEFAULT_TPQ = 480
SPEED_OF_SOUND_M_S = 343.0

COMPOSE_SCHEMA = "score_orchestration.compose.v1"
SYMPHONY_SCHEMA = "score_orchestration.symphony.v1"
MIDI_FX_SCHEMA = "score_orchestration.midi_fx.v1"

_CLI_VERBS = ("compose", "symphony", "midi_fx")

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
_PC_RE = re.compile(r"^\s*([A-Ga-g])([#b]?)")
_TIMECODE_RE = re.compile(r"^\s*(\d+):(\d{2}):(\d{2})[:;](\d{2})\s*$")
_ROMAN_RE = re.compile(
    r"^(?P<acc>bb|##|b|#)?(?P<num>VII|VI|IV|III|II|V|I|vii|vi|iv|iii|ii|v|i)"
    r"(?P<qual>maj9|min9|m7b5|maj7|min7|dim7|aug|dim|sus4|sus2|add9|m6|ø7|ø|°7|°|\+|7|6)?"
    r"(?P<inv>64|65|43|42|6)?$"
)
_CHORD_SYM_RE = re.compile(
    r"^(?P<root>[A-Ga-g])(?P<acc>bb|##|b|#)?(?::)?"
    r"(?P<qual>maj9|min9|dom9|m7b5|maj7|min7|dim7|maj|min|major|minor|dim|aug|sus4|sus2|add9|dom7|m6|m|7|6|5)?"
    r"(?:/(?P<bass>[A-Ga-g][#b]?))?$"
)

_SHARP_SPELLING: tuple[tuple[str, int], ...] = (
    ("C", 0),
    ("C", 1),
    ("D", 0),
    ("D", 1),
    ("E", 0),
    ("F", 0),
    ("F", 1),
    ("G", 0),
    ("G", 1),
    ("A", 0),
    ("A", 1),
    ("B", 0),
)
_FLAT_SPELLING: tuple[tuple[str, int], ...] = (
    ("C", 0),
    ("D", -1),
    ("D", 0),
    ("E", -1),
    ("E", 0),
    ("F", 0),
    ("G", -1),
    ("G", 0),
    ("A", -1),
    ("A", 0),
    ("B", -1),
    ("B", 0),
)
_SHARP_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_FLAT_NAMES = ("C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")
_DIATONIC_INDEX = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
_MAJOR_KEY_FIFTHS: dict[int, int] = {
    0: 0,
    7: 1,
    2: 2,
    9: 3,
    4: 4,
    11: 5,
    6: 6,
    1: -5,
    8: -4,
    3: -3,
    10: -2,
    5: -1,
}
_MINOR_KEY_FIFTHS: dict[int, int] = {
    9: 0,
    4: 1,
    11: 2,
    6: 3,
    1: 4,
    8: 5,
    3: -6,
    10: -5,
    5: -4,
    0: -3,
    7: -2,
    2: -1,
}

SCALES: dict[str, tuple[int, ...]] = {
    "major": (0, 2, 4, 5, 7, 9, 11),
    "ionian": (0, 2, 4, 5, 7, 9, 11),
    "minor": (0, 2, 3, 5, 7, 8, 10),
    "natural_minor": (0, 2, 3, 5, 7, 8, 10),
    "aeolian": (0, 2, 3, 5, 7, 8, 10),
    "harmonic_minor": (0, 2, 3, 5, 7, 8, 11),
    "melodic_minor": (0, 2, 3, 5, 7, 9, 11),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
    "lydian": (0, 2, 4, 6, 7, 9, 11),
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "locrian": (0, 1, 3, 5, 6, 8, 10),
    "phrygian_dominant": (0, 1, 4, 5, 7, 8, 10),
    "lydian_dominant": (0, 2, 4, 6, 7, 9, 10),
    "pentatonic_major": (0, 2, 4, 7, 9),
    "pentatonic_minor": (0, 3, 5, 7, 10),
    "whole_tone": (0, 2, 4, 6, 8, 10),
    "chromatic": tuple(range(12)),
}

CHORD_INTERVALS: dict[str, tuple[int, ...]] = {
    "maj": (0, 4, 7),
    "major": (0, 4, 7),
    "min": (0, 3, 7),
    "minor": (0, 3, 7),
    "m": (0, 3, 7),
    "dim": (0, 3, 6),
    "aug": (0, 4, 8),
    "sus2": (0, 2, 7),
    "sus4": (0, 5, 7),
    "5": (0, 7),
    "6": (0, 4, 7, 9),
    "m6": (0, 3, 7, 9),
    "maj7": (0, 4, 7, 11),
    "min7": (0, 3, 7, 10),
    "dom7": (0, 4, 7, 10),
    "7": (0, 4, 7, 10),
    "dim7": (0, 3, 6, 9),
    "m7b5": (0, 3, 6, 10),
    "add9": (0, 4, 7, 14),
    "maj9": (0, 4, 7, 11, 14),
    "min9": (0, 3, 7, 10, 14),
    "dom9": (0, 4, 7, 10, 14),
}

_ROMAN_DEGREE: dict[str, int] = {
    "i": 0,
    "ii": 1,
    "iii": 2,
    "iv": 3,
    "v": 4,
    "vi": 5,
    "vii": 6,
}

SATB_RANGES: dict[str, tuple[int, int]] = {
    "soprano": (60, 79),  # C4 - G5
    "alto": (55, 74),  # G3 - D5
    "tenor": (48, 67),  # C3 - G4
    "bass": (40, 62),  # E2 - D4
}

_DYNAMIC_TO_VEL: dict[str, int] = {
    "ppp": 24,
    "pp": 38,
    "p": 52,
    "mp": 68,
    "mf": 84,
    "f": 100,
    "ff": 114,
    "fff": 125,
}
_DYNAMIC_TO_CC1: dict[str, int] = {
    "ppp": 18,
    "pp": 32,
    "p": 48,
    "mp": 64,
    "mf": 82,
    "f": 100,
    "ff": 116,
    "fff": 126,
}

ORCHESTRA_SECTIONS: dict[str, tuple[str, ...]] = {
    "strings": ("violins_1", "violins_2", "violas", "cellos", "contrabasses"),
    "woodwinds": (
        "piccolo",
        "flute",
        "oboe",
        "english_horn",
        "Bb_clarinet",
        "bass_clarinet",
        "bassoon",
        "contrabassoon",
        "Eb_alto_sax",
        "Bb_tenor_sax",
    ),
    "brass": ("F_horn", "Bb_trumpet", "trombone", "bass_trombone", "tuba"),
    "percussion": ("timpani", "snare_drum", "bass_drum", "cymbals", "glockenspiel", "marimba"),
    "harp_choir": ("harp", "choir_soprano", "choir_alto", "choir_tenor", "choir_bass"),
}

DEFAULT_ARTICULATION_KEYSWITCHES: dict[str, int] = {
    "sustain": 24,  # C1
    "legato": 24,
    "spiccato": 25,  # C#1
    "staccato": 26,  # D1
    "pizzicato": 27,  # D#1
    "tremolo": 28,  # E1
    "marcato": 29,  # F1
    "trill": 30,  # F#1
}

DECCA_TREE_MICS_M: dict[str, tuple[float, float, float]] = {
    "L": (-1.0, -1.5, 3.0),
    "C": (0.0, -2.5, 3.0),
    "R": (1.0, -1.5, 3.0),
}


@dataclass(frozen=True)
class InstrumentSpec:
    """Orchestral instrument metadata, playable range, transposition, and stage placement."""

    name: str
    section: str
    synth_family: str
    sounding_low: int
    sounding_high: int
    transpose_semitones: int  # written - concert (e.g. Bb clarinet = +2, F horn = +7)
    transpose_diatonic: int  # written - concert diatonic steps (MusicXML negates this)
    gm_program: int
    clef_sign: str
    clef_line: int
    stage_x_m: float
    stage_y_m: float
    stage_z_m: float = 1.2
    is_percussion: bool = False
    use_sustain_pedal: bool = False
    abbr: str = ""
    keyswitches: dict[str, int] = field(default_factory=lambda: dict(DEFAULT_ARTICULATION_KEYSWITCHES))


INSTRUMENT_CATALOG: dict[str, InstrumentSpec] = {
    # Strings
    "violins_1": InstrumentSpec("violins_1", "strings", "strings", 55, 100, 0, 0, 48, "G", 2, -4.5, 1.5, abbr="Vln.1"),
    "violins_2": InstrumentSpec("violins_2", "strings", "strings", 55, 96, 0, 0, 48, "G", 2, -2.5, 2.5, abbr="Vln.2"),
    "violas": InstrumentSpec("violas", "strings", "strings", 48, 88, 0, 0, 48, "C", 3, 2.2, 2.5, abbr="Vla."),
    "cellos": InstrumentSpec("cellos", "strings", "strings", 36, 76, 0, 0, 48, "F", 4, 4.2, 1.8, abbr="Vc."),
    "contrabasses": InstrumentSpec(
        "contrabasses", "strings", "strings", 28, 60, 12, 7, 48, "F", 4, 5.5, 3.6, abbr="Cb."
    ),
    # Woodwinds
    "piccolo": InstrumentSpec("piccolo", "woodwinds", "flute", 74, 108, -12, -7, 72, "G", 2, -2.0, 5.2, abbr="Picc."),
    "flute": InstrumentSpec("flute", "woodwinds", "flute", 60, 96, 0, 0, 73, "G", 2, -1.2, 5.0, abbr="Fl."),
    "oboe": InstrumentSpec("oboe", "woodwinds", "oboe", 58, 91, 0, 0, 68, "G", 2, 0.8, 5.0, abbr="Ob."),
    "english_horn": InstrumentSpec(
        "english_horn", "woodwinds", "oboe", 52, 81, 7, 4, 69, "G", 2, 1.8, 5.2, abbr="E.H."
    ),
    "Bb_clarinet": InstrumentSpec(
        "Bb_clarinet", "woodwinds", "clarinet", 50, 91, 2, 1, 71, "G", 2, -1.4, 6.2, abbr="Bb Cl."
    ),
    "bass_clarinet": InstrumentSpec(
        "bass_clarinet", "woodwinds", "clarinet", 34, 72, 14, 8, 71, "G", 2, -0.2, 6.5, abbr="B.Cl."
    ),
    "bassoon": InstrumentSpec("bassoon", "woodwinds", "bassoon", 34, 75, 0, 0, 70, "F", 4, 1.2, 6.2, abbr="Bsn."),
    "contrabassoon": InstrumentSpec(
        "contrabassoon", "woodwinds", "bassoon", 22, 53, 12, 7, 70, "F", 4, 2.4, 6.5, abbr="Cbsn."
    ),
    "Eb_alto_sax": InstrumentSpec(
        "Eb_alto_sax", "woodwinds", "sax", 49, 81, 9, 5, 65, "G", 2, -2.8, 6.0, abbr="A.Sax"
    ),
    "Bb_tenor_sax": InstrumentSpec(
        "Bb_tenor_sax", "woodwinds", "sax", 44, 76, 14, 8, 66, "G", 2, -2.2, 6.8, abbr="T.Sax"
    ),
    # Brass
    "F_horn": InstrumentSpec("F_horn", "brass", "horn", 35, 77, 7, 4, 60, "G", 2, -3.5, 8.0, abbr="F Hn."),
    "Bb_trumpet": InstrumentSpec("Bb_trumpet", "brass", "brass", 52, 84, 2, 1, 56, "G", 2, 1.5, 8.2, abbr="Bb Tpt."),
    "trombone": InstrumentSpec("trombone", "brass", "brass", 40, 72, 0, 0, 57, "F", 4, 3.2, 8.2, abbr="Tbn."),
    "bass_trombone": InstrumentSpec(
        "bass_trombone", "brass", "brass", 34, 65, 0, 0, 57, "F", 4, 4.2, 8.4, abbr="B.Tbn."
    ),
    "tuba": InstrumentSpec("tuba", "brass", "brass", 29, 58, 0, 0, 58, "F", 4, 5.2, 8.5, abbr="Tba."),
    # Percussion
    "timpani": InstrumentSpec(
        "timpani", "percussion", "timpani", 38, 57, 0, 0, 47, "F", 4, -1.8, 10.0, abbr="Timp."
    ),
    "snare_drum": InstrumentSpec(
        "snare_drum", "percussion", "snare", 36, 40, 0, 0, 0, "percussion", 3, 0.2, 10.2, is_percussion=True, abbr="S.D."
    ),
    "bass_drum": InstrumentSpec(
        "bass_drum", "percussion", "bass_drum", 35, 36, 0, 0, 0, "percussion", 3, 1.6, 10.4, is_percussion=True, abbr="B.D."
    ),
    "cymbals": InstrumentSpec(
        "cymbals", "percussion", "cymbal", 49, 57, 0, 0, 0, "percussion", 3, 2.8, 10.2, is_percussion=True, abbr="Cym."
    ),
    "glockenspiel": InstrumentSpec(
        "glockenspiel", "percussion", "mallet", 79, 108, -24, -14, 9, "G", 2, -4.0, 9.4, abbr="Glock."
    ),
    "marimba": InstrumentSpec("marimba", "percussion", "mallet", 45, 96, 0, 0, 12, "G", 2, -3.2, 9.8, abbr="Mar."),
    # Harp & Choir
    "harp": InstrumentSpec(
        "harp", "harp_choir", "harp", 23, 103, 0, 0, 46, "G", 2, -6.2, 3.2, use_sustain_pedal=True, abbr="Hrp."
    ),
    "choir_soprano": InstrumentSpec(
        "choir_soprano", "harp_choir", "choir", 60, 81, 0, 0, 52, "G", 2, -2.0, 11.8, use_sustain_pedal=False, abbr="Sop."
    ),
    "choir_alto": InstrumentSpec(
        "choir_alto", "harp_choir", "choir", 55, 76, 0, 0, 52, "G", 2, -0.7, 11.8, use_sustain_pedal=False, abbr="Alt."
    ),
    "choir_tenor": InstrumentSpec(
        "choir_tenor", "harp_choir", "choir", 48, 69, 0, 0, 52, "G", 2, 0.7, 11.8, use_sustain_pedal=False, abbr="Ten."
    ),
    "choir_bass": InstrumentSpec(
        "choir_bass", "harp_choir", "choir", 40, 64, 0, 0, 52, "F", 4, 2.0, 11.8, use_sustain_pedal=False, abbr="Bas."
    ),
}

_INSTRUMENT_ALIASES: dict[str, str] = {
    k.lower(): k for k in INSTRUMENT_CATALOG
}
_INSTRUMENT_ALIASES.update(
    {
        "violin_1": "violins_1",
        "violin1": "violins_1",
        "violin_2": "violins_2",
        "violin2": "violins_2",
        "viola": "violas",
        "cello": "cellos",
        "contrabass": "contrabasses",
        "double_bass": "contrabasses",
        "clarinet": "Bb_clarinet",
        "bb_clarinet": "Bb_clarinet",
        "horn": "F_horn",
        "french_horn": "F_horn",
        "f_horn": "F_horn",
        "trumpet": "Bb_trumpet",
        "bb_trumpet": "Bb_trumpet",
        "tenor_sax": "Bb_tenor_sax",
        "bb_tenor_sax": "Bb_tenor_sax",
        "alto_sax": "Eb_alto_sax",
        "eb_alto_sax": "Eb_alto_sax",
        "soprano": "choir_soprano",
        "alto": "choir_alto",
        "tenor": "choir_tenor",
        "bass": "choir_bass",
    }
)


class ScoreOrchestrationError(ValueError):
    """Raised when scoring, orchestration, MIDI FX, or export inputs are invalid."""


# -- Data models -------------------------------------------------------------------------------------------


@dataclass
class NoteEvent:
    """Canonical note event in MIDI ticks."""

    tick_on: int
    tick_off: int
    pitch: int
    velocity: int = 84
    channel: int = 0
    track: int = 1
    articulation: str | None = None
    pitch_bend_cents: float | None = None
    timbre: int | None = None
    pressure: int | None = None

    def copy(self) -> "NoteEvent":
        return NoteEvent(
            tick_on=self.tick_on,
            tick_off=self.tick_off,
            pitch=self.pitch,
            velocity=self.velocity,
            channel=self.channel,
            track=self.track,
            articulation=self.articulation,
            pitch_bend_cents=self.pitch_bend_cents,
            timbre=self.timbre,
            pressure=self.pressure,
        )


@dataclass
class ControlEvent:
    """Canonical CC, pitch-bend, pressure, or program-change event."""

    tick: int
    kind: str  # "cc", "pitch_bend", "pressure", "program"
    channel: int
    param1: int
    param2: int = 0


@dataclass
class TempoSegment:
    """Piecewise-constant SMF tempo segment anchored at a tick."""

    start_tick: int
    mpqn: int  # integer microseconds per quarter note

    @property
    def bpm(self) -> float:
        return 60_000_000.0 / float(self.mpqn)


@dataclass
class ChordSpec:
    """Resolved harmonic chord with pitch classes, bass pitch class, and duration."""

    symbol: str
    root_pc: int
    quality: str
    pcs: tuple[int, ...]
    bass_pc: int
    duration_beats: float
    source_token: str
    roman: str | None = None


@dataclass
class ScalaScale:
    """Parsed Scala ``.scl`` microtonal tuning scale."""

    description: str
    count: int
    intervals_cents: tuple[float, ...]
    period_cents: float
    raw_entries: tuple[str, ...]


# -- Numeric, pitch, and IO helpers ------------------------------------------------------------------------


def _validate_sr(sr: int) -> int:
    if isinstance(sr, bool) or not isinstance(sr, (int, np.integer)) or int(sr) < 8000:
        raise ScoreOrchestrationError(f"sample rate must be an integer >= 8000, got {sr!r}")
    return int(sr)


def _validate_bpm(bpm: float) -> float:
    val = float(bpm)
    if not math.isfinite(val) or val <= 0.0:
        raise ScoreOrchestrationError(f"bpm must be finite and > 0, got {bpm!r}")
    return val


def _validate_tpq(tpq: int) -> int:
    if isinstance(tpq, bool) or not isinstance(tpq, (int, np.integer)) or int(tpq) < 24:
        raise ScoreOrchestrationError(f"tpq must be an integer >= 24, got {tpq!r}")
    return int(tpq)


def _ensure_finite(arr: np.ndarray, label: str = "audio") -> np.ndarray:
    out = np.asarray(arr, dtype=np.float64)
    if out.size and not np.all(np.isfinite(out)):
        raise ScoreOrchestrationError(f"{label} contains NaN or Inf values")
    return out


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
    raise ScoreOrchestrationError(f"expected mono (N,) or stereo (N, 2) audio, got shape {arr.shape}")


def _pan_gains(pan: float) -> tuple[float, float]:
    p = max(-1.0, min(1.0, float(pan)))
    angle = (p + 1.0) * (math.pi * 0.25)
    return math.cos(angle), math.sin(angle)


def db_to_lin(db: float) -> float:
    val = float(db)
    if not math.isfinite(val):
        return 0.0 if val < 0 else 1.0
    return 10.0 ** (val / 20.0)


def lin_to_db(lin: float, floor_db: float = -120.0) -> float:
    val = abs(float(lin))
    if not math.isfinite(val) or val <= 0.0:
        return float(floor_db)
    return max(float(floor_db), 20.0 * math.log10(val))


def midi_to_hz(note: float, a4_hz: float = 440.0) -> float:
    m = float(note)
    if not math.isfinite(m):
        raise ScoreOrchestrationError(f"MIDI note must be finite, got {note!r}")
    return float(a4_hz) * (2.0 ** ((m - 69.0) / 12.0))


def hz_to_midi(freq_hz: float, a4_hz: float = 440.0) -> float:
    f = float(freq_hz)
    if not math.isfinite(f) or f <= 0.0:
        raise ScoreOrchestrationError(f"frequency must be finite and > 0, got {freq_hz!r}")
    return 69.0 + 12.0 * math.log2(f / float(a4_hz))


def note_name_to_midi(note: str | int | float) -> int:
    if isinstance(note, bool):
        raise ScoreOrchestrationError(f"invalid note value {note!r}")
    if isinstance(note, (int, float, np.integer, np.floating)):
        val = float(note)
        if not math.isfinite(val):
            raise ScoreOrchestrationError(f"note value must be finite, got {note!r}")
        return int(round(val))
    match = _NOTE_RE.match(str(note))
    if not match:
        raise ScoreOrchestrationError(f"cannot parse note name {note!r}")
    letter, accidental, octave_str = match.groups()
    semitone = _NOTE_SEMITONES[letter.upper()]
    if accidental == "#":
        semitone += 1
    elif accidental == "b":
        semitone -= 1
    return (int(octave_str) + 1) * 12 + semitone


def parse_pitch_class(name: str) -> int:
    match = _PC_RE.match(str(name))
    if not match:
        raise ScoreOrchestrationError(f"cannot parse pitch class {name!r}")
    letter, acc = match.groups()
    pc = _NOTE_SEMITONES[letter.upper()]
    if acc == "#":
        pc += 1
    elif acc == "b":
        pc -= 1
    return pc % 12


def midi_to_note_name(midi: int, *, prefer_flats: bool = False) -> str:
    m = int(midi)
    names = _FLAT_NAMES if prefer_flats else _SHARP_NAMES
    return f"{names[m % 12]}{(m // 12) - 1}"


def midi_to_step_alter_octave(midi: int, *, prefer_flats: bool = False) -> tuple[str, int, int]:
    m = int(midi)
    table = _FLAT_SPELLING if prefer_flats else _SHARP_SPELLING
    step, alter = table[m % 12]
    octave = (m // 12) - 1
    return step, alter, octave


def parse_key_signature(key: str, mode: str | None = None) -> tuple[int, str, int]:
    """Return ``(tonic_pc, normalized_mode, key_fifths)``."""
    raw = str(key).strip()
    if not raw:
        raise ScoreOrchestrationError("key must not be empty")
    match = re.match(r"^([A-Ga-g])([#b]?)(?:\s*(major|minor|maj|min|m|ionian|aeolian|dorian|phrygian|lydian|mixolydian|locrian))?$", raw, re.IGNORECASE)
    if not match:
        raise ScoreOrchestrationError(f"cannot parse key {key!r}")
    letter, acc, inline_mode = match.groups()
    pc = _NOTE_SEMITONES[letter.upper()]
    if acc == "#":
        pc += 1
    elif acc == "b":
        pc -= 1
    pc %= 12

    eff_mode = (mode or inline_mode or "major").strip().lower()
    if eff_mode in ("maj", "ionian"):
        eff_mode = "major"
    elif eff_mode in ("min", "m", "natural_minor", "aeolian"):
        eff_mode = "minor"
    if eff_mode not in SCALES:
        raise ScoreOrchestrationError(f"unsupported mode {eff_mode!r}")

    # Relative major fifths offset for modal key signatures.
    mode_offsets = {
        "major": 0,
        "dorian": -2,
        "phrygian": -4,
        "lydian": -5,
        "mixolydian": -7,
        "minor": 3,
        "harmonic_minor": 3,
        "melodic_minor": 3,
        "locrian": -11,
        "phrygian_dominant": -4,
        "lydian_dominant": -5,
    }
    if eff_mode in ("minor", "harmonic_minor", "melodic_minor"):
        fifths = _MINOR_KEY_FIFTHS.get(pc, 0)
    else:
        rel_maj = (pc + mode_offsets.get(eff_mode, 0)) % 12
        fifths = _MAJOR_KEY_FIFTHS.get(rel_maj, 0)
    return pc, eff_mode, int(fifths)


def parse_time_signature(spec: Any) -> tuple[int, int]:
    if spec is None:
        return 4, 4
    if isinstance(spec, str):
        parts = spec.strip().split("/")
        if len(parts) != 2:
            raise ScoreOrchestrationError(f"invalid time signature {spec!r}")
        num, den = int(parts[0]), int(parts[1])
    elif isinstance(spec, Sequence) and len(spec) == 2:
        num, den = int(spec[0]), int(spec[1])
    else:
        raise ScoreOrchestrationError(f"invalid time signature {spec!r}")
    if num <= 0 or den not in (1, 2, 4, 8, 16, 32):
        raise ScoreOrchestrationError(f"invalid time signature {num}/{den}")
    return num, den


def resolve_instrument(name: str) -> InstrumentSpec:
    raw = str(name).strip()
    if raw in INSTRUMENT_CATALOG:
        return INSTRUMENT_CATALOG[raw]
    key = _INSTRUMENT_ALIASES.get(raw.lower())
    if key is not None:
        return INSTRUMENT_CATALOG[key]
    raise ScoreOrchestrationError(f"unknown instrument {name!r}")


def _safe_out_filename(raw: Any, default: str) -> str:
    if raw is None:
        return default
    name = str(raw).strip()
    if not name or "/" in name or "\\" in name or name in (".", "..") or name.startswith("."):
        raise ScoreOrchestrationError(f"output filename must be a plain filename inside out_dir, got {raw!r}")
    return name


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_float32_wav(path: Path, stereo: np.ndarray, sr: int) -> None:
    pcm = np.ascontiguousarray(stereo, dtype="<f4").tobytes()
    data_size = len(pcm)
    byte_rate = sr * 2 * 4
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_size,
        b"WAVE",
        b"fmt ",
        16,
        3,  # IEEE float
        2,
        sr,
        byte_rate,
        8,
        32,
        b"data",
        data_size,
    )
    path.write_bytes(header + pcm)


def write_wav(
    path: str | Path,
    audio: np.ndarray,
    sr: int = DEFAULT_SR,
    bit_depth: int | str = 24,
    *,
    clip: bool = True,
) -> dict[str, Any]:
    sr_i = _validate_sr(sr)
    stereo = _to_stereo(_ensure_finite(audio, "audio"))
    if clip:
        stereo = np.clip(stereo, -1.0, 1.0)
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    bd = str(bit_depth).strip().lower()
    if bd in ("float32", "f32", "32", "32f"):
        _write_float32_wav(dest, stereo, sr_i)
        fmt_name, bits = "float32", 32
    elif bd in ("24", "pcm24", "s24"):
        scaled = np.clip(np.round(stereo * 8388607.0), -8388608, 8388607).astype("<i4")
        raw3 = scaled.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
        with wave.open(str(dest), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(3)
            wf.setframerate(sr_i)
            wf.writeframes(raw3)
        fmt_name, bits = "pcm24", 24
    elif bd in ("16", "pcm16", "s16"):
        scaled = np.clip(np.round(stereo * 32767.0), -32768, 32767).astype("<i2")
        with wave.open(str(dest), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr_i)
            wf.writeframes(scaled.tobytes())
        fmt_name, bits = "pcm16", 16
    else:
        raise ScoreOrchestrationError(f"unsupported bit_depth {bit_depth!r}; expected 24, 16, or 'float32'")
    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    rms = float(np.sqrt(np.mean(stereo * stereo))) if stereo.size else 0.0
    return {
        "file": dest.name,
        "sr": sr_i,
        "channels": 2,
        "frames": int(stereo.shape[0]),
        "duration_s": round(stereo.shape[0] / float(sr_i), 6),
        "format": fmt_name,
        "bit_depth": bits,
        "bytes": int(dest.stat().st_size),
        "peak": round(peak, 6),
        "rms": round(rms, 6),
        "peak_dbfs": round(lin_to_db(peak), 3),
        "rms_dbfs": round(lin_to_db(rms), 3),
        "sha256": sha256_file(dest),
    }


# -- Real SMF Type 1 encoder & parser ----------------------------------------------------------------------


def _encode_vlq(value: int) -> bytes:
    val = max(0, int(value))
    out = [val & 0x7F]
    val >>= 7
    while val:
        out.append((val & 0x7F) | 0x80)
        val >>= 7
    out.reverse()
    return bytes(out)


def _decode_vlq(data: bytes, pos: int, end: int) -> tuple[int, int]:
    val = 0
    for _ in range(4):
        if pos >= end:
            raise ScoreOrchestrationError("truncated MIDI VLQ")
        byte = data[pos]
        pos += 1
        val = (val << 7) | (byte & 0x7F)
        if not (byte & 0x80):
            return val, pos
    raise ScoreOrchestrationError("MIDI VLQ exceeded 4 bytes")


def _meta_event(meta_type: int, payload: bytes) -> bytes:
    return bytes([0xFF, meta_type]) + _encode_vlq(len(payload)) + payload


def _track_name_bytes(name: str) -> bytes:
    return _meta_event(0x03, name.encode("utf-8"))


def _marker_bytes(text: str) -> bytes:
    return _meta_event(0x06, text.encode("utf-8"))


def _tempo_bytes(mpqn: int) -> bytes:
    clamped = max(1, min(0xFFFFFF, int(mpqn)))
    return _meta_event(0x51, clamped.to_bytes(3, "big"))


def _time_sig_bytes(num: int, den: int) -> bytes:
    den_pow = int(round(math.log2(den)))
    return _meta_event(0x58, bytes([num & 0xFF, den_pow & 0xFF, 24, 8]))


def _key_sig_bytes(fifths: int, is_minor: bool) -> bytes:
    sf = max(-7, min(7, int(fifths))) & 0xFF
    mi = 1 if is_minor else 0
    return _meta_event(0x59, bytes([sf, mi]))


def _build_track_chunk(events: Sequence[tuple[int, int, bytes]]) -> bytes:
    """Build one ``MTrk`` chunk from ``(abs_tick, sort_order, raw_event_bytes)`` tuples."""
    ordered = sorted(events, key=lambda item: (int(item[0]), int(item[1])))
    buf = bytearray()
    prev_tick = 0
    for tick, _order, payload in ordered:
        t = max(prev_tick, int(tick))
        buf.extend(_encode_vlq(t - prev_tick))
        buf.extend(payload)
        prev_tick = t
    buf.extend(b"\x00\xFF\x2F\x00")
    return b"MTrk" + struct.pack(">I", len(buf)) + bytes(buf)


def encode_smf_type1(tracks_events: Sequence[Sequence[tuple[int, int, bytes]]], tpq: int = DEFAULT_TPQ) -> bytes:
    tpq_i = _validate_tpq(tpq)
    if not tracks_events:
        raise ScoreOrchestrationError("SMF Type 1 requires at least one track")
    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks_events), tpq_i)
    chunks = [_build_track_chunk(evs) for evs in tracks_events]
    return header + b"".join(chunks)


def write_smf_type1(
    path: str | Path,
    tracks_events: Sequence[Sequence[tuple[int, int, bytes]]],
    tpq: int = DEFAULT_TPQ,
) -> dict[str, Any]:
    raw = encode_smf_type1(tracks_events, tpq=tpq)
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    return {
        "file": dest.name,
        "format": 1,
        "tpq": int(tpq),
        "track_count": len(tracks_events),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def compile_smf_tracks(
    *,
    notes: Sequence[NoteEvent],
    controls: Sequence[ControlEvent] = (),
    tempo_segments: Sequence[TempoSegment],
    time_sig: tuple[int, int] = (4, 4),
    key_fifths: int = 0,
    is_minor: bool = False,
    track_names: Mapping[int, str] | None = None,
    markers: Sequence[tuple[int, str]] = (),
    tpq: int = DEFAULT_TPQ,
    title: str = "Score",
    keyswitch_events: Sequence[tuple[int, int, int, int]] = (),  # (tick, ch, track, pitch)
) -> list[list[tuple[int, int, bytes]]]:
    """Compile structured musical objects into SMF Type 1 track event lists."""
    t0: list[tuple[int, int, bytes]] = [
        (0, 0, _track_name_bytes(title)),
        (0, 1, _time_sig_bytes(time_sig[0], time_sig[1])),
        (0, 2, _key_sig_bytes(key_fifths, is_minor)),
    ]
    for idx, seg in enumerate(sorted(tempo_segments, key=lambda s: s.start_tick)):
        t0.append((max(0, int(seg.start_tick)), 3 + (idx if seg.start_tick == 0 else 0), _tempo_bytes(seg.mpqn)))
    for tick, label in markers:
        t0.append((max(0, int(tick)), 10, _marker_bytes(str(label))))

    track_ids = sorted(
        {int(n.track) for n in notes}
        | {int(k[2]) for k in keyswitch_events}
        | (set(track_names.keys()) if track_names else set())
    )
    if not track_ids:
        track_ids = [1]

    track_map: dict[int, list[tuple[int, int, bytes]]] = {}
    for tid in track_ids:
        name = (track_names or {}).get(tid, f"Track {tid}")
        track_map[tid] = [(0, 0, _track_name_bytes(name))]

    ch_to_track: dict[int, int] = {}
    for n in notes:
        ch_to_track.setdefault(int(n.channel), int(n.track))
    for _tick, ch, tid, _pitch in keyswitch_events:
        ch_to_track.setdefault(int(ch), int(tid))

    for ctrl in controls:
        ch = max(0, min(15, int(ctrl.channel)))
        tid = ch_to_track.get(ch, track_ids[0])
        bucket = track_map.setdefault(tid, [(0, 0, _track_name_bytes(f"Track {tid}"))])
        tick = max(0, int(ctrl.tick))
        if ctrl.kind == "program":
            bucket.append((tick, 15, bytes([0xC0 | ch, max(0, min(127, int(ctrl.param1)))])))
        elif ctrl.kind == "cc":
            bucket.append(
                (tick, 20, bytes([0xB0 | ch, max(0, min(127, int(ctrl.param1))), max(0, min(127, int(ctrl.param2)))]))
            )
        elif ctrl.kind == "pitch_bend":
            val14 = max(0, min(16383, int(ctrl.param1)))
            bucket.append((tick, 22, bytes([0xE0 | ch, val14 & 0x7F, (val14 >> 7) & 0x7F])))
        elif ctrl.kind == "pressure":
            bucket.append((tick, 25, bytes([0xD0 | ch, max(0, min(127, int(ctrl.param1)))])))

    for tick, ch, tid, ks_pitch in keyswitch_events:
        c = max(0, min(15, int(ch)))
        p = max(0, min(127, int(ks_pitch)))
        t_on = max(0, int(tick))
        t_off = t_on + max(8, tpq // 32)
        bucket = track_map.setdefault(int(tid), [(0, 0, _track_name_bytes(f"Track {tid}"))])
        bucket.append((t_on, 30, bytes([0x90 | c, p, 96])))
        bucket.append((t_off, 28, bytes([0x80 | c, p, 0])))

    for n in notes:
        c = max(0, min(15, int(n.channel)))
        p = max(0, min(127, int(n.pitch)))
        v = max(1, min(127, int(n.velocity)))
        t_on = max(0, int(n.tick_on))
        t_off = max(t_on + 1, int(n.tick_off))
        bucket = track_map.setdefault(int(n.track), [(0, 0, _track_name_bytes(f"Track {n.track}"))])
        # Note-off sorts before note-on at identical ticks so repeated notes re-trigger cleanly.
        bucket.append((t_on, 40, bytes([0x90 | c, p, v])))
        bucket.append((t_off, 35, bytes([0x80 | c, p, 0])))

    return [t0] + [track_map[tid] for tid in sorted(track_map.keys())]


def parse_smf(source: bytes | str | Path) -> dict[str, Any]:
    """Parse an SMF Type 0 or Type 1 MIDI file and validate exact chunk lengths."""
    data = source if isinstance(source, (bytes, bytearray)) else Path(source).read_bytes()
    if len(data) < 14 or data[:4] != b"MThd":
        raise ScoreOrchestrationError("invalid SMF header (missing MThd)")
    hdr_len, fmt, n_tracks, tpq = struct.unpack_from(">IHHH", data, 4)
    if hdr_len < 6:
        raise ScoreOrchestrationError(f"invalid MThd length {hdr_len}")
    if tpq & 0x8000:
        raise ScoreOrchestrationError("SMPTE ticks-per-frame SMF division is not supported")

    pos = 8 + hdr_len
    tempo_segments: list[TempoSegment] = []
    time_sig = (4, 4)
    notes: list[NoteEvent] = []
    controls: list[ControlEvent] = []
    track_names: dict[int, str] = {}
    markers: list[tuple[int, str]] = []
    track_lengths: list[int] = []

    for trk_idx in range(n_tracks):
        if pos + 8 > len(data) or data[pos : pos + 4] != b"MTrk":
            raise ScoreOrchestrationError(f"missing MTrk header for track {trk_idx}")
        trk_len = struct.unpack_from(">I", data, pos + 4)[0]
        trk_start = pos + 8
        trk_end = trk_start + trk_len
        if trk_end > len(data):
            raise ScoreOrchestrationError(f"truncated MTrk chunk for track {trk_idx}")
        track_lengths.append(int(trk_len))

        cur = trk_start
        abs_tick = 0
        running_status = 0
        active: dict[tuple[int, int], list[tuple[int, int]]] = {}

        while cur < trk_end:
            delta, cur = _decode_vlq(data, cur, trk_end)
            abs_tick += delta
            if cur >= trk_end:
                raise ScoreOrchestrationError("unexpected end of MIDI track")
            byte = data[cur]
            if byte == 0xFF:
                cur += 1
                if cur >= trk_end:
                    raise ScoreOrchestrationError("truncated MIDI meta event")
                meta_type = data[cur]
                cur += 1
                length, cur = _decode_vlq(data, cur, trk_end)
                if cur + length > trk_end:
                    raise ScoreOrchestrationError("truncated MIDI meta payload")
                payload = data[cur : cur + length]
                cur += length
                if meta_type == 0x51 and len(payload) == 3:
                    mpqn = int.from_bytes(payload, "big")
                    tempo_segments.append(TempoSegment(abs_tick, mpqn))
                elif meta_type == 0x58 and len(payload) >= 2:
                    time_sig = (int(payload[0]), 1 << int(payload[1]))
                elif meta_type == 0x03:
                    track_names[trk_idx] = payload.decode("utf-8", errors="replace")
                elif meta_type == 0x06:
                    markers.append((abs_tick, payload.decode("utf-8", errors="replace")))
                elif meta_type == 0x2F:
                    break
            elif byte in (0xF0, 0xF7):
                cur += 1
                length, cur = _decode_vlq(data, cur, trk_end)
                cur += length
            else:
                if byte & 0x80:
                    status = byte
                    running_status = status
                    cur += 1
                else:
                    if not running_status:
                        raise ScoreOrchestrationError("MIDI running status without prior status byte")
                    status = running_status
                ev_type = status & 0xF0
                ch = status & 0x0F
                if ev_type in (0xC0, 0xD0):
                    if cur + 1 > trk_end:
                        raise ScoreOrchestrationError("truncated 1-byte MIDI event")
                    d1 = data[cur]
                    cur += 1
                    kind = "program" if ev_type == 0xC0 else "pressure"
                    controls.append(ControlEvent(abs_tick, kind, ch, d1))
                elif ev_type in (0x80, 0x90, 0xA0, 0xB0, 0xE0):
                    if cur + 2 > trk_end:
                        raise ScoreOrchestrationError("truncated 2-byte MIDI event")
                    d1, d2 = data[cur], data[cur + 1]
                    cur += 2
                    if ev_type == 0x90 and d2 > 0:
                        active.setdefault((ch, d1), []).append((abs_tick, d2))
                    elif ev_type == 0x80 or (ev_type == 0x90 and d2 == 0):
                        stack = active.get((ch, d1))
                        if stack:
                            t_on, vel = stack.pop(0)
                            notes.append(NoteEvent(t_on, max(t_on + 1, abs_tick), d1, vel, ch, trk_idx))
                    elif ev_type == 0xB0:
                        controls.append(ControlEvent(abs_tick, "cc", ch, d1, d2))
                    elif ev_type == 0xE0:
                        controls.append(ControlEvent(abs_tick, "pitch_bend", ch, d1 | (d2 << 7)))
                else:
                    raise ScoreOrchestrationError(f"unsupported MIDI status 0x{status:02X}")

        pos = trk_end

    if not tempo_segments:
        tempo_segments = [TempoSegment(0, 500000)]
    tempo_segments.sort(key=lambda s: s.start_tick)
    notes.sort(key=lambda n: (n.tick_on, n.channel, n.pitch, n.track))
    return {
        "format": int(fmt),
        "track_count": int(n_tracks),
        "tpq": int(tpq),
        "track_lengths": track_lengths,
        "tempo_segments": tempo_segments,
        "time_sig": time_sig,
        "track_names": track_names,
        "markers": markers,
        "notes": notes,
        "controls": controls,
    }


def tick_to_seconds(tick: float, tempo_segments: Sequence[TempoSegment], tpq: int) -> float:
    """Integrate exact piecewise-constant tempo segments to convert MIDI tick to seconds."""
    target = float(tick)
    if target <= 0.0:
        return 0.0
    segs = sorted(tempo_segments, key=lambda s: s.start_tick)
    if not segs or segs[0].start_tick > 0:
        segs.insert(0, TempoSegment(0, 500000))
    elapsed_s = 0.0
    for idx, seg in enumerate(segs):
        seg_start = float(seg.start_tick)
        seg_end = float(segs[idx + 1].start_tick) if idx + 1 < len(segs) else math.inf
        if target <= seg_start:
            break
        span = min(target, seg_end) - seg_start
        if span > 0.0:
            elapsed_s += (span / float(tpq)) * (float(seg.mpqn) / 1_000_000.0)
        if target <= seg_end:
            break
    return elapsed_s


# -- MusicXML 3.1 score-partwise exporter ------------------------------------------------------------------


def _duration_type_and_dots(duration_ticks: int, tpq: int) -> tuple[str | None, int]:
    ratio = duration_ticks / float(tpq)
    table = (
        (4.0, "whole", 0),
        (3.0, "half", 1),
        (2.0, "half", 0),
        (1.5, "quarter", 1),
        (1.0, "quarter", 0),
        (0.75, "eighth", 1),
        (0.5, "eighth", 0),
        (0.375, "16th", 1),
        (0.25, "16th", 0),
        (0.125, "32nd", 0),
    )
    for target, label, dots in table:
        if abs(ratio - target) < 1e-3:
            return label, dots
    return None, 0


def _append_xml_note(
    measure_el: ET.Element,
    *,
    pitch_midi: int | None,
    duration: int,
    tpq: int,
    is_chord: bool = False,
    prefer_flats: bool = False,
    tie_start: bool = False,
    tie_stop: bool = False,
    is_percussion: bool = False,
) -> None:
    note_el = ET.SubElement(measure_el, "note")
    if is_chord:
        ET.SubElement(note_el, "chord")
    if pitch_midi is None:
        ET.SubElement(note_el, "rest")
    elif is_percussion:
        unpitched = ET.SubElement(note_el, "unpitched")
        ET.SubElement(unpitched, "display-step").text = "C"
        ET.SubElement(unpitched, "display-octave").text = "5"
    else:
        step, alter, octave = midi_to_step_alter_octave(pitch_midi, prefer_flats=prefer_flats)
        pitch_el = ET.SubElement(note_el, "pitch")
        ET.SubElement(pitch_el, "step").text = step
        if alter != 0:
            ET.SubElement(pitch_el, "alter").text = str(alter)
        ET.SubElement(pitch_el, "octave").text = str(octave)
    ET.SubElement(note_el, "duration").text = str(max(1, int(duration)))
    if tie_stop:
        ET.SubElement(note_el, "tie", {"type": "stop"})
    if tie_start:
        ET.SubElement(note_el, "tie", {"type": "start"})
    ET.SubElement(note_el, "voice").text = "1"
    note_type, dots = _duration_type_and_dots(duration, tpq)
    if note_type is not None:
        ET.SubElement(note_el, "type").text = note_type
        for _ in range(dots):
            ET.SubElement(note_el, "dot")
    if tie_start or tie_stop:
        notations = ET.SubElement(note_el, "notations")
        if tie_stop:
            ET.SubElement(notations, "tied", {"type": "stop"})
        if tie_start:
            ET.SubElement(notations, "tied", {"type": "start"})


def write_musicxml_score(
    path: str | Path,
    *,
    title: str,
    parts: Sequence[dict[str, Any]],
    tempo_segments: Sequence[TempoSegment],
    time_sig: tuple[int, int],
    key_fifths: int,
    is_minor: bool,
    tpq: int = DEFAULT_TPQ,
    total_bars: int,
) -> dict[str, Any]:
    """Write a well-formed MusicXML 3.1 ``score-partwise`` document."""
    root = ET.Element("score-partwise", {"version": "3.1"})
    work = ET.SubElement(root, "work")
    ET.SubElement(work, "work-title").text = title
    ident = ET.SubElement(root, "identification")
    enc = ET.SubElement(ident, "encoding")
    ET.SubElement(enc, "software").text = "score_orchestration"

    part_list = ET.SubElement(root, "part-list")
    for idx, part in enumerate(parts, start=1):
        pid = f"P{idx}"
        sp = ET.SubElement(part_list, "score-part", {"id": pid})
        ET.SubElement(sp, "part-name").text = str(part["name"])
        if part.get("abbr"):
            ET.SubElement(sp, "part-abbreviation").text = str(part["abbr"])
        si = ET.SubElement(sp, "score-instrument", {"id": f"{pid}-I1"})
        ET.SubElement(si, "instrument-name").text = str(part["name"])
        mi = ET.SubElement(sp, "midi-instrument", {"id": f"{pid}-I1"})
        ET.SubElement(mi, "midi-channel").text = str(int(part.get("midi_channel", 0)) + 1)
        ET.SubElement(mi, "midi-program").text = str(int(part.get("gm_program", 0)) + 1)

    num, den = time_sig
    measure_ticks = int(round(num * (4.0 / den) * tpq))
    prefer_flats = key_fifths < 0
    tempo_by_bar: dict[int, float] = {}
    for seg in tempo_segments:
        bar_idx = int(seg.start_tick // measure_ticks) + 1
        tempo_by_bar[bar_idx] = seg.bpm

    for idx, part in enumerate(parts, start=1):
        pid = f"P{idx}"
        part_el = ET.SubElement(root, "part", {"id": pid})
        transpose_semitones = int(part.get("transpose_semitones", 0))
        transpose_diatonic = int(part.get("transpose_diatonic", 0))
        is_perc = bool(part.get("is_percussion", False))
        # Notes written into MusicXML for transposing parts use written pitch.
        raw_notes: list[NoteEvent] = list(part.get("notes", ()))
        # Split notes across barlines and store (start_in_bar, dur, written_pitch, tie_start, tie_stop).
        bar_slices: dict[int, list[tuple[int, int, int, bool, bool]]] = {b: [] for b in range(1, total_bars + 1)}
        for n in raw_notes:
            start = max(0, int(n.tick_on))
            end = max(start + 1, int(n.tick_off))
            written = n.pitch if is_perc else max(0, min(127, int(n.pitch) + transpose_semitones))
            cur = start
            first = True
            while cur < end:
                b_num = (cur // measure_ticks) + 1
                if b_num > total_bars:
                    break
                b_end = b_num * measure_ticks
                seg_end = min(end, b_end)
                bar_slices[b_num].append((cur - (b_num - 1) * measure_ticks, seg_end - cur, written, seg_end < end, not first))
                cur = seg_end
                first = False

        for b_num in range(1, total_bars + 1):
            m_el = ET.SubElement(part_el, "measure", {"number": str(b_num)})
            if b_num == 1:
                attrs = ET.SubElement(m_el, "attributes")
                ET.SubElement(attrs, "divisions").text = str(tpq)
                key_el = ET.SubElement(attrs, "key")
                ET.SubElement(key_el, "fifths").text = str(int(key_fifths))
                ET.SubElement(key_el, "mode").text = "minor" if is_minor else "major"
                time_el = ET.SubElement(attrs, "time")
                ET.SubElement(time_el, "beats").text = str(num)
                ET.SubElement(time_el, "beat-type").text = str(den)
                clef_el = ET.SubElement(attrs, "clef")
                ET.SubElement(clef_el, "sign").text = str(part.get("clef_sign", "G"))
                ET.SubElement(clef_el, "line").text = str(part.get("clef_line", 2))
                if transpose_semitones != 0 and not is_perc:
                    tr_el = ET.SubElement(attrs, "transpose")
                    # MusicXML chromatic = sounding - written = -transpose_semitones.
                    ET.SubElement(tr_el, "diatonic").text = str(-transpose_diatonic)
                    ET.SubElement(tr_el, "chromatic").text = str(-transpose_semitones)

            if idx == 1 and b_num in tempo_by_bar:
                bpm_val = round(tempo_by_bar[b_num], 2)
                dir_el = ET.SubElement(m_el, "direction", {"placement": "above"})
                dt_el = ET.SubElement(dir_el, "direction-type")
                metro = ET.SubElement(dt_el, "metronome")
                ET.SubElement(metro, "beat-unit").text = "quarter"
                ET.SubElement(metro, "per-minute").text = f"{bpm_val:.2f}"
                ET.SubElement(dir_el, "sound", {"tempo": f"{bpm_val:.2f}"})

            slices = sorted(bar_slices[b_num], key=lambda s: (s[0], s[2]))
            if not slices:
                _append_xml_note(m_el, pitch_midi=None, duration=measure_ticks, tpq=tpq, is_percussion=is_perc)
                continue

            # Group simultaneous onsets into chords and pad gaps with rests.
            cursor = 0
            pos_i = 0
            while pos_i < len(slices):
                onset = slices[pos_i][0]
                if onset > cursor:
                    _append_xml_note(m_el, pitch_midi=None, duration=onset - cursor, tpq=tpq)
                    cursor = onset
                group = []
                while pos_i < len(slices) and slices[pos_i][0] == onset:
                    group.append(slices[pos_i])
                    pos_i += 1
                next_onset = slices[pos_i][0] if pos_i < len(slices) else measure_ticks
                group_dur = max(1, min(group[0][1], max(1, next_onset - onset)))
                for g_idx, (_s_on, _s_dur, w_pitch, t_start, t_stop) in enumerate(group):
                    _append_xml_note(
                        m_el,
                        pitch_midi=w_pitch,
                        duration=group_dur,
                        tpq=tpq,
                        is_chord=g_idx > 0,
                        prefer_flats=prefer_flats,
                        tie_start=t_start,
                        tie_stop=t_stop,
                        is_percussion=is_perc,
                    )
                cursor = onset + group_dur
            if cursor < measure_ticks:
                _append_xml_note(m_el, pitch_midi=None, duration=measure_ticks - cursor, tpq=tpq)

    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="  ")
    xml_bytes = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8")
    dest.write_bytes(xml_bytes)
    return {
        "file": dest.name,
        "parts": len(parts),
        "measures": int(total_bars),
        "bytes": len(xml_bytes),
        "sha256": hashlib.sha256(xml_bytes).hexdigest(),
    }


# -- Harmony: Roman numerals, modal, and Neo-Riemannian PLR ------------------------------------------------


def neo_riemannian_step(root_pc: int, quality: str, op: str) -> tuple[int, str]:
    """Apply a single Neo-Riemannian involution (``P``, ``L``, or ``R``) to a triad."""
    r = int(root_pc) % 12
    q = str(quality).strip().lower()
    if q not in ("maj", "min"):
        raise ScoreOrchestrationError(f"Neo-Riemannian {op!r} requires a major or minor triad, got {quality!r}")
    code = str(op).strip().upper()
    if code == "P":
        return r, ("min" if q == "maj" else "maj")
    if code == "L":
        return ((r + 4) % 12, "min") if q == "maj" else ((r + 8) % 12, "maj")
    if code == "R":
        return ((r + 9) % 12, "min") if q == "maj" else ((r + 3) % 12, "maj")
    raise ScoreOrchestrationError(f"unsupported Neo-Riemannian operation {op!r}; expected P, L, R, or S")


def apply_neo_riemannian(root_pc: int, quality: str, ops: str) -> tuple[int, str]:
    """Apply a sequence of Neo-Riemannian transforms (supports ``P``, ``L``, ``R``, and ``S``=``LPR``)."""
    expanded = str(ops).strip().upper().replace("S", "LPR")
    r, q = int(root_pc) % 12, ("maj" if str(quality).lower() in ("maj", "major") else "min")
    for ch in expanded:
        if ch.isspace() or ch in ("-", ">"):
            continue
        r, q = neo_riemannian_step(r, q, ch)
    return r, q


def _chord_symbol_label(root_pc: int, quality: str, bass_pc: int | None = None, *, prefer_flats: bool = False) -> str:
    names = _FLAT_NAMES if prefer_flats else _SHARP_NAMES
    suffix = "" if quality == "maj" else ("m" if quality == "min" else quality)
    label = f"{names[root_pc % 12]}{suffix}"
    if bass_pc is not None and (bass_pc % 12) != (root_pc % 12):
        label += f"/{names[bass_pc % 12]}"
    return label


def parse_chord_token(
    token: str | Mapping[str, Any],
    *,
    tonic_pc: int = 0,
    mode: str = "major",
    default_beats: float = 4.0,
    prev_chord: ChordSpec | None = None,
) -> ChordSpec:
    """Parse a Roman numeral, explicit chord symbol, or Neo-Riemannian op dict/string."""
    beats = float(default_beats)
    source_tok = token if isinstance(token, str) else json.dumps(token, sort_keys=True)
    if isinstance(token, Mapping):
        beats = float(token.get("beats", default_beats))
        if "nr_op" in token or "transform" in token:
            op = str(token.get("nr_op", token.get("transform", "")))
            if "from" in token:
                base = parse_chord_token(str(token["from"]), tonic_pc=tonic_pc, mode=mode, default_beats=beats)
                base_r, base_q = base.root_pc, base.quality
            elif prev_chord is not None:
                base_r, base_q = prev_chord.root_pc, prev_chord.quality
            else:
                base_r, base_q = tonic_pc, ("min" if "minor" in mode or mode in ("dorian", "phrygian", "aeolian") else "maj")
            r, q = apply_neo_riemannian(base_r, base_q, op)
            ivs = CHORD_INTERVALS[q]
            pcs = tuple((r + iv) % 12 for iv in ivs)
            return ChordSpec(_chord_symbol_label(r, q), r, q, pcs, r, beats, source_tok, roman=None)
        if "chord" in token:
            return parse_chord_token(str(token["chord"]), tonic_pc=tonic_pc, mode=mode, default_beats=beats, prev_chord=prev_chord)
        if "roman" in token:
            return parse_chord_token(str(token["roman"]), tonic_pc=tonic_pc, mode=mode, default_beats=beats, prev_chord=prev_chord)
        raise ScoreOrchestrationError(f"cannot parse chord mapping {token!r}")

    text = str(token).strip()
    if not text:
        raise ScoreOrchestrationError("empty chord token")

    # Handle inline Neo-Riemannian prefix like "NR:PL" or "NR:L".
    if text.upper().startswith("NR:"):
        op = text[3:].strip()
        if prev_chord is None:
            base_r, base_q = tonic_pc, ("min" if "minor" in mode else "maj")
        else:
            base_r, base_q = prev_chord.root_pc, prev_chord.quality
        r, q = apply_neo_riemannian(base_r, base_q, op)
        pcs = tuple((r + iv) % 12 for iv in CHORD_INTERVALS[q])
        return ChordSpec(_chord_symbol_label(r, q), r, q, pcs, r, beats, source_tok)

    # Secondary dominant/diminished like "V/V", "V7/vi", "vii°/V".
    if "/" in text:
        left, right = text.split("/", 1)
        if _ROMAN_RE.match(left.strip()) and _ROMAN_RE.match(right.strip()):
            target = parse_chord_token(right.strip(), tonic_pc=tonic_pc, mode=mode, default_beats=beats)
            sec = parse_chord_token(left.strip(), tonic_pc=target.root_pc, mode=("minor" if target.quality == "min" else "major"), default_beats=beats)
            return ChordSpec(sec.symbol, sec.root_pc, sec.quality, sec.pcs, sec.bass_pc, beats, source_tok, roman=text)

    # Try Roman numeral first.
    m_rom = _ROMAN_RE.match(text)
    if m_rom:
        acc, num, qual_s, inv = m_rom.group("acc") or "", m_rom.group("num"), m_rom.group("qual") or "", m_rom.group("inv") or ""
        scale = SCALES.get(mode, SCALES["major"])
        if len(scale) < 7:
            scale = SCALES["major"]
        deg = _ROMAN_DEGREE[num.lower()]
        shift = acc.count("#") - acc.count("b")
        root_pc = (tonic_pc + scale[deg] + shift) % 12
        is_upper = num.isupper()

        if qual_s in ("°7", "dim7"):
            quality = "dim7"
        elif qual_s in ("°", "dim"):
            quality = "dim"
        elif qual_s in ("ø7", "ø", "m7b5"):
            quality = "m7b5"
        elif qual_s in ("+", "aug"):
            quality = "aug"
        elif qual_s == "7":
            quality = "dom7" if is_upper else "min7"
        elif qual_s in ("maj7", "min7", "sus2", "sus4", "add9", "maj9", "min9", "6", "m6"):
            quality = qual_s
        else:
            # Infer diatonic triad quality for plain modal Roman numerals if case matches natural mode.
            triad_3 = (scale[(deg + 2) % 7] - scale[deg]) % 12
            triad_5 = (scale[(deg + 4) % 7] - scale[deg]) % 12
            if is_upper:
                quality = "maj"
            elif triad_3 == 3 and triad_5 == 6:
                quality = "dim"
            else:
                quality = "min"

        ivs = CHORD_INTERVALS[quality]
        pcs = tuple((root_pc + iv) % 12 for iv in ivs)
        bass_idx = 0
        if inv in ("6", "65") and len(pcs) >= 2:
            bass_idx = 1
        elif inv in ("64", "43") and len(pcs) >= 3:
            bass_idx = 2
        elif inv == "42" and len(pcs) >= 4:
            bass_idx = 3
        bass_pc = pcs[bass_idx]
        return ChordSpec(_chord_symbol_label(root_pc, quality, bass_pc), root_pc, quality, pcs, bass_pc, beats, source_tok, roman=text)

    # Explicit chord symbol like "Cmaj7", "F#m", "Bb/D".
    m_sym = _CHORD_SYM_RE.match(text)
    if m_sym:
        root_l = m_sym.group("root").upper()
        acc = m_sym.group("acc") or ""
        qual_raw = (m_sym.group("qual") or "maj").lower()
        bass_s = m_sym.group("bass")
        root_pc = (_NOTE_SEMITONES[root_l] + acc.count("#") - acc.count("b")) % 12
        qual_map = {"major": "maj", "minor": "min", "m": "min", "7": "dom7"}
        quality = qual_map.get(qual_raw, qual_raw)
        if quality not in CHORD_INTERVALS:
            raise ScoreOrchestrationError(f"unsupported chord quality {qual_raw!r} in {text!r}")
        pcs = tuple((root_pc + iv) % 12 for iv in CHORD_INTERVALS[quality])
        bass_pc = parse_pitch_class(bass_s) if bass_s else root_pc
        return ChordSpec(_chord_symbol_label(root_pc, quality, bass_pc), root_pc, quality, pcs, bass_pc, beats, source_tok)

    raise ScoreOrchestrationError(f"cannot parse chord token {token!r}")


# -- SATB Voice-Leading Auditor & Viterbi Solver -----------------------------------------------------------


def audit_satb_voice_leading(voicings: Sequence[Sequence[int]]) -> dict[str, Any]:
    """Audit a sequence of ``(S, A, T, B)`` MIDI voicings for classical SATB rule violations."""
    voice_names = ("soprano", "alto", "tenor", "bass")
    counts = {
        "parallel_fifths": 0,
        "parallel_octaves": 0,
        "hidden_fifths_octaves": 0,
        "voice_crossings": 0,
        "spacing_violations": 0,
        "range_violations": 0,
    }
    details: list[dict[str, Any]] = []

    for c_idx, chord in enumerate(voicings):
        if len(chord) != 4:
            raise ScoreOrchestrationError(f"SATB voicing at index {c_idx} must have 4 voices (S, A, T, B)")
        s, a, t, b = (int(v) for v in chord)
        vals = (s, a, t, b)
        for v_idx, midi in enumerate(vals):
            lo, hi = SATB_RANGES[voice_names[v_idx]]
            if midi < lo or midi > hi:
                counts["range_violations"] += 1
                details.append(
                    {"chord_index": c_idx, "type": "range_violation", "voice": voice_names[v_idx], "midi": midi, "range": [lo, hi]}
                )
        for v_idx in range(3):
            if vals[v_idx] < vals[v_idx + 1]:
                counts["voice_crossings"] += 1
                details.append(
                    {
                        "chord_index": c_idx,
                        "type": "voice_crossing",
                        "voices": [voice_names[v_idx], voice_names[v_idx + 1]],
                        "pitches": [vals[v_idx], vals[v_idx + 1]],
                    }
                )
        if s - a > 12:
            counts["spacing_violations"] += 1
            details.append({"chord_index": c_idx, "type": "spacing_violation", "voices": ["soprano", "alto"], "gap": s - a})
        if a - t > 12:
            counts["spacing_violations"] += 1
            details.append({"chord_index": c_idx, "type": "spacing_violation", "voices": ["alto", "tenor"], "gap": a - t})

        if c_idx > 0:
            prev = tuple(int(v) for v in voicings[c_idx - 1])
            curr = vals
            for i in range(4):
                for j in range(i + 1, 4):
                    prev_ic = abs(prev[i] - prev[j]) % 12
                    curr_ic = abs(curr[i] - curr[j]) % 12
                    moved_i = curr[i] != prev[i]
                    moved_j = curr[j] != prev[j]
                    if moved_i and moved_j:
                        if prev_ic == 7 and curr_ic == 7:
                            counts["parallel_fifths"] += 1
                            details.append(
                                {
                                    "chord_index": c_idx,
                                    "type": "parallel_fifths",
                                    "voices": [voice_names[i], voice_names[j]],
                                    "prev": [prev[i], prev[j]],
                                    "curr": [curr[i], curr[j]],
                                }
                            )
                        elif prev_ic == 0 and curr_ic == 0:
                            counts["parallel_octaves"] += 1
                            details.append(
                                {
                                    "chord_index": c_idx,
                                    "type": "parallel_octaves",
                                    "voices": [voice_names[i], voice_names[j]],
                                    "prev": [prev[i], prev[j]],
                                    "curr": [curr[i], curr[j]],
                                }
                            )
            # Direct (hidden) 5th or 8ve between outer voices (S, B).
            s_move = curr[0] - prev[0]
            b_move = curr[3] - prev[3]
            if s_move != 0 and b_move != 0 and (s_move > 0) == (b_move > 0) and abs(s_move) > 2:
                outer_ic = abs(curr[0] - curr[3]) % 12
                prev_outer_ic = abs(prev[0] - prev[3]) % 12
                if outer_ic in (0, 7) and prev_outer_ic != outer_ic:
                    counts["hidden_fifths_octaves"] += 1
                    details.append(
                        {
                            "chord_index": c_idx,
                            "type": "hidden_fifth_or_octave",
                            "voices": ["soprano", "bass"],
                            "prev": [prev[0], prev[3]],
                            "curr": [curr[0], curr[3]],
                        }
                    )

    total_hard = (
        counts["parallel_fifths"]
        + counts["parallel_octaves"]
        + counts["voice_crossings"]
        + counts["spacing_violations"]
        + counts["range_violations"]
    )
    return {"counts": counts, "hard_violation_total": total_hard, "violations": details}


def _generate_satb_candidates(chord: ChordSpec, max_candidates: int = 72) -> list[tuple[int, int, int, int]]:
    pcs_all = tuple(dict.fromkeys(chord.pcs))
    required_pcs = set(pcs_all[:3]) if len(pcs_all) <= 3 else {pcs_all[0], pcs_all[1], pcs_all[3]}
    bass_lo, bass_hi = SATB_RANGES["bass"]
    tenor_lo, tenor_hi = SATB_RANGES["tenor"]
    alto_lo, alto_hi = SATB_RANGES["alto"]
    sop_lo, sop_hi = SATB_RANGES["soprano"]

    basses = [m for m in range(bass_lo, bass_hi + 1) if m % 12 == chord.bass_pc]
    if not basses:
        basses = [m for m in range(bass_lo, bass_hi + 1) if m % 12 == chord.root_pc]
    tenors = [m for m in range(tenor_lo, tenor_hi + 1) if m % 12 in pcs_all]
    altos = [m for m in range(alto_lo, alto_hi + 1) if m % 12 in pcs_all]
    sopranos = [m for m in range(sop_lo, sop_hi + 1) if m % 12 in pcs_all]

    scored: list[tuple[float, tuple[int, int, int, int]]] = []
    # Prefer balanced middle-range centers so voicing stays resonant and singable.
    for b in basses:
        for t in tenors:
            if t < b or t - b > 19:
                continue
            for a in altos:
                if a < t or a - t > 12:
                    continue
                for s in sopranos:
                    if s < a or s - a > 12:
                        continue
                    used_pcs = {s % 12, a % 12, t % 12, b % 12}
                    if not required_pcs.issubset(used_pcs):
                        continue
                    if len(pcs_all) == 3 and len(used_pcs) < 3:
                        continue
                    # Favor root doubling in triads, balanced spacing, central tessitura.
                    root_count = sum(1 for v in (s, a, t, b) if v % 12 == chord.root_pc)
                    double_bonus = -12.0 if (len(pcs_all) == 3 and root_count == 2) else 0.0
                    center_pen = (
                        abs(s - 69) * 0.45 + abs(a - 64) * 0.4 + abs(t - 57) * 0.4 + abs(b - 48) * 0.35
                    )
                    scored.append((center_pen + double_bonus, (s, a, t, b)))

    if not scored:
        # Fallback: relax required_pcs if unusual chord (e.g. altered 9th) has fewer valid voicings.
        for b in basses[:3]:
            for t in tenors:
                if t < b or t - b > 24:
                    continue
                for a in altos:
                    if a < t or a - t > 12:
                        continue
                    for s in sopranos:
                        if s < a or s - a > 12:
                            continue
                        scored.append((abs(s - 69) + abs(a - 64) + abs(t - 57) + abs(b - 48), (s, a, t, b)))
                        if len(scored) >= max_candidates * 4:
                            break

    scored.sort(key=lambda item: (item[0], item[1]))
    # Keep diverse soprano pitches across the candidate beam to give the DP strong melodic choices.
    chosen: list[tuple[int, int, int, int]] = []
    seen_s: dict[int, int] = {}
    for _score, v in scored:
        cnt = seen_s.get(v[0], 0)
        if cnt < 6:
            chosen.append(v)
            seen_s[v[0]] = cnt + 1
        if len(chosen) >= max_candidates:
            break
    if not chosen and scored:
        chosen = [v for _, v in scored[:max_candidates]]
    if not chosen:
        raise ScoreOrchestrationError(f"could not construct valid SATB voicing for chord {chord.symbol!r}")
    return chosen


def _satb_transition_cost(prev: tuple[int, int, int, int], curr: tuple[int, int, int, int]) -> float:
    cost = 0.0
    # Voice-motion penalties: stepwise preferred, leaps penalized quadratically.
    for i in range(4):
        leap = abs(curr[i] - prev[i])
        if i < 3:
            cost += leap * leap * 1.4
            if leap > 7:
                cost += 40.0
        else:
            cost += leap * leap * 0.45
        if leap == 0:
            cost -= 1.5  # gentle common-tone preference

    # Parallel 5ths / 8ves strictly discouraged.
    for i in range(4):
        for j in range(i + 1, 4):
            if curr[i] != prev[i] and curr[j] != prev[j]:
                p_ic = abs(prev[i] - prev[j]) % 12
                c_ic = abs(curr[i] - curr[j]) % 12
                if p_ic == 7 and c_ic == 7:
                    cost += 12000.0
                elif p_ic == 0 and c_ic == 0:
                    cost += 12000.0

    # Voice overlap (e.g. alto jumping above prior soprano).
    for i in range(3):
        if curr[i + 1] > prev[i] or curr[i] < prev[i + 1]:
            cost += 180.0

    # Hidden 5th / 8ve between outer voices.
    sm = curr[0] - prev[0]
    bm = curr[3] - prev[3]
    if sm != 0 and bm != 0 and (sm > 0) == (bm > 0) and abs(sm) > 2:
        if abs(curr[0] - curr[3]) % 12 in (0, 7) and abs(prev[0] - prev[3]) % 12 != abs(curr[0] - curr[3]) % 12:
            cost += 220.0

    # Reward contrary motion in outer voices slightly.
    if sm != 0 and bm != 0 and (sm > 0) != (bm > 0):
        cost -= 4.0
    return cost


def solve_satb_progression(chords: Sequence[ChordSpec]) -> tuple[list[tuple[int, int, int, int]], dict[str, Any]]:
    """Solve an optimal SATB voicing sequence via Viterbi dynamic programming."""
    if not chords:
        return [], audit_satb_voice_leading([])
    candidates = [_generate_satb_candidates(c) for c in chords]
    n = len(chords)
    dp: list[list[float]] = [[0.0] * len(candidates[i]) for i in range(n)]
    parent: list[list[int]] = [[-1] * len(candidates[i]) for i in range(n)]

    for j, v in enumerate(candidates[0]):
        dp[0][j] = abs(v[0] - 69) * 0.4 + abs(v[1] - 64) * 0.3 + abs(v[2] - 57) * 0.3

    for i in range(1, n):
        for j, curr in enumerate(candidates[i]):
            best_cost = math.inf
            best_k = 0
            for k, prev in enumerate(candidates[i - 1]):
                val = dp[i - 1][k] + _satb_transition_cost(prev, curr)
                if val < best_cost:
                    best_cost = val
                    best_k = k
            dp[i][j] = best_cost
            parent[i][j] = best_k

    last_j = int(np.argmin(dp[-1]))
    path: list[tuple[int, int, int, int]] = []
    cur_j = last_j
    for i in range(n - 1, -1, -1):
        path.append(candidates[i][cur_j])
        cur_j = parent[i][cur_j]
    path.reverse()
    return path, audit_satb_voice_leading(path)


# -- Counterpoint / Melody / Ostinato Generators -----------------------------------------------------------


def _scale_pitches_in_range(tonic_pc: int, mode: str, low_midi: int, high_midi: int) -> list[int]:
    pcs = {((tonic_pc + iv) % 12) for iv in SCALES.get(mode, SCALES["major"])}
    return [m for m in range(low_midi, high_midi + 1) if m % 12 in pcs]


def generate_counterpoint_melody(
    chords: Sequence[ChordSpec],
    bass_line: Sequence[int],
    *,
    tonic_pc: int,
    mode: str,
    start_tick: int,
    tpq: int,
    channel: int = 4,
    track: int = 5,
    subdiv_beats: float = 1.0,
    seed: int = 0,
    velocity: int = 90,
) -> list[NoteEvent]:
    """Generate a cantus-aware melodic line avoiding parallel 5ths/8ves against the bass."""
    rng = np.random.default_rng(int(seed))
    scale_notes = _scale_pitches_in_range(tonic_pc, mode, 64, 84)
    if not scale_notes:
        return []
    out: list[NoteEvent] = []
    cur_tick = int(start_tick)
    prev_mel: int | None = None
    prev_bass: int | None = None
    prev_leap = 0

    for c_idx, chord in enumerate(chords):
        chord_pcs = set(chord.pcs)
        bass_p = int(bass_line[c_idx]) if c_idx < len(bass_line) else 48 + chord.bass_pc
        n_steps = max(1, int(round(chord.duration_beats / max(0.25, subdiv_beats))))
        step_ticks = max(1, int(round(chord.duration_beats * tpq / n_steps)))
        for s_idx in range(n_steps):
            is_strong = s_idx == 0 or (n_steps >= 4 and s_idx == n_steps // 2)
            is_final = c_idx == len(chords) - 1 and s_idx == n_steps - 1
            pool = [p for p in scale_notes if (p % 12 == tonic_pc)] if is_final else (
                [p for p in scale_notes if (p % 12 in chord_pcs)] if is_strong else scale_notes
            )
            if not pool:
                pool = scale_notes
            scored: list[tuple[float, int]] = []
            for cand in pool:
                score = 0.0
                if prev_mel is not None:
                    diff = cand - prev_mel
                    adiff = abs(diff)
                    # Favor stepwise motion and arch contour recovery after leaps.
                    if adiff in (1, 2):
                        score -= 4.0
                    elif adiff == 0:
                        score += 1.5
                    else:
                        score += adiff * 0.85
                    if abs(prev_leap) >= 4 and diff * prev_leap > 0:
                        score += 6.0  # encourage leap recovery in opposite direction
                    if prev_bass is not None and bass_p != prev_bass and cand != prev_mel:
                        p_ic = abs(prev_mel - prev_bass) % 12
                        c_ic = abs(cand - bass_p) % 12
                        if (p_ic == 7 and c_ic == 7) or (p_ic == 0 and c_ic == 0):
                            score += 500.0
                # Gentle arch centering peaking near the middle of the phrase.
                arch_target = 70.0 + 7.0 * math.sin(math.pi * (c_idx + 0.5) / max(1, len(chords)))
                score += abs(cand - arch_target) * 0.25 + float(rng.uniform(0.0, 1.2))
                scored.append((score, cand))
            scored.sort(key=lambda item: (item[0], item[1]))
            chosen = scored[0][1]
            t_on = cur_tick + s_idx * step_ticks
            t_off = t_on + max(1, int(round(step_ticks * 0.92)))
            vel = max(30, min(124, velocity + (6 if is_strong else -4)))
            out.append(NoteEvent(t_on, t_off, chosen, vel, channel, track, articulation="legato"))
            prev_leap = (chosen - prev_mel) if prev_mel is not None else 0
            prev_mel = chosen
            prev_bass = bass_p
        cur_tick += int(round(chord.duration_beats * tpq))
    return out


def generate_ostinato(
    chords: Sequence[ChordSpec],
    *,
    start_tick: int,
    tpq: int,
    pattern: Sequence[int] = (0, 2, 1, 2),
    rate_beats: float = 0.5,
    octave: int = 4,
    channel: int = 5,
    track: int = 6,
    velocity: int = 76,
    gate: float = 0.72,
) -> list[NoteEvent]:
    """Generate a chord-tracking rhythmic ostinato over a chord progression."""
    if not pattern:
        return []
    out: list[NoteEvent] = []
    cur_tick = int(start_tick)
    step_ticks = max(1, int(round(max(0.125, float(rate_beats)) * tpq)))
    base_oct = (int(octave) + 1) * 12

    for chord in chords:
        chord_pcs = list(chord.pcs)
        chord_span = int(round(chord.duration_beats * tpq))
        n_steps = max(1, chord_span // step_ticks)
        for s_idx in range(n_steps):
            deg = pattern[s_idx % len(pattern)]
            if deg is None or int(deg) < 0:
                continue
            tone_idx = int(deg) % len(chord_pcs)
            oct_bump = int(deg) // len(chord_pcs)
            midi = max(24, min(108, base_oct + chord_pcs[tone_idx] + oct_bump * 12))
            t_on = cur_tick + s_idx * step_ticks
            t_off = t_on + max(1, int(round(step_ticks * max(0.1, min(1.0, gate)))))
            vel = max(24, min(124, velocity + (8 if s_idx % 4 == 0 else -5)))
            out.append(NoteEvent(t_on, t_off, midi, vel, channel, track, articulation="staccato"))
        cur_tick += chord_span
    return out


# -- Deterministic additive orchestral-ish synth & Decca Tree spatializer ----------------------------------


def _synth_voice_buffer(
    family: str,
    freq_hz: float,
    n_samples: int,
    sr: int,
    velocity: int,
    seed: int,
    articulation: str | None = None,
) -> np.ndarray:
    """Synthesize one mono instrumental note via band-limited additive harmonics + envelopes."""
    if n_samples <= 0 or freq_hz <= 0.0:
        return np.zeros(0, dtype=np.float64)
    vel = max(0.05, min(1.0, float(velocity) / 127.0))
    t = np.arange(n_samples, dtype=np.float64) / float(sr)
    dur = n_samples / float(sr)
    nyq = 0.45 * float(sr)
    art = (articulation or "sustain").lower()
    rng = np.random.default_rng(int(seed))

    # Percussion unpitched/semi-pitched families.
    if family == "snare":
        noise = rng.standard_normal(n_samples)
        b, a = sp_signal.butter(2, [min(1200.0, nyq * 0.6), min(6500.0, nyq * 0.95)], btype="bandpass", fs=sr)
        body = np.sin(2.0 * math.pi * 185.0 * t) * np.exp(-32.0 * t)
        return (sp_signal.lfilter(b, a, noise) * np.exp(-18.0 * t) * 0.65 + body * 0.35) * vel * 0.7
    if family == "bass_drum":
        f_env = 46.0 + 75.0 * np.exp(-26.0 * t)
        ph = 2.0 * math.pi * np.cumsum(f_env) / float(sr)
        return np.sin(ph) * np.exp(-6.5 * t) * vel * 0.95
    if family == "cymbal":
        noise = rng.standard_normal(n_samples)
        b, a = sp_signal.butter(2, min(4200.0, nyq * 0.8), btype="highpass", fs=sr)
        partials = sum(np.sin(2.0 * math.pi * f * t) for f in (311.0, 467.0, 743.0, 1189.0, 1871.0) if f < nyq) * 0.08
        return (sp_signal.lfilter(b, a, noise) * 0.5 + partials) * np.exp(-2.8 * t) * vel * 0.45
    if family == "timpani":
        f_env = freq_hz * (1.0 + 0.06 * np.exp(-22.0 * t))
        ph = 2.0 * math.pi * np.cumsum(f_env) / float(sr)
        sig = np.sin(ph) + 0.32 * np.sin(1.5 * ph) + 0.14 * np.sin(2.0 * ph)
        return sig * np.exp(-3.4 * t) * (1.0 - np.exp(-220.0 * t)) * vel * 0.75

    # Pitched orchestral/choral harmonic tables: list of (ratio, amplitude).
    if family == "strings":
        harmonics = [(k, (1.0 / (k**1.12)) * (0.85 if k > 4 else 1.0)) for k in range(1, 13)]
        att_s = 0.015 if art in ("spiccato", "staccato", "pizzicato") else 0.065
        rel_s = 0.06 if art in ("spiccato", "staccato") else min(0.28, dur * 0.35)
        vib_hz, vib_depth = (5.4, 0.0035) if art not in ("pizzicato", "staccato") else (0.0, 0.0)
        decay_rate = 6.5 if art == "pizzicato" else (2.5 if art in ("spiccato", "staccato") else 0.0)
    elif family == "flute":
        harmonics = [(1, 1.0), (2, 0.32), (3, 0.10), (4, 0.03)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.04, min(0.16, dur * 0.25), 5.0, 0.0025, 0.0
    elif family == "clarinet":
        harmonics = [(1, 1.0), (2, 0.08), (3, 0.62), (4, 0.05), (5, 0.28), (7, 0.14), (9, 0.06)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.03, min(0.14, dur * 0.25), 4.8, 0.0018, 0.0
    elif family == "oboe":
        harmonics = [(1, 0.65), (2, 1.0), (3, 0.82), (4, 0.45), (5, 0.26), (6, 0.15), (7, 0.08)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.025, min(0.12, dur * 0.25), 5.5, 0.0022, 0.0
    elif family in ("bassoon", "sax"):
        harmonics = [(1, 1.0), (2, 0.72), (3, 0.48), (4, 0.28), (5, 0.16), (6, 0.09)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.03, min(0.15, dur * 0.25), 4.7, 0.002, 0.0
    elif family in ("brass", "horn"):
        bright = 0.45 + 0.55 * vel
        harmonics = [(k, (1.0 / (k ** (1.25 - 0.35 * bright)))) for k in range(1, 12)]
        att_s = 0.02 if art in ("marcato", "staccato") else 0.045
        rel_s = min(0.18, dur * 0.28)
        vib_hz, vib_depth, decay_rate = 4.5, 0.0012, 0.0
    elif family == "harp":
        harmonics = [(1, 1.0), (2, 0.50), (3, 0.24), (4, 0.11), (5, 0.05)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.003, min(0.45, dur * 0.45), 0.0, 0.0, 2.6
    elif family == "mallet":
        harmonics = [(1, 1.0), (2.76, 0.28), (5.4, 0.08)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.002, min(0.25, dur * 0.3), 0.0, 0.0, 5.2
    elif family == "choir":
        harmonics = [(1, 1.0), (2, 0.55), (3, 0.42), (4, 0.25), (5, 0.18), (6, 0.08)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.095, min(0.32, dur * 0.35), 5.2, 0.003, 0.0
    else:
        harmonics = [(k, 1.0 / k) for k in range(1, 8)]
        att_s, rel_s, vib_hz, vib_depth, decay_rate = 0.02, min(0.16, dur * 0.25), 4.8, 0.002, 0.5

    if vib_depth > 0.0:
        vib = 1.0 + vib_depth * np.sin(2.0 * math.pi * vib_hz * t) * np.minimum(1.0, t / 0.18)
        phase_base = 2.0 * math.pi * np.cumsum(freq_hz * vib) / float(sr)
    else:
        phase_base = 2.0 * math.pi * freq_hz * t

    sig = np.zeros(n_samples, dtype=np.float64)
    norm_sum = 0.0
    for ratio, amp in harmonics:
        if freq_hz * ratio >= nyq:
            continue
        sig += amp * np.sin(phase_base * ratio)
        norm_sum += amp
    if norm_sum > 1e-9:
        sig /= norm_sum

    if family == "flute":
        sig += rng.standard_normal(n_samples) * 0.025 * np.exp(-3.0 * t)
    if family == "strings" and art not in ("pizzicato", "staccato"):
        # Subtle second unison layer gives ensemble warmth without losing clarity.
        sig = 0.65 * sig + 0.35 * np.sin(phase_base * 1.0023 + 0.7) * 0.55

    # Smooth cosine attack / release envelope.
    env = np.ones(n_samples, dtype=np.float64)
    att_n = min(n_samples, max(1, int(round(att_s * sr))))
    env[:att_n] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, att_n)))
    rel_n = min(n_samples - att_n if n_samples > att_n else n_samples, max(1, int(round(rel_s * sr))))
    if rel_n > 0:
        env[-rel_n:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, rel_n)))
    if decay_rate > 0.0:
        env *= np.exp(-decay_rate * t)
    return sig * env * vel * 0.55


def _fractional_delay(mono: np.ndarray, delay_samples: float) -> np.ndarray:
    n = mono.shape[0]
    if n == 0 or delay_samples <= 1e-6:
        return mono.copy()
    src_idx = np.arange(n, dtype=np.float64) - float(delay_samples)
    return np.interp(src_idx, np.arange(n, dtype=np.float64), mono, left=0.0, right=0.0)


def _apply_hall_reverb(stereo: np.ndarray, sr: int, wet: float = 0.22) -> np.ndarray:
    """Deterministic Schroeder concert-hall tail with early reflections."""
    w = max(0.0, min(0.8, float(wet)))
    n = stereo.shape[0]
    if n == 0 or w <= 1e-6:
        return stereo.copy()
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    comb_delays_ms = (29.7, 37.1, 41.1, 43.7)
    comb_gains = (0.76, 0.74, 0.71, 0.69)
    wet_l = np.zeros(n, dtype=np.float64)
    wet_r = np.zeros(n, dtype=np.float64)
    for idx, (d_ms, g) in enumerate(zip(comb_delays_ms, comb_gains)):
        d = max(16, int(round(d_ms * 0.001 * sr)))
        a = np.zeros(d + 1, dtype=np.float64)
        a[0] = 1.0
        a[d] = -g
        b = np.zeros(d + 1, dtype=np.float64)
        b[d] = 1.0
        filt = sp_signal.lfilter(b, a, mono)
        if idx % 2 == 0:
            wet_l += filt
            wet_r += 0.35 * filt
        else:
            wet_r += filt
            wet_l += 0.35 * filt
    # Gentle lowpass damping on hall tail to keep orchestral sheen warm.
    b_lp, a_lp = sp_signal.butter(1, min(4200.0, 0.42 * sr), btype="lowpass", fs=sr)
    wet_l = sp_signal.lfilter(b_lp, a_lp, wet_l) * 0.22
    wet_r = sp_signal.lfilter(b_lp, a_lp, wet_r) * 0.22
    out = stereo.copy()
    out[:, 0] = stereo[:, 0] * (1.0 - 0.35 * w) + wet_l * w
    out[:, 1] = stereo[:, 1] * (1.0 - 0.35 * w) + wet_r * w
    return out


def _render_decca_tree_mix(
    stems: Mapping[str, tuple[np.ndarray, InstrumentSpec]],
    sr: int,
    *,
    tree_mix: float = 0.65,
    spot_mix: float = 0.35,
    reverb_wet: float = 0.24,
    target_peak: float = 0.90,
) -> tuple[np.ndarray, dict[str, dict[str, Any]]]:
    """Spatialize mono instrument stems via Decca Tree (L/C/R) + spot mics."""
    if not stems:
        return np.zeros((sr, 2), dtype=np.float64), {}
    n = max(arr.shape[0] for arr, _ in stems.values())
    tree_l = np.zeros(n, dtype=np.float64)
    tree_c = np.zeros(n, dtype=np.float64)
    tree_r = np.zeros(n, dtype=np.float64)
    spot = np.zeros((n, 2), dtype=np.float64)
    mic_report: dict[str, dict[str, Any]] = {}
    ref_dist = 3.2

    for name, (mono, inst) in stems.items():
        if mono.shape[0] < n:
            padded = np.zeros(n, dtype=np.float64)
            padded[: mono.shape[0]] = mono
        else:
            padded = mono
        delays_ms: dict[str, float] = {}
        gains_db: dict[str, float] = {}
        for m_name, (mx, my, mz) in DECCA_TREE_MICS_M.items():
            dist = math.sqrt((inst.stage_x_m - mx) ** 2 + (inst.stage_y_m - my) ** 2 + (inst.stage_z_m - mz) ** 2)
            delay_s = dist / SPEED_OF_SOUND_M_S
            gain = min(1.0, ref_dist / max(dist, 1.0))
            delayed = _fractional_delay(padded, delay_s * sr) * gain
            if m_name == "L":
                tree_l += delayed
            elif m_name == "C":
                tree_c += delayed * 0.7071  # -3 dB center tree mic
            else:
                tree_r += delayed
            delays_ms[m_name] = round(delay_s * 1000.0, 3)
            gains_db[m_name] = round(lin_to_db(gain * (0.7071 if m_name == "C" else 1.0)), 2)

        pan = max(-0.85, min(0.85, inst.stage_x_m / 6.8))
        gl, gr = _pan_gains(pan)
        spot[:, 0] += padded * gl * math.sqrt(2.0)
        spot[:, 1] += padded * gr * math.sqrt(2.0)
        mic_report[name] = {
            "stage_pos_m": [inst.stage_x_m, inst.stage_y_m, inst.stage_z_m],
            "decca_delays_ms": delays_ms,
            "decca_gains_db": gains_db,
            "spot_pan": round(pan, 3),
        }

    stereo = np.zeros((n, 2), dtype=np.float64)
    stereo[:, 0] = tree_mix * (tree_l + 0.7071 * tree_c) + spot_mix * spot[:, 0]
    stereo[:, 1] = tree_mix * (tree_r + 0.7071 * tree_c) + spot_mix * spot[:, 1]
    stereo = _apply_hall_reverb(stereo, sr, wet=reverb_wet)
    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if peak > target_peak and peak > 1e-9:
        stereo *= target_peak / peak
    return stereo, mic_report


def _render_simple_stereo_notes(
    notes: Sequence[NoteEvent],
    family_by_channel: Mapping[int, str],
    pan_by_channel: Mapping[int, float],
    tempo_segments: Sequence[TempoSegment],
    tpq: int,
    sr: int,
    *,
    tail_s: float = 0.65,
    target_peak: float = 0.88,
) -> np.ndarray:
    if not notes:
        return np.zeros((sr, 2), dtype=np.float64)
    max_tick = max(n.tick_off for n in notes)
    total_s = tick_to_seconds(max_tick, tempo_segments, tpq) + float(tail_s)
    total_n = max(sr // 2, int(math.ceil(total_s * sr)))
    mix = np.zeros((total_n, 2), dtype=np.float64)
    for idx, n in enumerate(notes):
        t0 = tick_to_seconds(n.tick_on, tempo_segments, tpq)
        t1 = tick_to_seconds(n.tick_off, tempo_segments, tpq)
        s0 = max(0, int(round(t0 * sr)))
        dur_s = max(0.03, (t1 - t0) + 0.14)
        buf_n = min(total_n - s0, max(16, int(round(dur_s * sr))))
        if buf_n <= 0 or s0 >= total_n:
            continue
        fam = family_by_channel.get(n.channel, "choir")
        mono = _synth_voice_buffer(fam, midi_to_hz(n.pitch), buf_n, sr, n.velocity, seed=idx, articulation=n.articulation)
        gl, gr = _pan_gains(pan_by_channel.get(n.channel, 0.0))
        mix[s0 : s0 + buf_n, 0] += mono * gl
        mix[s0 : s0 + buf_n, 1] += mono * gr
    mix = _apply_hall_reverb(mix, sr, wet=0.18)
    peak = float(np.max(np.abs(mix))) if mix.size else 0.0
    if peak > target_peak and peak > 1e-9:
        mix *= target_peak / peak
    return mix


# -- Timecode Hit-Point Tempo-Map Warper -------------------------------------------------------------------


def parse_timecode_to_seconds(tc: str, fps: float) -> float:
    m = _TIMECODE_RE.match(str(tc))
    if not m:
        raise ScoreOrchestrationError(f"invalid timecode {tc!r}; expected HH:MM:SS:FF")
    hh, mm, ss, ff = (int(x) for x in m.groups())
    return hh * 3600.0 + mm * 60.0 + ss + (ff / float(fps))


def solve_hit_point_tempo_map(
    hit_points: Sequence[Mapping[str, Any]],
    *,
    fps: float,
    base_bpm: float,
    time_sig: tuple[int, int],
    tpq: int = DEFAULT_TPQ,
) -> tuple[list[TempoSegment], list[dict[str, Any]], float]:
    """Solve exact integer-MPQN tempo segments aligning musical beats to film frame hit points."""
    fps_val = float(fps)
    if not math.isfinite(fps_val) or fps_val <= 0.0:
        raise ScoreOrchestrationError(f"fps must be finite and > 0, got {fps!r}")
    base_mpqn = max(1, min(0xFFFFFF, int(round(60_000_000.0 / _validate_bpm(base_bpm)))))
    num, den = time_sig
    beat_qn = 4.0 / float(den)
    bar_qn = float(num) * beat_qn

    if not hit_points:
        return [TempoSegment(0, base_mpqn)], [], 0.0

    anchors: list[dict[str, Any]] = []
    for idx, hp in enumerate(hit_points):
        if "bar" in hp:
            bar = int(hp["bar"])
            beat = float(hp.get("beat", 1.0))
            if bar < 1 or beat < 1.0:
                raise ScoreOrchestrationError(f"hit point {idx} bar/beat must be >= 1")
            qn = (bar - 1) * bar_qn + (beat - 1.0) * beat_qn
        elif "qn" in hp or "beat_abs" in hp:
            qn = float(hp.get("qn", hp.get("beat_abs", 0.0)))
        else:
            raise ScoreOrchestrationError(f"hit point {idx} requires 'bar' (and optional 'beat') or 'qn'")
        tick = int(round(qn * tpq))
        if "time_s" in hp:
            target_s = float(hp["time_s"])
            frame = target_s * fps_val
        elif "frame" in hp:
            frame = float(hp["frame"])
            target_s = frame / fps_val
        elif "timecode" in hp:
            target_s = parse_timecode_to_seconds(str(hp["timecode"]), fps_val)
            frame = target_s * fps_val
        else:
            raise ScoreOrchestrationError(f"hit point {idx} requires 'frame', 'time_s', or 'timecode'")
        if tick < 0 or target_s < 0.0:
            raise ScoreOrchestrationError(f"hit point {idx} must have non-negative tick and time")
        anchors.append(
            {
                "label": str(hp.get("label", f"hit_{idx + 1}")),
                "tick": tick,
                "qn": round(qn, 6),
                "frame": round(frame, 4),
                "target_time_s": target_s,
            }
        )

    anchors.sort(key=lambda a: a["tick"])
    full_anchors = [{"tick": 0, "target_time_s": 0.0, "label": "start"}]
    for a in anchors:
        if a["tick"] == 0:
            if abs(a["target_time_s"]) > 1e-6:
                raise ScoreOrchestrationError("hit point at tick 0 must have target_time_s == 0")
            continue
        if a["tick"] <= full_anchors[-1]["tick"]:
            raise ScoreOrchestrationError("hit points must map to strictly increasing musical positions")
        if a["target_time_s"] <= full_anchors[-1]["target_time_s"]:
            raise ScoreOrchestrationError("hit points must have strictly increasing target times")
        full_anchors.append(a)

    segments: list[TempoSegment] = []
    for i in range(len(full_anchors) - 1):
        a0, a1 = full_anchors[i], full_anchors[i + 1]
        dt_qn = float(a1["tick"] - a0["tick"]) / float(tpq)
        dt_s = float(a1["target_time_s"] - a0["target_time_s"])
        mpqn = max(1, min(0xFFFFFF, int(round((dt_s / dt_qn) * 1_000_000.0))))
        segments.append(TempoSegment(int(a0["tick"]), mpqn))
    segments.append(TempoSegment(int(full_anchors[-1]["tick"]), base_mpqn))

    # Measure achieved alignment error by re-integrating the actual integer-MPQN SMF segments.
    report_hits: list[dict[str, Any]] = []
    max_err_ms = 0.0
    for a in anchors:
        achieved_s = tick_to_seconds(a["tick"], segments, tpq)
        err_ms = abs(achieved_s - a["target_time_s"]) * 1000.0
        max_err_ms = max(max_err_ms, err_ms)
        report_hits.append(
            {
                "label": a["label"],
                "frame": a["frame"],
                "tick": a["tick"],
                "qn": a["qn"],
                "target_time_s": round(a["target_time_s"], 6),
                "achieved_time_s": round(achieved_s, 6),
                "error_ms": round(err_ms, 5),
            }
        )
    return segments, report_hits, round(max_err_ms, 5)


# -- Scala .scl parser & MPE / MIDI FX ---------------------------------------------------------------------


def parse_scala_scl(text: str) -> ScalaScale:
    """Parse a Scala ``.scl`` microtonal tuning definition."""
    lines = [ln.strip() for ln in str(text).splitlines() if ln.strip() and not ln.strip().startswith("!")]
    if len(lines) < 2:
        raise ScoreOrchestrationError("Scala .scl must contain a description line and note count")
    description = lines[0]
    try:
        count = int(lines[1].split()[0])
    except ValueError as exc:
        raise ScoreOrchestrationError(f"invalid Scala note count line {lines[1]!r}") from exc
    if count < 0:
        raise ScoreOrchestrationError(f"Scala note count must be >= 0, got {count}")
    if len(lines) < 2 + count:
        raise ScoreOrchestrationError(f"Scala .scl declared {count} notes but only {len(lines) - 2} lines present")

    intervals: list[float] = []
    raw_entries: list[str] = []
    for raw_line in lines[2 : 2 + count]:
        tok = raw_line.split()[0]
        raw_entries.append(tok)
        if "." in tok:
            cents = float(tok)
        elif "/" in tok:
            num_s, den_s = tok.split("/", 1)
            num_v, den_v = float(num_s), float(den_s)
            if num_v <= 0.0 or den_v <= 0.0:
                raise ScoreOrchestrationError(f"Scala ratio must be positive, got {tok!r}")
            cents = 1200.0 * math.log2(num_v / den_v)
        else:
            val = float(tok)
            if val <= 0.0:
                raise ScoreOrchestrationError(f"Scala integer ratio must be positive, got {tok!r}")
            cents = 1200.0 * math.log2(val)
        intervals.append(cents)

    period_cents = intervals[-1] if intervals else 1200.0
    if period_cents <= 0.0:
        raise ScoreOrchestrationError(f"Scala period must be > 0 cents, got {period_cents}")
    return ScalaScale(
        description=description,
        count=count,
        intervals_cents=tuple(intervals),
        period_cents=period_cents,
        raw_entries=tuple(raw_entries),
    )


def scala_midi_to_pitch_bend(
    midi_note: int,
    scale: ScalaScale,
    *,
    root_midi: int = 60,
    pb_range_semitones: float = 48.0,
    ref_midi: int = 69,
    ref_freq_hz: float = 440.0,
) -> dict[str, Any]:
    """Map a MIDI note number onto a Scala tuning and compute its 14-bit pitch-bend offset."""
    if scale.count == 0:
        cents_from_root = 0.0
    else:
        deg = int(midi_note) - int(root_midi)
        period_idx, step_idx = divmod(deg, scale.count)
        step_cents = 0.0 if step_idx == 0 else scale.intervals_cents[step_idx - 1]
        cents_from_root = period_idx * scale.period_cents + step_cents

    tet_cents_from_root = (int(midi_note) - int(root_midi)) * 100.0
    deviation_cents = cents_from_root - tet_cents_from_root
    # Compute reference frequency relative to root assuming ref_midi is anchored via equal temp if root != ref.
    root_freq = float(ref_freq_hz) * (2.0 ** ((int(root_midi) - int(ref_midi)) / 12.0))
    freq_hz = root_freq * (2.0 ** (cents_from_root / 1200.0))
    max_cents = max(1.0, float(pb_range_semitones) * 100.0)
    pb_val = int(round(8192.0 + (deviation_cents / max_cents) * 8191.0))
    pb_val = max(0, min(16383, pb_val))
    return {
        "midi": int(midi_note),
        "cents_from_root": round(cents_from_root, 4),
        "deviation_cents": round(deviation_cents, 4),
        "freq_hz": round(freq_hz, 4),
        "pitch_bend_14bit": pb_val,
    }


def _clean_and_quantize_notes(
    notes: Sequence[NoteEvent],
    *,
    grid_ticks: int | None = None,
    strength: float = 1.0,
    min_duration_ticks: int = 12,
    deduplicate: bool = True,
    resolve_overlaps: bool = True,
) -> tuple[list[NoteEvent], dict[str, int]]:
    stats = {
        "notes_quantized": 0,
        "duplicates_removed": 0,
        "overlaps_trimmed": 0,
        "zero_length_fixed": 0,
        "clamped_events": 0,
    }
    work: list[NoteEvent] = []
    st = max(0.0, min(1.0, float(strength)))
    for n in notes:
        c = n.copy()
        orig_p, orig_v = c.pitch, c.velocity
        c.pitch = max(0, min(127, int(c.pitch)))
        c.velocity = max(1, min(127, int(c.velocity)))
        c.channel = max(0, min(15, int(c.channel)))
        if c.pitch != orig_p or c.velocity != orig_v:
            stats["clamped_events"] += 1
        c.tick_on = max(0, int(c.tick_on))
        c.tick_off = int(c.tick_off)
        if c.tick_off <= c.tick_on or (c.tick_off - c.tick_on) < min_duration_ticks:
            c.tick_off = c.tick_on + max(1, int(min_duration_ticks))
            stats["zero_length_fixed"] += 1
        if grid_ticks is not None and grid_ticks > 0:
            dur = c.tick_off - c.tick_on
            snapped = int(round(c.tick_on / float(grid_ticks))) * int(grid_ticks)
            new_on = max(0, int(round(c.tick_on + (snapped - c.tick_on) * st)))
            if new_on != c.tick_on:
                stats["notes_quantized"] += 1
            c.tick_on = new_on
            c.tick_off = new_on + max(min_duration_ticks, dur)
        work.append(c)

    work.sort(key=lambda n: (n.channel, n.pitch, n.tick_on, -n.velocity, -(n.tick_off - n.tick_on)))

    if deduplicate:
        deduped: list[NoteEvent] = []
        seen: set[tuple[int, int, int]] = set()
        for c in work:
            key = (c.channel, c.pitch, c.tick_on)
            if key in seen:
                stats["duplicates_removed"] += 1
                continue
            seen.add(key)
            deduped.append(c)
        work = deduped

    if resolve_overlaps:
        by_cp: dict[tuple[int, int], list[NoteEvent]] = {}
        for c in work:
            by_cp.setdefault((c.channel, c.pitch), []).append(c)
        for group in by_cp.values():
            group.sort(key=lambda n: n.tick_on)
            for i in range(len(group) - 1):
                if group[i].tick_off > group[i + 1].tick_on:
                    group[i].tick_off = max(group[i].tick_on + 1, group[i + 1].tick_on)
                    stats["overlaps_trimmed"] += 1

    work.sort(key=lambda n: (n.tick_on, n.channel, n.pitch))
    return work, stats


def _arpeggiate_notes(
    notes: Sequence[NoteEvent],
    cfg: Mapping[str, Any],
    tpq: int,
) -> list[NoteEvent]:
    if not notes:
        return []
    mode = str(cfg.get("mode", "up")).strip().lower()
    rate_ticks = max(1, int(round(float(cfg.get("rate_beats", 0.25)) * tpq)))
    gate = max(0.1, min(1.0, float(cfg.get("gate", 0.85))))
    octaves = max(1, min(4, int(cfg.get("octaves", 1))))
    chord_tol = max(1, int(cfg.get("chord_tolerance_ticks", tpq // 16)))
    rng = np.random.default_rng(int(cfg.get("seed", 0)))

    ordered = sorted(notes, key=lambda n: (n.tick_on, n.pitch))
    groups: list[list[NoteEvent]] = []
    for n in ordered:
        if groups and abs(n.tick_on - groups[-1][0].tick_on) <= chord_tol:
            groups[-1].append(n)
        else:
            groups.append([n])

    out: list[NoteEvent] = []
    for grp in groups:
        if len(grp) == 1 and octaves == 1:
            out.append(grp[0].copy())
            continue
        start = min(n.tick_on for n in grp)
        end = max(n.tick_off for n in grp)
        base_pitches = sorted({n.pitch for n in grp}) if mode != "order" else [n.pitch for n in grp]
        expanded: list[int] = []
        for oct_i in range(octaves):
            for p in base_pitches:
                val = p + oct_i * 12
                if 0 <= val <= 127:
                    expanded.append(val)
        if mode == "down":
            seq = list(reversed(expanded))
        elif mode == "up_down":
            seq = expanded + list(reversed(expanded[1:-1])) if len(expanded) > 2 else expanded
        elif mode == "down_up":
            rev = list(reversed(expanded))
            seq = rev + list(reversed(rev[1:-1])) if len(rev) > 2 else rev
        else:
            seq = expanded

        avg_vel = int(round(sum(n.velocity for n in grp) / len(grp)))
        ch = grp[0].channel
        trk = grp[0].track
        idx = 0
        t = start
        while t < end:
            pitch = int(rng.choice(seq)) if mode == "random" else seq[idx % len(seq)]
            t_off = min(end, t + max(1, int(round(rate_ticks * gate))))
            out.append(NoteEvent(t, max(t + 1, t_off), pitch, avg_vel, ch, trk))
            t += rate_ticks
            idx += 1
    out.sort(key=lambda n: (n.tick_on, n.channel, n.pitch))
    return out


def _strum_notes(notes: Sequence[NoteEvent], cfg: Mapping[str, Any], tpq: int, bpm: float) -> list[NoteEvent]:
    if not notes:
        return []
    spread_ms = float(cfg.get("spread_ms", 24.0))
    direction = str(cfg.get("direction", "alternate")).strip().lower()
    chord_tol = max(1, int(cfg.get("chord_tolerance_ticks", tpq // 16)))
    ticks_per_ms = (float(bpm) * float(tpq)) / 60_000.0
    spread_ticks = spread_ms * ticks_per_ms

    ordered = sorted(notes, key=lambda n: (n.tick_on, n.pitch))
    groups: list[list[NoteEvent]] = []
    for n in ordered:
        if groups and abs(n.tick_on - groups[-1][0].tick_on) <= chord_tol:
            groups[-1].append(n)
        else:
            groups.append([n])

    out: list[NoteEvent] = []
    for g_idx, grp in enumerate(groups):
        if len(grp) <= 1:
            out.append(grp[0].copy())
            continue
        is_down = direction == "down" or (direction == "alternate" and g_idx % 2 == 1)
        sorted_grp = sorted(grp, key=lambda n: n.pitch, reverse=is_down)
        step = spread_ticks / max(1, len(sorted_grp) - 1)
        for i, n in enumerate(sorted_grp):
            c = n.copy()
            shift = int(round(i * step))
            c.tick_on += shift
            c.tick_off = max(c.tick_on + 12, c.tick_off)
            c.velocity = max(1, min(127, c.velocity + (2 * (len(sorted_grp) - i) if not is_down else i)))
            out.append(c)
    out.sort(key=lambda n: (n.tick_on, n.channel, n.pitch))
    return out


def _humanize_notes(
    notes: Sequence[NoteEvent],
    cfg: Mapping[str, Any],
    tpq: int,
    bpm: float,
) -> tuple[list[NoteEvent], dict[str, Any]]:
    swing_pct = float(cfg.get("mpc_swing_pct", 50.0))
    swing_pct = max(50.0, min(75.0, swing_pct))
    subdiv_beats = float(cfg.get("swing_subdiv_beats", 0.25))  # 16th-note default
    subdiv_ticks = max(1, int(round(subdiv_beats * tpq)))
    ticks_per_ms = (float(bpm) * float(tpq)) / 60_000.0
    rubato_ms = float(cfg.get("rubato_depth_ms", 0.0))
    rubato_period = max(0.5, float(cfg.get("rubato_period_beats", 4.0)))
    timing_jitter_ms = max(0.0, float(cfg.get("timing_jitter_ms", 0.0)))
    velocity_jitter = max(0.0, float(cfg.get("velocity_jitter", 0.0)))
    template = list(cfg.get("groove_template", ()))
    rng = np.random.default_rng(int(cfg.get("seed", 0)))

    out: list[NoteEvent] = []
    max_shift_ticks = 0
    for n in notes:
        c = n.copy()
        dur = max(1, c.tick_off - c.tick_on)
        step_idx = int(round(c.tick_on / float(subdiv_ticks)))
        shift = 0.0
        # MPC swing delays odd off-beat subdivisions (66.67% -> exact 2:1 triplet swing over 2*subdiv).
        if step_idx % 2 == 1 and swing_pct > 50.0:
            frac = (swing_pct - 50.0) / 100.0
            shift += frac * (2.0 * subdiv_ticks)
        if template:
            t_entry = template[step_idx % len(template)]
            if isinstance(t_entry, Mapping):
                shift += float(t_entry.get("offset_ms", 0.0)) * ticks_per_ms
                c.velocity = max(1, min(127, int(round(c.velocity * float(t_entry.get("vel_scale", 1.0))))))
        if rubato_ms != 0.0:
            beat_pos = c.tick_on / float(tpq)
            shift += rubato_ms * math.sin(2.0 * math.pi * beat_pos / rubato_period) * ticks_per_ms
        if timing_jitter_ms > 0.0:
            shift += float(rng.uniform(-timing_jitter_ms, timing_jitter_ms)) * ticks_per_ms
        if velocity_jitter > 0.0:
            c.velocity = max(1, min(127, int(round(c.velocity + rng.uniform(-velocity_jitter, velocity_jitter)))))

        shift_i = int(round(shift))
        max_shift_ticks = max(max_shift_ticks, abs(shift_i))
        c.tick_on = max(0, c.tick_on + shift_i)
        c.tick_off = c.tick_on + dur
        out.append(c)

    out.sort(key=lambda n: (n.tick_on, n.channel, n.pitch))
    return out, {
        "mpc_swing_pct": swing_pct,
        "swing_subdiv_beats": subdiv_beats,
        "rubato_depth_ms": rubato_ms,
        "timing_jitter_ms": timing_jitter_ms,
        "velocity_jitter": velocity_jitter,
        "template_steps": len(template),
        "max_shift_ticks": max_shift_ticks,
    }


def _generate_cc_lfo_events(
    lfo_specs: Sequence[Mapping[str, Any]],
    total_ticks: int,
    tpq: int,
) -> list[ControlEvent]:
    out: list[ControlEvent] = []
    for lfo in lfo_specs:
        cc = max(0, min(127, int(lfo.get("cc", 74))))
        ch = max(0, min(15, int(lfo.get("channel", 0))))
        wave_kind = str(lfo.get("wave", "sine")).strip().lower()
        rate_beats = max(0.0625, float(lfo.get("rate_beats", 1.0)))
        center = float(lfo.get("center", 64.0))
        depth = float(lfo.get("depth", 32.0))
        phase0 = float(lfo.get("phase", 0.0))
        step_ticks = max(1, int(lfo.get("step_ticks", tpq // 8)))
        for tick in range(0, max(1, total_ticks) + 1, step_ticks):
            ph = ((tick / float(tpq)) / rate_beats + phase0) % 1.0
            if wave_kind == "sine":
                v = math.sin(2.0 * math.pi * ph)
            elif wave_kind == "triangle":
                v = 1.0 - 4.0 * abs(ph - 0.5)
            elif wave_kind == "saw":
                v = 2.0 * ph - 1.0
            elif wave_kind == "square":
                v = 1.0 if ph < 0.5 else -1.0
            else:
                raise ScoreOrchestrationError(f"unsupported CC-LFO wave {wave_kind!r}")
            cc_val = max(0, min(127, int(round(center + depth * v))))
            out.append(ControlEvent(tick, "cc", ch, cc, cc_val))
    return out


def allocate_mpe_channels(
    notes: Sequence[NoteEvent],
    *,
    zone: str = "lower",
    zone_size: int = 14,
    pb_range_semitones: float = 48.0,
    scala_scale: ScalaScale | None = None,
    root_midi: int = 60,
    default_timbre: int | None = None,
    default_pressure: int | None = None,
) -> tuple[list[NoteEvent], list[ControlEvent], dict[str, Any]]:
    """Allocate MPE member channels per note with RPN setup, 14-bit pitch bend, CC74, and pressure."""
    z_size = max(1, min(14, int(zone_size)))
    z_name = str(zone).strip().lower()
    if z_name == "lower":
        master_ch = 0
        members = list(range(1, 1 + z_size))
    elif z_name == "upper":
        master_ch = 15
        members = list(range(14, 14 - z_size, -1))
    else:
        raise ScoreOrchestrationError(f"MPE zone must be 'lower' or 'upper', got {zone!r}")

    controls: list[ControlEvent] = [
        # RPN 0x0006: MPE Configuration Message on master channel.
        ControlEvent(0, "cc", master_ch, 101, 0),
        ControlEvent(0, "cc", master_ch, 100, 6),
        ControlEvent(0, "cc", master_ch, 6, z_size),
        ControlEvent(0, "cc", master_ch, 38, 0),
        # RPN 0x0000: master pitch-bend sensitivity = 2 semitones.
        ControlEvent(0, "cc", master_ch, 101, 0),
        ControlEvent(0, "cc", master_ch, 100, 0),
        ControlEvent(0, "cc", master_ch, 6, 2),
        ControlEvent(0, "cc", master_ch, 38, 0),
    ]
    member_pb = max(1, min(96, int(round(pb_range_semitones))))
    for m_ch in members:
        controls.extend(
            [
                ControlEvent(0, "cc", m_ch, 101, 0),
                ControlEvent(0, "cc", m_ch, 100, 0),
                ControlEvent(0, "cc", m_ch, 6, member_pb),
                ControlEvent(0, "cc", m_ch, 38, 0),
            ]
        )

    # Track when each member channel becomes free (tick_off) and last-used order for round-robin fairness.
    free_at: dict[int, int] = {m_ch: -1 for m_ch in members}
    last_used: dict[int, int] = {m_ch: -1 for m_ch in members}
    out_notes: list[NoteEvent] = []
    assignments: list[dict[str, Any]] = []
    stolen = 0
    max_poly = 0
    active_ends: list[int] = []
    scala_rows: list[dict[str, Any]] = []

    ordered = sorted(notes, key=lambda n: (n.tick_on, n.pitch))
    for idx, n in enumerate(ordered):
        active_ends = [e for e in active_ends if e > n.tick_on]
        active_ends.append(n.tick_off)
        max_poly = max(max_poly, len(active_ends))

        free_pool = [m_ch for m_ch in members if free_at[m_ch] <= n.tick_on]
        if free_pool:
            chosen = min(free_pool, key=lambda m_ch: (last_used[m_ch], m_ch))
        else:
            stolen += 1
            chosen = min(members, key=lambda m_ch: (free_at[m_ch], last_used[m_ch]))

        free_at[chosen] = n.tick_off
        last_used[chosen] = idx
        c = n.copy()
        c.channel = chosen
        out_notes.append(c)

        # Compute per-note 14-bit pitch bend (Scala tuning + explicit per-note cents bend).
        cents_total = float(n.pitch_bend_cents or 0.0)
        if scala_scale is not None:
            mapped = scala_midi_to_pitch_bend(
                n.pitch, scala_scale, root_midi=root_midi, pb_range_semitones=pb_range_semitones
            )
            cents_total += float(mapped["deviation_cents"])
            scala_rows.append(mapped)
        pb14 = max(0, min(16383, int(round(8192.0 + (cents_total / (pb_range_semitones * 100.0)) * 8191.0))))
        controls.append(ControlEvent(max(0, n.tick_on), "pitch_bend", chosen, pb14))

        timbre = n.timbre if n.timbre is not None else default_timbre
        if timbre is not None:
            controls.append(ControlEvent(max(0, n.tick_on), "cc", chosen, 74, max(0, min(127, int(timbre)))))
        pressure = n.pressure if n.pressure is not None else default_pressure
        if pressure is not None:
            controls.append(ControlEvent(max(0, n.tick_on), "pressure", chosen, max(0, min(127, int(pressure)))))

        assignments.append(
            {
                "note_index": idx,
                "tick_on": n.tick_on,
                "tick_off": n.tick_off,
                "pitch": n.pitch,
                "member_channel": chosen,
                "pitch_bend_14bit": pb14,
            }
        )

    distinct_used = sorted({a["member_channel"] for a in assignments})
    stats = {
        "zone": z_name,
        "master_channel": master_ch,
        "member_channels": members,
        "distinct_channels_used": distinct_used,
        "pitch_bend_range_semitones": float(pb_range_semitones),
        "max_simultaneous_notes": max_poly,
        "stolen_voices": stolen,
        "assignments": assignments,
        "scala_mapped_notes": scala_rows,
    }
    return out_notes, controls, stats


# -- CLI Mode 1: compose -----------------------------------------------------------------------------------


def _cli_compose(spec: Mapping[str, Any], out_dir: Path) -> dict[str, Any]:
    sr = _validate_sr(spec.get("sr", DEFAULT_SR))
    tpq = _validate_tpq(spec.get("tpq", DEFAULT_TPQ))
    bit_depth = spec.get("bit_depth", 24)
    title = str(spec.get("title", "Composed Cue"))
    key_str = str(spec.get("key", "C"))
    mode_arg = spec.get("mode")
    tonic_pc, norm_mode, key_fifths = parse_key_signature(key_str, str(mode_arg) if mode_arg is not None else None)
    is_minor = norm_mode in ("minor", "harmonic_minor", "melodic_minor", "dorian", "phrygian", "locrian")
    time_sig = parse_time_signature(spec.get("time_signature", "4/4"))
    num, den = time_sig
    bar_beats = float(num) * (4.0 / float(den))
    base_bpm = _validate_bpm(spec.get("bpm", 96.0))
    seed = int(spec.get("seed", 0))

    raw_sections = spec.get("sections")
    if isinstance(raw_sections, list) and raw_sections:
        sections_cfg = raw_sections
    else:
        sections_cfg = [
            {
                "name": str(spec.get("section_name", "main")),
                "progression": spec.get("progression", ["I", "vi", "IV", "V"]),
                "bpm": base_bpm,
                "dynamic": spec.get("dynamic", "mf"),
                "chord_beats": spec.get("chord_beats", bar_beats),
                "neo_riemannian": spec.get("neo_riemannian"),
                "melody": spec.get("melody", True),
                "ostinato": spec.get("ostinato", True),
            }
        ]

    tempo_segments: list[TempoSegment] = []
    markers: list[tuple[int, str]] = []
    all_chords: list[ChordSpec] = []
    all_voicings: list[tuple[int, int, int, int]] = []
    all_notes: list[NoteEvent] = []
    section_reports: list[dict[str, Any]] = []
    cur_tick = 0

    for s_idx, sec in enumerate(sections_cfg):
        sec_name = str(sec.get("name", f"section_{s_idx + 1}"))
        sec_bpm = _validate_bpm(sec.get("bpm", base_bpm))
        sec_mpqn = max(1, min(0xFFFFFF, int(round(60_000_000.0 / sec_bpm))))
        if not tempo_segments or tempo_segments[-1].mpqn != sec_mpqn:
            tempo_segments.append(TempoSegment(cur_tick, sec_mpqn))
        markers.append((cur_tick, sec_name))
        dyn = str(sec.get("dynamic", "mf")).lower()
        vel = _DYNAMIC_TO_VEL.get(dyn, 84)
        chord_beats = float(sec.get("chord_beats", bar_beats))

        sec_chords: list[ChordSpec] = []
        nr_cfg = sec.get("neo_riemannian")
        if isinstance(nr_cfg, Mapping):
            start_tok = str(nr_cfg.get("start", "C:maj"))
            cur_c = parse_chord_token(start_tok, tonic_pc=tonic_pc, mode=norm_mode, default_beats=chord_beats)
            sec_chords.append(cur_c)
            for op in nr_cfg.get("ops", []):
                r, q = apply_neo_riemannian(cur_c.root_pc, cur_c.quality, str(op))
                pcs = tuple((r + iv) % 12 for iv in CHORD_INTERVALS[q])
                cur_c = ChordSpec(_chord_symbol_label(r, q), r, q, pcs, r, chord_beats, f"NR:{op}")
                sec_chords.append(cur_c)
        else:
            prev_c: ChordSpec | None = all_chords[-1] if all_chords else None
            for tok in sec.get("progression", ["I", "IV", "V", "I"]):
                parsed = parse_chord_token(tok, tonic_pc=tonic_pc, mode=norm_mode, default_beats=chord_beats, prev_chord=prev_c)
                sec_chords.append(parsed)
                prev_c = parsed

        if "explicit_voicings" in sec and sec["explicit_voicings"] is not None:
            sec_voicings = [tuple(int(x) for x in v) for v in sec["explicit_voicings"]]
        else:
            sec_voicings, _ = solve_satb_progression(sec_chords)

        all_chords.extend(sec_chords)
        all_voicings.extend(sec_voicings)

        sec_start = cur_tick
        bass_line = [v[3] for v in sec_voicings]
        for c_obj, voicing in zip(sec_chords, sec_voicings):
            span = max(1, int(round(c_obj.duration_beats * tpq)))
            for v_idx, pitch in enumerate(voicing):
                all_notes.append(NoteEvent(cur_tick, cur_tick + max(1, int(round(span * 0.96))), int(pitch), vel, v_idx, v_idx + 1, "legato"))
            cur_tick += span

        mel_cfg = sec.get("melody", True)
        if mel_cfg:
            subdiv = float(mel_cfg.get("subdiv_beats", 1.0)) if isinstance(mel_cfg, Mapping) else 1.0
            all_notes.extend(
                generate_counterpoint_melody(
                    sec_chords,
                    bass_line,
                    tonic_pc=tonic_pc,
                    mode=norm_mode,
                    start_tick=sec_start,
                    tpq=tpq,
                    channel=4,
                    track=5,
                    subdiv_beats=subdiv,
                    seed=seed + s_idx,
                    velocity=min(120, vel + 10),
                )
            )

        ost_cfg = sec.get("ostinato", True)
        if ost_cfg:
            pat = ost_cfg.get("pattern", (0, 2, 1, 2)) if isinstance(ost_cfg, Mapping) else (0, 2, 1, 2)
            rate = float(ost_cfg.get("rate_beats", 0.5)) if isinstance(ost_cfg, Mapping) else 0.5
            all_notes.extend(
                generate_ostinato(
                    sec_chords,
                    start_tick=sec_start,
                    tpq=tpq,
                    pattern=pat,
                    rate_beats=rate,
                    channel=5,
                    track=6,
                    velocity=max(36, vel - 12),
                )
            )

        sec_bars = round((cur_tick - sec_start) / float(bar_beats * tpq), 3)
        section_reports.append(
            {
                "name": sec_name,
                "bpm": sec_bpm,
                "dynamic": dyn,
                "bars": sec_bars,
                "chords": [c.symbol for c in sec_chords],
            }
        )

    vl_audit = audit_satb_voice_leading(all_voicings)
    bar_count = max(1, int(math.ceil(cur_tick / float(bar_beats * tpq))))
    track_names = {1: "Soprano", 2: "Alto", 3: "Tenor", 4: "Bass", 5: "Melody", 6: "Ostinato"}
    controls = [
        ControlEvent(0, "program", 0, 52),
        ControlEvent(0, "program", 1, 52),
        ControlEvent(0, "program", 2, 52),
        ControlEvent(0, "program", 3, 52),
        ControlEvent(0, "program", 4, 40),
        ControlEvent(0, "program", 5, 45),
    ]
    tracks = compile_smf_tracks(
        notes=all_notes,
        controls=controls,
        tempo_segments=tempo_segments,
        time_sig=time_sig,
        key_fifths=key_fifths,
        is_minor=is_minor,
        track_names=track_names,
        markers=markers,
        tpq=tpq,
        title=title,
    )
    mid_name = _safe_out_filename(spec.get("output_midi"), "score.mid")
    xml_name = _safe_out_filename(spec.get("output_musicxml"), "score.musicxml")
    wav_name = _safe_out_filename(spec.get("output_wav"), "preview.wav")

    mid_info = write_smf_type1(out_dir / mid_name, tracks, tpq=tpq)
    parts_xml = [
        {"name": "Soprano", "abbr": "S.", "clef_sign": "G", "clef_line": 2, "midi_channel": 0, "gm_program": 52, "notes": [n for n in all_notes if n.track == 1]},
        {"name": "Alto", "abbr": "A.", "clef_sign": "G", "clef_line": 2, "midi_channel": 1, "gm_program": 52, "notes": [n for n in all_notes if n.track == 2]},
        {"name": "Tenor", "abbr": "T.", "clef_sign": "G", "clef_line": 2, "midi_channel": 2, "gm_program": 52, "notes": [n for n in all_notes if n.track == 3]},
        {"name": "Bass", "abbr": "B.", "clef_sign": "F", "clef_line": 4, "midi_channel": 3, "gm_program": 52, "notes": [n for n in all_notes if n.track == 4]},
    ]
    mel_notes = [n for n in all_notes if n.track == 5]
    if mel_notes:
        parts_xml.append({"name": "Melody", "abbr": "Mel.", "clef_sign": "G", "clef_line": 2, "midi_channel": 4, "gm_program": 40, "notes": mel_notes})
    ost_notes = [n for n in all_notes if n.track == 6]
    if ost_notes:
        parts_xml.append({"name": "Ostinato", "abbr": "Ost.", "clef_sign": "G", "clef_line": 2, "midi_channel": 5, "gm_program": 45, "notes": ost_notes})
    xml_info = write_musicxml_score(
        out_dir / xml_name,
        title=title,
        parts=parts_xml,
        tempo_segments=tempo_segments,
        time_sig=time_sig,
        key_fifths=key_fifths,
        is_minor=is_minor,
        tpq=tpq,
        total_bars=bar_count,
    )

    audio = _render_simple_stereo_notes(
        all_notes,
        family_by_channel={0: "choir", 1: "choir", 2: "choir", 3: "choir", 4: "strings", 5: "harp"},
        pan_by_channel={0: -0.45, 1: -0.15, 2: 0.15, 3: 0.45, 4: -0.25, 5: 0.35},
        tempo_segments=tempo_segments,
        tpq=tpq,
        sr=sr,
    )
    wav_info = write_wav(out_dir / wav_name, audio, sr=sr, bit_depth=bit_depth)

    return {
        "schema": COMPOSE_SCHEMA,
        "verb": "compose",
        "title": title,
        "key": key_str,
        "mode": norm_mode,
        "key_fifths": key_fifths,
        "bpm": base_bpm,
        "time_signature": f"{num}/{den}",
        "bar_count": bar_count,
        "sections": section_reports,
        "chords": [
            {
                "symbol": c.symbol,
                "roman": c.roman,
                "root_pc": c.root_pc,
                "quality": c.quality,
                "pcs": list(c.pcs),
                "duration_beats": c.duration_beats,
                "source": c.source_token,
            }
            for c in all_chords
        ],
        "voice_leading_audit": vl_audit,
        "midi": {**mid_info, "note_count": len(all_notes)},
        "musicxml": xml_info,
        "wav": wav_info,
        "files": {
            "midi": {"file": mid_info["file"], "bytes": mid_info["bytes"], "sha256": mid_info["sha256"]},
            "musicxml": {"file": xml_info["file"], "bytes": xml_info["bytes"], "sha256": xml_info["sha256"]},
            "wav": {"file": wav_info["file"], "bytes": wav_info["bytes"], "sha256": wav_info["sha256"]},
        },
    }


# -- CLI Mode 2: symphony ----------------------------------------------------------------------------------


def _resolve_default_symphony_parts(spec: Mapping[str, Any], tpq: int, bar_beats: float, bars: int) -> list[dict[str, Any]]:
    """Build a tasteful default multi-section orchestral excerpt if no explicit parts list is given."""
    raw_parts = spec.get("parts")
    if isinstance(raw_parts, list) and raw_parts:
        return raw_parts
    key_str = str(spec.get("key", "D"))
    tonic_pc, norm_mode, _ = parse_key_signature(key_str, spec.get("mode"))
    prog = spec.get("progression", ["I", "vi", "IV", "V"])
    chords = [parse_chord_token(tok, tonic_pc=tonic_pc, mode=norm_mode, default_beats=bar_beats) for tok in prog]
    voicings, _ = solve_satb_progression(chords)

    parts_out: dict[str, list[dict[str, Any]]] = {
        "violins_1": [],
        "violas": [],
        "cellos": [],
        "contrabasses": [],
        "flute": [],
        "Bb_clarinet": [],
        "F_horn": [],
        "Bb_trumpet": [],
        "timpani": [],
        "harp": [],
        "choir_soprano": [],
    }
    cur_beat = 0.0
    for idx, (c, v) in enumerate(zip(chords, voicings)):
        if idx >= bars:
            break
        dur = c.duration_beats
        art_str = "legato" if idx % 2 == 0 else "marcato"
        parts_out["violins_1"].append({"beat_abs": cur_beat, "duration_beats": dur, "pitch": v[0], "velocity": 92, "articulation": art_str})
        parts_out["violas"].append({"beat_abs": cur_beat, "duration_beats": dur, "pitch": v[1], "velocity": 78, "articulation": "sustain"})
        parts_out["cellos"].append({"beat_abs": cur_beat, "duration_beats": dur, "pitch": v[2], "velocity": 86, "articulation": "sustain"})
        parts_out["contrabasses"].append({"beat_abs": cur_beat, "duration_beats": dur, "pitch": max(28, v[3] - 12), "velocity": 84, "articulation": "sustain"})
        parts_out["flute"].append({"beat_abs": cur_beat, "duration_beats": dur * 0.5, "pitch": min(96, v[0] + 12), "velocity": 74, "articulation": "legato"})
        parts_out["Bb_clarinet"].append({"beat_abs": cur_beat + dur * 0.5, "duration_beats": dur * 0.5, "pitch": v[1], "velocity": 76, "articulation": "staccato"})
        parts_out["F_horn"].append({"beat_abs": cur_beat, "duration_beats": dur, "pitch": max(41, min(72, v[2])), "velocity": 82, "articulation": "sustain"})
        parts_out["Bb_trumpet"].append({"beat_abs": cur_beat, "duration_beats": dur * 0.5, "pitch": max(55, min(81, v[0])), "velocity": 90, "articulation": "marcato"})
        parts_out["timpani"].append({"beat_abs": cur_beat, "duration_beats": 1.0, "pitch": 38 + (c.root_pc % 12), "velocity": 96, "articulation": "marcato"})
        for step_i in range(max(1, int(round(dur)))):
            pc = c.pcs[step_i % len(c.pcs)]
            parts_out["harp"].append({"beat_abs": cur_beat + step_i, "duration_beats": 0.9, "pitch": 60 + pc, "velocity": 72, "articulation": "pizzicato"})
        parts_out["choir_soprano"].append({"beat_abs": cur_beat, "duration_beats": dur, "pitch": v[0], "velocity": 70, "articulation": "sustain"})
        cur_beat += dur
    return [{"instrument": name, "notes": evs} for name, evs in parts_out.items()]


def _cli_symphony(spec: Mapping[str, Any], out_dir: Path) -> dict[str, Any]:
    sr = _validate_sr(spec.get("sr", DEFAULT_SR))
    tpq = _validate_tpq(spec.get("tpq", DEFAULT_TPQ))
    bit_depth = spec.get("bit_depth", 24)
    title = str(spec.get("title", "Symphonic Cue"))
    key_str = str(spec.get("key", "D"))
    _tonic_pc, norm_mode, key_fifths = parse_key_signature(key_str, spec.get("mode"))
    is_minor = norm_mode in ("minor", "harmonic_minor", "melodic_minor", "dorian", "phrygian", "locrian")
    time_sig = parse_time_signature(spec.get("time_signature", "4/4"))
    num, den = time_sig
    bar_beats = float(num) * (4.0 / float(den))
    base_bpm = _validate_bpm(spec.get("base_bpm", spec.get("bpm", 110.0)))
    fps = float(spec.get("fps", 24.0))
    bars_hint = max(1, int(spec.get("bars", 4)))
    auto_octave_fit = bool(spec.get("auto_octave_fit", False))

    hit_points = spec.get("hit_points", ())
    tempo_segments, hit_report, max_hit_err_ms = solve_hit_point_tempo_map(
        hit_points,
        fps=fps,
        base_bpm=base_bpm,
        time_sig=time_sig,
        tpq=tpq,
    )

    raw_parts = _resolve_default_symphony_parts(spec, tpq, bar_beats, bars_hint)
    measure_ticks = int(round(bar_beats * tpq))

    # Allocate MIDI channels cleanly, reserving channel 9 (10 in 1-based) for unpitched percussion.
    next_mel_ch = 0
    all_notes: list[NoteEvent] = []
    controls: list[ControlEvent] = []
    keyswitches: list[tuple[int, int, int, int]] = []
    track_names: dict[int, str] = {}
    xml_parts: list[dict[str, Any]] = []
    range_violations: list[dict[str, Any]] = []
    transposition_checks: list[dict[str, Any]] = []
    instrument_layout: dict[str, dict[str, Any]] = {}
    section_counts: dict[str, int] = {k: 0 for k in ORCHESTRA_SECTIONS}
    stem_data: dict[str, tuple[list[NoteEvent], InstrumentSpec]] = {}
    max_tick = measure_ticks * bars_hint

    cc_counts = {"cc1": 0, "cc11": 0, "cc64": 0}

    for idx, p_cfg in enumerate(raw_parts, start=1):
        inst = resolve_instrument(str(p_cfg.get("instrument", "violins_1")))
        section_counts[inst.section] = section_counts.get(inst.section, 0) + 1
        if inst.is_percussion:
            ch = 9
        else:
            if next_mel_ch == 9:
                next_mel_ch = 10
            ch = next_mel_ch % 16
            next_mel_ch += 1
            if next_mel_ch == 9:
                next_mel_ch = 10
        track_names[idx] = inst.name
        if not inst.is_percussion:
            controls.append(ControlEvent(0, "program", ch, inst.gm_program))

        part_notes: list[NoteEvent] = []
        last_art: str | None = None
        for n_cfg in p_cfg.get("notes", ()):
            if "tick_on" in n_cfg:
                t_on = max(0, int(n_cfg["tick_on"]))
                t_off = max(t_on + 1, int(n_cfg.get("tick_off", t_on + tpq)))
            else:
                b_abs = float(n_cfg.get("beat_abs", 0.0))
                if "bar" in n_cfg:
                    b_abs = (int(n_cfg["bar"]) - 1) * bar_beats + (float(n_cfg.get("beat", 1.0)) - 1.0) * (4.0 / den)
                dur_b = float(n_cfg.get("duration_beats", 1.0))
                t_on = max(0, int(round(b_abs * tpq)))
                t_off = max(t_on + 1, int(round((b_abs + dur_b) * tpq)))

            raw_pitch = n_cfg.get("pitch", n_cfg.get("note", 60))
            concert_midi = note_name_to_midi(raw_pitch)
            in_range = inst.sounding_low <= concert_midi <= inst.sounding_high
            if not in_range:
                range_violations.append(
                    {
                        "instrument": inst.name,
                        "measure": (t_on // measure_ticks) + 1,
                        "tick": t_on,
                        "concert_midi": concert_midi,
                        "note_name": midi_to_note_name(concert_midi),
                        "playable_low": inst.sounding_low,
                        "playable_high": inst.sounding_high,
                        "auto_fitted": auto_octave_fit,
                    }
                )
                if auto_octave_fit:
                    while concert_midi < inst.sounding_low:
                        concert_midi += 12
                    while concert_midi > inst.sounding_high:
                        concert_midi -= 12
                    concert_midi = max(inst.sounding_low, min(inst.sounding_high, concert_midi))

            written_midi = concert_midi if inst.is_percussion else concert_midi + inst.transpose_semitones
            if inst.transpose_semitones != 0 and not inst.is_percussion:
                transposition_checks.append(
                    {
                        "instrument": inst.name,
                        "concert_midi": concert_midi,
                        "written_midi": written_midi,
                        "concert_note": midi_to_note_name(concert_midi),
                        "written_note": midi_to_note_name(written_midi),
                        "transpose_semitones": inst.transpose_semitones,
                        "musicxml_chromatic": -inst.transpose_semitones,
                    }
                )

            vel = max(1, min(127, int(n_cfg.get("velocity", _DYNAMIC_TO_VEL.get(str(n_cfg.get("dynamic", "mf")).lower(), 84)))))
            art = str(n_cfg.get("articulation", "sustain")).strip().lower()
            if not inst.is_percussion and art in inst.keyswitches and art != last_art:
                ks_tick = max(0, t_on - max(10, tpq // 48))
                keyswitches.append((ks_tick, ch, idx, inst.keyswitches[art]))
                last_art = art

            ev = NoteEvent(t_on, t_off, concert_midi, vel, ch, idx, articulation=art)
            part_notes.append(ev)
            all_notes.append(ev)
            max_tick = max(max_tick, t_off)

            if inst.use_sustain_pedal:
                controls.append(ControlEvent(max(0, t_on - 4), "cc", ch, 64, 0))
                controls.append(ControlEvent(t_on + 4, "cc", ch, 64, 127))
                cc_counts["cc64"] += 2

        # Continuous CC1 (dynamics) and CC11 (expression) phrase curves per part.
        dyn_label = str(p_cfg.get("dynamic", "mf")).lower()
        base_cc1 = _DYNAMIC_TO_CC1.get(dyn_label, 82)
        step_cc = max(1, tpq // 2)
        part_end = max((n.tick_off for n in part_notes), default=measure_ticks)
        for tick in range(0, part_end + 1, step_cc):
            ph = tick / float(max(1, part_end))
            arch = math.sin(math.pi * ph)
            cc1_val = max(12, min(127, int(round(base_cc1 * (0.72 + 0.35 * arch)))))
            cc11_val = max(24, min(127, int(round(78 + 44 * arch))))
            controls.append(ControlEvent(tick, "cc", ch, 1, cc1_val))
            controls.append(ControlEvent(tick, "cc", ch, 11, cc11_val))
            cc_counts["cc1"] += 1
            cc_counts["cc11"] += 1

        xml_parts.append(
            {
                "name": inst.name,
                "abbr": inst.abbr or inst.name[:4],
                "clef_sign": inst.clef_sign,
                "clef_line": inst.clef_line,
                "transpose_semitones": inst.transpose_semitones,
                "transpose_diatonic": inst.transpose_diatonic,
                "midi_channel": ch,
                "gm_program": inst.gm_program,
                "is_percussion": inst.is_percussion,
                "notes": part_notes,
            }
        )
        stem_data[inst.name] = (part_notes, inst)
        instrument_layout[inst.name] = {
            "section": inst.section,
            "channel": ch,
            "playable_range_midi": [inst.sounding_low, inst.sounding_high],
            "transpose_semitones": inst.transpose_semitones,
            "stage_pos_m": [inst.stage_x_m, inst.stage_y_m, inst.stage_z_m],
            "note_count": len(part_notes),
        }

    total_bars = max(1, int(math.ceil(max_tick / float(measure_ticks))))
    tracks = compile_smf_tracks(
        notes=all_notes,
        controls=controls,
        tempo_segments=tempo_segments,
        time_sig=time_sig,
        key_fifths=key_fifths,
        is_minor=is_minor,
        track_names=track_names,
        markers=[(int(h["tick"]), str(h["label"])) for h in hit_report],
        tpq=tpq,
        title=title,
        keyswitch_events=keyswitches,
    )

    mid_name = _safe_out_filename(spec.get("output_midi"), "symphony.mid")
    xml_name = _safe_out_filename(spec.get("output_musicxml"), "symphony.musicxml")
    wav_name = _safe_out_filename(spec.get("output_wav"), "preview.wav")

    mid_info = write_smf_type1(out_dir / mid_name, tracks, tpq=tpq)
    xml_info = write_musicxml_score(
        out_dir / xml_name,
        title=title,
        parts=xml_parts,
        tempo_segments=tempo_segments,
        time_sig=time_sig,
        key_fifths=key_fifths,
        is_minor=is_minor,
        tpq=tpq,
        total_bars=total_bars,
    )

    # Render mono stems and spatialize through Decca Tree (L/C/R) + spot mics.
    total_s = tick_to_seconds(max_tick, tempo_segments, tpq) + 0.85
    total_n = max(sr // 2, int(math.ceil(total_s * sr)))
    rendered_stems: dict[str, tuple[np.ndarray, InstrumentSpec]] = {}
    for name, (p_notes, inst) in stem_data.items():
        mono = np.zeros(total_n, dtype=np.float64)
        for n_idx, n in enumerate(p_notes):
            t0 = tick_to_seconds(n.tick_on, tempo_segments, tpq)
            t1 = tick_to_seconds(n.tick_off, tempo_segments, tpq)
            s0 = max(0, int(round(t0 * sr)))
            buf_n = min(total_n - s0, max(16, int(round((max(0.03, t1 - t0) + 0.16) * sr))))
            if buf_n <= 0 or s0 >= total_n:
                continue
            det_seed = int.from_bytes(
                hashlib.blake2b(f"{name}:{n_idx}".encode("utf-8"), digest_size=4).digest(),
                "big",
            )
            mono[s0 : s0 + buf_n] += _synth_voice_buffer(
                inst.synth_family,
                midi_to_hz(n.pitch),
                buf_n,
                sr,
                n.velocity,
                seed=det_seed,
                articulation=n.articulation,
            )
        rendered_stems[name] = (mono, inst)

    audio, decca_report = _render_decca_tree_mix(
        rendered_stems,
        sr,
        tree_mix=float(spec.get("tree_mix", 0.65)),
        spot_mix=float(spec.get("spot_mix", 0.35)),
        reverb_wet=float(spec.get("reverb_wet", 0.24)),
    )
    wav_info = write_wav(out_dir / wav_name, audio, sr=sr, bit_depth=bit_depth)

    return {
        "schema": SYMPHONY_SCHEMA,
        "verb": "symphony",
        "title": title,
        "key": key_str,
        "mode": norm_mode,
        "fps": fps,
        "base_bpm": base_bpm,
        "time_signature": f"{num}/{den}",
        "bar_count": total_bars,
        "sections_catalog": {k: list(v) for k, v in ORCHESTRA_SECTIONS.items()},
        "active_section_counts": section_counts,
        "instruments": instrument_layout,
        "decca_tree": {
            "mics_m": {k: list(v) for k, v in DECCA_TREE_MICS_M.items()},
            "speed_of_sound_m_s": SPEED_OF_SOUND_M_S,
            "per_instrument": decca_report,
        },
        "transposition_checks": transposition_checks,
        "range_violations": range_violations,
        "range_violation_count": len(range_violations),
        "hit_points": hit_report,
        "max_hit_point_error_ms": max_hit_err_ms,
        "tempo_segments": [{"start_tick": s.start_tick, "mpqn": s.mpqn, "bpm": round(s.bpm, 4)} for s in tempo_segments],
        "keyswitch_count": len(keyswitches),
        "cc_event_counts": cc_counts,
        "midi": {**mid_info, "note_count": len(all_notes)},
        "musicxml": xml_info,
        "wav": wav_info,
        "files": {
            "midi": {"file": mid_info["file"], "bytes": mid_info["bytes"], "sha256": mid_info["sha256"]},
            "musicxml": {"file": xml_info["file"], "bytes": xml_info["bytes"], "sha256": xml_info["sha256"]},
            "wav": {"file": wav_info["file"], "bytes": wav_info["bytes"], "sha256": wav_info["sha256"]},
        },
    }


# -- CLI Mode 3: midi_fx -----------------------------------------------------------------------------------


def _load_midi_fx_notes(spec: Mapping[str, Any], spec_dir: Path, tpq: int) -> tuple[list[NoteEvent], list[TempoSegment], tuple[int, int]]:
    if "input_midi" in spec and spec["input_midi"]:
        raw_path = Path(str(spec["input_midi"]))
        resolved = raw_path if raw_path.is_absolute() else (spec_dir / raw_path)
        parsed = parse_smf(resolved)
        return parsed["notes"], parsed["tempo_segments"], parsed["time_sig"]
    bpm = _validate_bpm(spec.get("bpm", 120.0))
    mpqn = max(1, min(0xFFFFFF, int(round(60_000_000.0 / bpm))))
    notes: list[NoteEvent] = []
    for n_cfg in spec.get("notes", ()):
        if "tick_on" in n_cfg:
            t_on = max(0, int(n_cfg["tick_on"]))
            t_off = max(t_on + 1, int(n_cfg.get("tick_off", t_on + tpq)))
        else:
            t_on = max(0, int(round(float(n_cfg.get("beat", 0.0)) * tpq)))
            t_off = max(t_on + 1, int(round((float(n_cfg.get("beat", 0.0)) + float(n_cfg.get("duration_beats", 1.0))) * tpq)))
        pitch = note_name_to_midi(n_cfg.get("pitch", n_cfg.get("note", 60)))
        notes.append(
            NoteEvent(
                tick_on=t_on,
                tick_off=t_off,
                pitch=pitch,
                velocity=int(n_cfg.get("velocity", 92)),
                channel=int(n_cfg.get("channel", 0)),
                track=int(n_cfg.get("track", 1)),
                pitch_bend_cents=(float(n_cfg["pitch_bend_cents"]) if "pitch_bend_cents" in n_cfg else None),
                timbre=(int(n_cfg["timbre"]) if "timbre" in n_cfg else None),
                pressure=(int(n_cfg["pressure"]) if "pressure" in n_cfg else None),
            )
        )
    return notes, [TempoSegment(0, mpqn)], parse_time_signature(spec.get("time_signature", "4/4"))


def _cli_midi_fx(spec: Mapping[str, Any], out_dir: Path, spec_dir: Path) -> dict[str, Any]:
    tpq = _validate_tpq(spec.get("tpq", DEFAULT_TPQ))
    notes, tempo_segments, time_sig = _load_midi_fx_notes(spec, spec_dir, tpq)
    bpm = tempo_segments[0].bpm if tempo_segments else _validate_bpm(spec.get("bpm", 120.0))
    input_count = len(notes)
    controls: list[ControlEvent] = []

    cleaner_cfg = spec.get("cleaner", {})
    quant_cfg = spec.get("quantize")
    grid_ticks = None
    strength = 1.0
    if isinstance(quant_cfg, Mapping):
        if "grid_ticks" in quant_cfg:
            grid_ticks = int(quant_cfg["grid_ticks"])
        elif "grid_beats" in quant_cfg:
            grid_ticks = max(1, int(round(float(quant_cfg["grid_beats"]) * tpq)))
        strength = float(quant_cfg.get("strength", 1.0))

    if cleaner_cfg or quant_cfg:
        notes, cleaner_stats = _clean_and_quantize_notes(
            notes,
            grid_ticks=grid_ticks,
            strength=strength,
            min_duration_ticks=int(cleaner_cfg.get("min_duration_ticks", 12)) if isinstance(cleaner_cfg, Mapping) else 12,
            deduplicate=bool(cleaner_cfg.get("deduplicate", True)) if isinstance(cleaner_cfg, Mapping) else True,
            resolve_overlaps=bool(cleaner_cfg.get("resolve_overlaps", True)) if isinstance(cleaner_cfg, Mapping) else True,
        )
    else:
        cleaner_stats = {
            "notes_quantized": 0,
            "duplicates_removed": 0,
            "overlaps_trimmed": 0,
            "zero_length_fixed": 0,
            "clamped_events": 0,
        }

    arp_cfg = spec.get("arpeggiator")
    arp_applied = False
    if isinstance(arp_cfg, Mapping) and arp_cfg.get("enabled", True):
        notes = _arpeggiate_notes(notes, arp_cfg, tpq)
        arp_applied = True

    strum_cfg = spec.get("strummer")
    strum_applied = False
    if isinstance(strum_cfg, Mapping) and strum_cfg.get("enabled", True):
        notes = _strum_notes(notes, strum_cfg, tpq, bpm)
        strum_applied = True

    groove_cfg = spec.get("groove")
    groove_report: dict[str, Any] | None = None
    if isinstance(groove_cfg, Mapping):
        notes, groove_report = _humanize_notes(notes, groove_cfg, tpq, bpm)

    # Scala .scl microtonal tuning (inline text or path relative to spec file).
    scala_scale: ScalaScale | None = None
    scala_report: dict[str, Any] | None = None
    scala_cfg = spec.get("scala")
    if isinstance(scala_cfg, Mapping):
        if "scl_text" in scala_cfg:
            scala_scale = parse_scala_scl(str(scala_cfg["scl_text"]))
        elif "scl_path" in scala_cfg:
            p = Path(str(scala_cfg["scl_path"]))
            resolved = p if p.is_absolute() else (spec_dir / p)
            scala_scale = parse_scala_scl(resolved.read_text(encoding="utf-8"))
        if scala_scale is not None:
            root_midi = int(scala_cfg.get("root_midi", 60))
            pb_range = float(scala_cfg.get("pb_range_semitones", (spec.get("mpe") or {}).get("pb_range_semitones", 48.0)))
            preview_notes = [
                scala_midi_to_pitch_bend(m, scala_scale, root_midi=root_midi, pb_range_semitones=pb_range)
                for m in sorted({n.pitch for n in notes})
            ]
            scala_report = {
                "description": scala_scale.description,
                "count": scala_scale.count,
                "period_cents": round(scala_scale.period_cents, 4),
                "intervals_cents": [round(x, 4) for x in scala_scale.intervals_cents],
                "root_midi": root_midi,
                "mapped_notes": preview_notes,
            }

    mpe_cfg = spec.get("mpe")
    mpe_report: dict[str, Any] | None = None
    if isinstance(mpe_cfg, Mapping) and mpe_cfg.get("enabled", True):
        notes, mpe_ctrls, mpe_report = allocate_mpe_channels(
            notes,
            zone=str(mpe_cfg.get("zone", "lower")),
            zone_size=int(mpe_cfg.get("zone_size", 14)),
            pb_range_semitones=float(mpe_cfg.get("pb_range_semitones", 48.0)),
            scala_scale=scala_scale,
            root_midi=int((scala_cfg or {}).get("root_midi", 60)) if isinstance(scala_cfg, Mapping) else 60,
            default_timbre=(int(mpe_cfg["default_timbre"]) if "default_timbre" in mpe_cfg else None),
            default_pressure=(int(mpe_cfg["default_pressure"]) if "default_pressure" in mpe_cfg else None),
        )
        controls.extend(mpe_ctrls)
    elif scala_scale is not None:
        pb_r = float((scala_cfg or {}).get("pb_range_semitones", 2.0)) if isinstance(scala_cfg, Mapping) else 2.0
        rm = int((scala_cfg or {}).get("root_midi", 60)) if isinstance(scala_cfg, Mapping) else 60
        for n in notes:
            mapped = scala_midi_to_pitch_bend(n.pitch, scala_scale, root_midi=rm, pb_range_semitones=pb_r)
            controls.append(ControlEvent(n.tick_on, "pitch_bend", n.channel, mapped["pitch_bend_14bit"]))

    total_ticks = max((n.tick_off for n in notes), default=tpq * 4)
    lfo_specs = spec.get("cc_lfo", ())
    lfo_events = _generate_cc_lfo_events(lfo_specs, total_ticks, tpq) if isinstance(lfo_specs, list) and lfo_specs else []
    controls.extend(lfo_events)

    # Keep all processed events grouped nicely into track 1 for crisp Type 1 output.
    for n in notes:
        n.track = 1
    tracks = compile_smf_tracks(
        notes=notes,
        controls=controls,
        tempo_segments=tempo_segments,
        time_sig=time_sig,
        track_names={1: "MIDI FX Out"},
        tpq=tpq,
        title=str(spec.get("title", "MIDI FX")),
    )
    mid_name = _safe_out_filename(spec.get("output_midi"), "processed.mid")
    mid_info = write_smf_type1(out_dir / mid_name, tracks, tpq=tpq)

    return {
        "schema": MIDI_FX_SCHEMA,
        "verb": "midi_fx",
        "tpq": tpq,
        "bpm": round(bpm, 4),
        "input_note_count": input_count,
        "output_note_count": len(notes),
        "cleaner_stats": cleaner_stats,
        "arpeggiator_applied": arp_applied,
        "strummer_applied": strum_applied,
        "groove": groove_report,
        "mpe": mpe_report,
        "scala_tuning": scala_report,
        "cc_lfo_count": len(lfo_events),
        "midi": {**mid_info, "note_count": len(notes), "control_count": len(controls)},
        "files": {
            "midi": {"file": mid_info["file"], "bytes": mid_info["bytes"], "sha256": mid_info["sha256"]},
        },
    }


# -- CLI Entrypoint ----------------------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint: ``score_orchestration.py compose|symphony|midi_fx <spec.json> <out_dir>``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3 or args[0] not in _CLI_VERBS:
        print(f"usage: score_orchestration.py <{'|'.join(_CLI_VERBS)}> <spec.json> <out_dir>", file=sys.stderr)
        return 2
    verb, spec_arg, out_arg = args
    spec_path = Path(spec_arg)
    out_dir = Path(out_arg)
    try:
        if not spec_path.is_file():
            raise FileNotFoundError(f"spec file not found: {spec_path}")
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if not isinstance(spec, Mapping):
            raise ScoreOrchestrationError("spec JSON must be an object")
        out_dir.mkdir(parents=True, exist_ok=True)
        if verb == "compose":
            report = _cli_compose(spec, out_dir)
        elif verb == "symphony":
            report = _cli_symphony(spec, out_dir)
        else:
            report = _cli_midi_fx(spec, out_dir, spec_path.parent)
        _write_json(out_dir / "report.json", report)
    except Exception as exc:
        print(f"score_orchestration {verb} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
