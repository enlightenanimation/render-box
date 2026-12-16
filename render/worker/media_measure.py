# The production-evidence measurements a media.evidence call makes, and the recipe that decodes them.
# Modified re-implementation of rea-video (Apache-2.0) mechanics; see THIRD_PARTY_NOTICES.md.
"""What ``media.evidence`` measures on the worker, its one owner: ``frame_texture`` and ``gray_thumb`` (moved
unchanged from the caller's earlier production-evidence module), the FFmpeg recipe of the decode, the strict readers of
what FFmpeg prints, and the per-frame pass that measures each decoded picture and re-encodes it as a JPEG.

Standard library at the top: ``tool_run.py evidence`` loads this file by path inside the image and runs it on the gfx
interpreter, whose Pillow the measurement imports when it runs (``_pil``); the GPU node never imports it. The
Runtime reads the call's JSON and never decodes a frame.

The time frame is the Runtime's: the decode runs under ``-copyts -start_at_zero`` with the picture's time base set to
microseconds, and every time printed is the source picture's PTS in seconds. Regular frames are the first decoded
frame of each occupied one-second bucket from the window's start, scene frames are the first decoded frame and every
frame whose scene score is over ``SCENE_THRESHOLD``, and a dense window's frames are the first of each occupied
quarter-second bucket inside it. Every picture is scaled inside ``FRAME_MAX_SIDE`` before it is measured and stored.
"""
from __future__ import annotations

import base64
import io
import json
import math
import re
from decimal import ROUND_CEILING, Decimal
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

# ---------------------------------------------------------------- texture (features.py:36-139)
TEXTURE_WIDTH = 480          # features.py:21 ANALYSIS_W: texture thresholds were calibrated at this width
FLAT_BLOCK_STD = 0.6         # features.py:59 an 8x8 block under this grey std is flat
DARK_BLOCK_MEAN = 28         # features.py:63 an 8x8 block under this grey mean is dark
NOISE_MASK_PERCENTILE = 60   # features.py:46 Immerkaer estimate only over pixels under this Sobel percentile
NOISE_MASK_MIN = 100         # features.py:47 fewer masked pixels than this: use every pixel
PALETTE_SHARE = 0.95         # features.py:70-75 colours (4 bits per channel) covering this share of pixels
STRONG_EDGE = 80             # features.py:80 Sobel magnitude over this is a strong edge
AXIS_DEGREES = 4.0           # features.py:84 a strong edge within this many degrees of the axes is axis-aligned
AXIS_MIN_EDGES = 50          # features.py:83 fewer strong edges than this: no axis reading (0)
VIVID_SAT, VIVID_VAL = 90, 60   # features.py:106 vivid pixel: HSV saturation and value over these
SOBEL_SCALE = 4              # local: Sobel responses are stored /4 around 128 in an 8-bit plane (Pillow kernels)

# ---------------------------------------------------------------- plane fit thumbnails
GRAY_THUMB_WIDTH = 96        # shots.py THUMB_W: thumbnails for cut and motion reading


# ================================================================ frame texture (Pillow, C filters)
def _pil():
    from PIL import Image, ImageChops, ImageFilter, ImageMath, ImageStat
    return Image, ImageChops, ImageFilter, ImageMath, ImageStat


