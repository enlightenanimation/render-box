"""``video.lip_sync.sharp``: a filmed mouth that says a new line, drawn at 512 pixels and put back at its own size.

The light route (``video.lip_sync``, MuseTalk 1.5 in the image) draws the mouth at 256 pixels. This one runs LatentSync
1.6 (ByteDance; code Apache-2.0, weights OpenRAIL++), whose 5 GB of weights are never in an image: they are named in
``images/weights/latentsync-1.6.json`` and reached only through ``_weights_dir``. The method, in the order it runs:

1. The face is followed with MediaPipe's landmarker (the one ``video.lip_sync`` uses). The publisher's own pipeline
   finds faces with InsightFace, whose models are for non-commercial research only: that code is never loaded here.
2. Each frame's face is turned and scaled onto the model's 512 pixel square from three points (both brows, the nose),
   smoothed over five frames so the square does not shimmer.
3. The model draws sixteen frames at a time. Long clips go in overlapping windows; a frame two windows drew is their
   weighted mean, the weight falling towards each window's ends, and every window starts from the same noise, so the
   joins do not flicker. ``join_flicker`` in the report is the measure of that.
4. Only the part the model drew anew (its own mask, feathered) goes back into the frame, through the same three
   points, at the face's own size. Every other pixel is the source's. The line is the clip's sound.
5. The made clip is read back: how the mouth follows the line's loudness, and with a transcript the lip-closure
   measure of ``lip_closure.py`` (the lips closed at p, b and m).

``python lip_sync_sharp.py <spec json>`` runs it in the ML set's interpreter. The pure parts (``windows``, ``weights_in``,
``to_square``, ``sample``, ``sharpen``) need numpy only and are tested with a fake model in
``test_render_lip_sync_sharp.py``. No real model has run: see ``docs/sharp-lip-sync.md``."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

#: The weight set (``images/weights/<NAME>.json``) and the code folder's tool name in the image's record.
NAME = "latentsync-1.6"
CODE_TOOL = "latentsync"
SIDE, WINDOW = 512, 16
#: The publisher's three-point face template (``latentsync/utils/affine_transform.py``, read as text at revision
#: a229c39): brows and nose in a box 75 wide and 100 high, which it then resizes to the square.
TEMPLATE, TEMPLATE_BOX = ((17.0, 20.0), (58.0, 20.0), (37.5, 40.0)), (75.0, 100.0)
#: MediaPipe's points for the three: the brow on the picture's left, the one on its right, the nose's base.
BROW_LEFT, BROW_RIGHT, NOSE = (70, 63, 105, 66, 107), (336, 296, 334, 293, 300), (1, 2, 98, 327)
#: A join that changes the mouth this many times more than the frames between joins is said in the report.
FLICKER_WARN = 1.5
#: A face whose square is under this many source pixels gains nothing over the light route.
SMALL_FACE = 256


class Refusal(Exception):
    """A plain reason the call cannot be made, printed as ``TOOL_FAILED <reason>``."""


def _weights_dir(name):
    from . import weights
    return weights.ensure(name)


def weights_or_refuse(name: str = NAME) -> Path:
    """The folder holding the set's checked files, or the plain refusal ``WEIGHTS_NOT_MIRRORED:<name>``: when the
    set is not in the engine's weights store, or this worker has no weights mechanism at all."""
    try:
        return Path(_weights_dir(name))
    except Exception as stopped:  # noqa: BLE001 - only the two reasons below are this refusal
        if type(stopped).__name__ == "WeightsUnavailable" or isinstance(stopped, ImportError):
            raise Refusal(f"WEIGHTS_NOT_MIRRORED:{name}") from stopped
        raise


# -- windows and their joins -------------------------------------------------------------------------------------------

def windows(count: int, size: int = WINDOW, overlap: int = 4) -> list[tuple[int, int]]:
    """The spans ``[start, end)`` the model draws: each ``size`` frames, each sharing ``overlap`` frames with the one
    before, the last ending on the last frame. A run shorter than ``size`` is one span of its own length."""
    if count <= size:
        return [(0, count)] if count > 0 else []
    hop = max(1, size - max(0, min(overlap, size - 1)))
    starts = list(range(0, count - size + 1, hop))
    if starts[-1] + size < count:
        starts.append(count - size)
    return [(s, s + size) for s in starts]


