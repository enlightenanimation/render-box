"""The mix gate: a film's mix measured against fixed numbers, so a model that cannot hear can approve or bounce it.

``mix-gate spec.json`` reads a ``studio.mix_in.v1`` spec (the master, the stems, the cue sheet, the cut list and the
brief, plus transcripts, a score and a delivered file when there are any) and writes ``out/report.json``, a
``studio.report.v1`` envelope of ``kind: "mix"``. Blockers B01-B24 decide the verdict; warnings W01-W08 are listed
per cue (over the whole film when the sheet has no cues) for the gate's reviewers and never fail it on their own.
``mix-gate --self-test`` runs ``mix_self_test``: a clean synthetic film must pass, then each planted fault must fail
exactly its expected blockers.

Every limit lives in ``MIX_DEFAULTS`` and is copied with its digest into the report; the brief sets the loudness
targets and a spec's ``thresholds`` may override any other key. A check whose input was not given is
``not_applicable`` with one of the fixed ``REASONS``; a check whose tool is missing, or that raised, is a fail with
value ``not_measured``, and B24 then fails too, so a mix can never pass unmeasured. With ``delivery``, B01-B03, B14,
B19 and B20 run again on the delivered file as ``<id>/delivery``.

Times are seconds unless a name says frames. Numpy measures read each stem as one signal: the two sides averaged,
or the left side when the sides cancel (an antiphase stem is still heard on each speaker; B19 and B20 judge the
cancellation itself).
"""
from __future__ import annotations

import contextlib
import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import numpy as np

from . import audio_measure as am
from . import canon, media, score, timeline

IN_SCHEMA = "studio.mix_in.v1"
USAGE = ("usage: studio_main.py mix-gate <spec.json>   (writes out/report.json)\n"
         "       studio_main.py mix-gate --self-test   (writes out/self_test.json)")

#: Every limit the gate applies. The brief's loudness targets replace the first four; a spec's ``thresholds`` may
#: replace any key. Levels are dBFS, loudness LUFS or LU, times seconds, frequencies Hz. Calibration: ``w01_share``
#: is 0.7, not the spec's 0.8, because a 900 Hz FFT brick wall under a whole real film holds its 30 dB drop in only
#: 75% of frames (the rest are louder events above the wall).
MIX_DEFAULTS: dict[str, Any] = {
    "target_lufs": -16.0, "tolerance_lu": 1.0, "true_peak_dbtp": -1.0, "lra_lu": [4.0, 12.0],
    "aac_kbps": 192,
    "clip_level": 0.9999, "clip_run": 3,
    "dc_offset_max": 0.005,
    "zero_run": 480,
    "silence_detect_db": -50.0, "silence_detect_s": 1.0, "silence_slack_s": 0.25,
    "silence_floor_dbfs": [-70.0, -55.0], "silence_zero_share": 0.0,
    "splice_jump_ratio": 6.0, "splice_window_s": 0.0005, "splice_context_s": 0.05,
    "cut_loudness_lu": 6.0, "cut_side_s": 1.0, "cut_centroid_ratio": 4.0, "cut_centroid_s": 0.1,
    "long_line_words": 10, "wer_long_dry": 0.05, "wer_long_mix": 0.10, "short_mix_errors": 1, "line_gap_s": 0.3,
    "speech_m_lufs": -45.0, "dialogue_over_beds_median_lu": 10.0, "dialogue_over_beds_min_lu": 6.0,
    "music_duck_db": 6.0, "duck_before_s": 1.0, "music_playing_lufs": -60.0,
    "sync_frames": {"hard": 1, "soft": 2},
    "cue_over_floor_db": 10.0, "stem_floor_min_dbfs": -90.0,
    "score_onset_s": 0.02, "score_onset_share": 0.9, "chroma_median": 0.6, "chroma_min": 0.3,
    "detune_cents": 10.0,
    "mono_loss_db": 2.0, "lr_correlation_min": 0.3,
    "dialogue_rolloff_spread_hz": 4000.0, "dialogue_floor_spread_db": 6.0, "dialogue_snr_db": 20.0,
    "dialogue_pad_s": 0.5,
    "stem_rate": 48000, "stem_formats": ["s24", "f32", "f64"], "stem_length_frames": 1,
    "w01_drop_db": 30.0, "w01_share": 0.7, "w02_low_hz": 120.0, "w02_share": [0.05, 0.35],
    "w03_rolloff_hz": 2000.0, "w03_air_db": 30.0, "w04_flatness": 0.001, "w05_rt60_s": 0.15,
    "w06_rise_db": 6.0, "w07_over_lu": 6.0, "w08_negative_s": 2.0,
}
_BRIEF_KEYS = {"target_lufs": "target_lufs", "tolerance_lu": "tolerance_lu", "true_peak_dbtp": "true_peak_dbtp",
               "lra": "lra_lu"}

#: The fixed reasons a check does not apply.
SILENT = "the brief is a silent film"
NO_STEMS = "no stems given"
NO_CUTS = "the edit has no cuts"
ALL_HARD = "every cut is a hard audio cut"
NO_SILENCE_CUES = "no silence cues"
NO_TRANSCRIPT = "no transcript given"
NO_LINES = "no dialogue lines in the cues or script"
NO_SPEECH = "no dialogue stem, or no speech on it"
NO_BEDS = "no music, effects or ambience stem under the dialogue"
NO_MUSIC = "no music stem, or no music playing before a line"
NO_SYNC = "no synced cue with a picture frame"
NO_CUES = "no cues on the given stems"
NOT_SCORED = "the music is not from a score"
NO_SCORE = "no score given"
NO_DIALOGUE_CUES = "no dialogue cues on a dialogue stem"
NO_DELIVERY_AUDIO = "the delivery has no decodable audio (see B01/delivery)"
NO_MASTER_AUDIO = "the master has no decodable audio (see B01)"
NO_CUE_SHEET = "the cue sheet has no cues, so no event can be told from an uncued one"
NO_TRANSIENTS = "no isolated transient decays far enough to time"
REASONS = (SILENT, NO_STEMS, NO_CUTS, ALL_HARD, NO_SILENCE_CUES, NO_TRANSCRIPT, NO_LINES, NO_SPEECH, NO_BEDS,
           NO_MUSIC, NO_SYNC, NO_CUES, NOT_SCORED, NO_SCORE, NO_DIALOGUE_CUES, NO_DELIVERY_AUDIO, NO_MASTER_AUDIO,
           NO_CUE_SHEET, NO_TRANSIENTS)
DELIVERY_IDS = ("B01", "B02", "B03", "B14", "B19", "B20")
BLOCK_S = 0.05  # the RMS block every floor and level below is read in


class MixGateError(ValueError):
    """A spec the gate refuses to measure; the message says what to change."""


class _NotMeasured(Exception):
    """A tool the check needs is not installed."""


class _NotApplicable(Exception):
    """A check found nothing it can judge; the message is one of the fixed ``REASONS``."""


def _need(found: Any, tool: str) -> Any:
    """``found``, or a ``not_measured`` stop when the tool that should have made it is missing (``None``)."""
    if found is None:
        raise _NotMeasured(f"{tool} is not installed")
    return found


# -- the mix being measured ------------------------------------------------------------------------------------------

