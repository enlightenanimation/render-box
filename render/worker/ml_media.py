#!/usr/bin/env python3
"""The GPU-class ML ops of one worker: speech to a direction, lip sync, a still face driven by a performance, a learned
grade, relighting, smoother motion and upscaling.

``python -I ml_media.py <verb> <spec json>`` runs one verb in ``/work/scratch`` with the interpreter the image's record
names ``python.mlg`` (PyTorch with CUDA, which also runs on a CPU machine). The spec is ``{params, inputs, room,
tools: {ffmpeg, ffprobe, models, seedvr2, da3, liveportrait, blender}, codec}``; outputs go under ``out/``. Every verb picks the GPU when PyTorch
sees one and the CPU otherwise; ``upscale`` needs the GPU. A verb that cannot finish prints ``TOOL_FAILED <reason>`` and
exits 1. No verb uses the network: the weights are in the image at pinned revisions (``images/ml/models.txt``).

- ``speak``: Qwen3-TTS 1.7B (Apache-2.0), CustomVoice (nine preset voices) or VoiceDesign (a voice in words).
- ``direct``: the same model performing a ``studio.direction.v1`` phrase by phrase, each word shaped to its plan with
  librosa and heard back with whisper.cpp (``voice_direction.py``).
- ``lip_sync``: MuseTalk 1.5 (MIT) with sd-vae-ft-mse (MIT) and Whisper tiny (Apache-2.0) on MediaPipe's face
  landmarks. The published MuseTalk crop and blend use a face finder and a face parser this image does not carry, so
  the crop and the matte here come from the landmarks.
- ``portrait_animate``: LivePortrait (MIT), its human code and weights, driving a still face with a performance clip;
  faces are found with YuNet (MIT) in place of InsightFace, whose face models are non-commercial.
- ``grade_match``: ModFlows (MIT), its colour flow sampled into a 33-point LUT, so the grade stays editable.
- ``relight``: Depth Anything V2 Small (Apache-2.0), normals from its depth, one directional light.
- ``interpolate``: FILM (Apache-2.0). ``upscale``: SeedVR2 3B (Apache-2.0).
- ``geometry``: Depth Anything 3 Base with Metric Video Depth Anything Small (both Apache-2.0) on a still: metric depth,
  normals and the camera's field of view.
- ``lift_to_splat``: a still and its depth (``geometry``'s, or Depth Anything V2 Small's scaled by the caller) as
  Gaussian splats, ported from WorldGen's ``convert_rgbd_to_gs`` (Apache-2.0). It loads PyTorch only for the fallback.
- ``mocap``: MoCapAnything V2 (MIT) on a filmed body, with DINOv2-L (Apache-2.0) and the image's BiRefNet lite matte
  (MIT), checked against MediaPipe's body landmarks, optionally put on a figure in Blender (``mocap.py``).
- ``from_audio``: NVIDIA Audio2Face-3D v3.0 (NVIDIA Open Model License) on ONNX Runtime, with the SDK's pre and post
  processing and blendshape solve re-implemented in NumPy from the MIT-licensed Audio2Face-3D SDK. It uses no PyTorch.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping, Sequence

OUT = Path("out")
#: The face oval of MediaPipe's 478 landmarks, in order around the face.
OVAL = (10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149,
        150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109)
#: The two landmarks whose mean is the crop's middle row (MuseTalk's nose-bridge point), the chin and the nose's base.
BRIDGE, CHIN, NOSE_BASE = (5, 195), 152, 2
#: The correlation of the mouth's opening with the line's loudness at which the report raises no warning.
FOLLOWS = 0.4
#: MuseTalk saw faces at ordinary exposure: a darker crop is lifted by this much at most, the same for the whole shot,
#: and the generated mouth is put back by the same factor.
FACE_LEVEL, MAX_GAIN = 115.0, 4.0
MAX_LINES, MAX_TEXT, MAX_DIRECTION = 20, 1000, 500
#: The speech models write 12.5 steps a second of sound and sometimes never end: a line gets its length's worth and no more.
STEPS_A_SECOND, SLOWEST_CHARS_A_SECOND, SPARE_S = 12.5, 5.0, 8.0
SPEAKERS = ("aiden", "dylan", "eric", "ono_anna", "ryan", "serena", "sohee", "uncle_fu", "vivian")
#: The most frames one call holds decoded (1080p BGR is 6.2 MB a frame).
MAX_RAW_BYTES = 24 << 30
#: Every input FFmpeg or ffprobe opens is a local file: a playlist among the inputs reaches no network.
LOCAL = ("-protocol_whitelist", "file,pipe")


class MlFailure(Exception):
    """A verb's plain reason."""


def fail(reason: str) -> None:
    raise MlFailure(reason)


def consent_gate(params: Mapping[str, Any], names: tuple[str, ...], kind: str) -> dict[str, Any]:
    """The call's consent record (``consent_record.py``), checked before any model loads; what the report keeps."""
    import importlib.util  # noqa: PLC0415

    found = importlib.util.spec_from_file_location("consent_record", Path(__file__).with_name("consent_record.py"))
    record = importlib.util.module_from_spec(found)
    found.loader.exec_module(record)
    try:
        return record.gate(params, names, getattr(record, kind))
    except record.ConsentRefusal as refused:
        raise MlFailure(str(refused)) from None


# -- media ---------------------------------------------------------------------------------------------------------

def ratio(text: Any) -> float:
    """``30000/1001`` as a number, 0 when it is not one."""
    n, _, d = str(text or "").partition("/")
    try:
        return float(n) / float(d or 1)
    except (ValueError, ZeroDivisionError):
        return 0.0


class Clip:
    """One video input as it is shown: its upright size (even in both directions, as the encoders need), one steady
    rational frame rate, its colour matrix and the codec of its sound. A clip of uneven timing is read at its average
    rate, so it keeps its length and its sync."""

    def __init__(self, tools: Mapping[str, str], path: str) -> None:
        self.tools, self.path = tools, path
        probe = subprocess.run([tools["ffprobe"], "-v", "error", *LOCAL, "-show_entries",
                                "stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,color_space:"
                                "stream_side_data=rotation:stream_tags=rotate", "-of", "json", path],
                               capture_output=True, text=True)
        if probe.returncode:
            fail(f"{path} is not a readable clip: {probe.stderr.strip()[:200]}")
        streams = json.loads(probe.stdout).get("streams") or []
        pictures = [s for s in streams if s.get("codec_type") == "video" and s.get("width")]
        if not pictures:
            fail(f"{path} has no video stream")
        s = pictures[0]
        turned = [d["rotation"] for d in s.get("side_data_list") or [] if "rotation" in d] or [(s.get("tags") or {}).get("rotate", 0)]
        sideways = round(float(turned[0])) % 180 != 0   # ffmpeg turns the picture upright while it decodes
        width, height = (int(s["height"]), int(s["width"])) if sideways else (int(s["width"]), int(s["height"]))
        self.width, self.height = width // 2 * 2, height // 2 * 2
        base, average = ratio(s.get("r_frame_rate")), ratio(s.get("avg_frame_rate"))
        exact = 1 <= base <= 240 and (not average or abs(base - average) <= 0.02 * average)
        self.rate = str(s.get("r_frame_rate") if exact else s.get("avg_frame_rate"))
        self.fps = ratio(self.rate)
        if not 1 <= self.fps <= 240:
            fail(f"{path} has no usable frame rate")
        tagged = s.get("color_space")
        self.matrix = tagged if tagged in ("bt709", "smpte170m", "bt470bg", "bt2020nc") else \
            ("bt709" if min(width, height) >= 720 else "smpte170m")
        self.sound = next((str(x.get("codec_name")) for x in streams if x.get("codec_type") == "audio"), None)

    def decode(self, limit: int | None, more: str = "") -> list[str]:
        """FFmpeg's input and filter arguments for the first ``limit`` frames, upright, even and at the steady rate."""
        return ["-i", self.path, "-map", "0:v:0", "-vf", f"crop={self.width}:{self.height}:0:0{more}",
                "-fps_mode", "cfr", "-r", self.rate, *(["-frames:v", str(limit)] if limit else [])]

    def frames(self, limit: int | None = None) -> Iterator[Any]:
        """The frames as BGR arrays, in order."""
        import numpy as np  # noqa: PLC0415

        argv = [self.tools["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, *self.decode(
            limit, f",scale=in_color_matrix={self.matrix}:flags=accurate_rnd+full_chroma_int"), "-f", "rawvideo",
            "-pix_fmt", "bgr24", "-"]
        size = self.width * self.height * 3
        with tempfile.TemporaryFile() as said, subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=said) as proc:
            while True:
                raw = proc.stdout.read(size)
                if len(raw) < size:
                    break
                yield np.frombuffer(raw, np.uint8).reshape(self.height, self.width, 3).copy()
            proc.wait()
            if proc.returncode:
                said.seek(0)
                fail(f"{self.path} stopped decoding: {said.read(400).decode(errors='replace').strip()[:200]}")

    def load(self, limit: int) -> list[Any]:
        """At most ``limit`` frames held in memory."""
        if limit * self.width * self.height * 3 > MAX_RAW_BYTES:
            fail(f"{limit} frames of {self.width}x{self.height} are too many to hold: lower max_frames or cut the shot")
        frames = list(self.frames(limit))
        if not frames:
            fail(f"{self.path} has no frames")
        return frames


class Writer:
    """Raw BGR frames encoded as ``path`` in the call's video codec, the source's matrix and rate, with ``audio`` cut or
    padded with silence to the picture's length."""

    def __init__(self, spec: Mapping[str, Any], path: Path, width: int, height: int, rate: str, matrix: str,
                 audio: str | None = None) -> None:
        codec = spec.get("codec") or "h264"
        video = ["-c:v", "libx264", "-crf", "14", "-preset", "medium"] if codec == "h264" else \
            ["-c:v", "libvpx-vp9", "-crf", "20", "-b:v", "0", "-row-mt", "1"]
        sound = [] if audio is None else [*LOCAL, "-i", audio, "-map", "0:v", "-map", "1:a:0", "-af", "apad", "-shortest",
                                          *(["-c:a", "aac", "-b:a", "256k"] if codec == "h264" else
                                            ["-c:a", "libopus", "-b:a", "192k"])]
        self.said = tempfile.TemporaryFile()
        self.proc = subprocess.Popen(
            [spec["tools"]["ffmpeg"], "-nostdin", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s",
             f"{width}x{height}", "-r", rate, "-i", "-", *sound, "-vf",
             f"scale=out_color_matrix={matrix}:out_range=tv:flags=accurate_rnd+full_chroma_int", "-colorspace", matrix,
             "-color_range", "tv", *(["-color_primaries", "bt709", "-color_trc", "bt709"] if matrix == "bt709" else []),
             *video, "-pix_fmt", "yuv420p", *(["-movflags", "+faststart"] if codec == "h264" else []), str(path)],
            stdin=subprocess.PIPE, stderr=self.said)
        self.path = path

    def put(self, frame: Any) -> None:
        try:
            self.proc.stdin.write(frame.tobytes())
        except BrokenPipeError:
            self.close()

    def close(self) -> None:
        try:
            self.proc.stdin.close()
        except BrokenPipeError:
            pass
        if self.proc.wait():
            self.said.seek(0)
            fail(f"{self.path} could not be encoded: {self.said.read(600).decode(errors='replace').strip()[:300]}")


def video_name(spec: Mapping[str, Any], stem: str) -> Path:
    return OUT / f"{stem}.{'mp4' if (spec.get('codec') or 'h264') == 'h264' else 'webm'}"


def device() -> str:
    import torch  # noqa: PLC0415

    return "cuda" if torch.cuda.is_available() else "cpu"


def model(spec: Mapping[str, Any], name: str) -> str:
    path = Path(spec["tools"]["models"]) / name
    if not path.exists():
        fail(f"this image does not carry the model {name}")
    return str(path)


