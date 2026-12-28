#!/usr/bin/env python3
"""Five small CPU operations over models the image's tool groups carry: is this the same face (``video.face_match``), is
this the same voice (``audio.speaker_match``), how far is everything (``video.depth``), fill this hole
(``image.inpaint``) and does this rendered face move with its line (``face.readback``).

``tool_run.py`` runs one function a call with ``{params, ffmpeg, ffprobe, models, codec}`` in the working folder; outputs
go under ``out/``, and a reason it cannot finish is a ``MatchFailure``. The two matches are measures with the model
makers' own thresholds, never a proof of identity.

- ``face_match``: YuNet (MIT) finds the largest face, SFace (Apache-2.0) compares it: a cosine, the same person at 0.363
  by SFace's own figure.
- ``speaker_match``: SpeechBrain's ECAPA-TDNN (Apache-2.0): a cosine over each 3 s of speech, the same speaker at 0.25 by
  SpeechBrain's own figure.
- ``depth``: Video Depth Anything Small (Apache-2.0): relative depth, steady over time, never metres.
- ``inpaint``: LaMa (Apache-2.0) on a square around the hole; every pixel outside the mask stays.
- ``face_readback``: MediaPipe's Face Landmarker (Apache-2.0) reads a rendered face back: the mouth's opening against
  the line's loudness (lip-sync lag in frames), and its blendshape scores against the authored ARKit track.
"""
from __future__ import annotations

import functools
import hashlib
import json
import math
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Mapping, Sequence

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


@functools.lru_cache(maxsize=1)
def voice_ear(source: str) -> Any:
    """The speaker model, loaded once a process: importing SpeechBrain and reading it is most of a short call."""
    from speechbrain.inference.speaker import EncoderClassifier  # noqa: PLC0415

    with tempfile.TemporaryDirectory() as links:   # where it collects the model's files, read before it returns
        return EncoderClassifier.from_hparams(source=source, savedir=links, run_opts={"device": "cpu"},
                                              overrides={"pretrained_path": source})


#: The references a held process has heard, by the hash of their samples: many takes are compared with one voice.
HEARD: dict[str, Any] = {}
HEARD_MAX = 64