@dataclass
class Mix:
    """Everything one measurement reads. Samples are float (frames, 2); tool readings are made once and kept.

    It is built from a spec by ``load`` or directly from arrays, so each check can be tried on numpy signals alone;
    tool-backed checks write the arrays they need as WAV files under ``scratch``."""

    rate: int
    fps: float
    master: np.ndarray
    stems: dict[str, np.ndarray]
    cues: list[dict[str, Any]]
    cuts: list[dict[str, Any]]
    scratch: Path
    limits: dict[str, Any] = field(default_factory=lambda: dict(MIX_DEFAULTS))
    music_from_score: bool = False
    score: dict[str, Any] | None = None
    detune_curve: list[dict[str, Any]] | None = None
    transcripts: dict[str, dict[str, Any]] = field(default_factory=dict)
    script_lines: list[dict[str, Any]] | None = None
    master_path: Path | None = None
    stem_headers: dict[str, tuple[int, str, int]] = field(default_factory=dict)  # name: (rate, format, frames)
    label: str = "master"
    _kept: dict[Any, Any] = field(default_factory=dict, init=False, repr=False)

    def keep(self, key: Any, make: Callable[[], Any]) -> Any:
        """``make()`` the first time ``key`` is asked for, the same value after."""
        if key not in self._kept:
            self._kept[key] = make()
        return self._kept[key]

    def samples(self, name: str) -> np.ndarray:
        """The stereo samples of ``master``, a stem, ``beds`` (every stem but dialogue) or ``fold`` (the master
        folded to mono, on both sides, as a mono speaker plays it)."""
        if name == "master":
            return self.master
        if name == "fold":
            mid = self.master.mean(axis=1)
            return np.stack([mid, mid], axis=1)
        if name == "beds":
            beds = np.zeros_like(self.master)
            for stem, x in self.stems.items():
                if stem != "dialogue":
                    beds[:min(len(x), len(beds))] += x[:len(beds)]
            return beds
        return self.stems[name]

    def file(self, name: str) -> Path:
        """A file holding ``samples(name)`` for ffmpeg to read; the master is read as given when it is a file.
        Without ffmpeg nothing is written: the check stops as ``not_measured``."""
        if name == "master" and self.master_path is not None:
            return self.master_path
        _need(media.tool("ffmpeg"), "ffmpeg")
        return self.keep(("file", name), lambda: media.write_wav(
            self.scratch / f"{self.label}.{name}.wav", self.samples(name), self.rate, "f32"))

    def loudness(self, name: str) -> dict[str, Any]:
        """ebur128 of ``samples(name)``: ``{I, LRA, TP, frames:[{t, M, S}]}``."""
        return self.keep(("loudness", name), lambda: _need(media.ebur128(self.file(name)), "ffmpeg"))

    def astats(self) -> dict[str, float] | None:
        """astats' whole-file numbers for the master, or ``None`` without ffmpeg."""
        if media.tool("ffmpeg") is None:
            return None
        return self.keep("astats", lambda: media.astats(self.file("master")))

    def heard(self, name: str) -> np.ndarray:
        """``samples(name)`` as one signal: the sides averaged, or the left side when they cancel."""
        return self.keep(("heard", name), lambda: heard(self.samples(name)))

    def onsets(self, name: str) -> np.ndarray:
        """Onset times of ``heard(name)``."""
        return self.keep(("onsets", name), lambda: am.onsets(self.heard(name), self.rate))

    def span(self, name: str, t0: float, t1: float) -> np.ndarray:
        """``samples(name)`` from ``t0`` to ``t1`` seconds."""
        x = self.samples(name)
        return x[max(0, int(round(t0 * self.rate))):max(0, int(round(t1 * self.rate)))]

    def cue_span(self, cue: Mapping[str, Any]) -> tuple[float, float]:
        """A cue's ``(in, out)`` in seconds."""
        return timeline.cue_span_s(cue, self.fps)

    def cut_times(self) -> list[float]:
        """Each cut's time in seconds."""
        return [timeline.frames_to_s(c["frame"], self.fps) for c in self.cuts]

    def stem_cues(self, *types: str) -> list[dict[str, Any]]:
        """The cues of ``types`` whose stem was given, in sheet order."""
        return [c for c in self.cues if c["type"] in types and c["stem"] in self.stems]


# -- numpy measures --------------------------------------------------------------------------------------------------