def frame_texture(image) -> dict:
    """Rendered-versus-photographic texture of one frame (a Pillow image, any mode).

    {noise_sigma, flat_ratio, palette95, axis_edge_ratio, dark_ratio, vivid, saturation}, rounded to 4 places.
    Measured at TEXTURE_WIDTH (downscaled by area averaging when wider), where rea-video calibrated its thresholds.
    """
    Image, ImageChops, ImageFilter, ImageMath, ImageStat = _pil()
    rgb = image.convert("RGB")
    if rgb.width > TEXTURE_WIDTH:
        rgb = rgb.resize((TEXTURE_WIDTH, max(16, round(rgb.height * TEXTURE_WIDTH / rgb.width))), Image.BOX)
    w, h = rgb.size
    if w < 16 or h < 16:
        raise ValueError("MEDIA_FRAME_TOO_SMALL")
    gray = rgb.convert("L")
    inner = (1, 1, w - 1, h - 1)
    # Sobel responses for edges and axes in 8-bit planes around 128, stored /4 (Pillow kernels clip to 0..255)
    sobel_x = gray.filter(ImageFilter.Kernel((3, 3), [-1, 0, 1, -2, 0, 2, -1, 0, 1], SOBEL_SCALE, 128)).crop(inner)
    sobel_y = gray.filter(ImageFilter.Kernel((3, 3), [-1, -2, -1, 0, 0, 0, 1, 2, 1], SOBEL_SCALE, 128)).crop(inner)
    gx = ImageMath.lambda_eval(lambda a: (a["x"] - 128) * SOBEL_SCALE, x=sobel_x.convert("F"))
    gy = ImageMath.lambda_eval(lambda a: (a["y"] - 128) * SOBEL_SCALE, y=sobel_y.convert("F"))
    mag = ImageMath.lambda_eval(lambda a: (a["x"] * a["x"] + a["y"] * a["y"]) ** 0.5, x=gx, y=gy)
    mask = _smooth_mask(gray, inner)
    abs_hist = _abs_response(gray, inner, _IMMERKAER).histogram(mask)
    masked = sum(abs_hist) or 1
    noise = math.sqrt(math.pi / 2.0) * sum(v * c for v, c in enumerate(abs_hist)) / masked / 6.0
    # 8x8 blocks: flat (std under FLAT_BLOCK_STD) and dark (mean under DARK_BLOCK_MEAN)
    bw, bh = w // 8, h // 8
    blocks = gray.crop((0, 0, bw * 8, bh * 8)).convert("F")
    means = blocks.reduce(8)
    squares = ImageMath.lambda_eval(lambda a: a["g"] * a["g"], g=blocks).reduce(8)
    flat = dark = 0
    for mean, square in zip(means.get_flattened_data(), squares.get_flattened_data()):
        flat += (square - mean * mean) < FLAT_BLOCK_STD * FLAT_BLOCK_STD
        dark += mean < DARK_BLOCK_MEAN
    n_blocks = bw * bh
    # palette: 4-bit-per-channel colours covering PALETTE_SHARE of the pixels
    counts = sorted((c for c, _ in rgb.point(lambda v: v >> 4).getcolors(4096)), reverse=True)
    total, running, palette = w * h, 0, 0
    for palette, count in enumerate(counts, 1):
        running += count
        if running >= PALETTE_SHARE * total:
            break
    # strong edges within AXIS_DEGREES of the axes
    tan_axis = math.tan(math.radians(AXIS_DEGREES))
    strong = ImageMath.lambda_eval(lambda a: a["m"] > STRONG_EDGE, m=mag)
    n_strong = _plane_sum(strong)
    axis = 0.0
    if n_strong > AXIS_MIN_EDGES:
        aligned = ImageMath.lambda_eval(
            lambda a: a["s"] * (a["min"](abs(a["x"]), abs(a["y"])) < a["max"](abs(a["x"]), abs(a["y"])) * tan_axis),
            s=strong, x=gx, y=gy)
        axis = _plane_sum(aligned) / n_strong
    _, sat, val = rgb.convert("HSV").split()
    vivid_mask = ImageChops.multiply(sat.point(lambda v: 255 if v > VIVID_SAT else 0),
                                     val.point(lambda v: 255 if v > VIVID_VAL else 0))
    return {"noise_sigma": round(noise, 4), "flat_ratio": round(flat / n_blocks, 4) if n_blocks else 0.0,
            "palette95": int(palette), "axis_edge_ratio": round(axis, 4),
            "dark_ratio": round(dark / n_blocks, 4) if n_blocks else 0.0,
            "vivid": round(vivid_mask.histogram()[255] / total, 4),
            "saturation": round(ImageStat.Stat(sat).mean[0] / 255.0, 4)}