def speaker_match(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415
    import torch  # noqa: PLC0415

    p = spec["params"]
    ear = voice_ear(str(_model(spec, "spkrec-ecapa-voxceleb")))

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

    wanted = read("reference")
    name = hashlib.sha256(wanted.tobytes()).hexdigest()
    if name not in HEARD:
        if len(HEARD) >= HEARD_MAX:
            HEARD.clear()
        HEARD[name] = voice(wanted)
    reference, subject = HEARD[name], read("subject")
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


def _lama_fill(net: Any, image_name: str, mask_name: str, side: int, picture: Any, mask: Any, grow: int) -> tuple:
    """LaMa's fill of the white of ``mask`` (grown by ``grow`` pixels) in ``picture``, drawn on a square crop around
    the hole: the filled picture, the grown hole, the crop and the model's side and square (``image.inpaint``,
    ``image.depth_layers``)."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageFilter  # noqa: PLC0415

    hole = mask.point(lambda v: 255 if v > 127 else 0)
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
    return result, hole, area, square


def inpaint(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415
    import onnxruntime  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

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
    grow = int(p.get("grow", 4))
    result, hole, area, square = _lama_fill(net, image_name, mask_name, side, picture, mask, grow)
    kept = np.asarray(hole) == 0
    changed = int(np.abs(np.asarray(result, np.int16) - np.asarray(picture, np.int16))[kept].max(initial=0))
    if alpha is not None:
        result.putalpha(alpha)
    result.save(OUT / "filled.png")
    _report({"op": "image.inpaint", "size": list(picture.size), "hole_px": int(np.count_nonzero(~kept)),
             "area": list(area), "outside_mask_max_abs_diff": changed, "scale": round(side / square, 4),
             "note": "the fill is invented; a scale under 1 means it was drawn smaller than the hole and enlarged"})


#: image.depth_layers: at most this many layers, and the k-means steps that place the depth bands.
MOST_LAYERS, BAND_STEPS = 8, 40


def _still_depth(spec: Mapping[str, Any], rgb: Any) -> Any:
    """Relative depth of one picture (near is 1, far 0) with Video Depth Anything Small, the model video.depth runs."""
    import sys  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    folder = _model(spec, "video-depth-anything-small")
    sys.path.insert(0, str(folder / "src"))
    from video_depth_anything.video_depth import VideoDepthAnything  # noqa: PLC0415
    net = VideoDepthAnything(encoder="vits", features=64, out_channels=[48, 96, 192, 384])
    net.load_state_dict(torch.load(folder / "video_depth_anything_vits.pth", map_location="cpu", weights_only=True), strict=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    net = net.to(device).eval()
    with torch.inference_mode():
        found, _ = net.infer_video_depth(np.stack([rgb, rgb]), 24, input_size=518, device=device, fp32=True)
    d = np.asarray(found, np.float32)[0]
    low, high = float(np.percentile(d, 0.5)), float(np.percentile(d, 99.5))
    return np.clip((d - low) / max(1e-6, high - low), 0, 1)


def _bands(depth: Any, count: int) -> tuple[Any, list[float]]:
    """Each pixel's band, 0 the farthest, by one-dimensional k-means on depth started at equal-area quantiles; the
    cuts are the midpoints between neighbouring band centres (starts spread evenly when quantiles repeat). Empty bands
    are dropped."""
    import numpy as np  # noqa: PLC0415
    sample = depth.ravel()[:: max(1, depth.size // 200_000)]
    centres = np.quantile(sample, (np.arange(count) + 0.5) / count)
    if np.unique(centres).size < count:     # one plane fills several quantiles (flat art): start evenly over the range
        centres = np.linspace(float(sample.min()), float(sample.max()), count)
    for _ in range(BAND_STEPS):
        cuts = (centres[1:] + centres[:-1]) / 2
        which = np.searchsorted(cuts, sample)
        moved = np.array([sample[which == k].mean() if np.any(which == k) else centres[k] for k in range(count)])
        if np.allclose(moved, centres, atol=1e-5):
            break
        centres = np.sort(moved)
    cuts = [float(c) for c in (centres[1:] + centres[:-1]) / 2]
    band = np.searchsorted(np.array(cuts), depth)
    used = [k for k in range(count) if np.any(band == k)]
    remap = np.zeros(count, np.int64)
    remap[used] = np.arange(len(used))
    return remap[band], [cuts[k - 1] for k in used[1:]]


def _extend(rgb: Any, own: Any, into: Any, steps: int) -> tuple[Any, Any]:
    """``rgb`` grown outward from ``own`` into ``into`` by ``steps`` pixels, each new pixel the mean of its already
    set neighbours: the edge colours carried under a nearer layer so a parallax move shows no gap."""
    import numpy as np  # noqa: PLC0415
    have, colour = own.copy(), np.where(own[..., None], rgb, 0).astype(np.float32)
    for _ in range(steps):
        total, count = np.zeros_like(colour), np.zeros(have.shape, np.float32)
        inked, ones = colour * have[..., None], have.astype(np.float32)
        h, w = have.shape
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            to = (slice(max(dy, 0), h + min(dy, 0)), slice(max(dx, 0), w + min(dx, 0)))   # shifted, never wrapped
            at = (slice(max(-dy, 0), h + min(-dy, 0)), slice(max(-dx, 0), w + min(-dx, 0)))
            total[to] += inked[at]
            count[to] += ones[at]
        new = ~have & into & (count > 0)
        if not new.any():
            break
        colour[new] = total[new] / count[new][:, None]
        have = have | new
    return colour.round().astype(np.uint8), have


def depth_layers(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    p = spec["params"]
    count, reveal, plate = int(p.get("layers", 4)), int(p.get("reveal", 24)), str(p.get("plate_fill", "lama"))
    try:
        opened = Image.open(p["image"])
        alpha = np.asarray(opened.convert("RGBA").getchannel("A")) if "A" in opened.getbands() else None
        picture = opened.convert("RGB")
    except OSError as error:
        raise MatchFailure(f"the picture could not be read: {str(error)[:160]}") from None
    width, height = picture.size
    if max(width, height) > 4096:
        raise MatchFailure(f"the picture is {width}x{height}; split a picture of at most 4096 px a side")
    rgb = np.asarray(picture)
    if p.get("depth"):
        given = Image.open(p["depth"])
        if given.size != picture.size:
            raise MatchFailure(f"the depth picture is {given.size[0]}x{given.size[1]} and the art {width}x{height}")
        d = np.asarray(given.convert("I;16") if given.mode.startswith("I") else given.convert("L"), np.float32)
        d = (d - d.min()) / max(1e-6, float(d.max() - d.min()))
        source = "given"
    else:
        d = _still_depth(spec, rgb)
        source = "Video Depth Anything Small"
    band, cuts = _bands(d, count)
    made = int(band.max()) + 1
    layers, rows = [], []
    for k in range(made):
        own = band == k
        if k == 0:   # the back plate: whole, with everything nearer filled in, so no move shows a hole
            hole = Image.fromarray((~own).astype(np.uint8) * 255)
            if plate == "lama" and (~own).any():
                import onnxruntime  # noqa: PLC0415
                net = onnxruntime.InferenceSession(str(_model(spec, "lama/lama_fp32.onnx")), providers=["CPUExecutionProvider"])
                inputs = {i.name: i for i in net.get_inputs()}
                mask_name = next(n for n in inputs if "mask" in n.lower())
                image_name = next(n for n in inputs if n != mask_name)
                side = inputs[image_name].shape[-1]
                filled, _, _, _ = _lama_fill(net, image_name, mask_name, side if isinstance(side, int) else 512,
                                             picture, hole, 0)
                colour = np.where(own[..., None], rgb, np.asarray(filled))
            else:
                colour, _ = _extend(rgb, own, np.ones_like(own), max(width, height))
            cover = np.ones_like(own)
        else:   # a nearer layer: its own pixels, carried reveal px under the layers nearer still
            colour, cover = _extend(rgb, own, band > k, reveal)
        a = (cover * 255).astype(np.uint8)
        if alpha is not None:
            a = np.where(own, alpha, np.minimum(a, alpha))
        name = f"layer_{k:02d}.png"
        Image.fromarray(np.dstack([colour, a])).save(OUT / name)
        layers.append((colour, a))
        rows.append({"file": name, "band": k, "depth_from": round(([0.0] + cuts)[k], 4),
                     "depth_to": round((cuts + [1.0])[k], 4), "share": round(float(own.mean()), 4),
                     "extra_px": int(np.count_nonzero((a > 0) & ~own))})
    Image.fromarray((d * 65535).round().astype(np.uint16)).save(OUT / "depth.png")
    # Back to front, over: every pixel's own layer is the nearest with ink there, so the stack is the art.
    stack = np.zeros((height, width, 3), np.float32)
    for colour, a in layers:
        w = a[..., None].astype(np.float32) / 255
        stack = colour * w + stack * (1 - w)
    diff = np.abs(stack.round() - rgb.astype(np.float32))
    if alpha is not None:
        diff = diff[alpha > 0]
    _report({"op": "image.depth_layers", "size": [width, height], "depth": source, "asked": count, "layers": rows,
             "plate_fill": plate, "reveal_px": reveal, "reassembled_max_abs_diff": int(diff.max(initial=0)),
             "note": "layer_00 is the farthest; the plate's filled part and every layer's extra pixels are invented"})


def _span(low: int, high: int, want: int, most: int) -> tuple[int, int]:
    """``want`` pixels around ``low`` to ``high``, inside 0 to ``most``."""
    start = max(0, min((low + high) // 2 - want // 2, most - want))
    return start, start + want


#: Face Landmarker's points for the inner lips and the face's height (forehead to chin).
UPPER_LIP, LOWER_LIP, BROW, CHIN = 13, 14, 10, 152
MOST_READBACK_FRAMES, READBACK_LAG = 1800, 8
#: The lip-sync search goes this far each way (s). A match under SYNC_LEAST, one at the search's end, or one no better than
#: SYNC_STANDS over the usual shift's is no lag at all: the mouth does not follow this line.
SYNC_REACH_S, SYNC_LEAST, SYNC_STANDS = 0.6, 0.4, 0.15
#: The look's points: inner and outer brow ends, eye corners and lids, mouth corners.
LOOK_POINTS = {"brow_in": (55, 285), "eye_in": (133, 362), "eye_out": (33, 263), "lid_up": (159, 386), "lid_low": (145, 374),
               "corner": (61, 291), "nose": (1,)}
#: A change of the look under this (percent of the distance between the eyes' outer corners) is within what the reading itself wanders.
LOOK_LEAST = 1.0


def lag_and_r(lead: Any, follow: Any, most: int) -> tuple[int | None, float | None]:
    """The shift in frames (``-most`` to ``most``) at which ``lead`` best matches ``follow``, and the correlation
    there: positive when ``lead`` comes that many frames after ``follow``. None for a series too short or flat."""
    import numpy as np  # noqa: PLC0415

    n = min(len(lead), len(follow))
    a, b = np.asarray(lead[:n], np.float64), np.asarray(follow[:n], np.float64)
    if n < 3 * most or a.std() < 1e-6 or b.std() < 1e-6:
        return None, None
    best = None
    for k in range(-most, most + 1):
        x, y = (a[k:], b[:n - k]) if k >= 0 else (a[:n + k], b[-k:])
        if x.std() < 1e-9 or y.std() < 1e-9:
            continue
        r = float(np.corrcoef(x, y)[0, 1])
        if best is None or r > best[1]:
            best = (k, r)
    return (best[0], round(best[1], 3)) if best else (None, None)


def lip_sync(opening: Sequence[float], loud: Sequence[float], fps: float) -> dict[str, Any]:
    """The mouth against the sound: ``in_time`` (True, False), the lag in frames where one shift clearly fits best (else
    None), the match there and at no shift, and why there is no lag."""
    import numpy as np  # noqa: PLC0415

    n = min(len(opening), len(loud))
    most = min(int(math.ceil(SYNC_REACH_S * fps)), n // 3)
    lag, r = lag_and_r(opening, loud, most) if most >= 2 else (None, None)
    if lag is None:
        return {"lag_frames": None, "correlation": None, "in_time": None, "why": "too short, or a mouth or a sound that never changes"}
    a, b = np.asarray(opening[:n], np.float64), np.asarray(loud[:n], np.float64)
    every = [float(np.corrcoef(a[max(0, k):n + min(0, k)], b[max(0, -k):n - max(0, k)])[0, 1]) for k in range(-most, most + 1)]
    here = {"correlation": r, "correlation_at_no_shift": round(every[most], 3), "searched_frames": most}
    why = (f"no shift matches ({r} at best; a whisper reads so too)" if r < SYNC_LEAST else
           "the best match lies at the end of the search" if abs(lag) == most else
           "every shift matches about as well" if r - float(np.median(every)) < SYNC_STANDS else None)
    if why:
        return {"lag_frames": None, **here, "in_time": False, "why": "not in time: " + why}
    return {"lag_frames": lag, **here, "in_time": abs(lag) <= 1}


def look_of(marks: Sequence[Any], aspect: float) -> dict[str, float]:
    """One face's look in percent of the distance between its eyes' outer corners, the head's tilt taken out: how high the
    inner brows sit over the eyes, how far apart they are, how open the lids are, how high the mouth's corners sit
    against the middle of the lips."""
    at = lambda i: (marks[i].x * aspect, marks[i].y)         # noqa: E731
    (ax, ay), (bx, by) = (at(i) for i in LOOK_POINTS["eye_out"])
    size = math.hypot(bx - ax, by - ay) or 1.0
    ux, uy = (bx - ax) / size, (by - ay) / size
    up = lambda i: (at(i)[0] * uy - at(i)[1] * ux) / size * 100     # noqa: E731 - against the picture's y, along the face
    mean = lambda key: sum(up(i) for i in LOOK_POINTS[key]) / len(LOOK_POINTS[key])    # noqa: E731
    (cx, cy), (dx, dy) = (at(i) for i in LOOK_POINTS["brow_in"])
    return {"brow_in_height": mean("brow_in") - mean("eye_in"), "brow_gap": 100 * math.hypot(dx - cx, dy - cy) / size,
            "lids_open": mean("lid_up") - mean("lid_low"),
            "corners_height": mean("corner") - (up(UPPER_LIP) + up(LOWER_LIP)) / 2}


def look_change(looks: Sequence[Mapping[str, float]], rest: Sequence[Mapping[str, float]]) -> dict[str, Any]:
    """The clip's median look against the rest's. ``shows`` names the changes a reading can tell from its own wander; with
    none, this tool cannot tell, which is not a face that does nothing."""
    import numpy as np  # noqa: PLC0415

    rows, shows = {}, []
    for key in rest[0]:
        still, now = np.array([v[key] for v in rest]), np.array([v[key] for v in looks])
        change = float(np.median(now) - np.median(still))
        rows[key] = {"rest": round(float(np.median(still)), 2), "clip": round(float(np.median(now)), 2), "change": round(change, 2)}
        if abs(change) >= max(LOOK_LEAST, 2 * float(still.std())):
            shows.append(key)
    return {"unit": "percent of the distance between the eyes' outer corners", "changes": rows, "shows": shows,
            **({} if shows else {"cannot_tell": "nothing past what the reading wanders by: look at the frames, this is no proof of a still face"})}


def _rate(spec: Mapping[str, Any], path: str) -> float:
    done = subprocess.run([spec["ffprobe"], "-v", "error", *LOCAL, "-select_streams", "v:0", "-show_entries",
                           "stream=avg_frame_rate,r_frame_rate", "-of", "json", path], capture_output=True, text=True)
    streams = json.loads(done.stdout or "{}").get("streams") or []
    for key in ("avg_frame_rate", "r_frame_rate"):
        top, _, bottom = str((streams[0] if streams else {}).get(key, "0/0")).partition("/")
        if bottom and float(bottom) and 0 < float(top) / float(bottom) <= 240:
            return float(top) / float(bottom)
    raise MatchFailure(f"{path} has no video with a frame rate")


def loudness(spec: Mapping[str, Any], path: str, fps: float, frames: int) -> list[float]:
    """The sound's RMS for each picture frame, from its first audio stream at 16 kHz."""
    import numpy as np  # noqa: PLC0415

    done = subprocess.run([spec["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, "-i", path, "-map", "0:a:0", "-ac", "1",
                           "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    if done.returncode or not done.stdout:
        raise MatchFailure(f"{path} has no readable sound: name the line as params.audio")
    samples, step = np.frombuffer(done.stdout, np.float32), 16000 / fps
    parts = (samples[int(i * step):int((i + 1) * step)] for i in range(frames))
    return [round(float(np.sqrt(np.mean(np.square(part)))), 5) if part.size else 0.0 for part in parts]


def _lips() -> Any:
    """``lip_closure.py`` beside this file, loaded by path: the interpreter runs isolated, so the folder is not on its path."""
    import importlib.util
    found = importlib.util.spec_from_file_location("lip_closure", Path(__file__).with_name("lip_closure.py"))
    module = importlib.util.module_from_spec(found)
    found.loader.exec_module(module)
    return module


def _rest_looks(spec: Mapping[str, Any], path: str, model: Path, vision: Any) -> list[dict[str, float]]:
    """The look of the same face at rest, from a still or up to two seconds of a clip."""
    import cv2  # noqa: PLC0415
    import mediapipe as mp  # noqa: PLC0415

    folder = SCRATCH / "rest"
    folder.mkdir()
    fit = "scale=w='min(960,iw)':h='min(960,ih)':force_original_aspect_ratio=decrease"
    _ffmpeg(spec, *LOCAL, "-i", path, "-map", "0:v:0", "-vf", fit, "-frames:v", 48, f"{folder}/%05d.png")
    finder = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model)), num_faces=1, running_mode=vision.RunningMode.IMAGE))
    looks = []
    for still in sorted(folder.glob("*.png")):
        picture = cv2.cvtColor(cv2.imread(str(still)), cv2.COLOR_BGR2RGB)
        found = finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=picture))
        if found.face_landmarks:
            looks.append(look_of(found.face_landmarks[0], picture.shape[1] / picture.shape[0]))
    if not looks:
        raise MatchFailure("params.rest shows no face: a still or a clip of the same face at rest, framed as the video is")
    return looks


