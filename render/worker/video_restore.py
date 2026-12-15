"""Two repairs that work on the whole clip, with weights pulled on demand: ``video.face_restore`` and
``video.matte_refine``.

``video.face_restore`` sharpens a soft face on every frame (after a 256 px lip sync, an upscale or a heavy encode) with
RestoreFormer++ (Apache-2.0). It is ``video_region_fix.fix_clip`` with one more model: the largest face is followed, cut,
restored at 512 px with the model's change steadied over time, mixed back by ``strength`` and feathered in; the flicker
and the sharpness inside the face are measured. It changes a person's face, so it runs only with the consent record.

``video.matte_refine`` turns a hard matte of a clip (``video.segment``'s) into a soft one that keeps hair and fur edges,
with ViTMatte (Apache-2.0). On every frame the matte's edge becomes an unknown band, the model reads the frame and the
band, and the soft edge is averaged with its neighbours' inside the band only; the matte's flicker is measured before
and after.

Each model loads only on a machine that holds its weights, through ``_weights_dir``; nothing here was run with a real
model. Needs numpy; the models need PyTorch (and transformers, PyYAML and the pinned RestoreFormer++ code), all
imported late.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np

FACE_SET = "restoreformer-pp"
MATTE_SET = "vitmatte-small-composition-1k"
FACE_FILE = "RestoreFormer++.ckpt"
FACE_CODE = "/opt/tools/restoreformer"
ROLES = ("face_rights",)
BAND_MAX = 64
#: A matte value at or above HIGH is surely the subject, at or below LOW surely not (8-bit levels).
LOW, HIGH = 26, 230
#: After a lip sync, the restored mouth may change from frame to frame at most this many times as much as the source's.
MOUTH_FLICKER_MAX = 1.25


def _fix() -> Any:
    """``video_region_fix``: the shared whole-clip helper, the frame reader and the writer."""
    try:
        from . import video_region_fix  # noqa: PLC0415
    except ImportError:   # loaded by path beside tool_run.py (-I): no package to import from
        video_region_fix = _beside("video_region_fix")
    return video_region_fix


def _beside(name: str) -> Any:
    import importlib.util  # noqa: PLC0415

    path = Path(__file__).with_name(f"{name}.py")
    spec = importlib.util.spec_from_file_location(f"{name}_beside_restore", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _weights_dir(name: str) -> Path:
    """The folder that holds the weight set ``name``, each file checked by hash: the only way this module reaches
    weights. Tests replace it."""
    try:
        from . import weights  # noqa: PLC0415
    except ImportError:
        weights = _beside("weights")
    return weights.ensure(name)


def _held(name: str) -> Path:
    """The set's folder, or the plain refusal ``WEIGHTS_NOT_MIRRORED:<name>``."""
    vf = _fix()
    try:
        return Path(_weights_dir(name))
    except vf.FixFailure:
        raise
    except Exception as error:  # noqa: BLE001 - the mechanism's own class is looked up by name: it may be absent here
        if type(error).__name__ in ("WeightsUnavailable", "FileNotFoundError", "ModuleNotFoundError", "ImportError"):
            raise vf.FixRefusal(f"WEIGHTS_NOT_MIRRORED:{name}") from None
        raise


def _consent() -> Any:
    try:
        from . import consent_record  # noqa: PLC0415
    except ImportError:
        consent_record = _beside("consent_record")
    return consent_record


# -- video.face_restore ------------------------------------------------------------------------------------------------

def sharpness(picture: Any) -> float:
    """The variance of the picture's Laplacian on brightness: higher is sharper. A measure, not a judgement."""
    y = np.asarray(picture, dtype=np.float32) @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    if min(y.shape) < 3:
        return 0.0
    lap = y[1:-1, 1:-1] * 4 - y[:-2, 1:-1] - y[2:, 1:-1] - y[1:-1, :-2] - y[1:-1, 2:]
    return float(lap.var())


def mixed(model: Callable[..., Any], strength: float) -> Callable[..., Any]:
    """``model`` with its result mixed with the crop it was given: 1 is the model's picture, 0 the source."""
    def mix(crop: Any, *, index: int, seed: int, guide: Any = None) -> Any:
        made = np.asarray(model(crop, index=index, seed=seed, guide=guide), dtype=np.float32)
        if made.shape != crop.shape:
            return made
        return np.clip(np.rint(crop.astype(np.float32) * (1 - strength) + made * strength), 0, 255).astype(np.uint8)
    return mix


