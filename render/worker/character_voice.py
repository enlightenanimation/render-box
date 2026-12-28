"""Hosted character speech, audio.voice_convert method chatterbox.

Inputs are an original spoken take and its owner's reference. A script is comparison
data only. There is no text synthesis path and no rate change to fit a mouth window.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any, Mapping

RATE = 48_000
OVERLAY = Path("/opt/tools/character-vc")
TARGET_LUFS, PEAK = -16.0, 10 ** (-1 / 20)
WEIGHTS = ("chatterbox-vc", "resemble-enhance")


class Absent(Exception):
    pass


class Refusal(Exception):
    pass


class Failure(Exception):
    pass


class WeightsMissing(Exception):
    pass


def _beside(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


speech = _beside("character_speech")
wav = _beside("voice_convert")


def _models(target: Path, seed: int):
    """Bind only the verified on-demand sets. No user-provided model files or download paths."""
    weights = _beside("weights")
    folders = []
    for name in WEIGHTS:
        try:
            folders.append(weights.ensure(name))
        except weights.WeightsUnavailable:
            raise WeightsMissing(name) from None
    if not (OVERLAY / "chatterbox/vc.py").is_file():
        raise Absent("The hosted GPU image needs the character speech overlay.")
    sys.path.insert(0, str(OVERLAY))
    try:
        import numpy as np  # noqa: PLC0415
        import torch  # noqa: PLC0415
        from chatterbox import __version__  # noqa: PLC0415
        from chatterbox.vc import ChatterboxVC  # noqa: PLC0415
        from resemble_enhance.enhancer.inference import enhance  # noqa: PLC0415
        from scipy.signal import resample_poly  # noqa: PLC0415
    except ImportError as exc:
        raise Absent("The GPU image lacks a character speech dependency: " + str(exc)) from None
    if __version__ != "0.1.7" or not torch.cuda.is_available():
        raise Absent("ChatterboxVC 0.1.7 needs the hosted CUDA image.")
    torch.manual_seed(seed)
    model = ChatterboxVC.from_local(folders[0], device="cuda")
    model.set_target_voice(str(target))

    def change(line: Path) -> Any:
        with torch.inference_mode():
            generated = model.generate(str(line)).flatten().to(dtype=torch.float32, device="cpu")
            enhanced, rate = enhance(generated, model.sr, "cuda", nfe=64, lambd=0.9,
                                     run_dir=folders[1] / "enhancer_stage2")
        if int(rate) < 44100 or enhanced.ndim != 1 or not enhanced.numel() or not torch.isfinite(enhanced).all():
            raise Failure("The voice enhancer returned no usable wideband speech.")
        factor = math.gcd(RATE, int(rate))
        return resample_poly(enhanced.detach().cpu().numpy().astype(np.float64), RATE // factor, int(rate) // factor)

    return change


def _lag(source: Any, made: Any) -> int:
    """Estimate displacement on the 10 ms grid, limiting search to one third of the line or 250 ms."""
    a, b = speech.envelope(source), speech.envelope(made)
    radius = min(25, min(len(a), len(b)) // 3)
    match = wav.best_lag(a, b, range(-radius, radius + 1))
    if match["lag_frames"] is None:
        raise Failure("There was no measurable speech timing in a line.")
    return match["lag_frames"] * speech.HOP


def _align(source: Any, made: Any) -> tuple[Any, int]:
    import numpy as np  # noqa: PLC0415

    shift = _lag(source, made)
    fixed = np.zeros(len(source))
    start = max(0, -shift)
    samples = min(len(source) - start, len(made) - max(0, shift))
    if samples <= 0:
        raise Failure("The converted line missed its speech window.")
    fixed[start:start + samples] = made[max(0, shift):max(0, shift) + samples]
    return fixed, shift


def _level(samples: Any, milliseconds: float) -> Any:
    import numpy as np  # noqa: PLC0415
    from scipy.ndimage import uniform_filter1d  # noqa: PLC0415

    power = uniform_filter1d(np.square(samples), int(RATE * milliseconds / 1000))
    return 10 * np.log10(np.maximum(power, 1e-12))


def _tone(line: Any) -> Any:
    """70 Hz high-pass, 85% smoothed studio EQ, dynamic sibilance control,
    at most 12 dB downward expansion, then 1.4:1 compression. Preserve sample count.
    """
    import numpy as np  # noqa: PLC0415
    from scipy.signal import butter, fftconvolve, firwin2, sosfiltfilt, welch  # noqa: PLC0415

    def highpass(freq: int) -> Any:
        return butter(2, freq, btype="highpass", fs=RATE, output="sos")

    line = sosfiltfilt(highpass(70), line)
    # Smooth octave-band speech target. Anchor on the core voice band and limit
    # the correction to avoid manufacturing hiss from near-silent bands.
    bands = np.array([100, 200, 400, 800, 1600, 3200, 6400, 12800, 18000])
    target = np.array([-6, 0, -2, -5, -8, -10, -15, -22, -30])
    freq, spectrum = welch(line, fs=RATE, nperseg=4096)
    levels = np.array([10 * np.log10(1e-14 + np.mean(spectrum[(freq > f / 1.414) & (freq <= f * 1.414)]))
                       for f in bands])
    gains = 0.85 * np.clip(target - levels - np.median((target - levels)[1:6]), -6, 6)
    eq = firwin2(513, np.r_[0, bands, RATE / 2], 10 ** (np.r_[0, gains, 0] / 20), fs=RATE)
    line = fftconvolve(line, eq, mode="same")
    hiss = sosfiltfilt(highpass(5200), line)
    excess = np.clip(_level(hiss, 12) - _level(line, 12) + 9, 0, 6)
    line -= hiss * (1 - 10 ** (-excess / 20))
    rms = _level(line, 25)
    active = np.percentile(rms, 90)
    gain = -np.clip(active - 25 - rms, 0, 12) - np.maximum(rms - active + 6, 0) * (1 - 1 / 1.4)
    return line * 10 ** (gain / 20)


def _master(samples: Any) -> tuple[Any, float]:
    import numpy as np  # noqa: PLC0415
    import pyloudnorm  # noqa: PLC0415

    meter = pyloudnorm.Meter(RATE)
    # EBU integrated loudness needs at least one 400 ms window.
    def loud(x: Any) -> float:
        return float(meter.integrated_loudness(np.pad(x, (0, max(0, RATE // 2 - len(x))))))

    mixed = samples.astype("float64")
    for _ in range(3):
        measured = loud(mixed)
        if not math.isfinite(measured):
            raise Failure("The converted take contained no measurable speech.")
        mixed = np.clip(mixed * 10 ** ((TARGET_LUFS - measured) / 20), -PEAK, PEAK)
    return mixed, round(loud(mixed), 2)


def _full_band(joined: Any) -> tuple[bool, float]:
    """A 48 kHz header alone says nothing about a telephone-band conversion."""
    import numpy as np  # noqa: PLC0415
    from scipy.signal import welch  # noqa: PLC0415

    freq, energy = welch(joined, fs=RATE, nperseg=4096)
    highs = np.sum(energy[(freq >= 12000) & (freq <= 20000)])
    voice = np.sum(energy[(freq >= 100) & (freq <= 8000)])
    ratio = 10 * math.log10(max(float(highs / max(voice, 1e-12)), 1e-12))
    return bool(voice > 1e-12 and ratio >= -70), round(ratio, 2)


def _ecapa(subject: Path, target: Path, tools: Mapping[str, str]) -> float:
    """Use the existing audio.speaker_match verb with its own SpeechBrain interpreter."""
    with tempfile.TemporaryDirectory() as scratch:
        args = json.dumps({"params": {"subject": str(subject.resolve()), "reference": str(target.resolve())}})
        runner = Path(__file__).resolve().with_name("tool_run.py")
        try:
            subprocess.run([tools["python.ml"], "-I", str(runner), "speaker_match", args],
                           env={k: v for k, v in os.environ.items() if k != "RENDER_OP_RUN"},
                           cwd=scratch, check=True, timeout=180, capture_output=True)
            score = float(json.loads((Path(scratch) / "out/report.json").read_text())["whole_cosine"])
        except (subprocess.SubprocessError, OSError, ValueError, KeyError):
            raise Failure("The speaker comparison could not finish.") from None
    if not math.isfinite(score):
        raise Failure("The speaker comparison returned no score.")
    return score


def _process(params: Mapping[str, Any], tools: Mapping[str, str], folder: Path) -> dict[str, Any]:
    import numpy as np  # noqa: PLC0415

    source, target = Path(params["source"]), Path(params["target"])
    video = source.suffix.lower() == ".mp4"
    ffmpeg, probe = tools["ffmpeg"], tools["ffprobe"]
    reference = speech.check_reference(target, ffmpeg, probe, tools=tools)
    audio_stream = speech.stream(source, probe, "a")
    samples = speech.decode(source, ffmpeg, seconds=31)
    if not RATE <= len(samples) <= 30 * RATE + 1024:
        raise Refusal("Provide one spoken take between one and thirty seconds.")
    fps = 30.0
    if video:
        picture = speech.stream(source, probe, "v")
        fps = float(Fraction(picture.get("avg_frame_rate", "0")))
        if not 1 <= fps <= 120:
            raise Refusal("The take needs a measurable frame rate.")
        offset = float(audio_stream.get("start_time", 0)) - float(picture.get("start_time", 0))
        if abs(offset) > 0.5 / fps:
            raise Refusal("Align the audio and video start times before converting this take.")
    spans = speech.regions(samples)
    if sum(end - start for start, end in spans) < RATE:
        raise Refusal("Record at least one second of audible dialogue for a voice comparison.")
    if params.get("words"):
        text_path = Path(params["words"])
        if text_path.stat().st_size > 16384:
            raise Refusal("Provide the words of this shot only.")
        expected = text_path.read_text(encoding="utf-8").strip()
    else:
        expected = speech.transcribe(source, tools)["text"]
    if not speech.exact_words(expected, expected):
        raise Refusal("No comparison words were provided or heard in the original take.")
    voice = folder / "reference.wav"
    target_audio = speech.decode(target, ffmpeg, seconds=31)
    target_regions = speech.regions(target_audio)
    wav.write_wav_pcm24(voice, np.concatenate([target_audio[a:b] for a, b in target_regions]), RATE)
    change = _models(voice, int(params.get("seed", 0)))
    mixed = np.zeros(len(samples), dtype="float64")
    rows = []
    for index, (a, b) in enumerate(spans):
        # Give the model context on either side. Neither the enhanced signal nor
        # any residual source speaker is present in the gaps.
        first, last = max(0, a - RATE // 10), min(len(samples), b + RATE * 24 // 100)
        line = folder / f"line-{index}.wav"
        wav.write_wav_pcm24(line, samples[first:last], RATE)
        fixed, adjusted = _align(samples[first:last], change(line))
        segment = _tone(fixed[a - first:b - first])
        fade = np.linspace(0, 1, 5 * RATE // 1000)
        segment[:len(fade)] *= fade
        segment[-len(fade):] *= fade[::-1]
        mixed[a:b] = segment
        rows.append({"start": round(a / RATE, 4), "end": round(b / RATE, 4), "shiftMs": adjusted * 1000 / RATE})
    mixed, loudness = _master(mixed)
    joined = np.concatenate([mixed[a:b] for a, b in spans])
    full_band, high_db = _full_band(joined)
    for row, (a, b) in zip(rows, spans):
        row["lagMs"] = _lag(samples[a:b], mixed[a:b]) * 1000 / RATE
    lag_frames = max(abs(row["lagMs"]) for row in rows) * fps / 1000
    out = Path("out")
    out.mkdir(exist_ok=True)
    wav.write_wav_pcm24(out / "converted.wav", mixed, RATE)
    wav.write_wav_pcm24(out / "speech.wav", joined, RATE)
    if video:
        speech.run(ffmpeg, "-nostdin", "-v", "error", *speech.LOCAL, "-i", source,
                   "-i", out / "converted.wav", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                   "-b:a", "256k", "-ar", RATE, "-map_metadata", "-1", "-movflags", "+faststart", out / "converted.mp4")
    heard = speech.transcribe(out / ("converted.mp4" if video else "converted.wav"), tools)
    exact = speech.exact_words(heard["text"], expected)
    speaker = _ecapa(out / "speech.wav", target, tools)
    issues = []
    if not exact:
        issues.append("The spoken words differ from the script.")
    if speaker < 0.60:
        issues.append("The voice does not match the reference closely enough.")
    if lag_frames > 2:
        issues.append("A converted line is more than two frames out of sync with the source.")
    if not full_band:
        issues.append("The converted voice is missing high frequencies.")
    if abs(loudness - TARGET_LUFS) > 0.5:
        issues.append("The speech could not be brought to the target loudness.")
    return {"schema": "render.character_voice.v1", "op": "audio.voice_convert", "method": "chatterbox",
            "passed": not issues, "issues": issues, "speakerMatch": speaker, "wordsExact": exact, "lagFrames": lag_frames,
            "fullBand": full_band, "highBandDb": high_db, "sampleRate": RATE, "lufs": loudness, "reference": reference,
            "peakDb": round(float(20 * np.log10(np.max(np.abs(mixed)))), 3), "speech": rows,
            "wordSource": "script" if params.get("words") else "original",
            "model": "ChatterboxVC 0.1.7", "enhancement": {"nfe": 64, "lambd": 0.9}}


def convert(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    consent = _beside("consent_record")
    try:
        files = {k: Path(params[k]) for k in ("source", "target", "words") if k in params}
        tracked = consent.tracked(params, files, op="audio.voice_convert", mode="chatterbox", speaking=True)
        granted = tracked or consent.gate(params, ("source", "target"), consent.VOICE_ON_VOICE)
    except consent.ConsentRefusal as exc:
        raise Refusal(str(exc)) from None
    try:
        with tempfile.TemporaryDirectory() as scratch:
            report = _process(params, tools, Path(scratch))
    except (ValueError, OSError, ZeroDivisionError) as exc:
        raise Refusal(str(exc)[:240]) from None
    if tracked:
        report["authorization"] = {name: tracked[name] for name in ("schema", "sha256", "bindingSha256")}
    else:
        report["consent"] = granted
    Path("out/report.json").write_text(json.dumps(report, allow_nan=False, sort_keys=True, indent=1) + "\n")
    return {"voiceMethod": "chatterbox", "voicePassed": report["passed"]}