_IMMERKAER = (1, -2, 1, -2, 4, -2, 1, -2, 1)
_SOBEL_X = (-1, 0, 1, -2, 0, 2, -1, 0, 1)
_SOBEL_Y = (-1, -2, -1, 0, 0, 0, 1, 2, 1)


def _abs_response(gray, inner, weights):
    """|a 3x3 integer kernel's response| over the inner pixels, whole up to 255 (an "L" plane): its positive and
    negative parts come from two clipped 8-bit planes, and one of the two is 0 at every pixel."""
    _, ImageChops, ImageFilter, _, _ = _pil()
    return ImageChops.add(*(gray.filter(ImageFilter.Kernel((3, 3), [sign * v for v in weights], 1, 0)).crop(inner)
                            for sign in (1, -1)))


def _smooth_mask(gray, inner):
    """features.py:42-48: the pixels whose Sobel magnitude is under its 60th percentile (numpy's linear interpolation),
    or every pixel when that keeps fewer than NOISE_MASK_MIN (rea-video's own fallback, which a frame of mostly
    exactly unchanged pixels takes: its percentile is 0). A non-zero mask pixel is kept.

    Exact, not binned: |gx| and |gy| come whole from two clipped 8-bit planes each, so the squared magnitude is an
    integer, ranked through a coarse and then a fine 256-bin histogram. A component from 255 up is only ranked as
    large (the 60th percentile of rea-video's case frames stays under 130).
    """
    Image, _, _, ImageMath, _ = _pil()
    gx, gy = (_abs_response(gray, inner, weights) for weights in (_SOBEL_X, _SOBEL_Y))
    m2 = ImageMath.lambda_eval(lambda a: a["x"] * a["x"] + a["y"] * a["y"], x=gx, y=gy)    # 32-bit integers
    coarse = ImageMath.lambda_eval(lambda a: a["m"] / 256, m=m2).convert("L")   # integer division, clipped to 255
    coarse_hist = coarse.histogram()
    count = sum(coarse_hist)
    pos = (count - 1) * NOISE_MASK_PERCENTILE / 100.0
    lo_rank, frac = math.floor(pos), pos - math.floor(pos)
    fine: dict[int, list[int]] = {}

    def ranked(rank: int) -> int | None:
        """The rank-th smallest squared magnitude (0-based), or None past the exact range."""
        below = 0
        for b, n in enumerate(coarse_hist):
            if rank >= below + n:
                below += n
                continue
            if b == 255:
                return None
            if b not in fine:
                selected = coarse.point(lambda v, c=b: 1 if v == c else 0)
                offset = ImageMath.lambda_eval(lambda a, base=256 * b: a["m"] - base, m=m2)
                fine[b] = offset.convert("L").histogram(selected)
            for f, k in enumerate(fine[b]):
                below += k
                if rank < below:
                    return 256 * b + f
        return None

    lo = ranked(lo_rank)
    hi = ranked(lo_rank + 1) if frac > 0 else lo
    if lo is None or hi is None:
        mask = coarse.point(lambda v: 1 if v < 255 else 0)   # past the exact range: every ranked pixel is under it
    else:
        # squared magnitudes are whole, so "magnitude under p60" is "m2 at most lo" once p60 is past sqrt(lo)
        limit = lo if hi > lo and frac > 0 else lo - 1
        mask = ImageMath.lambda_eval(lambda a, t=limit: a["m"] <= t, m=m2).convert("L")
    if count - mask.histogram()[0] < NOISE_MASK_MIN:
        mask = Image.new("L", mask.size, 1)
    return mask


def _plane_sum(plane) -> int:
    """Count of the pixels set in a 0/1 float plane."""
    return sum(plane.convert("L").histogram()[1:])