def heard(x: np.ndarray) -> np.ndarray:
    """One signal from stereo samples: the average of the sides, or the left side when the average is 20 dB under
    them (an antiphase stem). A mono stem's spectrum, onsets and pitch are then read the same way on any mix."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1 or x.shape[1] == 1:
        return x.reshape(-1)
    mid = x.mean(axis=1)
    sides = float((x ** 2).mean())
    return x[:, 0] if sides > 0 and float((mid ** 2).mean()) < 0.01 * sides else mid


def level_db(x: np.ndarray) -> float:
    """RMS level in dBFS over every sample and side (``DB_FLOOR`` for silence or no samples)."""
    x = np.asarray(x, dtype=np.float64)
    return float(am.to_db(float((x ** 2).mean()) if x.size else 0.0))


def longest_run(mask: np.ndarray) -> int:
    """The length of the longest run of ``True`` in a 1-D mask."""
    padded = np.concatenate([[0], np.asarray(mask, dtype=np.int8), [0]])
    edges = np.flatnonzero(np.diff(padded))
    return int((edges[1::2] - edges[::2]).max()) if len(edges) else 0


def clip_run(x: np.ndarray, level: float) -> int:
    """The longest run of samples at or above ``level`` in magnitude on any side: a flat top is clipping."""
    x = np.asarray(x).reshape(len(x), -1)
    return max(longest_run(np.abs(x[:, c]) >= level) for c in range(x.shape[1]))


def zero_run(x: np.ndarray) -> int:
    """The longest run of frames that are exactly zero on every side: a dropout, not a quiet room."""
    x = np.asarray(x).reshape(len(x), -1)
    return longest_run((x == 0).all(axis=1))


def zero_share(x: np.ndarray) -> float:
    """The share of frames that are exactly zero on every side."""
    x = np.asarray(x).reshape(len(x), -1)
    return float((x == 0).all(axis=1).mean()) if len(x) else 0.0


def splice_ratio(x: np.ndarray, rate: int, t: float, window_s: float, context_s: float) -> float:
    """The largest sample-to-sample jump within ``window_s`` of ``t`` over the median jump in the ``context_s``
    before or after it, whichever is larger, on the worse channel. Steady sound reads 1.5 to 5 and a hard splice far
    above; taking the louder side keeps a cut into a louder scene from reading as a splice."""
    x = np.asarray(x).reshape(len(x), -1)
    c, w, k = int(round(t * rate)), max(1, int(window_s * rate)), int(context_s * rate)
    if c - k < 1 or c + k > len(x):
        return 0.0
    worst = 0.0
    for side in range(x.shape[1]):
        jumps = np.abs(np.diff(x[c - k - 1:c + k, side]))  # jumps[i] lands on sample c - k + i
        near = jumps[k - w:k + w].max()
        usual = max(float(np.median(jumps[:k - w])), float(np.median(jumps[k + w:])))
        worst = max(worst, near / usual if usual > 1e-12 else (0.0 if near <= 1e-12 else 1e6))
    return float(worst)


def blocks_db(x: np.ndarray, rate: int) -> np.ndarray:
    """RMS level in dBFS of each 50 ms block."""
    return am.rms_db_blocks(x, max(1, int(BLOCK_S * rate)))


def stem_floor(x: np.ndarray, rate: int, covered: Sequence[tuple[float, float]], lowest: float) -> float:
    """A stem's floor: the 10th percentile of its 50 ms levels outside its cues, never below ``lowest``. A stem
    whose cues cover it all has only the fixed floor."""
    levels = blocks_db(x, rate)
    times = (np.arange(len(levels)) + 0.5) * BLOCK_S
    free = ~np.array([any(a <= t < b for a, b in covered) for t in times], dtype=bool)
    return max(lowest, float(np.percentile(levels[free], 10))) if free.sum() >= 10 else lowest


def power_mean_db(values: Iterable[float]) -> float | None:
    """The energy mean of loudness values in dB, or ``None`` for none."""
    v = np.asarray(list(values), dtype=np.float64)
    return float(10 * np.log10(np.mean(10 ** (v / 10)))) if len(v) else None


def spectrum(x: np.ndarray, rate: int, n_fft: int = 2048) -> tuple[np.ndarray, np.ndarray]:
    """``(power[1, bins], freqs)``: the STFT power of ``heard(x)`` summed over time, the spectrum of a whole clip."""
    power, freqs, _ = am.stft_power(heard(x), rate, n_fft)
    return power.sum(axis=0, keepdims=True), freqs


def centroid_ratio(x: np.ndarray, rate: int, t: float, near_s: float, side_s: float) -> float:
    """How far the spectral centroid strays within ``near_s`` of ``t`` from its median over ``side_s`` either side,
    as a ratio of at least 1 (either way). 10 ms frames, so a click at a cut lands in a frame of its own."""
    lo = max(0, int((t - side_s) * rate))
    power, freqs, times = am.stft_power(heard(x)[lo:int((t + side_s) * rate)], rate, n_fft=512, hop=128)
    cents, times = am.centroid(power, freqs), times + lo / rate
    sounding = cents > 0
    near = sounding & (np.abs(times - t) <= near_s)
    away = sounding & ~(np.abs(times - t) <= near_s)
    if not near.any() or not away.any():
        return 1.0
    usual = float(np.median(cents[away]))
    ratios = cents[near] / usual
    return float(max(ratios.max(), 1.0 / ratios.min()))


def words_of(text: str) -> list[str]:
    """Words compared for B11: lowercase letters, digits and apostrophes."""
    return re.findall(r"[a-z0-9']+", text.lower())


def word_errors(ref: Sequence[str], hyp: Sequence[str]) -> int:
    """Substitutions, insertions and deletions turning ``hyp`` into ``ref`` (word edit distance)."""
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1]


def tonal_warnings(x: np.ndarray, rate: int, limits: Mapping[str, Any]) -> dict[str, bool]:
    """W01-W04 for one stretch of sound, from one 8,192-point STFT (long enough to resolve the low third-octaves).

    W01 a band hole: some adjacent third-octave pair between 100 Hz and 10 kHz drops by more than ``w01_drop_db``
    in ``w01_share`` of frames. W02 lows: the share below ``w02_low_hz`` is outside ``w02_share``. W03 dull: the 85%
    roll-off is under ``w03_rolloff_hz``, or the 8-16 kHz octave is ``w03_air_db`` under one octave of 0.5-2 kHz.
    W04 synthetic: median flatness under ``w04_flatness``. Silence raises nothing."""
    power, freqs, _ = am.stft_power(heard(x), rate, n_fft=8192, hop=2400)
    loud = power.sum(axis=1) > 1e-12
    if not loud.any():
        return {"W01": False, "W02": False, "W03": False, "W04": False}
    power = power[loud]
    centres, levels = am.third_octave_levels(power, freqs)
    inside = (centres >= 100) & (centres <= 10000)
    pairs = levels[:, inside]
    holes = np.nan_to_num(pairs[:, :-1] - pairs[:, 1:], nan=0.0).max(axis=1) > limits["w01_drop_db"]
    total = power.sum(axis=0, keepdims=True)
    low = am.band_share(total, freqs, 0.0, limits["w02_low_hz"])
    air = am.band_share(total, freqs, 8000.0, 16000.0)
    mids = am.band_share(total, freqs, 500.0, 2000.0) / 2
    dull = (float(am.rolloff(total, freqs, 0.85)[0]) < limits["w03_rolloff_hz"]
            or float(am.to_db(mids) - am.to_db(air)) > limits["w03_air_db"])
    return {"W01": float(holes.mean()) >= limits["w01_share"],
            "W02": not limits["w02_share"][0] <= low <= limits["w02_share"][1],
            "W03": dull,
            "W04": float(np.median(am.flatness(power))) < limits["w04_flatness"]}


def rt60s(x: np.ndarray, rate: int, starts: Sequence[float]) -> list[float]:
    """Decay time per transient: three times the T20 (from 5 to 25 dB under the peak) of the 10 ms envelope in the
    0.5 s after each start. A sound that never falls 25 dB there (a sustained one, or one over a bed) is left out."""
    signal, block = heard(x), max(1, rate // 100)
    found = []
    for t in starts:
        part = signal[int(t * rate):int((t + 0.5) * rate)]
        env = am.rms_db_blocks(part, block)
        if len(env) < 5:
            continue
        top = int(np.argmax(env))
        after = env[top:] - env[top]
        five, twenty_five = np.flatnonzero(after <= -5), np.flatnonzero(after <= -25)
        if len(five) and len(twenty_five):
            found.append(3 * (twenty_five[0] - five[0]) * block / rate)
    return found


# -- report rows -----------------------------------------------------------------------------------------------------

def _plain(value: Any) -> Any:
    """``value`` with numpy numbers as rounded Python numbers, so it is JSON."""
    if isinstance(value, Mapping):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return round(float(value), 4)
    return value


def _kind(id: str) -> str:
    """``blocker`` for a B id, ``warning`` for a W id."""
    return "blocker" if id.startswith("B") else "warning"


def _row(id: str, ok: bool, value: Any, limit: Any, tool: str, where: Sequence[Mapping[str, Any]] = (),
         reason: str | None = None) -> dict[str, Any]:
    """A measured check: ``pass`` when ``ok``."""
    return canon.check(id, _kind(id), "pass" if ok else "fail", _plain(value), _plain(limit), tool=tool,
                       where=[_plain(dict(w)) for w in where], reason=reason)


def _skip(id: str, limit: Any, tool: str, reason: str) -> dict[str, Any]:
    """A check that does not apply, with one of the fixed ``REASONS``."""
    if reason not in REASONS:
        raise ValueError(f"{reason!r} is not one of the fixed REASONS")
    return canon.check(id, _kind(id), "not_applicable", None, _plain(limit), tool=tool, reason=reason)


def _at(t0: float, t1: float, cue: str | None = None) -> dict[str, Any]:
    """One ``where`` span."""
    return {"t0": t0, "t1": t1} if cue is None else {"t0": t0, "t1": t1, "cue": cue}


# -- blockers --------------------------------------------------------------------------------------------------------

def decodes(id: str, path: Path, silent: bool) -> dict[str, Any]:
    """B01 on one file: an audio stream is there (unless the film is silent) and decodes end to end without error.
    Value: the number of problems."""
    try:
        info = _need(media.probe(path), "ffprobe")
    except media.MediaError as broken:
        return _row(id, False, 1, 0, "ffprobe", reason=str(broken)[-300:])
    if not any(s.get("codec_type") == "audio" for s in info.get("streams") or []):
        return _row(id, silent, 0 if silent else 1, 0, "ffprobe", reason=None if silent else "no audio stream")
    errors = _need(media.decode_errors(path), "ffmpeg")
    return _row(id, not errors, len(errors), 0, "ffprobe, ffmpeg decode", reason=errors[0][-300:] if errors else None)


def _b01(mix: Mix) -> dict[str, Any]:
    """The master has sound and decodes cleanly."""
    return decodes("B01", mix.file("master"), silent=False)


def _b02(mix: Mix) -> dict[str, Any]:
    """Integrated loudness within the target, plus or minus the tolerance."""
    target, tol = mix.limits["target_lufs"], mix.limits["tolerance_lu"]
    found = mix.loudness("master")["I"]
    return _row("B02", abs(found - target) <= tol, found, [target - tol, target + tol], "ebur128")


def _b03(mix: Mix) -> dict[str, Any]:
    """True peak at or under the ceiling, as given and after an AAC encode (an encode can overshoot)."""
    ceiling = mix.limits["true_peak_dbtp"]
    aac = _need(media.encode_aac(mix.file("master"), mix.scratch / f"{mix.label}.aac.m4a",
                                 mix.limits["aac_kbps"]), "ffmpeg")
    peaks = {"as_given": mix.loudness("master")["TP"], "aac": _need(media.ebur128(aac), "ffmpeg")["TP"]}
    return _row("B03", max(peaks.values()) <= ceiling, peaks, ceiling, "ebur128")


def _b04(mix: Mix) -> dict[str, Any]:
    """No flat top: the longest run of samples at full scale stays under ``clip_run``. astats' ``Peak_count`` is
    reported beside the run (``None`` without ffmpeg); it does not judge."""
    run = clip_run(mix.master, mix.limits["clip_level"])
    stats = mix.astats()
    peaks = None if stats is None else stats.get("Peak_count")
    return _row("B04", run < mix.limits["clip_run"], {"clipped_run": run, "peak_count": peaks}, mix.limits["clip_run"],
                "numpy")


def _b05(mix: Mix) -> dict[str, Any]:
    """DC offset (astats, whole file) at or under ``dc_offset_max``."""
    found = abs(_need(_need(mix.astats(), "ffmpeg").get("DC_offset"), "astats DC_offset"))
    return _row("B05", found <= mix.limits["dc_offset_max"], found, mix.limits["dc_offset_max"], "astats")


def _b06(mix: Mix) -> dict[str, Any]:
    """No dropout: no run of ``zero_run`` frames that are exactly zero."""
    run = zero_run(mix.master)
    return _row("B06", run < mix.limits["zero_run"], run, mix.limits["zero_run"], "numpy")


def _b07(mix: Mix) -> dict[str, Any]:
    """Every silence silencedetect finds lies inside a silence cue (with ``silence_slack_s`` either side)."""
    lim = mix.limits
    found = _need(media.silencedetect(mix.file("master"), lim["silence_detect_db"], lim["silence_detect_s"]),
                  "ffmpeg")
    allowed = [mix.cue_span(c) for c in mix.cues if c["type"] == "silence"]
    slack = lim["silence_slack_s"]
    stray = [s for s in found if not any(a - slack <= s["start"] and s["end"] <= b + slack for a, b in allowed)]
    return _row("B07", not stray, len(stray), 0, "silencedetect", [_at(s["start"], s["end"]) for s in stray])


def _b08(mix: Mix) -> dict[str, Any]:
    """Each silence cue is a quiet room, not digital black: the master's RMS (DC removed) inside the cue's
    ``floor_dbfs`` and no exact-zero frames (at most ``silence_zero_share`` of them, 0 by default, as the spec says).
    Value: each cue's level."""
    cues = [c for c in mix.cues if c["type"] == "silence"]
    if not cues:
        return _skip("B08", mix.limits["silence_floor_dbfs"], "numpy", NO_SILENCE_CUES)
    levels, bad = {}, []
    for cue in cues:
        t0, t1 = mix.cue_span(cue)
        part = mix.span("master", t0, t1)
        lo, hi = cue.get("floor_dbfs", mix.limits["silence_floor_dbfs"])
        levels[cue["id"]] = level_db(part - part.mean(axis=0))  # the room's level; DC is B05's
        if not lo <= levels[cue["id"]] <= hi or zero_share(part) > mix.limits["silence_zero_share"]:
            bad.append(_at(t0, t1, cue["id"]))
    return _row("B08", not bad, levels, mix.limits["silence_floor_dbfs"], "numpy", bad)