def weights_in(span: tuple[int, int], overlap: int) -> list[float]:
    """A window's say in each of its frames: 1 in its middle, falling over ``overlap`` frames to each end. Frames one
    window alone drew are whole whatever the weight; shared ones are the weighted mean."""
    start, end = span
    return [float(min(i - start + 1, end - i, overlap + 1)) for i in range(start, end)]


def runs(ids: Sequence[int]) -> list[list[int]]:
    """Consecutive frame numbers, as runs."""
    made: list[list[int]] = []
    for i in ids:
        if made and i == made[-1][-1] + 1:
            made[-1].append(i)
        else:
            made.append([i])
    return made


# -- the face's square -------------------------------------------------------------------------------------------------

def three_points(points: Any) -> Any:
    """Both brows' middles and the nose's base, from the landmarker's 478 points."""
    import numpy as np  # noqa: PLC0415

    return np.stack([points[list(k)].mean(0) for k in (BROW_LEFT, BROW_RIGHT, NOSE)]).astype(np.float64)


def steadied(track: Mapping[int, Any], radius: int = 2) -> dict[int, Any]:
    """Each frame's three points, half its own and half the mean of the frames within ``radius`` that have a face."""
    import numpy as np  # noqa: PLC0415

    return {i: 0.5 * own + 0.5 * np.mean([track[j] for j in range(i - radius, i + radius + 1) if j in track], 0)
            for i, own in track.items()}


def to_square(three: Any, side: int = SIDE) -> Any:
    """The 2x3 matrix that carries a frame's pixels onto the model's square: the turn, scale and shift (no shear)
    that best lays the three points on the template, then the template's box stretched to the square."""
    import numpy as np  # noqa: PLC0415

    src, dst = np.asarray(three, np.float64), np.asarray(TEMPLATE, np.float64)
    ms, md = src.mean(0), dst.mean(0)
    s, d = src - ms, dst - md
    spread = float((s ** 2).sum())
    if spread < 1e-6:
        raise Refusal("the face's three points fall on one spot: the face is too small to follow")
    c = float((s * d).sum()) / spread
    n = float((s[:, 0] * d[:, 1] - s[:, 1] * d[:, 0]).sum()) / spread
    turn = np.array([[c, -n], [n, c]])
    matrix = np.concatenate([turn, (md - turn @ ms)[:, None]], 1)
    return np.array([[side / TEMPLATE_BOX[0]], [side / TEMPLATE_BOX[1]]]) * matrix


def inverse(matrix: Any) -> Any:
    import numpy as np  # noqa: PLC0415

    back = np.linalg.inv(matrix[:, :2])
    return np.concatenate([back, (-back @ matrix[:, 2])[:, None]], 1)


def sample(image: Any, matrix: Any, width: int, height: int, origin: tuple[int, int] = (0, 0),
           outside: float | None = None) -> Any:
    """A ``height`` by ``width`` picture whose pixel (x, y) is ``image`` read, between its four nearest pixels, at
    ``matrix`` applied to (x + origin x, y + origin y). Past ``image``'s edge it reads the edge, or ``outside``."""
    import numpy as np  # noqa: PLC0415

    ys, xs = np.mgrid[0:height, 0:width].astype(np.float64)
    xs, ys = xs + origin[0], ys + origin[1]
    sx = matrix[0, 0] * xs + matrix[0, 1] * ys + matrix[0, 2]
    sy = matrix[1, 0] * xs + matrix[1, 1] * ys + matrix[1, 2]
    h, w = image.shape[:2]
    away = (sx < -0.5) | (sy < -0.5) | (sx > w - 0.5) | (sy > h - 0.5)
    sx, sy = np.clip(sx, 0, w - 1), np.clip(sy, 0, h - 1)
    x0, y0 = np.minimum(sx.astype(np.intp), max(0, w - 2)), np.minimum(sy.astype(np.intp), max(0, h - 2))
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = sx - x0, sy - y0
    if image.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    source = image.astype(np.float32)
    made = (source[y0, x0] * (1 - fx) + source[y0, x1] * fx) * (1 - fy) + (source[y1, x0] * (1 - fx) + source[y1, x1] * fx) * fy
    if outside is not None:
        made[away] = outside
    return made