# ================================================================ grey thumbnail for plane_fit
def gray_thumb(image, width: int = GRAY_THUMB_WIDTH):
    """An area-averaged grey thumbnail (a Pillow "L" image) for plane_fit."""
    Image = _pil()[0]
    gray = image.convert("L")
    if width < 32:
        raise ValueError("MEDIA_THUMB_TOO_SMALL")
    return gray.resize((width, max(32, round(gray.height * width / gray.width))), Image.BOX)


# ================================================================ the decode recipe
#: The pair measurement's grey width, where the Runtime's DUP_MAD and MOVING_MAD hold (features.py:21 ANALYSIS_W).
MEASURE_WIDTH = 480
#: A scene frame is the first decoded frame or one whose scene score is over this.
SCENE_THRESHOLD = 0.25
#: Every stored picture fits inside this many pixels on its long side.
FRAME_MAX_SIDE = 768
SCALE = f"scale=w='min({FRAME_MAX_SIDE},iw)':h='min({FRAME_MAX_SIDE},ih)':force_original_aspect_ratio=decrease"
#: Regular frames a second, and a dense window's.
REGULAR_RATE, DENSE_RATE = 1, 4
#: The most pictures one call measures and stores.
MAX_FRAMES = 4096
#: The JPEG quality each stored picture is re-encoded at.
JPEG_QUALITY = 85
#: The audio the evidence carries: 24 kHz mono 16-bit PCM, in WAV windows of at most this many samples (the
#: transcription model's 25,000,000-byte file less its 44-byte header, two bytes a sample).
AUDIO_RATE = 24000
AUDIO_WINDOW_SAMPLES = (25_000_000 - 44) // 2
#: The most audio windows one call writes (about 2.6 hours at the full window), beside its five other files.
MAX_AUDIO_WINDOWS = 19
#: The files FFmpeg prints frame times and measurements to, under the call's scratch folder.
PRINT_DIR = "print"
_PATH_RE = re.compile(r"[a-z0-9][a-z0-9_./-]*")


def _print_path(path: str) -> str:
    if not isinstance(path, str) or not _PATH_RE.fullmatch(path) or ".." in path:
        raise ValueError("MEDIA_PRINT_PATH_INVALID")
    return path


def measurement_filter(path: str) -> str:
    """The filter chain of the decode's `[measure]` split branch; it prints one row per decoded frame pair to ``path``.

    Verified with FFmpeg 6.1.1-3ubuntu5 (/usr/bin/ffmpeg) inside the same split graph under -copyts (the Runtime's
    preparation_command, which this recipe replaces, run locally) on rea-video docs/cases/videos: every decoded frame but the first gave one row
    carrying lavfi.scene_score, lavfi.signalstats.YAVG and lavfi.blackframe.pblack, and against rea-video's own 480 px
    grey difference of the same frames the repeated-pair share agreed on all four clips measured (salted_egg 0.087
    against 0.086, v12 0.141 against 0.138, unboxing 0.008, qing_mv 0.019), at most 2 pairs per clip flagged
    differently.

    The chain first deletes every metadata entry the decoder attached (the PNG decoder attaches tEXt chunks, the MJPEG
    decoder EXIF), so the print holds only this chain's own lavfi keys. The picture is made full-range grey, then
    scaled to MEASURE_WIDTH, the width rea-video measures its pairs at, so DUP_MAD and MOVING_MAD keep their
    calibration and the decode computes no second full-resolution scene score. The pixel formats are pinned, because
    FFmpeg negotiates one format across filters that accept several: grey must come before the scale (scaling the
    decoded YUV first leaves limited-range difference frames, YMIN 16, every pair about 18 grey levels apart and no
    repeat ever seen), and the scale's output stays grey (signalstats takes no grey, so with blackframe beside it the
    whole chain was negotiated to limited-range yuv444p, the scale squeezed 0-255 into 16-235 before the difference,
    and every pair read 219/255 of its difference). blackframe reads the grey difference; signalstats reads it as
    full-range yuvj444p, whose luma is the grey unchanged. The [scene] branch owns the cuts; this branch's scene column
    is the grey picture's score and is stored only. `select` scores the scene change before the grey difference;
    tblend keeps the newer frame's properties, so a row's pts and scene score are the second frame's (the first decoded
    frame has no pair). YAVG of the difference frame is the pair's mean |difference| in grey levels. blackframe counts
    pixels strictly under its threshold, so threshold=1 counts exactly unchanged pixels; pblack is an integer percent,
    truncated (FFmpeg 6.1 has no fractional per-frame share whose keys do not collide with signalstats' own).
    """
    return (f"metadata=mode=delete,format=gray,scale=w=min({MEASURE_WIDTH}\\,iw):h=-2:flags=area,format=gray,select='gte(scene,0)',"
            f"tblend=all_mode=difference,blackframe=amount=0:threshold=1,format=yuvj444p,signalstats,"
            f"metadata=mode=print:file={_print_path(path)}")