def face_readback(spec: Mapping[str, Any]) -> None:
    """A rendered face read back: the mouth's opening and Face Landmarker's 52 blendshape scores each frame, how the
    opening follows the line's loudness (lag in frames and correlation), and, given the authored track, how each
    authored channel and its read-back score move together."""
    import cv2  # noqa: PLC0415
    import mediapipe as mp  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    p, model = spec["params"], _model(spec, "face_landmarker.task")
    fps, most = _rate(spec, p["video"]), int(p.get("max_frames", 600))
    folder = SCRATCH / "frames"
    folder.mkdir()
    fit = "scale=w='min(960,iw)':h='min(960,ih)':force_original_aspect_ratio=decrease"
    _ffmpeg(spec, *LOCAL, "-i", p["video"], "-map", "0:v:0", "-vf", fit, "-frames:v", most, f"{folder}/%05d.png")
    stills = sorted(folder.glob("*.png"))
    if not stills:
        raise MatchFailure("the video has no frames")
    vision = mp.tasks.vision
    finder = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model)), num_faces=1, output_face_blendshapes=True,
        running_mode=vision.RunningMode.VIDEO))
    opening: list[float | None] = []
    looks: list[dict[str, float]] = []
    shapes: dict[str, list[float | None]] = {}
    for i, still in enumerate(stills):
        picture = cv2.cvtColor(cv2.imread(str(still)), cv2.COLOR_BGR2RGB)
        found = finder.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=picture), round(i * 1000 / fps))
        if not found.face_landmarks:
            opening.append(None)
            for values in shapes.values():
                values.append(None)
            continue
        marks = found.face_landmarks[0]
        height = abs(marks[BROW].y - marks[CHIN].y) or 1.0
        looks.append(look_of(marks, picture.shape[1] / picture.shape[0]))
        opening.append(round(abs(marks[UPPER_LIP].y - marks[LOWER_LIP].y) / height, 5))
        for c in (found.face_blendshapes or [[]])[0]:
            if c.category_name != "_neutral":
                shapes.setdefault(c.category_name, [None] * i).append(round(float(c.score), 4))
        for values in shapes.values():
            values.extend([None] * (i + 1 - len(values)))
    seen = [i for i, v in enumerate(opening) if v is not None]
    filled = [v if v is not None else 0.0 for v in opening]
    loud = loudness(spec, p.get("audio") or p["video"], fps, len(stills))
    # A clip with no face is measured, not refused: its report says so and has no lag to give.
    match = lip_sync(filled, loud, fps) if seen else {"lag_frames": None, "correlation": None, "in_time": None}
    sync: dict[str, Any] = {}
    if seen and p.get("rest"):
        sync["look"] = look_change(looks, _rest_looks(spec, p["rest"], model, vision))
    if seen:
        lips = _lips()
        sync["onset_offset_frames"] = lips.onset_offset(filled, loud)
        if p.get("transcript"):
            try:
                sync["closure"] = lips.closure(opening, fps, lips.words_of(p["transcript"]))
            except (ValueError, OSError):
                raise MatchFailure("params.transcript is audio.transcribe's transcript.json: words with start and end") from None
    channels = {}
    if p.get("track") and seen:
        track = json.loads(Path(p["track"]).read_text())
        authored = track.get("channels") if isinstance(track, dict) else None
        if not isinstance(authored, dict):
            raise MatchFailure("params.track is face-layers' out/face_track.json")
        skip = int(p.get("track_offset", 0))
        for name, values in sorted(authored.items()):
            read = shapes.get(name)
            if read is None or not isinstance(values, list):
                continue
            pairs = [(float(values[i + skip]), read[i]) for i in seen if 0 <= i + skip < len(values) and read[i] is not None]
            if len(pairs) < 3 * READBACK_LAG or np.std([a for a, _ in pairs]) < 0.02:
                continue          # a channel the track barely moves says nothing about the face
            a, b = [x for x, _ in pairs], [y for _, y in pairs]
            k, rk = lag_and_r(b, a, READBACK_LAG)
            channels[name] = {"r": round(float(np.corrcoef(a, b)[0, 1]), 3), "best_lag_frames": k, "r_at_best_lag": rk}
    (OUT / "readback.json").write_text(json.dumps({"fps": fps, "frames": len(stills), "opening": opening,
                                                   "loudness": loud, "blendshapes": shapes}, separators=(",", ":")) + "\n")
    _report({"op": "face.readback", "fps": round(fps, 4), "frames": len(stills), "frames_with_face": len(seen),
             "lip_sync": {**match, "aim": "lag within 1 frame; a spoken line's correlation "
                          "was 0.62 on a filmed face (video.lip_sync, 1 Dec 2026), a whisper about 0.3"},
             **sync, "channels": channels, **({} if seen else {"no_face": "no face was found in any frame"}),
             "note": "a positive lag means the mouth opens after the sound; Face Landmarker's blendshape scores are its own "
                     "estimate of ARKit's shapes, so read r, not the values"})