def report(doc: Mapping[str, Any], started: float, ran_on: str | None = None) -> None:
    """``out/report.json`` without a clock (the call stays cacheable); the seconds go to the log. A verb that does not
    use PyTorch names the device it ran on, so reporting it loads no PyTorch."""
    (OUT / "report.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"device": ran_on or device(), "work_s": round(time.time() - started, 2)}), flush=True)


class Flicker:
    """Brightness change between neighbouring frames, source against output, read over about 64 blocks across: how much
    a frame-by-frame repair adds flicker. The limits match the shared clip helper's (worker/video_region_fix.py)."""

    MAX, LEVELS = 1.5, 1.0

    def __init__(self) -> None:
        self.before: tuple[Any, Any] | None = None
        self.sums, self.pairs = [0.0, 0.0], 0

    @staticmethod
    def small(frame: Any) -> Any:
        """A BGR frame's brightness averaged over square blocks, about 64 blocks across."""
        import numpy as np  # noqa: PLC0415

        grey = np.asarray(frame, np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)
        side = max(1, grey.shape[1] // 64)
        h, w = grey.shape[0] // side * side, grey.shape[1] // side * side
        return grey[:h, :w].reshape(h // side, side, w // side, side).mean(axis=(1, 3))

    def add(self, source: Any, output: Any) -> None:
        s, o = self.small(source), self.small(output)
        if self.before is not None:
            ps, po = self.before
            self.sums[0] += float(abs(s - ps).mean())
            self.sums[1] += float(abs(o - po).mean())
            self.pairs += 1
        self.before = (s, o)

    def report(self) -> dict[str, Any]:
        if not self.pairs:
            return {"frame_pairs": 0, "steady": None, "note": "fewer than two frames"}
        src, out = (v / self.pairs for v in self.sums)
        return {"frame_pairs": self.pairs, "source": round(src, 4), "output": round(out, 4),
                "output_over_source": None if src < 1e-6 else round(out / src, 4),
                "steady": bool(out <= max(self.MAX * src, src + self.LEVELS)),
                "limits": {"output_over_source_max": self.MAX, "or_added_levels_max": self.LEVELS},
                "note": "mean absolute brightness change between neighbouring frames, averaged over about 64 blocks across, in "
                        "8-bit levels; the limits are design values, not measured on filmed clips"}


# -- speak -----------------------------------------------------------------------------------------------------------

def script(path: str) -> list[dict[str, Any]]:
    """The script's lines: ``{"lines": [{"text", "direction"?, "voice"? or "design"?, "seed"?}]}``."""
    try:
        doc = json.loads(Path(path).read_text("utf-8"))
    except (OSError, ValueError) as error:
        fail(f"the script is not JSON: {str(error)[:120]}")
    lines = doc.get("lines") if isinstance(doc, dict) else None
    if not isinstance(lines, list) or not 1 <= len(lines) <= MAX_LINES:
        fail(f'the script is {{"lines": [...]}} with 1 to {MAX_LINES} lines')
    for k, line in enumerate(lines, start=1):
        if not isinstance(line, dict) or set(line) - {"text", "direction", "voice", "design", "seed"}:
            fail(f"line {k} holds text, direction, voice or design, and seed")
        if not isinstance(line.get("text"), str) or not 1 <= len(line["text"].strip()) <= MAX_TEXT:
            fail(f"line {k} needs text of 1 to {MAX_TEXT} characters")
        for key in ("direction", "design"):
            if not isinstance(line.get(key, ""), str) or len(line.get(key, "")) > MAX_DIRECTION:
                fail(f"line {k}'s {key} is at most {MAX_DIRECTION} characters")
        if "voice" in line and line["voice"] not in SPEAKERS:
            fail(f"line {k}'s voice is one of {', '.join(SPEAKERS)}")
        if "voice" in line and "design" in line:
            fail(f"line {k} names a preset voice or a designed one, not both")
        if "seed" in line and (not isinstance(line["seed"], int) or isinstance(line["seed"], bool)
                               or not 0 <= line["seed"] < 1 << 31):
            fail(f"line {k}'s seed is a whole number from 0 to 2147483647")
    return lines


def most_steps(text: str) -> int:
    """The steps a line may take: read at the slowest pace (a character of Chinese, Japanese or Korean is a third of a
    second), and some seconds for pauses."""
    wide = sum(ord(c) > 0x2E7F for c in text)
    return math.ceil(STEPS_A_SECOND * ((len(text) - wide) / SLOWEST_CHARS_A_SECOND + wide / 3 + SPARE_S))


class Voices:
    """Qwen3-TTS's two models, each loaded on first use: CustomVoice for a preset voice, VoiceDesign for one in words."""

    def __init__(self, spec: Mapping[str, Any], language: str) -> None:
        import torch  # noqa: PLC0415

        if device() == "cpu":
            torch.set_num_threads(os.cpu_count() or 8)
        self.spec, self.language, self.held = spec, language, {}
        # A CPU without its own bfloat16 arithmetic (the t2d machines) takes 45 s a second of speech in it.
        self.precision = torch.bfloat16 if device() == "cuda" else torch.float32

    def say(self, line: Mapping[str, Any], text: str, direction: str) -> tuple[Any, int, str, int]:
        """One performance of ``text`` by ``line``'s voice to ``direction``: (samples, rate, model name, step cap)."""
        from qwen_tts import Qwen3TTSModel  # noqa: PLC0415

        design = (line.get("design") or "").strip()
        name = "qwen3-tts-voicedesign" if design else "qwen3-tts-customvoice"
        if name not in self.held:
            self.held[name] = Qwen3TTSModel.from_pretrained(model(self.spec, name), device_map=device(),
                                                            dtype=self.precision, attn_implementation="sdpa")
        most = most_steps(text)
        if design:
            wavs, rate = self.held[name].generate_voice_design(text=text, language=self.language, max_new_tokens=most,
                                                               instruct=f"{design} {direction}".strip())
        else:
            wavs, rate = self.held[name].generate_custom_voice(
                text=text, language=self.language, speaker=line.get("voice", "ryan"), max_new_tokens=most,
                **({"instruct": direction} if direction else {}))
        return wavs[0], rate, name, most


def to_take(spec: Mapping[str, Any], samples: Any, rate: int, raw: Path, wav: Path) -> None:
    """The model's samples as a 48 kHz mono 24-bit WAV."""
    import soundfile  # noqa: PLC0415

    soundfile.write(raw, samples, rate, subtype="FLOAT")
    done = subprocess.run([spec["tools"]["ffmpeg"], "-nostdin", "-v", "error", "-n", "-i", str(raw), "-ac", "1",
                           "-ar", "48000", "-c:a", "pcm_s24le", str(wav)], capture_output=True, text=True)
    if done.returncode:
        fail(f"a take could not be written: {done.stderr.strip()[:200]}")


def speak(spec: Mapping[str, Any]) -> None:
    import torch  # noqa: PLC0415

    p, started = spec["params"], time.time()
    lines = script(p["script"])
    takes, seed, language = int(p.get("takes", 1)), int(p.get("seed", 0)), str(p.get("language", "English"))
    if len(lines) * takes > int(spec["room"]) - 1:
        fail(f"{len(lines)} lines of {takes} takes are more files than one call writes: send fewer lines or takes")
    voices = Voices(spec, language)
    rows = []
    for k, line in enumerate(lines, start=1):
        design, direction = line.get("design", "").strip(), line.get("direction", "").strip()
        for take in range(1, takes + 1):
            drawn = int(line.get("seed", seed + k - 1)) + take - 1
            torch.manual_seed(drawn)
            samples, rate, name, most = voices.say(line, line["text"], direction)
            wav = OUT / f"line_{k:02d}_take_{take:02d}.wav"
            to_take(spec, samples, rate, Path(f"raw_{k:02d}_{take:02d}.wav"), wav)
            rows.append({"line": k, "take": take, "file": str(wav), "seed": drawn, "seconds": round(len(samples) / rate, 3),
                         "ran_on": len(samples) / rate >= 0.98 * most / STEPS_A_SECOND,
                         "voice": None if design else line.get("voice", "ryan"), "design": design, "direction": direction,
                         "text": line["text"], "model": name})
    report({"op": "audio.speak", "takes": rows, "sample_rate": 48000, "model_rate": rate, "language": language,
            "note": "a synthetic voice; nothing checks the words: read each take back with audio.transcribe. A take that "
                    "ran_on never ended by itself: take another seed"}, started)


# -- direct: a direction performed word by word ---------------------------------------------------------------------

def voice_direction() -> Any:
    """``voice_direction.py`` beside this file, loaded by path (``-I`` keeps this folder off ``sys.path``)."""
    import importlib.util  # noqa: PLC0415

    found = importlib.util.spec_from_file_location("voice_direction", Path(__file__).with_name("voice_direction.py"))
    module = importlib.util.module_from_spec(found)
    sys.modules[found.name] = module
    found.loader.exec_module(module)
    return module


def median_f0(samples: Any, rate: int) -> float | None:
    """A word's median pitch in Hz over its voiced frames (librosa's YIN), None when too little of it is voiced."""
    import librosa  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    if len(samples) < 2048:
        return None
    f0 = librosa.yin(np.asarray(samples, np.float32), fmin=60, fmax=500, sr=rate, frame_length=2048)
    loud = librosa.feature.rms(y=np.asarray(samples, np.float32), frame_length=2048, hop_length=512)[0][: len(f0)]
    voiced = f0[: len(loud)][(loud > 0.3 * float(loud.max())) & (f0[: len(loud)] < 490)] if loud.size else []
    return float(np.median(voiced)) if len(voiced) >= 3 else None


def direct(spec: Mapping[str, Any]) -> None:
    """A direction (``studio.direction.v1``, or a timeline's voice clips) performed on Qwen3-TTS, phrase by phrase, each
    word stretched, shifted and lifted to its plan, then heard back (``voice_direction.py``)."""
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    vd = voice_direction()
    try:
        _direct(spec, vd, np, torch)
    except vd.DialogueFailure as failure:
        fail(str(failure))


def _perform(vd: Any, np: Any, plan: Sequence[Mapping[str, Any]], groups: Sequence[Sequence[int]],
             phrase_of: Sequence[int], pieces: Sequence[tuple], line: Mapping[str, Any], rate: int) -> tuple:
    """One line performed from its phrases' raw takes cut at ``pieces``' word starts: ``(voice, onsets, scale,
    shifts)``, each word stretched to its planned length, shifted and lifted (``voice_direction.py``)."""
    join, lead, tail = int(vd.JOIN_S * rate), int(vd.LEAD_S * rate), int(vd.TAIL_S * rate)
    raw_lengths = [e - s for _audio, starts, ends, _span, _words in pieces for s, e in zip(starts, ends)]
    targets = vd.word_targets(plan, raw_lengths)
    pauses = [r["pause_s"] for r in plan]
    fixed = len(groups) * (vd.LEAD_S + vd.TAIL_S)
    scale, _ = vd.slot_scale(sum(targets) + sum(pauses), (line["slot_s"] - fixed) if line["slot_s"] else None)
    targets, pauses = [t * scale for t in targets], [x * scale for x in pauses]
    onsets = vd.placed_onsets(targets, pauses, phrase_of)
    out, shifts = [], []
    for g, idx in enumerate(groups):
        audio, starts, ends, _span, _words = pieces[g]
        first = int(starts[0] * rate)
        # The lead and one join before the first word: the first crossfade spends the join, so the word starts
        # exactly LEAD_S into its phrase, as the plan says.
        body = audio[max(0, first - lead - join): first].astype(np.float32)
        body = np.pad(body, (lead + join - len(body), 0))
        gain_of = lambda r: (r["energy_db"] or 0.0) + vd.EMPHASIS_DB * r["emphasis"]  # noqa: E731
        for j, i in enumerate(idx):
            r = plan[i]
            a, b = int(starts[j] * rate), int(ends[j] * rate)
            size = int(round(targets[i] * rate))
            shift = (r["pitch_st"] or 0.0) + vd.EMPHASIS_ST * r["emphasis"]
            shaped = vd.shape_word(audio[a: b + join], rate, size + join, shift, gain_of(r))
            shifts.append({"i": i, "asked_st": round(shift, 3), "raw_hz": median_f0(audio[a:b], rate),
                           "made_hz": median_f0(shaped[:size], rate)})
            if join and len(body) >= join:   # a crossfade across the join, so no word starts with a click
                ramp = np.linspace(0, 1, join, dtype=np.float32)
                body[-join:] = body[-join:] * (1 - ramp) + shaped[:join] * ramp
                body = np.concatenate([body, shaped[join: size + join]])
            else:
                body = np.concatenate([body, shaped[:size]])
        last = plan[idx[-1]]
        end = int(ends[-1] * rate)
        after = audio[end + join: end + join + tail] * 10 ** (gain_of(last) / 20)
        body = np.concatenate([body[: len(body) - join] if join else body, np.pad(after, (0, tail - len(after)))])
        out.append(body)
        out.append(np.zeros(int(round(pauses[idx[-1]] * rate)), np.float32))
    voice = np.concatenate(out)
    peak = float(np.max(np.abs(voice))) if voice.size else 0.0
    if peak > 0.99:
        voice *= 0.99 / peak
    return voice, onsets, scale, shifts


def _heard(vd: Any, tools: Mapping[str, str], wav: Path, voice: Any, line: Mapping[str, Any],
           onsets: Sequence[tuple[float, float]], fps: int, rate: int) -> tuple:
    """A performed line written to ``wav`` and heard back: ``(heard, checks, quality, facts, length_s)``."""
    vd.write_wav(wav, voice)
    length = round(len(voice) / rate, 4)
    span = vd.voiced_span(vd.envelope(voice))
    heard = vd.heard_speech(tools, wav, span) if span else vd.transcribe(tools, wav, "auto")
    got, got_quality, facts = vd.line_checks(line["text"], heard, fps, planned=[o for o, _ in onsets],
                                             slot=(length, float(line["slot_s"])) if line["slot_s"] else None)
    return heard, got, got_quality, facts, length


def _direct(spec: Mapping[str, Any], vd: Any, np: Any, torch: Any) -> None:
    p, started, tools, rate = spec["params"], time.time(), spec["tools"], vd.RATE
    lines, fps = vd.read_direction(json.loads(Path(p["script"]).read_text("utf-8")))
    if len(lines) + 3 > int(spec["room"]):
        fail(f"{len(lines)} lines and their plan, report and metrics are more files than one call writes")
    language, seed = str(p.get("language", "English")), int(p.get("seed", 0))
    voices = Voices(spec, language)
    planned_lines, report_lines, checks, quality, events = [], [], [], {}, []
    for k, line in enumerate(lines, start=1):
        plan, drawn = vd.word_plan(line), line["seed"] if line["seed"] is not None else seed + k - 1
        groups = vd.phrases(plan)
        phrase_of = [g for g, idx in enumerate(groups) for _ in idx]
        pieces, said = [], []
        for g, idx in enumerate(groups):
            rows = [plan[i] for i in idx]
            words = [r["word"] for r in rows]
            told = vd.instruction(line, rows)
            torch.manual_seed(drawn + g)
            samples, model_rate, name, most = voices.say(line, " ".join(words), told)
            phrase = Path(f"phrase_{k:02d}_{g:02d}.wav")
            to_take(spec, samples, model_rate, Path(f"raw_{k:02d}_{g:02d}.wav"), phrase)
            audio = vd.read_mono(tools, phrase)
            span = vd.voiced_span(vd.envelope(audio))
            if span is None:
                fail(f"line {line['id']}'s phrase {g + 1} came out silent: take another seed")
            starts, source = vd.word_bounds(vd.heard_speech(tools, phrase, span), words, span)
            pieces.append((audio, starts, [*starts[1:], span[1]], span, words))
            said.append({"words": words, "instruction": told, "bounds_from": source, "model": name,
                         "ran_on": len(samples) / model_rate >= 0.98 * most / STEPS_A_SECOND})
        wav = OUT / f"line_{k:02d}.wav"
        voice, onsets, scale, shifts = _perform(vd, np, plan, groups, phrase_of, pieces, line, rate)
        heard, got, got_quality, facts, length = _heard(vd, tools, wav, voice, line, onsets, fps, rate)
        first_p90 = (facts.get("onsets") or {}).get("p90_frames")
        if first_p90 is not None and first_p90 > vd.MAX_ONSET_FRAMES:
            # Once, the words are cut again where they were heard: each heard onset carried back into its phrase's raw
            # take (``vd.heard_in_raw``) gives that take's word starts as the performance showed them, and the take
            # that is heard closer to its plan is kept (11 Dec 2026, film 3's L01 failed 11.91 frames on raw starts
            # whisper.cpp had timed late).
            rows = {r["i"]: r["heard_s"] for r in facts["onsets"]["rows"]}
            recut = []
            for g, idx in enumerate(groups):
                audio, starts, ends, span, words = pieces[g]
                raw = vd.heard_in_raw([rows.get(i) for i in idx], starts, ends, [onsets[i][0] for i in idx],
                                      [onsets[i][1] for i in idx])
                again = vd.recut_starts(raw, words, span)
                recut.append((audio, again, [*again[1:], span[1]], span, words))
            second = _perform(vd, np, plan, groups, phrase_of, recut, line, rate)
            tried = _heard(vd, tools, wav, second[0], line, second[1], fps, rate)
            p90 = (tried[3].get("onsets") or {}).get("p90_frames")
            kept = p90 is not None and p90 < first_p90
            for entry in said:
                entry["recut"] = {"first_p90_frames": first_p90, "recut_p90_frames": p90, "kept": kept}
            if kept:
                voice, onsets, scale, shifts = second
                heard, got, got_quality, facts, length = tried
            else:   # the first take stays: its file is written again over the trial's
                vd.write_wav(wav, voice)
        measured = [abs(12 * math.log2(s["made_hz"] / s["raw_hz"]) - s["asked_st"]) for s in shifts
                    if s["raw_hz"] and s["made_hz"]]
        worst = round(max(measured), 3) if measured else None
        got.append(vd.rr.check("pitch_shift", "warning", "pass" if worst is not None and worst <= vd.SHIFT_WITHIN_ST else "fail",
                               worst if worst is not None else vd.rr.NOT_MEASURED, vd.SHIFT_WITHIN_ST, tool="librosa.yin",
                               reason=None if worst is not None else "no word was voiced enough to read its pitch"))
        for check in got:
            checks.append({**check, "id": f"{check['id']}:{line['id']}"})
        quality.update({f"{key}:{line['id']}": value for key, value in got_quality.items()})
        events.append(vd.rr.event(0, "line.checked", line["id"], {"wer": facts["wer"]["wer"],
                                                                  "onset_p90_frames": (facts.get("onsets") or {}).get("p90_frames")}))
        planned_lines.append({"id": line["id"], "speaker": line["speaker"], "file": str(wav), "length_s": length,
                              "words": line["words"], "onsets_s": [o for o, _ in onsets], "ends_s": [e for _, e in onsets],
                              "scale": round(scale, 4), "slot_s": line["slot_s"], "plan": plan})
        report_lines.append({"id": line["id"], "file": str(wav), "seed": drawn, "seconds": length, "phrases": said,
                             "heard": " ".join(h["word"] for h in heard), **facts, "pitch": shifts})
    (OUT / "plan.json").write_text(json.dumps({"kind": "studio.direction_plan.v1", "fps": fps, "lines": planned_lines},
                                              indent=1) + "\n")
    vd.write_metrics("audio.direct", inputs={p["script"]: vd.sha256_file(p["script"])},
                     thresholds={"max_wer": vd.MAX_WER, "max_onset_frames": vd.MAX_ONSET_FRAMES, "fps": fps,
                                 "pitch_within_st": vd.SHIFT_WITHIN_ST, "slot_frames": 1},
                     checks=checks, quality=quality, events=events)
    report({"op": "audio.direct", "lines": report_lines, "controls": vd.CONTROLS, "sample_rate": rate,
            "language": language, "note": "a synthetic voice to a direction; read the checks in out/metrics.json"}, started)


# -- lip sync --------------------------------------------------------------------------------------------------------

def landmarks(spec: Mapping[str, Any], frames: Iterable[Any], fps: float) -> list[Any]:
    """The followed face's 478 points a frame (``None`` where it was not found): the largest face first, then the one
    nearest to where it was."""
    import cv2  # noqa: PLC0415
    import mediapipe as mp  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    vision = mp.tasks.vision
    finder = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=model(spec, "face_landmarker.task")), num_faces=4,
        running_mode=vision.RunningMode.VIDEO))
    found: list[Any] = []
    last = None
    for i, frame in enumerate(frames):
        height, width = frame.shape[:2]
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        faces = [np.array([[q.x * width, q.y * height] for q in face], np.float32)
                 for face in finder.detect_for_video(image, round(i * 1000 / fps)).face_landmarks]
        if faces and last is not None:
            face = min(faces, key=lambda a: float(np.linalg.norm(a.mean(0) - last.mean(0))))
            if float(np.linalg.norm(face.mean(0) - last.mean(0))) > 1.5 * float(np.ptp(last[:, 0])):
                face = None
        else:
            face = max(faces, key=lambda a: float(np.ptp(a[:, 0]) * np.ptp(a[:, 1]))) if faces else None
        last = face if face is not None else last
        found.append(face)
    return found


def opening(points: Any) -> float:
    """The mouth's inner opening as a share of the face's height."""
    return float(abs(points[13, 1] - points[14, 1]) / max(1.0, abs(points[10, 1] - points[CHIN, 1])))