def bound_pts(seconds: float) -> int:
    """Decimal seconds as microseconds, rounded up: binary multiplication can move an exact microsecond boundary up
    one tick before the ceiling, admitting a frame at the exclusive end that the strict witness rejects."""
    return int((Decimal(str(seconds)) * 1_000_000).to_integral_value(rounding=ROUND_CEILING))


def window_filter(start: float, end: float | None) -> str:
    return f"trim=start_pts={bound_pts(start)}" + (f":end_pts={bound_pts(end)}" if end is not None else "")


def bucket_filter(start: float, rate: int) -> str:
    """The first actual decoded frame of each occupied source-time bucket; ``fps`` would duplicate and drop frames
    and stamp its own grid."""
    anchor, width = bound_pts(start), 1_000_000 // rate
    return ("select='isnan(prev_selected_pts)+gt("
            f"floor((pts-{anchor})/{width}),floor((prev_selected_pts-{anchor})/{width}))'")


def pts_filter(path: str) -> str:
    """A constant metadata key, so FFmpeg prints every selected frame's real input PTS, even one with no metadata."""
    return ("metadata=mode=delete:key=lavfi.studio.source_frame,"
            "metadata=mode=add:key=lavfi.studio.source_frame:value=1,"
            f"metadata=mode=print:key=lavfi.studio.source_frame:file={_print_path(path)}")


def _frames_out(label: str, kind: str) -> list[str]:
    return ["-map", f"[{label}]", "-an", "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "image2",
            f"frames/{kind}/%06d.png"]


def _dense_branch(index: int, start: float, left: float, right: float) -> str:
    return (f";[dense{index}]{window_filter(start + left, start + right)},{bucket_filter(start + left, DENSE_RATE)},"
            f"{pts_filter(f'{PRINT_DIR}/dense-{index}.txt')},setpts=PTS-STARTPTS,{SCALE}[denseout{index}]")


def video_recipe(start: float, end: float, dense: Sequence[Sequence[float]] = ()) -> tuple[str, list[str], list[str]]:
    """The one decode of a video window: ``(graph, output args, kinds)``. It prints every decoded frame's time
    (``video``), stores the regular and scene frames and each dense window's (seconds from ``start``), and measures
    every consecutive pair (``measure``). ``kinds`` are the frame folders in the order the Runtime reads them."""
    names = ["decoded", "regular", "scene", "measure", *(f"dense{i}" for i in range(len(dense)))]
    graph = ("[0:v:0]settb=1/1000000," + window_filter(start, end) + ",split=" + str(len(names))
             + "".join(f"[{name}]" for name in names))
    graph += f";[decoded]{pts_filter(PRINT_DIR + '/video.txt')},nullsink"
    graph += (f";[regular]{bucket_filter(start, REGULAR_RATE)},{pts_filter(PRINT_DIR + '/regular.txt')},"
              f"setpts=PTS-STARTPTS,{SCALE}[grid];[scene]select='eq(n,0)+gt(scene,{SCENE_THRESHOLD})',"
              f"{pts_filter(PRINT_DIR + '/scene.txt')},setpts=PTS-STARTPTS,{SCALE}[cuts]")
    graph += ";[measure]" + measurement_filter(PRINT_DIR + "/measure.txt") + ",nullsink"
    outputs = [*_frames_out("grid", "regular"), *_frames_out("cuts", "scene")]
    for index, (left, right) in enumerate(dense):
        graph += _dense_branch(index, start, left, right)
        outputs += _frames_out(f"denseout{index}", f"dense-{index}")
    return graph, outputs, ["regular", "scene", *(f"dense-{i}" for i in range(len(dense)))]


