"""The mix gate's self-test: a clean synthetic film must pass every blocker, then each planted fault must fail
exactly its expected set of blockers and raise exactly its expected set of warnings.

The film is ten seconds: three lines, two soft cuts and a hard one, a synced knock, an unsynced whoosh, a silence
cue and a scored melody. Cases run one at a time and each folder is removed as soon as it is measured, so the
self-test never holds more than one case (about 30 MB) on disk. A fault that lives only in the master writes no
stems. The film is made of sine partials and band-limited noise, so it is honestly synthetic: the clean film raises
W01-W04, and those are part of every case's expected warnings.
"""
from __future__ import annotations

import json
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from . import canon, media, timeline
from .mix_gate import IN_SCHEMA, MIX_DEFAULTS, Mix, _need, measure

RATE, FPS, FILM_S = 48000, 24, 10.0
LINES = (("d1", 1.0, 2.25, "Where did the last train go"),
         ("d2", 4.75, 6.75, "It left before the snow came down over the hills last night"),
         ("d3", 9.0, 9.75, "Then we walk home"))
#: 4.125 s (mid-note, so no gap between notes reads as a change of sound), 5.75 s (inside line d2) and 7.0 s (a hard
#: audio cut into the silence cue).
CUT_FRAMES = (99, 138, 168)
KNOCK_FRAME, SILENCE_S, WHOOSH_S = 66, (7.0, 8.25), (8.25, 9.0)
NOTE_PITCHES = (72, 74, 76, 77, 79, 77, 76, 74)  # C5 up to G5 and back, one note every half second
MUSIC_LEVEL, SPEECH_LEVEL = 0.09, 0.14
SCENE_TWO = 0.5  # after the silence the whoosh and line d3 are 6 dB softer, which gives the film its loudness range
LINE_GAINS = {"d1": 1.0, "d2": 1.0, "d3": SCENE_TWO}
#: The warnings every case raises: the film is sine partials over noise cut off at 8 kHz, so it has band holes, no
#: low end, no air and no noise between its partials.
FILM_WARNINGS = frozenset({"W01", "W02", "W03", "W04"})
#: Each planted fault: what it does, exactly the blockers it must fail, and the warnings it adds to FILM_WARNINGS.
FAULTS: dict[str, tuple[str, frozenset[str], frozenset[str]]] = {
    "B01": ("the delivered file is cut off halfway", frozenset({"B01/delivery"}), frozenset()),
    "B02": ("the master is 10 dB too quiet (-26 LUFS)", frozenset({"B02"}), frozenset()),
    "B03": ("one sample peaks at 0.95", frozenset({"B03"}), frozenset()),
    "B04": ("four samples clip at full scale", frozenset({"B03", "B04"}), frozenset()),
    "B05": ("the master carries a 0.01 DC offset", frozenset({"B05"}), frozenset()),
    "B06": ("a 20 ms dropout of exact zeros", frozenset({"B06"}), frozenset()),
    # A fault pasted in with hard edges is a dry transient too, so it adds W05.
    "B07": ("1.5 s of near-silence where no silence is cued", frozenset({"B07"}), frozenset({"W05"})),
    "B08": ("the silence cue sits at -50 dBFS", frozenset({"B08"}), frozenset()),
    # The real fault it copies: a bed switch at a cut, heard as a splice. B10 fails on the centroid alone (loudness
    # moves about 3.5 LU, the centroid about tenfold), and the dead stop is a dry transient (W05).
    "B09": ("at a cut a low rumble stops dead and 4-16 kHz rain starts over 2.5 ms", frozenset({"B09", "B10"}),
            frozenset({"W05"})),
    "B10": ("the beds jump 10 dB for half a second after a cut", frozenset({"B10"}), frozenset()),
    "B11": ("the mix transcript drops two words of a short line", frozenset({"B11"}), frozenset()),
    "B12": ("one line is 14 dB too quiet under the beds", frozenset({"B12"}), frozenset()),
    "B13": ("the music does not duck under one line", frozenset({"B13"}), frozenset()),
    "B14": ("the first 3 s of the master are 20 dB down, then re-normalised", frozenset({"B14"}), frozenset()),
    "B15": ("the synced knock slips 3 frames late", frozenset({"B15"}), frozenset()),
    "B16": ("the unsynced whoosh is missing", frozenset({"B16"}), frozenset()),
    "B17": ("the score is played on the wrong program (a bell)", frozenset({"B17"}), frozenset()),
    "B18": ("the music is detuned by +30 cents", frozenset({"B18"}), frozenset()),
    "B19": ("the master's right channel is polarity-inverted", frozenset({"B19", "B20"}), frozenset({"W08"})),
    "B20": ("a 25 Hz rumble in antiphase under the first 6 s", frozenset({"B20"}), frozenset({"W08"})),
    "B21": ("one line is brick-walled at 1 kHz among 12 kHz lines", frozenset({"B21"}), frozenset()),
    "B22": ("one line is recorded at 5 dB SNR", frozenset({"B22"}), frozenset()),
    "B23": ("the effects stem is 16-bit", frozenset({"B23"}), frozenset()),
}
#: Faults planted in the master alone: their cases write no stems.
MASTER_FAULTS = frozenset({"B02", "B03", "B04", "B05", "B06", "B07", "B14", "B19", "B20"})


