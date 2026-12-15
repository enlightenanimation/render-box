"""``audio.voice_clone``: new English text spoken in a consenting person's own voice, from a short sample of it.

The model is Chatterbox Nano (Resemble AI; MIT code, MIT weights, 1.94 GB), loaded through the package's own
``ChatterboxTurboTTS.from_local(folder, device, nano=True)`` (chatterbox ``ab55923c``). Its weights are never in the
image: they are the weight set ``chatterbox-nano`` (``images/weights/chatterbox-nano.json``), pulled onto the machine
the first time a call needs them. The package marks every take with Resemble's Perth watermark inside ``generate``; this
module reads the mark back and refuses to deliver a take that does not carry it.

Nothing is cloned without the consent record (``consent_record.py``): the voice's owner, the right to the words and a
promise not to deceive, bound by hash to the sample and the text of this call.

``Absent`` is an image without the package; ``WeightsMissing`` a weight set that is not mirrored yet
(``WEIGHTS_NOT_MIRRORED:chatterbox-nano``); ``Refusal`` a call that cannot be run as asked; ``Failure`` a take not
worth delivering. Tests replace ``_weights_dir`` and ``_load`` with fakes: no model loads there.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import time
import wave
from pathlib import Path
from typing import Any, Callable, Mapping

WEIGHTS = "chatterbox-nano"
WEIGHTS_REVISION = "71ccd1d0081b430592cea481f4307e764e07bc64"
PACKAGE = "chatterbox-tts @ resemble-ai/chatterbox ab55923c27757c90cfcc407baa57dc25a7d25217"
ROLES = ("voice_owner", "script_rights", "non_deceptive")
TEXT_MAX = 600                    # characters a call: longer scripts are sent a paragraph at a time
SAMPLE_MIN_S = 5.5                # the model refuses a sample of 5 s or less
SAMPLE_MAX_S = 30.0
SEED_MAX = 2 ** 31 - 1
OUTPUTS = ("out/voice.wav", "out/report.json")
WATERMARK = "Perth implicit watermark (Resemble AI, MIT)"
#: What the caller measures next, with the engine's own measures: this module scores nothing itself.
CHECKS = (
    {"op": "audio.speaker_match", "compare": "out/voice.wav as subject against the voice sample as reference",
     "pass": "the whole cosine and every 3 s window at or above 0.25"},
    {"op": "audio.line_check", "compare": "out/voice.wav against the text as a one-line script",
     "pass": "word error rate at most 0.1"},
)


class Absent(Exception):
    pass


class Refusal(Exception):
    pass


class Failure(Exception):
    pass


class WeightsMissing(Exception):
    """The weight set named is not on this machine and could not be pulled."""


def _beside(name: str) -> Any:
    """A module beside this file, loaded by path: ``tool_run.py`` loads this file with no package around it."""
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _weights_dir(name: str) -> Any:
    try:
        from . import weights  # noqa: PLC0415
    except ImportError:
        weights = _beside("weights")
    return weights.ensure(name)


def _consent() -> Any:
    try:
        from . import consent_record  # noqa: PLC0415
    except ImportError:
        consent_record = _beside("consent_record")
    return consent_record


def keep_float32(model: Any) -> None:
    """Chatterbox's loudness step multiplies the reference by a NumPy float64 gain, so under NumPy 2 the sample turns
    float64 and its tokenizer's float32 STFT refuses it ("expected scalar type Float but found Double": the farm's
    first L4 call, 14 Dec 2026). The step is kept and its answer handed back as float32."""
    level = model.norm_loudness

    def norm_loudness(wav: Any, sr: int, *args: Any, **kwargs: Any) -> Any:
        out = level(wav, sr, *args, **kwargs)
        return out.astype("float32", copy=False) if getattr(out, "dtype", None) is not None else out

    model.norm_loudness = norm_loudness


def _load(folder: Path) -> Callable[[str, Path, float, int], tuple[int, bytes, bool]]:
    """The model from ``folder``: ``generate(text, sample, temperature, seed)`` gives the rate, 16-bit mono PCM and
    whether the watermark was read back from that PCM."""
    try:
        import torch  # noqa: PLC0415
        from chatterbox.tts_turbo import ChatterboxTurboTTS  # noqa: PLC0415
    except ImportError as missing:
        raise Absent(f"this image does not carry chatterbox-tts: {missing}") from None
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = ChatterboxTurboTTS.from_local(folder, device=device, nano=True)
    keep_float32(model)
    if getattr(model, "model_label", None) != "Nano" or type(model.watermarker).__name__ != "PerthImplicitWatermarker":
        raise Failure("the package did not load Nano with its Perth watermarker")

    def generate(text: str, sample: Path, temperature: float, seed: int) -> tuple[int, bytes, bool]:
        torch.manual_seed(seed)
        with torch.inference_mode():
            samples = model.generate(text, audio_prompt_path=str(sample), temperature=temperature)
        if samples.ndim != 2 or samples.size(0) != 1 or samples.numel() < 1 or not torch.isfinite(samples).all():
            raise Failure("the model returned no usable mono audio")
        pcm = (samples[0].clamp(-1, 1) * 32767).round().to(torch.int16).cpu().numpy().astype("<i2", copy=False)
        mark = model.watermarker.get_watermark(pcm.astype("float32") / 32768.0, sample_rate=model.sr)
        return int(model.sr), pcm.tobytes(), float(mark) >= 0.5

    return generate


def _wav_seconds(path: Path, key: str) -> float:
    try:
        with wave.open(str(path), "rb") as reader:
            return reader.getnframes() / float(reader.getframerate())
    except (wave.Error, EOFError, OSError, ZeroDivisionError):
        raise Refusal(f"params.{key} is not a PCM .wav: convert it with audio.process first") from None


def _number(params: Mapping[str, Any], key: str, default: float, low: float, high: float) -> float:
    value = params.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise Refusal(f"params.{key} is a number from {low:g} to {high:g}")
    return value


def clone(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = sorted(set(params) - {"text", "voice", "consent", "temperature", "seed"})
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not read by audio.voice_clone")
    started = time.monotonic()
    text_path, sample = Path(str(params.get("text") or "")), Path(str(params.get("voice") or ""))
    for key, path in (("text", text_path), ("voice", sample)):
        if not path.is_file():
            raise Refusal(f"params.{key} is not in the working folder")
    text = " ".join(text_path.read_text(encoding="utf-8", errors="replace").split())
    if not 1 <= len(text) <= TEXT_MAX:
        raise Refusal(f"params.text holds 1 to {TEXT_MAX} characters of English: send a longer script a paragraph at a time")
    seconds = _wav_seconds(sample, "voice")
    if not SAMPLE_MIN_S <= seconds <= SAMPLE_MAX_S:
        raise Refusal(f"params.voice is {SAMPLE_MIN_S:g} to {SAMPLE_MAX_S:g} s of the one voice (it is {seconds:.1f} s)")
    temperature = float(_number(params, "temperature", 0.8, 0.05, 2.0))
    seed = int(_number(params, "seed", 0, 0, SEED_MAX))
    consent = _consent()
    try:                                                    # before any weight is pulled or any model loads
        granted = consent.check(params.get("consent"), {"voice": sample, "text": text_path}, ROLES)
    except consent.ConsentRefusal as refused:
        raise Refusal(str(refused)) from None
    try:
        folder = Path(_weights_dir(WEIGHTS))
    except Exception as unavailable:  # noqa: BLE001  the mechanism's own class, or the mechanism itself absent
        if type(unavailable).__name__ in ("WeightsUnavailable", "FileNotFoundError", "ModuleNotFoundError", "ImportError"):
            raise WeightsMissing(WEIGHTS) from None
        raise
    rate, pcm, marked = _load(folder)(text, sample, temperature, seed)
    if not pcm or rate <= 0:
        raise Failure("the model returned no audio")
    if not marked:
        raise Failure("WATERMARK_MISSING: the take does not carry the model's watermark, so it is not delivered")
    out = Path("out")
    out.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out / "voice.wav"), "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(rate)
        writer.writeframes(pcm)
    take_s = round(len(pcm) / 2 / rate, 3)
    report = {"op": "audio.voice_clone", "model": "Chatterbox Nano", "licence": "MIT", "package": PACKAGE,
              "weights": {"set": WEIGHTS, "revision": WEIGHTS_REVISION},
              "text": {"characters": len(text), "sha256": granted["inputs"]["text"]},
              "voice": {"seconds": round(seconds, 3), "sha256": granted["inputs"]["voice"]},
              "take": {"file": "out/voice.wav", "seconds": take_s, "rate": rate, "channels": 1, "bit_depth": 16,
                       "sha256": hashlib.sha256((out / "voice.wav").read_bytes()).hexdigest()},
              "temperature": temperature, "seed": seed,
              "consent": {k: granted[k] for k in ("schema", "sha256", "project", "roles")},
              "watermark": {"method": WATERMARK, "detected": True,
                            "note": "inaudible; keep it, and label the published piece as machine-made"},
              "checks": list(CHECKS), "seconds_total": round(time.monotonic() - started, 3)}
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return {"take_seconds": take_s, "watermark_detected": True}
