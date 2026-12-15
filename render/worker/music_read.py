"""``music.beats`` and ``music.sections``: a song's beat grid and its sections, read with librosa and no trained weights.

``tool_run.py`` loads this file beside itself in the ML interpreter (the one that holds librosa) and calls ``beats`` or
``sections`` with the call's params and the image's tools. Each writes under ``out/`` and returns the notes the call
answers with. ``Absent`` means the image holds no librosa; ``Refusal`` is a call that cannot be run as asked;
``Failure`` is a song that could not be read well enough to give an answer worth cutting to.

The beat grid is librosa's dynamic-programming tracker over its onset strength. librosa hears no bar lines, so the
first beat of each bar is an estimate: of the ``beats_per_bar`` possible phases, the one whose beats carry the most
onset strength. ``beats.json`` says so (``downbeats_estimated``). Sections are librosa's agglomerative segmentation
over chroma and MFCC frames pooled between beats; two sections share a letter when their pooled features point the
same way.
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
#: The rate and hop the song is read at: librosa's defaults, 23 ms a frame.
RATE, HOP = 22050, 512
#: A grid of fewer beats than this in more than ``SHORT_S`` of sound is not a beat grid.
BEATS_MIN, SHORT_S = 8, 10.0
#: Neighbouring beat intervals that differ by more than this share mean the tracker lost the pulse there.
JUMP = 0.4
#: The share of intervals that may jump before the whole grid is refused.
JUMP_SHARE_MAX = 0.2
#: Two sections whose pooled features have at least this cosine similarity repeat each other.
SAME_SECTION = 0.92


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The song gave no answer worth using."""


def _librosa() -> Any:
    try:
        import librosa  # noqa: PLC0415 - the ML interpreter's
    except ImportError as error:
        raise Absent(f"this image carries no librosa: {error}") from None
    return librosa


def decode(path: str, tools: Mapping[str, str]) -> Any:
    """The file's sound as mono float32 at ``RATE``, through the image's FFmpeg (any audio or video container)."""
    import numpy as np  # noqa: PLC0415

    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise Absent("this image carries no FFmpeg")
    done = subprocess.run([ffmpeg, "-v", "error", "-protocol_whitelist", "file,pipe", "-i", path, "-vn", "-ac", "1",
                           "-ar", str(RATE), "-f", "f32le", "-"], stdin=subprocess.DEVNULL, capture_output=True)
    if done.returncode != 0:
        raise Failure(f"{path} has no sound FFmpeg can read: {done.stderr.decode(errors='replace')[-300:]}")
    samples = np.frombuffer(done.stdout, dtype="<f4")
    if len(samples) < RATE:
        raise Refusal(f"{path} holds {len(samples) / RATE:.2f} s of sound: a song is at least one second")
    return samples


def bar_phase(strengths: Any, beats_per_bar: int) -> int:
    """Which of the first ``beats_per_bar`` beats starts a bar: the phase whose beats carry the most onset strength."""
    totals = [float(sum(strengths[phase::beats_per_bar])) for phase in range(beats_per_bar)]
    return max(range(beats_per_bar), key=lambda phase: (totals[phase], -phase))


