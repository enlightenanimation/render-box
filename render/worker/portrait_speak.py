"""``video.portrait_speak``: one still or painted face that speaks a recorded line, from the sound alone.

The model is Ampixa talkinghead (Apache-2.0 code and weights), a small student of Ant Group's Ditto (Apache-2.0)
that reuses LivePortrait's networks and weights (MIT), S2G-MDDiffusion and rotary-embedding-torch code (MIT), the
ConvNeXt-V2 architecture (MIT code, none of its non-commercial ImageNet weights) and MediaPipe's face landmarker
(Apache-2.0); it loads no InsightFace model. It is called as ``Avatar(source, renderer="full",
network_backend="torch").speak(audio, out, seed=...)``, its PyTorch full-quality tier. Its weights (0.25 GB for that
tier) are the weight set ``talkinghead`` (``images/weights/talkinghead.json``), pulled on demand and handed to the
package through its own ``AMPIXA_TH_WEIGHTS`` folder switch, so the package never downloads anything itself.

Nothing speaks without the consent record (``consent_record.py``): the right to the face (the person pictured agrees,
or the picture is an artwork of no living person), the right to the voice, and a promise not to deceive.

The package writes 25 frames a second and tags the file's ``comment`` as AI-generated; that tag is a label, not a
watermark. Tests replace ``_weights_dir`` and ``_render`` with fakes: no model loads there.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import time
import wave
from pathlib import Path
from typing import Any, Mapping

WEIGHTS = "talkinghead"
WEIGHTS_REVISION = "4b65dd2b5df7c69264302a086d09dd999f26a185"
PACKAGE = "ampixa-talkinghead 0.1.0 @ Ampixa/talkinghead 973b8d41c6bdc8f464608cd76da53d8da4c2dbbe"
WEIGHTS_ENV = "AMPIXA_TH_WEIGHTS"
ROLES = ("face_rights", "voice_rights", "non_deceptive")
STILLS = (".png", ".jpg", ".jpeg", ".webp")
AUDIO_MIN_S = 0.5
AUDIO_MAX_S = 120.0
FPS = 25
SEED_MAX = 2 ** 31 - 1
OUTPUTS = ("out/speaking.mp4", "out/report.json")
#: The largest step above the clip's median step that still reads as steady (video.portrait_animate's limit).
FLICKER_MAX_LEVELS = 2.0
#: What the caller measures next, with the engine's own measures: this module scores nothing itself.
CHECKS = (
    {"op": "face.readback", "compare": "out/speaking.mp4 against the line's sound",
     "pass": "the mouth follows the sound (read r and the lag) and the lips close on p, b and m"},
    {"op": "video.face_match", "compare": "out/speaking.mp4 against the still", "pass": "the face stays the still's"},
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


def _render(folder: Path, source: Path, audio: Path, out: Path, seed: int, head_motion: float) -> None:
    """The package's own call, on the weights in ``folder`` only."""
    os.environ[WEIGHTS_ENV] = str(folder)
    try:
        from ampixa_talkinghead import Avatar  # noqa: PLC0415
    except ImportError as missing:
        raise Absent(f"this image does not carry ampixa-talkinghead: {missing}") from None
    try:
        avatar = Avatar(str(source), renderer="full", network_backend="torch")
    except ValueError as no_face:                      # the package's "no usable frontal face found"
        raise Failure(f"NO_FACE: {str(no_face)[:200]}") from None
    avatar.speak(str(audio), str(out), head_motion=head_motion, seed=seed)