def _b09(mix: Mix) -> dict[str, Any]:
    """At each cut, on each stem, no sample jump over ``splice_jump_ratio`` times the local median jump. Value: the
    worst ratio."""
    lim = mix.limits
    if not mix.cuts:
        return _skip("B09", lim["splice_jump_ratio"], "numpy", NO_CUTS)
    if not mix.stems:
        return _skip("B09", lim["splice_jump_ratio"], "numpy", NO_STEMS)
    worst, bad = 0.0, []
    for t in mix.cut_times():
        ratio = max(splice_ratio(x, mix.rate, t, lim["splice_window_s"], lim["splice_context_s"])
                    for x in mix.stems.values())
        worst = max(worst, ratio)
        if ratio > lim["splice_jump_ratio"]:
            bad.append(_at(t - lim["splice_window_s"], t + lim["splice_window_s"]))
    return _row("B09", not bad, worst, lim["splice_jump_ratio"], "numpy", bad)


def _b10(mix: Mix) -> dict[str, Any]:
    """At each cut that is not ``hard_audio``: the master's loudness 1 s either side (energy mean of the 400 ms
    momentary blocks lying wholly on that side) moves at most ``cut_loudness_lu``, and the centroid within
    ``cut_centroid_s`` stays within ``cut_centroid_ratio`` of its median around the cut."""
    lim = mix.limits
    limit = {"loudness_lu": lim["cut_loudness_lu"], "centroid_ratio": lim["cut_centroid_ratio"]}
    soft = [timeline.frames_to_s(c["frame"], mix.fps) for c in mix.cuts if not c.get("hard_audio")]
    if not soft:
        return _skip("B10", limit, "ebur128, numpy", ALL_HARD if mix.cuts else NO_CUTS)
    frames, side = mix.loudness("master")["frames"], lim["cut_side_s"]
    worst = {"loudness_lu": 0.0, "centroid_ratio": 1.0}
    bad = []
    for t in soft:
        before = power_mean_db(f["M"] for f in frames if t - side + 0.4 <= f["t"] <= t)
        after = power_mean_db(f["M"] for f in frames if t + 0.4 <= f["t"] <= t + side)
        jump = abs(after - before) if before is not None and after is not None else 0.0
        ratio = centroid_ratio(mix.master, mix.rate, t, lim["cut_centroid_s"], side)
        worst = {"loudness_lu": max(worst["loudness_lu"], jump), "centroid_ratio": max(worst["centroid_ratio"], ratio)}
        if jump > lim["cut_loudness_lu"] or ratio > lim["cut_centroid_ratio"]:
            bad.append(_at(t - side, t + side))
    return _row("B10", not bad, worst, limit, "ebur128 framelog, numpy", bad)


def _lines(mix: Mix) -> list[tuple[str, str, float, float]]:
    """``(cue, text, t0, t1)`` per scripted line: ``script_lines`` when given, else each dialogue cue's ``line``."""
    by_id = {c["id"]: c for c in mix.cues}
    pairs = ([(s["cue"], s["text"]) for s in mix.script_lines] if mix.script_lines is not None
             else [(c["id"], c["line"]) for c in mix.cues if c["type"] == "dialogue" and c.get("line")])
    return [(cue, text, *mix.cue_span(by_id[cue])) for cue, text in pairs]


def _line_problems(text: str, said: Sequence[Mapping[str, Any]], kind: str, lim: Mapping[str, Any]) -> list[str]:
    """What is wrong with one line in one transcript: missing, too many word errors, or a gap inside it."""
    ref, hyp = words_of(text), words_of(" ".join(w["word"] for w in said))
    if not hyp:
        return [f"missing from the {kind} transcript"]
    errors, found = word_errors(ref, hyp), []
    if len(ref) >= lim["long_line_words"]:
        if errors / len(ref) > lim[f"wer_long_{kind}"]:
            found.append(f"{kind} WER {errors / len(ref):.0%}")
    elif errors > (0 if kind == "dry" else lim["short_mix_errors"]):
        found.append(f"{errors} word(s) wrong in the {kind} transcript")
    gaps = [b["start"] - a["end"] for a, b in zip(said, said[1:])]
    if gaps and max(gaps) > lim["line_gap_s"]:
        found.append(f"a {max(gaps):.2f} s gap inside the line ({kind})")
    return found


def _b11(mix: Mix) -> dict[str, Any]:
    """Every scripted line is said as written: long lines by WER (dry and mix), short lines word for word on the dry
    take and within ``short_mix_errors`` on the mix, and no gap over ``line_gap_s`` inside a line. Value: the number
    of lines with a problem; the reason names the first ones."""
    lines, lim = _lines(mix), mix.limits
    limit = {k: lim[k] for k in ("wer_long_dry", "wer_long_mix", "short_mix_errors", "line_gap_s")}
    if not mix.transcripts:
        return _skip("B11", limit, "transcripts", NO_TRANSCRIPT)
    if not lines:
        return _skip("B11", limit, "transcripts", NO_LINES)
    bad, notes = [], []
    for cue, text, t0, t1 in lines:
        found = []
        for kind, doc in sorted(mix.transcripts.items()):
            said = [w for w in doc["words"] if t0 - 0.25 <= w["start"] < t1 + 0.25]
            found += _line_problems(text, said, kind, lim)
        if found:
            bad.append(_at(t0, t1, cue))
            notes.append(f"{cue}: {', '.join(found)}")
    return _row("B11", not bad, len(bad), limit, "transcripts", bad, reason="; ".join(notes[:3]) or None)


def _b12(mix: Mix) -> dict[str, Any]:
    """While dialogue speaks (a 400 ms block wholly inside a dialogue cue, momentary at or over ``speech_m_lufs``)
    it stays over the beds: median difference at least ``dialogue_over_beds_median_lu``, no block under
    ``dialogue_over_beds_min_lu``. A block straddling a line's edge is half silence, so it is not speech."""
    lim = mix.limits
    limit = {"median_lu": lim["dialogue_over_beds_median_lu"], "min_lu": lim["dialogue_over_beds_min_lu"]}
    if "dialogue" not in mix.stems:
        return _skip("B12", limit, "ebur128 framelog", NO_SPEECH)
    if len(mix.stems) < 2:
        return _skip("B12", limit, "ebur128 framelog", NO_BEDS)
    talk, beds = mix.loudness("dialogue")["frames"], mix.loudness("beds")["frames"]
    lines = [mix.cue_span(c) for c in mix.cues if c["type"] == "dialogue" and c["stem"] == "dialogue"]
    pairs = [(d["t"], d["M"] - b["M"]) for d, b in zip(talk, beds)
             if d["M"] >= lim["speech_m_lufs"] and any(a <= d["t"] - 0.4 and d["t"] <= z for a, z in lines)]
    if not pairs:
        return _skip("B12", limit, "ebur128 framelog", NO_SPEECH)
    over = np.array([p[1] for p in pairs])
    low = [_at(t - 0.4, t) for t, d in pairs if d < limit["min_lu"]]
    median, least = float(np.median(over)), float(over.min())
    return _row("B12", median >= limit["median_lu"] and least >= limit["min_lu"],
                {"median_lu": median, "min_lu": least}, limit, "ebur128 framelog", low)


