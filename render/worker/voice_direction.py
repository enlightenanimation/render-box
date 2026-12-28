#!/usr/bin/env python3
"""Directed dialogue: per-word direction, turn timing between speakers, one timbre per character, ADR, and the check
every rendered line gets (Render Box cinematics, build item 6).

**The direction** (``studio.direction.v1``) is the small text an LLM writes for a scene's lines::

    {"kind": "studio.direction.v1", "fps": 24,
     "lines": [{"id": "l001", "speaker": "mara", "voice": "serena", "text": "I told you. Never again.",
                "direction": "tired, bitter",
                "curve": [{"t": 0, "pace_wps": 2.6, "pitch_st": 0, "energy_db": 0},
                          {"t": 2, "pause_s": 0.5},
                          {"t": 3, "emphasis": 1, "pitch_st": -2}],
                "slot_s": 2.4}]}

``t`` is a word index (words are the text split at white space). ``pace_wps`` (words a second), ``pitch_st`` (semitones)
and ``energy_db`` (decibels) are curves: linear by word index between keys and held past the ends; a line with no key
for one keeps the model's own. ``emphasis`` (0 to 1) and ``pause_s`` (silence after the word) belong to their word only.
``voice`` is an ``audio.speak`` preset or ``design`` a voice in words. ``slot_s`` is the length the line must fill (its
clip's window on the timeline); the plan is scaled to it by at most ``SLOT_FIT``. The same lines may sit on the shared
timeline instead: a ``studio.timeline.v1`` whose ``voice`` lanes' clips carry ``"line": {text, voice or design,
direction, curve}`` (``perf.py`` keeps and ignores the extra key); the clip's id is the line's, its lane's character the
speaker and its window ``slot_s``.

**What the engine really controls** (``CONTROLS``). ``audio.direct`` performs a direction on Qwen3-TTS, the engine of
``audio.speak``. Qwen3-TTS takes text, a speaker and one instruction in words a call; it has no speed, pitch, SSML or
per-word markup. Kokoro is not in the image. So a pause is real (the line is generated phrase by phrase, split at its
pauses, and the silence is exact); pace is real by signal processing (each word time-stretched to its planned length);
pitch, energy and emphasis are approximated (a shift, a gain and a lengthening of the word after synthesis, with a word
of instruction to the model).

**The check** every render gets (``line_checks``): the take is transcribed back with whisper.cpp, the image's
transcriber; the word error rate against the text after normalising case and punctuation (``wer``), and each heard
word's onset against the plan (``onset_errors``), in frames at ``fps``. ``metrics.json`` (``studio.report.v1``, through
``render/run_record.py``) carries the checks and a computed score.

**Turn timing** (``place_turns``, ``turn_checks``): ordered takes become one scene track. Silero VAD (MIT, in the image's
ML interpreter) finds the speech in each take; each turn's speech starts ``gap_s`` after the previous turn's speech ends
(a negative gap overlaps) or at ``at_s``; ``interrupt`` cuts the previous take ``INTERRUPT_TAIL_S`` after the
interrupter's onset. The placed tracks are read back with the same VAD. VAP, a turn-taking predictor, is not in the
image: this measures activity, it predicts nothing.

**One timbre** (``consistency``): SpeechBrain's ECAPA-TDNN (Apache-2.0, 83 MB, in the image) embeds each take; each
take's cosine to its character's other takes (leave one out) says whether the character sounds the same.

**ADR** (``adr_plan``): a new take replaces one line inside a finished mix or a video's sound. Its speech is stretched to
the old line's length (``ADR_FIT``), aligned by the energy envelopes of the old and the new line, laid in the window, and
on a video read back with Face Landmarker (``media_match.face_readback``): the mouth's lag behind the new line is
corrected once and read again.

Standard library at the top; each verb imports NumPy (and its models) itself, so the contract tests load this file
anywhere. ``tool_run.py`` runs the CPU verbs; ``ml_media.py direct`` runs the performance on the ML interpreter.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
import unicodedata
import wave
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

try:
    from .. import run_record as rr
except ImportError:   # loaded by path (``-I``): the package's module beside the worker folder
    _spec = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = rr
    _spec.loader.exec_module(rr)

OUT = Path("out")
TOOL = "render-box voice_direction v1"
DIRECTION_KIND = "studio.direction.v1"
TIMELINE_KIND = "studio.timeline.v1"
TURNS_KIND = "studio.turns.v1"
#: The curve's keys: the three that interpolate, the two that belong to their word, and each one's bounds.
CURVES = ("pace_wps", "pitch_st", "energy_db")
POINTS = ("emphasis", "pause_s")
BOUNDS = {"pace_wps": (0.5, 8.0), "pitch_st": (-6.0, 6.0), "energy_db": (-12.0, 9.0), "emphasis": (0.0, 1.0),
          "pause_s": (0.0, 3.0)}
MAX_LINES, MAX_WORDS, MAX_TEXT, MAX_DIRECTION, MAX_KEYS = 12, 80, 600, 500, 80
VOICES = ("aiden", "dylan", "eric", "ono_anna", "ryan", "serena", "sohee", "uncle_fu", "vivian")
#: What emphasis 1 does to its word: louder, higher and longer.
EMPHASIS_DB, EMPHASIS_ST, EMPHASIS_LENGTH = 2.0, 1.0, 0.15
#: The most a word is stretched or squeezed, and the most a whole line is scaled to its slot.
STRETCH = (0.5, 2.0)
SLOT_FIT = (0.8, 1.25)
#: Sound kept before a phrase's first word and after its last, and the crossfade between words, in seconds.
LEAD_S, TAIL_S, JOIN_S = 0.02, 0.06, 0.008
#: The silence whisper.cpp hears after every sound it times (``transcribe``), so the last words are not timed at the
#: end of the file.
HEARD_PAD_S = 1.0
FPS = 24
#: The check's default limits: starting points to calibrate on live renders.
MAX_WER = 0.1
MAX_ONSET_FRAMES = 3
PACE_WITHIN = 0.15
SHIFT_WITHIN_ST, GAIN_WITHIN_DB = 1.0, 1.5
#: Turn timing: what an interruption leaves of the speaker it cuts, the gap error a placement may have, and the band a
#: scene's median gap sits in (people answer in about 0.2 s; Stivers et al., 2009).
INTERRUPT_TAIL_S, INTERRUPT_FADE_S = 0.15, 0.03
GAP_BAND = (-0.1, 0.5)
#: Timbre: SpeechBrain's own same-speaker figure, and the margin a consistent character keeps.
SAME_SPEAKER, CONSISTENT = 0.25, 0.5
#: ADR: the most a new take is stretched to the old line's length, the onset limit, the lip lag limit, the search.
ADR_FIT = (0.8, 1.25)
ADR_ONSET_FRAMES, ADR_LIP_FRAMES, ADR_MAX_SHIFT_S = 2, 1, 0.5
HOP_S = 0.01
RATE = 48000
LOCAL = ("-protocol_whitelist", "file,pipe")

CONTROLS = {
    "pause_s": "real: the line is generated phrase by phrase, split after each paused word, and the silence is exact",
    "pace_wps": "real by signal processing: Qwen3-TTS has no speed control, so each word is time-stretched to its "
                "planned length (librosa's phase vocoder); past about 0.7 to 1.4 times it is audible",
    "pitch_st": "approximated: the word is pitch-shifted after synthesis (librosa), formants with it, plus a higher or "
                "lower word in the phrase's instruction; past about 3 semitones it sounds processed",
    "energy_db": "approximated: gain on the word, plus a loud or soft word in the phrase's instruction; gain changes "
                 "level, not vocal effort",
    "emphasis": f"approximated: +{EMPHASIS_DB:g} dB, +{EMPHASIS_ST:g} semitone and {EMPHASIS_LENGTH:.0%} longer on the "
                "word, plus 'stressing' it in the phrase's instruction",
    "direction": "real: Qwen3-TTS's own instruction in words, sent with every phrase",
    "engine": "Qwen3-TTS 1.7B (Apache-2.0), audio.speak's engine; Kokoro is not in the image",
}


class DialogueFailure(Exception):
    """The plain reason a call cannot finish."""


class DialogueAbsent(DialogueFailure):
    """The image lacks a model or program the verb needs."""


def fail(reason: str) -> None:
    raise DialogueFailure(reason)


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


# -- the direction ---------------------------------------------------------------------------------------------------

def words_of(text: str) -> list[str]:
    return text.split()


def norm_word(word: str) -> str:
    """A word as the check compares it: case folded, punctuation and symbols dropped (``don't`` is ``dont``)."""
    return "".join(c for c in unicodedata.normalize("NFKC", word).casefold()
                   if not unicodedata.category(c).startswith(("P", "S")))


def norm_words(text_or_words: str | Sequence[str]) -> list[str]:
    words = words_of(text_or_words) if isinstance(text_or_words, str) else list(text_or_words)
    return [w for w in map(norm_word, words) if w]


def _line(raw: Any, where: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        fail(f"{where} is an object")
    text = raw.get("text")
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= MAX_TEXT:
        fail(f"{where} needs text of 1 to {MAX_TEXT} characters")
    words = words_of(text)
    if len(words) > MAX_WORDS:
        fail(f"{where} has {len(words)} words; a line holds at most {MAX_WORDS}")
    if "voice" in raw and raw["voice"] not in VOICES:
        fail(f"{where}'s voice is one of {', '.join(VOICES)}")
    if "voice" in raw and "design" in raw:
        fail(f"{where} names a preset voice or a designed one, not both")
    for key in ("direction", "design", "speaker", "id"):
        if key in raw and (not isinstance(raw[key], str) or len(raw[key]) > MAX_DIRECTION):
            fail(f"{where}'s {key} is text of at most {MAX_DIRECTION} characters")
    curve = raw.get("curve", [])
    if not isinstance(curve, list) or len(curve) > MAX_KEYS:
        fail(f"{where}'s curve is a list of at most {MAX_KEYS} keys")
    seen = set()
    for k, key in enumerate(curve):
        if not isinstance(key, dict) or set(key) - {"t", *CURVES, *POINTS, "tags"}:
            fail(f"{where}'s curve key {k} holds t and any of {', '.join((*CURVES, *POINTS))}")
        t = key.get("t")
        if not isinstance(t, int) or isinstance(t, bool) or not 0 <= t < len(words):
            fail(f"{where}'s curve key {k} has t, a word index from 0 to {len(words) - 1}")
        for name, (low, high) in BOUNDS.items():
            if name in key and (not _number(key[name]) or not low <= key[name] <= high):
                fail(f"{where}'s curve key {k}: {name} is a number from {low:g} to {high:g}")
        for name in (*CURVES, *POINTS):
            if name in key and (t, name) in seen:
                fail(f"{where}'s curve sets {name} at word {t} twice")
            if name in key:
                seen.add((t, name))
    slot = raw.get("slot_s")
    if slot is not None and (not _number(slot) or not 0.2 <= slot <= 120):
        fail(f"{where}'s slot_s is from 0.2 to 120 seconds")
    seed = raw.get("seed")
    if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool) or not 0 <= seed < 1 << 31):
        fail(f"{where}'s seed is a whole number from 0 to 2147483647")
    line = {"id": str(raw.get("id") or where), "speaker": raw.get("speaker"), "text": text, "words": words,
            "direction": (raw.get("direction") or "").strip(), "curve": curve, "slot_s": slot, "seed": seed}
    for key in ("voice", "design"):
        if key in raw:
            line[key] = raw[key]
    return line