# -- video.reframe: a crop that follows the face -------------------------------------------------------------------------

REFRAME_ASPECTS = {"9:16": (9, 16), "4:5": (4, 5), "1:1": (1, 1)}
#: The most frames a call follows, and the share of the frame a subject must jump between frames to count as a cut.
REFRAME_FRAMES_MAX, REFRAME_CUT = 3600, 0.25
#: The subject's centre is meant to stay inside this middle share of the crop.
REFRAME_MIDDLE = 0.6


def crop_size(width: int, height: int, aspect: str) -> tuple[int, int]:
    """The largest even-sized ``aspect`` crop the frame holds."""
    a, b = REFRAME_ASPECTS[aspect]
    if width * b >= height * a:
        ch = height - height % 2
        cw = min(width, round(ch * a / b))
    else:
        cw = width - width % 2
        ch = min(height, round(cw * b / a))
    return cw - cw % 2, ch - ch % 2


def crop_path(centres: Sequence[tuple[float, float] | None], width: int, height: int, aspect: str, fps: float,
              smooth_s: float = 1.0, deadband: float = 0.05) -> dict[str, Any]:
    """The crop's top-left corner for every frame, from the subject's centre on each frame (None where none was found).

    A frame with no subject holds the last one. A jump of the subject by more than ``REFRAME_CUT`` of the frame between
    two frames is read as a cut, and the path starts again there instead of panning across it. Inside a scene the crop
    holds still until the subject leaves a band of ``deadband`` of the frame's width around its aim, then follows, and
    the path is low-passed forwards and backwards over ``smooth_s`` so it neither lags nor shakes."""
    cw, ch = crop_size(width, height, aspect)
    n = len(centres)
    known = [c for c in centres if c is not None]
    last = known[0] if known else (width / 2, height / 2)
    filled = []
    for c in centres:
        last = c if c is not None else last
        filled.append(last)
    starts = [0] + [i for i in range(1, n) if abs(filled[i][0] - filled[i - 1][0]) > REFRAME_CUT * width
                    or abs(filled[i][1] - filled[i - 1][1]) > REFRAME_CUT * height]
    alpha, band = 1 - math.exp(-1 / max(1e-6, smooth_s * fps)), deadband * width
    path = [[0.0, 0.0] for _ in range(n)]
    for s, e in zip(starts, [*starts[1:], n]):
        for axis in (0, 1):
            aim, aims = filled[s][axis], []
            for i in range(s, e):
                gap = filled[i][axis] - aim
                if abs(gap) > band:
                    aim = filled[i][axis] - math.copysign(band, gap)
                aims.append(aim)
            raw_end = aims[-1]
            for sweep in (1, -1):
                held = aims[0] if sweep == 1 else raw_end    # the pass back starts from the aim, not the lagging pass
                for k in (range(len(aims)) if sweep == 1 else range(len(aims) - 1, -1, -1)):
                    held += alpha * (aims[k] - held)
                    aims[k] = held
            for k, value in enumerate(aims):
                path[s + k][axis] = value
    frames = [{"x": int(min(max(0, round(x - cw / 2)), width - cw)), "y": int(min(max(0, round(y - ch / 2)), height - ch))}
              for x, y in path]
    cuts = set(starts)
    jump = max([max(abs(frames[i]["x"] - frames[i - 1]["x"]), abs(frames[i]["y"] - frames[i - 1]["y"]))
                for i in range(1, n) if i not in cuts] or [0])
    off = 0
    for c, f in zip(centres, frames):
        if c is not None and ((cw < width and abs(c[0] - f["x"] - cw / 2) > REFRAME_MIDDLE * cw / 2)
                              or (ch < height and abs(c[1] - f["y"] - ch / 2) > REFRAME_MIDDLE * ch / 2)):
            off += 1
    return {"schema": "render.crop_path.v1", "aspect": aspect, "crop": [cw, ch], "frames": frames, "scenes": starts,
            "frames_without_subject": n - len(known), "largest_jump_px": jump, "subject_off_centre_frames": off}