def _b13(mix: Mix) -> dict[str, Any]:
    """Music ducks under each line: its loudness during the line is at least ``music_duck_db`` under the second
    before it. A line with no music playing before it is not judged. Value: each judged line's drop."""
    lim = mix.limits
    cues = [c for c in mix.cues if c["type"] == "dialogue"]
    if "music" not in mix.stems or not cues:
        return _skip("B13", lim["music_duck_db"], "ebur128 framelog", NO_MUSIC)
    frames = mix.loudness("music")["frames"]
    drops, bad = {}, []
    for cue in cues:
        t0, t1 = mix.cue_span(cue)
        before = power_mean_db(f["M"] for f in frames if t0 - lim["duck_before_s"] + 0.4 <= f["t"] <= t0)
        during = power_mean_db(f["M"] for f in frames if t0 + 0.4 <= f["t"] <= t1)
        if before is None or during is None or before < lim["music_playing_lufs"]:
            continue
        drops[cue["id"]] = before - during
        if drops[cue["id"]] < lim["music_duck_db"]:
            bad.append(_at(t0, t1, cue["id"]))
    if not drops:
        return _skip("B13", lim["music_duck_db"], "ebur128 framelog", NO_MUSIC)
    return _row("B13", not bad, drops, lim["music_duck_db"], "ebur128 framelog", bad)


def _b14(mix: Mix) -> dict[str, Any]:
    """Loudness range inside ``lra_lu``."""
    lo, hi = mix.limits["lra_lu"]
    found = mix.loudness("master")["LRA"]
    return _row("B14", lo <= found <= hi, found, [lo, hi], "ebur128")


def _b15(mix: Mix) -> dict[str, Any]:
    """A synced cue's sound starts on its picture frame: the onset nearest it within ``sync_frames`` (hard 1, soft 2).
    Value: each cue's offset in frames (``None`` when no onset was found)."""
    lim = mix.limits["sync_frames"]
    cues = [c for c in mix.stem_cues(*timeline.CUE_TYPES) if c.get("sync") in lim and "picture_frame" in c]
    if not cues:
        return _skip("B15", lim, "onsets", NO_SYNC)
    offsets, bad = {}, []
    for cue in cues:
        t0, t1 = mix.cue_span(cue)
        picture = timeline.frames_to_s(cue["picture_frame"], mix.fps)
        near = [t for t in mix.onsets(cue["stem"]) if t0 - 0.5 <= t <= t1]
        offsets[cue["id"]] = min(abs(t - picture) for t in near) * mix.fps if near else None
        if offsets[cue["id"]] is None or offsets[cue["id"]] > lim[cue["sync"]] + 1e-6:
            bad.append(_at(picture, picture, cue["id"]))
    return _row("B15", not bad, offsets, lim, "onsets", bad)


def _b16(mix: Mix) -> dict[str, Any]:
    """Every cue sounds: its stem is at least ``cue_over_floor_db`` over the stem's floor in the cue's window, and a
    synced effect has an onset there. Value: each cue's level over its floor."""
    lim = mix.limits
    cues = mix.stem_cues("dialogue", "music", "effect", "ambience")
    if not cues:
        return _skip("B16", lim["cue_over_floor_db"], "numpy", NO_CUES)
    floors = {stem: stem_floor(x, mix.rate, [mix.cue_span(c) for c in cues if c["stem"] == stem],
                               lim["stem_floor_min_dbfs"]) for stem, x in mix.stems.items()}
    over, bad = {}, []
    for cue in cues:
        t0, t1 = mix.cue_span(cue)
        over[cue["id"]] = level_db(mix.span(cue["stem"], t0, t1)) - floors[cue["stem"]]
        slack = 1.0 / mix.fps
        onset_missing = (cue["type"] == "effect" and cue.get("sync") in ("hard", "soft")
                         and not any(t0 - slack <= t <= t1 for t in mix.onsets(cue["stem"])))
        if over[cue["id"]] < lim["cue_over_floor_db"] or onset_missing:
            bad.append(_at(t0, t1, cue["id"]))
    return _row("B16", not bad, over, lim["cue_over_floor_db"], "numpy", bad)


def _expected_chroma(notes: Sequence[Mapping[str, Any]], t0: float, t1: float) -> np.ndarray:
    """The score's pitch classes sounding from ``t0`` to ``t1``, weighted by overlap and velocity."""
    out = np.zeros(12)
    for n in notes:
        overlap = min(t1, n["t_s"] + n["dur_s"]) - max(t0, n["t_s"])
        if overlap > 0:
            out[n["pitch"] % 12] += overlap * n["velocity"]
    return out


def _bar_correlations(mix: Mix, notes: Sequence[Mapping[str, Any]], bars: Sequence[float]) -> list[float]:
    """Per bar with notes in it: the correlation of the score's chroma with the music stem's."""
    power, freqs, times = am.stft_power(mix.heard("music"), mix.rate, n_fft=8192, hop=2400)
    heard_chroma = am.chroma(power, freqs)
    ends = [*bars[1:], max(n["t_s"] + n["dur_s"] for n in notes)]
    found = []
    for t0, t1 in zip(bars, ends):
        want, inside = _expected_chroma(notes, t0, t1), (times >= t0) & (times < t1)
        if want.sum() <= 0 or not inside.any():
            continue
        got = heard_chroma[inside].mean(axis=0)
        r = np.corrcoef(want, got)[0, 1] if want.std() > 0 and got.std() > 0 else 0.0
        found.append(float(np.nan_to_num(r)))
    return found


def _b17(mix: Mix) -> dict[str, Any]:
    """Music made from a score follows it: at least ``score_onset_share`` of the score's notes have an onset within
    ``score_onset_s``, and the per-bar chroma correlation has median at least ``chroma_median`` and none under
    ``chroma_min``."""
    lim = mix.limits
    limit = {k: lim[k] for k in ("score_onset_share", "score_onset_s", "chroma_median", "chroma_min")}
    if not mix.music_from_score:
        return _skip("B17", limit, "numpy", NOT_SCORED)
    if "music" not in mix.stems:
        return _skip("B17", limit, "numpy", NO_MUSIC)
    if mix.score is None or not mix.score["notes"]:
        return _row("B17", False, None, limit, "numpy", reason="music_from_score is set but no score was given")
    notes, heard_at = mix.score["notes"], mix.onsets("music")
    hits = [len(heard_at) > 0 and float(np.abs(heard_at - n["t_s"]).min()) <= lim["score_onset_s"] for n in notes]
    bars = _bar_correlations(mix, notes, mix.score["bars"] or [0.0])
    value = {"onset_share": float(np.mean(hits)), "chroma_median": float(np.median(bars)) if bars else 0.0,
             "chroma_min": min(bars) if bars else 0.0}
    ok = (value["onset_share"] >= lim["score_onset_share"] and value["chroma_median"] >= lim["chroma_median"]
          and value["chroma_min"] >= lim["chroma_min"])
    missed = [_at(n["t_s"], n["t_s"] + n["dur_s"]) for n, hit in zip(notes, hits) if not hit]
    return _row("B17", ok, value, limit, "numpy", missed[:20])


def _segments(curve: Sequence[Mapping[str, Any]] | None, end: float) -> list[tuple[float, float, float]]:
    """``(t0, t1, cents)`` detune segments; with no curve, the whole film at 0 cents."""
    return [(s["t0"], s["t1"], s["cents"]) for s in curve] if curve else [(0.0, end, 0.0)]


def _b18(mix: Mix) -> dict[str, Any]:
    """Each scored note sounds at its pitch plus the ``detune_curve``: per segment, the median of each note's
    measured offset (``peak_cents`` at the note's middle) within ``detune_cents``. Value: each segment's median."""
    limit = mix.limits["detune_cents"]
    if mix.score is None or not mix.score["notes"]:
        return _skip("B18", limit, "numpy", NO_SCORE)
    if "music" not in mix.stems:
        return _skip("B18", limit, "numpy", NO_MUSIC)
    medians, bad = {}, []
    for t0, t1, cents in _segments(mix.detune_curve, len(mix.master) / mix.rate):
        offsets = []
        for n in (n for n in mix.score["notes"] if t0 <= n["t_s"] < t1):
            f = 440.0 * 2 ** ((n["pitch"] - 69) / 12 + cents / 1200)
            found = am.peak_cents(mix.heard("music"), mix.rate, n["t_s"] + n["dur_s"] / 2, f)
            offsets.append(100.0 if found is None else found)
        if offsets:
            medians[f"{t0:g}-{t1:g}"] = float(np.median(offsets))
            if abs(medians[f"{t0:g}-{t1:g}"]) > limit:
                bad.append(_at(t0, t1))
    return _row("B18", not bad, medians, limit, "numpy peak_cents", bad)