def dense_recipe(start: float, dense: Sequence[Sequence[float]]) -> tuple[str, list[str], list[str]]:
    """Only the extra quarter-second windows of an evidence already read (seconds from ``start``)."""
    graph = "[0:v:0]settb=1/1000000,split=" + str(len(dense)) + "".join(f"[dense{i}]" for i in range(len(dense)))
    outputs: list[str] = []
    for index, (left, right) in enumerate(dense):
        graph += _dense_branch(index, start, left, right)
        outputs += _frames_out(f"denseout{index}", f"dense-{index}")
    return graph, outputs, [f"dense-{i}" for i in range(len(dense))]


def audio_recipe(start: float, end: float) -> str:
    """The first audio stream of the window as 24 kHz mono 16-bit PCM in microsecond-exact sample time, with the
    sample count and first timestamp printed (``audio``) and the timestamps then reset; the call writes it whole and
    cuts its windows by sample."""
    return (f"[0:a:0]atrim=start={float(start)!r}:end={float(end)!r},aresample={AUDIO_RATE}:async=0,"
            f"aformat=sample_fmts=s16:channel_layouts=mono,asettb=1/{AUDIO_RATE},"
            "astats=metadata=1:reset=1:measure_perchannel=none:measure_overall=Number_of_samples,"
            f"ametadata=mode=print:key=lavfi.astats.Overall.Number_of_samples:file={_print_path(PRINT_DIR + '/audio.txt')},"
            "asetpts=PTS-STARTPTS[window0]")


def frame_budget(start: float, end: float, dense: Sequence[Sequence[float]]) -> int:
    """The regular and dense frames a window can hold at most (scene frames come on top, counted after the decode)."""
    return math.ceil(end - start) + sum(math.ceil((right - left) * DENSE_RATE) for left, right in dense)


# ================================================================ reading what FFmpeg printed
_TIME_LINE = re.compile(r"frame:(\d+)\s+pts:(-?\d+)\s+pts_time:(\S+)\s*")


def read_times(text: str) -> list[float]:
    """The source seconds ``pts_filter`` printed, strictly: one frame line then its marker, frame numbers from 0, PTS
    rising, in the microsecond time base (FFmpeg's rounded ``pts_time`` is not the witness)."""
    times: list[float] = []
    pending = None
    for line in text.splitlines():
        if line.startswith("frame:"):
            match = _TIME_LINE.fullmatch(line)
            if match is None or pending is not None or int(match[1]) != len(times):
                raise ValueError("MEDIA_TIME_INVALID")
            pending = int(match[2]) / 1_000_000
            if not math.isfinite(pending) or pending < 0 or (times and pending <= times[-1]):
                raise ValueError("MEDIA_TIME_INVALID")
        elif line == "lavfi.studio.source_frame=1":
            if pending is None:
                raise ValueError("MEDIA_TIME_INVALID")
            times.append(pending)
            pending = None
        elif line.strip():
            raise ValueError("MEDIA_TIME_INVALID")
    if pending is not None:
        raise ValueError("MEDIA_TIME_INVALID")
    return times


# ================================================================ the per-frame pass
def _reading(measure, image):
    """A per-frame reading; a picture too small to measure has none."""
    try:
        return measure(image)
    except ValueError as error:
        if str(error) in {"MEDIA_FRAME_TOO_SMALL", "MEDIA_THUMB_TOO_SMALL"}:
            return None
        raise