def _picture(spec: Mapping[str, Any], path: str) -> tuple[int, int]:
    done = subprocess.run([spec["ffprobe"], "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                           "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        width, height = (int(v) for v in done.stdout.strip().split(",")[:2])
    except ValueError:
        raise MatchFailure("the video has no picture stream") from None
    return width, height


def _face_centres(spec: Mapping[str, Any], video: str, width: int, height: int) -> list[tuple[float, float] | None]:
    """The centre of the largest face YuNet finds on every frame, in the source's pixels."""
    import cv2  # noqa: PLC0415

    finder = _model(spec, "opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx")
    scale = min(1.0, 640 / max(width, height))
    small = (max(2, round(width * scale)), max(2, round(height * scale)))
    detector = cv2.FaceDetectorYN.create(str(finder), "", small, 0.6, 0.3, 5000)
    reader, centres = cv2.VideoCapture(video), []
    while True:
        ok, frame = reader.read()
        if not ok:
            break
        if len(centres) >= REFRAME_FRAMES_MAX:
            raise MatchFailure(f"the clip is longer than {REFRAME_FRAMES_MAX} frames: cut it into shots first")
        _, faces = detector.detect(cv2.resize(frame, small))
        if faces is None or not len(faces):
            centres.append(None)
            continue
        face = max(faces, key=lambda f: f[2] * f[3])
        centres.append((float(face[0] + face[2] / 2) / scale, float(face[1] + face[3] / 2) / scale))
    return centres


def safe_zone(name: str) -> dict[str, Any]:
    """One platform's row of ``safe_zones.json`` (the table ``measure.layout`` reads), or a plain refusal."""
    zones = json.loads((Path(__file__).resolve().parent / "safe_zones.json").read_text())["zones"]
    if name not in zones:
        raise MatchFailure(f"params.safe_zone is one of {', '.join(sorted(zones))}")
    return zones[name]


def faces_outside_safe(centres: Sequence[Any], frames: Sequence[Mapping[str, int]], crop: Sequence[int],
                       zone: Mapping[str, float]) -> dict[str, Any]:
    """Frames whose followed face centre lands, inside the crop, under the platform's own buttons or caption."""
    cw, ch = crop
    x0, x1 = zone["left"] * cw, (1 - zone["right"]) * cw
    y0, y1 = zone["top"] * ch, (1 - zone["bottom"]) * ch
    out = []
    for number, (centre, frame) in enumerate(zip(centres, frames), 1):
        if centre is None:
            continue
        x, y = centre[0] - frame["x"], centre[1] - frame["y"]
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            out.append(number)
    return {"frames": len(out), "first": out[:10], "box": [round(x0), round(y0), round(x1 - x0), round(y1 - y0)]}


def reframe(spec: Mapping[str, Any]) -> None:
    """A wide clip cropped to a vertical (or square) frame that follows the speaker's face, with the path kept to edit."""
    p = spec["params"]
    if p.get("safe_zone"):
        safe_zone(str(p["safe_zone"]))
    width, height = _picture(spec, p["video"])
    fps, aspect = _rate(spec, p["video"]), str(p.get("aspect") or "9:16")
    if p.get("path"):
        path = json.loads(Path(p["path"]).read_text())
        frames, crop = (path.get("frames"), path.get("crop")) if isinstance(path, dict) else (None, None)
        if not (isinstance(frames, list) and frames and isinstance(crop, list) and len(crop) == 2
                and all(isinstance(f, dict) and isinstance(f.get("x"), int) and isinstance(f.get("y"), int) for f in frames)):
            raise MatchFailure("params.path is a crop_path.json: crop [width, height] and frames [{x, y}]")
        cw, ch = int(crop[0]), int(crop[1])
        if cw < 2 or ch < 2 or cw % 2 or ch % 2 or any(f["x"] < 0 or f["y"] < 0 or f["x"] + cw > width or f["y"] + ch > height
                                                         for f in frames):
            raise MatchFailure(f"the path's crop leaves the {width}x{height} picture, or its size is odd")
        aspect = str(path.get("aspect") or aspect)
        solved = False
    else:
        centres = _face_centres(spec, p["video"], width, height)
        if not centres:
            raise MatchFailure("the video has no frames")
        path = crop_path(centres, width, height, aspect, fps, float(p.get("smooth_s", 1.0)), float(p.get("deadband", 0.05)))
        frames, (cw, ch), solved = path["frames"], path["crop"], True
    path = {**path, "source": {"width": width, "height": height, "fps": round(fps, 4), "frames": len(frames)}}
    (OUT / "crop_path.json").write_text(json.dumps(path, separators=(",", ":")) + "\n")
    out_h = int(p.get("height") or 1920)
    out_h -= out_h % 2
    out_w = round(out_h * cw / ch)
    out_w -= out_w % 2
    # The crop moves by commands timed half a frame early, so each lands before the frame it belongs to.
    commands, before = [], frames[0]
    for i, f in enumerate(frames[1:], 1):
        if f != before:
            commands.append(f"{max(0.0, (i - 0.5) / fps):.6f} crop x {f['x']}, crop y {f['y']};")
            before = f
    (SCRATCH / "crop.cmd").write_text("\n".join(commands or ["0 crop x %d;" % frames[0]["x"]]) + "\n")
    h264 = (spec.get("codec") or "h264") == "h264"
    target = OUT / ("reframed.mp4" if h264 else "reframed.webm")
    _ffmpeg(spec, *LOCAL, "-i", p["video"], "-map", "0:v:0", "-map", "0:a?", "-vf",
            f"sendcmd=f='{SCRATCH / 'crop.cmd'}',crop={cw}:{ch}:{frames[0]['x']}:{frames[0]['y']},scale={out_w}:{out_h}",
            *(("-c:v", "libx264", "-crf", 16, "-c:a", "aac", "-b:a", "192k") if h264
              else ("-c:v", "libvpx-vp9", "-crf", 24, "-b:v", 0, "-c:a", "libopus")), "-pix_fmt", "yuv420p", target)
    got = _picture(spec, str(target))
    if got != (out_w, out_h):
        raise MatchFailure(f"the written clip is {got[0]}x{got[1]}, not {out_w}x{out_h}")
    zoned = {}
    if p.get("safe_zone"):
        zone = safe_zone(str(p["safe_zone"]))
        zoned = {"safe_zone": {"name": p["safe_zone"], "source": zone["source"],
                               "face_outside": faces_outside_safe(centres, frames, (cw, ch), zone) if solved else None}}
    _report({"op": "video.reframe", **zoned, "output": f"out/{target.name}", "size": [out_w, out_h], "crop": [cw, ch], "aspect": aspect,
             "frames": len(frames), "solved": solved, "scenes": len(path.get("scenes") or [0]),
             **{k: path[k] for k in ("frames_without_subject", "largest_jump_px", "subject_off_centre_frames") if k in path},
             "note": "the largest face of each frame is followed; a frame with no face holds the last one, and a clip "
                     "with none is cropped at its centre. Edit out/crop_path.json and pass it as path to render again"})


# -- video.hand_check: are the hands in this picture ones a person could have --------------------------------------------

#: MediaPipe's 21 hand points: the wrist is 0, then four points a finger from its base to its tip.
HAND_FINGERS = {"thumb": (1, 2, 3, 4), "index": (5, 6, 7, 8), "middle": (9, 10, 11, 12), "ring": (13, 14, 15, 16),
                "little": (17, 18, 19, 20)}
#: Design limits, not measured on filmed hands: a finger joint bends at most this far from straight; a finger bone is
#: this share of the palm (wrist to the middle finger's base); two fingertips (not the thumb's, which pinches) lie at
#: least this share of the palm apart; and a hand the landmarker scores under HAND_SCORE_MIN is not trusted.
HAND_BEND_MAX_DEG, HAND_BONE, HAND_TIPS_APART, HAND_SCORE_MIN = 120.0, (0.08, 0.9), 0.05, 0.5


def hand_row(points: Sequence[Sequence[float]], side: str, score: float) -> dict[str, Any]:
    """One found hand judged from its 21 points: how many fingers have plausible bones and bends, and what is wrong."""
    def gap(a: int, b: int) -> float:
        return math.dist(points[a], points[b])

    palm, problems, good = gap(0, 9), [], 0
    if len(points) != 21 or palm <= 1e-9:
        return {"handedness": side, "score": round(score, 3), "fingers_ok": 0, "problems": ["the hand has no palm to measure by"]}
    for name, chain in HAND_FINGERS.items():
        wrong = []
        for a, b in zip(chain, chain[1:]):
            share = gap(a, b) / palm
            if not HAND_BONE[0] <= share <= HAND_BONE[1]:
                wrong.append(f"{name}: a bone {share:.2f} of the palm")
        for a, b, c in zip(chain, chain[1:], chain[2:]):
            u = [points[b][k] - points[a][k] for k in range(3)]
            v = [points[c][k] - points[b][k] for k in range(3)]
            size = math.hypot(*u) * math.hypot(*v)
            bend = math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(u, v)) / size)))) if size > 1e-12 else 0.0
            if bend > HAND_BEND_MAX_DEG:
                wrong.append(f"{name}: a joint bent {bend:.0f} degrees")
        good += not wrong
        problems += wrong
    tips = [(name, chain[3]) for name, chain in HAND_FINGERS.items() if name != "thumb"]
    for i, (first, a) in enumerate(tips):
        for second, b in tips[i + 1:]:
            if gap(a, b) / palm < HAND_TIPS_APART:
                problems.append(f"{first} and {second}: fingertips in one place")
    if score < HAND_SCORE_MIN:
        problems.append(f"the landmarker's own score is {score:.2f}")
    return {"handedness": side, "score": round(score, 3), "fingers_ok": good, "problems": problems}