def read_direction(doc: Any) -> tuple[list[dict[str, Any]], int]:
    """The lines of a direction (``studio.direction.v1``) or of a timeline's voice clips that carry ``line``
    (``studio.timeline.v1``), checked, with the document's frame rate."""
    if not isinstance(doc, dict):
        fail("the script is a JSON object")
    fps = doc.get("fps", FPS)
    if not isinstance(fps, int) or isinstance(fps, bool) or not 1 <= fps <= 240:
        fail("fps is a whole number from 1 to 240")
    lines: list[dict[str, Any]] = []
    if doc.get("kind") == TIMELINE_KIND:
        for lane in doc.get("lanes") or []:
            if not isinstance(lane, dict) or lane.get("kind") != "voice":
                continue
            for clip in lane.get("clips") or []:
                if isinstance(clip, dict) and isinstance(clip.get("line"), dict):
                    if not (isinstance(clip.get("start"), int) and isinstance(clip.get("end"), int)
                            and clip["end"] > clip["start"]):
                        fail(f"voice clip {clip.get('id')} needs whole-frame start and end")
                    raw = {"speaker": lane.get("character"), **clip["line"], "id": clip.get("id"),
                           "slot_s": round((clip["end"] - clip["start"]) / fps, 6)}
                    lines.append(_line(raw, f"clip {clip.get('id')}"))
    elif doc.get("kind", DIRECTION_KIND) == DIRECTION_KIND:
        if not isinstance(doc.get("lines"), list):
            fail(f'a direction is {{"kind": "{DIRECTION_KIND}", "lines": [...]}}')
        lines = [_line(raw, f"line {k + 1}") for k, raw in enumerate(doc["lines"])]
    else:
        fail(f"the script is a {DIRECTION_KIND} or a {TIMELINE_KIND} with lines on its voice clips")
    if not 1 <= len(lines) <= MAX_LINES:
        fail(f"a call performs 1 to {MAX_LINES} lines")
    ids = [line["id"] for line in lines]
    if len(set(ids)) != len(ids):
        fail("two lines share an id")
    return lines, fps


