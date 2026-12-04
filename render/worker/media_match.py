#!/usr/bin/env python3
"""Four small CPU operations over models the image's tool groups carry: is this the same face (``video.face_match``), is
this the same voice (``audio.speaker_match``), how far is everything (``video.depth``) and fill this hole
(``image.inpaint``).

``tool_run.py`` runs one function a call with ``{params, ffmpeg, ffprobe, models, codec}`` in the working folder; outputs
go under ``out/``, and a reason it cannot finish is a ``MatchFailure``. The two matches are measures with the model
makers' own thresholds, never a proof of identity.

- ``face_match``: YuNet (MIT) finds the largest face, SFace (Apache-2.0) compares it: a cosine, the same person at 0.363
  by SFace's own figure.
- ``speaker_match``: SpeechBrain's ECAPA-TDNN (Apache-2.0): a cosine over each 3 s of speech, the same speaker at 0.25 by
  SpeechBrain's own figure.
- ``depth``: Video Depth Anything Small (Apache-2.0): relative depth, steady over time, never metres.
- ``inpaint``: LaMa (Apache-2.0) on a square around the hole; every pixel outside the mask stays.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Mapping

OUT, SCRATCH = Path("out"), Path()   # ``run`` makes SCRATCH, so no scratch name meets a caller's input
LOCAL = ("-protocol_whitelist", "file,pipe")
FACE_SAME, VOICE_SAME, VOICE_WINDOW_S = 0.363, 0.25, 3.0
MAX_SIDE, MAX_SUBJECT, MAX_REFERENCE = 1280, 240, 16


class MatchFailure(Exception):
    """The plain reason a call cannot finish."""


class MatchAbsent(MatchFailure):
    """The image does not carry the model."""


def _model(spec: Mapping[str, Any], name: str) -> Path:
    path = Path(str(spec["models"])) / name
    if not path.exists():
        raise MatchAbsent(f"this image does not carry the model {name}")
    return path


def _ffmpeg(spec: Mapping[str, Any], *args: Any) -> None:
    done = subprocess.run([spec["ffmpeg"], "-nostdin", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)
    if done.returncode:
        raise MatchFailure(f"FFmpeg could not read it: {done.stderr.strip()[-240:]}")


def _report(doc: Mapping[str, Any]) -> None:
    (OUT / "report.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


def _stills(spec: Mapping[str, Any], source: str, folder: str, every_s: float, most: int) -> list[Path]:
    """A picture as one still; a clip's still every ``every_s``, at most ``most`` of them."""
    folder = SCRATCH / folder
    folder.mkdir()
    fit = f"scale=w='min({MAX_SIDE},iw)':h='min({MAX_SIDE},ih)':force_original_aspect_ratio=decrease"
    _ffmpeg(spec, *LOCAL, "-i", source, "-map", "0:v:0", "-vf", f"fps=1/{every_s:g}:round=up:start_time=0,{fit}", "-frames:v",
            most, f"{folder}/%05d.png")
    if not list(folder.iterdir()):   # a picture, or a clip shorter than one step
        _ffmpeg(spec, *LOCAL, "-i", source, "-map", "0:v:0", "-vf", fit, "-frames:v", 1, f"{folder}/00001.png")
    return sorted(folder.glob("*.png"))


