"""``audio.watermark``: an inaudible AudioSeal watermark carrying 16 bits put into speech, or read from it (Meta, MIT
code and weights; the 16-bit generator and detector, 0.09 GB, pulled on demand as the weight set ``audioseal-16bits``),
on CPU.

The models work at 16 kHz mono. FFmpeg decodes the input twice: at 16 kHz mono for the model and at 48 kHz (its own
channel count, at most two) for the output. The watermark the generator makes at 16 kHz is resampled to 48 kHz by
FFmpeg and added to every channel, so the voice itself is never passed through the model. The call then reads the mark
back from the written file as it is and after an MP3 re-encode at 64 kbit/s; a mark that does not read back from the
written file fails the call.

The models are reached only through ``_weights_dir``; tests give stand-ins to ``mark`` instead.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

OUT = Path("out")
MODEL_RATE = 16_000
RATE = 48_000
MAX_S = 600.0
BITS = 16
WEIGHTS = "audioseal-16bits"
GENERATOR, DETECTOR = "generator_base.pth", "detector_base.pth"
#: The share of frames the detector must find marked to call a file marked (the publisher's own 0.5 threshold).
FOUND = 0.5


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The sound gave no result worth using."""


class WeightsMissing(Exception):
    """The weight set is not on this machine and cannot be pulled: its name is the message."""


#: The two models as plain functions: ``embed(samples16k, bits) -> watermark16k`` and
#: ``detect(samples16k) -> (share of frames marked, bits)``.
Models = tuple[Callable[[Any, Sequence[int]], Any], Callable[[Any], tuple[float, list[int]]]]


def _beside(name: str) -> Any:
    """A module beside this file, loaded by path: ``tool_run.py`` loads this file with no package around it."""
    spec = importlib.util.spec_from_file_location(f"{name}_beside_audio_watermark", Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _weights_dir(name: str) -> Any:
    try:
        from . import weights  # noqa: PLC0415
    except ImportError:
        weights = _beside("weights")
    return weights.ensure(name)


def load(folder: Path) -> Models:
    """AudioSeal's 16-bit generator and detector from ``folder``. The package's model cards name their checkpoints by
    Hub address; its one loader function is pointed at this folder's file of the same name while the cards load."""
    try:
        import torch
        from audioseal import loader
    except ImportError:
        raise Absent("this image carries no audioseal") from None
    for name in (GENERATOR, DETECTOR):
        if not (folder / name).is_file():
            raise WeightsMissing(WEIGHTS)
    real = loader.load_model_checkpoint
    loader.load_model_checkpoint = lambda path, device="cpu": real(folder / str(path).rsplit("/", 1)[-1], device=device)
    try:
        generator = loader.AudioSeal.load_generator("audioseal_wm_16bits").eval()
        detector = loader.AudioSeal.load_detector("audioseal_detector_16bits").eval()
    finally:
        loader.load_model_checkpoint = real

    def embed(samples: Any, bits: Sequence[int]) -> Any:
        with torch.no_grad():
            wave_ = torch.from_numpy(samples.astype("float32"))[None, None]
            return generator.get_watermark(wave_, message=torch.tensor([list(bits)]))[0, 0].numpy()

    def detect(samples: Any) -> tuple[float, list[int]]:
        with torch.no_grad():
            share, message = detector.detect_watermark(torch.from_numpy(samples.astype("float32"))[None, None])
        return float(share[0]), [int(b) for b in message[0]]

    return embed, detect


def pcm(ffmpeg: str, name: str, rate: int, channels: int | None = None) -> Any:
    """``name``'s sound as float samples, shape (channels, n), at ``rate``; ``channels`` None keeps the file's own."""
    import numpy as np
    if channels is None:
        channels = _channels(ffmpeg, name)
    done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", name, "-vn", "-ac", str(channels), "-ar", str(rate),
                           "-f", "f32le", "-"], capture_output=True, check=False)
    if done.returncode or len(done.stdout) < 4 * channels:
        raise Failure(f"{name} has no sound FFmpeg can read")
    return np.frombuffer(done.stdout, dtype="<f4").reshape(-1, channels).T.copy()


def _channels(ffmpeg: str, name: str) -> int:
    """The input's channel count, read from FFmpeg's own description of its first audio stream."""
    done = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-i", name], capture_output=True, text=True, check=False)
    for line in done.stderr.splitlines():
        if "Audio:" in line:
            # A named layout (mono, stereo, 5.1) or, with none, "<n> channels" (a WAV with no channel mask says "1 channels").
            count = re.search(r",\s*(\d+) channels", line)
            if count:
                return min(int(count.group(1)), 2)
            return 1 if re.search(r",\s*mono\b", line) else 2
    return 1


def resample(ffmpeg: str, samples: Any, source: int, target: int, length: int) -> Any:
    """Mono ``samples`` from ``source`` Hz to ``target`` Hz with FFmpeg, cut or padded to ``length``."""
    import numpy as np
    done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-f", "f32le", "-ar", str(source), "-ac", "1", "-i", "-",
                           "-ar", str(target), "-f", "f32le", "-"], input=samples.astype("<f4").tobytes(),
                          capture_output=True, check=False)
    if done.returncode:
        raise Failure("FFmpeg could not resample the watermark")
    out = np.zeros(length, dtype="float32")
    got = np.frombuffer(done.stdout, dtype="<f4")[:length]
    out[:got.size] = got
    return out


