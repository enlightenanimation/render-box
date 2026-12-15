"""``audio.stretch``: change a sound's length without changing its pitch, or its pitch without changing its length.

Signalsmith Stretch (MIT), through its Python binding python-stretch (MIT), works in the frequency domain: a voice or
an instrument keeps its pitch when slowed or sped up, and keeps its timing when transposed. FFmpeg decodes the input
(any audio or video file) to 32-bit float at its own rate and channels, the binding processes all channels together,
and FFmpeg writes ``out/stretch.wav`` at 24 bit. ``out/stretch.json`` holds what was measured, not what was asked:
both durations and their ratio, and, where the sound has one clear dominant frequency, that frequency before and
after and the shift in semitones (null for noise or dense mixes, where one peak means nothing)."""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
#: Output length over input length; the binding's ``timeFactor`` is its inverse (a playback rate).
RATIO_RANGE = (0.25, 4.0)
SEMITONE_RANGE = (-24.0, 24.0)
MAX_SECONDS = 3600
#: A dominant frequency counts only when its FFT bin holds this many times the median bin's energy.
PEAK_OVER_MEDIAN = 50.0


class Absent(Exception):
    """The image does not hold python-stretch, numpy or FFmpeg."""


class Refusal(Exception):
    """A call that cannot be done as asked."""


class Failure(Exception):
    """The input gave no audio worth stretching."""


def _probe(ffprobe: str, source: str) -> tuple[int, int, float]:
    done = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a:0", "-show_entries",
                           "stream=sample_rate,channels:format=duration", "-of", "json", source],
                          capture_output=True, text=True, timeout=120)
    try:
        info = json.loads(done.stdout)
        stream = info["streams"][0]
        return int(stream["sample_rate"]), int(stream["channels"]), float(info["format"].get("duration") or 0)
    except (ValueError, KeyError, IndexError):
        raise Failure("the input holds no audio stream FFmpeg can read") from None


def dominant_hz(np: Any, mono: Any, rate: int) -> float | None:
    """The strongest frequency of the middle second (Hann window, parabolic peak), or None when no peak stands out."""
    n = min(len(mono), rate)
    if n < 2048:
        return None
    start = (len(mono) - n) // 2
    frame = mono[start:start + n] * np.hanning(n)
    power = np.abs(np.fft.rfft(frame)) ** 2
    power[0] = 0.0
    k = int(np.argmax(power))
    if k < 1 or k >= len(power) - 1 or power[k] < PEAK_OVER_MEDIAN * float(np.median(power) + 1e-30):
        return None
    a, b, c = (math.log(float(power[i]) + 1e-30) for i in (k - 1, k, k + 1))
    shift = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
    return (k + shift) * rate / n


def stretch(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np  # noqa: PLC0415 - in the image's gfx venv only
        import python_stretch as ps  # noqa: PLC0415
    except ImportError:
        raise Absent("python-stretch and numpy are not in this image") from None
    ffmpeg, ffprobe = tools.get("ffmpeg"), tools.get("ffprobe")
    if not ffmpeg or not ffprobe:
        raise Absent("FFmpeg is not in this image")
    ratio = float(params.get("duration_ratio", 1.0))
    semitones = float(params.get("semitones", 0.0))
    if not RATIO_RANGE[0] <= ratio <= RATIO_RANGE[1] or not SEMITONE_RANGE[0] <= semitones <= SEMITONE_RANGE[1]:
        raise Refusal("params.duration_ratio is 0.25 to 4 and params.semitones -24 to 24")
    if ratio == 1.0 and semitones == 0.0:
        raise Refusal("name params.duration_ratio (not 1) or params.semitones (not 0): otherwise nothing changes")
    source = str(params["audio"])
    rate, channels, seconds = _probe(ffprobe, source)
    if seconds > MAX_SECONDS:
        raise Refusal(f"the input is {seconds:.0f} s; audio.stretch takes at most {MAX_SECONDS} s")
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", source, "-vn", "-map", "0:a:0", "-f", "f32le", "-acodec",
                          "pcm_f32le", "-"], capture_output=True, timeout=600).stdout
    audio = np.frombuffer(raw, dtype=np.float32).reshape(-1, channels).T.copy()
    if audio.shape[1] < rate // 10:
        raise Failure("the input holds less than 0.1 s of audio")
    worker = ps.Signalsmith.Stretch()
    worker.preset(channels, rate)
    worker.timeFactor = 1.0 / ratio
    if semitones:
        worker.setTransposeSemitones(semitones)
    shaped = np.ascontiguousarray(worker.process(audio), dtype=np.float32)
    OUT.mkdir(exist_ok=True)
    subprocess.run([ffmpeg, "-v", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", str(channels), "-i", "-",
                    "-c:a", "pcm_s24le", str(OUT / "stretch.wav")], input=shaped.T.tobytes(), check=True, timeout=600)
    before, after = dominant_hz(np, audio.mean(axis=0), rate), dominant_hz(np, shaped.mean(axis=0), rate)
    report = {
        "sample_rate": rate, "channels": channels,
        "seconds_in": round(audio.shape[1] / rate, 4), "seconds_out": round(shaped.shape[1] / rate, 4),
        "duration_ratio_asked": ratio, "duration_ratio_measured": round(shaped.shape[1] / audio.shape[1], 4),
        "semitones_asked": semitones,
        "dominant_hz_in": None if before is None else round(before, 2),
        "dominant_hz_out": None if after is None else round(after, 2),
        "semitones_measured": None if not (before and after) else round(12 * math.log2(after / before), 3),
        "peak_out": round(float(np.max(np.abs(shaped))) if shaped.size else 0.0, 4),
    }
    (OUT / "stretch.json").write_text(json.dumps(report, indent=1) + "\n")
    return report
