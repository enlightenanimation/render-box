#!/usr/bin/env python3
"""The GPU-class ML ops of one worker: speech to a direction, lip sync, a learned grade, relighting, smoother motion and
upscaling.

``python -I ml_media.py <verb> <spec json>`` runs one verb in ``/work/scratch`` with the interpreter the image's record
names ``python.mlg`` (PyTorch with CUDA, which also runs on a CPU machine). The spec is ``{params, inputs, room,
tools: {ffmpeg, ffprobe, models, seedvr2}, codec}``; outputs go under ``out/``. Every verb picks the GPU when PyTorch
sees one and the CPU otherwise; ``upscale`` needs the GPU. A verb that cannot finish prints ``TOOL_FAILED <reason>`` and
exits 1. No verb uses the network: the weights are in the image at pinned revisions (``images/ml/models.txt``).

- ``speak``: Qwen3-TTS 1.7B (Apache-2.0), CustomVoice (nine preset voices) or VoiceDesign (a voice in words).
- ``lip_sync``: MuseTalk 1.5 (MIT) with sd-vae-ft-mse (MIT) and Whisper tiny (Apache-2.0) on MediaPipe's face
  landmarks. The published MuseTalk crop and blend use a face finder and a face parser this image does not carry, so
  the crop and the matte here come from the landmarks.
- ``grade_match``: ModFlows (MIT), its colour flow sampled into a 33-point LUT, so the grade stays editable.
- ``relight``: Depth Anything V2 Small (Apache-2.0), normals from its depth, one directional light.
- ``interpolate``: FILM (Apache-2.0). ``upscale``: SeedVR2 3B (Apache-2.0).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping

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


def report(doc: Mapping[str, Any], started: float) -> None:
    """``out/report.json`` without a clock (the call stays cacheable); the seconds go to the log."""
    (OUT / "report.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"device": device(), "work_s": round(time.time() - started, 2)}), flush=True)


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


def speak(spec: Mapping[str, Any]) -> None:
    import soundfile  # noqa: PLC0415
    import torch  # noqa: PLC0415

    p, started = spec["params"], time.time()
    lines = script(p["script"])
    takes, seed, language = int(p.get("takes", 1)), int(p.get("seed", 0)), str(p.get("language", "English"))
    if len(lines) * takes > int(spec["room"]) - 1:
        fail(f"{len(lines)} lines of {takes} takes are more files than one call writes: send fewer lines or takes")
    if device() == "cpu":
        torch.set_num_threads(os.cpu_count() or 8)
    from qwen_tts import Qwen3TTSModel  # noqa: PLC0415
    # A CPU without its own bfloat16 arithmetic (the t2d machines) takes 45 s a second of speech in it.
    precision = torch.bfloat16 if device() == "cuda" else torch.float32

    voices: dict[str, Any] = {}
    rows = []
    for k, line in enumerate(lines, start=1):
        design, direction = line.get("design", "").strip(), line.get("direction", "").strip()
        name = "qwen3-tts-voicedesign" if design else "qwen3-tts-customvoice"
        if name not in voices:
            voices[name] = Qwen3TTSModel.from_pretrained(model(spec, name), device_map=device(), dtype=precision,
                                                         attn_implementation="sdpa")
        for take in range(1, takes + 1):
            drawn = int(line.get("seed", seed + k - 1)) + take - 1
            torch.manual_seed(drawn)
            most = most_steps(line["text"])
            if design:
                wavs, rate = voices[name].generate_voice_design(text=line["text"], language=language, max_new_tokens=most,
                                                                instruct=f"{design} {direction}".strip())
            else:
                wavs, rate = voices[name].generate_custom_voice(
                    text=line["text"], language=language, speaker=line.get("voice", "ryan"), max_new_tokens=most,
                    **({"instruct": direction} if direction else {}))
            raw, wav = Path(f"raw_{k:02d}_{take:02d}.wav"), OUT / f"line_{k:02d}_take_{take:02d}.wav"
            soundfile.write(raw, wavs[0], rate, subtype="FLOAT")
            done = subprocess.run([spec["tools"]["ffmpeg"], "-nostdin", "-v", "error", "-n", "-i", str(raw), "-ac", "1",
                                   "-ar", "48000", "-c:a", "pcm_s24le", str(wav)], capture_output=True, text=True)
            if done.returncode:
                fail(f"a take could not be written: {done.stderr.strip()[:200]}")
            rows.append({"line": k, "take": take, "file": str(wav), "seed": drawn, "seconds": round(len(wavs[0]) / rate, 3),
                         "ran_on": len(wavs[0]) / rate >= 0.98 * most / STEPS_A_SECOND,
                         "voice": None if design else line.get("voice", "ryan"), "design": design, "direction": direction,
                         "text": line["text"], "model": name})
    report({"op": "audio.speak", "takes": rows, "sample_rate": 48000, "model_rate": rate, "language": language,
            "note": "a synthetic voice; nothing checks the words: read each take back with audio.transcribe. A take that "
                    "ran_on never ended by itself: take another seed"}, started)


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
    report({"op": "video.lip_sync", "frames": spoken, "frames_read": len(frames), "fps": clip.rate, "frames_with_face": len(ids),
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
    count, shown = 0, 0.0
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
        out.put((np.clip(linear, 0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8))
        lamp.put(np.repeat((lit * 255).round().astype(np.uint8)[..., None], 3, 2))
        far.put(np.repeat((np.clip(z, 0, 1) * 255).round().astype(np.uint8)[..., None], 3, 2))
        count += 1
    for writer in (out, lamp, far):
        writer.close()
    if not count:
        fail(f"{p['video']} has no frames")
    report({"op": "video.relight", "frames": count, "stopped_at_max_frames": count == limit, "azimuth": p.get("azimuth", -45), "elevation": p.get("elevation", 25),
            "light_rgb": [round(c, 4) for c in rgb], "key": key, "ambient": ambient, "mean_light": round(shown / count, 4),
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

    before, count, made = None, 0, 0
    with torch.no_grad():
        for frame in clip.frames(limit):
            if before is not None:
                a, b = tensor(before), tensor(frame)
                for k in range(1, factor):
                    x = film(a, b, torch.full((1, 1), k / factor, device=dev))[0, :, :clip.height, :clip.width]
                    out.put((x.clamp(0, 1) * 255).round().byte().permute(1, 2, 0).cpu().numpy()[..., ::-1])
                    made += 1
            out.put(frame)
            before, count = frame, count + 1
        if before is None:
            fail(f"{p['video']} has no frames")
        for _ in range(factor - 1):   # the last frame holds, so the clip keeps its length
            out.put(np.ascontiguousarray(before))
    out.close()
    report({"op": "video.interpolate", "factor": factor, "frames_in": count, "frames_made": made,
            "stopped_at_max_frames": count == limit,
            "rate_in": clip.rate, "rate_out": f"{int(n) * factor}/{d or 1}"}, started)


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
    for name in names:
        picture = cv2.imread(str(name))
        out.put(picture[:first.shape[0] // 2 * 2, :first.shape[1] // 2 * 2])
    out.close()
    report({"op": "video.upscale", "frames": len(names), "stopped_at_max_frames": count == limit, "from": [clip.width, clip.height],
            "to": [first.shape[1], first.shape[0]],
            "note": "detail is invented by the model: do not use it as evidence of what a camera saw"}, started)


VERBS: dict[str, Callable[[Mapping[str, Any]], None]] = {
    "speak": speak, "lip_sync": lip_sync, "grade_match": grade_match, "relight": relight, "interpolate": interpolate,
    "upscale": upscale}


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
