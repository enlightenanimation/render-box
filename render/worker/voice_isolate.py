"""``audio.isolate_voice``: the speech in a recording pulled away from music, crowd and room noise with Inworld's voice
isolator (Apache-2.0 code and weights; the offline model, 0.26 GB, pulled on demand as the weight set
``inworld-voice-isolator``), on CPU. FFmpeg decodes the sound to 48 kHz stereo; the model hears its mono sum and
returns the voice; the background is the input less that voice, so the two add back up to the input exactly. The
voice is written as a 24-bit mono WAV and the background as a 24-bit stereo WAV, both at 48 kHz.

The model is reached only through ``_weights_dir``; tests give a stand-in to ``isolate`` instead.
"""
from __future__ import annotations

import importlib.util
import json
import math
import subprocess
import wave
from pathlib import Path
from typing import Any, Callable, Mapping

OUT = Path("out")
RATE = 48_000
#: The longest sound one call isolates, in seconds.
MAX_S = 600.0
WEIGHTS = "inworld-voice-isolator"
CHECKPOINT = "denoiser.safetensors"
#: A voice quieter than this (dBFS, RMS) is no voice found.
SILENT_DB = -60.0


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The sound gave no result worth using."""


class WeightsMissing(Exception):
    """The weight set is not on this machine and cannot be pulled: its name is the message."""


def _beside(name: str) -> Any:
    """A module beside this file, loaded by path: ``tool_run.py`` loads this file with no package around it."""
    spec = importlib.util.spec_from_file_location(f"{name}_beside_voice_isolate", Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _weights_dir(name: str) -> Any:
    try:
        from . import weights  # noqa: PLC0415
    except ImportError:
        weights = _beside("weights")
    return weights.ensure(name)


def decode(ffmpeg: str, name: str) -> Any:
    """The input's sound as float samples, shape (2, n), at ``RATE``."""
    import numpy as np
    done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", name, "-vn", "-ac", "2", "-ar", str(RATE),
                           "-f", "f32le", "-"], capture_output=True, check=False)
    if done.returncode or len(done.stdout) < 8:
        raise Failure(f"{name} has no sound FFmpeg can read")
    return np.frombuffer(done.stdout, dtype="<f4").reshape(-1, 2).T.copy()


def load(folder: Path) -> Callable[[Any], Any]:
    """The offline model from ``folder``, as a function from 48 kHz mono samples to the voice in them."""
    try:
        from inworld.voice_isolation import VoiceIsolator
    except ImportError:
        raise Absent("this image carries no inworld-voice-isolation") from None
    checkpoint = folder / CHECKPOINT
    if not checkpoint.is_file():
        raise WeightsMissing(WEIGHTS)
    # a local checkpoint path is loaded as it is: the package never reaches the Hub for it
    model = VoiceIsolator(str(checkpoint), device="cpu")
    return lambda mono: model.isolate(mono, RATE)


def write_wav(path: Path, samples: Any) -> None:
    """``samples`` (channels, n) as a 24-bit WAV at ``RATE``."""
    import numpy as np
    whole = (np.clip(samples.T, -1.0, 1.0) * 8_388_607).astype("<i4")
    with wave.open(str(path), "wb") as out:
        out.setnchannels(samples.shape[0])
        out.setsampwidth(3)
        out.setframerate(RATE)
        out.writeframes(np.ascontiguousarray(whole).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())


def _db(value: float) -> float:
    return round(20 * math.log10(max(value, 1e-9)), 2)


def isolate(params: Mapping[str, Any], tools: Mapping[str, str], *, model: Callable[[Any], Any] | None = None) -> dict[str, Any]:
    try:
        import numpy as np
    except ImportError:
        raise Absent("this image carries no numpy") from None
    unknown = sorted(set(params) - {"audio"})
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not read by audio.isolate_voice")
    samples = decode(tools.get("ffmpeg", "ffmpeg"), str(params["audio"]))
    seconds = samples.shape[1] / RATE
    if seconds > MAX_S:
        raise Failure(f"the sound is {seconds:.0f} s: one call isolates up to {MAX_S:.0f} s; cut it with audio.process first")
    if model is None:
        try:
            folder = Path(_weights_dir(WEIGHTS))
        except Exception as unavailable:  # weights.WeightsUnavailable: not pulled to this machine
            if type(unavailable).__name__ in ("WeightsUnavailable", "FileNotFoundError"):
                raise WeightsMissing(WEIGHTS) from None
            raise
        model = load(folder)
    n = samples.shape[1]
    found = np.asarray(model(samples.mean(0).astype("float32")), dtype="float32").reshape(-1)
    voice = np.zeros(n, dtype="float32")
    voice[:min(n, found.size)] = found[:n]
    background = samples - voice[None, :]
    level = lambda x: float(np.sqrt((x ** 2).mean()))  # noqa: E731
    voice_db, input_db = _db(level(voice)), _db(level(samples))
    if voice_db < SILENT_DB:
        raise Failure(f"no voice found: the isolated voice is {voice_db} dBFS (the input {input_db} dBFS)")
    OUT.mkdir(parents=True, exist_ok=True)
    write_wav(OUT / "voice.wav", voice[None, :])
    write_wav(OUT / "background.wav", background)
    report = {"op": "audio.isolate_voice", "model": "Inworld voice-isolator-v1 (Apache-2.0)", "weights": [WEIGHTS],
              "seconds": round(seconds, 3), "rate": RATE,
              "files": {"voice": "out/voice.wav (24-bit mono)", "background": "out/background.wav (24-bit stereo)"},
              "input_rms_db": input_db, "voice_rms_db": voice_db, "background_rms_db": _db(level(background)),
              "voice_share_db": round(voice_db - input_db, 2),
              "note": "background is the input less the voice, so voice (on both channels) plus background is the "
                      "input; the model hears the mono sum, so the voice is mono"}
    (OUT / "isolate.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"seconds": report["seconds"], "voice_rms_db": voice_db, "background_rms_db": report["background_rms_db"]}