def _b19(mix: Mix) -> dict[str, Any]:
    """Folded to mono, the master loses at most ``mono_loss_db`` of integrated loudness."""
    loss = mix.loudness("master")["I"] - mix.loudness("fold")["I"]
    return _row("B19", loss <= mix.limits["mono_loss_db"], loss, mix.limits["mono_loss_db"], "ebur128")


def _b20(mix: Mix) -> dict[str, Any]:
    """Left and right correlate at least ``lr_correlation_min`` over the whole master."""
    found = float(am.lr_correlation(mix.master)[0])
    return _row("B20", found >= mix.limits["lr_correlation_min"], found, mix.limits["lr_correlation_min"], "numpy")


def _dialogue_clips(mix: Mix) -> dict[str, list[dict[str, Any]]]:
    """The dialogue cues on the dialogue stem, by scene (one unnamed scene when cues name none)."""
    scenes: dict[str, list[dict[str, Any]]] = {}
    for cue in (c for c in mix.cues if c["type"] == "dialogue" and "dialogue" in mix.stems):
        scenes.setdefault(cue.get("scene", ""), []).append(cue)
    return scenes


def _b21(mix: Mix) -> dict[str, Any]:
    """Every dialogue clip has the same brightness as its scene: its 99% roll-off within
    ``dialogue_rolloff_spread_hz`` of the scene median (a band-limited take stands out). Value: each clip's roll-off."""
    limit = mix.limits["dialogue_rolloff_spread_hz"]
    scenes = _dialogue_clips(mix)
    if not scenes:
        return _skip("B21", limit, "numpy", NO_DIALOGUE_CUES)
    found, bad = {}, []
    for cues in scenes.values():
        for cue in cues:
            power, freqs = spectrum(mix.span("dialogue", *mix.cue_span(cue)), mix.rate)
            found[cue["id"]] = float(am.rolloff(power, freqs, 0.99)[0])
        middle = float(np.median([found[c["id"]] for c in cues]))
        bad += [_at(*mix.cue_span(c), c["id"]) for c in cues if abs(found[c["id"]] - middle) > limit]
    return _row("B21", not bad, found, limit, "numpy", bad)


def _b22(mix: Mix) -> dict[str, Any]:
    """Every dialogue clip sits on a matching, quiet floor: the floor (10th percentile of 50 ms levels over the clip
    plus ``dialogue_pad_s`` each side) spreads at most ``dialogue_floor_spread_db`` in a scene, and speech (the
    clip's RMS) is at least ``dialogue_snr_db`` over it."""
    lim = mix.limits
    limit = {"floor_spread_db": lim["dialogue_floor_spread_db"], "snr_db": lim["dialogue_snr_db"]}
    scenes = _dialogue_clips(mix)
    if not scenes:
        return _skip("B22", limit, "numpy", NO_DIALOGUE_CUES)
    spread, snr, bad = 0.0, float("inf"), []
    for cues in scenes.values():
        floors = {}
        for cue in cues:
            t0, t1 = mix.cue_span(cue)
            pad = lim["dialogue_pad_s"]
            floors[cue["id"]] = float(np.percentile(blocks_db(mix.span("dialogue", t0 - pad, t1 + pad), mix.rate), 10))
            clip_snr = level_db(mix.span("dialogue", t0, t1)) - floors[cue["id"]]
            snr = min(snr, clip_snr)
            if clip_snr < limit["snr_db"]:
                bad.append(_at(t0, t1, cue["id"]))
        scene_spread = max(floors.values()) - min(floors.values())
        spread = max(spread, scene_spread)
        if scene_spread > limit["floor_spread_db"]:  # name the clips furthest from the scene's usual floor
            middle = float(np.median(list(floors.values())))
            odd = [c for c in cues if abs(floors[c["id"]] - middle) > limit["floor_spread_db"] / 2]
            bad += [_at(*mix.cue_span(c), c["id"]) for c in odd if c["id"] not in {w.get("cue") for w in bad}]
    return _row("B22", not bad, {"floor_spread_db": spread, "min_snr_db": snr}, limit, "numpy", bad)


def _b23(mix: Mix) -> dict[str, Any]:
    """Stems are delivered as mixed: ``stem_rate``, a float or 24-bit format, and equal lengths within
    ``stem_length_frames`` picture frames. Value: the number of problems; the reason lists them."""
    lim = mix.limits
    limit = {"rate": lim["stem_rate"], "formats": lim["stem_formats"], "length_frames": lim["stem_length_frames"]}
    headers = mix.stem_headers or {n: (mix.rate, "f32", len(x)) for n, x in mix.stems.items()}
    if not headers:
        return _skip("B23", limit, "header", NO_STEMS)
    problems = [f"{n} is {rate} Hz" for n, (rate, _, _) in headers.items() if rate != lim["stem_rate"]]
    problems += [f"{n} is {fmt}" for n, (_, fmt, _) in headers.items() if fmt not in lim["stem_formats"]]
    seconds = [frames / rate for rate, _, frames in headers.values()]
    if (max(seconds) - min(seconds)) * mix.fps > lim["stem_length_frames"]:
        problems.append(f"stem lengths differ by {(max(seconds) - min(seconds)) * mix.fps:.1f} frames")
    return _row("B23", not problems, len(problems), limit, "header", reason="; ".join(problems) or None)


BLOCKERS: dict[str, Callable[[Mix], dict[str, Any]]] = {
    "B01": _b01, "B02": _b02, "B03": _b03, "B04": _b04, "B05": _b05, "B06": _b06, "B07": _b07, "B08": _b08,
    "B09": _b09, "B10": _b10, "B11": _b11, "B12": _b12, "B13": _b13, "B14": _b14, "B15": _b15, "B16": _b16,
    "B17": _b17, "B18": _b18, "B19": _b19, "B20": _b20, "B21": _b21, "B22": _b22, "B23": _b23,
}
TOOLS = {"B01": "ffprobe, ffmpeg decode", "B02": "ebur128", "B03": "ebur128", "B05": "astats", "B07": "silencedetect",
         "B10": "ebur128 framelog, numpy", "B12": "ebur128 framelog", "B13": "ebur128 framelog", "B14": "ebur128",
         "B19": "ebur128", "W07": "ebur128 framelog"}


# -- warnings --------------------------------------------------------------------------------------------------------

Raise = tuple[str | None, float, float]  # (cue id or None for the whole film, t0, t1)


def _spans(mix: Mix) -> list[Raise]:
    """The stretches W01-W05 and W07 are read over: every cue but silence at least 0.25 s long or, when the sheet
    has none, the whole film as one stretch, so a film without cues is still judged rather than passed."""
    cues = [c for c in mix.cues if c["type"] != "silence" and (c["out"] - c["in"]) / mix.fps >= 0.25]
    return [(c["id"], *mix.cue_span(c)) for c in cues] or [(None, 0.0, len(mix.master) / mix.rate)]


def _tonal(mix: Mix) -> list[tuple[Raise, dict[str, bool]]]:
    """W01-W04 for each stretch of the master."""
    return mix.keep("tonal", lambda: [(span, tonal_warnings(mix.span("master", span[1], span[2]), mix.rate,
                                                            mix.limits)) for span in _spans(mix)])


def _tonal_raises(id: str) -> Callable[[Mix], list[Raise]]:
    """The raises of one of W01-W04."""
    def raises(mix: Mix) -> list[Raise]:
        return [span for span, flags in _tonal(mix) if flags[id]]
    return raises


def _w05(mix: Mix) -> list[Raise]:
    """W05 too dry: the isolated transients (none other within 0.5 s after) in a stretch decay in under
    ``w05_rt60_s`` (median). They are timed on the effects stem when there is one, since a bed under the master
    hides a decay. When no transient anywhere can be timed the check does not apply: it never passes unjudged."""
    source = "effects" if "effects" in mix.stems else "master"
    starts = mix.onsets(source)
    lone = [t for i, t in enumerate(starts) if i + 1 == len(starts) or starts[i + 1] - t >= 0.5]
    found, timed = [], 0
    for cue, t0, t1 in _spans(mix):
        decays = rt60s(mix.samples(source), mix.rate, [t for t in lone if t0 <= t < t1])
        timed += len(decays)
        if decays and float(np.median(decays)) < mix.limits["w05_rt60_s"]:
            found.append((cue, t0, t1))
    if not timed:
        raise _NotApplicable(NO_TRANSIENTS)
    return found


