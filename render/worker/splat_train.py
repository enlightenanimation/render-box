"""``splat.train``: a scene's Gaussian splats trained from its pictures and their solved cameras, with Brush.

``splat_train.py train <spec>`` runs in the ML set's interpreter (NumPy, OpenCV, Pillow) on the GPU image, started by
``ops_tools.splat_train_command`` with ``cwd`` the call's scratch folder (inputs at their names, ``out/`` made); ``spec``
is ``{params, inputs, room, tools}`` with ``tools`` naming ``brush`` (Brush's release binary) and ``ffmpeg``.

Brush (Apache-2.0, https://github.com/ArthurBrussee/brush, pinned release in ``images/render_gpu.sh``) trains on the
GPU through wgpu on Vulkan; it takes no learned weights. This file:

1. reads ``cameras`` (``render.camera_solve.v1``, ``video.camera_solve``'s ``out/cameras.json``) and pairs each solved
   frame with its picture: ``frames`` are the pictures the solve was given, in the same order (a row's
   ``source_frame`` indexes them), or ``video`` is the clip it was given (a row's ``source_frame`` is the clip's frame
   number, decoded by FFmpeg); frames the solve did not place are left out;
2. undistorts each picture by the solve's radial ``k1`` (OpenCV's model on focal-normalised coordinates, the solve's
   own) when it is not negligible, scales it to ``max_side`` on its long side and writes the dataset as a Nerfstudio
   ``transforms.json`` (Blender's camera matrices, as the solve writes them) with ``points`` (the solve's
   ``points.ply``) as Brush's start when named, else Brush's random start inside the cameras' bounds;
3. holds out every ``holdout_every``-th placed frame (``transforms_val.json``): Brush never trains on them;
4. runs Brush for ``steps`` steps and exports the splats at the end, with its renders of the held-out views;
5. measures those renders against the held-out pictures itself (PSNR on 8-bit RGB, and SSIM with an 11-pixel Gaussian
   window of sigma 1.5 per channel, the 3D Gaussian splatting papers' figures) and judges them.

Writes ``out/splats.ply`` (the 3D Gaussian splatting PLY layout, binary little-endian: position, log scales, rotation,
logit opacity, ``f_dc`` and ``f_rest`` spherical harmonics up to ``sh_degree``; ``blender.render`` takes it in its
``splats``), ``out/preview.png`` (up to four held-out views, the picture above Brush's render of it) and
``out/metrics.json`` (``studio.report.v1``: blockers on the held-out PSNR (``min_psnr``) and SSIM (``min_ssim``), and
each view's figures). A run whose held-out views miss a blocker writes all three, then fails
``SPLAT_TRAIN_UNRELIABLE`` naming it: a scene the splats do not reproduce from where it was not trained is refused,
never returned as a scene.

A verb that cannot finish prints ``TOOL_FAILED <reason>`` on stderr and exits 1; a refusal by name goes through
``op/notes.json`` (``RENDER_OP_RUN``).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

SCHEMA = "render.camera_solve.v1"
UNRELIABLE = "SPLAT_TRAIN_UNRELIABLE"
TOOL = "brush-0.3.0"
#: Defaults and limits, from the 10 Dec 2026 L4 bench (render-engine.md, "Splat training").
DEFAULTS = {"steps": 7000, "max_side": 1280, "holdout_every": 8, "sh_degree": 3, "max_splats": 3_000_000,
            "seed": 42, "min_psnr": 22.0, "min_ssim": 0.70}
STEPS_MIN, STEPS_MAX = 100, 30_000
FRAMES_MIN, FRAMES_MAX = 8, 600
PARAMS = frozenset({"frames", "video", "cameras", "points", *DEFAULTS})
PICTURES = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".webp")
VIDEOS = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi", ".mxf")
#: Below this |k1| a picture is used as it is: at the edge of a 16:9 frame it moves a pixel by less than 0.05 px.
K1_NEGLIGIBLE = 1e-5
#: Held-out views on the preview sheet, and each one's width there.
PREVIEW_VIEWS, PREVIEW_WIDTH = 4, 480
OUT = Path("out")
NOTES: dict[str, Any] = {}


class TrainFailure(Exception):
    """The call cannot finish: ``OP_FAILED`` with the reason, or, with a ``code``, a refusal by that name."""

    def __init__(self, reason: str, code: str | None = None) -> None:
        super().__init__(reason)
        self.code = code


def fail(reason: str, code: str | None = None) -> None:
    raise TrainFailure(reason, code)


# -- the call's params ----------------------------------------------------------------------------------------------

def settle(raw: Mapping[str, Any], inputs: Sequence[str]) -> dict[str, Any]:
    """The call's params with defaults, checked (the builder checked names and ranges; this is the runner's own)."""
    if unknown := sorted(set(raw) - PARAMS):
        fail(f"splat.train takes no params {', '.join(unknown)}")
    p = {**DEFAULTS, **raw}
    if ("frames" in p) == ("video" in p):
        fail("name one of params.frames (the pictures the camera solve read, in its order) or params.video (its clip)")
    if not isinstance(p.get("cameras"), str) or p["cameras"] not in inputs:
        fail("params.cameras names video.camera_solve's out/cameras.json among the call's inputs")
    if not STEPS_MIN <= int(p["steps"]) <= STEPS_MAX:
        fail(f"params.steps is {STEPS_MIN} to {STEPS_MAX}")
    return p


def read_cameras(path: Path) -> dict[str, Any]:
    """``cameras.json`` as the solve wrote it, its placed frames and the lens checked."""
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        fail(f"{path.name} is not JSON: {error}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        fail(f"{path.name} is not a camera solve's cameras.json ({SCHEMA})")
    lens = doc.get("lens") or {}
    if not all(isinstance(lens.get(k), (int, float)) for k in ("width", "height", "fx", "fy", "cx", "cy")):
        fail(f"{path.name} has no solved lens: its solve placed no frame")
    frames = [f for f in doc.get("frames") or [] if isinstance(f, dict) and f.get("solved")]
    for f in frames:
        m = f.get("matrix_world")
        if not (isinstance(f.get("source_frame"), int) and isinstance(m, list) and len(m) == 4
                and all(isinstance(r, list) and len(r) == 4 for r in m)):
            fail(f"{path.name}'s frame {f.get('index')} has no source_frame or 4x4 matrix_world")
    if len(frames) < FRAMES_MIN:
        fail(f"{path.name} places {len(frames)} frames: splat training needs at least {FRAMES_MIN}")
    return {"lens": lens, "frames": frames}


def holdout(count: int, every: int) -> list[int]:
    """The placed frames held out from training: every ``every``-th, starting half a period in (so neither end of a
    moving camera's path is held out), and always at least one."""
    chosen = list(range(every // 2, count, every))
    return chosen or [count // 2]


# -- the pictures ---------------------------------------------------------------------------------------------------

def decode_video(ffmpeg: str, video: str, wanted: Sequence[int], folder: Path,
                 run: Callable[[list[str]], Any]) -> dict[int, Path]:
    """The clip's frames numbered ``wanted`` (from 0, as the solve counts them), as PNGs in order."""
    folder.mkdir(parents=True, exist_ok=True)
    picks = sorted(set(wanted))
    expr = "+".join(f"eq(n\\,{n})" for n in picks)
    run([ffmpeg, "-v", "error", "-nostdin", "-i", video, "-vf", f"select='{expr}'", "-fps_mode", "passthrough",
         "-frames:v", str(len(picks)), "-start_number", "0", "-y", str(folder / "%05d.png")])
    made = sorted(folder.glob("*.png"))
    if len(made) != len(picks):
        fail(f"{video} gave {len(made)} of the {len(picks)} frames the cameras name: is it the clip the solve read?")
    return dict(zip(picks, made))


def intrinsics(lens: Mapping[str, float], width: int, height: int) -> tuple[float, float, float, float]:
    """The solve's lens (at plate size) at a picture's size, which must keep the plate's shape."""
    pw, ph = float(lens["width"]), float(lens["height"])
    if abs(width / height - pw / ph) > 0.01 * pw / ph:
        fail(f"a picture is {width}x{height}, not the shape of the solved plate ({int(pw)}x{int(ph)})")
    sx, sy = width / pw, height / ph
    return lens["fx"] * sx, lens["fy"] * sy, lens["cx"] * sx, lens["cy"] * sy


def prepare(picture: Path, lens: Mapping[str, float], max_side: int, dest: Path) -> dict[str, Any]:
    """One picture undistorted by k1 and scaled to ``max_side`` on its long side, written as PNG; its intrinsics."""
    import cv2  # noqa: PLC0415 - the ML set's OpenCV; the contract tests drive the rest without it
    import numpy as np  # noqa: PLC0415
    image = cv2.imread(str(picture), cv2.IMREAD_COLOR | cv2.IMREAD_ANYDEPTH)
    if image is None:
        fail(f"{picture.name} is not a picture OpenCV reads")
    if image.dtype != np.uint8:
        image = np.clip(image.astype(np.float64) / (65535.0 if image.dtype == np.uint16 else 1.0) * 255.0 + 0.5,
                        0, 255).astype(np.uint8)
    h, w = image.shape[:2]
    fx, fy, cx, cy = intrinsics(lens, w, h)
    k1 = float(lens.get("k1") or 0.0)
    if abs(k1) > K1_NEGLIGIBLE:
        K = np.array([[fx, 0, cx], [0, fy, cy], [0, 0, 1]], dtype=np.float64)
        image = cv2.undistort(image, K, np.array([k1, 0.0, 0.0, 0.0]), None, K)
    scale = min(1.0, max_side / max(w, h))
    if scale < 1.0:
        size = (max(1, round(w * scale)), max(1, round(h * scale)))
        image = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
        sx, sy = size[0] / w, size[1] / h
        fx, fy, cx, cy, w, h = fx * sx, fy * sy, cx * sx, cy * sy, size[0], size[1]
    # Uncompressed: Brush 0.3.0 fails a dataset with "early eof" when a picture file is tiny (a flat 192x128 drawing
    # compressed to 3.6 KB did, 12-10 on an L4; the same pictures stored uncompressed trained), and storing costs
    # less time than deflating.
    if not cv2.imwrite(str(dest), image, [cv2.IMWRITE_PNG_COMPRESSION, 0]):
        fail(f"could not write {dest.name}")
    return {"w": w, "h": h, "fl_x": fx, "fl_y": fy, "cx": cx, "cy": cy}


def transforms(rows: Sequence[Mapping[str, Any]], init: str | None) -> dict[str, Any]:
    """A Nerfstudio ``transforms.json``: Blender's camera-to-world (the solve's ``matrix_world``) per frame, each
    frame with its own intrinsics (Brush reads distortion from none of them: the pictures are undistorted)."""
    doc: dict[str, Any] = {"camera_model": "PINHOLE", "frames": [
        {"file_path": r["file"], "transform_matrix": r["matrix_world"],
         **{k: r["intrinsics"][k] for k in ("w", "h", "fl_x", "fl_y", "cx", "cy")}} for r in rows]}
    if init:
        doc["ply_file_path"] = init
    return doc


# -- Brush ----------------------------------------------------------------------------------------------------------

EVAL_LINE = re.compile(r"Eval iter (\d+): PSNR ([0-9.]+), ssim ([0-9.]+)")
REFINE_LINE = re.compile(r"Refine iter (\d+), (\d+) splats")
ADAPTER_LINE = re.compile(r'Using adapter AdapterInfo \{ name: "([^"]*)".*?device_type: (\w+).*?backend: (\w+)')


def brush_argv(brush: str, dataset: Path, export: Path, p: Mapping[str, Any]) -> list[str]:
    """Brush's command line: train on ``dataset`` for ``steps``, evaluate and export once at the end."""
    steps = int(p["steps"])
    return [brush, str(dataset), "--total-steps", str(steps), "--eval-every", str(steps), "--eval-save-to-disk",
            "--export-every", str(steps), "--export-path", str(export), "--export-name", "splats.ply",
            "--max-resolution", str(int(p["max_side"])), "--sh-degree", str(int(p["sh_degree"])),
            "--max-splats", str(int(p["max_splats"])), "--seed", str(int(p["seed"]))]


def read_log(text: str) -> dict[str, Any]:
    """What Brush said: its own held-out figures at the last evaluation, its splat count at the last refine, and the
    GPU it trained on (wgpu's adapter: a ``Cpu`` type would be a software Vulkan, never the image's)."""
    evals = EVAL_LINE.findall(text)
    refines = REFINE_LINE.findall(text)
    said: dict[str, Any] = {}
    if evals:
        said["brush_psnr"], said["brush_ssim"] = round(float(evals[-1][1]), 4), round(float(evals[-1][2]), 4)
    if refines:
        said["splats_at_last_refine"] = int(refines[-1][1])
    if adapter := ADAPTER_LINE.search(text):
        said["adapter"] = {"name": adapter.group(1), "type": adapter.group(2), "backend": adapter.group(3)}
    return said


def ply_vertices(path: Path) -> int:
    """The vertex count a binary PLY's header declares."""
    with path.open("rb") as stream:
        head = stream.read(65536)
    match = re.search(rb"element vertex (\d+)", head)
    if not head.startswith(b"ply") or not match:
        fail(f"{path.name} is not a PLY Brush wrote")
    return int(match.group(1))


# -- the measure ----------------------------------------------------------------------------------------------------

def psnr(a: Any, b: Any) -> float:
    """PSNR (dB) of two 8-bit RGB arrays; 100 for identical ones."""
    import numpy as np  # noqa: PLC0415
    mse = float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2)) / 255.0 ** 2
    return 100.0 if mse <= 1e-10 else 10.0 * math.log10(1.0 / mse)


def ssim(a: Any, b: Any) -> float:
    """SSIM of two 8-bit RGB arrays: Wang et al.'s, an 11-pixel Gaussian window of sigma 1.5, per channel, averaged."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    values = []
    for ch in range(3):
        x, y = a[..., ch].astype(np.float64), b[..., ch].astype(np.float64)
        blur = lambda z: cv2.GaussianBlur(z, (11, 11), 1.5, borderType=cv2.BORDER_REFLECT)  # noqa: E731
        mx, my = blur(x), blur(y)
        sxx, syy, sxy = blur(x * x) - mx * mx, blur(y * y) - my * my, blur(x * y) - mx * my
        s = ((2 * mx * my + c1) * (2 * sxy + c2)) / ((mx * mx + my * my + c1) * (sxx + syy + c2))
        values.append(float(s[5:-5, 5:-5].mean()) if min(s.shape) > 10 else float(s.mean()))
    return sum(values) / 3.0


def measure(pairs: Sequence[tuple[str, Path, Path]]) -> list[dict[str, Any]]:
    """Each held-out view: its picture against Brush's render of it."""
    import cv2  # noqa: PLC0415
    rows = []
    for name, truth, render in pairs:
        a, b = cv2.imread(str(truth), cv2.IMREAD_COLOR), cv2.imread(str(render), cv2.IMREAD_COLOR)
        if a is None or b is None:
            fail(f"Brush rendered no held-out view {name}")
        if a.shape != b.shape:
            b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
        rows.append({"view": name, "psnr": round(psnr(a, b), 4), "ssim": round(ssim(a, b), 4)})
    return rows


def preview(pairs: Sequence[tuple[str, Path, Path]], dest: Path) -> None:
    """Up to ``PREVIEW_VIEWS`` held-out views side by side, the picture above Brush's render of it."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    picks = [pairs[round(i * (len(pairs) - 1) / max(1, min(PREVIEW_VIEWS, len(pairs)) - 1))]
             for i in range(min(PREVIEW_VIEWS, len(pairs)))] if len(pairs) > 1 else list(pairs)
    columns = []
    for _, truth, render in picks:
        a, b = cv2.imread(str(truth), cv2.IMREAD_COLOR), cv2.imread(str(render), cv2.IMREAD_COLOR)
        h = max(1, round(a.shape[0] * PREVIEW_WIDTH / a.shape[1]))
        columns.append(np.vstack([cv2.resize(x, (PREVIEW_WIDTH, h), interpolation=cv2.INTER_AREA) for x in (a, b)]))
    cv2.imwrite(str(dest), np.hstack(columns))


# -- the call -------------------------------------------------------------------------------------------------------

def judge(views: Sequence[Mapping[str, Any]], p: Mapping[str, Any], rr: Any) -> list[dict[str, Any]]:
    mean_psnr = sum(v["psnr"] for v in views) / len(views)
    mean_ssim = sum(v["ssim"] for v in views) / len(views)

    def row(id: str, ok: bool, value: float, limit: Mapping[str, Any], reason: str) -> dict[str, Any]:
        return rr.check(id, "blocker", "pass" if ok else "fail", round(value, 4), limit, tool=TOOL,
                        reason=None if ok else reason)
    return [
        row("heldout_psnr_db", mean_psnr >= p["min_psnr"], mean_psnr, {"min": p["min_psnr"]},
            "the splats do not reproduce the views they were not trained on: too few pictures around the scene, "
            "cameras that do not fit, or too few steps"),
        row("heldout_ssim", mean_ssim >= p["min_ssim"], mean_ssim, {"min": p["min_ssim"]},
            "the held-out views' structure is lost (blur or floaters): more pictures, better cameras or more steps"),
    ]


def run(job: Mapping[str, Any]) -> dict[str, Any]:
    """The call: ``{params, inputs, tools, rr, execute, out, work, code_digest}``. Writes ``out/`` and returns the
    report; raises ``TrainFailure`` with ``UNRELIABLE`` after writing when a blocker fails."""
    p = settle(job["params"], job["inputs"])
    rr, out, work = job["rr"], Path(job["out"]), Path(job["work"])
    tools, execute = job["tools"], job["execute"]
    out.mkdir(parents=True, exist_ok=True)
    began = time.monotonic()
    seconds: dict[str, float] = {}
    cams = read_cameras(Path(p["cameras"]))
    placed = cams["frames"]
    if "video" in p:
        pictures = decode_video(tools["ffmpeg"], p["video"], [f["source_frame"] for f in placed], work / "clip", execute)
    else:
        names = list(p["frames"])
        if any(f["source_frame"] >= len(names) for f in placed):
            fail(f"cameras.json names frame {max(f['source_frame'] for f in placed)} but params.frames lists "
                 f"{len(names)}: give the pictures the camera solve read, in its order")
        pictures = {f["source_frame"]: Path(names[f["source_frame"]]) for f in placed}
    data = work / "dataset"
    (data / "train").mkdir(parents=True, exist_ok=True)
    (data / "val").mkdir(parents=True, exist_ok=True)
    held = set(holdout(len(placed), int(p["holdout_every"])))
    rows: list[dict[str, Any]] = []
    for i, frame in enumerate(placed):
        part = "val" if i in held else "train"
        name = f"{part}/{i:04d}.png"
        rows.append({"file": name, "part": part, "matrix_world": frame["matrix_world"],
                     "intrinsics": prepare(pictures[frame["source_frame"]], cams["lens"], int(p["max_side"]),
                                           data / name)})
    init = None
    if "points" in p:
        with open(p["points"], "rb") as stream:
            head = stream.read(512)
        if not head.startswith(b"ply") or b"format binary_little_endian" not in head:
            fail(f"params.points ({p['points']}) is not a binary little-endian PLY: Brush reads no other (an ASCII one "
                 "ends its load with 'early eof'); video.camera_solve's points.ply is one")
        shutil.copyfile(p["points"], data / "points.ply")
        init = "points.ply"
    train = [r for r in rows if r["part"] == "train"]
    val = [r for r in rows if r["part"] == "val"]
    (data / "transforms.json").write_text(json.dumps(transforms(train, init)))
    (data / "transforms_val.json").write_text(json.dumps(transforms(val, None)))
    seconds["prepare"] = round(time.monotonic() - began, 2)

    export = work / "export"
    trained = time.monotonic()
    log = execute(brush_argv(tools["brush"], data, export, p))
    seconds["train"] = round(time.monotonic() - trained, 2)
    said = read_log(log or "")
    splats = export / "splats.ply"
    if not splats.is_file():
        fail("Brush exported no splats: its log says why")
    shutil.copyfile(splats, out / "splats.ply")
    evals = export / f"eval_{int(p['steps'])}"
    pairs = [(Path(r["file"]).name, data / r["file"], evals / f"{Path(r['file']).stem}.png") for r in val]
    views = measure(pairs)
    preview(pairs, out / "preview.png")
    checks = judge(views, p, rr)
    thresholds = {key: p[key] for key in ("min_psnr", "min_ssim")}
    mean = {k: round(sum(v[k] for v in views) / len(views), 4) for k in ("psnr", "ssim")}
    count = ply_vertices(out / "splats.ply")
    seconds["call"] = round(time.monotonic() - began, 2)
    quality = {"heldout_psnr_db": max(0.0, min(1.0, (mean["psnr"] - p["min_psnr"]) / 10.0 + 0.5)),
               "heldout_ssim": max(0.0, min(1.0, (mean["ssim"] - p["min_ssim"]) / max(1e-6, 1 - p["min_ssim"])))}
    doc = rr.metrics_doc("splat.train", inputs=job.get("inputs_sha256") or {}, thresholds=thresholds, checks=checks,
                         code_digest=job.get("code_digest") or "", quality=quality,
                         extra={"facts": {"steps": int(p["steps"]), "frames_placed": len(placed),
                                          "frames_trained": len(train), "frames_held_out": len(val),
                                          "max_side": int(p["max_side"]), "sh_degree": int(p["sh_degree"]),
                                          "start": "points" if init else "random", "splats": count,
                                          "heldout_psnr_db": mean["psnr"], "heldout_ssim": mean["ssim"],
                                          "views": views, "seconds": seconds, **said}})
    (out / "metrics.json").write_text(json.dumps(doc, sort_keys=True, indent=1) + "\n")
    report = {"splats": count, "heldout_psnr_db": mean["psnr"], "heldout_ssim": mean["ssim"], "seconds": seconds,
              "metrics": doc}
    if doc["blockers_failed"]:
        failed = [c for c in checks if c["id"] in doc["blockers_failed"]]
        fail("; ".join(f"{c['id']} {c['value']} (limit {c['limit']}): {c['reason']}" for c in failed), UNRELIABLE)
    return report


# -- the runner -----------------------------------------------------------------------------------------------------

def _run_tool(argv: list[str]) -> str:
    """A tool to its end, its output to this call's log as it comes; what it printed, for ``read_log``."""
    env = {**os.environ, "RUST_LOG": os.environ.get("RUST_LOG", "info,brush_dataset=warn,wgpu_hal=error"), "NO_COLOR": "1"}
    lines: list[str] = []
    with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace",
                          env=env) as proc:
        assert proc.stdout is not None
        for line in proc.stdout:
            sys.stderr.write(line)
            lines.append(line)
        code = proc.wait()
    if code != 0:
        fail(f"{Path(argv[0]).name} exited {code}: {''.join(lines[-5:])[-400:]}")
    return "".join(lines)


def verb_train(spec: Mapping[str, Any]) -> dict[str, Any]:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import run_record as rr  # noqa: PLC0415 - render/run_record.py, beside this folder
    tools = dict(spec.get("tools") or {})
    brush = tools.get("brush")
    if not brush or not Path(brush).is_file():
        fail("this image has no Brush (/opt/tools/brush): it arrives with the GPU image bake that carries splat.train",
             "NOT_IN_IMAGE")
    params = dict(spec.get("params") or {})
    inputs = [str(n) for n in spec.get("inputs") or []]
    named = [v for k in ("cameras", "points", "video") if isinstance(v := params.get(k), str)] + list(params.get("frames") or [])
    return run({"params": params, "inputs": inputs, "tools": tools, "rr": rr, "execute": _run_tool, "out": str(OUT),
                "work": ".splat_train",
                "inputs_sha256": {n: hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in named if Path(n).is_file()},
                "code_digest": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})


def write_notes() -> None:
    folder = os.environ.get("RENDER_OP_RUN")
    if NOTES and folder and Path(folder).is_dir():
        (Path(folder) / "notes.json").write_text(json.dumps(NOTES, sort_keys=True))


def main(argv: Sequence[str]) -> int:
    if len(argv) != 2 or argv[0] != "train":
        print("usage: splat_train.py train <spec json>", file=sys.stderr)
        return 2
    try:
        report = verb_train(json.loads(argv[1]))
        NOTES.update(splats=report["splats"], heldout_psnr_db=report["heldout_psnr_db"],
                     heldout_ssim=report["heldout_ssim"], train_s=report["seconds"].get("train"),
                     verdict=report["metrics"]["verdict"])
    except TrainFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        if failure.code:
            NOTES.update(refused=failure.code, message=str(failure)[:300])
        return 1
    finally:
        write_notes()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