def face_match(spec: Mapping[str, Any]) -> None:
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    p = spec["params"]
    zoo = _model(spec, "opencv-zoo")
    finder = _model(spec, "opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx")
    matcher = cv2.FaceRecognizerSF.create(str(zoo / "face_recognition_sface/face_recognition_sface_2021dec.onnx"), "")

    def feature(path: Path) -> Any:
        picture = cv2.imread(str(path))
        height, width = picture.shape[:2]
        _, faces = cv2.FaceDetectorYN.create(str(finder), "", (width, height), 0.6, 0.3, 5000).detect(picture)
        if faces is None:
            return None
        return matcher.feature(matcher.alignCrop(picture, max(faces, key=lambda f: f[2] * f[3])))

    every = float(p.get("every_s", 1.0))
    reference = [f for f in map(feature, _stills(spec, p["reference"], "reference", every, MAX_REFERENCE)) if f is not None]
    if not reference:
        raise MatchFailure("no face was found in the reference")
    rows = []
    for k, path in enumerate(_stills(spec, p["subject"], "subject", every, int(p.get("max_stills", 120)))):
        found = feature(path)
        rows.append({"time_s": round(k * every, 3), "cosine": None if found is None else round(float(np.median(
            [matcher.match(found, r, cv2.FaceRecognizerSF_FR_COSINE) for r in reference])), 4)})
    got = [row["cosine"] for row in rows if row["cosine"] is not None]
    if not got:
        raise MatchFailure("no face was found in the subject")
    _report({"op": "video.face_match", "reference_faces": len(reference), "stills": rows, "stills_with_face": len(got),
             "median_cosine": round(float(np.median(got)), 4), "worst": min((r for r in rows if r["cosine"] is not None),
                                                                           key=lambda r: r["cosine"]),
             "same_person_from": FACE_SAME, "stills_under_it": sum(c < FACE_SAME for c in got),
             "note": "a measure with the model's own threshold, not proof of who it is; the largest face of each still is read"})