def restore_clip(read: Callable[[], Iterable[Any]], write: Callable[[Any], None], track: Sequence[Any],
                 model: Callable[..., Any], *, strength: float = 0.8, **options: Any) -> dict[str, Any]:
    """The face in ``track`` restored on every frame through ``fix_clip``, with the sharpness inside the face before
    and after. ``options`` are ``fix_clip``'s."""
    vf = _fix()
    followed = vf.follow(track)
    margin = float(options.get("margin", 0.3))
    before, after = [], []

    def watch(index: int, source: Any, output: Any) -> None:
        if followed is None or index >= len(followed):
            return
        x0, y0, x1, y1 = vf.region_rect(followed[index], margin, source.shape[1], source.shape[0])
        before.append(sharpness(source[y0:y1, x0:x1]))
        after.append(sharpness(output[y0:y1, x0:x1]))

    done = vf.fix_clip(read, write, [{"track": list(track), "model": mixed(model, strength)}], watch=watch,
                       **{"size": 512, "margin": margin, **options})
    b, a = (round(float(np.median(v)), 3) if v else None for v in (before, after))
    return {**done, "strength": strength,
            "sharpness": {"median_before": b, "median_after": a, "sharper": None if b is None else bool(a > b),
                          "note": "variance of the Laplacian of brightness inside the followed face, on the frame at "
                                  "its own size; it says the face has more fine detail, not that the detail is true"}}


def _box(a: Any, r: int) -> Any:
    """The mean of ``a`` over a square of side 2r+1 round each pixel (edges repeated), from summed areas."""
    if r <= 0:
        return a.astype(np.float32)
    padded = np.pad(a.astype(np.float64), r + 1, mode="edge")
    total = padded.cumsum(0).cumsum(1)
    k = 2 * r + 1
    h, w = a.shape
    s = total[k:k + h, k:k + w] - total[:h, k:k + w] - total[k:k + h, :w] + total[:h, :w]
    return (s / (k * k)).astype(np.float32)


def mouth_weight(matte: Any, reach: int) -> tuple[Any, Any]:
    """From a lip sync's matte (white where the mouth was drawn): the weight, 0 to 1, that lets the restored face in
    (the drawn region grown by about ``reach`` / 2 px and feathered over ``reach``), and the ring of face just outside
    it that the mouth must match (out to three times ``reach``)."""
    grey = np.asarray(matte, dtype=np.float32)
    grey = (grey if grey.ndim == 2 else grey[..., 0]) / 255.0
    weight = np.clip(_box(grey, reach) * 2.0, 0.0, 1.0)
    ring = (_box(grey, 3 * reach) > 0.02) & (weight < 0.05)
    return weight, ring


class AfterMouth:
    """``video.face_restore`` after a lip sync: each restored frame is let in only where the lip sync's matte drew the
    mouth (grown and feathered), so the rest of the face stays the source's pixels. It measures, inside the mouth, the
    flicker (mean change from one frame to the next, source against result) and the sharpness against the ring of
    face round it: a drawn mouth that is softer than the face round it is what this repair is for."""

    def __init__(self, write: Callable[[Any], None], sources: Iterable[Any], mattes: Iterable[Any], reach: int) -> None:
        self.write_out, self.sources, self.mattes, self.reach = write, iter(sources), iter(mattes), reach
        self.last: tuple[Any, Any, Any] | None = None
        self.change = {"source": [], "result": []}
        self.ratio = {"source": [], "result": []}
        self.frames = 0

    def write(self, frame: Any) -> None:
        source = np.asarray(next(self.sources), dtype=np.float32)
        try:
            matte = next(self.mattes)
        except StopIteration:
            raise _fix().FixFailure("the matte has fewer frames than the video: use the lip sync's own out/matte.mp4") from None
        weight, ring = mouth_weight(matte, self.reach)
        if weight.shape != source.shape[:2]:
            raise _fix().FixFailure("the matte is not the video's size: use the lip sync's own out/matte.mp4")
        made = source * (1 - weight[..., None]) + np.asarray(frame, dtype=np.float32) * weight[..., None]
        result = np.clip(np.rint(made), 0, 255).astype(np.uint8)
        self.write_out(result)
        inside = weight > 0.5
        if inside.any():
            for key, picture in (("source", source), ("result", result.astype(np.float32))):
                if ring.any():
                    lap = _laplace(picture)
                    face = float(lap[ring].var())
                    if face > 0:
                        self.ratio[key].append(float(lap[inside].var()) / face)
            if self.last is not None and self.last[2].any():
                both = inside & self.last[2]
                if both.any():
                    self.change["source"].append(float(np.abs(source - self.last[0])[both].mean()))
                    self.change["result"].append(float(np.abs(result.astype(np.float32) - self.last[1])[both].mean()))
        self.last = (source, result.astype(np.float32), inside)
        self.frames += 1

    def report(self) -> dict[str, Any]:
        med = lambda v: round(float(np.median(v)), 4) if v else None  # noqa: E731
        src, res = med(self.change["source"]), med(self.change["result"])
        ratio = None if not src or res is None else round(res / src, 3)
        return {"frames": self.frames, "grow_px": self.reach,
                "mouth_flicker": {"source": src, "result": res, "ratio": ratio,
                                  "steady": None if ratio is None else bool(ratio <= MOUTH_FLICKER_MAX),
                                  "note": "median mean change inside the mouth from one frame to the next; ratio is "
                                          f"result over source, steady at most {MOUTH_FLICKER_MAX}"},
                "mouth_vs_face_sharpness": {"source": med(self.ratio["source"]), "result": med(self.ratio["result"]),
                                            "note": "variance of the Laplacian inside the mouth over that of the ring "
                                                    "of face round it: under 1 the mouth is softer than the face"}}