# -- sounds ----------------------------------------------------------------------------------------------------------

def _band_noise(n: int, lo: float, hi: float, rms: float, seed: int) -> np.ndarray:
    """Noise with energy only from ``lo`` to ``hi`` Hz, at ``rms``."""
    spec = np.fft.rfft(np.random.default_rng(seed).normal(size=n))
    freqs = np.fft.rfftfreq(n, 1 / RATE)
    spec[(freqs < lo) | (freqs > hi)] = 0
    x = np.fft.irfft(spec, n)
    return x * rms / max(float(np.sqrt((x ** 2).mean())), 1e-12)


def _brick_wall(x: np.ndarray, hi: float) -> np.ndarray:
    """``x`` with everything above ``hi`` Hz removed."""
    spec = np.fft.rfft(x)
    spec[np.fft.rfftfreq(len(x), 1 / RATE) > hi] = 0
    return np.fft.irfft(spec, len(x))


def _fades(n: int, fade_in_s: float, fade_out_s: float | None = None) -> np.ndarray:
    """A gain of 1 with linear fades of ``fade_in_s`` at the start and ``fade_out_s`` (the same by default) at the
    end; a fade of 0 is a hard edge."""
    k_in, k_out = (min(n // 2, int(s * RATE)) for s in (fade_in_s, fade_in_s if fade_out_s is None else fade_out_s))
    gain = np.ones(n)
    gain[:k_in], gain[n - k_out:] = np.linspace(0, 1, k_in), np.linspace(1, 0, k_out)
    return gain


def _gain_curve(n: int, spans: Sequence[tuple[float, float, float]], ramp_s: float) -> np.ndarray:
    """A gain of 1 with ``(t0, t1, gain)`` spans, each reached over a ``ramp_s`` ramp before ``t0`` and left over
    one after ``t1``."""
    t, curve = np.arange(n) / RATE, np.ones(n)
    for t0, t1, gain in spans:
        curve *= np.interp(t, [t0 - ramp_s, t0, t1, t1 + ramp_s], [1.0, gain, gain, 1.0])
    return curve


def _add(x: np.ndarray, t: float, sound: np.ndarray) -> None:
    """Add ``sound`` into ``x`` from ``t`` seconds, cut off where ``x`` ends."""
    at = int(round(t * RATE))
    lo, hi = max(0, at), min(len(x), at + len(sound))
    x[lo:hi] += sound[lo - at:hi - at]


def _notes() -> list[dict[str, Any]]:
    """The score: a note every half second, 0.45 s long, at 120 BPM in 4/4, until the hard cut into silence."""
    return [{"t_s": k * 0.5, "dur_s": 0.45, "pitch": NOTE_PITCHES[k % len(NOTE_PITCHES)], "velocity": 90,
             "channel": 0, "program": 0} for k in range(14)]


def _music(n: int, notes: Sequence[Mapping[str, Any]], bell: bool, cents: float) -> np.ndarray:
    """The notes played on a soft synth (fundamental and octaves), or on a bell's inharmonic partials."""
    partials = ((1.0, 0.12), (2.76, 0.5), (5.4, 0.35), (8.93, 0.2)) if bell else ((1.0, 1.0), (2.0, 0.4), (4.0, 0.1))
    x = np.zeros(n)
    for note in notes:
        length = int(note["dur_s"] * RATE)
        t = np.arange(length) / RATE
        f = 440.0 * 2 ** ((note["pitch"] - 69) / 12 + cents / 1200)
        tone = sum(a * np.sin(2 * np.pi * f * ratio * t) for ratio, a in partials)
        _add(x, note["t_s"], tone * np.exp(-t / 0.6) * _fades(length, 0.005))
    return x


def _speech(seconds: float, seed: int) -> np.ndarray:
    """A stand-in for a voice: a 150 Hz buzz with harmonics to 3 kHz and a breath of noise up to 12 kHz."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    buzz = sum(np.sin(2 * np.pi * 150 * k * t + k) / k for k in range(1, 21))
    breath = _band_noise(n, 4000, 12000, 0.12 * float(np.sqrt((buzz ** 2).mean())), seed)
    return (buzz + breath) * _fades(n, 0.02)


def _knock(seconds: float) -> np.ndarray:
    """A hard knock: a decaying 300 Hz thump with a noise crack."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    return (np.sin(2 * np.pi * 300 * t) * 0.6 + _band_noise(n, 200, 6000, 0.3, 11)) * np.exp(-t / 0.05)


# -- the film --------------------------------------------------------------------------------------------------------

def _dialogue(n: int, fault: str | None) -> np.ndarray:
    """The dialogue stem: each line on a quiet room tone from 0.6 s before it to 0.6 s after."""
    dialogue = np.zeros(n)
    for k, (cue, t0, t1, _) in enumerate(LINES):
        room = int((t1 - t0 + 1.2) * RATE)
        _add(dialogue, t0 - 0.6, _band_noise(room, 100, 4000, 10 ** (-66 / 20), 20 + k) * _fades(room, 0.05))
        quiet = 0.2 if fault == "B12" and cue == "d1" else 1.0
        line = _speech(t1 - t0, 30 + k) * quiet * LINE_GAINS[cue] * SPEECH_LEVEL
        if fault == "B21" and cue == "d3":
            line = _brick_wall(line, 1000.0)
        _add(dialogue, t0, line)
        if fault == "B22" and cue == "d3":
            noise = _band_noise(len(line) + RATE, 100, 8000, float(np.sqrt((line ** 2).mean())) * 10 ** (-5 / 20), 9)
            _add(dialogue, t0 - 0.5, noise * _fades(len(noise), 0.05))
    return dialogue


def _effects(n: int, fault: str | None) -> np.ndarray:
    """The effects stem: the synced knock and the whoosh; the B09 fault's rumble stops dead at the first cut."""
    effects = np.zeros(n)
    _add(effects, (KNOCK_FRAME + (3 if fault == "B15" else 0)) / FPS, 0.15 * _knock(0.3))
    if fault != "B16":
        whoosh = int((WHOOSH_S[1] - WHOOSH_S[0]) * RATE)
        _add(effects, WHOOSH_S[0], _band_noise(whoosh, 500, 8000, 0.08 * SCENE_TWO, 12) * np.hanning(whoosh))
    if fault == "B09":
        cut = CUT_FRAMES[0] / FPS
        rumble = int(1.5 * RATE)
        _add(effects, cut - 1.5, _band_noise(rumble, 40, 250, 0.05, 15) * _fades(rumble, 0.5, 0.0))
    return effects


def _ambience(n: int, fault: str | None) -> np.ndarray:
    """The ambience stem: a room bed that falls to the silence cue's floor; the B09 fault's rain starts at a cut."""
    silence_db = -50.0 if fault == "B08" else -62.0
    ambience = _band_noise(n, 60, 8000, 10 ** (-36 / 20), 13) * _gain_curve(
        n, [(*SILENCE_S, 10 ** ((silence_db + 36) / 20))], 0.05)
    if fault == "B09":
        rain = int(0.6 * RATE)  # it stops before line d2 starts
        _add(ambience, CUT_FRAMES[0] / FPS, _band_noise(rain, 4000, 16000, 0.06, 16) * _fades(rain, 0.0025, 0.2))
    return ambience


def _stems(fault: str | None) -> dict[str, np.ndarray]:
    """The four mono stems of the self-test film, with ``fault`` planted where it lives in a stem."""
    n = int(FILM_S * RATE)
    dialogue = _dialogue(n, fault)
    ducks = [(t0, t1, 1.0 if fault == "B13" and cue == "d1" else 10 ** (-12 / 20)) for cue, t0, t1, _ in LINES]
    music = (_music(n, _notes(), fault == "B17", 30.0 if fault == "B18" else 0.0) * MUSIC_LEVEL
             * _gain_curve(n, ducks, 0.1))
    effects, ambience = _effects(n, fault), _ambience(n, fault)
    if fault == "B10":
        cut = CUT_FRAMES[0] / FPS
        boost = _gain_curve(n, [(cut, cut + 0.5, 10 ** (10 / 20))], 0.01)
        music, ambience = music * boost, ambience * boost
    return {"dialogue": dialogue, "music": music, "effects": effects, "ambience": ambience}


def _plant_in_master(master: np.ndarray, fault: str | None) -> np.ndarray:
    """``master`` with a fault that lives only in the master planted."""
    master = master.copy()
    at = int(5.25 * RATE)  # inside line d2
    if fault == "B02":
        master *= 10 ** (-10 / 20)
    elif fault == "B03":
        master[at] = 0.95
    elif fault == "B04":
        master[at:at + 4] = 1.0
    elif fault == "B05":
        master += 0.01
    elif fault == "B06":
        master[at:at + int(0.02 * RATE)] = 0.0
    elif fault == "B07":
        a, b = int(8.3 * RATE), int(9.8 * RATE)
        master[a:b] = np.stack([_band_noise(b - a, 60, 8000, 10 ** (-65 / 20), 14)] * 2, axis=1)
    elif fault == "B14":
        master *= _gain_curve(len(master), [(0.0, 3.0, 10 ** (-20 / 20))], 0.2)[:, None]
    elif fault == "B19":
        master[:, 1] *= -1.0
    elif fault == "B20":
        b = int(6 * RATE)
        rumble = 0.2 * np.sin(2 * np.pi * 25 * np.arange(b) / RATE) * _fades(b, 0.5)
        master[:b] += np.stack([rumble, -rumble], axis=1)
    return master


def _transcript(lines: Sequence[tuple[str, float, float, str]], drop: Mapping[str, set[str]]) -> dict[str, Any]:
    """Word times spread through each line, leaving out ``drop[cue]``."""
    words = []
    for cue, t0, t1, text in lines:
        said = text.split()
        step = (t1 - t0 - 0.2) / len(said)
        words += [{"word": w, "start": t0 + 0.1 + i * step, "end": t0 + 0.1 + (i + 0.85) * step}
                  for i, w in enumerate(said) if w.lower() not in drop.get(cue, set())]
    return {"words": words}


def _transcripts(fault: str | None) -> dict[str, dict[str, Any]]:
    """The dry and mix transcripts; the B11 fault drops two words of line d1 from the mix."""
    drop = {"d1": {"last", "train"}} if fault == "B11" else {}
    return {"dry": _transcript(LINES, {}), "mix": _transcript(LINES, drop)}


def _cues() -> dict[str, Any]:
    """The self-test's cue sheet."""
    def frame(t: float) -> int:
        return int(round(t * FPS))
    lines = [{"id": cue, "stem": "dialogue", "type": "dialogue", "in": frame(t0), "out": frame(t1), "line": text,
              "speaker": "ANNA", "scene": "platform"} for cue, t0, t1, text in LINES]
    return {"schema": timeline.CUES_SCHEMA, "fps": FPS, "music_from_score": True, "cues": [
        *lines,
        {"id": "m1", "stem": "music", "type": "music", "in": 0, "out": CUT_FRAMES[2]},
        {"id": "fx1", "stem": "effects", "type": "effect", "in": KNOCK_FRAME, "out": KNOCK_FRAME + 6, "sync": "hard",
         "picture_frame": KNOCK_FRAME},
        {"id": "fx2", "stem": "effects", "type": "effect", "in": frame(WHOOSH_S[0]), "out": frame(WHOOSH_S[1]),
         "sync": "none"},
        {"id": "amb1", "stem": "ambience", "type": "ambience", "in": 0, "out": frame(SILENCE_S[0])},
        {"id": "s1", "stem": "ambience", "type": "silence", "in": frame(SILENCE_S[0]), "out": frame(SILENCE_S[1]),
         "floor_dbfs": [-75, -55]},
        {"id": "amb2", "stem": "ambience", "type": "ambience", "in": frame(SILENCE_S[1]), "out": frame(FILM_S)}]}


def _cuts() -> dict[str, Any]:
    """The self-test's cut list."""
    return {"schema": timeline.CUTS_SCHEMA, "fps": FPS, "frames": int(FILM_S * FPS),
            "cuts": [{"frame": CUT_FRAMES[0]}, {"frame": CUT_FRAMES[1]}, {"frame": CUT_FRAMES[2], "hard_audio": True}]}


def _stem_format(name: str, fault: str | None) -> str:
    """The sample format a self-test stem is written in: 24-bit, or 16-bit for the B23 fault's effects."""
    return "s16" if fault == "B23" and name == "effects" else "s24"


def _write_smf(path: Path, notes: Sequence[Mapping[str, Any]]) -> None:
    """A format-0 MIDI file of ``notes`` at 120 BPM, 480 ticks per beat, program 0."""
    def vlq(value: int) -> bytes:
        out = [value & 0x7F]
        while value > 0x7F:
            value >>= 7
            out.insert(0, (value & 0x7F) | 0x80)
        return bytes(out)
    events = sorted([(round(n["t_s"] * 960), 1, bytes([0x90, n["pitch"], n["velocity"]])) for n in notes]
                    + [(round((n["t_s"] + n["dur_s"]) * 960), 0, bytes([0x80, n["pitch"], 0])) for n in notes])
    body, last = b"\x00\xff\x51\x03\x07\xa1\x20\x00\xc0\x00", 0
    for tick, _, data in events:
        body += vlq(tick - last) + data
        last = tick
    body += b"\x00\xff\x2f\x00"
    path.write_bytes(b"MThd" + (6).to_bytes(4, "big") + b"\x00\x00\x00\x01\x01\xe0"
                     + b"MTrk" + len(body).to_bytes(4, "big") + body)


def _normalise(master: np.ndarray, folder: Path, target: float) -> float:
    """The gain that brings ``master`` to ``target`` LUFS integrated (the file it is read from is removed)."""
    level = media.write_wav(folder / "level.wav", master, RATE, "f32")
    try:
        found = _need(media.ebur128(level), "ffmpeg")["I"]
    finally:
        level.unlink()
    return float(10 ** ((target - found) / 20))


def write_case(folder: Path, fault: str | None = None) -> dict[str, Any]:
    """Write the self-test film with ``fault`` planted (``None`` for the clean mix) into ``folder`` and return its
    ``studio.mix_in.v1`` spec. Each mix is normalised to the target, as mastering would, before a fault that lives
    in the master is planted; B14's quiet opening is normalised again after it. A master fault writes no stems."""
    folder.mkdir(parents=True, exist_ok=True)
    stems = {name: np.stack([x, x], axis=1) for name, x in _stems(fault).items()}
    mixed = sum(stems.values())
    gain = _normalise(mixed, folder, MIX_DEFAULTS["target_lufs"])
    master = _plant_in_master(mixed * gain, fault)
    if fault == "B14":
        master *= _normalise(master, folder, MIX_DEFAULTS["target_lufs"])
    if fault in MASTER_FAULTS:
        stems = {}
    for name, x in stems.items():
        media.write_wav(folder / f"{name}.wav", x * gain, RATE, _stem_format(name, fault))
    media.write_wav(folder / "master.wav", master, RATE, "f32")
    _write_smf(folder / "score.mid", _notes())
    for kind, doc in _transcripts(fault).items():
        (folder / f"{kind}.json").write_text(json.dumps(doc))
    (folder / "cues.json").write_text(json.dumps(_cues()))
    (folder / "cuts.json").write_text(json.dumps(_cuts()))
    spec: dict[str, Any] = {
        "schema": IN_SCHEMA, "master": "master.wav", "stems": {name: f"{name}.wav" for name in stems},
        "cues": "cues.json", "cuts": "cuts.json", "transcripts": {"dry": "dry.json", "mix": "mix.json"},
        "score": "score.mid",
        "brief": {"target_lufs": -16, "tolerance_lu": 1, "true_peak_dbtp": -1, "lra": [4, 12], "fps": FPS,
                  "silent": False}}
    if fault in (None, "B01"):
        delivery = _need(media.encode_aac(folder / "master.wav", folder / "delivery.m4a"), "ffmpeg")
        if fault == "B01":
            delivery.write_bytes(delivery.read_bytes()[:delivery.stat().st_size // 2])
        spec["delivery"] = "delivery.m4a"
    (folder / "spec.json").write_text(json.dumps(spec))
    return spec


def film_mix(scratch: Path, fault: str | None = None) -> Mix:
    """The self-test film as a ``Mix`` made straight from arrays, with every stem, without files or normalisation,
    so the numpy checks can be tried on it where ffmpeg is missing. Faults planted in the master by ``write_case``
    are planted here too."""
    stems = {name: np.stack([x, x], axis=1) for name, x in _stems(fault).items()}
    return Mix(RATE, FPS, _plant_in_master(sum(stems.values()), fault), stems, _cues()["cues"], _cuts()["cuts"],
               scratch, music_from_score=True, score={"notes": _notes(), "bars": list(np.arange(0.0, FILM_S, 2.0))},
               transcripts=_transcripts(fault),
               stem_headers={n: (RATE, _stem_format(n, fault), len(x)) for n, x in stems.items()})


# -- running it ------------------------------------------------------------------------------------------------------

def _failed(report: Mapping[str, Any], kind: str) -> set[str]:
    """The ids of the checks of ``kind`` (blocker or warning) a report failed."""
    return {c["id"] for c in report["checks"] if c["kind"] == kind and c["status"] == "fail"}


def _self_test_case(folder: Path, fault: str | None) -> dict[str, Any]:
    """Write, measure and remove one case, and say whether it failed and warned exactly as expected."""
    case = folder / (fault or "clean")
    try:
        report = measure(write_case(case, fault), case, scratch=case / "scratch")
    finally:
        shutil.rmtree(case, ignore_errors=True)
    does, blockers, extra = FAULTS[fault] if fault else ("the clean mix", frozenset(), frozenset())
    failed, warned = set(report["blockers_failed"]), _failed(report, "warning")
    return {"fault": fault, "does": does, "expected": sorted(blockers), "failed": sorted(failed),
            "expected_warnings": sorted(FILM_WARNINGS | extra), "warned": sorted(warned),
            "ok": failed == blockers and warned == FILM_WARNINGS | extra, "problems": canon.validate_report(report)}


def self_test(folder: str | Path) -> dict[str, Any]:
    """Measure the clean film and each planted fault under ``folder``, one case at a time. ``ok`` when every case
    failed and warned exactly as expected. Needs ffmpeg and ffprobe."""
    if media.tool("ffmpeg") is None or media.tool("ffprobe") is None:
        return {"ok": False, "reason": "the self-test needs ffmpeg and ffprobe", "cases": []}
    cases = [_self_test_case(Path(folder), fault) for fault in (None, *FAULTS)]
    return {"ok": all(c["ok"] and not c["problems"] for c in cases), "cases": cases}
