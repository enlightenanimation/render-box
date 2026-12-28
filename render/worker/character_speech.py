"""Input and speech checks shared by the character picker and the hosted voice converter.

The vision interpreter has NumPy, no tensor dependencies. Use the same binaries and
Whisper token reader as audio.transcribe. Never keep consent speech in a result.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Any, Mapping

LOCAL = ("-protocol_whitelist", "file,pipe")
RATE, HOP = 48000, 480


def beside(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(*argv: Any) -> bytes:
    try:
        return subprocess.run([str(a) for a in argv], check=True, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=180).stdout
    except (OSError, subprocess.SubprocessError):
        raise ValueError("Could not read the recording. Use a clean recording with an audible voice.") from None


def stream(path: Any, ffprobe: str, selector: str) -> dict[str, Any]:
    data = run(ffprobe, "-v", "error", *LOCAL, "-select_streams", selector, "-show_streams",
               "-show_entries", "stream=duration,sample_rate,avg_frame_rate,start_time", "-of", "json", "-i", path)
    tracks = json.loads(data)["streams"]
    if len(tracks) != 1:
        raise ValueError("Use one recording with a single " + ("audio" if selector == "a" else "video") + " track.")
    return tracks[0]


def decode(path: Any, ffmpeg: str, *, seconds: float) -> Any:
    import numpy as np  # noqa: PLC0415

    audio = run(ffmpeg, "-nostdin", "-v", "error", *LOCAL, "-i", path, "-t", seconds,
                "-map", "0:a:0", "-ac", 1, "-ar", RATE, "-f", "f32le", "pipe:1")
    samples = np.frombuffer(audio, dtype="<f4")
    if not len(samples) or not np.isfinite(samples).all():
        raise ValueError("The clip has no usable audio. Record your voice again.")
    return samples


def envelope(samples: Any) -> Any:
    import numpy as np  # noqa: PLC0415

    blocks = np.pad(samples, (0, -len(samples) % HOP)).reshape(-1, HOP)
    return np.sqrt(np.mean(blocks.astype("float64") ** 2, axis=1))


def regions(samples: Any) -> list[tuple[int, int]]:
    """10 ms RMS. Merge silences shorter than 300 ms and drop regions shorter than 150 ms."""
    import numpy as np  # noqa: PLC0415

    env = envelope(samples)
    upper = float(np.percentile(env, 98))
    floor = float(np.percentile(env, 10))
    threshold = max(0.001, upper * 0.045, min(upper * 0.22, floor * 3))
    spans: list[tuple[int, int]] = []
    for index in np.flatnonzero(env > threshold).tolist():
        start, end = index * HOP, min((index + 1) * HOP, len(samples))
        if spans and start - spans[-1][1] < 30 * HOP:
            spans[-1] = (spans[-1][0], end)
        else:
            spans.append((start, end))
    return [(a, b) for a, b in spans if b - a >= 15 * HOP]


def _speaker_profile(path: str, recording: str | None, ffmpeg: str, models: str) -> dict[str, Any]:
    """The image's Silero VAD and ECAPA, in python.ml. Embeddings stay in this process."""
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415
    from speechbrain.inference.speaker import EncoderClassifier  # noqa: PLC0415

    vad = beside("voice_direction").silero({})

    def spoken(filename: str) -> Any:
        data = run(ffmpeg, "-nostdin", "-v", "error", *LOCAL, "-i", filename, "-t", 31,
                   "-map", "0:a:0", "-ac", 1, "-ar", 16000, "-f", "f32le", "pipe:1")
        raw = np.frombuffer(data, dtype="<f4").copy()
        spans = vad(raw)
        if not spans:
            return np.empty(0)
        return np.concatenate([raw[round(item["start"] * 16000):round(item["end"] * 16000)] for item in spans])

    sample = spoken(path)
    seconds = len(sample) / 16000
    if seconds < 8:
        return {"error": f"Only {seconds:.1f} seconds of speech detected. Record at least eight seconds of clear speech."}
    with tempfile.TemporaryDirectory() as d:
        source = str(Path(models) / "spkrec-ecapa-voxceleb")
        ear = EncoderClassifier.from_hparams(source=source, savedir=d, run_opts={"device": "cpu"},
                                             overrides={"pretrained_path": source})

        def vector(clip: Any) -> Any:
            with torch.inference_mode():
                value = ear.encode_batch(torch.from_numpy(clip)[None]).reshape(-1).numpy()
            return value / (np.linalg.norm(value) + 1e-9)

        windows = [vector(part) for part in np.array_split(sample, max(2, round(seconds / 3)))]
        worst = min(float(x @ y) for i, x in enumerate(windows) for y in windows[i + 1:])
        if not math.isfinite(worst) or worst < 0.25:
            return {"error": "Use only your own voice, with no other speakers or background sounds."}
        info = {"speechSeconds": round(seconds, 3), "speakerConsistency": round(worst, 4)}
        if recording:
            line = spoken(recording)
            if len(line) < 16000:
                return {"error": "Record the entire consent sentence in your own voice."}
            same = float(vector(line) @ vector(sample))
            if not math.isfinite(same) or same < 0.25:
                return {"error": "Record the consent line and the voice sample with the same speaker."}
            info["consentVoiceMatch"] = round(same, 4)
    return info