def hand_still(time_s: float, hands: Sequence[Mapping[str, Any]], want: int | None) -> dict[str, Any]:
    """One still's verdict. A hand that was expected and not found is ``not_read``, never a pass: the landmarker is
    trained on real hands and finds nothing on many drawn, covered or malformed ones."""
    if want is not None and len(hands) < want:
        status = "not_read"
    elif want is not None and len(hands) > want:
        status = "extra_hand"
    elif any(h["problems"] for h in hands):
        status = "implausible"
    else:
        status = "ok" if hands else "no_hands"
    return {"time_s": time_s, "status": status, "hands": list(hands)}


def hands_report(rows: Sequence[Mapping[str, Any]], want: int | None) -> dict[str, Any]:
    count = {s: sum(r["status"] == s for r in rows) for s in ("ok", "implausible", "not_read", "extra_hand", "no_hands")}
    return {"op": "video.hand_check", "stills": list(rows), "expect_hands": want, "status_counts": count,
            "hands_found": sum(len(r["hands"]) for r in rows),
            "stills_to_look_at": [r["time_s"] for r in rows if r["status"] in ("implausible", "not_read", "extra_hand")],
            "limits": {"bend_max_deg": HAND_BEND_MAX_DEG, "bone_share_of_palm": list(HAND_BONE),
                       "tips_apart_share_of_palm": HAND_TIPS_APART, "score_min": HAND_SCORE_MIN},
            "note": "a measure, not a verdict: the landmarker fits a five-fingered hand to what it sees, so it cannot count "
                    "a sixth finger; a wrong hand shows as bones or bends out of range, a low score, or a hand it does "
                    "not find. The limits are design values, not measured on filmed hands"}


def hand_check(spec: Mapping[str, Any]) -> None:
    import cv2  # noqa: PLC0415
    import mediapipe as mp  # noqa: PLC0415

    p, model = spec["params"], _model(spec, "hand_landmarker.task")
    every, want = float(p.get("every_s", 0.5)), p.get("expect_hands")
    vision = mp.tasks.vision
    finder = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model)), num_hands=int(p.get("max_hands", 2)),
        running_mode=vision.RunningMode.IMAGE))
    rows = []
    for k, path in enumerate(_stills(spec, p["subject"], "subject", every, int(p.get("max_stills", 120)))):
        picture = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
        found = finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=picture))
        hands = []
        for i, marks in enumerate(found.hand_world_landmarks or []):
            side = found.handedness[i][0]
            hands.append(hand_row([(m.x, m.y, m.z) for m in marks], str(side.category_name), float(side.score)))
        rows.append(hand_still(round(k * every, 3), hands, None if want is None else int(want)))
    _report(hands_report(rows, None if want is None else int(want)))


OPS = {"face_match": face_match, "speaker_match": speaker_match, "depth": depth, "inpaint": inpaint,
       "depth_layers": depth_layers,
       "face_readback": face_readback, "reframe": reframe, "hand_check": hand_check}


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