def tempo_curve(times: list[float], window: int = 8) -> list[dict[str, float]]:
    """The tempo around each beat: the beats in a span of up to ``window`` intervals centred on it, over its length.
    A span, not one interval: a beat sits on a 23 ms frame, which alone moves a 120 beats a minute reading by 5."""
    curve, last = [], len(times) - 1
    for i, t in enumerate(times):
        a, b = max(0, i - window // 2), min(last, i + window // 2)
        curve.append({"t_s": round(t, 3), "bpm": round(60.0 * (b - a) / (times[b] - times[a]), 2)})
    return curve


def jump_share(times: list[float]) -> float:
    """The share of neighbouring beat intervals that differ by more than ``JUMP`` of the shorter one."""
    gaps = [b - a for a, b in zip(times, times[1:])]
    pairs = list(zip(gaps, gaps[1:]))
    if not pairs:
        return 0.0
    return sum(1 for a, b in pairs if abs(a - b) > JUMP * min(a, b)) / len(pairs)


def write_click(path: Path, times: list[float], downbeats: set[int], duration_s: float) -> None:
    """A click on every beat, higher and louder on a bar's first: to lay under the song and hear the grid."""
    import numpy as np  # noqa: PLC0415

    track = np.zeros(int(math.ceil(duration_s * RATE)) + RATE // 10, dtype=np.float32)
    tick = np.arange(int(0.03 * RATE)) / RATE
    for index, t in enumerate(times):
        first = index in downbeats
        burst = (0.9 if first else 0.45) * np.sin(2 * np.pi * (1760 if first else 880) * tick) * np.exp(-tick * 120)
        start = int(t * RATE)
        track[start: start + len(burst)] += burst[: len(track) - start].astype(np.float32)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes((np.clip(track, -1, 1) * 32767).astype("<i2").tobytes())


def beats(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/beats.json`` and ``out/click.wav`` for ``params.audio``."""
    import numpy as np  # noqa: PLC0415

    librosa = _librosa()
    samples = decode(str(params["audio"]), tools)
    duration_s = len(samples) / RATE
    per_bar = int(params.get("beats_per_bar") or 4)
    envelope = librosa.onset.onset_strength(y=samples, sr=RATE, hop_length=HOP)
    _, frames = librosa.beat.beat_track(onset_envelope=envelope, sr=RATE, hop_length=HOP,
                                        start_bpm=float(params.get("bpm_hint") or 120.0))
    frames = [int(f) for f in np.asarray(frames).ravel()]
    times = [round(f * HOP / RATE, 4) for f in frames]
    if len(times) < BEATS_MIN and duration_s > SHORT_S:
        raise Failure(f"only {len(times)} beats were found in {duration_s:.1f} s: the sound has no steady pulse to cut to")
    if len(times) < 2:
        raise Failure(f"{len(times)} beats were found in {duration_s:.1f} s: too short or too quiet to read a tempo")
    lost = jump_share(times)
    if lost > JUMP_SHARE_MAX:
        raise Failure(f"{lost:.0%} of neighbouring beat intervals differ by more than {JUMP:.0%}: the tempo was not "
                      "followed (free time, or a change of tempo); give bpm_hint or cut the song into parts")
    strengths = [float(envelope[min(f, len(envelope) - 1)]) for f in frames]
    phase = bar_phase(strengths, per_bar)
    fps = params.get("fps")
    rows, firsts = [], set()
    for index, t in enumerate(times):
        position = (index - phase) % per_bar
        if position == 0:
            firsts.add(index)
        row = {"t_s": t, "bar": (index - phase) // per_bar + 1, "beat_in_bar": position + 1,
               "strength": round(strengths[index], 3)}
        if fps is not None:
            row["frame"] = int(round(t * float(fps)))
        rows.append(row)
    curve = tempo_curve(times)
    median = sorted(c["bpm"] for c in curve)[len(curve) // 2]
    OUT.mkdir(exist_ok=True)
    doc = {"op": "music.beats", "method": "librosa.beat.beat_track", "duration_s": round(duration_s, 3),
           "tempo_bpm_median": median, "beats_per_bar": per_bar, "downbeats_estimated": True,
           "interval_jump_share": round(lost, 3), "beats": rows,
           "downbeats": [times[i] for i in sorted(firsts)], "tempo_curve": curve}
    if fps is not None:
        doc["fps"] = float(fps)
    (OUT / "beats.json").write_text(json.dumps(doc, indent=1))
    write_click(OUT / "click.wav", times, firsts, duration_s)
    return {"beats": len(times), "tempo_bpm": median, "bars": rows[-1]["bar"]}


def pooled(features: Any, edges: list[int]) -> Any:
    """Each column the mean of ``features`` between neighbouring ``edges`` (frame indices, first 0, last the width)."""
    import numpy as np  # noqa: PLC0415

    return np.stack([features[:, a:b].mean(axis=1) for a, b in zip(edges, edges[1:])], axis=1)


def letters(sections: Any) -> list[str]:
    """A letter for each column of ``sections``: an earlier section's when the two point the same way, else the next."""
    import numpy as np  # noqa: PLC0415

    unit = sections / np.maximum(np.linalg.norm(sections, axis=0, keepdims=True), 1e-9)
    owners: list[int] = []
    names: list[str] = []
    for column in range(unit.shape[1]):
        match = next((names[o] for o in owners if float(unit[:, o] @ unit[:, column]) >= SAME_SECTION), None)
        if match is None:
            owners.append(column)
            match = chr(ord("A") + min(len(owners) - 1, 25))
        names.append(match)
    return names


def sections(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/sections.json`` for ``params.audio``, its boundaries on ``params.beats``'s bar lines when given."""
    import numpy as np  # noqa: PLC0415

    librosa = _librosa()
    samples = decode(str(params["audio"]), tools)
    duration_s = len(samples) / RATE
    least_s = float(params.get("min_section_s") or 8.0)
    grid: list[float] = []
    if params.get("beats"):
        try:
            grid = [float(t) for t in json.loads(Path(str(params["beats"])).read_text())["downbeats"]]
        except (OSError, ValueError, KeyError, TypeError):
            raise Refusal("params.beats is music.beats's out/beats.json: this file has no downbeats list") from None
    chroma = librosa.feature.chroma_stft(y=samples, sr=RATE, hop_length=HOP)
    mfcc = librosa.feature.mfcc(y=samples, sr=RATE, n_mfcc=13, hop_length=HOP)
    width = min(chroma.shape[1], mfcc.shape[1])
    # Standardised so that neither the 12 pitch classes nor the 13 timbre rows decide the clustering alone.
    both = np.vstack([chroma[:, :width], mfcc[:, :width]])
    both = (both - both.mean(axis=1, keepdims=True)) / np.maximum(both.std(axis=1, keepdims=True), 1e-9)
    # Pooled into steps of about half a second (or one bar, given a grid) so a section is many steps, not thousands.
    if len(grid) >= 4:
        marks = sorted({min(width, max(0, int(round(t * RATE / HOP)))) for t in grid})
    else:
        marks = list(range(0, width, max(1, int(round(0.5 * RATE / HOP)))))
    edges = sorted({0, *marks, width})
    steps = pooled(both, edges)
    asked = params.get("sections")
    count = int(asked) if asked is not None else max(2, min(12, int(round(duration_s / 25.0))))
    count = min(count, steps.shape[1])
    if count < 2:
        raise Failure(f"{duration_s:.1f} s of sound is too short to have sections")
    starts = sorted({0, *(int(b) for b in np.asarray(librosa.segment.agglomerative(steps, count)).ravel())})
    # A section shorter than min_section_s joins the one before it (the first joins the next).
    kept = [starts[0]]
    for start in starts[1:]:
        if (edges[start] - edges[kept[-1]]) * HOP / RATE >= least_s:
            kept.append(start)
    if len(kept) > 1 and (width - edges[kept[-1]]) * HOP / RATE < least_s:
        kept.pop()
    if len(kept) < 2 and duration_s > 60.0:
        raise Failure(f"no section boundary at least {least_s:g} s from another was found in {duration_s:.0f} s: the "
                      "sound does not change enough to divide; lower min_section_s or name sections")
    bounds = [*kept, steps.shape[1]]
    names = letters(pooled(steps, bounds))
    rows = []
    for index, (a, b) in enumerate(zip(bounds, bounds[1:])):
        start_s = 0.0 if index == 0 else round(edges[a] * HOP / RATE, 3)
        end_s = round(duration_s, 3) if b == steps.shape[1] else round(edges[b] * HOP / RATE, 3)
        row: dict[str, Any] = {"start_s": start_s, "end_s": end_s, "label": names[index]}
        if len(grid) >= 4:
            row["bar_start"] = min(range(len(grid)), key=lambda k: abs(grid[k] - start_s)) + 1
        rows.append(row)
    OUT.mkdir(exist_ok=True)
    (OUT / "sections.json").write_text(json.dumps({
        "op": "music.sections", "method": "librosa.segment.agglomerative over chroma and MFCC",
        "duration_s": round(duration_s, 3), "on_bar_lines": len(grid) >= 4, "min_section_s": least_s,
        "sections": rows, "form": "".join(names)}, indent=1))
    return {"sections": len(rows), "form": "".join(names)}