def _laplace(picture: Any) -> Any:
    y = np.asarray(picture, dtype=np.float32) @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    out = np.zeros_like(y)
    out[1:-1, 1:-1] = y[1:-1, 1:-1] * 4 - y[:-2, 1:-1] - y[2:, 1:-1] - y[1:-1, :-2] - y[1:-1, 2:]
    return out


def load_face_model(folder: Path, code: str = FACE_CODE) -> Callable[..., Any]:
    """RestoreFormer++ (Apache-2.0) from its pinned code folder and the set's checkpoint. Never run on this
    repository's own machines: the checkpoint's layout (``state_dict`` under ``vqvae.``) and the picture range
    (-1 to 1) are read from the publisher's code, not tried."""
    vf = _fix()
    try:
        import torch  # noqa: PLC0415
        import yaml  # noqa: PLC0415
    except ImportError as error:
        raise vf.FixAbsent(f"this image does not carry {error.name}") from None
    config = Path(code) / "configs" / "RestoreFormerPlusPlus.yaml"
    if not config.exists():
        raise vf.FixAbsent("this image does not carry RestoreFormer++'s code")
    sys.path.append(code)
    from RestoreFormer.modules.vqvae.vqvae_arch import VQVAEGANMultiHeadTransformer  # noqa: PLC0415

    params = yaml.safe_load(config.read_text())["model"]["params"]["ddconfig"]["params"]
    net = VQVAEGANMultiHeadTransformer(**params)
    held = torch.load(str(folder / FACE_FILE), map_location="cpu", weights_only=True)
    held = held.get("state_dict", held)
    net.load_state_dict({k[len("vqvae."):]: v for k, v in held.items() if k.startswith("vqvae.")}, strict=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    net.eval().to(device)

    def model(crop: Any, *, index: int, seed: int, guide: Any = None) -> Any:
        x = torch.from_numpy(np.ascontiguousarray(crop)).to(device).permute(2, 0, 1)[None].float() / 127.5 - 1
        with torch.no_grad():
            made = net(x)
        made = made[0] if isinstance(made, (tuple, list)) else made
        return ((made[0].clamp(-1, 1) + 1) * 127.5).round().permute(1, 2, 0).to("cpu", torch.uint8).numpy()
    return model


def face_restore(spec: Mapping[str, Any]) -> None:
    """``video.face_restore``: the clip's largest face restored on every frame, steadied over time."""
    vf = _fix()
    p = spec["params"]
    consent = _consent()
    try:                                                    # before any weight is pulled or any model loads
        granted = consent.check(p.get("consent"), {"video": Path(str(p["video"]))}, ROLES)
    except consent.ConsentRefusal as refused:
        raise vf.FixRefusal(str(refused)) from None
    video, width, height, fps, most, target = vf._clip(spec, "restored")  # noqa: SLF001 - the same clip rules
    options = {"size": 512, "margin": float(p.get("margin", 0.3)), "feather": float(p.get("feather", 0.12)),
               "window": int(p.get("steady_frames", 3)), "seed": 0}
    find = vf.face_finder(spec, width, height)
    track = [find(frame) for frame in vf.frames_of(spec, video, width, height, most)]
    if not any(box is not None for box in track):
        raise vf.FixFailure("no face was found in the video")
    after = None
    if p.get("matte"):                                      # checked before the weights: a wrong matte costs no pull
        if vf.probe(spec, str(p["matte"]))[:2] != (width, height):
            raise vf.FixFailure("the matte is not the video's size: use the lip sync's own out/matte.mp4")
    model = load_face_model(_held(FACE_SET))
    writer = vf.Writer(spec, video, target, width, height, fps)
    write = writer.write
    if p.get("matte"):
        after = AfterMouth(writer.write, vf.frames_of(spec, video, width, height, most),
                           vf.frames_of(spec, str(p["matte"]), width, height, most),
                           int(p.get("grow_px", max(4, round(0.01 * max(width, height))))))
        write = after.write
    done = restore_clip(lambda: vf.frames_of(spec, video, width, height, most), write, track, model,
                        strength=float(p.get("strength", 0.8)), **options)
    writer.close()
    if after is not None:
        done["after_mouth"] = after.report()
    _report({"op": "video.face_restore", "output": f"out/{target.name}", **done,
             "frames_without_face": sum(box is None for box in track), "weights": [FACE_SET],
             "consent": {k: granted[k] for k in ("schema", "sha256", "project", "roles")},
             "note": "the largest face is followed. A restorer invents detail: check that the person still looks like "
                     "themselves (video.face_match against their own picture) and look at the clip in motion"})


# -- video.matte_refine ------------------------------------------------------------------------------------------------

def _spread(mask: Any, reach: int) -> Any:
    """``mask`` grown by ``reach`` pixels in a square (a running maximum along each axis)."""
    out = mask.copy()
    for axis in (0, 1):
        grown = out.copy()
        for step in range(1, reach + 1):
            for sign in (1, -1):
                moved = np.roll(out, sign * step, axis=axis)
                edge = [slice(None)] * 2
                edge[axis] = slice(0, step) if sign == 1 else slice(-step, None)
                moved[tuple(edge)] = False
                grown |= moved
        out = grown
    return out


def trimap(matte: Any, band: int) -> Any:
    """0 where surely background, 255 where surely the subject, 128 in a band ``band`` pixels to each side of the hard
    matte's edge and wherever the matte is already in between."""
    grey = np.asarray(matte)
    grey = grey if grey.ndim == 2 else grey[..., 0]
    inside, outside = grey >= HIGH, grey <= LOW
    unknown = ~(inside | outside) | (_spread(inside, band) & _spread(~inside, band))
    out = np.where(inside, 255, 0).astype(np.uint8)
    out[unknown] = 128
    return out


def refine_clip(frames: Iterable[Any], mattes: Iterable[Any], model: Callable[[Any, Any], Any], write: Callable[[Any], None],
                *, band: int = 12, window: int = 3) -> dict[str, Any]:
    """Each frame's hard matte made soft by ``model(frame, trimap) -> alpha`` (height x width, 0 to 1), kept as it was
    outside the unknown band, averaged with its neighbours' inside the band. ``write`` takes each soft matte as an
    8-bit grey picture. Returns the counts and the matte's flicker before and after."""
    vf = _fix()
    hard, soft, bands = [], [], []
    for frame, matte in zip(frames, mattes):
        if len(soft) >= vf.FRAMES_MAX:
            raise vf.FixFailure(f"more than {vf.FRAMES_MAX} frames: cut the clip into shots first")
        tri = trimap(matte, band)
        if tri.shape != np.asarray(frame).shape[:2]:
            raise vf.FixFailure("the matte is not the video's size")
        alpha = np.asarray(model(frame, tri), dtype=np.float32)
        if alpha.shape != tri.shape:
            raise vf.FixFailure(f"the model returned {alpha.shape}, not the frame's {tri.shape}")
        unknown = tri == 128
        hard.append((tri == 255).astype(np.float32))
        soft.append(np.where(unknown, np.clip(alpha, 0, 1), hard[-1]))
        bands.append(unknown)
    if not soft:
        raise vf.FixFailure("the video has no frames")
    half = max(0, int(window) // 2)
    out = []
    for i, alpha in enumerate(soft):
        near = soft[max(0, i - half): i + half + 1]
        out.append(np.where(bands[i], np.mean(near, axis=0), alpha) if len(near) > 1 else alpha)
        write(np.clip(np.rint(out[-1] * 255), 0, 255).astype(np.uint8))

    def change(series: Sequence[Any]) -> float | None:
        steps = [float(np.abs(b - a)[m | n].mean()) for a, b, m, n in zip(series, series[1:], bands, bands[1:]) if (m | n).any()]
        return round(float(np.mean(steps)) * 255, 3) if steps else None

    in_between = [float(((a > 0.02) & (a < 0.98)).mean()) for a in out]
    return {"frames": len(out), "band_px": int(band), "steady_window": int(window),
            "unknown_fraction": round(float(np.mean([b.mean() for b in bands])), 5),
            "soft_fraction": round(float(np.mean(in_between)), 5),
            "flicker": {"edge_change_hard": change(hard), "edge_change_soft": change(out),
                        "note": "mean change of the matte between neighbouring frames inside the unknown band, in "
                                "8-bit levels; lower is steadier, and a moving subject is never 0"}}


def load_matte_model(folder: Path) -> Callable[[Any, Any], Any]:
    """ViTMatte small (Apache-2.0) through transformers, from the set's folder only. Never run on this repository's
    own machines."""
    vf = _fix()
    try:
        import torch  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
        from transformers import VitMatteForImageMatting, VitMatteImageProcessor  # noqa: PLC0415
    except ImportError as error:
        raise vf.FixAbsent(f"this image does not carry {error.name}") from None
    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = VitMatteImageProcessor.from_pretrained(str(folder), local_files_only=True)
    net = VitMatteForImageMatting.from_pretrained(str(folder), local_files_only=True).eval().to(device)

    def model(frame: Any, tri: Any) -> Any:
        height, width = tri.shape
        inputs = processor(images=Image.fromarray(np.ascontiguousarray(frame)), trimaps=Image.fromarray(tri), return_tensors="pt")
        with torch.no_grad():
            alphas = net(pixel_values=inputs["pixel_values"].to(device)).alphas
        return alphas[0, 0, :height, :width].float().cpu().numpy()   # the processor pads to a multiple of 32
    return model


def matte_refine(spec: Mapping[str, Any]) -> None:
    """``video.matte_refine``: a clip's hard matte made soft at hair and fur edges, on every frame."""
    vf = _fix()
    p = spec["params"]
    video, width, height, fps, most, _ = vf._clip(spec, "matte")  # noqa: SLF001 - the same clip rules
    if vf.probe(spec, p["matte"])[:2] != (width, height):
        raise vf.FixFailure(f"the matte is not the video's {width}x{height}")
    band = int(p.get("band_px", max(4, round(min(width, height) / 60))))
    if not 1 <= band <= BAND_MAX:
        raise vf.FixFailure(f"band_px is 1 to {BAND_MAX}")
    model = load_matte_model(_held(MATTE_SET))
    target = vf.OUT / ("soft_matte" + (".mp4" if (spec.get("codec") or "h264") == "h264" else ".webm"))
    writer = vf.Writer(spec, video, target, width, height, fps)
    done = refine_clip(vf.frames_of(spec, video, width, height, most), vf.frames_of(spec, p["matte"], width, height, most),
                       model, lambda grey: writer.write(np.repeat(grey[..., None], 3, axis=2)), band=band,
                       window=int(p.get("steady_frames", 3)))
    writer.close()
    _report({"op": "video.matte_refine", "output": f"out/{target.name}", **done, "weights": [MATTE_SET],
             "note": "white is the subject. The matte is 8-bit in a 4:2:0 video: for a final composite give it to "
                     "video.alpha with the fill. Only the band around the hard matte's edge is read by the model: a "
                     "hair the hard matte misses by more than band_px stays missed"})


def _report(doc: Mapping[str, Any]) -> None:
    (_fix().OUT / "report.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


OPS = {"face_restore": face_restore, "matte_refine": matte_refine}


def main(argv: list[str]) -> int:
    """``video_restore.py <verb> <spec json>`` in the ML set's interpreter, as ``ops_tools`` starts it."""
    if len(argv) != 3 or argv[1] not in OPS:
        print(f"usage: video_restore.py {'|'.join(OPS)} <spec json>", file=sys.stderr)
        return 2
    vf = _fix()
    spec = json.loads(argv[2])
    tools = spec.get("tools") or {}
    vf.OUT.mkdir(exist_ok=True)
    try:
        try:
            OPS[argv[1]]({"params": spec.get("params") or {}, "ffmpeg": tools.get("ffmpeg"), "ffprobe": tools.get("ffprobe"),
                          "models": tools.get("models"), "codec": spec.get("codec")})
        except vf.FixFailure:
            raise
        except Exception as error:  # noqa: BLE001 - whatever a model or a decoder raises is the call's plain reason
            raise vf.FixFailure(f"it stopped: {type(error).__name__}: {str(error)[:300]}") from None
    except vf.FixFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