def _w06(mix: Mix) -> list[Raise]:
    """W06 an uncued event: an onset outside every cue where the level rises more than ``w06_rise_db``. Without any
    cue every onset would count, so the check does not apply."""
    if not mix.cues:
        raise _NotApplicable(NO_CUE_SHEET)
    spans = [mix.cue_span(c) for c in mix.cues]
    found = []
    for t in mix.onsets("master"):
        if any(a - BLOCK_S <= t <= b + BLOCK_S for a, b in spans):
            continue
        rise = level_db(mix.span("master", t, t + BLOCK_S)) - level_db(mix.span("master", t - BLOCK_S, t))
        if rise > mix.limits["w06_rise_db"]:
            found.append((None, float(t), float(t) + BLOCK_S))
    return found


def _w07(mix: Mix) -> list[Raise]:
    """W07 too loud for a moment: short-term loudness in a stretch more than ``w07_over_lu`` over the target."""
    ceiling = mix.limits["target_lufs"] + mix.limits["w07_over_lu"]
    frames = mix.loudness("master")["frames"]
    return [(cue, t0, t1) for cue, t0, t1 in _spans(mix)
            if any(t0 <= f["t"] <= t1 and f["S"] > ceiling for f in frames)]


def _w08(mix: Mix) -> list[Raise]:
    """W08 a phase problem: left and right anticorrelated for more than ``w08_negative_s`` running seconds."""
    negative = am.lr_correlation(mix.master, mix.rate) < 0
    run = longest_run(negative)
    return [(None, 0.0, len(mix.master) / mix.rate)] if run > mix.limits["w08_negative_s"] else []


WARNINGS: dict[str, Callable[[Mix], list[Raise]]] = {
    "W01": _tonal_raises("W01"), "W02": _tonal_raises("W02"), "W03": _tonal_raises("W03"),
    "W04": _tonal_raises("W04"), "W05": _w05, "W06": _w06, "W07": _w07, "W08": _w08,
}