def speaker_match(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415
    import torch  # noqa: PLC0415
    from speechbrain.inference.speaker import EncoderClassifier  # noqa: PLC0415

    p, source = spec["params"], _model(spec, "spkrec-ecapa-voxceleb")
    ear = EncoderClassifier.from_hparams(source=str(source), savedir=str(SCRATCH / "ear"), run_opts={"device": "cpu"},
                                         overrides={"pretrained_path": str(source)})

    def voice(samples: Any) -> Any:
        with torch.inference_mode():
            made = ear.encode_batch(torch.from_numpy(samples)[None]).reshape(-1).numpy()
        return made / (np.linalg.norm(made) + 1e-9)

    def read(name: str) -> Any:
        _ffmpeg(spec, *LOCAL, "-i", p[name], "-map", "0:a:0", "-t", 600, "-ac", 1, "-ar", 16000, "-c:a", "pcm_f32le", SCRATCH / f"{name}.wav")
        samples, _ = soundfile.read(str(SCRATCH / f"{name}.wav"), dtype="float32")
        if len(samples) < 16000:
            raise MatchFailure(f"the {name} is under a second")
        return samples

    reference, subject = voice(read("reference")), read("subject")
    step, loudest, rows = int(VOICE_WINDOW_S * 16000), float(np.sqrt(np.mean(subject ** 2))), []
    for at in range(0, max(1, len(subject) - step // 2), step):
        part = subject[at:at + step]
        if len(part) < 16000 or float(np.sqrt(np.mean(part ** 2))) < 0.1 * loudest:
            continue   # too short or near silence: nobody is speaking
        rows.append({"time_s": round(at / 16000, 2), "cosine": round(float(voice(part) @ reference), 4)})
    whole = round(float(voice(subject) @ reference), 4)
    _report({"op": "audio.speaker_match", "whole_cosine": whole, "windows": rows, "window_s": VOICE_WINDOW_S,
             "worst": min(rows, key=lambda r: r["cosine"]) if rows else None, "same_speaker_from": VOICE_SAME,
             "note": "a measure with the model's own threshold, not proof of who speaks; music and noise lower it"})


def depth(spec: Mapping[str, Any]) -> None:
    import sys  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    p = spec["params"]
    folder = _model(spec, "video-depth-anything-small")
    sys.path.insert(0, str(folder / "src"))
    from video_depth_anything.video_depth import VideoDepthAnything  # noqa: PLC0415

    probe = subprocess.run([spec["ffprobe"], "-v", "error", *LOCAL, "-select_streams", "v:0", "-show_entries",
                            "stream=r_frame_rate,avg_frame_rate", "-of", "json", p["video"]], capture_output=True, text=True)
    streams = json.loads(probe.stdout or "{}").get("streams") or []
    if probe.returncode or not streams:
        raise MatchFailure(f"{p['video']} is not a readable clip")
    rate = next((r for r in (streams[0].get("r_frame_rate"), streams[0].get("avg_frame_rate"))
                 if r and r.partition("/")[2] not in ("", "0") and 1 <= float(r.partition("/")[0]) / float(r.partition("/")[2]) <= 120), None)
    if rate is None:
        raise MatchFailure(f"{p['video']} has no usable frame rate")
    side = int(p.get("side", 1280))
    stills = SCRATCH / "stills"
    stills.mkdir()
    _ffmpeg(spec, *LOCAL, "-i", p["video"], "-map", "0:v:0", "-fps_mode", "cfr", "-r", rate, "-frames:v", int(p.get("max_frames", 120)),
            "-vf", f"scale=w='min({side},iw)':h='min({side},ih)':force_original_aspect_ratio=decrease:force_divisible_by=2", stills / "%05d.png")
    paths = sorted(stills.glob("*.png"))
    if not paths:
        raise MatchFailure("no frame was read from the video")
    frames = np.stack([np.asarray(Image.open(path).convert("RGB")) for path in paths])
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        import os  # noqa: PLC0415
        torch.set_num_threads(os.cpu_count() or 8)
    net = VideoDepthAnything(encoder="vits", features=64, out_channels=[48, 96, 192, 384])
    net.load_state_dict(torch.load(folder / "video_depth_anything_vits.pth", map_location="cpu", weights_only=True), strict=True)
    net = net.to(device).eval()
    with torch.inference_mode():
        found, _ = net.infer_video_depth(frames, 24, input_size=518 if device == "cuda" else 280, device=device, fp32=True)
    found = np.asarray(found, np.float32)
    low, high = float(np.percentile(found, 0.5)), float(np.percentile(found, 99.5))
    levels = (np.clip((found - low) / max(1e-6, high - low), 0, 1) * 65535).round().astype("<u2")
    height, width = levels.shape[1:]
    h264 = (spec.get("codec") or "h264") == "h264"
    raw = ("-f", "rawvideo", "-pix_fmt", "gray16le", "-s", f"{width}x{height}", "-r", rate, "-i", SCRATCH / "depth.raw")
    (SCRATCH / "depth.raw").write_bytes(levels.tobytes())
    _ffmpeg(spec, *raw, "-c:v", "ffv1", "-pix_fmt", "gray16le", OUT / "depth.mkv")
    _ffmpeg(spec, *raw, *(("-c:v", "libx264", "-crf", 14) if h264 else ("-c:v", "libvpx-vp9", "-crf", 20, "-b:v", 0)),
            "-pix_fmt", "yuv420p", OUT / ("depth.mp4" if h264 else "depth.webm"))
    _report({"op": "video.depth", "frames": len(paths), "frame_rate": rate, "size": [width, height],
             "nearest_is": "white", "steadiness": round(float(np.mean(np.abs(np.diff(levels.astype(np.float32) / 65535, axis=0))))
                                                        if len(paths) > 1 else 0.0, 5),
             "note": "relative depth over the whole clip, never metres; depth.mkv is 16-bit and lossless"})


def inpaint(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415
    import onnxruntime  # noqa: PLC0415
    from PIL import Image, ImageFilter  # noqa: PLC0415

    p = spec["params"]
    net = onnxruntime.InferenceSession(str(_model(spec, "lama/lama_fp32.onnx")), providers=["CPUExecutionProvider"])
    inputs = {i.name: i for i in net.get_inputs()}
    mask_name = next(n for n in inputs if "mask" in n.lower())
    image_name = next(n for n in inputs if n != mask_name)
    side = inputs[image_name].shape[-1]
    side = side if isinstance(side, int) else 512
    try:
        opened = Image.open(p["image"])
        alpha = opened.convert("RGBA").getchannel("A") if "A" in opened.getbands() or "transparency" in opened.info else None
        picture = opened.convert("RGB")
        mask = Image.open(p["mask"])
        mask = (mask.getchannel("A") if mask.mode in ("RGBA", "LA") and mask.convert("L").getextrema() == (255, 255) else mask.convert("L"))
    except OSError as error:
        raise MatchFailure(f"a picture could not be read: {str(error)[:160]}") from None
    if mask.size != picture.size:
        raise MatchFailure(f"the mask is {mask.size[0]}x{mask.size[1]} and the picture {picture.size[0]}x{picture.size[1]}")
    grow, hole = int(p.get("grow", 4)), mask.point(lambda v: 255 if v > 127 else 0)
    for _ in range(grow):   # one pixel at a time: a single wide filter costs its square
        hole = hole.filter(ImageFilter.MaxFilter(3))
    box = hole.getbbox()
    if box is None:
        raise MatchFailure("the mask is empty: white marks what to remove")
    want = 2 * max(box[2] - box[0], box[3] - box[1], side // 2)
    area = tuple(v for k in (0, 1) for v in _span(box[k], box[k + 2], min(want, picture.size[k]), picture.size[k]))
    area = (area[0], area[2], area[1], area[3])
    crop, gap = picture.crop(area), hole.crop(area)
    square = max(crop.size)   # the model draws a square: a crop the picture cuts short repeats its last row or column
    pad = ((0, square - crop.size[1]), (0, square - crop.size[0]))
    whole = Image.fromarray(np.pad(np.asarray(crop), (*pad, (0, 0)), mode="edge"))
    marks = Image.fromarray(np.pad(np.asarray(gap), pad))
    small = np.asarray(whole.resize((side, side), Image.Resampling.LANCZOS), np.float32).transpose(2, 0, 1)[None] / 255.0
    marked = (np.asarray(marks.resize((side, side)), np.float32)[None, None] > 0).astype(np.float32)
    made = net.run(None, {image_name: small, mask_name: marked})[0][0].transpose(1, 2, 0)
    made = made * 255.0 if float(made.max()) <= 1.5 else made
    fill = Image.fromarray(np.clip(made, 0, 255).astype(np.uint8)).resize((square, square), Image.Resampling.LANCZOS)
    fill = fill.crop((0, 0, *crop.size))
    soft = gap.filter(ImageFilter.GaussianBlur(1.5)) if grow >= 2 else gap
    inside = Image.composite(soft, Image.new("L", gap.size, 0), gap)   # the soft edge stays inside the grown mask
    result = picture.copy()
    result.paste(Image.composite(fill, crop, inside), area[:2])
    kept = np.asarray(hole) == 0
    changed = int(np.abs(np.asarray(result, np.int16) - np.asarray(picture, np.int16))[kept].max(initial=0))
    if alpha is not None:
        result.putalpha(alpha)
    result.save(OUT / "filled.png")
    _report({"op": "image.inpaint", "size": list(picture.size), "hole_px": int(np.count_nonzero(~kept)),
             "area": list(area), "outside_mask_max_abs_diff": changed, "scale": round(side / square, 4),
             "note": "the fill is invented; a scale under 1 means it was drawn smaller than the hole and enlarged"})


def _span(low: int, high: int, want: int, most: int) -> tuple[int, int]:
    """``want`` pixels around ``low`` to ``high``, inside 0 to ``most``."""
    start = max(0, min((low + high) // 2 - want // 2, most - want))
    return start, start + want


OPS = {"face_match": face_match, "speaker_match": speaker_match, "depth": depth, "inpaint": inpaint}


def run(verb: str, spec: Mapping[str, Any]) -> None:
    global SCRATCH  # noqa: PLW0603 - one call a process
    OUT.mkdir(exist_ok=True)
    try:
        with tempfile.TemporaryDirectory() as scratch:
            SCRATCH = Path(scratch)
            OPS[verb](spec)
    except MatchFailure:
        raise
    except Exception as error:  # noqa: BLE001 - whatever a model or a decoder raises is the call's plain reason
        raise MatchFailure(f"it stopped: {type(error).__name__}: {str(error)[:300]}") from None
