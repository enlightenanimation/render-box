"""``image.watermark`` and ``image.watermark_read``: an invisible mark in a still, and the mark read back, with Adobe's
TrustMark (MIT; variant Q, the publisher's ONNX encoder and decoder, 0.065 GB, pulled on demand).

The mark carries 61 bits under TrustMark's BCH_5 schema: up to 8 printable ASCII characters (``payload``) or a string
of up to 61 zeros and ones (``payload_bits``). The encoder sees the picture at 256 x 256; its change (the residual),
with each channel's mean taken out, is scaled back to the picture's own size and added, so the whole picture carries
the mark (a picture more than twice as long as it is wide carries it in its centre square, the publisher's rule).
After marking, the result is read back three ways (as written, as a JPEG at quality 75, at half size) and the report
says which read back; a mark that does not read back as written is a plain failure, never a silent output.

The models are reached only through ``_weights_dir``; tests give stand-in models to ``mark`` and ``read`` instead.
Needs numpy and Pillow; the models need onnxruntime (imported late).
"""
from __future__ import annotations

import importlib.util
import io
import json
import math
from pathlib import Path
from typing import Any, Callable, Mapping

import numpy as np

WEIGHTS = "trustmark-q"
ENCODER, DECODER = "encoder_Q.onnx", "decoder_Q.onnx"
SIZE = 256
SECRET_BITS = 100
TEXT_MAX, BITS_MAX = 8, 61
SIDE_MIN, SIDE_MAX = 64, 8192
ASPECT_LIMIT = 2.0
FEATHER = 0.01
JPEG_CHECK_QUALITY = 75
FORMATS = {"png": "PNG", "jpeg": "JPEG", "webp": "WEBP"}
PICTURES = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")
EMBED_KEYS = frozenset({"image", "payload", "payload_bits", "strength", "format", "quality"})
READ_KEYS = frozenset({"image"})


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
    spec = importlib.util.spec_from_file_location(f"{name}_beside_watermark", Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _weights_dir(name: str) -> Any:
    try:
        from . import weights  # noqa: PLC0415
    except ImportError:
        weights = _beside("weights")
    return weights.ensure(name)


_LAYER: Any = None


def layer() -> Any:
    """TrustMark's payload layer (``trustmark_ecc.py``, vendored), BCH_5: 61 data bits in 100."""
    global _LAYER
    if _LAYER is None:
        _LAYER = _beside("trustmark_ecc").DataLayer(SECRET_BITS, verbose=False, encoding_mode=1)
    return _LAYER


def payload_bits(params: Mapping[str, Any]) -> tuple[np.ndarray, str, str]:
    """The 100 coded bits for the call's payload, its mode (``text`` or ``binary``) and the payload as it reads back."""
    text, bits = params.get("payload"), params.get("payload_bits")
    if (text is None) == (bits is None):
        raise Refusal("name the mark by payload (up to 8 ASCII characters) or by payload_bits, one of them")
    if text is not None:
        if not isinstance(text, str) or not 1 <= len(text) <= TEXT_MAX or not all(32 <= ord(c) < 127 for c in text):
            raise Refusal(f"payload is 1 to {TEXT_MAX} printable ASCII characters")
        return layer().encode_text([text])[0].astype(np.float32), "text", text
    if not isinstance(bits, str) or not 1 <= len(bits) <= BITS_MAX or set(bits) - {"0", "1"}:
        raise Refusal(f"payload_bits is 1 to {BITS_MAX} zeros and ones")
    return layer().encode_binary([bits])[0].astype(np.float32), "binary", bits


def decoded(raw: Any, mode: str) -> tuple[str | None, bool]:
    """The payload in the decoder's 100 answers (``> 0`` is a one), or ``(None, False)`` when no mark is found."""
    found = np.asarray(raw, dtype=np.float32).reshape(1, SECRET_BITS) > 0
    text, ok, _version = layer().decode_bitstream(found, mode)[0]
    return (text if ok else None), bool(ok)


def region(width: int, height: int) -> tuple[int, int, int, int]:
    """The box that carries the mark: the whole picture, or its centre square past the aspect limit."""
    if max(width, height) / min(width, height) > ASPECT_LIMIT:
        side = min(width, height)
        left, top = (width - side) // 2, (height - side) // 2
        return left, top, left + side, top + side
    return 0, 0, width, height


def to_model(picture: Any) -> np.ndarray:
    """An RGB Pillow picture as the models' input: (1, 3, 256, 256), -1 to 1, Pillow's bilinear resize."""
    from PIL import Image  # noqa: PLC0415

    small = picture.resize((SIZE, SIZE), Image.BILINEAR)
    return (np.asarray(small, dtype=np.float32) / 127.5 - 1.0).transpose(2, 0, 1)[None]


def _spread(residual: np.ndarray, width: int, height: int) -> np.ndarray:
    """The (3, 256, 256) residual resized to (height, width, 3), channel by channel, bilinear."""
    from PIL import Image  # noqa: PLC0415

    return np.stack([np.asarray(Image.fromarray(residual[c].astype(np.float32), mode="F").resize((width, height),
                                                                                                   Image.BILINEAR))
                     for c in range(3)], axis=2)


def _feather(out: np.ndarray, cover: np.ndarray, box: tuple[int, int, int, int]) -> None:
    """The marked box's outer rows and columns blended into the cover, as the publisher's ``feather_paste`` does."""
    left, top, right, bottom = box
    size = min(50, max(1, int(min(right - left, bottom - top) * FEATHER)), bottom - top, right - left)
    for i in range(size):
        a = (i + 1) / size
        for row in (top + i, bottom - 1 - i):
            out[row, left:right] = a * out[row, left:right] + (1 - a) * cover[row, left:right]
        for col in (left + i, right - 1 - i):
            out[top:bottom, col] = a * out[top:bottom, col] + (1 - a) * cover[top:bottom, col]


def mark(picture: Any, secret: np.ndarray, encoder: Callable[[np.ndarray, np.ndarray], np.ndarray],
         strength: float = 1.0) -> Any:
    """``picture`` (Pillow, any mode) with the mark of ``secret`` (100 coded bits) added: RGB, or RGBA with its alpha
    kept. ``encoder(cover, secret)`` is the model: (1,3,256,256) and (1,100) in, the marked (1,3,256,256) out."""
    from PIL import Image  # noqa: PLC0415

    alpha = picture.getchannel("A") if picture.mode in ("RGBA", "LA") else None
    rgb = picture.convert("RGB")
    cover = np.asarray(rgb, dtype=np.float32)
    box = region(*rgb.size)
    part = rgb.crop(box)
    small = to_model(part)
    stego = np.asarray(encoder(small, secret.reshape(1, SECRET_BITS).astype(np.float32)), dtype=np.float32)
    if stego.shape != (1, 3, SIZE, SIZE):
        raise Failure(f"the encoder answered a {tuple(stego.shape)} picture, not (1, 3, {SIZE}, {SIZE})")
    residual = np.clip(stego, -1, 1)[0] - small[0]
    residual -= residual.mean(axis=(1, 2), keepdims=True)           # no colour shift, the publisher's step
    left, top, right, bottom = box
    big = _spread(residual, right - left, bottom - top)
    marked = cover.copy()
    marked[top:bottom, left:right] = np.clip(big * strength + cover[top:bottom, left:right] / 127.5 - 1, -1, 1) * 127.5 + 127.5
    if box != (0, 0, *rgb.size):
        _feather(marked, cover, box)
    out = Image.fromarray(np.clip(np.rint(marked), 0, 255).astype(np.uint8), "RGB")
    if alpha is not None:
        out.putalpha(alpha)
    return out


def read(picture: Any, decoder: Callable[[np.ndarray], np.ndarray], mode: str = "text") -> tuple[str | None, bool]:
    """The payload marked in ``picture``, read with ``decoder`` ((1,3,256,256) in, (1,100) out)."""
    rgb = picture.convert("RGB")
    return decoded(decoder(to_model(rgb.crop(region(*rgb.size)))), mode)


def psnr(a: Any, b: Any) -> float:
    x, y = (np.asarray(p.convert("RGB"), dtype=np.float64) for p in (a, b))
    mse = float(np.mean((x - y) ** 2))
    return math.inf if mse == 0 else 10 * math.log10(255.0 ** 2 / mse)


def checks(marked: Any, decoder: Callable[[np.ndarray], np.ndarray], mode: str, length: int = BITS_MAX) -> dict[str, Any]:
    """The mark read back as written, after a JPEG at quality 75 and at half size: each the payload read or null. Bits
    always read back as all 61; ``length`` keeps the first ones, as many as were marked."""
    from PIL import Image  # noqa: PLC0415

    buf = io.BytesIO()
    marked.convert("RGB").save(buf, "JPEG", quality=JPEG_CHECK_QUALITY)
    buf.seek(0)
    jpeg = Image.open(buf)
    half = marked.resize((max(1, marked.width // 2), max(1, marked.height // 2)), Image.BICUBIC)
    found = {name: read(p, decoder, mode)[0] for name, p in (("as_written", marked), ("jpeg_75", jpeg), ("half_size", half))}
    return {k: (v[:length] if v is not None and mode == "binary" else v) for k, v in found.items()}


def _open(params: Mapping[str, Any]) -> Any:
    from PIL import Image  # noqa: PLC0415

    name = params.get("image")
    if not isinstance(name, str) or not name.lower().endswith(PICTURES):
        raise Refusal(f"image is one picture ({', '.join(PICTURES)})")
    try:
        picture = Image.open(name)
        picture.load()
    except (OSError, ValueError) as error:
        raise Failure(f"the picture could not be read: {error}") from None
    if min(picture.size) < SIDE_MIN or max(picture.size) > SIDE_MAX:
        raise Refusal(f"the picture is {picture.width} x {picture.height}: each side is {SIDE_MIN} to {SIDE_MAX} px")
    return picture


def _sessions() -> tuple[Callable[..., np.ndarray], Callable[[np.ndarray], np.ndarray]]:
    """The publisher's encoder and decoder from the pulled set, on CPU."""
    try:
        folder = Path(_weights_dir(WEIGHTS))
    except Exception as unavailable:  # noqa: BLE001  the mechanism's own class, or the mechanism itself absent
        if type(unavailable).__name__ in ("WeightsUnavailable", "FileNotFoundError", "ModuleNotFoundError", "ImportError"):
            raise WeightsMissing(WEIGHTS) from None
        raise
    try:
        import onnxruntime as ort  # noqa: PLC0415
    except ImportError:
        raise Absent("onnxruntime is not in this image") from None
    enc = ort.InferenceSession(str(folder / ENCODER), providers=["CPUExecutionProvider"])
    dec = ort.InferenceSession(str(folder / DECODER), providers=["CPUExecutionProvider"])
    e_in = [i.name for i in enc.get_inputs()]
    d_in = dec.get_inputs()[0].name
    return (lambda cover, secret: enc.run(None, {e_in[0]: cover, e_in[1]: secret})[0],
            lambda picture: dec.run(None, {d_in: picture})[0])


def _unknown(params: Mapping[str, Any], allowed: frozenset[str]) -> None:
    extra = sorted(set(params) - allowed)
    if extra:
        raise Refusal(f"unknown params: {', '.join(extra)}")


def embed(params: Mapping[str, Any], tools: Mapping[str, Any] | None = None, *, models: Any = None) -> dict[str, Any]:
    """``image.watermark``: writes ``out/marked.<ext>`` and ``out/watermark.json``; the call's notes."""
    _unknown(params, EMBED_KEYS)
    secret, mode, payload = payload_bits(params)
    strength = float(params.get("strength", 1.0))
    if not 0.2 <= strength <= 2.0:
        raise Refusal("strength is 0.2 to 2.0 (1.0 is the publisher's)")
    fmt = params.get("format", "png")
    if fmt not in FORMATS:
        raise Refusal(f"format is one of {', '.join(FORMATS)}")
    quality = int(params.get("quality", 95))
    picture = _open(params)                                   # read and sized before any weight is pulled
    encoder, decoder = models or _sessions()
    marked = mark(picture, secret, encoder, strength)
    mark_only = marked                                        # the mark's own cost, before any lossy save
    if fmt == "jpeg" and marked.mode == "RGBA":
        marked = marked.convert("RGB")
    out = Path("out")
    out.mkdir(parents=True, exist_ok=True)
    ext = "jpg" if fmt == "jpeg" else fmt
    target = out / f"marked.{ext}"
    marked.save(target, FORMATS[fmt], **({"quality": quality} if fmt != "png" else {}))
    from PIL import Image  # noqa: PLC0415

    written = Image.open(target)
    written.load()
    found = checks(written, decoder, mode, len(payload))
    report = {"op": "image.watermark", "output": f"out/{target.name}", "payload": payload, "mode": mode,
              "strength": strength, "width": written.width, "height": written.height,
              "region": list(region(written.width, written.height)), "psnr_db": round(psnr(picture, mark_only), 2),
              "read_back": found, "survives": sorted(k for k, v in found.items() if v == payload),
              "weights": [WEIGHTS]}
    (out / "watermark.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    if found["as_written"] != payload:
        raise Failure(f"the mark does not read back from {target.name} (read {found['as_written']!r}): raise strength, "
                      "or give a larger or busier picture")
    return {"payload": payload, "psnr_db": report["psnr_db"], "survives": report["survives"]}


def read_mark(params: Mapping[str, Any], tools: Mapping[str, Any] | None = None, *, models: Any = None) -> dict[str, Any]:
    """``image.watermark_read``: writes ``out/watermark.json`` with the text and the bits read, or found false."""
    _unknown(params, READ_KEYS)
    picture = _open(params)
    _encoder, decoder = models or _sessions()
    text, ok = read(picture, decoder, "text")
    bits, _ok = read(picture, decoder, "binary")
    report = {"op": "image.watermark_read", "found": ok, "payload": text if ok else None,
              "payload_bits": bits if ok else None, "width": picture.width, "height": picture.height,
              "weights": [WEIGHTS]}
    out = Path("out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "watermark.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"found": ok, "payload": report["payload"]}