def word_plan(line: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Each word's direction: ``{i, word, pace_wps, pitch_st, energy_db, emphasis, pause_s}``; a curve with no key is
    None (the model's own), and the last word's pause is the line's end, so 0."""
    words = line["words"]
    rows = [{"i": i, "word": w, **{name: None for name in CURVES}, "emphasis": 0.0, "pause_s": 0.0}
            for i, w in enumerate(words)]
    for name in CURVES:
        keys = sorted((k["t"], float(k[name])) for k in line["curve"] if name in k)
        if not keys:
            continue
        for row in rows:
            i = row["i"]
            if i <= keys[0][0]:
                row[name] = keys[0][1]
            elif i >= keys[-1][0]:
                row[name] = keys[-1][1]
            else:
                (t0, v0), (t1, v1) = next((a, b) for a, b in zip(keys, keys[1:]) if a[0] <= i <= b[0])
                row[name] = round(v0 + (v1 - v0) * (i - t0) / (t1 - t0), 6)
    for key in line["curve"]:
        for name in POINTS:
            if name in key:
                rows[key["t"]][name] = float(key[name])
    rows[-1]["pause_s"] = 0.0
    return rows


def phrases(plan: Sequence[Mapping[str, Any]]) -> list[list[int]]:
    """Word indices of each phrase: a phrase ends after a word with a pause, and at the line's end."""
    out, current = [], []
    for row in plan:
        current.append(row["i"])
        if row["pause_s"] > 0:
            out.append(current)
            current = []
    if current:
        out.append(current)
    return out


def instruction(line: Mapping[str, Any], rows: Sequence[Mapping[str, Any]]) -> str:
    """The words a phrase sends the model with the line's direction: Qwen3-TTS's one control over manner. The numbers
    themselves are applied after synthesis; these words only lean the performance the same way."""
    said = [line.get("design", ""), line["direction"]]
    mean = lambda name: (sum(r[name] for r in rows if r[name] is not None) / max(1, sum(r[name] is not None for r in rows)))
    if any(r["energy_db"] is not None for r in rows):
        said.append("loud, projecting" if mean("energy_db") >= 3 else "quiet, soft" if mean("energy_db") <= -3 else "")
    if any(r["pitch_st"] is not None for r in rows):
        said.append("higher voice" if mean("pitch_st") >= 2 else "lower voice" if mean("pitch_st") <= -2 else "")
    if any(r["pace_wps"] is not None for r in rows):
        said.append("quickly" if mean("pace_wps") >= 3.3 else "slowly" if mean("pace_wps") <= 1.8 else "")
    stressed = [r["word"] for r in rows if r["emphasis"] >= 0.5]
    if stressed:
        said.append("stressing " + ", ".join(f'"{w}"' for w in stressed))
    return ", ".join(s for s in (x.strip() for x in said) if s)


def word_targets(plan: Sequence[Mapping[str, Any]], raw: Sequence[float]) -> list[float]:
    """Each word's planned length from its generated length ``raw`` (seconds): the phrase's own pace is scaled to the
    asked ``pace_wps`` word by word (so long words stay longer than short ones), then lengthened by emphasis. A word
    with no pace keeps its length. Clamped to ``STRETCH``."""
    words, spoken = len(raw), sum(raw)
    natural = words / spoken if spoken > 0 else None
    out = []
    for row, length in zip(plan, raw):
        target = length * (natural / row["pace_wps"]) if natural and row["pace_wps"] else length
        target *= 1 + EMPHASIS_LENGTH * row["emphasis"]
        out.append(min(max(target, length / STRETCH[1]), length / STRETCH[0]))
    return out


def slot_scale(lengths: float, slot_s: float | None) -> tuple[float, float | None]:
    """The factor a line's planned lengths take to fill ``slot_s`` (clamped to ``SLOT_FIT``), and the error left."""
    if not slot_s or lengths <= 0:
        return 1.0, None
    scale = min(max(slot_s / lengths, SLOT_FIT[0]), SLOT_FIT[1])
    return scale, round(lengths * scale - slot_s, 4)


def placed_onsets(targets: Sequence[float], pauses: Sequence[float], phrase_of: Sequence[int]) -> list[tuple[float, float]]:
    """Each word's planned (onset, end) in the line, in seconds: words follow one another, each phrase's first word
    after ``LEAD_S``, a phrase's last word followed by its tail and its pause."""
    out, at, last = [], 0.0, None
    for k, length in enumerate(targets):
        if phrase_of[k] != last:
            if last is not None:
                at += TAIL_S + pauses[k - 1]
            at += LEAD_S
            last = phrase_of[k]
        out.append((round(at, 4), round(at + length, 4)))
        at += length
    return out


# -- the check -------------------------------------------------------------------------------------------------------

def align(ref: Sequence[str], hyp: Sequence[str]) -> list[tuple[int | None, int | None]]:
    """The fewest-edit alignment of two word lists: pairs ``(ref index, hyp index)``, None for an insertion or a
    deletion; a pair of unequal words is a substitution."""
    n, m = len(ref), len(hyp)
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        cost[i][0] = i
    for j in range(m + 1):
        cost[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost[i][j] = min(cost[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]), cost[i - 1][j] + 1, cost[i][j - 1] + 1)
    pairs, i, j = [], n, m
    while i or j:
        if i and j and cost[i][j] == cost[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i and cost[i][j] == cost[i - 1][j] + 1:
            pairs.append((i - 1, None))
            i -= 1
        else:
            pairs.append((None, j - 1))
            j -= 1
    return pairs[::-1]


def wer(ref: Sequence[str], hyp: Sequence[str]) -> dict[str, Any]:
    """Word error rate, ``(substitutions + deletions + insertions) / reference words``, with each count."""
    pairs = align(ref, hyp)
    sub = sum(1 for a, b in pairs if a is not None and b is not None and ref[a] != hyp[b])
    dele = sum(1 for a, b in pairs if b is None)
    ins = sum(1 for a, b in pairs if a is None)
    return {"wer": round((sub + dele + ins) / max(1, len(ref)), 4), "substitutions": sub, "deletions": dele,
            "insertions": ins, "reference_words": len(ref), "heard_words": len(hyp)}


def heard_onsets(words: Sequence[str], heard: Sequence[Mapping[str, Any]]) -> list[float | None]:
    """Each script word's heard onset (seconds), from the transcript's timed words aligned to the script; a word the
    transcriber did not hear as itself is None. Punctuation-only script words count as no word."""
    ref_index = [i for i, w in enumerate(words) if norm_word(w)]
    ref = [norm_word(words[i]) for i in ref_index]
    timed = [(norm_word(str(h.get("word", ""))), h) for h in heard]
    timed = [(w, h) for w, h in timed if w]
    out: list[float | None] = [None] * len(words)
    for a, b in align(ref, [w for w, _ in timed]):
        if a is not None and b is not None and ref[a] == timed[b][0]:
            out[ref_index[a]] = float(timed[b][1].get("start", 0.0))
    return out


def onset_errors(planned: Sequence[float], heard: Sequence[float | None], fps: int) -> dict[str, Any]:
    """Each heard word's onset against its plan, in seconds and frames: the rows, the 90th percentile of the absolute
    error in frames, and how many words were heard."""
    rows = [{"i": i, "planned_s": round(p, 4), "heard_s": None if h is None else round(h, 4),
             "error_frames": None if h is None else round((h - p) * fps, 2)} for i, (p, h) in enumerate(zip(planned, heard))]
    errors = sorted(abs(r["error_frames"]) for r in rows if r["error_frames"] is not None)
    p90 = errors[min(len(errors) - 1, math.ceil(0.9 * len(errors)) - 1)] if errors else None
    return {"rows": rows, "p90_frames": p90, "heard": len(errors), "words": len(rows)}


def line_checks(text: str, heard_text_words: Sequence[Mapping[str, Any]], fps: int, *, planned: Sequence[float] | None,
                offset_s: float = 0.0, max_wer: float = MAX_WER, max_onset_frames: float = MAX_ONSET_FRAMES,
                slot: tuple[float, float] | None = None, tool: str = "whisper.cpp") -> tuple[list, dict, dict]:
    """The checks of one rendered line: ``wer`` (a blocker), ``onset`` (a blocker when a plan is given) and ``slot``
    (the line's length against its slot, a blocker when it has one). Returns ``(checks, quality, facts)``."""
    words = words_of(text)
    heard = [{**h, "start": float(h.get("start", 0)) - offset_s} for h in heard_text_words]
    counts = wer(norm_words(words), norm_words([str(h.get("word", "")) for h in heard]))
    checks = [rr.check("wer", "blocker", "pass" if counts["wer"] <= max_wer else "fail", counts["wer"], max_wer, tool=tool)]
    quality = {"wer": max(0.0, 1 - counts["wer"] / max_wer) if max_wer else float(counts["wer"] == 0)}
    facts: dict[str, Any] = {"wer": counts}
    if planned is None:
        checks.append(rr.check("onset", "blocker", "not_applicable", None, max_onset_frames, tool=tool,
                               reason="no plan: name audio.direct's out/plan.json to measure timing"))
    else:
        found = onset_errors(planned, heard_onsets(words, heard), fps)
        facts["onsets"] = found
        if found["p90_frames"] is None:
            checks.append(rr.not_measured("onset", "blocker", max_onset_frames, tool=tool,
                                          reason="no script word was heard as itself"))
        else:
            ok = found["p90_frames"] <= max_onset_frames
            where = [{"t0": r["planned_s"], "t1": r["heard_s"], "word": words[r["i"]]} for r in found["rows"]
                     if r["error_frames"] is not None and abs(r["error_frames"]) > max_onset_frames][:20]
            checks.append(rr.check("onset", "blocker", "pass" if ok else "fail", found["p90_frames"], max_onset_frames,
                                   tool=tool, where=where))
            quality["onset"] = max(0.0, 1 - found["p90_frames"] / max_onset_frames) if max_onset_frames else float(ok)
    if slot is not None:
        length, wanted = slot
        frames = round(abs(length - wanted) * fps, 2)
        checks.append(rr.check("slot", "blocker", "pass" if frames <= 1 else "fail", frames, 1, tool=TOOL))
    return checks, quality, facts


def write_metrics(op: str, *, inputs: Mapping[str, str], thresholds: Mapping[str, Any], checks: Sequence[Mapping],
                  quality: Mapping[str, float], extra: Mapping[str, Any] | None = None,
                  events: Sequence[Mapping[str, Any]] = ()) -> dict[str, Any]:
    """``out/metrics.json`` (and its copy and the call's events in the op's own folder, ``RENDER_OP_RUN``)."""
    doc = rr.metrics_doc(op, inputs=inputs, thresholds=thresholds, checks=checks, code_digest=code_digest(),
                         quality=quality, extra=extra)
    problems = rr.metrics_problems(doc)
    if problems:   # a report that breaks its own rules is a bug, never a report
        fail(f"the report breaks its rules: {problems[0]}")
    OUT.mkdir(exist_ok=True)
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
        rows = [*events, rr.event(0, "measure.scored", op, {"score": doc["score"], "verdict": doc["verdict"]})]
        (Path(folder) / "events.jsonl").write_text(rr.events_text(rows[: rr.EVENTS_MAX]))
    return doc


def code_digest() -> str:
    h = hashlib.sha256()
    for path in (Path(__file__), Path(rr.__file__)):
        h.update(path.read_bytes())
    return h.hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# -- whisper.cpp -----------------------------------------------------------------------------------------------------

def whisper_words(doc: Mapping[str, Any]) -> list[dict[str, Any]]:
    """whisper.cpp's full JSON (``-ojf``) to ``[{word, start, end}]``: text tokens timed in seconds, special tokens left
    out and sub-word pieces joined to the word they start (as ``tool_run.whisper_words`` reads ``audio.transcribe``)."""
    words: list[dict[str, Any]] = []
    for segment in doc.get("transcription") or []:
        for token in segment.get("tokens") or []:
            text = str(token.get("text", ""))
            if not text.strip() or text.startswith("[_"):
                continue
            offsets = token.get("offsets") or {}
            start, end = offsets.get("from", 0) / 1000, offsets.get("to", 0) / 1000
            if words and not text.startswith(" "):
                words[-1].update(word=words[-1]["word"] + text, end=end)
            else:
                words.append({"word": text.strip(), "start": start, "end": end})
    return words


def transcribe(tools: Mapping[str, str], path: str | Path, language: str = "auto", start_s: float = 0.0,
               length_s: float | None = None) -> list[dict[str, Any]]:
    """The timed words whisper.cpp hears in ``path`` (from ``start_s``, for ``length_s``), times from ``start_s``. The
    sound is heard with ``HEARD_PAD_S`` of silence after it: whisper.cpp times the words of a segment that ends at the
    end of its file toward that end (11 Dec 2026, film 3's L01: "last" and "one?" both heard at 1.99 s of a 2.0 s line,
    and on the raw phrase the words after "Did" squeezed late), and the padding moves no time it reports."""
    whisper, model = tools.get("whisper"), Path(str(tools.get("models"))) / "ggml-small.bin"
    if not whisper or not Path(whisper).is_file() or not model.is_file():
        raise DialogueAbsent("this image has no whisper.cpp with its ggml-small model")
    with tempfile.TemporaryDirectory() as scratch:
        wav, base = Path(scratch) / "heard.wav", Path(scratch) / "heard"
        ffmpeg(tools, *LOCAL, "-ss", f"{start_s:.4f}", *(["-t", f"{length_s:.4f}"] if length_s else []), "-i", path,
               "-vn", "-map", "0:a:0", "-ac", 1, "-ar", 16000, "-af", f"apad=pad_dur={HEARD_PAD_S}", "-c:a", "pcm_s16le",
               wav)
        done = subprocess.run([whisper, "-m", str(model), "-f", str(wav), "-l", language, "-t", str(os.cpu_count() or 4),
                               "-ojf", "-of", str(base), "-np"], capture_output=True, text=True)
        if done.returncode:
            fail(f"whisper.cpp could not hear it: {done.stderr.strip()[-200:]}")
        return whisper_words(json.loads(base.with_suffix(".json").read_text()))


def ffmpeg(tools: Mapping[str, str], *args: Any) -> None:
    done = subprocess.run([tools["ffmpeg"], "-nostdin", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if done.returncode:
        fail(f"FFmpeg could not read it: {done.stderr.strip()[-240:]}")


def read_mono(tools: Mapping[str, str], path: str | Path, rate: int = RATE) -> Any:
    """A file's first audio stream as mono float32 samples at ``rate``."""
    import numpy as np  # noqa: PLC0415

    done = subprocess.run([tools["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, "-i", str(path), "-map", "0:a:0", "-ac", "1",
                           "-ar", str(rate), "-f", "f32le", "-"], capture_output=True)
    if done.returncode or not done.stdout:
        fail(f"{path} has no readable sound")
    return np.frombuffer(done.stdout, np.float32).copy()


def write_wav(path: str | Path, samples: Any, rate: int = RATE) -> None:
    """Mono 24-bit PCM, clipped to full scale."""
    import numpy as np  # noqa: PLC0415

    ints = (np.clip(np.asarray(samples, np.float64), -1, 1 - 2 ** -23) * (1 << 23)).astype("<i4")
    packed = np.frombuffer(ints.tobytes(), np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(3)
        out.setframerate(rate)
        out.writeframes(packed)


# -- audio.line_check (tool_run.py line_check, the system Python: the standard library and whisper.cpp) --------------

def verb_line_check(spec: Mapping[str, Any]) -> None:
    p, tools = spec["params"], spec["tools"]
    lines, fps = read_direction(_json(p["script"]))
    fps = int(p.get("fps", fps))
    line = lines[0] if p.get("line") is None and len(lines) == 1 else next((l for l in lines if l["id"] == p.get("line")), None)
    if line is None:
        fail("params.line names one of the script's line ids (a script with one line needs none)")
    planned = slot = None
    if p.get("plan"):
        plan = _json(p["plan"])
        row = next((r for r in plan.get("lines") or [] if r.get("id") == line["id"]), None) if isinstance(plan, dict) else None
        if row is None or len(row.get("onsets_s") or []) != len(line["words"]):
            fail(f"params.plan is audio.direct's out/plan.json holding line {line['id']} word by word")
        planned = [float(x) for x in row["onsets_s"]]
        if line.get("slot_s"):
            slot = (float(row["length_s"]), float(line["slot_s"]))
    offset = float(p.get("offset_s", 0.0))
    heard = transcribe(tools, p["audio"], str(p.get("language", "auto")), offset, p.get("length_s"))
    limits = {"max_wer": float(p.get("max_wer", MAX_WER)), "max_onset_frames": float(p.get("max_onset_frames", MAX_ONSET_FRAMES)),
              "fps": fps}
    checks, quality, facts = line_checks(line["text"], heard, fps, planned=planned, max_wer=limits["max_wer"],
                                         max_onset_frames=limits["max_onset_frames"], slot=slot)
    inputs = {name: sha256_file(name) for name in (p["audio"], p["script"], p.get("plan")) if name}
    doc = write_metrics("audio.line_check", inputs=inputs, thresholds=limits, checks=checks, quality=quality,
                        extra={"line": line["id"], "heard": " ".join(h["word"] for h in heard)})
    (OUT / "check.json").write_text(json.dumps({"line": line["id"], "text": line["text"], "heard": heard, **facts,
                                                "score": doc["score"], "verdict": doc["verdict"]}, indent=1) + "\n")


def _json(path: str) -> Any:
    try:
        return json.loads(Path(path).read_text("utf-8"))
    except (OSError, ValueError) as error:
        fail(f"{path} is not JSON: {str(error)[:120]}")


# -- turn timing -----------------------------------------------------------------------------------------------------

def read_turns(doc: Any, names: set[str]) -> tuple[list[dict[str, Any]], int]:
    """``studio.turns.v1``: ``{fps, turns: [{take, speaker, gap_s or at_s, interrupt?}]}`` in order. ``gap_s`` is from
    the previous turn's speech end to this turn's speech start (negative overlaps); ``at_s`` places the speech start
    on the scene's clock; the first turn starts at ``at_s`` or 0."""
    if not isinstance(doc, dict) or doc.get("kind", TURNS_KIND) != TURNS_KIND or not isinstance(doc.get("turns"), list):
        fail(f'the turns are {{"kind": "{TURNS_KIND}", "turns": [...]}}')
    fps = doc.get("fps", FPS)
    if not isinstance(fps, int) or isinstance(fps, bool) or not 1 <= fps <= 240:
        fail("fps is a whole number from 1 to 240")
    turns = doc["turns"]
    if not 2 <= len(turns) <= 32:
        fail("a scene holds 2 to 32 turns")
    out = []
    for k, turn in enumerate(turns):
        if not isinstance(turn, dict) or set(turn) - {"take", "speaker", "gap_s", "at_s", "interrupt", "id"}:
            fail(f"turn {k + 1} holds take, speaker, gap_s or at_s, interrupt and id")
        if turn.get("take") not in names:
            fail(f"turn {k + 1}'s take is one of the call's inputs")
        if not isinstance(turn.get("speaker"), str) or not turn["speaker"]:
            fail(f"turn {k + 1} names its speaker")
        if "gap_s" in turn and "at_s" in turn:
            fail(f"turn {k + 1} has gap_s or at_s, not both")
        if "gap_s" in turn and (not _number(turn["gap_s"]) or not -10 <= turn["gap_s"] <= 30):
            fail(f"turn {k + 1}'s gap_s is from -10 to 30 seconds")
        if "at_s" in turn and (not _number(turn["at_s"]) or not 0 <= turn["at_s"] <= 600):
            fail(f"turn {k + 1}'s at_s is from 0 to 600 seconds")
        if turn.get("interrupt") and k == 0:
            fail("the first turn interrupts nobody")
        out.append({"id": str(turn.get("id") or f"t{k + 1:02d}"), "take": turn["take"], "speaker": turn["speaker"],
                    "gap_s": turn.get("gap_s"), "at_s": turn.get("at_s"), "interrupt": bool(turn.get("interrupt"))})
    return out, fps


def place_turns(turns: Sequence[Mapping[str, Any]], spans: Sequence[tuple[float, float]],
                lengths: Sequence[float]) -> list[dict[str, Any]]:
    """Where each take goes on the scene's clock. ``spans`` is each take's speech (on, off) in its own file, ``lengths``
    its file length. Returns per turn ``{start_s, speech_on_s, speech_off_s, cut_s}``: the file's start, its speech on
    the scene's clock, and where an interruption cuts it (None if not cut)."""
    rows: list[dict[str, Any]] = []
    for k, (turn, (on, off), length) in enumerate(zip(turns, spans, lengths)):
        if turn.get("at_s") is not None or k == 0:
            speech_on = float(turn.get("at_s") or 0.0)
        else:
            speech_on = rows[-1]["speech_off_s"] + float(turn.get("gap_s") or 0.0)
        start = speech_on - on
        if start < 0:
            fail(f"turn {turn['id']} would start {-start:.3f} s before the scene: give the first turn a later at_s")
        rows.append({"id": turn["id"], "speaker": turn["speaker"], "start_s": round(start, 4),
                     "speech_on_s": round(speech_on, 4), "speech_off_s": round(start + off, 4),
                     "end_s": round(start + length, 4), "cut_s": None})
        if turn.get("interrupt"):
            cut = speech_on + INTERRUPT_TAIL_S
            if cut < rows[-2]["speech_off_s"]:
                rows[-2]["cut_s"] = round(cut, 4)
                rows[-2]["speech_off_s"] = round(cut, 4)
    return rows


def turn_checks(turns: Sequence[Mapping[str, Any]], placed: Sequence[Mapping[str, Any]],
                heard: Sequence[tuple[float, float] | None], fps: int) -> tuple[list, dict, dict]:
    """The checks of a placed scene against its plan, from each placed track read back: every turn's speech start
    (``gaps``, within a frame), each interruption cutting the speaker it interrupts (``interrupts``), and the scene's
    median gap inside ``GAP_BAND`` (``gap_band``, a warning). ``heard`` is each track's speech (on, off) on the scene's
    clock, None where nothing was heard."""
    rows, misses = [], []
    for k, (turn, plan, got) in enumerate(zip(turns, placed, heard)):
        error = None if got is None else round((got[0] - plan["speech_on_s"]) * fps, 2)
        gap = None if k == 0 or got is None or heard[k - 1] is None else round(got[0] - heard[k - 1][1], 4)
        rows.append({"id": plan["id"], "speaker": plan["speaker"], "planned_on_s": plan["speech_on_s"],
                     "heard_on_s": None if got is None else round(got[0], 4),
                     "heard_off_s": None if got is None else round(got[1], 4), "on_error_frames": error,
                     "gap_s": gap, "planned_gap_s": turn.get("gap_s")})
        if error is None or abs(error) > 1:
            misses.append({"t0": plan["speech_on_s"], "t1": plan["speech_on_s"], "turn": plan["id"], "error_frames": error})
    worst = max((abs(r["on_error_frames"]) for r in rows if r["on_error_frames"] is not None), default=None)
    checks = [rr.check("gaps", "blocker", "pass" if not misses else "fail", worst, 1, tool="silero-vad", where=misses[:20])]
    quality = {"gaps": 1 - len(misses) / len(rows)}
    cuts = [(k, p) for k, p in enumerate(placed) if p["cut_s"] is not None]
    if cuts:
        late = []
        for k, p in cuts:
            off = heard[k][1] if heard[k] is not None else None
            if off is None or (off - p["cut_s"] - INTERRUPT_FADE_S) * fps > 1:
                late.append({"t0": p["cut_s"], "t1": off if off is not None else p["cut_s"], "turn": p["id"]})
        checks.append(rr.check("interrupts", "blocker", "pass" if not late else "fail", len(late), 0, tool="silero-vad",
                               where=late))
    else:
        checks.append(rr.check("interrupts", "blocker", "not_applicable", None, 0, tool="silero-vad",
                               reason="no turn interrupts another"))
    gaps = sorted(r["gap_s"] for r in rows if r["gap_s"] is not None)
    median = gaps[len(gaps) // 2] if gaps else None
    if median is None:
        checks.append(rr.not_measured("gap_band", "warning", list(GAP_BAND), tool="silero-vad", reason="no gap was heard"))
    else:
        inside = GAP_BAND[0] <= median <= GAP_BAND[1]
        checks.append(rr.check("gap_band", "warning", "pass" if inside else "fail", median, list(GAP_BAND), tool="silero-vad"))
    return checks, quality, {"turns": rows, "median_gap_s": median}


def speech_span(segments: Sequence[Mapping[str, float]]) -> tuple[float, float] | None:
    """The first speech start and the last speech end of VAD segments ``[{start, end}]`` in seconds."""
    return (segments[0]["start"], segments[-1]["end"]) if segments else None


def read_back(hear: Callable[[Any], list[dict[str, float]]], tracks: Sequence[Any],
              placed: Sequence[Mapping[str, Any]]) -> list[tuple[float, float] | None]:
    """Each placed track's speech (on, off) on the scene's clock, heard from where its take was placed. The VAD
    reports edges on a window grid anchored to the start of what it hears, and its threshold depends on the silence
    before the speech, so hearing the whole track moved each edge by up to two windows (+-1.6 frames on the first
    cinematic short, over the one-frame gate) when nothing was misplaced. Heard from its placed start, a track is read
    on the same grid as its take, and a placement, a cut or a level change still shows."""
    heard = []
    for track, row in zip(tracks, placed):
        at = int(round(row["start_s"] * RATE))
        span = speech_span(hear(track[at:]))
        heard.append(None if span is None else (round(at / RATE + span[0], 4), round(at / RATE + span[1], 4)))
    return heard


def silero(tools: Mapping[str, str]) -> Callable[[Any], list[dict[str, float]]]:
    """Silero VAD on 16 kHz mono samples: ``[{start, end}]`` in seconds, with no padding, so a speech edge is where
    the model heard it (to its 32 ms window)."""
    try:
        import torch  # noqa: PLC0415
        from silero_vad import get_speech_timestamps, load_silero_vad  # noqa: PLC0415
    except ImportError as error:
        raise DialogueAbsent(f"this interpreter has no Silero VAD ({error.name})") from None
    torch.set_num_threads(min(8, os.cpu_count() or 4))
    model = load_silero_vad(onnx=False)

    def hear(samples: Any) -> list[dict[str, float]]:
        found = get_speech_timestamps(torch.from_numpy(samples), model, sampling_rate=16000, return_seconds=True,
                                      min_silence_duration_ms=120, speech_pad_ms=0)
        return [{"start": float(s["start"]), "end": float(s["end"])} for s in found]
    return hear


def verb_dialogue_time(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415

    p, tools = spec["params"], spec["tools"]
    turns, fps = read_turns(_json(p["turns"]), set(spec["inputs"]))
    hear = silero(tools)
    takes = {name: read_mono(tools, name) for name in dict.fromkeys(t["take"] for t in turns)}
    at16 = lambda samples: samples[:: RATE // 16000].astype(np.float32)   # 48 kHz to 16 kHz: VAD timing only
    spans = []
    for turn in turns:
        span = speech_span(hear(at16(takes[turn["take"]])))
        if span is None:
            fail(f"turn {turn['id']}'s take holds no speech Silero VAD hears")
        spans.append(span)
    placed = place_turns(turns, spans, [len(takes[t["take"]]) / RATE for t in turns])
    total = max(r["end_s"] for r in placed) + 0.25
    tracks = []
    for turn, row in zip(turns, placed):
        track = np.zeros(int(total * RATE) + 1, np.float32)
        take = takes[turn["take"]].copy()
        if row["cut_s"] is not None:
            keep = int((row["cut_s"] - row["start_s"]) * RATE)
            fade = int(INTERRUPT_FADE_S * RATE)
            take = take[: keep + fade]
            take[keep: keep + fade] *= np.linspace(1, 0, len(take[keep: keep + fade]), dtype=np.float32)
        at = int(round(row["start_s"] * RATE))
        track[at: at + len(take)] = take
        tracks.append(track)
    scene = np.sum(tracks, axis=0)
    peak = float(np.max(np.abs(scene))) if scene.size else 0.0
    if peak > 0.99:
        scene *= 0.99 / peak
    write_wav(OUT / "scene.wav", scene)
    heard = read_back(lambda samples: hear(at16(samples)), tracks, placed)
    checks, quality, facts = turn_checks(turns, placed, heard, fps)
    timing = {"kind": "studio.timing.v1", "fps": fps, "length_s": round(len(scene) / RATE, 4),
              "turns": [{**row, "start_frame": round(row["start_s"] * fps), "speech_on_frame": round(row["speech_on_s"] * fps),
                         "speech_off_frame": round(row["speech_off_s"] * fps)} for row in placed],
              "overlaps": [{"a": a["id"], "b": b["id"], "s": round(a["speech_off_s"] - b["speech_on_s"], 4)}
                           for a, b in zip(placed, placed[1:]) if a["speech_off_s"] > b["speech_on_s"]]}
    (OUT / "timing.json").write_text(json.dumps(timing, indent=1) + "\n")
    inputs = {name: sha256_file(name) for name in (p["turns"], *takes)}
    write_metrics("audio.dialogue_time", inputs=inputs, thresholds={"on_error_frames": 1, "gap_band_s": list(GAP_BAND),
                                                                     "interrupt_tail_s": INTERRUPT_TAIL_S, "fps": fps},
                  checks=checks, quality=quality, extra={"turns": facts["turns"], "median_gap_s": facts["median_gap_s"],
                                                         "note": "Silero VAD reads speech activity; it predicts no turn"})


# -- one timbre ------------------------------------------------------------------------------------------------------

def consistency(vectors: Sequence[Sequence[float]], speakers: Sequence[str]) -> dict[str, Any]:
    """Each take's cosine to the mean of its character's other takes (leave one out), each character's worst, and the
    cosine between characters' means. ``vectors`` are unit speaker embeddings."""
    import numpy as np  # noqa: PLC0415

    v = np.asarray(vectors, np.float64)
    v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-12
    rows, characters = [], {}
    for name in dict.fromkeys(speakers):
        members = [k for k, s in enumerate(speakers) if s == name]
        mean = v[members].mean(axis=0)
        characters[name] = {"takes": len(members), "mean": mean / (np.linalg.norm(mean) + 1e-12)}
        for k in members:
            others = [j for j in members if j != k]
            if not others:
                rows.append({"take": k, "speaker": name, "cosine": None})
                continue
            centre = v[others].mean(axis=0)
            rows.append({"take": k, "speaker": name,
                         "cosine": round(float(v[k] @ (centre / (np.linalg.norm(centre) + 1e-12))), 4)})
    names = list(characters)
    between = [{"a": a, "b": b, "cosine": round(float(characters[a]["mean"] @ characters[b]["mean"]), 4)}
               for i, a in enumerate(names) for b in names[i + 1:]]
    worst = {n: min((r["cosine"] for r in rows if r["speaker"] == n and r["cosine"] is not None), default=None) for n in names}
    return {"takes": rows, "worst": worst, "between": between, "counts": {n: c["takes"] for n, c in characters.items()}}


def consistency_checks(found: Mapping[str, Any], same: float = SAME_SPEAKER, consistent: float = CONSISTENT) -> tuple[list, dict]:
    measured = [r for r in found["takes"] if r["cosine"] is not None]
    if not measured:
        return [rr.not_measured("same_character", "blocker", same, tool="speechbrain-ecapa",
                                reason="no character has two takes to compare")], {}
    low = [r for r in measured if r["cosine"] < same]
    worst = min(r["cosine"] for r in measured)
    checks = [rr.check("same_character", "blocker", "pass" if not low else "fail", worst, same, tool="speechbrain-ecapa",
                       where=[{"t0": 0, "t1": 0, "take": r["take"], "speaker": r["speaker"]} for r in low]),
              rr.check("consistent", "warning", "pass" if worst >= consistent else "fail", worst, consistent,
                       tool="speechbrain-ecapa")]
    close = [b for b in found["between"] if b["cosine"] >= consistent]
    checks.append(rr.check("distinct_characters", "warning", "pass" if not close else "fail",
                           max((b["cosine"] for b in found["between"]), default=None), consistent, tool="speechbrain-ecapa",
                           where=[{"t0": 0, "t1": 0, **b} for b in close]) if found["between"] else
                  rr.check("distinct_characters", "warning", "not_applicable", None, consistent, tool="speechbrain-ecapa",
                           reason="one character"))
    quality = {"same_character": min(1.0, max(0.0, (worst - same) / (1 - same)))}
    return checks, quality


def verb_voice_consistency(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415

    p, tools = spec["params"], spec["tools"]
    takes, speakers = list(p["takes"]), list(p["speakers"])
    source = Path(str(tools["models"])) / "spkrec-ecapa-voxceleb"
    if not source.exists():
        raise DialogueAbsent("this image does not carry the model spkrec-ecapa-voxceleb")
    import torch  # noqa: PLC0415
    from speechbrain.inference.speaker import EncoderClassifier  # noqa: PLC0415

    with tempfile.TemporaryDirectory() as scratch:
        ear = EncoderClassifier.from_hparams(source=str(source), savedir=str(Path(scratch) / "ear"),
                                             run_opts={"device": "cpu"}, overrides={"pretrained_path": str(source)})
        vectors = []
        for name in takes:
            samples = read_mono(tools, name, 16000)[: 600 * 16000]
            if len(samples) < 16000:
                fail(f"{name} is under a second")
            with torch.inference_mode():
                vectors.append(ear.encode_batch(torch.from_numpy(samples)[None]).reshape(-1).numpy().astype(np.float64))
    found = consistency(vectors, speakers)
    for row in found["takes"]:
        row["file"] = takes[row["take"]]
    checks, quality = consistency_checks(found, float(p.get("min_cosine", SAME_SPEAKER)))
    write_metrics("audio.voice_consistency", inputs={n: sha256_file(n) for n in takes},
                  thresholds={"same_speaker": float(p.get("min_cosine", SAME_SPEAKER)), "consistent": CONSISTENT},
                  checks=checks, quality=quality, extra={"takes": found["takes"], "worst": found["worst"],
                                                         "between": found["between"],
                                                         "note": "a measure with the model's own figure, never proof of who speaks"})


# -- ADR -------------------------------------------------------------------------------------------------------------

def envelope(samples: Any, rate: int = RATE) -> Any:
    """Loudness in dB every ``HOP_S`` (RMS over twice the hop)."""
    import numpy as np  # noqa: PLC0415

    hop = int(HOP_S * rate)
    count = max(1, len(samples) // hop)
    padded = np.concatenate([samples, np.zeros(2 * hop, np.float32)])
    rms = np.array([np.sqrt(np.mean(np.square(padded[i * hop: i * hop + 2 * hop]))) for i in range(count)])
    return 20 * np.log10(rms + 1e-6)


def env_span(env: Any, below_peak_db: float = 30.0) -> tuple[float, float] | None:
    """The first and last hop within ``below_peak_db`` of the loudest, in seconds: where the speech is."""
    import numpy as np  # noqa: PLC0415

    if not len(env):
        return None
    loud = np.nonzero(env >= float(np.max(env)) - below_peak_db)[0]
    if float(np.max(env)) < -60 or not len(loud):
        return None
    return round(float(loud[0]) * HOP_S, 4), round(float(loud[-1] + 1) * HOP_S, 4)


#: A phrase's words are where its loudness comes within ``SPEECH_DB`` of its loudest hop; each end is carried outward
#: over the touching hops still within ``env_span``'s 30 dB, at most ``EDGE_S`` (a soft first or last consonant).
SPEECH_DB, EDGE_S = 20.0, 0.12


def voiced_span(env: Any, near_db: float = SPEECH_DB, below_peak_db: float = 30.0, edge_s: float = EDGE_S) -> tuple[float, float] | None:
    """Where a phrase's words are, in seconds: from the first to the last hop within ``near_db`` of the loudest, each
    end carried outward over the hops that touch it and stay within ``below_peak_db``, for at most ``edge_s``. A breath
    before the first word stays out of it: on film 3's L01 (11 Dec 2026) Qwen3-TTS gave half a second of unvoiced
    breath 25 dB under the voice, then silence, then the words; ``env_span`` took the breath for speech, whisper.cpp
    timed "Did we miss" inside it, and the breath was cut as the first word, so "Did" sounded 0.86 s after its plan."""
    import numpy as np  # noqa: PLC0415

    if not len(env) or float(np.max(env)) < -60:
        return None
    top = float(np.max(env))
    loud = np.nonzero(env >= top - near_db)[0]
    first, last, edge, floor = int(loud[0]), int(loud[-1]), int(round(edge_s / HOP_S)), top - below_peak_db
    lo, hi = first, last
    while lo > 0 and first - lo < edge and env[lo - 1] >= floor:
        lo -= 1
    while hi < len(env) - 1 and hi - last < edge and env[hi + 1] >= floor:
        hi += 1
    return round(lo * HOP_S, 4), round((hi + 1) * HOP_S, 4)


def heard_speech(tools: Mapping[str, str], path: str | Path, span: tuple[float, float]) -> list[dict[str, Any]]:
    """whisper.cpp's timed words over only the speech ``span`` of ``path``, timed in the file. What comes before the
    words is not heard: whisper.cpp times its first word from the start of what it hears, and on film 3's L01 it laid
    "Did we miss" over the breath and the silence before them (0.0, 0.26 and 0.42 s, where the voice starts at 0.88)."""
    return [{**w, "start": round(w["start"] + span[0], 4), "end": round(w["end"] + span[0], 4)}
            for w in transcribe(tools, path, "auto", span[0], span[1] - span[0])]


def best_shift(guide: Any, line: Any, most: int) -> tuple[int, float | None]:
    """The hop shift (``-most`` to ``most``) at which ``line``'s envelope best matches ``guide``'s, and the correlation:
    positive moves the line later."""
    import numpy as np  # noqa: PLC0415

    a, b = np.asarray(guide, np.float64), np.asarray(line, np.float64)
    best = (0, None)
    for k in range(-most, most + 1):
        x, y = (a[k:], b[: len(a) - k]) if k >= 0 else (a[: len(a) + k], b[-k:])
        n = min(len(x), len(y))
        if n < 10 or np.std(x[:n]) < 1e-6 or np.std(y[:n]) < 1e-6:
            continue
        r = float(np.corrcoef(x[:n], y[:n])[0, 1])
        if best[1] is None or r > best[1]:
            best = (k, r)
    return best[0], None if best[1] is None else round(best[1], 4)


def adr_fit(old: tuple[float, float], new: tuple[float, float]) -> tuple[float, bool]:
    """The tempo the new take's speech takes to last as long as the old line's (``atempo``: above 1 is faster), clamped
    to ``ADR_FIT``, and whether it was clamped."""
    want = (new[1] - new[0]) / max(1e-3, old[1] - old[0])
    tempo = min(max(want, ADR_FIT[0]), ADR_FIT[1])
    return round(tempo, 4), tempo != want


def adr_checks(old: tuple[float, float], placed: tuple[float, float] | None, fps: int, lips: Mapping[str, Any] | None,
               clamped: bool) -> tuple[list, dict]:
    """The checks of a replaced line: its speech onset against the old line's (``onset``, within ``ADR_ONSET_FRAMES``),
    its length (``length``, a warning) and, on a video with a face, the mouth's lag behind it (``lips``)."""
    if placed is None:
        return [rr.not_measured("onset", "blocker", ADR_ONSET_FRAMES, tool=TOOL, reason="no speech in the new window")], {}
    onset = round(abs(placed[0] - old[0]) * fps, 2)
    length = round(abs((placed[1] - placed[0]) - (old[1] - old[0])) * fps, 2)
    checks = [rr.check("onset", "blocker", "pass" if onset <= ADR_ONSET_FRAMES else "fail", onset, ADR_ONSET_FRAMES, tool=TOOL),
              rr.check("length", "warning", "pass" if length <= 1 and not clamped else "fail", length, 1, tool=TOOL,
                       reason="the stretch was clamped" if clamped else None)]
    quality = {"onset": max(0.0, 1 - onset / ADR_ONSET_FRAMES)}
    if lips is None:
        checks.append(rr.check("lips", "blocker", "not_applicable", None, ADR_LIP_FRAMES, tool="face-landmarker",
                               reason="the mix has no picture"))
    elif lips.get("in_time") is False and lips.get("lag_frames") is None:      # read, and no shift of the line fits
        checks.append(rr.check("lips", "blocker", "fail", None, ADR_LIP_FRAMES, tool="face-landmarker", reason=lips.get("why")))
    elif lips.get("lag_frames") is None:
        checks.append(rr.check("lips", "blocker", "not_applicable", None, ADR_LIP_FRAMES, tool="face-landmarker",
                               reason=lips.get("no_face") or "the mouth's opening gave no lag to measure"))
    else:
        lag = abs(int(lips["lag_frames"]))
        checks.append(rr.check("lips", "blocker", "pass" if lag <= ADR_LIP_FRAMES else "fail", lag, ADR_LIP_FRAMES,
                               tool="face-landmarker"))
        quality["lips"] = 1.0 if lag == 0 else 0.5 if lag <= ADR_LIP_FRAMES else 0.0
    return checks, quality


def _has_video(tools: Mapping[str, str], path: str) -> bool:
    done = subprocess.run([tools["ffprobe"], "-v", "error", *LOCAL, "-select_streams", "v:0", "-show_entries",
                           "stream=codec_type", "-of", "json", path], capture_output=True, text=True)
    return bool(json.loads(done.stdout or "{}").get("streams"))


def _media_match() -> Any:
    spec = importlib.util.spec_from_file_location("media_match", Path(__file__).with_name("media_match.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def readback_lag(tools: Mapping[str, str], video: str, audio: Path, max_frames: int) -> dict[str, Any]:
    """``face.readback``'s lip lag of ``video`` against ``audio``, run in a scratch folder of its own."""
    mm = _media_match()
    here, sound = Path.cwd(), audio.resolve()  # both before the chdir: ``audio`` is relative (out/mix.wav)
    with tempfile.TemporaryDirectory() as scratch:
        os.chdir(scratch)
        try:
            mm.run("face_readback", {"params": {"video": str(here / video), "audio": str(sound),
                                                "max_frames": max_frames},
                                     "ffmpeg": tools["ffmpeg"], "ffprobe": tools["ffprobe"], "models": tools["models"]})
            report = json.loads((Path(scratch) / "out" / "report.json").read_text())
        except mm.MatchAbsent as absent:
            raise DialogueAbsent(str(absent)) from None
        except mm.MatchFailure as failure:
            fail(f"the read-back stopped: {failure}")
        finally:
            os.chdir(here)
    return {**report["lip_sync"], **({"no_face": report["no_face"]} if "no_face" in report else {}),
            "fps": report.get("fps"), "frames_with_face": report.get("frames_with_face")}


def verb_adr(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415

    p, tools = spec["params"], spec["tools"]
    start, end = float(p["start_s"]), float(p["end_s"])
    if end <= start:
        fail("params.end_s is after params.start_s")
    fps = int(p.get("fps", FPS))
    mix = read_mono(tools, p["mix"])
    if end * RATE > len(mix) + RATE * 0.05:
        fail(f"the window ends at {end} s, past the mix's {len(mix) / RATE:.3f} s")
    a, b = int(start * RATE), min(len(mix), int(end * RATE))
    guide = read_mono(tools, p["guide"]) if p.get("guide") else mix[a:b]
    old = env_span(envelope(guide))
    if old is None:
        fail("the old line's window holds no sound to match: check start_s and end_s, or name the old line as guide")
    take = read_mono(tools, p["line"])
    new = env_span(envelope(take))
    if new is None:
        fail("the new take is silent")
    tempo, clamped = adr_fit(old, new)
    with tempfile.TemporaryDirectory() as scratch:
        raw, fitted = Path(scratch) / "take.wav", Path(scratch) / "fitted.wav"
        write_wav(raw, take[max(0, int((new[0] - LEAD_S) * RATE)): int((new[1] + TAIL_S) * RATE)])
        ffmpeg(tools, *LOCAL, "-i", raw, "-af", f"atempo={tempo}", "-ac", 1, "-ar", RATE, "-c:a", "pcm_f32le", fitted)
        line = read_mono(tools, fitted)
    # The fitted take starts LEAD_S/tempo before its speech: put its speech on the old line's onset, then let the two
    # envelopes move it by at most ADR_MAX_SHIFT_S.
    at = old[0] - LEAD_S / tempo
    shift, r = best_shift(envelope(guide), envelope(lay_only(line, at, b - a)), int(ADR_MAX_SHIFT_S / HOP_S))
    at += shift * HOP_S
    has_video = _has_video(tools, p["mix"])
    bed = read_mono(tools, p["bed"])[a:b] if p.get("bed") else np.zeros(0, np.float32)
    fade = min(int(0.02 * RATE), (b - a) // 2)
    weight = np.ones(b - a, np.float32)       # how much of the window is the replacement (bed and new line)
    weight[:fade], weight[len(weight) - fade:] = np.linspace(0, 1, fade), np.linspace(1, 0, fade)
    region = np.pad(bed, (0, max(0, b - a - len(bed))))[: b - a]

    def lay(at_s: float) -> Any:
        out = mix.copy()
        out[a:b] = mix[a:b] * (1 - weight) + region * weight
        out[a:b] += lay_only(line, at_s, b - a)
        return out

    lips = before = None
    write_wav(OUT / "mix.wav", lay(at))
    if has_video:
        before = lips = readback_lag(tools, p["mix"], OUT / "mix.wav", int(p.get("max_frames", 600)))
        if before.get("lag_frames"):
            # A positive lag: the mouth opens after the sound, so the line moves later by the lag, and is read again.
            at += int(before["lag_frames"]) / float(before.get("fps") or fps)
            (OUT / "mix.wav").unlink()
            write_wav(OUT / "mix.wav", lay(at))
            lips = readback_lag(tools, p["mix"], OUT / "mix.wav", int(p.get("max_frames", 600)))
        ext = "mp4" if (spec.get("codec") or "h264") == "h264" else "mkv"
        ffmpeg(tools, *LOCAL, "-i", p["mix"], "-i", OUT / "mix.wav", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
               "-c:a", "aac" if ext == "mp4" else "flac", "-shortest", OUT / f"adr.{ext}")
    placed = env_span(envelope(lay_only(line, at, b - a)))
    checks, quality = adr_checks(old, placed, fps, lips, clamped)
    facts = {"old_speech_s": [round(start + old[0], 4), round(start + old[1], 4)],
             "new_speech_s": None if placed is None else [round(start + placed[0], 4), round(start + placed[1], 4)],
             "tempo": tempo, "clamped": clamped, "envelope_shift_s": round(shift * HOP_S, 3), "envelope_r": r,
             "lips_before": before, "lips_after": lips}
    (OUT / "report.json").write_text(json.dumps({"op": "audio.adr", **facts}, indent=1, sort_keys=True) + "\n")
    inputs = {name: sha256_file(name) for name in (p["mix"], p["line"], p.get("guide"), p.get("bed")) if name}
    write_metrics("audio.adr", inputs=inputs, thresholds={"onset_frames": ADR_ONSET_FRAMES, "lip_frames": ADR_LIP_FRAMES,
                                                          "fit": list(ADR_FIT), "fps": fps},
                  checks=checks, quality=quality, extra=facts)


def lay_only(line: Any, at_s: float, size: int) -> Any:
    """The new line alone in a window of ``size`` samples, at ``at_s``: its speech measured without the bed under it."""
    import numpy as np  # noqa: PLC0415

    out = np.zeros(size, np.float32)
    k = int(round(at_s * RATE))
    lo, hi = max(k, 0), min(size, k + len(line))
    if hi > lo:
        out[lo:hi] = line[lo - k: hi - k]
    return out


# -- the performance (ml_media.py direct, on the ML interpreter) -----------------------------------------------------

def shape_word(segment: Any, rate: int, length: int, pitch_st: float, gain_db: float) -> Any:
    """One word's samples stretched to ``length`` samples, shifted by ``pitch_st`` and lifted by ``gain_db`` (librosa's
    phase vocoder and resampling pitch shift, the ML interpreter's)."""
    import librosa  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    y = np.asarray(segment, np.float32)
    n_fft = 512 if len(y) >= 512 else 256
    if len(y) >= n_fft and abs(len(y) / max(1, length) - 1) > 0.01:
        y = librosa.effects.time_stretch(y, rate=len(y) / length, n_fft=n_fft)
    if abs(pitch_st) > 0.05 and len(y) >= n_fft:
        y = librosa.effects.pitch_shift(y, sr=rate, n_steps=pitch_st, n_fft=n_fft)
    y = (y * 10 ** (gain_db / 20)).astype(np.float32)
    return np.pad(y, (0, max(0, length - len(y))))[:length]


#: The shortest time a letter of a word is given when its start comes from whisper.cpp (seconds).
MIN_LETTER_S = 0.04


def heard_in_raw(heard: Sequence[float | None], starts: Sequence[float], ends: Sequence[float],
                 onsets: Sequence[float], planned_ends: Sequence[float]) -> list[float | None]:
    """Each heard onset of a performed phrase (seconds in the line) carried back into the phrase's raw take: a word
    placed at ``[onsets[k], planned_ends[k])`` was cut from ``[starts[k], ends[k])`` of the take and stretched evenly,
    so a sound heard at ``h`` inside it is at the same fraction of that raw piece. A word heard inside another word's
    place was cut into that word (11 Dec 2026, film 3's L01: "we" heard at 0.82 s inside "Did"'s 0.02 to 1.04 s); one
    heard outside every place, or not heard, is None."""
    out: list[float | None] = []
    for h in heard:
        raw = None
        if h is not None and onsets and h < onsets[0]:   # heard in the lead before the first word: its start
            raw = round(float(starts[0]), 4)
        elif h is not None:
            for t0, t1, a, b in zip(onsets, planned_ends, starts, ends):
                if t0 <= h < t1 and t1 > t0:
                    raw = round(a + (h - t0) / (t1 - t0) * (b - a), 4)
                    break
        out.append(raw)
    return out


def word_bounds(heard: Sequence[Mapping[str, Any]], words: Sequence[str], span: tuple[float, float]) -> tuple[list[float], str]:
    """Each word's start in a generated phrase (seconds): whisper.cpp's timed words aligned to the script where it heard
    the word as itself (inside the speech ``span`` and in order), and the words between two known starts given the
    time between by their letters; with no word heard, the whole ``span`` shared by letters."""
    chars = [max(1, len(norm_word(w))) for w in words]
    known: list[tuple[int, float]] = []
    for i, t in enumerate(heard_onsets(words, heard)):
        if t is not None and span[0] - 0.1 <= t < span[1] and (not known or t > known[-1][1] + 0.02):
            known.append((i, max(t, span[0])))
    # whisper.cpp times a phrase's last word late, which left "one?" 0.09 s and stretched "last" over most of it on
    # the cinematic short (heard 9.6 frames from its plan). A start that leaves its words under MIN_LETTER_S a letter
    # before the next anchor is not trusted; the letters share that time instead.
    while True:
        ends = [t for _, t in known[1:]] + [span[1]]
        nexts = [j for j, _ in known[1:]] + [len(words)]
        bad = [k for k, ((i, t), j, end) in enumerate(zip(known, nexts, ends))
               if end - t < MIN_LETTER_S * sum(chars[i:j])]
        if not bad:
            break
        del known[bad[-1]]
    return anchored_starts(known, chars, span), "whisper" if known else "letters"


def recut_starts(raw: Sequence[float | None], words: Sequence[str], span: tuple[float, float]) -> list[float]:
    """Each word's start in a phrase's raw take from where the performance was heard (``heard_in_raw``): a carried
    onset is kept where it falls inside the speech ``span``, after the last one kept, and the words between share the
    time by their letters. These starts were measured on the performed sound, so none is dropped for its length (the
    ``MIN_LETTER_S`` guard is for whisper.cpp's own times on the raw take)."""
    chars = [max(1, len(norm_word(w))) for w in words]
    known: list[tuple[int, float]] = []
    for i, t in enumerate(raw):
        if t is not None and span[0] <= t < span[1] and (not known or t > known[-1][1] + 0.02):
            known.append((i, t))
    return anchored_starts(known, chars, span)


def anchored_starts(known: Sequence[tuple[int, float]], chars: Sequence[int], span: tuple[float, float]) -> list[float]:
    """Each word's start from the ``known`` ``(word, start)`` anchors, in order: the words between two anchors (and
    before the first, from ``span``'s start, and after the last, to its end) share that time by their letters."""
    anchors = list(known) if known and known[0][0] == 0 else [(0, span[0]), *known]
    anchors.append((len(chars), span[1]))
    out: list[float] = [0.0] * len(chars)
    for (i0, t0), (i1, t1) in zip(anchors, anchors[1:]):
        total, at = sum(chars[i0:i1]) or 1, t0
        for i in range(i0, i1):
            out[i] = round(at, 4)
            at += (t1 - t0) * chars[i] / total
    return out