def _warning_row(id: str, raises: Sequence[Raise], cues: Sequence[Mapping[str, Any]]
                 ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """A warning's row and its ``warnings_raised`` entries. A raise on a cue that exempts the check carries the
    cue's reason as ``exempted_by`` and does not count; the row fails while any raise counts."""
    exempt = {c["id"]: {e["check"]: e["reason"] for e in c.get("exempt", [])} for c in cues}
    listed, counted = [], []
    for cue, t0, t1 in raises:
        entry: dict[str, Any] = {"id": id} if cue is None else {"id": id, "cue": cue}
        reason = exempt.get(cue, {}).get(id) if cue is not None else None
        if reason:
            entry["exempted_by"] = reason
        else:
            counted.append(_at(t0, t1, cue))
        listed.append(entry)
    return _row(id, not counted, len(counted), 0, TOOLS.get(id, "numpy"), counted), listed


# -- running the checks ----------------------------------------------------------------------------------------------

Measured = tuple[dict[str, Any], list[dict[str, Any]]]  # a check row and the warnings it raised


def _measured(id: str, run: Callable[[], Measured]) -> Measured:
    """``run()``, or a ``not_measured`` fail when its tool is missing or it raised: a check never passes silently.
    A check that found nothing to judge is ``not_applicable`` with its reason."""
    try:
        return run()
    except _NotApplicable as nothing:
        return _skip(id, None, TOOLS.get(id, "numpy"), str(nothing)), []
    except _NotMeasured as missing:
        reason = str(missing)
    except Exception as failed:  # noqa: BLE001 - any failure to measure is reported, never raised past the gate
        reason = f"{type(failed).__name__}: {failed}"[:300]
    return canon.not_measured(id, _kind(id), None, tool=TOOLS.get(id, "numpy"), reason=reason), []


def _guarded(id: str, run: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    """``_measured`` for a check that raises no warnings."""
    return _measured(id, lambda: (run(), []))[0]


def check_rows(mix: Mix, ids: Iterable[str] | None = None) -> Measured:
    """``(checks, warnings_raised)`` for the blockers and warnings in ``ids`` (all of them by default), in id order.
    B24 is added by ``measure``, over every row."""
    rows, raised = [], []
    for id in sorted(set(ids) if ids is not None else set(BLOCKERS) | set(WARNINGS)):
        if id in BLOCKERS:
            row, listed = _measured(id, lambda id=id: (BLOCKERS[id](mix), []))
        else:
            row, listed = _measured(id, lambda id=id: _warning_row(id, WARNINGS[id](mix), mix.cues))
        rows.append(row)
        raised += listed
    return rows, raised


def b24(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """B24: no check is ``not_measured``. Value: the ids that were not."""
    missing = [r["id"] for r in rows if r.get("value") == canon.NOT_MEASURED]
    return _row("B24", not missing, missing, [], "report")


def _delivery_rows(mix: Mix, delivery: Path) -> list[dict[str, Any]]:
    """B01-B03, B14, B19 and B20 again on the delivered file, as ``<id>/delivery``. Without decodable audio only
    B01 is judged; the rest point at it."""
    first = _guarded("B01", lambda: decodes("B01", delivery, silent=False))
    first["id"] = "B01/delivery"
    if first["status"] != "pass":
        return [first] + [_skip(f"{id}/delivery", None, TOOLS.get(id, "numpy"), NO_DELIVERY_AUDIO)
                          for id in DELIVERY_IDS[1:]]
    try:
        samples = _decode(delivery, mix.scratch / "delivery.decoded.wav", mix.rate)
    except (_NotMeasured, media.MediaError) as failed:
        return [first] + [canon.not_measured(f"{id}/delivery", "blocker", None, tool=TOOLS.get(id, "numpy"),
                                             reason=str(failed)[-300:]) for id in DELIVERY_IDS[1:]]
    rows, _ = check_rows(replace(mix, master=samples, master_path=delivery, label="delivery"), DELIVERY_IDS[1:])
    return [first, *({**row, "id": f"{row['id']}/delivery"} for row in rows)]


def _decode(path: Path, out: Path, rate: int) -> np.ndarray:
    """The audio of ``path`` as float stereo samples at ``rate``, through ffmpeg (B19 and B20 read samples)."""
    program = _need(media.tool("ffmpeg"), "ffmpeg")
    done = subprocess.run([program, "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "2", "-ar", str(rate),
                           "-c:a", "pcm_f32le", str(out)], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          check=False)
    if done.returncode != 0:
        raise media.MediaError(f"ffmpeg could not decode {path.name}: {done.stderr.strip()[-300:]}")
    return media.read_wav(out).samples


# -- reading a spec --------------------------------------------------------------------------------------------------

def _resolve(base: Path, value: Any, what: str) -> Path:
    """A spec path, relative to the spec's folder."""
    if not isinstance(value, str) or not value or not (base / value).is_file():
        raise MixGateError(f"{what} is a path to a file beside the spec, got {value!r}")
    return base / value


def _document(base: Path, value: Any, what: str, inputs: dict[str, str]) -> Any:
    """A JSON input given inline or as a path, its digest recorded under ``what``."""
    if isinstance(value, (Mapping, list)):
        inputs[what] = canon.digest(value)
        return value
    path = _resolve(base, value, what)
    inputs[what] = canon.sha256_file(path)
    return json.loads(path.read_text())


def limits_for(brief: Mapping[str, Any], overrides: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """``MIX_DEFAULTS`` with the brief's targets and the spec's ``thresholds`` applied; an unknown key is refused."""
    unknown = set(overrides or {}) - set(MIX_DEFAULTS)
    if unknown:
        raise MixGateError(f"thresholds has unknown keys {sorted(unknown)}; the keys are those of MIX_DEFAULTS")
    limits = {**MIX_DEFAULTS, **{key: brief[name] for name, key in _BRIEF_KEYS.items() if name in brief}}
    return {**limits, **dict(overrides or {})}


def _validate(spec: Any) -> None:
    """Refuse a spec that is not a ``studio.mix_in.v1``."""
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise MixGateError(f"the spec is a {IN_SCHEMA} object")
    brief = spec.get("brief")
    if not isinstance(brief, Mapping) or not isinstance(brief.get("fps"), (int, float)) or brief["fps"] <= 0:
        raise MixGateError("brief is {target_lufs, tolerance_lu, true_peak_dbtp, lra, fps, silent} with fps above 0")
    if not brief.get("silent") and "master" not in spec:
        raise MixGateError("master is required unless the brief is silent")
    stems = spec.get("stems", {})
    if not isinstance(stems, Mapping) or not set(stems) <= set(timeline.STEMS):
        raise MixGateError(f"stems maps names from {timeline.STEMS} to WAV paths")
    if "cues" not in spec or "cuts" not in spec:
        raise MixGateError("cues and cuts are required (a path or an inline document)")
    transcripts = spec.get("transcripts", {})
    if not isinstance(transcripts, Mapping) or not set(transcripts) <= {"dry", "mix"}:
        raise MixGateError("transcripts is {dry?, mix?}, each a transcript {words: [{word, start, end}]}")


def _stereo(samples: np.ndarray) -> np.ndarray:
    """Samples as (frames, 2): a mono file is spread to both sides, extra sides are dropped."""
    return samples[:, :2] if samples.shape[1] >= 2 else np.repeat(samples, 2, axis=1)


def load(spec: Mapping[str, Any], base: Path, scratch: Path) -> tuple[Mix, dict[str, str]]:
    """The ``Mix`` a spec describes and the digest of every input. A stem at another rate than the master is kept
    out of the numpy measures (they need one rate) but stays in ``stem_headers``, where B23 fails it. The spec has
    passed ``_validate``."""
    inputs: dict[str, str] = {}
    brief = spec["brief"]
    inputs["brief"] = canon.digest(brief)
    fps = float(brief["fps"])
    cues = timeline.load_cues(_document(base, spec["cues"], "cues", inputs))
    cuts = timeline.load_cuts(_document(base, spec["cuts"], "cuts", inputs))
    if not cues["fps"] == cuts["fps"] == fps:
        raise MixGateError(f"the brief, cue sheet and cut list share one fps (found {fps:g}, {cues['fps']:g}, "
                           f"{cuts['fps']:g})")
    master_path = _resolve(base, spec["master"], "master")
    inputs["master"] = canon.sha256_file(master_path)
    master = media.read_wav(master_path)
    stems, headers = {}, {}
    for name, value in spec.get("stems", {}).items():
        path = _resolve(base, value, f"stems.{name}")
        inputs[f"stems.{name}"] = canon.sha256_file(path)
        wav = media.read_wav(path)
        headers[name] = (wav.rate, wav.sample_format, len(wav.samples))
        if wav.rate == master.rate:
            stems[name] = _stereo(wav.samples)
    transcripts = {kind: _document(base, value, f"transcripts.{kind}", inputs)
                   for kind, value in spec.get("transcripts", {}).items()}
    smf = None
    if spec.get("score"):
        path = _resolve(base, spec["score"], "score")
        inputs["score"] = canon.sha256_file(path)
        smf = score.read_smf(path)
    for key in ("script_lines", "detune_curve"):
        if spec.get(key) is not None:
            inputs[key] = canon.digest(spec[key])
    known = {c["id"] for c in cues["cues"]}
    if any(line.get("cue") not in known for line in spec.get("script_lines") or []):
        raise MixGateError("each script line is {cue, text} naming a cue on the sheet")
    mix = Mix(rate=master.rate, fps=fps, master=_stereo(master.samples), stems=stems, cues=cues["cues"],
              cuts=cuts["cuts"], scratch=scratch, limits=limits_for(brief, spec.get("thresholds")),
              music_from_score=bool(cues.get("music_from_score")), score=smf, detune_curve=spec.get("detune_curve"),
              transcripts=transcripts, script_lines=spec.get("script_lines"), master_path=master_path,
              stem_headers=headers)
    return mix, inputs


def _silent_report(spec: Mapping[str, Any], base: Path) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """The rows of a silent film: only B01 is judged (any audio there must still decode); the rest do not apply."""
    inputs = {"brief": canon.digest(spec["brief"])}
    rows = []
    for id, key in (("B01", "master"), ("B01/delivery", "delivery")):
        if spec.get(key):
            path = _resolve(base, spec[key], key)
            inputs[key] = canon.sha256_file(path)
            row = _guarded("B01", lambda path=path: decodes("B01", path, silent=True))
            rows.append({**row, "id": id})
    if not any(r["id"] == "B01" for r in rows):
        rows.insert(0, _skip("B01", 0, TOOLS["B01"], SILENT))
    rows += [_skip(id, None, TOOLS.get(id, "numpy"), SILENT) for id in sorted({*BLOCKERS, *WARNINGS} - {"B01"})]
    return rows, inputs


def _undecodable_report(spec: Mapping[str, Any], master: Path, first: dict[str, Any]) -> dict[str, Any]:
    """The report for a master that is not decodable audio: B01 fails and every other check points at it."""
    rows = [first, *(_skip(id, None, TOOLS.get(id, "numpy"), NO_MASTER_AUDIO)
                     for id in sorted({*BLOCKERS, *WARNINGS} - {"B01"}))]
    inputs = {"brief": canon.digest(spec["brief"]), "master": canon.sha256_file(master)}
    return canon.make_report("mix", inputs=inputs, thresholds=limits_for(spec["brief"], spec.get("thresholds")),
                             checks=[*rows, b24(rows)])


def measure(spec: Mapping[str, Any], base: str | Path = ".", scratch: Path | None = None) -> dict[str, Any]:
    """The ``studio.report.v1`` envelope (``kind: "mix"``) for a ``studio.mix_in.v1`` spec, its paths read from
    ``base``. The files tools read are written under ``scratch`` (left for the caller to remove), or under a
    temporary folder removed at the end. B01 runs first, so a master that does not decode fails B01 rather than
    stopping the gate. Raises ``MixGateError`` (or a ``TimelineError``, ``MediaError`` or ``ScoreError``) for a spec
    that cannot be measured at all; every problem with the sound itself is a row instead."""
    base = Path(base)
    _validate(spec)
    if spec["brief"].get("silent"):
        rows, inputs = _silent_report(spec, base)
        return canon.make_report("mix", inputs=inputs, thresholds=limits_for(spec["brief"], spec.get("thresholds")),
                                 checks=[*rows, b24(rows)])
    master = _resolve(base, spec["master"], "master")
    first = _guarded("B01", lambda: decodes("B01", master, silent=False))
    if first["status"] == "fail" and first["value"] != canon.NOT_MEASURED:
        return _undecodable_report(spec, master, first)
    if scratch is not None:
        scratch.mkdir(parents=True, exist_ok=True)
    with contextlib.nullcontext(scratch) if scratch is not None else tempfile.TemporaryDirectory() as folder:
        mix, inputs = load(spec, base, Path(folder))
        rows, raised = check_rows(mix, {*BLOCKERS, *WARNINGS} - {"B01"})
        rows.insert(0, first)
        if spec.get("delivery"):
            delivery = _resolve(base, spec["delivery"], "delivery")
            inputs["delivery"] = canon.sha256_file(delivery)
            rows += _delivery_rows(mix, delivery)
    return canon.make_report("mix", inputs=inputs, thresholds=mix.limits, checks=[*rows, b24(rows)],
                             warnings_raised=raised)


# -- command line ----------------------------------------------------------------------------------------------------

def main(argv: Sequence[str]) -> int:
    """``mix-gate <spec.json>`` writes ``out/report.json``; ``mix-gate --self-test`` writes ``out/self_test.json``.
    Returns 0 when the report is written (its verdict is inside) or the self-test passed, 1 when the spec is
    refused or the self-test failed, 2 for a wrong command line."""
    if list(argv[:1]) in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    out = Path("out")
    out.mkdir(exist_ok=True)
    if argv[0] == "--self-test":
        from .mix_self_test import self_test  # the synthetic film is only built for the self-test
        with tempfile.TemporaryDirectory() as scratch:
            result = self_test(scratch)
        (out / "self_test.json").write_text(json.dumps(result, indent=1))
        print(f"mix-gate self-test: {'ok' if result['ok'] else 'FAILED'} "
              f"({sum(c['ok'] for c in result['cases'])}/{len(result['cases'])} cases)")
        return 0 if result["ok"] else 1
    spec_path = Path(argv[0])
    try:
        report = measure(json.loads(spec_path.read_text()), spec_path.parent)
    except (OSError, ValueError, media.MediaError, score.ScoreError) as refused:
        print(f"mix-gate: {refused}", file=sys.stderr)
        return 1
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(f"mix-gate: {report['verdict']}; blockers failed: {', '.join(report['blockers_failed']) or 'none'}")
    return 0
