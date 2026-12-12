"""Prepare a portrait matte and a straight-alpha PNG per approved frame. See portrait_matte.md."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
from itertools import islice
import json
import os
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
import time

REVISION = "fa2fa546052fba4c08921230a26cc69a333fca12"
MODEL_SHA256 = "07c308cf0fc7e6e8b2065a12ed7fc07e1de8febb7dc7839d7b7f15dd66584df9"
MODEL_BYTES = 25_888_640
ROLES = ("performer", "source_rights", "others", "non_deceptive")
MAX_FRAMES, MAX_FILE_BYTES, MAX_TOTAL_BYTES = 120, 32_000_000, 512_000_000
MAX_PIXELS, MAX_TOTAL_PIXELS = 12_000_000, 250_000_000


def scope(measure: bool) -> dict:
    return {"workflow": "portrait_matte", "revision": REVISION, "model_sha256": MODEL_SHA256, "measure": measure}


def inputs(source: Path) -> dict[str, Path]:
    """Bind consent to ordered bytes. Keep filenames out of the rights record and the report."""
    if source.is_symlink():
        raise ValueError("Use local files, without symlinks.")
    if source.is_dir():
        with os.scandir(source) as entries:
            paths = sorted(Path(entry.path) for entry in islice(entries, MAX_FRAMES + 1))
    else:
        paths = [source]
    if not 1 <= len(paths) <= MAX_FRAMES:
        raise ValueError("Use one still or a folder of 1 to 120 frames.")
    total = 0
    for path in paths:
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            raise ValueError("Use only individual JPEG or PNG frames in a flat folder.")
        size = path.stat().st_size
        total += size
        if not 0 < size <= MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
            raise ValueError("Use nonempty frames up to 32 MB each and 512 MB combined.")
    return {f"frame_{i:06d}": path for i, path in enumerate(paths, 1)}


def load_local(model: Path):
    """Pass verified bytes to ONNX Runtime so a path change cannot swap the graph after verification."""
    if model.is_symlink() or not model.is_file() or model.stat().st_size != MODEL_BYTES:
        raise ValueError("Supply the local Xenova/modnet FP32 model.onnx.")
    with model.open("rb") as stream:
        graph = stream.read(MODEL_BYTES + 1)
    if len(graph) != MODEL_BYTES or hashlib.sha256(graph).hexdigest() != MODEL_SHA256:
        raise ValueError("Wrong SHA-256 for the MODNet graph.")
    import onnxruntime as ort

    ort.disable_telemetry_events()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = min(4, os.cpu_count() or 1)
    opts.inter_op_num_threads = 1
    session = ort.InferenceSession(graph, sess_options=opts, providers=["CPUExecutionProvider"])
    return session, {"onnxruntime": ort.__version__, "threads": opts.intra_op_num_threads}


def read_frame(path: Path, approved: str):
    from PIL import Image, ImageOps

    with path.open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES or hashlib.sha256(data).hexdigest() != approved:
        raise ValueError("A frame changed after approval.")
    with Image.open(BytesIO(data), formats=("JPEG", "PNG")) as image:
        w, h = image.size
        if (image.width * image.height > MAX_PIXELS or max(w, h) > 3 * min(w, h)
                or getattr(image, "n_frames", 1) != 1):
            raise ValueError("Use single frames up to 12 MP with a longest-to-shortest side ratio of at most 3.")
        frame = ImageOps.exif_transpose(image).convert("RGBA")
        frame.info.clear()
        return frame


def segment(session, frame):
    """Xenova's RGB float32 NCHW input. The output is already a soft alpha, without a second sigmoid."""
    import numpy as np
    from PIL import Image, ImageChops

    w, h = frame.size
    # The shortest edge is 512. Round the other edge down to a multiple of 32 without padding.
    width, height = (side * 512 // min(w, h) // 32 * 32 for side in (w, h))
    resized = frame.convert("RGB").resize((width, height), Image.Resampling.BILINEAR)
    rgb = np.asarray(resized, dtype=np.float32) / np.float32(127.5) - np.float32(1)
    tensor = np.ascontiguousarray(rgb.transpose(2, 0, 1)[None])
    alpha, = session.run(["output"], {"input": tensor})
    if (alpha.dtype != np.float32 or alpha.shape != (1, 1, height, width) or not np.isfinite(alpha).all()
            or alpha.min() < -0.001 or alpha.max() > 1.001):
        raise ValueError("Unexpected MODNet output. Check the model, runtime and frame.")
    soft = Image.fromarray(np.rint(alpha[0, 0].clip(0, 1) * 255).astype(np.uint8))
    matte = ImageChops.multiply(soft.resize(frame.size, Image.Resampling.BILINEAR), frame.getchannel("A"))
    frame.putalpha(matte)
    # Avoid carrying the original background in RGB where the final alpha is exactly zero.
    frame.paste((0, 0, 0, 0), mask=matte.point([255] + [0] * 255))
    return matte, frame


def run_once(session, files: dict, hashes: dict, folder: Path) -> dict:
    size, flat = None, []
    for index, (role, path) in enumerate(files.items(), 1):
        frame = read_frame(path, hashes[role])
        if len(files) * frame.width * frame.height > MAX_TOTAL_PIXELS or (size and frame.size != size):
            raise ValueError("Use frames of matching dimensions, up to 250 MP combined.")
        size = frame.size
        matte, rgba = segment(session, frame)
        lo, hi = matte.getextrema()
        if lo == hi:
            flat.append(index)
        matte.save(folder / "matte" / f"{index:06d}.png")
        rgba.save(folder / "rgba" / f"{index:06d}.png")
    return {"frames": len(files), "size": size, "constant_alpha_frames": flat}


def process(source: Path, hashes: dict[str, str], model: Path, out: Path, measure: bool = False) -> dict:
    """Run only after the caller checks local consent. Recheck every frame against its approved hash on each pass."""
    files = inputs(source)
    if set(files) != set(hashes):
        raise ValueError("The frame list does not match the approval.")
    if os.path.lexists(out) or (source.is_dir() and out.resolve().is_relative_to(source.resolve())):
        raise ValueError("Use a fresh output folder outside the input sequence.")
    start = time.perf_counter()
    session, context = load_local(model)
    setup = time.perf_counter() - start
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp)
        (folder / "matte").mkdir()
        (folder / "rgba").mkdir()
        times = []
        for _ in range(4 if measure else 1):
            start = time.perf_counter()
            result = run_once(session, files, hashes, folder)
            times.append(time.perf_counter() - start)
        warm = times[1:]
        seconds = median(warm) if warm else None
        review = {**result, **context, "device": "cpu", "model_revision": REVISION,
                  "model_sha256": MODEL_SHA256, "weights": {"model.onnx": MODEL_BYTES},
                  "within_2gb": MODEL_BYTES <= 2_000_000_000, "setup_s": setup,
                  "first_pass_s": times[0], "warm_seconds": warm, "median_warm_s": seconds,
                  "within_300s": seconds <= 300 if warm else None, "review_required": True}
        (folder / "review.json").write_text(json.dumps(review, allow_nan=False, indent=2) + "\n", encoding="utf-8")
        if os.path.lexists(out):
            raise FileExistsError("Output appeared during processing.")
        folder.rename(out)
    return review


def main(argv=None):
    from identity_common import check_consent, consent_template

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    p.add_argument("--input", type=Path, required=True, help="one JPEG or PNG, or a folder of ordered frames")
    p.add_argument("--consent", type=Path)
    p.add_argument("--model", type=Path)
    p.add_argument("--out", type=Path, default=Path("out/matte-review"))
    p.add_argument("--execute", action="store_true")
    p.add_argument("--measure", action="store_true", help="one cold pass and three warm passes on the whole input")
    a = p.parse_args(argv)
    files = inputs(a.input)
    if not a.execute:
        print(json.dumps(consent_template(files, ROLES, a.project, scope=scope(a.measure)), indent=2))
        return 0
    if not a.model:
        raise ValueError("Supply an offline model with --model.")
    approved = check_consent(a.consent, files, ROLES, a.project, scope=scope(a.measure))
    review = process(a.input, approved, a.model, a.out, a.measure)
    print("Review every matte against light and dark backgrounds. Check review.json for flat frames and timings.")
    return 2 if review["within_300s"] is False else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, FileExistsError) as exc:
        print(f"Matte stopped. {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Matte stopped ({type(exc).__name__}). Check local dependencies, weights and frames.", file=sys.stderr)
        sys.exit(1)