def follow(opens: list[float], loud: list[float]) -> dict[str, Any]:
    """How the mouth's opening follows the line's loudness: the best lag in frames (negative: the mouth leads) and the
    correlation there."""
    import numpy as np  # noqa: PLC0415

    n = min(len(opens), len(loud))
    m, e = np.array(opens[:n]), np.array(loud[:n])
    if n < 12 or m.std() < 1e-5 or e.std() < 1e-5:
        return {"lag_frames": None, "correlation": None}
    best = max(((float(np.corrcoef(m[max(0, k):n + min(0, k)], e[max(0, -k):n - max(0, k)])[0, 1]), k)
                for k in range(-5, 6)), key=lambda x: x[0])
    return {"lag_frames": best[1], "correlation": round(best[0], 3)}


def lip_sync_warnings(level: float, gain: float, after: Mapping[str, Any]) -> list[str]:
    """What the measures say to look at before the take is used, in plain words; empty when none is off."""
    said = []
    if level * gain < 0.8 * FACE_LEVEL:
        said.append(f"the face is very dark (level {level:.1f} of 255): it was lifted by the most the operation does ({gain:g}), "
                    "so the mouth and the teeth can look soft. Use a lighter shot, or light the face first")
    heard, lag = after.get("correlation"), after.get("lag_frames")
    if heard is None:
        said.append("the mouth's movement could not be measured against the line: look at every frame")
    elif heard < FOLLOWS or abs(lag) > 2:
        said.append(f"the mouth's opening follows the line's loudness weakly ({heard:g} at {lag} frames, where {FOLLOWS:g} and "
                    "above within two frames is good). A whispered or breathless line measures low on any face and the lag "
                    "then means little: watch it with its sound before using it")
    return said