def flicker(tools: Mapping[str, str], video: Path) -> dict[str, Any]:
    """The made clip read back as grey frames 64 pixels across: each neighbouring pair's mean brightness step. A
    speaking head moves smoothly, so a step far above the clip's own median is a flicker; ``steady`` holds when no
    step is more than 2 levels above that median (video.portrait_animate's limit)."""
    import numpy as np  # noqa: PLC0415

    done = subprocess.run([tools.get("ffmpeg", "ffmpeg"), "-v", "error", "-i", str(video), "-vf",
                           "scale=64:48,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    if done.returncode:
        return {"pairs": 0, "steady": None, "error": done.stderr.decode(errors="replace").strip()[:200]}
    frames = np.frombuffer(done.stdout, np.uint8)
    frames = frames[: frames.size // (64 * 48) * 64 * 48].reshape(-1, 48, 64).astype(np.float32)
    if len(frames) < 3:
        return {"pairs": max(0, len(frames) - 1), "steady": None}
    steps = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))
    median, spike = float(np.median(steps)), float(steps.max() - np.median(steps))
    return {"pairs": int(len(steps)), "median_step_levels": round(median, 3), "max_step_levels": round(float(steps.max()), 3),
            "spike_levels": round(spike, 3), "steady": spike <= FLICKER_MAX_LEVELS}


def _wav_seconds(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as reader:
            return reader.getnframes() / float(reader.getframerate())
    except (wave.Error, EOFError, OSError, ZeroDivisionError):
        raise Refusal("params.audio is not a PCM .wav: convert it with audio.process first") from None


def _number(params: Mapping[str, Any], key: str, default: float, low: float, high: float) -> float:
    value = params.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise Refusal(f"params.{key} is a number from {low:g} to {high:g}")
    return value


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def speak(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = sorted(set(params) - {"source", "audio", "consent", "head_motion", "seed"})
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not read by video.portrait_speak")
    started = time.monotonic()
    source, audio = Path(str(params.get("source") or "")), Path(str(params.get("audio") or ""))
    for key, path in (("source", source), ("audio", audio)):
        if not path.is_file():
            raise Refusal(f"params.{key} is not in the working folder")
    if source.suffix.lower() not in STILLS:
        raise Refusal(f"params.source is a still ({', '.join(STILLS)})")
    seconds = _wav_seconds(audio)
    if not AUDIO_MIN_S <= seconds <= AUDIO_MAX_S:
        raise Refusal(f"params.audio is {AUDIO_MIN_S:g} to {AUDIO_MAX_S:g} s of one voice (it is {seconds:.1f} s): "
                      "cut a longer line at its pauses")
    head_motion = float(_number(params, "head_motion", 1.0, 0.0, 1.5))
    seed = int(_number(params, "seed", 1, 0, SEED_MAX))
    consent = _consent()
    try:                                                    # before any weight is pulled or any model loads
        granted = consent.check(params.get("consent"), {"source": source, "audio": audio}, ROLES)
    except consent.ConsentRefusal as refused:
        raise Refusal(str(refused)) from None
    try:
        folder = Path(_weights_dir(WEIGHTS))
    except Exception as unavailable:  # noqa: BLE001  the mechanism's own class, or the mechanism itself absent
        if type(unavailable).__name__ in ("WeightsUnavailable", "FileNotFoundError", "ModuleNotFoundError", "ImportError"):
            raise WeightsMissing(WEIGHTS) from None
        raise
    out = Path("out")
    out.mkdir(parents=True, exist_ok=True)
    video = out / "speaking.mp4"
    _render(folder, source, audio, video, seed, head_motion)
    if not video.is_file() or video.stat().st_size == 0:
        raise Failure("the model wrote no video")
    report = {"op": "video.portrait_speak", "model": "Ampixa talkinghead (full tier)", "licence": "Apache-2.0",
              "package": PACKAGE, "weights": {"set": WEIGHTS, "revision": WEIGHTS_REVISION},
              "source": {"sha256": granted["inputs"]["source"]},
              "audio": {"seconds": round(seconds, 3), "sha256": granted["inputs"]["audio"]},
              "video": {"file": "out/speaking.mp4", "fps": FPS, "expected_frames": round(seconds * FPS),
                        "bytes": video.stat().st_size, "sha256": _sha256(video)},
              "flicker": flicker(tools, video),
              "head_motion": head_motion, "seed": seed,
              "consent": {k: granted[k] for k in ("schema", "sha256", "project", "roles")},
              "label": {"watermark": False, "note": "the file's comment tag says AI-generated; it is easy to strip, so "
                        "label the published piece as machine-made"},
              "checks": list(CHECKS), "seconds_total": round(time.monotonic() - started, 3)}
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return {"audio_seconds": round(seconds, 3), "expected_frames": report["video"]["expected_frames"]}