def thumb_json(thumb) -> dict[str, Any]:
    """A grey thumbnail as JSON: its size and its 8-bit pixels, row by row, in base64."""
    return {"width": thumb.width, "height": thumb.height, "gray": base64.b64encode(thumb.tobytes()).decode("ascii")}


def measure_frames(groups: Iterable[tuple[str, Sequence[float], Sequence[Path]]], add) -> dict[str, Any]:
    """Each decoded picture of ``groups`` (``(kind, times, png paths)``, in reading order) measured and re-encoded:
    the texture of the first picture at each time, a grey thumbnail of every regular picture, and the picture as a
    JPEG at ``JPEG_QUALITY``, handed to ``add(name, jpeg bytes)``. Returns ``{frames, textures, thumbs}``; ``frames``
    lists ``{name, kind, index, at_seconds, sha256, bytes}``. The Runtime decoded and measured the same pictures in
    this order before the cut-over, so the readings are the ones it made."""
    import hashlib  # noqa: PLC0415 - the frame pass only
    frames: list[dict[str, Any]] = []
    textures: dict[float, dict] = {}
    thumbs: list[list[Any]] = []
    Image = _pil()[0]
    for kind, times, paths in groups:
        if len(times) != len(paths):
            raise ValueError(f"FULL_DURATION_FRAME_EVIDENCE_REQUIRED: {kind} printed {len(times)} times for "
                             f"{len(paths)} pictures")
        for index, (at, path) in enumerate(zip(times, paths)):
            if len(frames) >= MAX_FRAMES:
                raise ValueError(f"MEDIA_FRAME_CAPACITY_EXCEEDED: more than {MAX_FRAMES} frames")
            with Image.open(path) as image, io.BytesIO() as stream, image.convert("RGB") as rgb:
                if at not in textures:
                    texture = _reading(frame_texture, rgb)
                    if texture is not None:
                        textures[at] = texture
                if kind == "regular":
                    thumb = _reading(gray_thumb, rgb)
                    if thumb is not None:
                        thumbs.append([at, thumb_json(thumb)])
                rgb.save(stream, format="JPEG", quality=JPEG_QUALITY)
                data = stream.getvalue()
            name = f"{kind}/{index:06d}.jpg"
            add(name, data)
            frames.append({"name": name, "kind": kind, "index": index, "at_seconds": at,
                           "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
    return {"frames": frames, "textures": [[at, textures[at]] for at in sorted(textures)], "thumbs": thumbs}


def split_audio(wav: Path, folder: Path, window_samples: int = AUDIO_WINDOW_SAMPLES) -> list[dict[str, Any]]:
    """The whole-window WAV cut into consecutive windows of at most ``window_samples`` samples, each a canonical
    44-byte-header WAV ``audio-NN.wav`` in ``folder``: ``[{name, start_sample, end_sample, bytes, sha256}]``."""
    import hashlib  # noqa: PLC0415
    import wave  # noqa: PLC0415

    rows: list[dict[str, Any]] = []
    with wave.open(str(wav), "rb") as source:
        if (source.getnchannels(), source.getsampwidth(), source.getframerate()) != (1, 2, AUDIO_RATE):
            raise ValueError("SOURCE_AUDIO_EVIDENCE_REQUIRED: the decoded audio is not 24 kHz mono 16-bit")
        total = source.getnframes()
        for left in range(0, total, window_samples):
            right = min(total, left + window_samples)
            path = folder / f"audio-{len(rows):02d}.wav"
            with wave.open(str(path), "wb") as out:
                out.setnchannels(1)
                out.setsampwidth(2)
                out.setframerate(AUDIO_RATE)
                out.writeframes(source.readframes(right - left))
            data = path.read_bytes()
            rows.append({"name": path.name, "start_sample": left, "end_sample": right, "bytes": len(data),
                         "sha256": hashlib.sha256(data).hexdigest()})
    return rows


def dumps(doc: Mapping[str, Any]) -> str:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), allow_nan=False)