def lip_sync(spec: Mapping[str, Any]) -> None:
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415
    import torch  # noqa: PLC0415
    from diffusers import AutoencoderKL, UNet2DConditionModel  # noqa: PLC0415
    from transformers import AutoFeatureExtractor, WhisperModel  # noqa: PLC0415

    p, started = spec["params"], time.time()
    granted = consent_gate(p, ("video", "audio"), "NEW_LINE")
    clip = Clip(spec["tools"], p["video"])
    frames = clip.load(int(p.get("max_frames", 600)))
    heard_at = subprocess.run([spec["tools"]["ffmpeg"], "-nostdin", "-v", "error", "-y", *LOCAL, "-i", p["audio"], "-map",
                               "0:a:0", "-ac", "1", "-ar", "16000", "-c:a", "pcm_f32le", "line_16k.wav"],
                              capture_output=True, text=True)
    if heard_at.returncode:
        fail(f"{p['audio']} has no readable sound: {heard_at.stderr.strip()[:200]}")
    line, _ = soundfile.read("line_16k.wav", dtype="float32")
    if len(line) < 4800:
        fail("the line is under 0.3 s")
    needed = math.ceil(len(line) / 16000 * clip.fps)
    if needed > len(frames) + clip.fps / 2:
        fail(f"the line is {len(line) / 16000:.2f} s and the shot's first {len(frames)} frames are {len(frames) / clip.fps:.2f} s: "
             "send a longer shot, a higher max_frames, or the line cut at a pause")
    spoken = min(len(frames), needed)
    found = landmarks(spec, frames, clip.fps)
    ids = [i for i in range(spoken) if found[i] is not None]
    if len(ids) < max(1, spoken // 4):
        fail(f"a face was found in {len(ids)} of the line's {spoken} frames: cut to the shot where the speaker faces the camera")
    dev = device()
    dtype = torch.float16 if dev == "cuda" else torch.float32
    if dev == "cpu":
        torch.set_num_threads(os.cpu_count() or 8)
    vae = AutoencoderKL.from_pretrained(model(spec, "sd-vae-ft-mse"), torch_dtype=dtype).to(dev).eval()
    folder = Path(model(spec, "musetalk-1.5"))
    unet = UNet2DConditionModel(**{k: v for k, v in json.loads((folder / "musetalk.json").read_text()).items()
                                   if not k.startswith("_")})
    unet.load_state_dict(torch.load(folder / "unet.pth", map_location="cpu", weights_only=True))
    unet = unet.to(dev, dtype).eval()
    listener = WhisperModel.from_pretrained(model(spec, "whisper-tiny"), dtype=dtype).to(dev).eval()
    features = AutoFeatureExtractor.from_pretrained(model(spec, "whisper-tiny"))
    with torch.no_grad():
        heard = torch.cat([torch.stack(listener.encoder(
            features(line[s:s + 480000], return_tensors="pt", sampling_rate=16000).input_features.to(dev, dtype),
            output_hidden_states=True).hidden_states, dim=2) for s in range(0, len(line), 480000)], 1)
    step = 50 / clip.fps
    pad = math.ceil(step)
    heard = heard[:, :math.floor(len(line) / 16000 * 50)]
    blank = torch.zeros(1, pad * 6 + 10, *heard.shape[2:], device=dev, dtype=dtype)
    heard = torch.cat([torch.zeros_like(blank[:, :pad * 2]), heard, blank], 1)
    sound = [heard[0, math.floor(i * step):math.floor(i * step) + 10].reshape(50, 384) for i in range(spoken)]
    place = torch.zeros(1, 50, 384)
    at = torch.arange(0, 50).float().unsqueeze(1)
    wave = torch.exp(torch.arange(0, 384, 2).float() * (-math.log(10000.0) / 384))
    place[0, :, 0::2], place[0, :, 1::2] = torch.sin(at * wave), torch.cos(at * wave)
    place = place.to(dev, dtype)
    boxes: dict[int, Any] = {}
    for i in ids:
        oval, middle, chin = found[i][list(OVAL)], float(found[i][list(BRIDGE), 1].mean()), float(found[i][CHIN, 1])
        boxes[i] = np.array([max(0, oval[:, 0].min()), max(0, middle - (chin - middle)), min(clip.width, oval[:, 0].max()),
                             min(clip.height, chin + 0.012 * clip.height)])
    raw = dict(boxes)
    for i in ids:   # a light smoothing over five frames, so the crop does not shimmer
        boxes[i] = 0.5 * raw[i] + 0.5 * np.mean([raw[j] for j in range(i - 2, i + 3) if j in raw], 0)
    corners = {i: [int(round(v)) for v in boxes[i]] for i in ids}
    ids = [i for i in ids if corners[i][2] - corners[i][0] >= 24 and corners[i][3] - corners[i][1] >= 24]
    if not ids:
        fail("the face is under 24 pixels wide: use a closer shot")
    level = float(np.mean([frames[i][corners[i][1]:corners[i][3], corners[i][0]:corners[i][2]].mean()
                           for i in ids[::max(1, len(ids) // 12)]]))
    gain = min(MAX_GAIN, max(1.0, FACE_LEVEL / max(level, 1.0)))
    patches: dict[int, tuple[Any, Any]] = {}   # a frame's new crop and its matte, in the crop's box
    scale = vae.config.scaling_factor
    with torch.no_grad():
        for k in range(0, len(ids), 16):
            batch = ids[k:k + 16]
            crops = []
            for i in batch:
                x0, y0, x1, y1 = corners[i]
                crop = cv2.resize(frames[i][y0:y1, x0:x1].astype(np.float32) * gain, (256, 256),
                                  interpolation=cv2.INTER_AREA if x1 - x0 > 256 else cv2.INTER_CUBIC)
                crops.append(cv2.cvtColor(np.clip(crop, 0, 255), cv2.COLOR_BGR2RGB))
            whole = torch.from_numpy(np.stack(crops)).float().permute(0, 3, 1, 2).to(dev) / 255.0
            upper = whole.clone()
            upper[:, :, 128:, :] = 0
            kept = vae.encode(((upper - 0.5) / 0.5).to(dtype)).latent_dist.mode() * scale
            seen = vae.encode(((whole - 0.5) / 0.5).to(dtype)).latent_dist.mode() * scale
            made = unet(torch.cat([kept, seen], 1), torch.tensor([0], device=dev),
                        encoder_hidden_states=torch.stack([sound[i] for i in batch]) + place).sample
            drawn = ((vae.decode((made / scale).to(dtype)).sample.float() / 2 + 0.5).clamp(0, 1) * 255 / gain) \
                .permute(0, 2, 3, 1).cpu().numpy()
            for i, face in zip(batch, drawn):
                x0, y0, x1, y1 = corners[i]
                face = cv2.resize(cv2.cvtColor(face, cv2.COLOR_RGB2BGR), (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
                matte = np.zeros((clip.height, clip.width), np.uint8)
                cv2.fillPoly(matte, [found[i][list(OVAL)].astype(np.int32)], 255)
                matte[:max(0, int(found[i][NOSE_BASE, 1]))] = 0
                soft = max(3, int((x1 - x0) * 0.08) // 2 * 2 + 1)
                matte = cv2.GaussianBlur(cv2.erode(matte, np.ones((soft // 2 + 1,) * 2)), (soft, soft), 0)
                matte = matte[y0:y1, x0:x1]
                a = matte[..., None].astype(np.float32) / 255
                patches[i] = (np.clip(face * a + frames[i][y0:y1, x0:x1] * (1 - a), 0, 255).round().astype(np.uint8), matte)

    def made_frame(i: int) -> Any:
        frame = frames[i].copy()
        if i in patches:
            x0, y0, x1, y1 = corners[i]
            frame[y0:y1, x0:x1] = patches[i][0]
        return frame

    picture = Writer(spec, video_name(spec, "lip_sync"), clip.width, clip.height, clip.rate, clip.matrix, p["audio"])
    mask = Writer(spec, video_name(spec, "matte"), clip.width, clip.height, clip.rate, clip.matrix)
    for i in range(spoken if p.get("trim", True) else len(frames)):
        picture.put(made_frame(i))
        matte = np.zeros((clip.height, clip.width, 3), np.uint8)
        if i in patches:
            x0, y0, x1, y1 = corners[i]
            matte[y0:y1, x0:x1] = patches[i][1][..., None]
        mask.put(matte)
    picture.close()
    mask.close()
    loud = [math.log(1e-3 + float(np.sqrt(np.mean(np.square(
        line[int(i / clip.fps * 16000):max(int(i / clip.fps * 16000) + 1, int((i + 1) / clip.fps * 16000))]))))) for i in range(spoken)]
    after = landmarks(spec, (np.clip(made_frame(i).astype(np.float32) * gain, 0, 255).astype(np.uint8) for i in range(spoken)),
                      clip.fps)
    outside = max((int(np.abs(new.astype(np.int16) - frames[i][corners[i][1]:corners[i][3], corners[i][0]:corners[i][2]]
                              .astype(np.int16))[matte == 0].max(initial=0)) for i, (new, matte) in patches.items()), default=0)
    follows = {"before": follow([opening(q) if q is not None else 0.0 for q in found[:spoken]], loud),
               "after": follow([opening(q) if q is not None else 0.0 for q in after], loud)}
    report({"op": "video.lip_sync", "consent": granted, "frames": spoken, "frames_read": len(frames), "fps": clip.rate, "frames_with_face": len(ids),
            "line_cut_s": round(max(0.0, (needed - spoken) / clip.fps), 3),
            "face_level": round(level, 1), "gain": round(gain, 3),
            "outside_matte_max_abs_diff": outside, "mouth_follows_line": follows,
            "warnings": lip_sync_warnings(level, gain, follows["after"])}, started)


# -- grade match -------------------------------------------------------------------------------------------------------

FLOW_HIDDEN, LUT_POINTS, FLOW_STEPS = 1024, 33, 16


def still(tools: Mapping[str, str], path: str, count: int) -> Any:
    """``count`` frames of a clip spread over its length, as one sheet (RGB); a picture is one frame."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    picture = cv2.imread(path)
    if picture is not None:
        return cv2.cvtColor(picture, cv2.COLOR_BGR2RGB)
    frames: list[Any] = []
    every = 1
    for i, frame in enumerate(Clip(tools, path).frames()):   # keep at most 2 * count, evenly spread, without a second pass
        if i % every == 0:
            frames.append(cv2.resize(frame, (640, max(2, round(640 * frame.shape[0] / frame.shape[1])))))
            if len(frames) > 2 * count:
                frames, every = frames[::2], every * 2
    if not frames:
        fail(f"{path} has no frames")
    frames = [frames[round(k * (len(frames) - 1) / max(1, count - 1))] for k in range(count)]
    side = int(math.sqrt(count))
    sheet = np.vstack([np.hstack(frames[r * side:(r + 1) * side]) for r in range(side)])
    return cv2.cvtColor(sheet, cv2.COLOR_BGR2RGB)


def through(lut: Any, colours: Any) -> Any:
    """``colours`` (n, 3 in 0..1) through ``lut`` (points, points, points, 3), read between its points."""
    import numpy as np  # noqa: PLC0415
    from scipy.ndimage import map_coordinates  # noqa: PLC0415

    at = np.asarray(colours).T * (lut.shape[0] - 1)
    return np.stack([map_coordinates(lut[..., k], at, order=1, mode="nearest") for k in range(3)], -1).astype(np.float32)


#: How far past the ask a channel's mean may lie, of Lab's 100 (a quarter of a level of the report's 255).
HELD_WITHIN = 0.1


def held_to_the_ask(lut: Any, shot: Any, reference: Any, strength: float) -> tuple[Any, list[float]]:
    """``lut`` held back where it goes past what was asked, and the share of each Lab channel's move that is left.

    The learned colour flow can carry a dark shot far past a reference (a shot of mean lightness 27.4 against a
    reference of 22.9 came out at 17.8, and against one of 28.7 at 19.0, which is the wrong way). So each channel's
    mean over the shot stays, to within ``HELD_WITHIN`` of 100, between the shot's own and the point ``strength`` of the
    way to the reference's: a channel that goes past keeps only the share of its move that stays inside. ``shot`` and
    ``reference`` are (n, 3) in 0..1."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    def lab(rgb: Any) -> Any:
        return cv2.cvtColor(np.clip(np.asarray(rgb, np.float32), 0, 1).reshape(1, -1, 3), cv2.COLOR_RGB2LAB)[0]

    axis = np.linspace(0, 1, lut.shape[0], dtype=np.float32)
    grid = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1)
    still_, moved = lab(grid), lab(lut)
    start, end = lab(shot).mean(0), lab(reference).mean(0)
    asked = start + strength * (end - start)
    low, high = np.minimum(start, asked), np.maximum(start, asked)
    kept = np.ones(3)

    def made() -> Any:
        out = cv2.cvtColor((still_ + (moved - still_) * kept).astype(np.float32).reshape(1, -1, 3), cv2.COLOR_LAB2RGB)
        return np.clip(out, 0, 1).reshape(lut.shape)

    low, high = low - HELD_WITHIN, high + HELD_WITHIN
    for _ in range(12):   # a channel held back moves the others a little (the colours stay inside the cube)
        mean = lab(through(made(), shot)).mean(0)
        past = (mean < low - 0.01) | (mean > high + 0.01)
        if not past.any():
            break
        for c in np.flatnonzero(past):
            kept[c] *= float(np.clip((np.clip(mean[c], low[c], high[c]) - start[c]) / (mean[c] - start[c]), 0, 1))
    return made() if (kept < 1).any() else lut, [round(float(k), 3) + 0.0 for k in kept]


def grade_match(spec: Mapping[str, Any]) -> None:
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415
    import torchvision  # noqa: PLC0415
    from scipy.ndimage import gaussian_filter  # noqa: PLC0415

    p, started = spec["params"], time.time()
    net = torchvision.models.efficientnet_b6(num_classes=4 * FLOW_HIDDEN + FLOW_HIDDEN + 3 * FLOW_HIDDEN + 3)
    size = torchvision.models.efficientnet.EfficientNet_B6_Weights.IMAGENET1K_V1.transforms()
    weights = torch.load(model(spec, "modflows/modflows_color_encoder_B6_dim_8195_iter_751001.pt"), map_location="cpu",
                         weights_only=True)
    net.load_state_dict({k.removeprefix("model."): v for k, v in weights.items()})
    net.eval()

    def flow(rgb: Any) -> tuple[Any, ...]:
        small = cv2.resize(rgb, (528, 528), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        # the published model was trained on this plain reshape (the channels are not moved), so it is kept
        with torch.no_grad():
            e = net(size(torch.from_numpy(small.reshape(3, 528, 528).copy()).unsqueeze(0)))[0]
        a, b, c = 4 * FLOW_HIDDEN, 5 * FLOW_HIDDEN, 8 * FLOW_HIDDEN
        return e[:a].reshape(FLOW_HIDDEN, 4), e[a:b], e[b:c].reshape(3, FLOW_HIDDEN), e[c:]

    def speed(w: tuple[Any, ...], z: Any, t: float) -> Any:
        return torch.tanh(torch.cat([z, torch.full((len(z), 1), t)], 1) @ w[0].T + w[1]) @ w[2].T + w[3]

    shot, reference = still(spec["tools"], p["video"], 9), still(spec["tools"], p["reference"], 4)
    here, there = flow(shot), flow(reference)
    axis = np.linspace(0, 1, LUT_POINTS, dtype=np.float32)
    grid = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1).reshape(-1, 3)
    z = torch.from_numpy(grid)
    with torch.no_grad():
        for i in range(FLOW_STEPS):
            z = z + speed(here, z, i / FLOW_STEPS) / FLOW_STEPS
        for i in range(FLOW_STEPS):
            z = z - speed(there, z, 1 - i / FLOW_STEPS) / FLOW_STEPS
    cube = (LUT_POINTS,) * 3
    move = (z.numpy() - grid).reshape(*cube, 3)
    # colours the shot holds decide; the rest of the cube continues them smoothly, so no grid point jumps
    held, _ = np.histogramdd(shot.reshape(-1, 3)[::7] / 255.0, bins=cube, range=[(0, 1)] * 3)
    weight = gaussian_filter(np.minimum(held, 50.0), 1.0) + 1e-4
    move = np.stack([gaussian_filter(move[..., k] * weight, 1.6) / gaussian_filter(weight, 1.6) for k in range(3)], -1)
    strength = float(p.get("strength", 1.0))
    lut = np.clip(grid.reshape(*cube, 3) + strength * move, 0, 1)
    lut, kept = held_to_the_ask(lut, shot.reshape(-1, 3)[::7] / 255.0, reference.reshape(-1, 3)[::7] / 255.0, strength)
    with open(OUT / "grade.cube", "w") as f:
        f.write(f'TITLE "grade match"\nLUT_3D_SIZE {LUT_POINTS}\n')
        for row in lut.transpose(2, 1, 0, 3).reshape(-1, 3):
            f.write("%.6f %.6f %.6f\n" % tuple(row))
    picture = cv2.imread(p["video"])
    if picture is not None:
        target: Path = OUT / "graded.png"
        argv = ["-i", p["video"], "-vf", f"lut3d={OUT}/grade.cube:interp=tetrahedral", str(target)]
    else:
        target = video_name(spec, "graded")
        clip = Clip(spec["tools"], p["video"])
        h264 = (spec.get("codec") or "h264") == "h264"
        argv = ["-i", p["video"], "-map", "0:v:0", "-map", "0:a:0?", "-vf",
                f"crop={clip.width}:{clip.height}:0:0,scale=in_color_matrix={clip.matrix},format=gbrp,lut3d={OUT}/grade.cube:interp=tetrahedral,"
                f"scale=out_color_matrix={clip.matrix}:out_range=tv,format=yuv420p", "-colorspace", clip.matrix,
                *(["-c:v", "libx264", "-crf", "14", *(["-c:a", "copy"] if clip.sound == "aac" else ["-c:a", "aac", "-b:a", "256k"])] if h264 else
                  ["-c:v", "libvpx-vp9", "-crf", "20", "-b:v", "0", "-row-mt", "1", "-c:a", "libopus"]), str(target)]
    done = subprocess.run([spec["tools"]["ffmpeg"], "-nostdin", "-v", "error", "-n", *LOCAL, *argv], capture_output=True, text=True)
    if done.returncode:
        fail(f"the graded picture could not be written: {done.stderr.strip()[:300]}")

    def lab(rgb: Any) -> list[float]:
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(float).mean(0).round(2).tolist()

    report({"op": "video.grade_match", "lut_points": LUT_POINTS, "strength": strength,
            "kept_of_the_move": dict(zip(("lightness", "green_red", "blue_yellow"), kept)),
            "mean_lab": {"shot": lab(shot), "graded": lab(still(spec["tools"], str(target), 9)), "reference": lab(reference)}},
           started)


# -- relight -----------------------------------------------------------------------------------------------------------

def kelvin_rgb(kelvin: float) -> tuple[float, float, float]:
    """A black body's colour in linear light, its strongest channel 1 (Tanner Helland's fit, 1,000 to 40,000 K)."""
    t = kelvin / 100
    red = 255.0 if t <= 66 else 329.698727446 * (t - 60) ** -0.1332047592
    green = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * (t - 60) ** -0.0755148492
    blue = 255.0 if t >= 66 else (0.0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    linear = [(min(255.0, max(0.0, c)) / 255) ** 2.2 for c in (red, green, blue)]
    return tuple(c / max(linear) for c in linear)   # type: ignore[return-value]


def relight(spec: Mapping[str, Any]) -> None:
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation  # noqa: PLC0415

    p, started, dev = spec["params"], time.time(), device()
    folder = model(spec, "depth-anything-v2-small")
    sizes, depth = AutoImageProcessor.from_pretrained(folder), AutoModelForDepthEstimation.from_pretrained(folder).to(dev).eval()
    clip = Clip(spec["tools"], p["video"])
    azimuth, elevation = math.radians(float(p.get("azimuth", -45))), math.radians(float(p.get("elevation", 25)))
    light = np.array([math.sin(azimuth) * math.cos(elevation), -math.sin(elevation),
                      math.cos(azimuth) * math.cos(elevation)], np.float32)
    rgb = kelvin_rgb(float(p.get("kelvin", 3200)))
    if any(c in p for c in ("red", "green", "blue")):
        rgb = tuple(float(p.get(c, 0)) for c in ("red", "green", "blue"))
    colour = np.array(rgb[::-1], np.float32)
    key, ambient, limit = float(p.get("key", 2.0)), float(p.get("ambient", 0.5)), int(p.get("max_frames", 600))
    out = Writer(spec, video_name(spec, "relit"), clip.width, clip.height, clip.rate, clip.matrix,
                 p["video"] if clip.sound else None)
    lamp = Writer(spec, video_name(spec, "light"), clip.width, clip.height, clip.rate, clip.matrix)
    far = Writer(spec, video_name(spec, "depth"), clip.width, clip.height, clip.rate, clip.matrix)
    low = high = held = None
    count, shown, flicker = 0, 0.0, Flicker()
    for frame in clip.frames(limit):
        with torch.no_grad():
            d = depth(**sizes(images=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), return_tensors="pt").to(dev)) \
                .predicted_depth[0].float().cpu().numpy()
        a, b = float(np.percentile(d, 1)), float(np.percentile(d, 99))
        low, high = (a, b) if low is None else (low * 0.9 + a * 0.1, high * 0.9 + b * 0.1)
        d = np.clip((d - low) / (high - low + 1e-6), 0, 1).astype(np.float32)
        held = d if held is None else held * 0.6 + d * 0.4
        z = cv2.resize(held, (clip.width, clip.height), interpolation=cv2.INTER_CUBIC)
        z = cv2.ximgproc.guidedFilter(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, z, 12, 1e-3)
        s = cv2.GaussianBlur(z, (0, 0), clip.width / 320)
        dx, dy = (cv2.Sobel(s, cv2.CV_32F, i, 1 - i, ksize=5) / 128 * clip.width * 0.25 for i in (1, 0))
        normal = np.dstack([-dx, -dy, np.ones_like(dx)])
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        lit = np.clip((normal @ light + 0.25) / 1.25, 0, 1) * (0.35 + 0.65 * np.clip(z, 0, 1))
        shown += float(lit.mean())
        linear = (frame.astype(np.float32) / 255) ** 2.2 * (ambient + key * lit[..., None] * colour)
        linear = linear / (1 + np.maximum(linear - 0.8, 0) * 0.6)   # the highlights roll off instead of clipping
        made = (np.clip(linear, 0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8)
        flicker.add(frame, made)
        out.put(made)
        lamp.put(np.repeat((lit * 255).round().astype(np.uint8)[..., None], 3, 2))
        far.put(np.repeat((np.clip(z, 0, 1) * 255).round().astype(np.uint8)[..., None], 3, 2))
        count += 1
    for writer in (out, lamp, far):
        writer.close()
    if not count:
        fail(f"{p['video']} has no frames")
    report({"op": "video.relight", "frames": count, "stopped_at_max_frames": count == limit, "azimuth": p.get("azimuth", -45), "elevation": p.get("elevation", 25),
            "light_rgb": [round(c, 4) for c in rgb], "key": key, "ambient": ambient, "mean_light": round(shown / count, 4),
            "flicker": flicker.report(),
            "note": "one light from estimated depth: no cast shadows, and the light already in the picture stays"}, started)


# -- interpolate ---------------------------------------------------------------------------------------------------------

def interpolate(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    p, started, dev = spec["params"], time.time(), device()
    factor, limit = int(p.get("factor", 2)), int(p.get("max_frames", 300))
    clip = Clip(spec["tools"], p["video"])
    film = torch.jit.load(model(spec, "film/film_net_fp32.pt"), map_location="cpu").eval().to(dev)
    n, _, d = clip.rate.partition("/")
    out = Writer(spec, video_name(spec, "interpolated"), clip.width, clip.height, f"{int(n) * factor}/{d or 1}", clip.matrix,
                 p["video"] if clip.sound else None)

    def tensor(frame: Any) -> Any:
        x = torch.from_numpy(frame[..., ::-1].copy()).permute(2, 0, 1)[None].float().to(dev) / 255
        return torch.nn.functional.pad(x, (0, (-clip.width) % 64, 0, (-clip.height) % 64), mode="replicate")

    before, count, made, flicker = None, 0, 0, Flicker()
    steps: list[float] = []
    with torch.no_grad():
        for frame in clip.frames(limit):
            if before is not None:
                a, b = tensor(before), tensor(frame)
                for k in range(1, factor):
                    x = film(a, b, torch.full((1, 1), k / factor, device=dev))[0, :, :clip.height, :clip.width]
                    middle = (x.clamp(0, 1) * 255).round().byte().permute(1, 2, 0).cpu().numpy()[..., ::-1]
                    flicker.add(frame if k * 2 >= factor else before, middle)   # each made frame against its nearer source
                    out.put(middle)
                    made += 1
                last = Flicker.small(before)
                steps.append(float(abs(Flicker.small(frame) - last).mean()))
            flicker.add(frame, frame)
            out.put(frame)
            before, count = frame, count + 1
        if before is None:
            fail(f"{p['video']} has no frames")
        for _ in range(factor - 1):   # the last frame holds, so the clip keeps its length
            out.put(np.ascontiguousarray(before))
    out.close()
    report({"op": "video.interpolate", "factor": factor, "frames_in": count, "frames_made": made,
            "stopped_at_max_frames": count == limit,
            "rate_in": clip.rate, "rate_out": f"{int(n) * factor}/{d or 1}",
            "flicker": {**flicker.report(), "source_step_mean": round(sum(steps) / len(steps), 4) if steps else None,
                        "read_as": "source is each output frame's nearer source frame, so a made frame that jumps away "
                                   "from both its neighbours raises output above source; a smooth in-between keeps "
                                   "output near source_step_mean, the source's own change per frame"}}, started)


# -- upscale ---------------------------------------------------------------------------------------------------------------

def upscale(spec: Mapping[str, Any]) -> None:
    import cv2  # noqa: PLC0415

    p, started = spec["params"], time.time()
    if device() != "cuda":
        fail("upscaling needs a GPU machine")
    clip = Clip(spec["tools"], p["video"])
    height, limit = int(p.get("height", 1080)), int(p.get("max_frames", 240))
    short = min(clip.width, clip.height)
    if height <= short:
        fail(f"the clip's short side is already {short} pixels: height is the short side asked for")
    source = Path("upscale_in.mkv")
    done = subprocess.run([spec["tools"]["ffmpeg"], "-nostdin", "-v", "error", "-y", *LOCAL, *clip.decode(limit), "-c:v", "ffv1",
                           str(source)], capture_output=True, text=True)
    if done.returncode:
        fail(f"{p['video']} could not be read: {done.stderr.strip()[:200]}")
    counted = subprocess.run([spec["tools"]["ffprobe"], "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_packets", "-of", "csv=p=0", str(source)], capture_output=True, text=True)
    count = int(counted.stdout.strip().strip(",") or 0)
    weights = Path("upscale_weights")   # the folder the code may write in: it records there which weights it checked
    weights.mkdir()
    checked = {}
    for file in sorted(Path(model(spec, "seedvr2")).glob("*.safetensors")):
        (weights / file.name).symlink_to(file)
        checked[file.name] = {"size": file.stat().st_size, "mtime": file.stat().st_mtime, "hash": "checked at the bake"}
    (weights / ".validation_cache.json").write_text(json.dumps(checked))
    frames = Path("upscale_out")
    argv = [sys.executable, str(Path(spec["tools"]["seedvr2"]) / "inference_cli.py"), str(source), "--output", str(frames),
            "--output_format", "png", "--model_dir", str(weights.resolve()), "--dit_model", "seedvr2_ema_3b_fp16.safetensors",
            "--resolution", str(height), "--batch_size", "25", "--temporal_overlap", "3", "--seed", str(int(p.get("seed", 42))),
            "--vae_encode_tiled", "--vae_decode_tiled"]
    done = subprocess.run(argv, cwd=os.getcwd(), capture_output=True, text=True,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "HF_HUB_OFFLINE": "1"})
    names = sorted(frames.rglob("*.png"))
    if done.returncode or not names:
        fail(f"the upscaler stopped: {(done.stdout + done.stderr).strip()[-300:]}")
    if len(names) < count:
        fail(f"the upscaler gave {len(names)} of the clip's {count} frames")
    names = names[:count]
    first = cv2.imread(str(names[0]))
    out = Writer(spec, video_name(spec, "upscaled"), first.shape[1] // 2 * 2, first.shape[0] // 2 * 2, clip.rate, "bt709",
                 p["video"] if clip.sound else None)
    reader, flicker = cv2.VideoCapture(str(source)), Flicker()
    for name in names:
        picture = cv2.imread(str(name))
        ok, original = reader.read()
        if ok:
            flicker.add(original, picture)
        out.put(picture[:first.shape[0] // 2 * 2, :first.shape[1] // 2 * 2])
    del reader                          # OpenCV closes the clip when its reader goes
    out.close()
    report({"op": "video.upscale", "frames": len(names), "stopped_at_max_frames": count == limit, "from": [clip.width, clip.height],
            "to": [first.shape[1], first.shape[0]],
            "flicker": flicker.report(),
            "note": "detail is invented by the model: do not use it as evidence of what a camera saw"}, started)


# -- face from audio -----------------------------------------------------------------------------------------------------
# NVIDIA Audio2Face-3D v3.0 turns a line into face geometry; the steps around the network follow the MIT-licensed
# Audio2Face-3D SDK at commit 1ca0f02535ed774f5dbcd724a31cd486368dc783. Paths in the comments are relative to its
# audio2face-sdk/source/audio2face-core/, or to audio2x-common/source/audio2x/ where they say audio2x/.

#: The weights' folder under the models folder, and what a call's record names: the model at its pinned revision.
A2F = "audio2face-3d-v3.0"
A2F_MODEL = {"repo": "nvidia/Audio2Face-3D-v3.0", "revision": "b74132732fd9a9d29b237bec193ded64c9745e91",
             "licence": "NVIDIA Open Model License", "sdk": "NVIDIA/Audio2Face-3D-SDK@1ca0f02535ed774f5dbcd724a31cd486368dc783"}
A2F_IDENTITIES = ("Claire", "James", "Mark")
A2F_EMOTIONS = ("amazement", "anger", "cheekiness", "disgust", "fear", "grief", "joy", "outofbreath", "pain", "sadness")
#: Apple's 52 ARKit face blendshapes, in the order each identity's skin blendshape data names them.
ARKIT52 = (
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft", "eyeLookUpLeft", "eyeSquintLeft", "eyeWideLeft",
    "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight", "eyeLookOutRight", "eyeLookUpRight", "eyeSquintRight",
    "eyeWideRight", "jawForward", "jawLeft", "jawRight", "jawOpen", "mouthClose", "mouthFunnel", "mouthPucker",
    "mouthLeft", "mouthRight", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft", "mouthStretchRight", "mouthRollLower", "mouthRollUpper",
    "mouthShrugLower", "mouthShrugUpper", "mouthPressLeft", "mouthPressRight", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight", "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "noseSneerLeft",
    "noseSneerRight", "tongueOut")
#: The longest line a call animates (a minute of speech is about 7 s of work on 16 vCPU), and the most emotion keys.
MOST_FACE_S, MOST_EMOTION_KEYS = 120.0, 20_000


class FaceNet:
    """The network's constants (``network_info.json``) and the SDK's integer frame arithmetic."""

    def __init__(self, info: Mapping[str, Any]) -> None:
        p, a = info["params"], info["audio_params"]
        self.buf, self.padl, self.sr = int(a["buffer_len"]), int(a["padding_left"]), int(a["samplerate"])
        self.L, self.R, self.C = (int(p["num_frames_left_truncate"]), int(p["num_frames_right_truncate"]),
                                  int(p["num_frames_center"]))
        self.F = self.L + self.R + self.C                    # 60 frames an inference
        self.sizes = (int(p["skin_size"]), int(p["tongue_size"]), int(p["jaw_size"]), int(p["eyes_size"]))
        self.dim = sum(self.sizes)                           # model_shared.cpp:51-57: skin, tongue, jaw, eyes
        self.steps, self.gru = int(p["num_diffusion_steps"]), (int(p["num_gru_layers"]), int(p["gru_latent_dim"]))
        self.identities, self.emotions = tuple(p["identities"]), tuple(p["emotions"])
        self.default_emotion = [float(v) for v in p["default_emotion"]]
        self.target_offset = (self.buf * self.L) // self.F    # executor_diffusion_core.cpp:220-221
        self.fps = self.F * self.sr / self.buf                # executor_diffusion_core.cpp:238-240: 60

    def window_start(self, k: int) -> int:
        """The first sample of window ``k`` (audio2x/audio_accumulator.cpp:399-403): a stride of buf*C/F."""
        return (k * self.buf * self.C) // self.F - self.padl

    def frame_target(self, f: int) -> int:
        """The sample centre frame ``f`` stands for (audio2x/audio_accumulator.cpp:406-413)."""
        return (f * self.buf * self.C) // (self.F * self.C) - self.padl + self.target_offset

    def plan(self, samples: int) -> tuple[int, int, int]:
        """(windows, first kept centre frame, last kept centre frame): frames before the line or past its end are
        dropped (executor_diffusion.cpp:179-188)."""
        first = last = None
        f = 0
        while (target := self.frame_target(f)) < samples:
            if target >= 0:
                first = f if first is None else first
                last = f
            f += 1
        if first is None or last is None:
            fail("the line is too short to animate one frame")
        return last // self.C + 1, first, last


def face_windows(net: FaceNet, samples: Any, strength: float) -> Any:
    """Each window's 16 kHz samples, zero outside the line, times the input strength
    (executor_diffusion_core.cpp:213-227)."""
    import numpy as np  # noqa: PLC0415

    count = net.plan(len(samples))[0]
    windows = np.zeros((count, net.buf), np.float32)
    for k in range(count):
        s = net.window_start(k)
        a, b = max(s, 0), min(s + net.buf, len(samples))
        if b > a:
            windows[k, a - s:b - s] = samples[a:b]
    return windows * np.float32(strength)


def emotion_keys(path: str) -> list[dict[str, float]]:
    """The emotion curve: ``{"keys": [{"t": seconds, "<emotion>": 0 to 1, ...}]}``, keys in time order, an emotion a key
    leaves out at 0."""
    try:
        doc = json.loads(Path(path).read_text("utf-8"))
    except (OSError, ValueError) as error:
        fail(f"the emotion curve is not JSON: {str(error)[:120]}")
    keys = doc.get("keys") if isinstance(doc, dict) else None
    if not isinstance(keys, list) or not 1 <= len(keys) <= MOST_EMOTION_KEYS:
        fail(f'the emotion curve is {{"keys": [...]}} with 1 to {MOST_EMOTION_KEYS} keys')
    before = -math.inf
    for n, key in enumerate(keys, start=1):
        if not isinstance(key, dict) or set(key) - {"t", *A2F_EMOTIONS}:
            fail(f"emotion key {n} holds t and any of {', '.join(A2F_EMOTIONS)}")
        values = list(key.values())
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values):
            fail(f"emotion key {n} holds numbers only")
        if "t" not in key or key["t"] < 0 or key["t"] <= before:
            fail(f"emotion key {n} needs a time t in seconds, after the key before it")
        if any(not 0 <= key[e] <= 1 for e in A2F_EMOTIONS if e in key):
            fail(f"emotion key {n}'s emotions are from 0 to 1")
        before = key["t"]
    return keys


def emotion_frames(net: FaceNet, keys: list[Mapping[str, float]] | None, windows: int) -> Any:
    """The network's emotion input, (windows, C, emotions): each centre frame reads the curve at the sample it stands for
    (executor_diffusion.cpp:93-101), linear between keys and held before the first and after the last
    (audio2x/animated_tensor.cpp:313-345). No curve is the network's default emotion."""
    import numpy as np  # noqa: PLC0415

    frames = np.arange(windows * net.C)
    if not keys:
        return np.broadcast_to(np.asarray(net.default_emotion, np.float32), (windows, net.C, len(net.emotions))).copy()
    seconds = np.asarray([net.frame_target(int(f)) for f in frames], np.float64) / net.sr
    times = np.asarray([k["t"] for k in keys], np.float64)
    curve = np.stack([np.interp(seconds, times, [float(k.get(e, 0.0)) for k in keys]) for e in net.emotions], axis=1)
    return curve.astype(np.float32).reshape(windows, net.C, len(net.emotions))


def face_skin(net: FaceNet, raw: Any, cfg: Mapping[str, float], data: Mapping[str, Any]) -> Any:
    """Skin geometry, (frames, skin): the network's delta with the eyelid and lip offsets, a two-pole smoothing for the
    upper and for the lower face, blended by a soft mask on the neutral face's height (parse_helper.cpp:1407-1408,
    multitrack_animator.cpp:399-407, multitrack_animator_cuda.cu:60-112). The blink offset is 0."""
    import numpy as np  # noqa: PLC0415

    dt = 1.0 / net.fps
    neutral = data["neutral_skin"].reshape(-1).astype(np.float32)
    y = data["neutral_skin"][:, 1].astype(np.float64)
    height = (y - y.min()) / (y.max() - y.min())
    lower = np.repeat(1.0 / (1.0 + np.exp(-(cfg["face_mask_level"] - height) / cfg["face_mask_softness"])), 3).astype(np.float32)
    alpha = lambda s: 1.0 - 0.5 ** (dt / s) if s > 0 else -1.0  # noqa: E731
    a_low, a_up = alpha(cfg["lower_face_smoothing"]), alpha(cfg["upper_face_smoothing"])
    offset = (data["eye_close_pose_delta"].reshape(-1) * (-cfg["eyelid_open_offset"] + 0.0 * cfg["blink_strength"])
              + data["lip_open_pose_delta"].reshape(-1) * cfg["lip_open_offset"])
    skin = np.empty((len(raw), neutral.size), np.float32)
    l1 = l2 = u1 = u2 = None
    for i in range(len(raw)):
        d = cfg["skin_strength"] * raw[i] + offset
        if i and a_low > 0:
            l1 = l1 + (d - l1) * a_low
            l2 = l2 + (l1 - l2) * a_low
        else:
            l1 = l2 = d
        if i and a_up > 0:
            u1 = u1 + (d - u1) * a_up
            u2 = u2 + (u1 - u2) * a_up
        else:
            u1 = u2 = d
        skin[i] = neutral + u2 * cfg["upper_face_strength"] * (1 - lower) + l2 * cfg["lower_face_strength"] * lower
    return skin


def face_tongue(raw: Any, cfg: Mapping[str, float], neutral: Any) -> Any:
    """Tongue geometry, (frames, tongue): neutral plus the delta times its strength, raised and pushed back by its
    offsets (multitrack_animator_cuda.cu:231-262)."""
    import numpy as np  # noqa: PLC0415

    tongue = (neutral.reshape(-1)[None, :] + raw * cfg["tongue_strength"]).reshape(len(raw), -1, 3)
    tongue[:, :, 1] += cfg["tongue_height_offset"]
    tongue[:, :, 2] += cfg["tongue_depth_offset"]
    return tongue.reshape(len(raw), -1).astype(np.float32)


def jaw_transforms(raw: Any, cfg: Mapping[str, float], neutral: Any) -> Any:
    """The lower jaw's rigid transform for each frame, (frames, 16), a 4x4 matrix in the SDK's column-major order
    (translation in elements 12 to 14): the rotation and move that take the neutral jaw points nearest the frame's
    (Kabsch, by SVD, without a reflection), as the SDK's CPU path does (animator.cpp:579-609, math_utils.cpp:29-73)."""
    import numpy as np  # noqa: PLC0415

    source = neutral.reshape(-1, 3).astype(np.float64)
    shift = np.asarray([0.0, cfg["lower_teeth_height_offset"], cfg["lower_teeth_depth_offset"]])
    out = np.zeros((len(raw), 16), np.float32)
    for i, delta in enumerate(raw):
        target = source + delta.reshape(-1, 3).astype(np.float64) * cfg["lower_teeth_strength"] + shift
        h = (source - source.mean(0)).T @ (target - target.mean(0))
        u, _, vt = np.linalg.svd(h)
        rotation = vt.T @ np.diag([1.0, 1.0, np.linalg.det(vt.T @ u.T)]) @ u.T
        move = target.mean(0) - rotation @ source.mean(0)
        out[i, :12] = np.concatenate([rotation[:, 0], [0], rotation[:, 1], [0], rotation[:, 2], [0]])
        out[i, 12:] = [*move, 1.0]
    return out


def eye_rotations(raw: Any, cfg: Mapping[str, float], saccade: Any, dt: float) -> Any:
    """Each eye's rotation for each frame, (frames, 2, 2), right then left, x then y: an offset, the network's rotation
    times the eyeballs' strength and a saccade read from the identity's table at 30 rows a second from the seed's row
    (multitrack_animator_cuda.cu:386-466)."""
    import numpy as np  # noqa: PLC0415

    rows = len(saccade)
    offsets = np.asarray([[cfg["right_eye_rot_x_offset"], cfg["right_eye_rot_y_offset"]],
                          [cfg["left_eye_rot_x_offset"], cfg["left_eye_rot_y_offset"]]], np.float32)
    out = np.empty((len(raw), 2, 2), np.float32)
    live = 0.0
    for i, eyes in enumerate(raw):
        row = int(math.fmod(math.fmod(cfg["eye_saccade_seed"] + live, rows) + rows, rows))
        out[i] = offsets + eyes.reshape(2, 2) * cfg["eyeballs_strength"] + cfg["saccade_strength"] * saccade[row]
        live = math.fmod(live + dt * 30.0, rows)
    return out


def _pose_pairs(ids: list[int], active: list[int]) -> list[tuple[int, int]]:
    """blendshape_solver_base.cpp getPairs: the active poses grouped by id, groups of exactly two."""
    groups: dict[int, list[int]] = {}
    for j, i in enumerate(active):
        groups.setdefault(ids[i], []).append(j)
    return [(g[0], g[1]) for key, g in groups.items() if key >= 0 and len(g) == 2]


class PoseSolver:
    """Geometry to blendshape weights, one frame at a time as the SDK solves them: a bounded least squares in [0, 1]
    with L1, L2, temporal and symmetry terms scaled by the face's size (blendshape_solver_base.cpp:620-651,
    blendshape_solver.cpp:225-266, bvls.cpp), cancelling pairs solved again, then multipliers and offsets. Only the
    frontal mask's vertices count (parse_helper.cpp:991-994). Float64 here; the SDK solves in float32."""

    def __init__(self, data: Mapping[str, Any], params: Mapping[str, Any]) -> None:
        import numpy as np  # noqa: PLC0415

        names = [n.decode() if isinstance(n, bytes) else str(n) for n in data["poseNames"]]
        if not names or names[0] != "neutral":
            fail("the blendshape data does not start with its neutral pose")
        self.poses = names[1:]
        neutral = np.asarray(data["neutral"]).reshape(-1).astype(np.float64)
        deltas = np.stack([np.asarray(data[n]).reshape(-1) for n in self.poses], axis=1).astype(np.float64)
        rows = np.arange(len(neutral))
        if "frontalMask" in data:
            mask = np.asarray(data["frontalMask"]).astype(np.int64).reshape(-1)
            rows = (3 * mask[:, None] + np.arange(3)[None]).reshape(-1)
        self.rows = rows
        self.active = [i for i, a in enumerate(params["bsSolveActivePoses"]) if a]
        self.deltas, self.neutral = deltas[rows][:, self.active], neutral[rows]
        self.cancel = _pose_pairs(list(params["bsSolveCancelPoses"]), self.active)
        symmetric = _pose_pairs(list(params["bsSolveSymmetryPoses"]), self.active)
        sym = np.zeros((len(symmetric), len(self.active)))
        for r, (a, b) in enumerate(symmetric):
            sym[r, a], sym[r, b] = 1.0, -1.0
        points = neutral.reshape(-1, 3)
        s = float((np.linalg.norm(points.max(0) - points.min(0)) / params["templateBBSize"]) ** 2)
        n = len(self.active)
        self.a = (self.deltas.T @ self.deltas + params["strengthL1regularization"] ** 2 * 0.25 * s * np.ones((n, n))
                  + params["strengthL2regularization"] * 10 * s * np.eye(n)
                  + params["strengthTemporalSmoothing"] * 100 * s * np.eye(n)
                  + params["strengthSymmetry"] * 10 * s * sym.T @ sym)
        self.temporal = params["strengthTemporalSmoothing"] * s
        self.multipliers = np.asarray(params["bsWeightMultipliers"], np.float64)
        self.offsets = np.asarray(params["bsWeightOffsets"], np.float64)

    def solve(self, frames: Any) -> tuple[Any, Any]:
        """(weights after multipliers and offsets, (frames, poses); the solved active weights before them)."""
        import numpy as np  # noqa: PLC0415
        from scipy.optimize import lsq_linear  # noqa: PLC0415

        b_all = (np.asarray(frames)[:, self.rows].astype(np.float64) - self.neutral) @ self.deltas
        low, high = np.zeros(len(self.active)), np.ones(len(self.active))
        before = np.zeros(len(self.active))
        solved = np.empty((len(b_all), len(self.active)))
        for i, b in enumerate(b_all):
            b = b + self.temporal * before
            x = lsq_linear(self.a, b, bounds=(low, high), method="bvls", tol=1e-10).x
            if self.cancel:
                top = high.copy()
                for a, c in self.cancel:
                    top[c if x[a] >= x[c] else a] = 1e-10
                x = lsq_linear(self.a, b, bounds=(low, top), method="bvls", tol=1e-10).x
            solved[i] = before = x
        weights = np.zeros((len(b_all), len(self.poses)))
        weights[:, self.active] = solved
        return weights * self.multipliers + self.offsets, solved


def face_infer(model_path: str) -> tuple[Callable[[Mapping[str, Any]], tuple[Any, Any]], str]:
    """The network on ONNX Runtime: the CUDA provider when this machine has an NVIDIA GPU, the CPU otherwise. On the GPU
    the constant noise goes up once and stays (executor_diffusion_core.cpp:178-188)."""
    import numpy as np  # noqa: PLC0415
    import onnxruntime as ort  # noqa: PLC0415

    options = ort.SessionOptions()
    options.log_severity_level = 3
    gpu = os.path.exists("/dev/nvidiactl") and "CUDAExecutionProvider" in ort.get_available_providers()
    session = None
    if gpu:
        try:
            ort.preload_dlls(cuda=True, cudnn=True, msvc=False)   # the CUDA and cuDNN wheels PyTorch's lock pins
            session = ort.InferenceSession(model_path, sess_options=options,
                                           providers=[("CUDAExecutionProvider", {"device_id": 0}), "CPUExecutionProvider"])
        except Exception:  # noqa: BLE001 - a GPU the runtime cannot use leaves the CPU, which gives the same frames
            session = None
    if session is None or session.get_providers()[0] != "CUDAExecutionProvider":
        session = ort.InferenceSession(model_path, sess_options=options, providers=["CPUExecutionProvider"])
        return (lambda feeds: tuple(session.run(["prediction", "output_latents"], dict(feeds)))), "cpu"
    held: dict[str, Any] = {}

    def infer(feeds: Mapping[str, Any]) -> tuple[Any, Any]:
        bound = session.io_binding()
        for name, value in feeds.items():
            if name == "noise":
                if held.get("from") is not value:
                    held.update({"from": value, "on": ort.OrtValue.ortvalue_from_numpy(np.ascontiguousarray(value), "cuda", 0)})
                bound.bind_ortvalue_input(name, held["on"])
            else:
                bound.bind_cpu_input(name, np.ascontiguousarray(value))
        bound.bind_output("prediction", "cpu")
        bound.bind_output("output_latents", "cpu")
        session.run_with_iobinding(bound)
        prediction, latents = bound.copy_outputs_to_cpu()
        return prediction, latents
    return infer, "cuda"


def face_frames(net: FaceNet, infer: Callable[[Mapping[str, Any]], tuple[Any, Any]], windows: Any, identity: str,
                emotion: Any, seed: int) -> Any:
    """The network's centre frames, (windows * C, dim): the windows in order, the GRU state carried from each to the
    next from zeros (model_diffusion.cpp:317-320, executor_diffusion_core.cpp:149-151), one-hot identity, and one N(0, 1)
    noise tensor drawn once from ``seed`` and used for every window (executor_diffusion.h:64). The SDK draws its noise
    with cuRAND; this draws the same distribution with NumPy, so a seed here is not the SDK's seed."""
    import numpy as np  # noqa: PLC0415

    who = np.zeros((1, len(net.identities)), np.float32)
    who[0, net.identities.index(identity)] = 1.0
    noise = np.random.default_rng(seed).standard_normal((1, net.steps + 1, net.F, net.dim), dtype=np.float32)
    latents = np.zeros((net.gru[0], 2, 1, net.gru[1]), np.float32)
    out = np.empty((len(windows) * net.C, net.dim), np.float32)
    for k, window in enumerate(windows):
        prediction, latents = infer({"window": window[None], "identity": who, "emotion": emotion[k:k + 1],
                                     "input_latents": latents, "noise": noise})
        out[k * net.C:(k + 1) * net.C] = np.asarray(prediction).reshape(net.F, net.dim)[net.L:net.L + net.C]
    return out


def face_audio(tools: Mapping[str, str], path: str) -> Any:
    """The line as 16 kHz mono float samples."""
    import numpy as np  # noqa: PLC0415

    done = subprocess.run([tools["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, "-i", path, "-map", "0:a:0", "-ac", "1",
                           "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    if done.returncode:
        fail(f"{path} has no readable sound: {done.stderr.decode(errors='replace').strip()[:200]}")
    samples = np.frombuffer(done.stdout, np.float32)
    if not len(samples):
        fail(f"{path} has no sound")
    if len(samples) > MOST_FACE_S * 16000:
        fail(f"{path} is {len(samples) / 16000:.1f} s: a call animates at most {MOST_FACE_S:.0f} s; cut the line")
    return samples


def face_curves(net: FaceNet, raw: Any, identity: str, folder: Path) -> dict[str, Any]:
    """Every curve of the kept frames ``raw`` (frames, dim) at the network's 60 a second: ARKit-52 skin weights, tongue
    weights, the jaw's transform and the eyes' rotations, and the solve's measures."""
    import numpy as np  # noqa: PLC0415

    def load(name: str) -> Any:
        return json.loads((folder / name).read_text())

    cfg = load(f"model_config_{identity}.json")["config"]
    with np.load(folder / f"model_data_{identity}.npz") as z:
        data = {k: z[k] for k in z.files}
    skin_n, tongue_n, jaw_n, _ = net.sizes
    parts = np.cumsum([0, *net.sizes])
    skin = face_skin(net, raw[:, :skin_n], cfg, data)
    tongue = face_tongue(raw[:, parts[1]:parts[2]], cfg, data["neutral_tongue"])
    curves: dict[str, Any] = {"jaw": jaw_transforms(raw[:, parts[2]:parts[3]], cfg, data["neutral_jaw"]),
                              "eyes": eye_rotations(raw[:, parts[3]:parts[4]], cfg, data["saccade_rot_matrix"], 1.0 / net.fps)}
    measures = {}
    for part, frames in (("skin", skin), ("tongue", tongue)):
        with np.load(folder / f"bs_{part}_{identity}.npz") as z:
            solver = PoseSolver({k: z[k] for k in z.files}, load(f"bs_{part}_config_{identity}.json")["blendshape_params"])
        if part == "skin" and tuple(solver.poses) != ARKIT52:
            fail(f"{identity}'s skin blendshapes are not ARKit's 52 in order")
        weights, solved = solver.solve(frames)
        back = solver.neutral + solved @ solver.deltas.T
        miss = np.linalg.norm((frames[:, solver.rows] - back).reshape(len(frames), -1, 3), axis=2)
        curves[part] = (solver.poses, weights)
        measures[part] = {"poses": len(solver.poses), "solved_poses": len(solver.active),
                          "share_at_a_bound": round(float(((solved <= 1e-6) | (solved >= 1 - 1e-6)).mean()), 4),
                          "fit_error_mean": round(float(miss.mean()), 5), "fit_error_p99": round(float(np.percentile(miss, 99)), 5)}
    curves["measures"] = measures
    return curves


def from_audio(spec: Mapping[str, Any]) -> None:
    p, started = spec["params"], time.time()
    identity, seed, fps = str(p.get("identity", "Mark")), int(p.get("seed", 0)), int(p.get("fps", 60))
    if identity not in A2F_IDENTITIES:
        fail(f"identity is one of {', '.join(A2F_IDENTITIES)}")
    keys = emotion_keys(p["emotion"]) if p.get("emotion") else None
    folder = Path(model(spec, A2F))
    net = FaceNet(json.loads((folder / "network_info.json").read_text()))
    if net.identities != A2F_IDENTITIES or net.emotions != A2F_EMOTIONS:
        fail("the image's Audio2Face-3D is not the pinned v3.0")
    samples = face_audio(spec["tools"], p["audio"])
    cfg = json.loads((folder / f"model_config_{identity}.json").read_text())["config"]
    windows = face_windows(net, samples, cfg["input_strength"])
    _, first, last = net.plan(len(samples))
    infer, ran_on = face_infer(str(folder / "network.onnx"))
    raw = face_frames(net, infer, windows, identity, emotion_frames(net, keys, len(windows)), seed)[first:last + 1]
    curves = face_curves(net, raw, identity, folder)
    step = round(net.fps) // fps

    def channels(names: Iterable[str], weights: Any) -> dict[str, list[float]]:
        return {n: [round(float(v), 4) for v in weights[::step, j]] for j, n in enumerate(names)}

    eyes = curves["eyes"][::step]
    record = {"model": A2F_MODEL, "seed": seed, "identity": identity, "fps": fps}
    doc = {"schema": "render.face_curves.v1", **record, "frames": len(eyes), "seconds": round(len(samples) / 16000, 4),
           "frame_time": "frame i is at i / fps seconds of the line",
           "skin": channels(*curves["skin"]), "tongue": channels(*curves["tongue"]),
           "jaw": [[round(float(v), 6) for v in m] for m in curves["jaw"][::step]],
           "eyes": {"right": [[round(float(v), 4) for v in e[0]] for e in eyes],
                    "left": [[round(float(v), 4) for v in e[1]] for e in eyes]}}
    (OUT / "face.json").write_text(json.dumps(doc, separators=(",", ":")) + "\n")
    import numpy as np  # noqa: PLC0415

    jaw_open = np.asarray(doc["skin"]["jawOpen"])
    report({"op": "face.from_audio", **record, "frames": len(eyes), "seconds": doc["seconds"], "windows": len(windows),
            "emotion": {"keys": len(keys)} if keys else "the network's default: none",
            "jaw_open": {"mean": round(float(jaw_open.mean()), 4), "max": round(float(jaw_open.max()), 4)},
            "solve": curves["measures"],
            "note": "skin, tongue, jaw and eyes as the Audio2Face-3D SDK solves them; the noise is drawn by NumPy from the "
                    "seed, so the same seed repeats a call here but does not match the SDK's own"}, started, ran_on)


# -- geometry and lift_to_splat ------------------------------------------------------------------------------------

#: Depth Anything 3's code (its ``src``) and Video Depth Anything's, unpacked side by side under the ``da3`` tool
#: folder (``images/render_ml.sh``) and imported from there.
DA3_CODE = ("da3/src", "vda")
#: Metric Video Depth Anything Small's network as its repository builds it (DINOv2 ViT-S, the temporal DPT head), and
#: the shorter side, a multiple of 14, it reads a picture at.
VDA_SMALL, VDA_SIDE = {"encoder": "vits", "features": 64, "out_channels": [48, 96, 192, 384], "metric": True}, 518
#: The 3D Gaussian splatting PLY layout Blender 5.3 imports as a point cloud (``worker/blender_splats.py``).
SPLAT_FIELDS = ("x", "y", "z", "nx", "ny", "nz", "f_dc_0", "f_dc_1", "f_dc_2", "opacity", "scale_0", "scale_1",
                "scale_2", "rot_0", "rot_1", "rot_2", "rot_3")
#: The zeroth spherical-harmonic band's constant: a splat's colour is 0.5 + SH_C0 * f_dc.
SH_C0 = 0.28209479177387814
#: OpenCV's camera frame (x right, y down, z forward) to the lifted world's (x right, y forward, z up), where a Blender
#: camera at the origin with rotation (90, 0, 0) degrees looks out of the picture.
CV_TO_WORLD = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))
#: A lifted splat's opacity as stored (a logit: 5 is 0.9933), its depth along the ray and its spread as a share of the
#: pixel it stands for (WorldGen's ``epsilon`` and ``scale_factor``).
SPLAT_OPACITY_LOGIT, SPLAT_THICKNESS, SPLAT_SPREAD = 5.0, 1e-3, 0.65


def picture(path: str) -> Any:
    """A still image input as RGB uint8, upright by its EXIF orientation."""
    import cv2  # noqa: PLC0415

    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        fail(f"{path} is not a still image this machine can read")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def fov_deg(focal: float) -> float:
    """The field of view, in degrees, of a focal length given as a share of the image's side."""
    return math.degrees(2 * math.atan(0.5 / focal))


def _depth_code(root: Path) -> None:
    """Depth Anything 3's and Video Depth Anything's code on the path. Three imports their API module names serve
    nothing this verb calls (export writers, multi-view pose alignment, and EasyDict, an LGPL package), so they are
    named here instead of installed: a call into either export or alignment stops with its reason."""
    import types  # noqa: PLC0415

    sys.path[:0] = [str(root / part) for part in DA3_CODE]

    def unused(name: str) -> Any:
        def stop(*_args: Any, **_kwargs: Any) -> None:
            raise RuntimeError(f"{name} is not part of image.geometry")
        return stop

    for module, names in (("depth_anything_3.utils.export", ("export",)),
                          ("depth_anything_3.utils.pose_align", ("align_poses_umeyama", "batch_align_poses_umeyama"))):
        sys.modules[module] = types.ModuleType(module)
        for name in names:
            setattr(sys.modules[module], name, unused(f"{module}.{name}"))

    class EasyDict(dict):
        def __getattr__(self, name: str) -> Any:
            try:
                return self[name]
            except KeyError as missing:
                raise AttributeError(name) from missing

    sys.modules["easydict"] = types.ModuleType("easydict")
    sys.modules["easydict"].EasyDict = EasyDict


def point_normals(depth: Any, k: Any, mask: Any) -> Any:
    """Unit normals (OpenCV camera frame, facing the camera) from the point map ``depth`` unprojected through ``k``:
    the cross product of its two image-axis gradients; zero where a pixel or a neighbour has no depth."""
    import numpy as np  # noqa: PLC0415

    height, width = depth.shape
    u, v = np.meshgrid(np.arange(width, dtype=np.float32), np.arange(height, dtype=np.float32))
    pts = np.stack([(u - k[0, 2]) / k[0, 0] * depth, (v - k[1, 2]) / k[1, 1] * depth, depth], -1)
    dy, dx = np.gradient(pts, axis=(0, 1))
    n = np.cross(dy, dx)
    norm = np.linalg.norm(n, axis=-1, keepdims=True)
    good = mask & (norm[..., 0] > 0)
    for axis in (0, 1):   # a gradient across a hole is not a surface
        good &= np.roll(mask, 1, axis) & np.roll(mask, -1, axis)
    return np.where(good[..., None], n / np.maximum(norm, 1e-12), 0).astype(np.float32)


def metric_depth(net: Any, rgb: Any, dev: str) -> Any:
    """Metric Video Depth Anything Small on one picture (a clip of one frame): metres, at the picture's size."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    height, width = rgb.shape[:2]
    scale = VDA_SIDE / min(height, width)
    size = (max(14, int(math.ceil(width * scale / 14)) * 14), max(14, int(math.ceil(height * scale / 14)) * 14))
    x = cv2.resize(rgb, size, interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    x = torch.from_numpy(x).permute(2, 0, 1)[None, None].to(dev)
    with torch.no_grad(), torch.autocast(device_type=dev, enabled=dev == "cuda"):
        out = net(x)[0, 0].float().cpu().numpy()
    return cv2.resize(out, (width, height), interpolation=cv2.INTER_LINEAR)


def geometry(spec: Mapping[str, Any]) -> None:
    """One still's metric depth, normals, a mask of what has depth and the camera's intrinsics: Depth Anything 3 Base
    (Apache-2.0) for the depth's shape and the camera, Metric Video Depth Anything Small (Apache-2.0) for its metres."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    p, started, dev = spec["params"], time.time(), device()
    _depth_code(Path(spec["tools"]["da3"]))
    from depth_anything_3.api import DepthAnything3  # noqa: PLC0415 - the pinned code under the da3 tool folder
    from video_depth_anything.video_depth import VideoDepthAnything  # noqa: PLC0415

    rgb = picture(p["image"])
    height, width = rgb.shape[:2]
    given = p.get("fov_x_deg")
    level = int(p.get("resolution_level", 9))
    net = DepthAnything3.from_pretrained(model(spec, "da3-base")).to(dev).eval()
    pred = net.inference([rgb], process_res=252 + 28 * level)
    raw = pred.depth[0].astype(np.float32)
    rh, rw = raw.shape
    shape = cv2.resize(raw, (width, height), interpolation=cv2.INTER_LINEAR)
    k_model = pred.intrinsics[0].astype(np.float64) * np.array([[width / rw], [height / rh], [1.0]])
    k = k_model.copy()
    if given:
        k[0, 0] = k[1, 1] = width / (2 * math.tan(math.radians(float(given)) / 2))
        k[0, 2], k[1, 2] = width / 2, height / 2
    del net
    vda = VideoDepthAnything(**VDA_SMALL)
    vda.load_state_dict(torch.load(str(Path(model(spec, "metric-vda-small")) / "metric_video_depth_anything_vits.pth"),
                                   map_location="cpu", weights_only=True), strict=True)
    metres = metric_depth(vda.to(dev).eval(), rgb, dev)
    mask = np.isfinite(shape) & (shape > 0)
    if pred.sky is not None:
        mask &= ~cv2.resize(pred.sky[0].astype(np.uint8), (width, height), interpolation=cv2.INTER_NEAREST).astype(bool)
    both = mask & np.isfinite(metres) & (metres > 0)
    if not both.any():
        fail(f"{p['image']} has no part Depth Anything 3 could give a depth")
    scale = float(np.median(metres[both] / shape[both]))
    depth = np.where(mask, shape * scale, 0).astype(np.float32)
    normal = point_normals(depth, k, mask)
    fx, fy = float(k[0, 0]), float(k[1, 1])
    seen = depth[mask]
    far = float(seen.max())
    np.savez_compressed(OUT / "geometry.npz", depth=depth, normal=normal.astype(np.float16), mask=mask,
                        intrinsics=np.array([[fx, 0, k[0, 2]], [0, fy, k[1, 2]], [0, 0, 1]], np.float64))
    cv2.imwrite(str(OUT / "depth.png"), np.round(depth / far * 65535).astype(np.uint16))
    shown = np.where(mask[..., None], np.clip(normal * 0.5 + 0.5, 0, 1), 0)
    cv2.imwrite(str(OUT / "normals.png"), cv2.cvtColor(np.round(shown * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    report({"op": "image.geometry", "width": width, "height": height,
            "fov_x_deg": round(fov_deg(fx / width), 3), "fov_y_deg": round(fov_deg(fy / height), 3),
            "given_fov_x_deg": given, "model_fov_x_deg": round(fov_deg(float(k_model[0, 0]) / width), 3),
            "fx_px": round(fx, 3), "fy_px": round(fy, 3),
            "cx_px": round(float(k[0, 2]), 3), "cy_px": round(float(k[1, 2]), 3),
            "depth_m": {"min": round(float(seen.min()), 4), "median": round(float(np.median(seen)), 4),
                        "max": round(far, 4)},
            "depth_png_max_m": round(far, 4), "depth_share": round(float(mask.mean()), 4),
            "metric_scale": round(scale, 6),
            "frame": "OpenCV camera: x right, y down, z forward; depth along z in metres, 0 where there is none",
            "model": "Depth Anything 3 Base (Apache-2.0), depth-anything/DA3-BASE, for the depth's shape and the camera; "
                     "Metric Video Depth Anything Small (Apache-2.0), depth-anything/Metric-Video-Depth-Anything-Small, "
                     "for its metres (the median ratio of the two depths)",
            "note": "metric scale is the model's estimate: check one known length before building to it"}, started)


def quaternions(r: Any) -> Any:
    """Rotation matrices (n, 3, 3) as unit quaternions (n, 4), w first (the 3D Gaussian splatting order)."""
    import numpy as np  # noqa: PLC0415

    m00, m11, m22 = r[:, 0, 0], r[:, 1, 1], r[:, 2, 2]
    q = np.stack([1 + m00 + m11 + m22, 1 + m00 - m11 - m22, 1 - m00 + m11 - m22, 1 - m00 - m11 + m22], 1)
    big = q.argmax(1)
    s = np.sqrt(np.maximum(q[np.arange(len(r)), big], 1e-12)) * 2
    w = np.select([big == 0, big == 1, big == 2, big == 3],
                  [s / 4, (r[:, 2, 1] - r[:, 1, 2]) / s, (r[:, 0, 2] - r[:, 2, 0]) / s, (r[:, 1, 0] - r[:, 0, 1]) / s])
    x = np.select([big == 0, big == 1, big == 2, big == 3],
                  [(r[:, 2, 1] - r[:, 1, 2]) / s, s / 4, (r[:, 0, 1] + r[:, 1, 0]) / s, (r[:, 0, 2] + r[:, 2, 0]) / s])
    y = np.select([big == 0, big == 1, big == 2, big == 3],
                  [(r[:, 0, 2] - r[:, 2, 0]) / s, (r[:, 0, 1] + r[:, 1, 0]) / s, s / 4, (r[:, 1, 2] + r[:, 2, 1]) / s])
    z = np.select([big == 0, big == 1, big == 2, big == 3],
                  [(r[:, 1, 0] - r[:, 0, 1]) / s, (r[:, 0, 2] + r[:, 2, 0]) / s, (r[:, 1, 2] + r[:, 2, 1]) / s, s / 4])
    q = np.stack([w, x, y, z], 1)
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def rgbd_to_splats(rgb: Any, depth: Any, fx: float, fy: float, cx: float, cy: float) -> Any:
    """One splat a pixel with depth (> 0), as a structured array in ``SPLAT_FIELDS``' order.

    Ported from WorldGen's ``convert_rgbd_to_gs`` (Apache-2.0, ZiYang-xie/WorldGen, ``src/worldgen/utils/splat_utils.py``;
    ``images/THIRD_PARTY_NOTICES.md``) for a perspective camera, in NumPy: each pixel is lifted along its ray to its
    depth, and its splat is flat across the ray (``SPLAT_THICKNESS`` deep) and spread over ``SPLAT_SPREAD`` of the pixel
    it stands for at that depth, so the splats tile the picture seen from the camera. Changed from the source: the
    spread is the perspective pixel's (depth / focal) in place of the equirectangular one, the opacity is stored as a
    logit (``SPLAT_OPACITY_LOGIT``) as 3D Gaussian splatting readers expect, and the points are turned into
    ``CV_TO_WORLD``'s frame."""
    import numpy as np  # noqa: PLC0415

    rows, cols = np.nonzero(depth > 0)
    z = depth[rows, cols].astype(np.float64)
    rays = np.stack([(cols + 0.5 - cx) / fx, (rows + 0.5 - cy) / fy, np.ones_like(z)], 1)
    centres = rays * z[:, None]
    along = rays / np.linalg.norm(rays, axis=1, keepdims=True)
    side = np.cross(np.broadcast_to([0.0, 1.0, 0.0], along.shape), along)
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(along, side)
    to_world = np.array(CV_TO_WORLD)
    frames = to_world @ np.stack([side, up, along], -1)
    spread = z * SPLAT_SPREAD
    scales = np.stack([spread / fx, spread / fy, np.full_like(z, SPLAT_THICKNESS)], 1)
    splats = np.zeros(len(z), dtype=[(name, "<f4") for name in SPLAT_FIELDS])
    for name, column in zip(("x", "y", "z"), (centres @ to_world.T).T):
        splats[name] = column
    for k, name in enumerate(("f_dc_0", "f_dc_1", "f_dc_2")):
        splats[name] = (rgb[rows, cols, k] / 255.0 - 0.5) / SH_C0
    splats["opacity"] = SPLAT_OPACITY_LOGIT
    for k in range(3):
        splats[f"scale_{k}"] = np.log(scales[:, k])
    for k, column in enumerate(quaternions(frames).T):
        splats[f"rot_{k}"] = column
    return splats


def write_splats(path: Path, splats: Any) -> None:
    """``splats`` as a binary little-endian PLY of one ``vertex`` element in ``SPLAT_FIELDS``' order."""
    head = "ply\nformat binary_little_endian 1.0\nelement vertex %d\n" % len(splats) + "".join(
        f"property float {name}\n" for name in SPLAT_FIELDS) + "end_header\n"
    with open(path, "wb") as f:
        f.write(head.encode())
        f.write(splats.tobytes())


def lift_to_splat(spec: Mapping[str, Any]) -> None:
    """A still and its depth as Gaussian splats, one a pixel, seen from the camera that took it."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    p, started = spec["params"], time.time()
    rgb = picture(p["image"])
    height, width = rgb.shape[:2]
    if "geometry" in p:
        with np.load(p["geometry"]) as g:
            depth, k = g["depth"].astype(np.float32), g["intrinsics"].astype(np.float64)
        if depth.shape != (height, width):
            fail(f"{p['geometry']} is {depth.shape[1]}x{depth.shape[0]} and {p['image']} is {width}x{height}: "
                 f"lift the picture image.geometry read")
        fx, fy, cx, cy, source, ran_on = k[0, 0], k[1, 1], k[0, 2], k[1, 2], "image.geometry (Depth Anything 3)", "cpu"
    else:
        import torch  # noqa: PLC0415
        from transformers import AutoImageProcessor, AutoModelForDepthEstimation  # noqa: PLC0415

        dev = ran_on = device()
        folder = model(spec, "depth-anything-v2-small")
        sizes, net = AutoImageProcessor.from_pretrained(folder), AutoModelForDepthEstimation.from_pretrained(folder).to(dev).eval()
        with torch.no_grad():
            d = net(**sizes(images=rgb, return_tensors="pt").to(dev)).predicted_depth[0].float().cpu().numpy()
        d = cv2.resize(d, (width, height), interpolation=cv2.INTER_LINEAR)
        near = float(np.percentile(d, 98))
        if near <= 0:
            fail(f"Depth Anything found no depth in {p['image']}")
        disparity = d / near
        scale = float(p["depth_scale"])
        depth = np.where(disparity > 0.01, scale / np.maximum(disparity, 0.01), 0).astype(np.float32)
        fx = fy = width * 0.5 / math.tan(math.radians(float(p["fov_x_deg"])) / 2)
        cx, cy, source = width / 2, height / 2, "Depth Anything V2 Small, scaled by depth_scale"
    side = int(p.get("max_side", 1024))
    shrink = min(1.0, side / max(width, height))
    if shrink < 1:
        small = (max(1, round(width * shrink)), max(1, round(height * shrink)))
        rgb = cv2.resize(rgb, small, interpolation=cv2.INTER_AREA)
        depth = cv2.resize(depth, small, interpolation=cv2.INTER_NEAREST)
        sx, sy = small[0] / width, small[1] / height
        fx, fy, cx, cy = fx * sx, fy * sy, cx * sx, cy * sy
    splats = rgbd_to_splats(rgb, depth, fx, fy, cx, cy)
    if not len(splats):
        fail(f"{p['image']} has no pixel with depth to lift")
    write_splats(OUT / "splats.ply", splats)
    h, w = depth.shape
    report({"op": "image.lift_to_splat", "splats": int(len(splats)), "width": w, "height": h, "depth_from": source,
            "camera": {"location": [0, 0, 0], "rotation_euler_deg": [90, 0, 0], "sensor_fit": "HORIZONTAL",
                       "fov_x_deg": round(fov_deg(fx / w), 4), "shift_x": round((w / 2 - cx) / w, 5),
                       "shift_y": round((cy - h / 2) / w, 5), "resolution": [w, h]},
            "frame": "x right, y forward (out of the picture), z up, metres; the camera above sees the picture as taken",
            "note": "one flat splat a pixel, with the picture's own colour (lighting baked in); what the picture does "
                    "not show has no splats, so a camera that moves far from the one above sees holes"}, started, ran_on)


# -- portrait_animate ------------------------------------------------------------------------------------------------

#: LivePortrait's human weights under the models folder (``images/ml/models.txt``), by the setting its code reads each
#: from. Its animal weights and X-Pose are not in the image.
PORTRAIT_WEIGHTS = {"checkpoint_F": "base_models/appearance_feature_extractor.pth",
                    "checkpoint_M": "base_models/motion_extractor.pth",
                    "checkpoint_W": "base_models/warping_module.pth",
                    "checkpoint_G": "base_models/spade_generator.pth",
                    "checkpoint_S": "retargeting_models/stitching_retargeting_module.pth"}
#: OpenCV Zoo's YuNet (MIT) finds the face in place of InsightFace's detector, whose weights are non-commercial; SFace
#: (Apache-2.0) reads identity for the check. Both are the tool venv's models (``images/render_cpu.sh``).
YUNET = "opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx"
SFACE = "opencv-zoo/face_recognition_sface/face_recognition_sface_2021dec.onnx"
#: LivePortrait's own crops (its ``CropConfig``): the source a 512 square around the face at 2.3 times its landmarks'
#: size, a little low; the driver one box for the whole clip at 2.2 times.
SOURCE_CROP = {"dsize": 512, "scale": 2.3, "vy_ratio": -0.125, "flag_do_rot": True}
DRIVER_CROP = {"scale": 2.2, "vx_ratio_crop_driving_video": 0.0, "vy_ratio": -0.1}
PORTRAIT_MAX_SIDE, PORTRAIT_MOTION = 1280, {"all": "all", "expression": "exp", "pose": "pose", "lips": "lip",
                                             "eyes": "eyes"}
#: The checks' limits (``out/metrics.json``), set on the 10 Dec L4 bench (two synthetic MakeHuman faces, a 5 s driver
#: that opens the mouth, blinks, smiles, lifts the brows and turns): identity read 0.906 median, 0.680 worst, where the
#: driver against the source read 0.39, above SFace's own same-person line of 0.363, so the line is 0.6; expression
#: read 0.17 off and 0.72 together; flicker 0.96 levels beyond the driver's own. expression: the face's moves read back
#: with MediaPipe against the driver's, as a share of each move's range. flicker: a frame's face brightness jumping off
#: the line between its neighbours by more than this many 8-bit levels beyond the driver's own.
PORTRAIT_LIMITS = {"identity_min_cosine": 0.6, "expression_max_error": 0.35, "expression_min_correlation": 0.6,
                   "flicker_max_levels": 2.0}
#: MediaPipe's 478 points read as moves, each a share of the face's height or width: (name, a, b, scale a, scale b).
FACE_MOVES = (("mouth", 13, 14, 10, 152), ("eye_left", 159, 145, 10, 152), ("eye_right", 386, 374, 10, 152),
              ("smile", 61, 291, 234, 454), ("brow_left", 105, 159, 10, 152), ("brow_right", 334, 386, 10, 152))
#: A move the driver makes over less than this (a share of the face) is not scored: nothing to follow. The bench
#: driver's smallest move read 0.047; MediaPipe's own frame-to-frame wobble on a still face stays under 0.02.
MOVE_FLOOR = 0.02
#: Frames warped and decoded together. The L4 is busy at one frame (68 ms each in half precision); 4 keeps the call
#: under 5 GiB, where 16 takes 12 GiB for no gain.
PORTRAIT_BATCH = 4


def face_points(spec: Mapping[str, Any], frames: Iterable[Any]) -> list[Any]:
    """MediaPipe's 478 points of the largest face of each BGR frame, each frame on its own (no smoothing across frames,
    so a jitter in the frames is not hidden), ``None`` where none was found."""
    import cv2  # noqa: PLC0415
    import mediapipe as mp  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    vision = mp.tasks.vision
    finder = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=model(spec, "face_landmarker.task")), num_faces=2,
        running_mode=vision.RunningMode.IMAGE))
    found = []
    for frame in frames:
        height, width = frame.shape[:2]
        faces = [np.array([[q.x * width, q.y * height] for q in face], np.float32) for face in
                 finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))).face_landmarks]
        found.append(max(faces, key=lambda a: float(np.ptp(a[:, 0]) * np.ptp(a[:, 1]))) if faces else None)
    return found


def face_moves(points: list[Any]) -> dict[str, Any]:
    """Each move of ``FACE_MOVES`` a frame, from its first frame with a face (NaN where no face was found)."""
    import numpy as np  # noqa: PLC0415

    rows = {}
    for name, a, b, c, d in FACE_MOVES:
        rows[name] = np.array([np.nan if p is None else float(np.linalg.norm(p[a] - p[b]) / max(1.0, np.linalg.norm(p[c] - p[d])))
                               for p in points])
    turn = [np.nan if p is None else float((p[1, 0] - (p[234, 0] + p[454, 0]) / 2) / max(1.0, abs(p[454, 0] - p[234, 0])))
            for p in points]
    nod = [np.nan if p is None else float((p[1, 1] - (p[10, 1] + p[152, 1]) / 2) / max(1.0, abs(p[152, 1] - p[10, 1])))
           for p in points]
    rows["turn"], rows["nod"] = np.array(turn), np.array(nod)
    for name, row in rows.items():
        seen = row[~np.isnan(row)]
        rows[name] = row - (seen[0] if len(seen) else 0.0)
    return rows


def follow_moves(driver: Mapping[str, Any], made: Mapping[str, Any]) -> dict[str, Any]:
    """How each of the made face's moves follows the driver's: the mean gap as a share of the driver's range, and the
    correlation; a move the driver hardly makes (under ``MOVE_FLOOR``) is listed but not scored."""
    import numpy as np  # noqa: PLC0415

    rows = {}
    for name in driver:
        both = ~np.isnan(driver[name]) & ~np.isnan(made[name])
        d, m = driver[name][both], made[name][both]
        span = float(np.ptp(d)) if len(d) else 0.0
        row: dict[str, Any] = {"driver_range": round(span, 4), "made_range": round(float(np.ptp(m)) if len(m) else 0.0, 4),
                               "frames": int(both.sum())}
        if span >= MOVE_FLOOR and len(d) > 2:
            row["error"] = round(float(np.mean(np.abs(d - m))) / span, 4)
            row["correlation"] = round(float(np.corrcoef(d, m)[0, 1]) if np.std(m) > 0 else 0.0, 4)
        rows[name] = row
    return rows


def brightness_spikes(frames: list[Any]) -> list[float]:
    """Each inner frame's face brightness off the line between its neighbours, in 8-bit levels: the middle half of a
    face crop, so a flicker shows and a steady change of light does not."""
    import numpy as np  # noqa: PLC0415

    levels = [float(np.mean(f[f.shape[0] // 4: 3 * f.shape[0] // 4, f.shape[1] // 4: 3 * f.shape[1] // 4])) for f in frames]
    return [abs(levels[i] - (levels[i - 1] + levels[i + 1]) / 2) for i in range(1, len(levels) - 1)]


def portrait_animate(spec: Mapping[str, Any]) -> None:
    """LivePortrait (MIT) drives one still face with a performance clip: the face is found with YuNet and placed with
    LivePortrait's own 203-point landmark model, the motion of each driving frame is carried to the still relative to
    the driver's first frame, and the animated face is pasted back into the still. Every check is measured on the
    frames written."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    p, started, dev = spec["params"], time.time(), device()
    granted = consent_gate(p, ("source", "driving"), "PERFORMANCE")
    seconds: dict[str, float] = {}
    sys.path.insert(0, spec["tools"]["liveportrait"])
    from src.config.inference_config import InferenceConfig  # noqa: PLC0415 - the pinned code, its human parts only
    from src.live_portrait_wrapper import LivePortraitWrapper  # noqa: PLC0415
    from src.utils.camera import get_rotation_matrix  # noqa: PLC0415
    from src.utils.crop import (crop_image, crop_image_by_bbox, parse_bbox_from_landmark,  # noqa: PLC0415
                                paste_back, prepare_paste_back)
    from src.utils.human_landmark_runner import LandmarkRunner  # noqa: PLC0415

    weights = Path(model(spec, "liveportrait"))
    cfg = InferenceConfig()
    for key, name in PORTRAIT_WEIGHTS.items():
        setattr(cfg, key, str(weights / name))
    cfg.flag_use_half_precision, cfg.flag_force_cpu = dev == "cuda", dev != "cuda"
    cfg.animation_region = PORTRAIT_MOTION[p.get("motion", "all")]
    strength = float(p.get("strength", 1.0))
    net = LivePortraitWrapper(cfg)
    if dev == "cuda":
        import onnxruntime as ort  # noqa: PLC0415
        # ONNX Runtime looks for CUDA and cuDNN on the system path, where the image has none: without the wheels PyTorch's
        # lock pins loaded first, its CUDA provider finds no device and the landmark model runs on the CPU in silence
        # (the 10 Dec 2026 L4 live row's "CUDA EP device not found")
        ort.preload_dlls(cuda=True, cudnn=True, msvc=False)
    marks = LandmarkRunner(ckpt_path=str(weights / "landmark.onnx"), onnx_provider="cuda" if dev == "cuda" else "cpu")
    landmarks_on = "cuda" if marks.session.get_providers()[0] == "CUDAExecutionProvider" else "cpu"
    finder_path = model(spec, YUNET)
    seconds["load"] = round(time.time() - started, 2)

    def five_points(rgb: Any) -> Any:
        """The largest face's five points (eyes, nose, mouth corners), spread about their middle to the size of its
        box: the landmark model's first crop is made from the points' extent, which InsightFace's 106 contour points
        give as the whole face and five inner points would give as a third of it."""
        height, width = rgb.shape[:2]
        _, faces = cv2.FaceDetectorYN.create(finder_path, "", (width, height), 0.6, 0.3, 5000).detect(
            cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
        if faces is None:
            return None
        face = max(faces, key=lambda f: f[2] * f[3])
        five = face[4:14].reshape(5, 2).astype(np.float32)
        middle = five.mean(axis=0)
        return middle + (five - middle) * (max(face[2], face[3]) / max(1.0, float(np.ptp(five, axis=0).max())))

    def landmarks(rgb: Any, near: Any) -> Any:
        """LivePortrait's 203 points, placed from ``near`` (five points or the last frame's) and read again once."""
        return marks.run(rgb, marks.run(rgb, near))

    # the source: one still, its face cropped as LivePortrait was trained
    source = picture(p["source"])
    shrink = min(1.0, PORTRAIT_MAX_SIDE / max(source.shape[:2]))
    if shrink < 1:
        source = cv2.resize(source, (round(source.shape[1] * shrink), round(source.shape[0] * shrink)), interpolation=cv2.INTER_AREA)
    source = source[: source.shape[0] // 2 * 2, : source.shape[1] // 2 * 2]
    five = five_points(source)
    if five is None:
        fail(f"no face was found in {p['source']}: send a still where one face is seen from the front")
    source_marks = landmarks(source, five)
    crop = crop_image(source, source_marks, **SOURCE_CROP)
    source_256 = cv2.resize(crop["img_crop"], (256, 256), interpolation=cv2.INTER_AREA)

    # the driver: its face followed from the first frame, one box for the whole clip
    clip = Clip(spec["tools"], p["driving"])
    raw = [cv2.cvtColor(f, cv2.COLOR_BGR2RGB) for f in clip.load(int(p.get("max_frames", 750)))]
    first = five_points(raw[0])
    if first is None:
        fail(f"no face was found in the first frame of {p['driving']}: cut the clip to start on the performer's face")
    tracked, boxes = [], []
    for k, frame in enumerate(raw):
        tracked.append(landmarks(frame, first) if k == 0 else marks.run(frame, tracked[-1]))   # as LivePortrait tracks
        box = parse_bbox_from_landmark(tracked[-1], **DRIVER_CROP)["bbox"]
        boxes.append([box[0, 0], box[0, 1], box[2, 0], box[2, 1]])
    box = np.mean(np.array(boxes), axis=0).tolist()
    driver_512 = [crop_image_by_bbox(f, box, lmk=m, dsize=512, flag_rot=False, borderValue=(0, 0, 0))["img_crop"]
                  for f, m in zip(raw, tracked)]
    seconds["driver"] = round(time.time() - started - sum(seconds.values()), 2)

    # the motion: LivePortrait's implicit keypoints, the driver's in batches
    with torch.no_grad():
        motion: dict[str, Any] = {}
        for at in range(0, len(driver_512), 64):
            batch = np.stack([cv2.resize(f, (256, 256), interpolation=cv2.INTER_AREA) for f in driver_512[at: at + 64]])
            info = net.get_kp_info(torch.from_numpy(batch.astype(np.float32) / 255).permute(0, 3, 1, 2).to(net.device))
            info["R"] = get_rotation_matrix(info["pitch"], info["yaw"], info["roll"])
            for key in ("R", "exp", "t", "scale"):
                motion.setdefault(key, []).append(info[key])
        motion = {key: torch.cat(parts) for key, parts in motion.items()}
        x_s_info = net.get_kp_info(net.prepare_source(source_256))
        r_s = get_rotation_matrix(x_s_info["pitch"], x_s_info["yaw"], x_s_info["roll"])
        f_s = net.extract_feature_3d(net.prepare_source(source_256))
        x_s = net.transform_keypoint(x_s_info)
        lip_zero = net.calc_combined_lip_ratio([0.0], source_marks)
        lip_delta = net.retarget_lip(x_s, lip_zero) if lip_zero[0][0] >= cfg.lip_normalize_threshold else None
        mask = prepare_paste_back(cfg.mask_crop, crop["M_c2o"], dsize=(source.shape[1], source.shape[0]))
        outside = mask[..., 0] == 0
        r_0, exp_0, t_0, scale_0 = motion["R"][0:1], motion["exp"][0:1], motion["t"][0:1], motion["scale"][0:1]
        region = cfg.animation_region
        writer = Writer(spec, video_name(spec, "animated"), source.shape[1], source.shape[0], clip.rate, clip.matrix,
                        p["driving"] if clip.sound else None)
        face_writer = Writer(spec, video_name(spec, "face"), 512, 512, clip.rate, clip.matrix)
        made_512, made_full, outside_diff = [], [], 0
        # every frame's driving keypoints at once, relative to the driver's first frame
        count = len(driver_512)
        delta = x_s_info["exp"].repeat(count, 1, 1)
        moved = x_s_info["exp"] + (motion["exp"] - exp_0)
        if region in ("all", "exp"):
            delta = moved
        elif region == "lip":
            delta[:, [6, 12, 14, 17, 19, 20], :] = moved[:, [6, 12, 14, 17, 19, 20], :]
        elif region == "eyes":
            delta[:, [11, 13, 15, 16, 18], :] = moved[:, [11, 13, 15, 16, 18], :]
        turned = region in ("all", "pose")
        r_new = (motion["R"] @ r_0.permute(0, 2, 1)) @ r_s if turned else r_s.repeat(count, 1, 1)
        scale_new = x_s_info["scale"] * (motion["scale"] / scale_0) if region == "all" else x_s_info["scale"].repeat(count, 1)
        t_new = x_s_info["t"] + (motion["t"] - t_0) if turned else x_s_info["t"].repeat(count, 1)
        t_new[..., 2] = 0
        x_ss = x_s.repeat(count, 1, 1)
        x_d = scale_new[..., None] * (x_s_info["kp"] @ r_new + delta) + t_new[:, None, :]
        x_d = net.stitching(x_ss, x_d) + (lip_delta if lip_delta is not None else 0)
        x_d = x_ss + (x_d - x_ss) * strength
        faces: list[Any] = []
        for i in range(count):
            if i % PORTRAIT_BATCH == 0:   # the warp and decode, a batch of frames at a time on the GPU
                n = min(PORTRAIT_BATCH, count - i)
                faces = list(net.parse_output(net.warp_decode(f_s.expand(n, -1, -1, -1, -1), x_ss[i: i + n], x_d[i: i + n])["out"]))
            face = faces[i % PORTRAIT_BATCH]
            whole = paste_back(face, crop["M_c2o"], source, mask)
            outside_diff = max(outside_diff, int(np.abs(whole[outside].astype(np.int16) - source[outside]).max()) if outside.any() else 0)
            face_bgr, whole_bgr = cv2.cvtColor(face, cv2.COLOR_RGB2BGR), cv2.cvtColor(whole, cv2.COLOR_RGB2BGR)
            writer.put(whole_bgr)
            face_writer.put(face_bgr)
            made_512.append(face_bgr)
            if i % 5 == 0:
                made_full.append(whole_bgr)
        writer.close()
        face_writer.close()
    seconds["animate"] = round(time.time() - started - sum(seconds.values()), 2)

    # the checks, on the frames written
    matcher = cv2.FaceRecognizerSF.create(model(spec, SFACE), "")

    def identity(bgr: Any) -> Any:
        height, width = bgr.shape[:2]
        _, faces = cv2.FaceDetectorYN.create(finder_path, "", (width, height), 0.6, 0.3, 5000).detect(bgr)
        return None if faces is None else matcher.feature(matcher.alignCrop(bgr, max(faces, key=lambda f: f[2] * f[3])))

    held = identity(cv2.cvtColor(source, cv2.COLOR_RGB2BGR))
    performer = identity(cv2.cvtColor(raw[0], cv2.COLOR_RGB2BGR))
    cosines = [float(matcher.match(found, held, cv2.FaceRecognizerSF_FR_COSINE)) for found in map(identity, made_full)
               if found is not None and held is not None]
    driver_bgr = [cv2.cvtColor(f, cv2.COLOR_RGB2BGR) for f in driver_512]
    with ThreadPoolExecutor(2) as pool:   # the two readings side by side: MediaPipe works outside the interpreter's lock
        read_driver, read_made = pool.submit(face_points, spec, driver_bgr), pool.submit(face_points, spec, made_512)
        follows = follow_moves(face_moves(read_driver.result()), face_moves(read_made.result()))
    scored = {k: v for k, v in follows.items() if "error" in v}
    read = min(v["frames"] for v in follows.values()) >= len(made_512) / 2   # both faces read in half the frames at least
    # a driver that makes no move past the floor has nothing to stray from; a face not read is not measured
    error = (float(np.mean([v["error"] for v in scored.values()])) if scored else 0.0) if read else float("nan")
    correlation = float(np.mean([v["correlation"] for v in scored.values()])) if scored else float("nan")
    made_spike, driver_spike = brightness_spikes(made_512), brightness_spikes(driver_bgr)
    flicker = max(made_spike, default=0.0) - max(driver_spike, default=0.0)
    seconds["checks"] = round(time.time() - started - sum(seconds.values()), 2)

    vd, lim = voice_direction(), PORTRAIT_LIMITS
    median_cos = float(np.median(cosines)) if cosines else float("nan")

    def row(id: str, kind: str, ok: bool, value: Any, limit: Any, reason: str) -> dict[str, Any]:
        measured = value is not None and not (isinstance(value, float) and math.isnan(value))
        return vd.rr.check(id, kind, "pass" if ok and measured else "fail", round(value, 4) if measured else vd.rr.NOT_MEASURED,
                           limit, tool="video.portrait_animate", reason=None if ok and measured else reason)
    checks = [
        row("identity_cosine", "blocker", median_cos >= lim["identity_min_cosine"], median_cos,
            {"min": lim["identity_min_cosine"]}, "the animated face does not read as the source's person (SFace, the "
            "median over every fifth frame): a turn past what the still shows, or a source face too small or soft"),
        row("expression_error", "blocker", error <= lim["expression_max_error"], error, {"max": lim["expression_max_error"]},
            "the face's moves stray from the driver's (MediaPipe, a share of each move's range): read follows in the "
            "report for the move that strays"),
        row("expression_correlation", "warning", correlation >= lim["expression_min_correlation"], correlation,
            {"min": lim["expression_min_correlation"]}, "the face's moves keep the driver's timing only loosely"),
        row("flicker_levels", "blocker", flicker <= lim["flicker_max_levels"], flicker, {"max": lim["flicker_max_levels"]},
            "the face's brightness jumps between frames more than the driver's own does"),
        row("outside_face_unchanged", "blocker", outside_diff == 0, float(outside_diff), {"max": 0},
            "a pixel outside the pasted face changed from the source"),
    ]
    vd.write_metrics("video.portrait_animate", inputs={name: vd.sha256_file(p[name]) for name in ("source", "driving")},
                     thresholds=dict(lim), checks=checks,
                     quality={"identity_cosine": min(1.0, max(0.0, (median_cos - lim["identity_min_cosine"]) /
                                                              (1 - lim["identity_min_cosine"]))) if cosines else 0.0},
                     extra={"facts": {"frames": len(made_512), "fps": round(clip.fps, 4), "follows": follows,
                                      "identity": {"median": round(median_cos, 4) if cosines else None,
                                                   "worst": round(min(cosines), 4) if cosines else None,
                                                   "stills": len(cosines),
                                                   "driver_against_source": None if held is None or performer is None else
                                                   round(float(matcher.match(performer, held, cv2.FaceRecognizerSF_FR_COSINE)), 4)},
                                      "flicker": {"made_max_levels": round(max(made_spike, default=0.0), 3),
                                                  "driver_max_levels": round(max(driver_spike, default=0.0), 3)}}})
    print(json.dumps({"portrait_seconds": seconds, "landmarks_device": landmarks_on}), flush=True)
    report({"op": "video.portrait_animate", "consent": granted, "frames": len(made_512), "width": source.shape[1], "height": source.shape[0],
            "fps": round(clip.fps, 4), "motion": p.get("motion", "all"), "strength": strength,
            "face_box": [round(float(v), 1) for v in cv2.boundingRect(np.argwhere(mask[..., 0] > 0)[:, ::-1].astype(np.int32))],
            "sound": "the driver's" if clip.sound else None,
            "model": "LivePortrait (MIT), KlingTeam/LivePortrait, its human weights; faces found by YuNet (MIT)",
            "note": "the still's person with the driver's moves; read out/metrics.json before using the take"}, started)


# -- mocap ------------------------------------------------------------------------------------------------------------

def beside(name: str) -> Any:
    """A module beside this file, loaded by path once (``-I`` keeps this folder off ``sys.path``)."""
    import importlib.util  # noqa: PLC0415

    stem = name.removesuffix(".py")
    if stem not in sys.modules:
        found = importlib.util.spec_from_file_location(stem, Path(__file__).with_name(name))
        module = importlib.util.module_from_spec(found)
        sys.modules[stem] = module
        found.loader.exec_module(module)
    return sys.modules[stem]


def mocap_retarget(spec: Mapping[str, Any], bvh: Path, p: Mapping[str, Any]) -> dict[str, Any]:
    """The BVH on ``params.figure`` by ``motion_build.py`` in the image's Blender, the step ``motion.retarget`` runs,
    its outputs under ``out/retarget/``; its report's bone map, scale, limb errors and cleanup scores come back."""
    options = {}
    if p.get("options"):
        try:
            options = json.loads(Path(p["options"]).read_text())
        except (OSError, ValueError) as error:
            fail(f"options is not a JSON file: {error}")
        if not isinstance(options, dict):
            fail("options is a JSON object {schema?, bone_map?, cleanup?}")
    folder = (OUT / "retarget").resolve()
    folder.mkdir(parents=True, exist_ok=True)
    build = {"figure": str(Path(p["figure"]).resolve()), "options": options, "name": p.get("name", "mocap"),
             "animation": None, "fps": None, "out": str(folder), "source": str(bvh.resolve())}
    Path(".motion_build.json").write_text(json.dumps(build))
    done = subprocess.run([spec["tools"]["blender"], "-b", "--factory-startup", "--disable-autoexec", "-noaudio", "--python-exit-code", "3",
                           "--python", str(Path(__file__).with_name("motion_build.py")), "--",
                           str(Path(".motion_build.json").resolve())], capture_output=True, text=True)
    if done.returncode or not (folder / "report.json").is_file():
        fail(f"the retarget onto {p['figure']} did not finish: {(done.stderr or done.stdout)[-300:]}")
    facts = json.loads((folder / "report.json").read_text())
    return {key: facts[key] for key in ("bone_map", "scale", "limbs", "cleanup") if key in facts}


def mocap(spec: Mapping[str, Any]) -> None:
    """MoCapAnything V2 (MIT) on a filmed body, checked, and optionally put on a figure (``mocap.py``)."""
    started = time.time()
    mo, mc = beside("mocap.py"), beside("motion_core.py")
    try:
        facts = mo.run(spec, mc, lambda bvh, p: mocap_retarget(spec, bvh, p))
    except mo.MocapRefusal as refusal:
        mo.note_refusal(refusal)
        fail(str(refusal))
    report({"op": "video.mocap", **facts,
            "models": {"motion": "MoCapAnything V2 (MIT), kehong/MoCapAnythingV2-weights",
                       "image": "DINOv2-L (Apache-2.0), facebook/dinov2-large, half precision",
                       "matte": "BiRefNet lite (MIT), the image's rembg birefnet-general-lite",
                       "check": "MediaPipe Pose Landmarker full (Apache-2.0)"},
            "note": "the travel is read from the subject's box in a still camera: a crouch reads as a step away, and a "
                    "moving camera moves the figure"}, started)


VERBS: dict[str, Callable[[Mapping[str, Any]], None]] = {
    "speak": speak, "direct": direct, "lip_sync": lip_sync, "grade_match": grade_match, "relight": relight, "interpolate": interpolate,
    "upscale": upscale, "from_audio": from_audio, "geometry": geometry, "lift_to_splat": lift_to_splat,
    "portrait_animate": portrait_animate, "mocap": mocap}


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in VERBS:
        print(f"usage: ml_media.py {'|'.join(VERBS)} <spec json>", file=sys.stderr)
        return 2
    os.environ.update({"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"})
    OUT.mkdir(exist_ok=True)
    try:
        VERBS[argv[1]](json.loads(argv[2]))
    except MlFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        return 1
    except Exception as failure:  # noqa: BLE001 - whatever a model or a decoder raises is the call's plain reason
        print(f"TOOL_FAILED {argv[1]} stopped: {type(failure).__name__}: {str(failure)[:300]}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