def box_mean(plane: Any, radius: int) -> Any:
    """The mean over a square of ``2 * radius + 1`` pixels, the edge repeated."""
    import numpy as np  # noqa: PLC0415

    if radius < 1:
        return plane.astype(np.float32)
    made = plane.astype(np.float32)
    for axis in (0, 1):
        padded = np.concatenate([np.repeat(made.take([0], axis), radius + 1, axis), made,
                                 np.repeat(made.take([-1], axis), radius, axis)], axis)
        total = np.cumsum(padded, axis, dtype=np.float64)
        size = made.shape[axis]
        made = ((total.take(range(2 * radius + 1, 2 * radius + 1 + size), axis) - total.take(range(0, size), axis))
                / (2 * radius + 1)).astype(np.float32)
    return made


def soft_matte(keep: Any, feather: int | None = None) -> Any:
    """How much of the drawn face replaces the source, 0 to 1, in the square: nothing where the model's mask keeps the
    source, nothing within the feather of that edge or of the square's own, rising to all deep inside what it drew."""
    import numpy as np  # noqa: PLC0415

    side = keep.shape[0]
    radius = max(1, side // 32) if feather is None else feather
    drawn = (keep < 0.5).astype(np.float32)
    drawn[:radius], drawn[-radius:], drawn[:, :radius], drawn[:, -radius:] = 0, 0, 0, 0
    return np.clip((box_mean(drawn, radius) - 0.5) * 2, 0, 1) * drawn


def region(back: Any, width: int, height: int, side: int = SIDE) -> tuple[int, int, int, int]:
    """The frame's box that holds the square, cut to the frame."""
    import numpy as np  # noqa: PLC0415

    corners = np.array([[0, 0, 1], [side, 0, 1], [0, side, 1], [side, side, 1]], np.float64) @ back.T
    x0, y0 = np.floor(corners.min(0)).astype(int)
    x1, y1 = np.ceil(corners.max(0)).astype(int) + 1
    return max(0, int(x0)), max(0, int(y0)), min(width, int(x1)), min(height, int(y1))


# -- the method --------------------------------------------------------------------------------------------------------

def sharpen(frames: Sequence[Any], found: Sequence[Any], count: int, model: Any, sound: Any, *, overlap: int = 4,
            size: int = WINDOW) -> tuple[dict[int, tuple[tuple[int, int, int, int], Any, Any]], dict[str, Any]]:
    """The new mouth of each of the first ``count`` frames that has a face: ``{frame: (box, pixels, matte)}`` where
    ``pixels`` is the frame's box with the drawn mouth in it and ``matte`` (0 to 255) says where it was put; and the
    measures. ``model`` has ``mask`` (the square, 1 where the source is kept) and ``draw(faces, sound, at)``: ``size``
    RGB squares and their sound rows in, the same squares with the mouth drawn out."""
    import numpy as np  # noqa: PLC0415

    height, width = frames[0].shape[:2]
    track = steadied({i: three_points(found[i]) for i in range(count) if found[i] is not None})
    squares = {i: to_square(three) for i, three in track.items()}
    alpha_square = soft_matte(np.asarray(model.mask, np.float32))
    mouth = alpha_square > 0.5
    patches: dict[int, tuple[tuple[int, int, int, int], Any, Any]] = {}
    change: dict[int, float] = {}       # frame -> how much the drawn mouth changed from the frame before
    seams: set[int] = set()
    calls = 0

    def finish(i: int, face: Any, before: Any) -> None:
        box = region(inverse(squares[i]), width, height)
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0:
            return
        alpha = sample(alpha_square, squares[i], x1 - x0, y1 - y0, (x0, y0), outside=0.0)
        drawn = sample(face, squares[i], x1 - x0, y1 - y0, (x0, y0))[..., ::-1]      # the frames are BGR
        source = frames[i][y0:y1, x0:x1]
        mixed = np.clip(drawn * alpha[..., None] + source * (1 - alpha[..., None]), 0, 255).round().astype(np.uint8)
        patches[i] = (box, np.where(alpha[..., None] > 0, mixed, source), np.clip(alpha * 255, 0, 255).round().astype(np.uint8))
        if before is not None and mouth.any():
            change[i] = float(np.abs(face[mouth] - before[mouth]).mean())

    for run in runs(sorted(squares)):
        faces = [sample(frames[i][..., ::-1], inverse(squares[i]), SIDE, SIDE) for i in run]
        pending: dict[int, list[Any]] = {}     # place in the run -> [weighted sum, weight]
        spans, last = windows(len(run), size, overlap), None
        for k, (start, end) in enumerate(spans):
            at = list(range(start, end)) + [end - 1] * (size - (end - start))     # a short run repeats its last frame
            drawn = model.draw(np.clip(np.stack([faces[j] for j in at]), 0, 255).round().astype(np.uint8),
                               np.stack([sound[run[j]] for j in at]), [run[j] for j in at])
            calls += 1
            if k:
                seams.update((run[start], run[min(spans[k - 1][1], len(run) - 1)]))
            for j, share in zip(range(start, end), weights_in((start, end), overlap)):
                held = pending.setdefault(j, [0.0, 0.0])
                held[0] = held[0] + drawn[j - start].astype(np.float32) * share
                held[1] += share
            done_before = spans[k + 1][0] if k + 1 < len(spans) else len(run)
            for j in sorted(p for p in pending if p < done_before):
                total, share = pending.pop(j)
                face = total / share
                finish(run[j], face, last)
                last = face
    at_seams = [v for i, v in change.items() if i in seams]
    between = [v for i, v in change.items() if i not in seams]
    ratio = round(float(np.mean(at_seams)) / max(1e-6, float(np.mean(between))), 3) if at_seams and between else None
    sides = [SIDE / float(np.hypot(m[0, 0], m[1, 0])) for m in squares.values()]
    return patches, {"frames_drawn": len(patches), "model_calls": calls, "window": size, "overlap": overlap,
                     "joins": len(seams) // 2 if seams else 0, "join_flicker": ratio,
                     "face_square_px": round(float(np.median(sides)), 1) if sides else None}


def measures(before: Sequence[float | None], after: Sequence[float | None], loud: Sequence[float], fps: float,
             words: Sequence[Mapping[str, Any]] | None, follow: Any, lips: Any) -> dict[str, Any]:
    """The mouth read back: how its opening follows the line's loudness before and after (``ml_media.follow``), and,
    given the line's words, whether the lips closed at each p, b and m (``lip_closure.closure``)."""
    said = {"mouth_follows_line": {"before": follow([v or 0.0 for v in before], list(loud)),
                                   "after": follow([v or 0.0 for v in after], list(loud))}}
    if words is not None:
        said["closure"] = {"before": lips.closure(list(before), fps, words), "after": lips.closure(list(after), fps, words)}
    return said


def warnings(stats: Mapping[str, Any], read: Mapping[str, Any], fps: float) -> list[str]:
    said = []
    flicker = stats.get("join_flicker")
    if flicker is not None and flicker > FLICKER_WARN:
        said.append(f"the mouth changes {flicker:g} times more at the joins between windows than between them: raise overlap, "
                    "or watch the joins before using the take")
    side = stats.get("face_square_px")
    if side is not None and side < SMALL_FACE:
        said.append(f"the face fills about {side:g} pixels: at that size video.lip_sync (the light route) looks the same for less")
    if not 20 <= fps <= 30:
        said.append(f"the clip runs at {fps:g} frames a second and the model learned mouths at 25: watch the motion, or send it at 25")
    after = read["mouth_follows_line"]["after"]
    if after.get("correlation") is None:
        said.append("the mouth's movement could not be measured against the line: look at every frame")
    elif after["correlation"] < 0.4 or abs(after["lag_frames"]) > 2:
        said.append(f"the mouth's opening follows the line's loudness weakly ({after['correlation']:g} at {after['lag_frames']} "
                    "frames; 0.4 and above within two frames is good). A whispered line measures low on any face")
    hit = (read.get("closure") or {}).get("after", {}).get("hit_rate")
    if hit is not None and hit < 0.5:
        said.append(f"the lips closed at {hit:.0%} of the line's p, b and m sounds: watch those words")
    return said


# -- the model (never loaded in a test) --------------------------------------------------------------------------------

# YAML 1.1's float needs a dot, so PyYAML reads LatentSync's ``1e-5`` (its group norm's eps) as text and the U-Net
# stops in group_norm (the farm's first L4 call, 14 Dec 2026). LatentSync's own code reads the file with OmegaConf,
# whose loader adds this rule: a number with an exponent and no dot is a float.
FLOAT = (r"^(?:[-+]?(?:[0-9][0-9_]*)\.[0-9_]*(?:[eE][-+]?[0-9]+)?|[-+]?(?:[0-9][0-9_]*)(?:[eE][-+]?[0-9]+)"
         r"|\.[0-9_]+(?:[eE][-+][0-9]+)?|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$")


def read_config(text: str) -> Any:
    """A LatentSync config as its own OmegaConf load reads it: YAML, with ``1e-5`` a float."""
    import re  # noqa: PLC0415

    import yaml  # noqa: PLC0415

    class Loader(yaml.SafeLoader):
        pass

    Loader.yaml_implicit_resolvers = {k: list(v) for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
    Loader.add_implicit_resolver("tag:yaml.org,2002:float", re.compile(FLOAT), list("-+0123456789."))
    return yaml.load(text, Loader=Loader)  # noqa: S506 (a SafeLoader with one more float rule)


class LatentSync:
    """LatentSync 1.6's U-Net on the image's own VAE (sd-vae-ft-mse) and Whisper tiny, driven a window at a time as its
    pipeline does (``latentsync/pipelines/lipsync_pipeline.py`` at revision a229c39): twenty DDIM steps, guidance 1.5,
    one noise for every frame. Its face finder and its video reader are not used."""

    def __init__(self, spec: Mapping[str, Any], folder: Path, mm: Any, steps: int, guidance: float, seed: int) -> None:
        import cv2  # noqa: PLC0415
        import torch  # noqa: PLC0415
        from diffusers import AutoencoderKL, DDIMScheduler  # noqa: PLC0415
        from transformers import AutoFeatureExtractor, WhisperModel  # noqa: PLC0415

        code = Path(spec["tools"][CODE_TOOL])
        if str(code) not in sys.path:
            sys.path.append(str(code))
        from latentsync.models.unet import UNet3DConditionModel  # noqa: PLC0415

        self.torch, self.steps, self.guidance = torch, steps, guidance
        self.dev = mm.device()
        if self.dev != "cuda":
            raise Refusal("the sharp route needs a GPU machine: this worker has none")
        self.dtype = torch.float16
        config = read_config((code / "configs" / "unet" / "stage2_512.yaml").read_text())
        self.unet, _ = UNet3DConditionModel.from_pretrained(config["model"], str(folder / "latentsync_unet.pt"), device="cpu")
        self.unet = self.unet.to(self.dev, self.dtype).eval()
        self.vae = AutoencoderKL.from_pretrained(mm.model(spec, "sd-vae-ft-mse"), torch_dtype=self.dtype).to(self.dev).eval()
        self.scale = 0.18215
        self.scheduler = DDIMScheduler.from_pretrained(str(code / "configs"))
        self.listener = WhisperModel.from_pretrained(mm.model(spec, "whisper-tiny"), dtype=self.dtype).to(self.dev).eval()
        self.features = AutoFeatureExtractor.from_pretrained(mm.model(spec, "whisper-tiny"))
        mask = cv2.resize(cv2.imread(str(code / "latentsync" / "utils" / "mask.png")), (SIDE, SIDE),
                          interpolation=cv2.INTER_LANCZOS4)[..., 0].astype("float32") / 255.0
        self.mask = mask
        self.keep = torch.from_numpy(mask)[None, None].to(self.dev)
        self.noise = torch.randn(1, 4, 1, SIDE // 8, SIDE // 8, generator=torch.Generator().manual_seed(seed)).to(self.dev, self.dtype)

    def listen(self, line: Any, fps: float, count: int) -> Any:
        """Each frame's sound: ten rows of Whisper's five layers around it (four before, six after), as 50 by 384."""
        import numpy as np  # noqa: PLC0415

        torch = self.torch
        with torch.no_grad():
            heard = torch.cat([torch.stack(self.listener.encoder(
                self.features(line[s:s + 480000], return_tensors="pt", sampling_rate=16000).input_features.to(self.dev, self.dtype),
                output_hidden_states=True).hidden_states, dim=2) for s in range(0, len(line), 480000)], 1)[0]
        heard = heard[:max(1, math.floor(len(line) / 16000 * 50))].float().cpu().numpy()
        rows = np.clip(np.arange(-4, 6)[None, :] + (np.arange(count) * 50 / fps).astype(int)[:, None], 0, len(heard) - 1)
        return heard[rows].reshape(count, 50, 384)

    def draw(self, faces: Any, sound: Any, at: Sequence[int]) -> Any:
        torch = self.torch
        count = len(faces)
        with torch.no_grad():
            whole = torch.from_numpy(faces).to(self.dev).permute(0, 3, 1, 2).float() / 127.5 - 1
            five = lambda v: v.permute(1, 0, 2, 3).unsqueeze(0)  # noqa: E731 - frames first to frames third
            encode = lambda v: five(self.vae.encode(v.to(self.dtype)).latent_dist.mode() * self.scale)  # noqa: E731
            small = torch.nn.functional.interpolate(self.keep.expand(count, 1, SIDE, SIDE), size=(SIDE // 8, SIDE // 8))
            given = torch.cat([five(small.to(self.dtype)), encode(whole * self.keep), encode(whole)], 1)
            heard = torch.from_numpy(sound).to(self.dev, self.dtype)
            guided = self.guidance > 1.0
            if guided:
                heard, given = torch.cat([torch.zeros_like(heard), heard]), torch.cat([given] * 2)
            self.scheduler.set_timesteps(self.steps, device=self.dev)
            latents = self.noise.repeat(1, 1, count, 1, 1) * self.scheduler.init_noise_sigma
            for t in self.scheduler.timesteps:
                asked = self.scheduler.scale_model_input(torch.cat([latents] * 2) if guided else latents, t)
                said = self.unet(torch.cat([asked, given], 1), t, encoder_hidden_states=heard).sample
                if guided:
                    without, with_sound = said.chunk(2)
                    said = without + self.guidance * (with_sound - without)
                latents = self.scheduler.step(said, t, latents).prev_sample
            made = self.vae.decode((latents[0].permute(1, 0, 2, 3) / self.scale).to(self.dtype)).sample.float()
            made = made * (1 - self.keep) + whole * self.keep
        return ((made / 2 + 0.5).clamp(0, 1) * 255).round().byte().permute(0, 2, 3, 1).cpu().numpy()


# -- the call ----------------------------------------------------------------------------------------------------------

def _beside(name: str) -> Any:
    """A module beside this file, loaded by path once (``-I`` keeps this folder off ``sys.path``)."""
    import importlib.util  # noqa: PLC0415

    stem = name.removesuffix(".py")
    if stem not in sys.modules:
        spec = importlib.util.spec_from_file_location(stem, Path(__file__).with_name(name))
        module = importlib.util.module_from_spec(spec)
        sys.modules[stem] = module
        spec.loader.exec_module(module)
    return sys.modules[stem]


def run(spec: Mapping[str, Any], load: Any = LatentSync) -> dict[str, Any]:
    import numpy as np  # noqa: PLC0415

    p, started = spec["params"], time.time()
    record = _beside("consent_record.py")
    try:                                        # before any weight is pulled
        granted = record.gate(p, ("video", "audio"), record.NEW_LINE)
    except record.ConsentRefusal as refused:
        raise Refusal(str(refused)) from None
    folder = weights_or_refuse(NAME)            # before any decode: a set that is not mirrored costs nothing
    mm, lips = _beside("ml_media.py"), _beside("lip_closure.py")
    tools = spec["tools"]
    clip = mm.Clip(tools, p["video"])
    frames = clip.load(int(p.get("max_frames", 300)))
    heard = subprocess.run([tools["ffmpeg"], "-nostdin", "-v", "error", *mm.LOCAL, "-i", p["audio"], "-map", "0:a:0", "-ac", "1",
                            "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    if heard.returncode:
        raise Refusal(f"{p['audio']} has no readable sound: {heard.stderr.decode(errors='replace').strip()[:200]}")
    line = np.frombuffer(heard.stdout, np.float32)
    if len(line) < 4800:
        raise Refusal("the line is under 0.3 s")
    needed = math.ceil(len(line) / 16000 * clip.fps)
    if needed > len(frames) + clip.fps / 2:
        raise Refusal(f"the line is {len(line) / 16000:.2f} s and the shot's first {len(frames)} frames are "
                      f"{len(frames) / clip.fps:.2f} s: send a longer shot, a higher max_frames, or the line cut at a pause")
    spoken = min(len(frames), needed)
    found = mm.landmarks(spec, frames, clip.fps)
    with_face = sum(1 for i in range(spoken) if found[i] is not None)
    if with_face < max(1, spoken // 4):
        raise Refusal(f"a face was found in {with_face} of the line's {spoken} frames: cut to the shot where the speaker faces the camera")
    model = load(spec, folder, mm, int(p.get("steps", 20)), float(p.get("guidance", 1.5)), int(p.get("seed", 1247)))
    patches, stats = sharpen(frames, found, spoken, model, model.listen(line, clip.fps, spoken), overlap=int(p.get("overlap", 4)))

    def made_frame(i: int) -> Any:
        frame = frames[i].copy()
        if i in patches:
            (x0, y0, x1, y1), pixels, _ = patches[i]
            frame[y0:y1, x0:x1] = pixels
        return frame

    picture = mm.Writer(spec, mm.video_name(spec, "lip_sync"), clip.width, clip.height, clip.rate, clip.matrix, p["audio"])
    mask = mm.Writer(spec, mm.video_name(spec, "matte"), clip.width, clip.height, clip.rate, clip.matrix)
    for i in range(spoken if p.get("trim", True) else len(frames)):
        picture.put(made_frame(i))
        matte = np.zeros((clip.height, clip.width, 3), np.uint8)
        if i in patches:
            (x0, y0, x1, y1), _, alpha = patches[i]
            matte[y0:y1, x0:x1] = alpha[..., None]
        mask.put(matte)
    picture.close()
    mask.close()
    loud = [math.log(1e-3 + float(np.sqrt(np.mean(np.square(
        line[int(i / clip.fps * 16000):max(int(i / clip.fps * 16000) + 1, int((i + 1) / clip.fps * 16000))]))))) for i in range(spoken)]
    after = mm.landmarks(spec, (made_frame(i) for i in range(spoken)), clip.fps)
    opened = lambda points: [mm.opening(q) if q is not None else None for q in points]  # noqa: E731
    read = measures(opened(found[:spoken]), opened(after), loud, clip.fps,
                    lips.words_of(p["transcript"]) if p.get("transcript") else None, mm.follow, lips)
    doc = {"op": "video.lip_sync.sharp", "consent": granted, "model": "LatentSync 1.6", "weights": NAME, "mouth_px": SIDE, "frames": spoken,
           "frames_read": len(frames), "fps": clip.rate, "frames_with_face": with_face,
           "line_cut_s": round(max(0.0, (needed - spoken) / clip.fps), 3), **stats, **read,
           "warnings": warnings(stats, read, clip.fps)}
    mm.report(doc, started)
    return doc


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: lip_sync_sharp.py <spec json>", file=sys.stderr)
        return 2
    os.environ.update({"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"})
    Path("out").mkdir(exist_ok=True)
    try:
        run(json.loads(argv[1]))
    except Refusal as refusal:
        print(f"TOOL_FAILED {refusal}", file=sys.stderr, flush=True)
        return 1
    except Exception as failure:  # noqa: BLE001 - whatever a model or a decoder raises is the call's plain reason
        print(f"TOOL_FAILED lip_sync_sharp stopped: {type(failure).__name__}: {str(failure)[:300]}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    if not __package__:     # run by path under -I: name this folder as a package so the relative import in _weights_dir resolves
        import importlib.util

        here = Path(__file__).resolve().parent
        package = importlib.util.spec_from_file_location("render_worker", here / "__init__.py", submodule_search_locations=[str(here)])
        sys.modules["render_worker"] = importlib.util.module_from_spec(package)
        package.loader.exec_module(sys.modules["render_worker"])
        __package__ = "render_worker"
    sys.exit(main(sys.argv))