def write_wav(path: Path, samples: Any, rate: int) -> None:
    """``samples`` (channels, n) as a 24-bit WAV at ``rate``."""
    import numpy as np
    whole = (np.clip(samples.T, -1.0, 1.0) * 8_388_607).astype("<i4")
    with wave.open(str(path), "wb") as out:
        out.setnchannels(samples.shape[0])
        out.setsampwidth(3)
        out.setframerate(rate)
        out.writeframes(np.ascontiguousarray(whole).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())


def _db(value: float) -> float:
    return round(20 * math.log10(max(value, 1e-12)), 2)


def _bits(params: Mapping[str, Any]) -> list[int] | None:
    message = params.get("message")
    if message is None:
        return None
    if isinstance(message, bool) or not isinstance(message, int) or not 0 <= message < 1 << BITS:
        raise Refusal(f"params.message is a whole number from 0 to {(1 << BITS) - 1} (16 bits)")
    return [(message >> (BITS - 1 - i)) & 1 for i in range(BITS)]


def _number(bits: Sequence[int]) -> int:
    return int("".join(str(b) for b in bits), 2)


def _models(models: Models | None) -> Models:
    if models is not None:
        return models
    try:
        folder = Path(_weights_dir(WEIGHTS))
    except Exception as unavailable:  # weights.WeightsUnavailable: not pulled to this machine
        if type(unavailable).__name__ in ("WeightsUnavailable", "FileNotFoundError"):
            raise WeightsMissing(WEIGHTS) from None
        raise
    return load(folder)


def _read(ffmpeg: str, name: str, detect: Callable[[Any], tuple[float, list[int]]]) -> dict[str, Any]:
    share, bits = detect(pcm(ffmpeg, name, MODEL_RATE, 1)[0])
    found = share >= FOUND
    return {"found": found, "marked_share": round(share, 4), "message": _number(bits) if found else None}


def mark(params: Mapping[str, Any], tools: Mapping[str, str], *, models: Models | None = None) -> dict[str, Any]:
    try:
        import numpy as np
    except ImportError:
        raise Absent("this image carries no numpy") from None
    unknown = sorted(set(params) - {"audio", "mode", "message", "strength"})
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not read by audio.watermark")
    mode = params.get("mode", "mark")
    if mode not in ("mark", "read"):
        raise Refusal("params.mode is mark or read")
    bits = _bits(params)
    strength = params.get("strength", 1.0)
    if mode == "mark" and bits is None:
        raise Refusal("params.message (0 to 65535) is what the mark carries: give it to mark")
    if mode == "read" and (bits is not None or "strength" in params):
        raise Refusal("params.message and params.strength are for mode mark")
    if isinstance(strength, bool) or not isinstance(strength, (int, float)) or not 0.25 <= strength <= 2.0:
        raise Refusal("params.strength is from 0.25 to 2.0")
    ffmpeg, name = tools.get("ffmpeg", "ffmpeg"), str(params["audio"])
    voice = pcm(ffmpeg, name, MODEL_RATE, 1)[0]
    seconds = voice.size / MODEL_RATE
    if seconds > MAX_S:
        raise Failure(f"the sound is {seconds:.0f} s: one call marks up to {MAX_S:.0f} s; cut it with audio.process first")
    if seconds < 1.0:
        raise Failure(f"the sound is {seconds:.2f} s: the detector needs at least 1 s")
    embed, detect = _models(models)
    OUT.mkdir(parents=True, exist_ok=True)
    if mode == "read":
        report = {"op": "audio.watermark", "mode": "read", "seconds": round(seconds, 3), **_read(ffmpeg, name, detect),
                  "note": "found false means not read, never proof that the sound was not marked"}
        (OUT / "watermark.json").write_text(json.dumps(report, indent=1) + "\n")
        return {"found": report["found"], "message": report["message"]}
    full = pcm(ffmpeg, name, RATE)
    mark16 = np.asarray(embed(voice, bits), dtype="float32").reshape(-1)[:voice.size] * float(strength)
    added = resample(ffmpeg, mark16, MODEL_RATE, RATE, full.shape[1])
    marked = full + added[None, :]
    write_wav(OUT / "marked.wav", marked, RATE)
    level = lambda x: float(np.sqrt((x ** 2).mean()))  # noqa: E731
    with tempfile.TemporaryDirectory() as scratch:
        mp3 = str(Path(scratch) / "marked.mp3")
        encoded = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-y", "-i", str(OUT / "marked.wav"), "-b:a", "64k",
                                  mp3], capture_output=True, check=False)
        read_back = {"as_written": _read(ffmpeg, str(OUT / "marked.wav"), detect)}
        if encoded.returncode == 0:
            read_back["mp3_64k"] = _read(ffmpeg, mp3, detect)
    want = _number(bits)
    survives = [k for k, v in read_back.items() if v["found"] and v["message"] == want]
    report = {"op": "audio.watermark", "mode": "mark", "message": want, "bits": "".join(map(str, bits)),
              "strength": float(strength), "seconds": round(seconds, 3), "rate": RATE, "channels": int(full.shape[0]),
              "snr_db": round(_db(level(full)) - _db(level(added)), 2), "read_back": read_back, "survives": survives,
              "file": "out/marked.wav (24-bit)", "weights": [WEIGHTS]}
    (OUT / "watermark.json").write_text(json.dumps(report, indent=1) + "\n")
    if "as_written" not in survives:
        raise Failure(f"the mark did not read back from the written file ({read_back['as_written']}): raise strength, "
                      "or mark a longer stretch of speech")
    return {"message": want, "snr_db": report["snr_db"], "survives": survives}