def check_reference(path: Any, ffmpeg: str, ffprobe: str, *, tools: Mapping[str, str],
                    recording: str | None = None) -> dict[str, float]:
    """Acoustic screening only. An energy envelope cannot establish speaker identity."""
    import numpy as np  # noqa: PLC0415

    track = stream(path, ffprobe, "a")
    rate = int(track.get("sample_rate") or 0)
    if rate not in (44100, 48000):
        raise ValueError("Record your voice at 44.1 or 48 kHz.")
    samples = decode(path, ffmpeg, seconds=31)
    if not 8 * RATE <= len(samples) <= 30 * RATE + 1024:  # one AAC frame of encoder padding
        raise ValueError("Use an 8 to 30 second recording. Speak for at least eight seconds.")
    if np.mean(np.abs(samples) >= 0.999) > 0.002:
        raise ValueError("The voice recording clips. Move back from the microphone and record it again.")
    levels = 20 * np.log10(np.maximum(envelope(samples), 1e-7))
    low, high = np.percentile(levels, [10, 95])
    if high < -40 or high - low < 12:
        raise ValueError("Record your voice closer to the microphone in a quiet room, without music or other voices.")
    spoken = sum(end - start for start, end in regions(samples)) / RATE
    if spoken < 8:
        raise ValueError(f"Only {spoken:.1f} seconds of audible speech. Speak for at least eight seconds.")
    # Use a fresh process: MediaPipe and the hosted ML environment have different torch runtimes.
    cmd = [tools["python.ml"], "-I", str(Path(__file__).resolve()), str(path), recording or "", ffmpeg, tools["models"]]
    try:
        record = json.loads(run(*cmd).splitlines()[-1])
    except (ValueError, IndexError) as exc:
        raise ValueError("The speech check could not finish. Check the voice recording again.") from exc
    if "error" in record:
        raise ValueError(record["error"])
    return {**record, "sampleRate": rate, "seconds": round(len(samples) / RATE, 3),
            "snrDb": round(float(high - low), 2), "peakDb": round(20 * math.log10(float(np.max(np.abs(samples)))), 2)}


def transcribe(path: Any, tools: Mapping[str, str], language: str = "auto") -> dict[str, Any]:
    if language not in ("auto", "en", "zh"):
        raise ValueError("Choose automatic recognition, English or Chinese.")
    with tempfile.TemporaryDirectory() as scratch:
        base = Path(scratch) / "words"
        wav = base.with_suffix(".wav")
        run(tools["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, "-i", path, "-t", "60",
            "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav)
        run(tools["whisper"], "-m", Path(tools["models"]) / "ggml-small.bin", "-f", wav,
            "-l", language, "-t", "4", "-ojf", "-of", base)
        doc = json.loads(base.with_suffix(".json").read_text())
    return {"language": (doc.get("result") or {}).get("language"),
            "text": " ".join(str(seg.get("text", "")).strip() for seg in doc.get("transcription") or []).strip(),
            "words": beside("tool_run").whisper_words(doc)}


def exact_words(actual: str, expected: str) -> bool:
    def tokens(value: str) -> list[str]:
        text = unicodedata.normalize("NFKC", value).casefold().replace("’", "'")
        text = re.sub(r"(?<![a-z])super\s+director(?![a-z])", "superdirector", text)
        text = re.sub(r"(?<![a-z])a\.\s*i\.?(?![a-z])", "ai", text)
        text = re.sub(r"([\u3400-\u9fff])", r" \1 ", text)
        return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text)
    wanted = tokens(expected)
    return bool(wanted) and tokens(actual) == wanted


if __name__ == "__main__":
    print(json.dumps(_speaker_profile(*sys.argv[1:]), allow_nan=False))
