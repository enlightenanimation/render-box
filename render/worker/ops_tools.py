"""The command builders of the CPU tool ops on ``render-cpu-film``: code to video and image, vector, image and ML.

``ops.py`` imports this module lazily, only when such a call's command is built. Each builder takes the worker's call
and returns the argv the worker runs with ``cwd`` = ``/work/scratch``, where the call's inputs sit at their names, and
refuses what it will not run with ``protocol.RenderRefusal`` (``OP_NOT_ALLOWED``) naming the parameter. No builder runs
a shell.

Two shapes:

- a single program with arguments made from the op table's enums, numbers and input names: ``mermaid.render``
  (mermaid-cli in the image's Chrome), ``graphviz.render`` (``dot``), ``d2.render`` (``d2``), ``typst.compile`` (``typst``), ``svg.render``
  (``resvg``, or librsvg's ``rsvg-convert`` for PDF);
- ``tool_run.py <verb> <spec>`` in the interpreter whose packages the verb needs, where the spec is one JSON argument
  ``{params, inputs, room}`` (``room`` is the output slots less the log's). ``tool_run.py`` is the file beside this
  one in the ``render`` package (``/opt/render/render/worker/`` in the image), runs with ``-I`` (no current folder,
  user site or ``PYTHONPATH`` on its path) and writes its outputs under ``out/``.

Each program's path is the record's (``call_inputs.tool``: ``protocol.IMAGE_TOOLS`` in the image, ``render setup``'s
record on a native host), by these names:

- ``python``: CPython 3.12, standard library only (HyperFrames ops, libvips, frames);
- ``python.gfx``: numpy, Pillow, matplotlib, vtracer (also ``sandbox.run``'s Python);
- ``python.manim``: Manim Community, with TeX Live on PATH;
- ``python.ml``: PyTorch (CPU), transformers, rembg and ONNX Runtime, with the weights under ``models`` and no
  network (also ``audio.voice_convert``'s, with OpenVoice V2's converter weights at ``openvoice``);
- ``python.vision``: numpy, Pillow and MediaPipe, with the Face Landmarker model at ``face-landmarker``
  (``video.face_replace``);
- ``deep-filter``: DeepFilterNet's command line tool, the model inside it (``audio.clean``'s default method, which runs
  in ``python.gfx`` for its numpy);
- ``python.mlg``: PyTorch with CUDA and the ML set's packages (``ml_media.py``: ``audio.speak``, ``video.lip_sync``,
  ``video.grade_match``, ``video.relight``, ``video.interpolate``, ``video.upscale`` with ``seedvr2``'s code,
  ``image.geometry`` with ``da3``'s code (Depth Anything 3 and Video Depth Anything), ``image.lift_to_splat``, ``video.portrait_animate`` with
  ``liveportrait``'s, and ``video.mocap`` with ``mocap``'s code and ``blender``);
- ``python.cad``: build123d on OCCT and F3D (``worker/cad_build.py``: ``cad.build`` and ``model.preview``), started
  by ``tool_run.py`` in ``python``, which judges the part with ``worker/cad_check.py``;
- ``python.gfx`` again for ``mesh.collision`` (``worker/mesh_collision.py``: trimesh, manifold3d, CoACD, rtree and
  MuJoCo C), started by ``tool_run.py`` in ``python``, which judges it with ``worker/collision_check.py``;
- ``python.gfx`` again for ``measure.mesh_match`` (``worker/mesh_match.py``: trimesh, SciPy and Pillow), started by
  ``tool_run.py`` in ``python``, which judges it with ``worker/mesh_match_check.py``;
- ``mpfb``: MPFB2's Blender extension (``mpfb/``) and the MakeHuman CC0 assets with the faceunits01 targets
  (``assets/``), which ``human.build`` runs in ``blender``;
- ``blender`` from ``python.gfx`` for ``previs.render`` and ``matte.render`` (``previs_build.py`` builds and renders,
  ``previs.py`` checks with Pillow), and ``python.gfx`` alone for ``board.from_previs``;
- ``python.gpusim``: the GPU image's simulation set (Warp, MuJoCo Warp, Newton, MJX) for ``physics.batch`` and
  ``particles.batch``, run by ``physics.py`` and ``particles.py``; ``physics.run`` and ``physics.measure`` run
  ``physics.py`` in ``python.gfx`` with MuJoCo C;
- ``python.openmm`` and ``python.mace``: ``chem.batch``'s two GPU interpreters, run by ``chem.py``;
- ``brush``: Brush's release binary on the GPU image (``splat.train``, run by ``splat_train.py`` in ``python.mlg``);
- ``python.chem``: RDKit, ASE, tblite, PySCF, Cantera, pymatgen, PoseBusters, spyrmsd and MDAnalysis
  (``worker/chem_run.py``: ``chem.run`` and ``chem.measure``), started by ``tool_run.py`` in ``python``;
- ``style-dictionary`` (its CLI, run by ``node`` for ``tokens.build``; ``worker/tokens_check.py`` judges);
- ``mmdc`` and ``mmdc.config``, ``dot``, ``d2``, ``typst`` and ``fonts``, ``resvg``, ``rsvg-convert``, ``node``, ``bash``.
"""
from __future__ import annotations

import json
import math
import os
import re
from typing import Any, Mapping

from ..protocol import ML_SET_ABSENT, PIXEL_FRAMES_MAX, SHEET_PICTURES_MAX, SHEET_SIDE_MAX, carried, default_video_codec
from ..protocol import missing_encoder_message
from .call_inputs import input_names, one_input, output_room, refuse, refuse_overwrite, tool

#: ``glsl.render``'s picture inputs and buffer passes (``tool_run.GLSL_CHANNELS``, ``GLSL_BUFFERS``).
GLSL_CHANNELS = ("channel0", "channel1", "channel2", "channel3")
GLSL_BUFFERS = ("buffer_a", "buffer_b", "buffer_c", "buffer_d")
#: The in-image runner: the file beside this one, wherever the package is.
TOOL_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tool_run.py")
#: The most label phrases one detection or segmentation call takes, and the longest phrase.
MAX_LABELS = 32
MAX_LABEL_CHARS = 200


def _spec(call: Any, **extra: Any) -> str:
    return json.dumps({"params": dict(call.params), "inputs": sorted(input_names(call)), "room": output_room(call),
                       **extra}, sort_keys=True)


def _run(python: str, verb: str, call: Any, **extra: Any) -> list[str]:
    """``tool_run.py <verb>`` in the interpreter the record names ``python`` (``python``, ``python.gfx``...)."""
    return [tool(call, python), "-I", TOOL_RUN, verb, _spec(call, **extra)]


def _suffix(call: Any, key: str, suffixes: tuple[str, ...]) -> str:
    value = one_input(call, key)
    if not value.lower().endswith(suffixes):
        raise refuse(f"params.{key} is a {' or '.join(suffixes)} file")
    return value


# -- HyperFrames: web.capture (and its join), web.snapshot, glsl.render, lottie.render ----------------------

def web_capture_command(call: Any) -> list[str]:
    """The call's HyperFrames page to ``out/capture.mp4``, with the image's vendor libraries beside it; a part of a
    split capture (``part`` of ``parts`` in its params, set by the engine) renders only its frame range."""
    if "index.html" not in input_names(call):
        raise refuse("web.capture renders the call's index.html: name it as an input")
    return _run("python", "capture", call)


def web_capture_gpu_command(call: Any) -> list[str]:
    """The call's HyperFrames page to ``out/capture.mp4`` with the browser on the machine's GPU, proved first."""
    if "index.html" not in input_names(call):
        raise refuse("web.capture.gpu renders the call's index.html: name it as an input")
    return _run("python", "capture_gpu", call)


def web_capture_join_command(call: Any) -> list[str]:
    """A split capture's parts (``parts/000.mp4`` on) joined into ``out/capture.mp4`` beside the page they came from."""
    names = input_names(call)
    if "index.html" not in names or not any(n.startswith("parts/") for n in names) or "parts" not in call.params:
        raise refuse("web.capture.join joins the parts of a split web.capture: the page, its parts and params.parts")
    return _run("python", "capture_join", call)


def web_snapshot_command(call: Any) -> list[str]:
    if "index.html" not in input_names(call):
        raise refuse("web.snapshot renders the call's index.html: name it as an input")
    return _run("python", "snapshot", call)


def glsl_command(call: Any) -> list[str]:
    _suffix(call, "shader", (".frag", ".glsl", ".fs"))
    for key in GLSL_CHANNELS:
        if key in call.params:
            _suffix(call, key, (".png",))
    for key in GLSL_BUFFERS:
        if key in call.params:
            _suffix(call, key, (".frag", ".glsl", ".fs"))
    if "noise" in call.params:
        from . import glsl_noise  # noqa: PLC0415
        try:
            glsl_noise.assemble(call.params["noise"])           # an unknown or clashing list costs no machine
        except glsl_noise.NoiseRefusal as refusal:
            raise refuse(str(refusal)) from None
    return _run("python", "glsl", call)


def lottie_command(call: Any) -> list[str]:
    _suffix(call, "animation", (".json",))
    return _run("python", "lottie", call)


# -- programs and documents ---------------------------------------------------------------------------------

def manim_command(call: Any) -> list[str]:
    _suffix(call, "script", (".py",))
    # the format a call that names none writes is its image's (tool_run.manim_format): mp4 with libx264, else webm
    default = "mp4" if "libx264" in carried(call).get("encoders", ()) else "webm"
    if call.params.get("transparent") and call.params.get("format", default) == "mp4":
        raise refuse("an mp4 has no alpha: a transparent manim render is mov, webm, gif or png")
    if call.params.get("trace"):
        refuse_overwrite(call, "out/trace.json")
    return _run("python.manim", "manim", call)


def mermaid_command(call: Any) -> list[str]:
    p = call.params
    diagram = _suffix(call, "diagram", (".mmd", ".mermaid", ".txt"))
    refuse_overwrite(call, f"out/diagram.{p.get('format', 'svg')}")
    argv = [tool(call, "mmdc"), "-q", "-p", tool(call, "mmdc.config"), "-i", diagram, "-o", f"out/diagram.{p.get('format', 'svg')}",
            "-t", p.get("theme", "default"), "-b", p.get("background", "white")]
    if p.get("width") is not None:
        argv += ["-w", str(p["width"])]
    if p.get("scale") is not None:
        argv += ["-s", str(p["scale"])]
    return argv


def graphviz_command(call: Any) -> list[str]:
    p = call.params
    graph = _suffix(call, "graph", (".dot", ".gv"))
    fmt = p.get("format", "svg")
    if p.get("dpi") is not None and fmt == "svg":
        raise refuse("params.dpi applies to png and pdf, not svg")
    refuse_overwrite(call, f"out/graph.{fmt}")
    return [tool(call, "dot"), f"-K{p.get('layout', 'dot')}", f"-T{fmt}", *([f"-Gdpi={p['dpi']}"] if p.get("dpi") is not None else []),
            graph, "-o", f"out/graph.{fmt}"]



def d2_command(call: Any) -> list[str]:
    p = call.params
    diagram = _suffix(call, "diagram", (".d2",))
    refuse_overwrite(call, "out/diagram.svg")
    return [tool(call, "d2"), f"--layout={p.get('layout', 'dagre')}", f"--theme={p.get('theme', 0)}",
            f"--pad={p.get('pad', 100)}", *(["--sketch"] if p.get("sketch") else []), "--omit-version",
            diagram, "out/diagram.svg"]



#: ``tokens.build``'s platforms (``worker/tokens_check.PLATFORMS``).
TOKEN_PLATFORMS = ("css", "scss", "js", "ios-swift", "android", "compose")


def tokens_build_command(call: Any) -> list[str]:
    platforms = list(call.params.get("platforms") or ["css", "js", "ios-swift", "android"])
    unknown = [p for p in platforms if p not in TOKEN_PLATFORMS]
    if unknown or len(set(platforms)) != len(platforms):
        raise refuse(f"params.platforms names each of {', '.join(TOKEN_PLATFORMS)} at most once")
    _suffix(call, "tokens", (".json",))
    tool(call, "node")
    tool(call, "style-dictionary")
    return _run("python", "tokens_build", call)


def typst_command(call: Any) -> list[str]:
    p = call.params
    document = _suffix(call, "document", (".typ",))
    fmt = p.get("format", "pdf")
    if p.get("ppi") is not None and fmt != "png":
        raise refuse("params.ppi applies to png only")
    output = "out/document.pdf" if fmt == "pdf" else f"out/page-{{0p}}.{fmt}"
    refuse_overwrite(call, output)
    return [tool(call, "typst"), "compile", "--root", ".", "--font-path", tool(call, "fonts"), *(["--ppi", str(p["ppi"])] if p.get("ppi") else []),
            document, output]


def web_pdf_command(call: Any) -> list[str]:
    _suffix(call, "page", (".html", ".htm"))
    return _run("python", "pdf", call)


# -- sandbox.run: the caller's own script on the image's toolchain ------------------------------------------------

#: The interpreter of each ``runtime``, by its record name: the graphics venv (numpy, Pillow, matplotlib, vtracer) for
#: Python, the image's Node 22 (HyperFrames' own), and bash with every tool on the image's PATH.
SANDBOX_RUNTIMES = {"python": "python.gfx", "node": "node", "bash": "bash"}
#: The suffix each runtime's entry carries.
SANDBOX_SUFFIX = {"python": (".py",), "node": (".js", ".mjs", ".cjs"), "bash": (".sh",)}
MAX_ARG_CHARS = 4096


def sandbox_command(call: Any) -> list[str]:
    """``<interpreter> <entry> <argv...>`` in ``/work/scratch``. Nothing reaches a shell but the caller's own bash
    entry. It runs as every op does where it runs: on a hosted worker as the op's uid in its own PID namespace with no
    egress; on a local engine under the engine's start probe (``render_worker.probe_isolation``), which may be a plain
    child of a shared op user, or of the engine's own user, with the host's network."""
    p = call.params
    runtime = p.get("runtime")
    if runtime not in SANDBOX_RUNTIMES:
        raise refuse(f"params.runtime is one of {', '.join(SANDBOX_RUNTIMES)}")
    entry = _suffix(call, "entry", SANDBOX_SUFFIX[runtime])
    argv = p.get("argv") or []
    if not isinstance(argv, list) or not all(isinstance(a, str) and len(a) <= MAX_ARG_CHARS for a in argv):
        raise refuse(f"params.argv is a list of strings, each at most {MAX_ARG_CHARS} characters")
    return [tool(call, SANDBOX_RUNTIMES[runtime]), entry, *argv]


# -- image and vector ---------------------------------------------------------------------------------------

#: The formats whose encoder takes a quality.
LOSSY = ("jpeg", "webp", "avif")


def image_convert_command(call: Any) -> list[str]:
    p = call.params
    one_input(call, "image")
    if p.get("fit") is not None and (p.get("width") is None or p.get("height") is None):
        raise refuse("params.fit needs both width and height: one side alone keeps the aspect")
    if p.get("quality") is not None and p.get("format") not in LOSSY:
        raise refuse(f"params.quality applies to {', '.join(LOSSY)}, not {p.get('format')}")
    return _run("python", "convert", call)


def image_sheet_command(call: Any) -> list[str]:
    """``image.sheet`` through ``tool_run.py sheet`` on the gfx interpreter (Pillow): the pictures named in
    ``images``, in that order, one labelled cell each. What can be known before it runs is refused here: the names, the
    labels' count, emoji and whether each fits its two lines, pairs' even count, and the sheet's width."""
    p = call.params
    images = _names(call, "images", 1, SHEET_PICTURES_MAX)
    labels = p.get("labels")
    if labels is not None and len(labels) != len(images):
        raise refuse(f"params.labels has one label per picture: {len(images)}, not {len(labels)}")
    cell = int(p.get("cell", 256))
    if labels:
        refuse_sheet_labels(labels, cell)
    unread = [name for name in images if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.images names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    pairs = p.get("mode") == "pairs"
    if pairs and len(images) % 2:
        raise refuse("mode pairs lays each pair (before, after) side by side: name an even count of images")
    if pairs and p.get("columns") is not None and int(p["columns"]) % 2:
        raise refuse("mode pairs keeps each pair on one row: an even params.columns")
    columns = sheet_columns(len(images), p.get("columns"), pairs)
    width = sheet_width(columns, cell, pairs)
    if width > SHEET_SIDE_MAX:
        raise refuse(f"a sheet of {columns} columns of {cell} px is {width} px wide, past the "
                     f"{SHEET_SIDE_MAX} px a side: fewer columns or a smaller cell")
    refuse_overwrite(call, f"out/sheet.{'jpg' if p.get('format') == 'jpeg' else 'png'}")
    refuse_overwrite(call, "out/sheet.json")
    return _run("python.gfx", "sheet", call, side_max=SHEET_SIDE_MAX)


#: The pictures image.sheet reads (Pillow): a call naming another file is refused before it runs.
SHEET_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff")
EDIT_STEPS_MAX = 32
EDIT_SIDE_MAX = 8192
EDIT_OPS = frozenset({"crop", "resize", "rotate", "flip", "grade", "rect", "composite", "text"})


def _num(step: Mapping[str, Any], key: str, *, required: bool = False, minimum: float | None = None,
         maximum: float | None = None) -> float | None:
    raw = step.get(key)
    if raw is None:
        if required:
            raise refuse(f"edit step {step.get('op')} requires {key}")
        return None
    if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not math.isfinite(raw):
        raise refuse(f"edit step {step.get('op')}.{key} must be a finite number")
    val = float(raw)
    if minimum is not None and val < minimum:
        raise refuse(f"edit step {step.get('op')}.{key} must be >= {minimum}")
    if maximum is not None and val > maximum:
        raise refuse(f"edit step {step.get('op')}.{key} must be <= {maximum}")
    return val


def validate_edit_steps(raw_ops: Any, overlay_set: set[str]) -> list[dict[str, Any]]:
    """Validate 1 to ``EDIT_STEPS_MAX`` JSON step objects for ``image.edit`` before a worker starts."""
    if not isinstance(raw_ops, list) or not 1 <= len(raw_ops) <= EDIT_STEPS_MAX:
        raise refuse(f"params.ops lists 1 to {EDIT_STEPS_MAX} JSON edit step objects")
    parsed: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_ops):
        if not isinstance(item, str):
            raise refuse(f"params.ops[{idx}] must be a JSON string")
        try:
            step = json.loads(item)
        except ValueError:
            raise refuse(f"params.ops[{idx}] is not valid JSON") from None
        if not isinstance(step, dict) or step.get("op") not in EDIT_OPS:
            raise refuse(f"params.ops[{idx}].op must be one of {', '.join(sorted(EDIT_OPS))}")
        op = step["op"]
        if op == "crop":
            _num(step, "x", required=True, minimum=0, maximum=EDIT_SIDE_MAX)
            _num(step, "y", required=True, minimum=0, maximum=EDIT_SIDE_MAX)
            _num(step, "width", required=True, minimum=1, maximum=EDIT_SIDE_MAX)
            _num(step, "height", required=True, minimum=1, maximum=EDIT_SIDE_MAX)
        elif op == "resize":
            _num(step, "width", required=True, minimum=1, maximum=EDIT_SIDE_MAX)
            _num(step, "height", required=True, minimum=1, maximum=EDIT_SIDE_MAX)
            if step.get("fit") not in (None, "contain", "cover", "fill"):
                raise refuse("edit step resize.fit must be contain, cover or fill")
        elif op == "rotate":
            _num(step, "angle", required=True, minimum=-360, maximum=360)
        elif op == "flip":
            if step.get("axis") not in ("horizontal", "vertical"):
                raise refuse("edit step flip.axis must be horizontal or vertical")
        elif op == "grade":
            for factor in ("brightness", "contrast", "saturation", "sharpness"):
                _num(step, factor, minimum=0.0, maximum=4.0)
        elif op == "rect":
            _num(step, "x", required=True, minimum=0, maximum=EDIT_SIDE_MAX)
            _num(step, "y", required=True, minimum=0, maximum=EDIT_SIDE_MAX)
            _num(step, "width", required=True, minimum=1, maximum=EDIT_SIDE_MAX)
            _num(step, "height", required=True, minimum=1, maximum=EDIT_SIDE_MAX)
            _num(step, "stroke_width", minimum=0, maximum=128)
            _num(step, "radius", minimum=0, maximum=512)
        elif op == "composite":
            img = step.get("image")
            if not isinstance(img, str) or img not in overlay_set:
                raise refuse(f"edit step composite.image {img!r} must be listed in params.overlays")
            _num(step, "x", required=True, minimum=-EDIT_SIDE_MAX, maximum=EDIT_SIDE_MAX)
            _num(step, "y", required=True, minimum=-EDIT_SIDE_MAX, maximum=EDIT_SIDE_MAX)
            _num(step, "width", minimum=1, maximum=EDIT_SIDE_MAX)
            _num(step, "height", minimum=1, maximum=EDIT_SIDE_MAX)
            _num(step, "opacity", minimum=0.0, maximum=1.0)
        elif op == "text":
            txt = step.get("text")
            if not isinstance(txt, str) or not txt or len(txt) > 1000:
                raise refuse("edit step text.text must be a non-empty string up to 1000 characters")
            _num(step, "x", required=True, minimum=-EDIT_SIDE_MAX, maximum=EDIT_SIDE_MAX)
            _num(step, "y", required=True, minimum=-EDIT_SIDE_MAX, maximum=EDIT_SIDE_MAX)
            _num(step, "size", minimum=8, maximum=512)
            _num(step, "stroke_width", minimum=0, maximum=32)
            _num(step, "padding", minimum=0, maximum=256)
            _num(step, "max_width", minimum=16, maximum=EDIT_SIDE_MAX)
            if step.get("align") not in (None, "left", "center", "right"):
                raise refuse("edit step text.align must be left, center or right")
        parsed.append(step)
    return parsed


def image_edit_command(call: Any) -> list[str]:
    """``image.edit`` through ``tool_run.py edit`` on the gfx interpreter (Pillow)."""
    p = call.params
    src = one_input(call, "image")
    if not src.lower().endswith(SHEET_SUFFIXES):
        raise refuse(f"params.image names {src}: a picture is {', '.join(SHEET_SUFFIXES)}")
    overlays = _names(call, "overlays", 0, 32) if p.get("overlays") is not None else []
    bad_ov = [name for name in overlays if not name.lower().endswith(SHEET_SUFFIXES)]
    if bad_ov:
        raise refuse(f"params.overlays names {bad_ov[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    fmt = p.get("format") or "png"
    if p.get("quality") is not None and fmt not in LOSSY:
        raise refuse(f"params.quality applies to {', '.join(LOSSY)}, not {fmt}")
    validate_edit_steps(p.get("ops"), set(overlays))
    ext = "jpg" if fmt == "jpeg" else fmt
    refuse_overwrite(call, f"out/edited.{ext}")
    refuse_overwrite(call, "out/edit.json")
    return _run("python.gfx", "edit", call, side_max=EDIT_SIDE_MAX)


DEFAULT_AUDIO_BANDS = ("sub_bass:20-80", "low:80-250", "mid:250-2000", "high:2000-8000", "air:8000-20000")
AUDIO_BANDS_MAX = 16


def parse_audio_bands(raw_bands: Any) -> list[dict[str, Any]]:
    """Parse up to ``AUDIO_BANDS_MAX`` ``'name:lo-hi'`` or ``'lo-hi'`` Hz band specs."""
    items = list(DEFAULT_AUDIO_BANDS) if raw_bands is None else raw_bands
    if not isinstance(items, list) or not 1 <= len(items) <= AUDIO_BANDS_MAX:
        raise refuse(f"params.bands lists 1 to {AUDIO_BANDS_MAX} band specs ('name:low-high' or 'low-high' Hz)")
    out: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        if not isinstance(item, str) or not item.strip():
            raise refuse(f"params.bands[{idx}] must be a non-empty string")
        text = item.strip()
        if ":" in text:
            name, rng = text.split(":", 1)
            name = name.strip()
        else:
            name, rng = f"band_{idx + 1}", text
        if not name or "-" not in rng:
            raise refuse(f"params.bands[{idx}] must look like 'name:low-high' or 'low-high'")
        lo_s, hi_s = rng.split("-", 1)
        try:
            lo, hi = float(lo_s), float(hi_s)
        except ValueError:
            raise refuse(f"params.bands[{idx}] frequency bounds must be numbers") from None
        if not (math.isfinite(lo) and math.isfinite(hi)) or lo < 0 or hi <= lo or hi > 24000:
            raise refuse(f"params.bands[{idx}] requires 0 <= low < high <= 24000 Hz")
        out.append({"name": name, "low_hz": lo, "high_hz": hi})
    return out


def audio_measure_command(call: Any) -> list[str]:
    """``audio.measure`` through ``tool_run.py audio_measure`` on ``python.gfx`` (numpy + ffmpeg)."""
    p = call.params
    one_input(call, "audio")
    start_s = float(p.get("start_s") or 0.0)
    end_s = p.get("end_s")
    if end_s is not None and float(end_s) <= start_s:
        raise refuse("params.end_s must be greater than params.start_s")
    bands = parse_audio_bands(p.get("bands"))
    refuse_overwrite(call, "out/audio_measure.json")
    return _run("python.gfx", "audio_measure", call, parsed_bands=bands)


def sheet_columns(count: int, asked: Any, pairs: bool) -> int:
    """``tool_run.sheet_columns``: as asked, else 8 (4 in pairs mode), never more than the pictures."""
    return min(count, int(asked or (4 if pairs else 8)))


def sheet_width(columns: int, cell: int, pairs: bool = False) -> int:
    """The sheet's width in px: a margin and a gap of ``sheet_gap(cell)`` round and between ``columns`` cells, and in
    pairs mode two gaps more between pairs (``tool_run.verb_sheet`` lays it out the same way)."""
    gap = sheet_gap(cell)
    return columns * cell + (columns + 1) * gap + ((columns // 2 - 1) * 2 * gap if pairs else 0)


def sheet_gap(cell: int) -> int:
    return max(4, cell // 32)


#: The label faces as the refusals name them (``tool_run.SHEET_FACES``).
SHEET_FACE_NAMES = {"dejavu": "DejaVu Sans Bold", "noto-cjk": "Noto Sans CJK Bold"}


def refuse_sheet_labels(labels: Any, cell: int) -> None:
    """Refuses a label with an emoji, which neither label font draws, and one that cannot fit its two lines: each is
    laid out as the runner lays it out, with ``tool_run``'s own line breaking on its tables of the two fonts' advance
    widths, in the face the runner picks (Noto Sans CJK Bold for every label once any has Chinese, Japanese or Korean).
    Standard library only."""
    from . import tool_run  # noqa: PLC0415 - the runner's label layout and font tables, imported only for image.sheet

    low, high = tool_run.SHEET_EMOJI
    for index, label in enumerate(labels):
        emoji = next((ch for ch in label if low <= ord(ch) <= high), None)
        if emoji is not None:
            raise refuse(f"params.labels[{index}] has an emoji, {emoji} (U+{ord(emoji):04X}), which the label fonts "
                         f"cannot draw: say it in words")
    face, size = tool_run.sheet_label_face(labels), tool_run.sheet_label_size(cell)
    measure = tool_run.sheet_label_measure(face, size)
    for index, label in enumerate(labels):
        over = tool_run.sheet_label_excess(label, cell, measure)
        if over:
            lowercase, cjk = tool_run.sheet_label_room(face, cell)
            raise refuse(f"params.labels[{index}] is {over} character{'s' if over > 1 else ''} too long for its two "
                         f"lines under a {cell} px cell: in {SHEET_FACE_NAMES[face]} at {size} px they hold about "
                         f"{lowercase} characters of lowercase text"
                         + (f" or {cjk} Chinese, Japanese or Korean ones" if face == "noto-cjk" else "")
                         + ". Shorten it" + (" or raise params.cell" if cell < 192 else ""))


def svg_trace_command(call: Any) -> list[str]:
    _suffix(call, "image", (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"))
    return _run("python.gfx", "trace", call)


def svg_render_command(call: Any) -> list[str]:
    p = call.params
    svg = _suffix(call, "svg", (".svg",))
    if p.get("zoom") is not None and (p.get("width") is not None or p.get("height") is not None):
        raise refuse("params.zoom scales the SVG; give it alone or give width and height")
    size = [*(["-w", str(p["width"])] if p.get("width") is not None else []),
            *(["-h", str(p["height"])] if p.get("height") is not None else []),
            *(["-z", repr(float(p["zoom"]))] if p.get("zoom") is not None else [])]
    refuse_overwrite(call, "out/image.pdf" if p.get("format", "png") == "pdf" else "out/image.png")
    if p.get("format", "png") == "pdf":
        return [tool(call, "rsvg-convert"), "-f", "pdf", *size, "-o", "out/image.pdf", svg]
    return [tool(call, "resvg"), "--resources-dir", ".", *size, svg, "out/image.png"]


def image_cutout_command(call: Any) -> list[str]:
    one_input(call, "image")
    one_input(call, "mask")
    return _run("python.gfx", "cutout", call)


# -- ML -----------------------------------------------------------------------------------------------------

def _labels(call: Any, *, required: bool) -> list[str] | None:
    labels = call.params.get("labels")
    if labels is None:
        if required:
            raise refuse("params.labels lists what to find, one short phrase each")
        return None
    if (not isinstance(labels, list) or not labels or len(labels) > MAX_LABELS
            or not all(isinstance(x, str) and x.strip() and len(x) <= MAX_LABEL_CHARS for x in labels)):
        raise refuse(f"params.labels lists 1 to {MAX_LABELS} phrases of at most {MAX_LABEL_CHARS} characters")
    return labels


def _prompted(call: Any) -> None:
    """Exactly one of ``labels`` (Grounding DINO finds the boxes) and ``prompts`` (a JSON input of boxes and points)."""
    labels = _labels(call, required=False)
    prompts = call.params.get("prompts")
    if (labels is None) == (prompts is None):
        raise refuse("give exactly one of params.labels (phrases) and params.prompts (a JSON input of boxes and points)")
    if prompts is not None:
        _suffix(call, "prompts", (".json",))
        if call.params.get("box_threshold") is not None or call.params.get("text_threshold") is not None:
            raise refuse("box_threshold and text_threshold apply to labels, not to prompts")


def _object_room(call: Any, default: int) -> None:
    """Each object writes a mask and a cut-out, and the call one objects.json: all of them must fit the slots."""
    wanted = call.params.get("max_objects", default)
    if 2 * wanted + 1 > output_room(call):
        raise refuse(f"{wanted} objects need {2 * wanted + 1} output slots; the call has {output_room(call)}",
                     "OUTPUT_SLOTS_EXCEEDED")


#: The model ops' ``tool_run.py`` verbs; a model session (``session_server.py``) runs ``serve_command(op, tools)`` once
#: and hands it each call's verb and spec, as the builders below make them.
MODEL_VERBS = {"image.remove_background": "rembg", "image.detect": "detect", "image.segment": "segment",
               "video.segment": "video_segment", "audio.transcribe": "transcribe", "audio.speaker_match": "speaker_match",
               "physics.control": "control"}
#: The interpreter a model session's resident process runs in, by its record name: the one its op's one-shot builder
#: names, so a session call runs the verb exactly as a one-shot call does (the ML interpreter unless named here).
SERVE_PYTHON = {"audio.transcribe": "python", "physics.control": "python.gfx"}
#: The runner a model session's resident process is, when it is not ``tool_run.py``: ``physics.control`` holds a MuJoCo
#: state in ``session_mujoco.py``, which speaks ``tool_run.py serve``'s protocol.
SERVE_RUNNER = {"physics.control": os.path.join(os.path.dirname(os.path.abspath(__file__)), "session_mujoco.py")}


def serve_command(op: str, tools: Mapping[str, str | None]) -> list[str]:
    """The resident process of a model session for ``op``: ``tool_run.py serve <verb>`` in its op's interpreter, from
    the session's record ``tools`` (``protocol.image_carries``)."""
    return [tools[SERVE_PYTHON.get(op, "python.ml")], "-I", SERVE_RUNNER.get(op, TOOL_RUN), "serve", MODEL_VERBS[op]]


def remove_background_command(call: Any) -> list[str]:
    one_input(call, "image")
    return _run("python.ml", "rembg", call)


def detect_command(call: Any) -> list[str]:
    one_input(call, "image")
    _labels(call, required=True)
    return _run("python.ml", "detect", call)


def segment_command(call: Any) -> list[str]:
    one_input(call, "image")
    _prompted(call)
    _object_room(call, 8)
    return _run("python.ml", "segment", call)


def probe_command(call: Any) -> list[str]:
    _names(call, "files", 1, 64)
    return _run("python", "probe", call)

#: A YouTube video id: 11 of ``[A-Za-z0-9_-]`` (``Param("id")`` allows up to 64).
YOUTUBE_ID_RE = re.compile(r"[A-Za-z0-9_-]{11}")


def media_fetch_command(call: Any) -> list[str]:
    """``media.fetch``: one public YouTube video by id through ``tool_run.py media_fetch`` (yt-dlp in the tool venv),
    on a machine whose egress reaches only YouTube's hosts and the call's slots (``ops.PUBLIC_VIDEO``). The id is the
    only thing the call names: the URL is built here, so no other host can be asked for."""
    if not YOUTUBE_ID_RE.fullmatch(str(call.params.get("video_id") or "")):
        raise refuse("params.video_id is a YouTube video id: 11 letters, digits, - or _")
    if input_names(call):
        raise refuse("media.fetch takes no inputs: it names one public video by video_id")
    return _run("python.vision", "media_fetch", call)


def verify_media_command(call: Any) -> list[str]:
    one_input(call, "file")
    return _run("python", "verify", call)


def join_command(call: Any) -> list[str]:
    p = call.params
    _names(call, "parts", 2, 64)
    if not p.get("reencode") and any(p.get(k) is not None for k in ("width", "height", "fps")):
        raise refuse("width, height and fps shape a re-encode: set params.reencode")
    if not p.get("reencode") and p.get("container") == "webm":
        raise refuse("a stream copy keeps the parts' codecs; a webm joins only with params.reencode")
    return _run("python", "join", call)


def transcribe_command(call: Any) -> list[str]:
    one_input(call, "audio")
    return _run("python", "transcribe", call)


def _names(call: Any, key: str, least: int, most: int) -> list[str]:
    """``params[key]``: from ``least`` to ``most`` of the call's input names."""
    value, names = call.params.get(key), input_names(call)
    if not isinstance(value, list) or not least <= len(value) <= most \
            or not all(isinstance(v, str) and not v.startswith("-") and v in names for v in value):
        raise refuse(f"params.{key} lists {least} to {most} of the call's inputs")
    return value


def video_segment_command(call: Any) -> list[str]:
    one_input(call, "video")
    _prompted(call)
    _object_room(call, 4)
    return _run("python.ml", "video_segment", call)


# -- identity: video.face_replace, audio.voice_convert, audio.clean ------------------------------------------------

def face_replace_command(call: Any) -> list[str]:
    """One shot's face replaced from a donor plate (``worker/face_replace.py`` through ``tool_run.py face_replace``),
    or, with ``edited_matte`` and ``replacement`` and no donor, only its composite rendered again. The image must
    encode H.264 with libx264 or VP9: the matte and the composite are written in the image's default video."""
    one_input(call, "video")
    _suffix(call, "consent", (".json",))
    donor = one_input(call, "donor", required=False)
    edited = one_input(call, "edited_matte", required=False)
    replacement = one_input(call, "replacement", required=False)
    one_input(call, "occlusion", required=False)
    if replacement is not None and edited is None:
        raise refuse("params.replacement renders only the composite again, from a corrected matte: name params.edited_matte")
    if donor is None and replacement is None:
        raise refuse("params.donor names the approved donor plate (an image or a clip); or name params.edited_matte "
                     "and params.replacement to render only the composite again")
    if donor is not None and replacement is not None:
        raise refuse("give params.donor (track, warp and composite) or params.replacement (the composite alone), not both")
    tile = call.params.get("tile_px")
    if isinstance(tile, (int, float)) and 0 < tile < 160:
        raise refuse("params.tile_px is 0 (no sweep) or from 160 to 2048: each tile is one landmarker call, and a "
                     "tile under 160 px finds nothing a 160 px tile misses")
    encoders = carried(call).get("encoders", ())
    if "libx264" not in encoders and "libvpx-vp9" not in encoders:
        raise refuse(missing_encoder_message("vp9", carried(call)), "NOT_IN_IMAGE")
    return _run("python.vision", "face_replace", call)


def voice_convert_command(call: Any) -> list[str]:
    """``source`` converted to ``target``'s voice (``worker/voice_convert.py`` through ``tool_run.py voice_convert``),
    in the ML interpreter, with the converter's weights where the record names ``openvoice``."""
    if call.params.get("method") == "chatterbox":
        if "tau" in call.params:
            raise refuse("params.tau is only for method openvoice")
        _suffix(call, "source", (".wav", ".mp4"))
        _suffix(call, "target", (".wav", ".flac", ".m4a", ".mp3"))
        _suffix(call, "consent", (".json",))
        if "words" in call.params:
            _suffix(call, "words", (".txt",))
        refuse_overwrite(call, "out/converted.wav", "out/converted.mp4", "out/speech.wav", "out/report.json")
        return _mlg_run("voice_convert", call)
    if "words" in call.params:
        raise refuse("params.words is only for method chatterbox")
    _suffix(call, "source", (".wav",))
    _suffix(call, "target", (".wav",))
    _suffix(call, "consent", (".json",))
    tool(call, "openvoice")
    return _run("python.ml", "voice_convert", call)


#: The params each ``audio.clean`` method reads; another method's param is refused by name rather than ignored.
CLEAN_PARAMS = {"deepfilternet3": ("atten_limit_db", "postfilter"), "ffmpeg_afftdn": ("reduction_db", "highpass_hz"),
                "wpe": ("wpe_taps", "wpe_delay", "wpe_iterations")}


def clean_command(call: Any) -> list[str]:
    """One take cleaned (``worker/dialogue_clean.py`` through ``tool_run.py clean``) in the graphics interpreter, whose
    numpy the module needs; the default method also needs ``deep-filter`` where the call runs."""
    one_input(call, "audio")
    method = call.params.get("method", "deepfilternet3")
    if method not in CLEAN_PARAMS:
        raise refuse(f"params.method is one of {', '.join(CLEAN_PARAMS)}")
    other =sorted({k for ks in CLEAN_PARAMS.values() for k in ks} - set(CLEAN_PARAMS[method]))
    if named := [k for k in other if k in call.params]:
        raise refuse(f"params.{named[0]} is not read by method {method}: it reads "
                     + " and ".join(f"params.{k}" for k in CLEAN_PARAMS[method]))
    depth = call.params.get("bit_depth")
    if depth is not None and (isinstance(depth, bool) or not isinstance(depth, int)):
        raise refuse("params.bit_depth is the integer 16, 24 or 32")
    if method == "deepfilternet3" and not carried(call)["tools"].get("deep-filter"):
        # The op stays listed without deep-filter (its FFmpeg methods need only FFmpeg); only this method is refused.
        raise refuse("this engine has no DeepFilterNet deep-filter for method deepfilternet3 (the amd64 image carries "
                     "it; the arm64 image and native hosts other than Linux x64 do not): use method ffmpeg_afftdn", "NOT_IN_IMAGE")
    return _run("python.gfx", "clean", call)


# -- the measure.* ops (worker/measure.py): a report and a score, never a render -------------------------------------

def measure_command(call: Any) -> list[str]:
    """``measure.replay``, ``measure.motion``, ``measure.cuts``, ``measure.layout`` or ``measure.trace`` through ``tool_run.py
    measure_<name>`` on ``python.gfx`` (the standard library, Pillow for text widths, FFmpeg to decode);
    ``measure.text_match``, ``measure.audio_match`` and ``measure.visual`` on ``python.ml``, whose PyTorch runs PE-Core,
    CLAP, and LPIPS and DINOv2 for ``measure.visual``'s ``lpips`` and ``dino`` lanes."""
    p = call.params
    name = call.op.partition(".")[2]
    if name == "replay":
        one_input(call, "record")
        one_input(call, "rerun")
        first, second = p.get("first") or [], p.get("second") or []
        names = input_names(call)
        if len(first) != len(second) or any(n not in names for n in (*first, *second)):
            raise refuse("params.first and params.second pair the call's inputs one to one")
        if (p.get("mode") or "exact") == "tolerance" and p.get("tolerance") is None:
            raise refuse("mode tolerance names params.tolerance")
    elif name == "motion":
        _suffix(call, "motion", (".json",))
    elif name == "cuts":
        one_input(call, "video")
    elif name == "trace":
        _suffix(call, "trace", (".json",))
        _suffix(call, "reference", (".json",))
    elif name == "visual":
        names = input_names(call)
        for key in ("candidate", "reference", "noise", "ids"):
            listed = p.get(key) or []
            if key in ("candidate", "reference") and not listed:
                raise refuse(f"params.{key} names a video or the pictures in frame order")
            if any(n not in names for n in listed):
                raise refuse(f"params.{key} lists the call's inputs")
        if p.get("edited") and not p.get("ids"):
            raise refuse("params.edited names objects of an ID pass: give params.ids")
        if any(not re.fullmatch(r"#?[0-9a-fA-F]{6}", c) for c in p.get("edited") or []):
            raise refuse("params.edited lists RGB hex colours of the ID pass")
        if any(lane not in ("ssim", "psnr", "l2", "delta_e", "flip", "lpips", "dino") for lane in p.get("lanes") or []):
            raise refuse("params.lanes are some of ssim, psnr, l2, delta_e, flip, lpips and dino")
        refuse_overwrite(call, "out/heatmap.png")
        refuse_overwrite(call, "out/metrics.json")
        return _run("python.ml", "measure_visual", call)
    elif name == "text_match":
        names = input_names(call)
        listed = p.get("candidate") or []
        if not listed or any(n not in names for n in listed):
            raise refuse("params.candidate lists the call's inputs: a video or the pictures in frame order")
        prompt = p.get("prompt") or []
        if len(prompt) != 1 or not prompt[0].strip() or len(prompt[0]) > 300:
            raise refuse("params.prompt is one text to match, at most 300 characters, as a one-item list")
        negatives = p.get("negatives") or []
        if len(negatives) > 16 or any(not str(x).strip() or len(str(x)) > 300 for x in negatives):
            raise refuse("params.negatives lists at most 16 texts of at most 300 characters")
        refuse_overwrite(call, "out/metrics.json")
        return _run("python.ml", "measure_text_match", call)
    elif name == "audio_match":
        names = input_names(call)
        candidate, reference = p.get("candidate") or [], p.get("reference") or []
        if not candidate or len(candidate) > 32 or any(n not in names for n in candidate):
            raise refuse("params.candidate lists 1 to 32 of the call's inputs: sound or video files")
        if len(reference) > 32 or any(n not in names for n in reference):
            raise refuse("params.reference lists at most 32 of the call's inputs: sound or video files")
        prompt = p.get("prompt")
        if prompt is not None and (len(prompt) != 1 or not prompt[0].strip() or len(prompt[0]) > 300):
            raise refuse("params.prompt is one text to match, at most 300 characters, as a one-item list")
        if not prompt and not reference:
            raise refuse("give params.prompt, params.reference or both: the sounds are scored against a text, a reference set or both")
        negatives = p.get("negatives") or []
        if negatives and not prompt:
            raise refuse("params.negatives go with params.prompt")
        if len(negatives) > 16 or any(not str(x).strip() or len(str(x)) > 300 for x in negatives):
            raise refuse("params.negatives lists at most 16 texts of at most 300 characters")
        refuse_overwrite(call, "out/metrics.json")
        return _run("python.ml", "measure_audio_match", call)
    else:
        _suffix(call, "layout", (".svg", ".json", ".png", ".jpg", ".jpeg", ".mp4", ".mov", ".webm", ".mkv"))
        if str(p.get("layout", "")).lower().endswith((".png", ".jpg", ".jpeg")) and not p.get("expect"):
            raise refuse("params.expect names the texts a finished picture promises; a picture is read for them")
        if len(p.get("expect") or []) > 64 or any(len(x) > 200 for x in p.get("expect") or []):
            raise refuse("params.expect lists at most 64 texts of at most 200 characters")
    refuse_overwrite(call, "out/metrics.json")
    return _run("python.gfx", f"measure_{name}", call)


def face_match_command(call: Any) -> list[str]:
    """A face in ``subject`` against the one in ``reference`` (``worker/media_match.py``)."""
    one_input(call, "subject")
    one_input(call, "reference")
    return _run("python.vision", "face_match", call)


def measure_remake_command(call: Any) -> list[str]:
    """``measure.remake`` through ``tool_run.py measure_remake`` on ``python.vision`` (``worker/remake.py``)."""
    if _suffix(call, "candidate", CAMERA_SOLVE_VIDEOS) == _suffix(call, "reference", CAMERA_SOLVE_VIDEOS):
        raise refuse("params.candidate and params.reference are two videos: the remake and the original")
    refuse_overwrite(call, "out/metrics.json", "out/pairs.png")
    return _run("python.vision", "measure_remake", call)


def reframe_command(call: Any) -> list[str]:
    """``video.reframe`` through ``tool_run.py reframe`` on ``python.vision`` (``worker/media_match.py``): a crop that
    follows the face, or an edited crop path rendered again."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    if "path" in call.params:
        _suffix(call, "path", (".json",))
    refuse_overwrite(call, "out/reframed.mp4", "out/reframed.webm", "out/crop_path.json", "out/report.json")
    return _run("python.vision", "reframe", call)


def hand_check_command(call: Any) -> list[str]:
    """The hands of a picture or a clip's stills read with the Hand Landmarker (``worker/media_match.py``)."""
    one_input(call, "subject")
    return _run("python.vision", "hand_check", call)


def face_readback_command(call: Any) -> list[str]:
    """A rendered face read back with the Face Landmarker (``worker/media_match.py``)."""
    one_input(call, "video")
    if "audio" in call.params:
        one_input(call, "audio")
    if "track" in call.params:
        _suffix(call, "track", (".json",))
    if "transcript" in call.params:
        _suffix(call, "transcript", (".json",))
    if "rest" in call.params:
        one_input(call, "rest")
    tool(call, "face-landmarker")
    return _run("python.vision", "face_readback", call)


def blender_check_command(call: Any) -> list[str]:
    """A .blend's facts read and judged in the image's Blender (``worker/blender_facts.py``, ``worker/scene_facts.py``
    through ``tool_run.py blender_check``), with nothing rendered."""
    _suffix(call, "blend", (".blend",))
    tool(call, "blender")
    refuse_overwrite(call, "out/facts.json", "out/metrics.json")
    return _run("python", "blender_check", call)


# -- cad.build and model.preview: parametric CAD in build123d on OCCT, drawn by F3D -----------------------------

#: ``ops.MODEL_SUFFIXES``, the files F3D reads (``ops`` imports this module, so the tuple is repeated, and a contract
#: test holds the two equal).
MODEL_SUFFIXES = (".step", ".stp", ".iges", ".igs", ".stl", ".obj", ".ply", ".glb", ".gltf", ".3mf", ".fbx", ".dae",
                  ".off", ".vtp")


def cad_build_command(call: Any) -> list[str]:
    """The call's build123d script run, measured, exported and drawn in the CAD interpreter (``worker/cad_build.py``),
    then judged against the call's spec (``worker/cad_check.py``) by ``tool_run.py cad_build``, which refuses
    ``NOT_IN_IMAGE`` on an image without the CAD interpreter."""
    _suffix(call, "script", (".py",))
    size = call.params.get("size")
    if size is not None and len(size) != 3:
        raise refuse("params.size is the bounding box's three extents, [x, y, z]")
    tool(call, "python.cad")
    refuse_overwrite(call, "out/model.step", "out/model.stl", "out/preview.png", "out/facts.json", "out/metrics.json")
    return _run("python", "cad_build", call)


def model_preview_command(call: Any) -> list[str]:
    """One model file drawn by F3D in the CAD interpreter (``worker/cad_build.py preview``)."""
    _suffix(call, "model", MODEL_SUFFIXES)
    tool(call, "python.cad")
    refuse_overwrite(call, "out/preview.png", "out/preview.json")
    return _run("python", "model_preview", call)


# -- mesh.collision: collision geometry for MuJoCo from any closed mesh ----------------------------------------

#: ``ops.COLLISION_MESH_SUFFIXES``, the meshes ``mesh.collision`` reads (self-contained files: a .gltf's buffers would be
#: separate inputs, so it takes .glb); a contract test holds the two equal.
COLLISION_MESH_SUFFIXES = (".obj", ".stl", ".ply", ".glb", ".off")


def mesh_collision_command(call: Any) -> list[str]:
    """The call's mesh repaired, split into convex hulls, written as MJCF and dropped in MuJoCo, in the graphics
    interpreter (``worker/mesh_collision.py``), then judged (``worker/collision_check.py``) by ``tool_run.py
    mesh_collision``, which refuses ``NOT_IN_IMAGE`` on an image without the mesh preparation set."""
    _suffix(call, "mesh", COLLISION_MESH_SUFFIXES)
    tool(call, "python.gfx")
    refuse_overwrite(call, "out/repaired.obj", "out/collision.xml", "out/facts.json", "out/metrics.json")
    if any(name.startswith("out/hulls/") for name in input_names(call)):
        raise refuse("out/hulls/ is where the hulls are written: name no input there")
    return _run("python", "mesh_collision", call)


def mesh_match_command(call: Any) -> list[str]:
    """The call's candidate mesh measured against its reference in six silhouettes and by Chamfer distance, in the
    graphics interpreter (``worker/mesh_match.py``), then judged (``worker/mesh_match_check.py``) by ``tool_run.py
    mesh_match``, which refuses ``NOT_IN_IMAGE`` on an image without trimesh and SciPy there."""
    _suffix(call, "candidate", COLLISION_MESH_SUFFIXES)
    _suffix(call, "reference", COLLISION_MESH_SUFFIXES)
    tool(call, "python.gfx")
    refuse_overwrite(call, "out/views.png", "out/facts.json", "out/metrics.json")
    if any(name.startswith("out/views/") for name in input_names(call)):
        raise refuse("out/views/ is where the six views are written: name no input there")
    return _run("python", "mesh_match", call)


def human_build_command(call: Any) -> list[str]:
    """One open human figure from the call's cast file, in the image's Blender with MPFB2 (``worker/human_build.py``
    through ``tool_run.py human_build``, which refuses ``NOT_IN_IMAGE`` on an image without MPFB2 and its assets)."""
    _suffix(call, "cast", (".json",))
    tool(call, "blender")
    tool(call, "mpfb")
    return _run("python", "human_build", call)


#: The model files ``worker/blender_load.py`` reads (repeated there: that file runs inside Blender).
RIG_SUFFIXES = (".blend", ".glb", ".gltf", ".fbx", ".obj")


def rig_auto_command(call: Any) -> list[str]:
    """A Rigify control rig fitted and bound to the call's model in the image's Blender (``worker/blender_rig.py``
    through ``tool_run.py rig_auto``)."""
    _suffix(call, "mesh", RIG_SUFFIXES)
    tool(call, "blender")
    return _run("python", "rig_auto", call)


def face_shapes_command(call: Any) -> list[str]:
    """A template head's shape keys carried onto the call's head (``worker/blender_face_shapes.py`` through
    ``tool_run.py face_shapes``)."""
    target = _suffix(call, "target", RIG_SUFFIXES)
    if _suffix(call, "template", RIG_SUFFIXES) == target:
        raise refuse("params.template and params.target are two different files")
    tool(call, "blender")
    return _run("python", "face_shapes", call)


def cloth_drape_command(call: Any) -> list[str]:
    """Blender's cloth solver baked on one object of the call's .blend and measured (``worker/blender_cloth.py``
    through ``tool_run.py cloth_drape``)."""
    _suffix(call, "blend", (".blend",))
    start, end = call.params.get("frame_start"), call.params.get("frame_end")
    if start is not None and end is not None and end <= start:
        raise refuse("params.frame_end is after params.frame_start")
    names = call.params.get("colliders") or []
    if len(names) > 16 or any(not isinstance(n, str) or not n or len(n) > 63 for n in names):
        raise refuse("params.colliders is at most 16 object names of 1 to 63 characters")
    if call.params.get("pin_top") and call.params.get("pin_group"):
        raise refuse("params.pin_top makes its own pin group: send it or params.pin_group, not both")
    if call.params.get("solver") == "shell" and call.params.get("loop"):
        raise refuse("params.loop takes the cloth solver; a shell plays its own frame range")
    if call.params.get("make"):
        if not call.params.get("fit_to"):
            raise refuse("params.make needs params.fit_to, the body it hangs on")
        if any(call.params.get(k) for k in ("fit", "solver", "loop", "pin_top", "pin_group")):
            raise refuse("params.make brings its own hold and solver settings: no fit, solver, loop, pin_top or pin_group")
        if call.params["make"] == "hair" and any(k in call.params for k in ("preset", "quality", "colliders", "self_collision")):
            raise refuse("params.make hair takes cloth (the hair's own name), fit_to and the frames: it finds what it falls on")
    if call.params.get("make") != "skirt" and any(k in call.params for k in ("skirt_length", "skirt_flare")):
        raise refuse("params.skirt_length and params.skirt_flare shape the skirt of params.make skirt")
    if call.params.get("make") != "top" and any(k in call.params for k in ("ease", "sleeve", "hem_below_hip")):
        raise refuse("params.ease, params.sleeve and params.hem_below_hip shape the shirt of params.make top")
    if call.params.get("fit") is not None and not call.params.get("fit_to"):
        raise refuse("params.fit needs params.fit_to, the body to fit against")
    if call.params.get("fit") == "armour" and (call.params.get("solver") or call.params.get("loop")):
        raise refuse("params.fit armour is bound to the body, not simulated: no solver or loop")
    tool(call, "blender")
    refuse_overwrite(call, "out/measures.json")
    return _run("python", "cloth_drape", call)


def model_sprite_sheet_command(call: Any) -> list[str]:
    """A model drawn at a fixed scale from an orthographic camera into one sheet (``worker/blender_sprites.py``
    through ``tool_run.py model_sprite_sheet``)."""
    _suffix(call, "mesh", RIG_SUFFIXES)
    start, end = call.params.get("frame_start"), call.params.get("frame_end")
    if start is not None and end is not None and end < start:
        raise refuse("params.frame_end is not before params.frame_start")
    tool(call, "blender")
    refuse_overwrite(call, "out/sheet.png", "out/report.json")
    return _run("python", "model_sprite_sheet", call)


def kit_isometric_command(call: Any) -> list[str]:
    """A modular building kit made on a square grid and drawn at a fixed scale (``worker/blender_sprites.py``
    through ``tool_run.py kit_isometric``)."""
    tool(call, "blender")
    refuse_overwrite(call, "out/sheet.png", "out/kit.blend", "out/kit.glb", "out/report.json")
    return _run("python", "kit_isometric", call)


def rig_spring_command(call: Any) -> list[str]:
    """Spring bones baked onto a rig's action from a render.spring_bones.v1 file (``worker/blender_spring_bones.py``
    through ``tool_run.py rig_spring``)."""
    _suffix(call, "blend", (".blend",))
    _suffix(call, "chains", (".json",))
    tool(call, "blender")
    return _run("python", "rig_spring", call)


def rig_build_command(call: Any) -> list[str]:
    """A rig, its controls and its weights built from a render.rig_spec.v1 file (``worker/blender_rig_build.py``
    through ``tool_run.py rig_build``)."""
    _suffix(call, "mesh", RIG_SUFFIXES)
    _suffix(call, "spec", (".json",))
    tool(call, "blender")
    return _run("python", "rig_build", call)


def nodes_build_command(call: Any) -> list[str]:
    """Node trees from a render.node_tree.v1 file, or a .blend's trees, as plain Python (``worker/blender_nodes.py``
    through ``tool_run.py nodes_build``)."""
    spec = one_input(call, "spec", required=False)
    blend = one_input(call, "blend", required=False)
    if spec is None and blend is None:
        raise refuse("params.spec or params.blend names one of the call's inputs")
    if spec is not None:
        _suffix(call, "spec", (".json",))
    if blend is not None:
        _suffix(call, "blend", (".blend",))
    tool(call, "blender")
    refuse_overwrite(call, "out/nodes.py", "out/nodes.json", "out/report.json")
    return _run("python", "nodes_build", call)


def face_visemes_command(call: Any) -> list[str]:
    """Mouth shapes from a transcript's timed words, or heard in a line's audio by Rhubarb Lip Sync
    (``worker/visemes.py`` through ``tool_run.py face_visemes``)."""
    if call.params.get("transcript") is None and call.params.get("audio") is None:
        raise refuse("name params.transcript (audio.transcribe's transcript.json), params.audio (a .wav), or both")
    if call.params.get("transcript") is not None:
        _suffix(call, "transcript", (".json",))
    if call.params.get("audio") is not None:
        _suffix(call, "audio", (".wav",))
    refuse_overwrite(call, "out/cues.json", "out/frames.json", "out/face.json", "out/report.json")
    return _run("python", "face_visemes", call)


def _previs(call: Any, op: str) -> list[str]:
    """``previs.render`` or ``matte.render``: the scene file checked as a .json input here, everything it names checked
    by ``previs.prepare`` in the image, before Blender starts."""
    _suffix(call, "scene", (".json",))
    for name in call.params.get("frames") or []:
        if not isinstance(name, (int, float)) or name != int(name) or name < 0:
            raise refuse("params.frames lists frame numbers")
    tool(call, "blender")
    refuse_overwrite(call, "out/dump.json", "out/metrics.json")
    return _run("python.gfx", "previs_render" if op == "previs.render" else "matte_render", call)


def previs_render_command(call: Any) -> list[str]:
    """A previs scene text built, rendered and checked in Blender (``worker/previs_build.py``, ``worker/previs.py``)."""
    return _previs(call, "previs.render")


def matte_render_command(call: Any) -> list[str]:
    """A matte painting's cards and figures built, rendered and checked in Blender."""
    return _previs(call, "matte.render")


def board_command(call: Any) -> list[str]:
    """``board.from_previs`` (``worker/board.py``): panels from previs frames, a sheet and an animatic timeline."""
    for key in ("panels", "scene", "previs"):
        _suffix(call, key, (".json",))
    names = input_names(call)
    frames = call.params.get("frames") or []
    if len(frames) > 48 or any(n not in names or not n.lower().endswith(".png") for n in frames):
        raise refuse("params.frames lists at most 48 of the call's .png inputs")
    refuse_overwrite(call, "out/metrics.json", "out/board.png")
    return _run("python.gfx", "board_from_previs", call)


def motion_retarget_command(call: Any) -> list[str]:
    """A source's motion (BVH, FBX, GLB, or library strips) on a figure, cleaned up, in the image's Blender
    (``worker/motion_build.py`` through ``tool_run.py motion_retarget``)."""
    _suffix(call, "figure", (".blend",))
    if ("source" in call.params) == ("strips" in call.params):
        raise refuse("name one of params.source (a .bvh, .fbx or .glb) or params.strips (motion.match's strips.json)")
    if "source" in call.params:
        _suffix(call, "source", (".bvh", ".fbx", ".glb"))
    else:
        _suffix(call, "strips", (".json",))
        tool(call, "motion")
    if "options" in call.params:
        _suffix(call, "options", (".json",))
    tool(call, "blender")
    return _run("python", "motion_retarget", call)


def motion_match_command(call: Any) -> list[str]:
    """Library clips picked and joined along a path (``worker/motion_library.py`` through ``tool_run.py motion_match``
    on ``python.gfx``, for numpy)."""
    _suffix(call, "path", (".json",))
    tool(call, "motion")
    return _run("python.gfx", "motion_match", call)


def _people_motion(call: Any, key: str, required: bool = True) -> None:
    """A motion input: a .bvh file, or motion.match's strips (.json), which name the image's motion library."""
    if call.params.get(key) is None and not required:
        return
    if _suffix(call, key, (".bvh", ".json")).lower().endswith(".json"):
        tool(call, "motion")


def motion_layer_command(call: Any) -> list[str]:
    """A second motion, or a gesture of the built-in set, on a bone set of a base motion (``worker/people.py`` through
    ``tool_run.py motion_layer`` on ``python.gfx``, for numpy)."""
    _people_motion(call, "base")
    _people_motion(call, "layer", required=False)
    refuse_overwrite(call, "out/layered.bvh", "out/motion.json", "out/report.json")
    return _run("python.gfx", "motion_layer", call)


def motion_gesture_command(call: Any) -> list[str]:
    """Gestures of the built-in set placed on a base motion at cues or a transcript's stressed words
    (``worker/people.py`` through ``tool_run.py motion_gesture``)."""
    _people_motion(call, "base")
    if call.params.get("transcript") is None and call.params.get("cues") is None:
        raise refuse("name params.transcript (audio.transcribe's transcript.json), params.cues (a .json), or both")
    for key in ("transcript", "cues"):
        if call.params.get(key) is not None:
            _suffix(call, key, (".json",))
    refuse_overwrite(call, "out/gestured.bvh", "out/motion.json", "out/plan.json", "out/report.json")
    return _run("python.gfx", "motion_gesture", call)


def measure_gesture_command(call: Any) -> list[str]:
    """A motion's wrists, raised spans, swings and root speed read back, a gesture plan judged (``worker/people.py``)."""
    _people_motion(call, "motion")
    if call.params.get("plan") is not None:
        _suffix(call, "plan", (".json",))
    refuse_overwrite(call, "out/metrics.json")
    return _run("python.gfx", "measure_gesture", call)


def face_expression_command(call: Any) -> list[str]:
    """Named expressions, blinks and gaze as face curves, a mouth file laid on top (``worker/people.py``)."""
    _suffix(call, "keys", (".json",))
    if call.params.get("mouth") is not None:
        _suffix(call, "mouth", (".json",))
    refuse_overwrite(call, "out/face.json", "out/report.json")
    return _run("python.gfx", "face_expression", call)


def head_fit_command(call: Any) -> list[str]:
    """A face mesh and the head's pose from one picture or a clip (``worker/head_fit.py`` through ``tool_run.py
    head_fit`` on ``python.vision``, which carries MediaPipe). Exactly one of ``image`` and ``video``."""
    named = [key for key in ("image", "video") if call.params.get(key) is not None]
    if len(named) != 1:
        raise refuse("face.head_fit takes exactly one of params.image and params.video")
    if named[0] == "image":
        _suffix(call, "image", (".png", ".jpg", ".jpeg", ".webp"))
    else:
        one_input(call, "video")
    return _run("python.vision", "head_fit", call)


def character_reference_command(call: Any) -> list[str]:
    """Permit only files present in this call, including every member of the photo list."""
    p = call.params
    for name in ("video", "consent"):
        one_input(call, name)
    if not one_input(call, "recording", required=False) and not getattr(call, "character_self_public_key", None):
        raise refuse("provide the original spoken consent recording or use a verified self account")
    if "disclosure_name" in p:
        if p["mode"] != "talking":
            raise refuse("a disclosure belongs on the final clip only")
        one_input(call, "disclosure_name")
    if p["mode"] == "prepare":
        if "head" in p or "reference" in p:
            raise refuse("prepare reads original footage only")
        if "photos" in p:
            _names(call, "photos", 0, 8)
        voice = one_input(call, "voice", required=False)
        if p.get("speaking", bool(voice)) != bool(voice):
            raise refuse("speaking requires a voice sample; omit voice for a silent character")
    else:
        one_input(call, "head")
        one_input(call, "reference")
        if "voice" in p or "photos" in p:
            raise refuse("a take is checked against the prepared front frame")
    return _run("python.vision", "character_reference", call)


def pose_track_command(call: Any) -> list[str]:
    """A filmed body and face read into a BVH clip, a motion file and face curves (``worker/pose_track.py`` through
    ``tool_run.py pose_track`` on ``python.vision``, which carries MediaPipe)."""
    one_input(call, "video")
    return _run("python.vision", "pose_track", call)


def image_dither_command(call: Any) -> list[str]:
    """``image.dither`` through ``tool_run.py image_dither`` on the gfx interpreter (numpy and Pillow;
    ``worker/picture_tools.py``). The palette's form and the settings that belong to one method are refused here."""
    p = call.params
    frames = _names(call, "frames", 1, PIXEL_FRAMES_MAX)
    unread = [name for name in frames if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.frames names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    palette = p.get("palette")
    if palette is not None and (not 2 <= len(palette) <= 64 or not all(
            isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in palette)):
        raise refuse("params.palette lists 2 to 64 colours, each #rrggbb")
    method = p.get("method") or "bayer4"
    if p.get("cell") is not None and method != "halftone":
        raise refuse("params.cell is method halftone's dot spacing in pixels")
    if p.get("strength") is not None and method in ("floyd_steinberg", "none"):
        raise refuse(f"params.strength is how far an ordered pattern pushes a pixel: method {method} has no pattern")
    if method == "floyd_steinberg" and len(frames) > 1 and not p.get("allow_flicker"):
        raise refuse("method floyd_steinberg shimmers from frame to frame: use bayer4, bayer8 or halftone for an "
                     "animation, or set allow_flicker true to accept it")
    refuse_overwrite(call, "out/dither.png", "out/dither.json")
    return _run("python.gfx", "image_dither", call)


def palette_lut_command(call: Any) -> list[str]:
    """``image.palette_lut`` through ``tool_run.py palette_lut`` on the gfx interpreter (numpy and Pillow;
    ``worker/picture_tools.py``). The palette comes from colours or from a picture, never both."""
    p = call.params
    palette, reference = p.get("palette"), p.get("reference")
    if (palette is None) == (reference is None):
        raise refuse("give params.palette (2 to 64 colours, each #rrggbb) or params.reference (a picture to take them "
                     "from), one of the two")
    if palette is not None and (not isinstance(palette, list) or not 2 <= len(palette) <= 64 or not all(
            isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in palette)):
        raise refuse("params.palette lists 2 to 64 colours, each #rrggbb")
    if reference is not None:
        _suffix(call, "reference", SHEET_SUFFIXES)
    elif p.get("colors") is not None:
        raise refuse("params.colors is how many colours to take from params.reference: a palette states its own")
    if p.get("softness") is not None and p.get("mode") == "nearest":
        raise refuse("params.softness shapes mode smooth: mode nearest takes one palette colour and nothing between")
    if p.get("apply") is not None:
        _suffix(call, "apply", (*SHEET_SUFFIXES, *CAMERA_SOLVE_VIDEOS))
    refuse_overwrite(call, "out/palette.cube", "out/swatch.png", "out/lut.json", "out/applied.png", "out/applied.mp4",
                     "out/applied.webm")
    return _run("python.gfx", "palette_lut", call)


#: ``video.transition``'s clips a call and its transitions (``worker/transition.py`` holds the same lists).
TRANSITION_CLIPS_MAX = 16
TRANSITIONS = ("fade", "fadeblack", "fadewhite", "dissolve", "wipeleft", "wiperight", "wipeup", "wipedown",
               "slideleft", "slideright", "slideup", "slidedown", "smoothleft", "smoothright", "circleopen",
               "circleclose", "radial", "pixelize")


def video_transition_command(call: Any) -> list[str]:
    """``video.transition`` through ``tool_run.py video_transition`` (``worker/transition.py``: FFmpeg's xfade and
    acrossfade). The lists' form is refused here; a clip too short for its transitions, on the worker, which reads
    the lengths."""
    p = call.params
    clips = _names(call, "clips", 2, TRANSITION_CLIPS_MAX)
    unread = [name for name in clips if not name.lower().endswith(CAMERA_SOLVE_VIDEOS)]
    if unread:
        raise refuse(f"params.clips names {unread[0]}: a clip is a {' or '.join(CAMERA_SOLVE_VIDEOS)} file")
    each = p.get("transitions")
    if each is not None:
        if p.get("transition") is not None:
            raise refuse("params.transition is one name for every cut and params.transitions one name a cut: send one")
        if not isinstance(each, list) or len(each) != len(clips) - 1 or not all(t in TRANSITIONS for t in each):
            raise refuse(f"params.transitions lists one name for each of the {len(clips) - 1} cuts, from: "
                         + ", ".join(TRANSITIONS))
    for key in ("width", "height"):
        if p.get(key) is not None and int(p[key]) % 2:
            raise refuse(f"params.{key} is even: H.264 in yuv420p halves the colour planes")
    refuse_overwrite(call, "out/output.mp4", "out/output.webm", "out/transition.json")
    return _run("python", "video_transition", call)


#: ``sprite.pack``'s pictures a call (``worker/picture_tools.PACK_FRAMES_MAX``).
PACK_FRAMES_MAX = 512


def edit_export_command(call: Any) -> list[str]:
    """``edit.export`` through ``tool_run.py edit_export`` on ``python.vision``, whose OpenTimelineIO reads the file back
    (``worker/edit_export.py``)."""
    timeline = _suffix(call, "timeline", (".json",))
    if "captions" in call.params and _suffix(call, "captions", (".srt", ".json")) == timeline:
        raise refuse("params.captions is an .srt or a transcript, not the timeline")
    tool(call, "ffprobe")
    refuse_overwrite(call, "out/edit.zip", "out/report.json")
    return _run("python.vision", "edit_export", call)


def sprite_pack_command(call: Any) -> list[str]:
    """``sprite.pack`` through ``tool_run.py sprite_pack`` on the gfx interpreter (Pillow; ``worker/picture_tools.py``).
    A frame is named in the data file by its input's name, so a name given twice is refused here."""
    frames = _names(call, "frames", 1, PACK_FRAMES_MAX)
    unread = [name for name in frames if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.frames names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    if len(set(frames)) != len(frames):
        raise refuse("params.frames names a picture twice: each frame of the atlas is named by its input")
    refuse_overwrite(call, "out/atlas.png", "out/atlas.json", "out/pack.json")
    return _run("python.gfx", "sprite_pack", call)


def font_bitmap_command(call: Any) -> list[str]:
    """``font.bitmap`` through ``tool_run.py font_bitmap`` on the gfx interpreter (``worker/game_assets.py``)."""
    _suffix(call, "font", (".ttf", ".otf", ".ttc"))
    chars = call.params.get("chars")
    if chars is not None and (not isinstance(chars, list) or not all(isinstance(c, str) and c for c in chars)):
        raise refuse("params.chars lists strings whose characters the font is to carry")
    refuse_overwrite(call, "out/font.fnt", "out/font.png", "out/font.json")
    return _run("python.gfx", "font_bitmap", call)


def msdf_command(call: Any) -> list[str]:
    """``font.msdf`` through ``tool_run.py font_msdf`` on the gfx interpreter (``worker/game_assets.py``, msdfgen)."""
    _suffix(call, "font", (".ttf", ".otf", ".ttc"))
    chars = call.params.get("chars")
    if chars is not None and (not isinstance(chars, list) or not all(isinstance(c, str) and c for c in chars)):
        raise refuse("params.chars lists strings whose characters the font is to carry")
    refuse_overwrite(call, "out/font.fnt", "out/font.png", "out/font.json")
    return _run("python.gfx", "font_msdf", call)


#: ``sprite.tilemap``'s tile pictures a call (``worker/game_assets.TILES_MAX``).
TILES_MAX = 1024


def sprite_tilemap_command(call: Any) -> list[str]:
    """``sprite.tilemap`` through ``tool_run.py sprite_tilemap`` on the gfx interpreter (``worker/game_assets.py``)."""
    _suffix(call, "map", (".json",))
    tiles = _names(call, "tiles", 1, TILES_MAX)
    unread = [name for name in tiles if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.tiles names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    if len(set(tiles)) != len(tiles):
        raise refuse("params.tiles names a picture twice: each tile id is one picture")
    refuse_overwrite(call, "out/map.tmj", "out/tileset.png", "out/preview.png", "out/tilemap.json")
    return _run("python.gfx", "sprite_tilemap", call)


def sprite_slices_command(call: Any) -> list[str]:
    """``sprite.slices`` through ``tool_run.py sprite_slices`` on the gfx interpreter (``worker/game_assets.py``)."""
    _suffix(call, "model", (".vox",))
    refuse_overwrite(call, "out/slices.png", "out/preview.png", "out/slices.json")
    return _run("python.gfx", "sprite_slices", call)


def model_bake_command(call: Any) -> list[str]:
    """A high model baked onto a low one in the image's Blender (``worker/blender_bake.py`` through
    ``tool_run.py model_bake``). At least one map is asked for, and the low model differs from the high."""
    high = _suffix(call, "high", RIG_SUFFIXES)
    if call.params.get("low") is not None:
        if _suffix(call, "low", RIG_SUFFIXES) == high:
            raise refuse("params.high and params.low are two different files")
        if call.params.get("target_faces") is not None:
            raise refuse("params.target_faces retopologises the high model when no low is given: send one or the other")
    if not any(call.params.get(m, d) for m, d in (("normal", True), ("ao", True), ("diffuse", False))):
        raise refuse("ask for at least one map: normal, ao or diffuse")
    tool(call, "blender")
    return _run("python", "model_bake", call)


def scene_room_command(call: Any) -> list[str]:
    """``scene.room`` through ``tool_run.py scene_room`` on the gfx interpreter (``worker/procgen.py``)."""
    _suffix(call, "plan", (".json",))
    refuse_overwrite(call, "out/room.glb", "out/room.json")
    return _run("python.gfx", "scene_room", call)


def scene_terrain_command(call: Any) -> list[str]:
    """``scene.terrain`` through ``tool_run.py scene_terrain`` on the gfx interpreter (``worker/procgen.py``)."""
    if call.params.get("dem") is not None:
        _suffix(call, "dem", (".tif", ".tiff", ".mbtiles", ".zip"))
    if call.params.get("imagery") is not None:
        _suffix(call, "imagery", (".tif", ".tiff", ".mbtiles", ".zip"))
    if call.params.get("points") is not None:
        _suffix(call, "points", (".json",))
    refuse_overwrite(call, "out/terrain.glb", "out/height.png", "out/scatter.json", "out/terrain.json", "out/drape.png")
    return _run("python.gfx", "scene_terrain", call)


def scene_blocks_command(call: Any) -> list[str]:
    """``scene.blocks`` through ``tool_run.py scene_blocks`` on the gfx interpreter (``worker/procgen.py``)."""
    _suffix(call, "grid", (".json",))
    refuse_overwrite(call, "out/blocks.glb", "out/blocks.json")
    return _run("python.gfx", "scene_blocks", call)


def measure_grain_command(call: Any) -> list[str]:
    """``measure.grain`` through ``tool_run.py measure_grain`` on the gfx interpreter with FFmpeg
    (``worker/look_tools.py``)."""
    _suffix(call, "video", (*CAMERA_SOLVE_VIDEOS, *SHEET_SUFFIXES))
    tool(call, "ffmpeg")
    refuse_overwrite(call, "out/grain.json")
    return _run("python.gfx", "measure_grain", call)


def image_streamlines_command(call: Any) -> list[str]:
    """``image.streamlines`` through ``tool_run.py image_streamlines`` on the gfx interpreter (``worker/look_tools.py``)."""
    _suffix(call, "image", SHEET_SUFFIXES)
    if call.params.get("field") is not None:
        _suffix(call, "field", (".npz",))
    refuse_overwrite(call, "out/lines.svg", "out/lines.png", "out/lines.json")
    return _run("python.gfx", "image_streamlines", call)


def color_film_lut_command(call: Any) -> list[str]:
    """``color.film_lut`` through ``tool_run.py film_lut`` on the film LUT interpreter (``worker/film_lut.py``)."""
    refuse_overwrite(call, "out/film.cube", "out/film.json")
    return _run("python.filmlut", "film_lut", call)


def image_qrcode_command(call: Any) -> list[str]:
    """``image.qrcode`` through ``tool_run.py image_qrcode`` on the gfx interpreter (``worker/qr_code.py``)."""
    refuse_overwrite(call, "out/qr", "out/qr.json")
    return _run("python.gfx", "image_qrcode", call)


def image_torn_edge_command(call: Any) -> list[str]:
    """``image.torn_edge`` through ``tool_run.py image_torn_edge`` on the gfx interpreter (``worker/look_tools.py``)."""
    _suffix(call, "image", SHEET_SUFFIXES)
    refuse_overwrite(call, "out/torn.png", "out/torn.json")
    return _run("python.gfx", "image_torn_edge", call)


def puppet_export_command(call: Any) -> list[str]:
    """``puppet.export`` through ``tool_run.py puppet_export`` on the gfx interpreter (``worker/puppet_export.py``)."""
    _suffix(call, "rig", (".json",))
    if call.params.get("curves") is not None:
        _suffix(call, "curves", (".jsonl",))
    refuse_overwrite(call, "out/skeleton_ske.json", "out/animation.json", "out/export.json")
    return _run("python.gfx", "puppet_export", call)


def mesh_skin_transfer_command(call: Any) -> list[str]:
    """``mesh.skin_transfer`` through ``tool_run.py mesh_skin_transfer`` on the gfx interpreter
    (``worker/skin_transfer.py``)."""
    _suffix(call, "source", (".json",))
    _suffix(call, "target", (".json",))
    refuse_overwrite(call, "out/weights.json", "out/transfer.json")
    return _run("python.gfx", "mesh_skin_transfer", call)


def svg_morph_command(call: Any) -> list[str]:
    """``svg.morph`` through ``tool_run.py svg_morph`` on the gfx interpreter (``worker/svg_morph.py``)."""
    _suffix(call, "from", (".svg",))
    if call.params.get("to") is not None:
        _suffix(call, "to", (".svg",))
    refuse_overwrite(call, "out/flat_from.svg", "out/flat_to.svg", "out/morph.mp4", "out/report.json")
    return _run("python.gfx", "svg_morph", call)


def liquid_surface_command(call: Any) -> list[str]:
    """``liquid.surface`` through ``tool_run.py liquid_surface`` on the vision interpreter, which carries scikit-image
    (``worker/liquid_surface.py``)."""
    _suffix(call, "particles", (".npz", ".csv"))
    refuse_overwrite(call, "out/liquid.json")
    return _run("python.vision", "liquid_surface", call)


def lineart_svg_command(call: Any) -> list[str]:
    """A scene's Line Art exported as SVG in the image's Blender (``worker/blender_lineart.py`` through
    ``tool_run.py lineart_svg``)."""
    _suffix(call, "blend", (".blend",))
    tool(call, "blender")
    refuse_overwrite(call, "out/lines.svg")
    return _run("python", "lineart_svg", call)


def rigid_drop_command(call: Any) -> list[str]:
    """Pieces dropped in Blender's rigid body world (``worker/blender_rigid_drop.py`` through ``tool_run.py
    rigid_drop``)."""
    for name in call.params.get("pieces") or ():
        if not isinstance(name, str) or "." + name.rsplit(".", 1)[-1].lower() not in (".obj", ".glb", ".gltf", ".fbx", ".blend"):
            raise refuse("params.pieces names .obj, .glb, .gltf, .fbx or .blend files among the call's inputs")
    tool(call, "blender")
    refuse_overwrite(call, "out/drop.glb", "out/tracks.json")
    return _run("python", "rigid_drop", call)


def volume_vdb_command(call: Any) -> list[str]:
    """Numpy grids to OpenVDB and a .blend (``worker/blender_volume.py`` through ``tool_run.py volume_vdb``)."""
    _suffix(call, "grids", (".npz",))
    if "origin" in call.params and len(call.params["origin"]) != 3:
        raise refuse("params.origin is three numbers: the grid's lowest corner in metres")
    tool(call, "blender")
    refuse_overwrite(call, "out/volume.blend")
    return _run("python", "volume_vdb", call)


def planar_track_command(call: Any) -> list[str]:
    """``video.planar_track`` through ``tool_run.py planar_track`` on ``python.vision``, which carries OpenCV
    (``worker/planar_track.py``). The quad's form is refused here; whether it lies in the frame, on the worker."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    quad = call.params.get("quad")
    if not isinstance(quad, list) or len(quad) != 4 or not all(
            isinstance(c, str) and re.fullmatch(r"-?\d+(\.\d+)?,-?\d+(\.\d+)?", c) for c in quad):
        raise refuse("params.quad is four corners, each 'x,y' in pixels, clockwise from the top left")
    refuse_overwrite(call, "out/track.json", "out/check.png")
    return _run("python.vision", "planar_track", call)


def corner_pin_command(call: Any) -> list[str]:
    """``video.corner_pin`` through ``tool_run.py corner_pin`` on ``python.vision`` (``worker/planar_track.py``): a
    picture or a clip laid on the surface ``video.planar_track`` followed."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    _suffix(call, "track", (".json",))
    _suffix(call, "insert", (*CAMERA_SOLVE_VIDEOS, ".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"))
    refuse_overwrite(call, "out/pinned.mp4", "out/pinned.webm", "out/pin.json", "out/check.png")
    return _run("python.vision", "corner_pin", call)


#: What ``video.camera_solve`` reads: a clip FFmpeg decodes, or pictures it reads one by one.
CAMERA_SOLVE_VIDEOS = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi", ".mxf")
CAMERA_SOLVE_PICTURES = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".webp")


def camera_solve_command(call: Any) -> list[str]:
    """A plate's camera solved from its frames (``worker/camera_solve.py`` through ``tool_run.py video_camera_solve`` on the
    image's plain Python, with AliceVision, FFmpeg and Blender): one clip in ``params.video``, or pictures in order in
    ``params.frames``."""
    names = input_names(call)
    video, frames = call.params.get("video"), call.params.get("frames")
    if (video is None) == (frames is None):
        raise refuse("name one of params.video (a clip) or params.frames (the pictures, in order)")
    if video is not None:
        _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    elif not 8 <= len(frames) or not all(isinstance(f, str) and f in names and not f.startswith("-")
                                         and f.lower().endswith(CAMERA_SOLVE_PICTURES) for f in frames):
        raise refuse("params.frames lists at least 8 of the call's pictures (.png, .jpg, .tif, .exr or .webp), in order")
    for name in ("alicevision", "ffmpeg", "ffprobe", "blender"):
        tool(call, name)
    return _run("python", "video_camera_solve", call)


# -- Real2Sim: a filmed room as a reference world, and the AHa-3D loop that fits a Blender scene to it ---------------
# (worker/real2sim.py in the tool interpreter, with Open3D, scikit-image and OpenEXR: wave two's group real2sim)

REAL2SIM_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "real2sim.py")
REAL2SIM_FRAMES_MAX = 32
REAL2SIM_PICTURES = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp")
REAL2SIM_MESHES = (".ply", ".obj", ".stl", ".off", ".glb", ".gltf")
REAL2SIM_LIGHTS_MAX = 16


def _real2sim(call: Any, verb: str) -> list[str]:
    return [tool(call, "python.vision"), "-I", REAL2SIM_RUN, verb, _spec(call)]


def real2sim_reconstruct_command(call: Any) -> list[str]:
    """The reference world from a camera solve, the pictures of some solved frames and image.geometry's metric depth
    of each, in the same order (``indices``: each picture's frame index in the solve)."""
    _suffix(call, "cameras", (".json",))
    _suffix(call, "points", (".ply",))
    frames = _names(call, "frames", 2, REAL2SIM_FRAMES_MAX)
    geometry = _names(call, "geometry", 2, REAL2SIM_FRAMES_MAX)
    indices = call.params.get("indices") or []
    if not len(frames) == len(geometry) == len(indices):
        raise refuse("params.frames, params.geometry and params.indices are one list each, in the same order: a picture, "
                     "image.geometry's out/geometry.npz of it, and its frame index in the camera solve")
    if len(set(frames)) != len(frames) or len(set(indices)) != len(indices):
        raise refuse("params.frames and params.indices name each picture and frame once")
    if not all(f.lower().endswith(REAL2SIM_PICTURES) for f in frames) or not all(g.endswith(".npz") for g in geometry):
        raise refuse(f"params.frames are pictures ({', '.join(REAL2SIM_PICTURES)}) and params.geometry .npz files")
    if call.params.get("objects") is not None:
        _suffix(call, "objects", (".json",))
    return _real2sim(call, "reconstruct")


def measure_xray_command(call: Any) -> list[str]:
    _suffix(call, "world", (".json",))
    _suffix(call, "passes", (".json",))
    refuse_overwrite(call, "out/queue.json", "out/metrics.json")
    return _real2sim(call, "xray")


REAL2SIM_MJCF_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "real2sim_mjcf.py")


def real2sim_mjcf_command(call: Any) -> list[str]:
    """Parts and their captured states assembled into one MJCF scene (``worker/real2sim_mjcf.py``, vision Python)."""
    _suffix(call, "scene", (".json",))
    for name in _names(call, "parts", 1, 32):
        if not name.lower().endswith((".obj", ".ply")):
            raise refuse("params.parts lists .obj or .ply part files")
    return [tool(call, "python.vision"), "-I", REAL2SIM_MJCF_RUN, "assemble", _spec(call)]


def real2sim_fit_pose_command(call: Any) -> list[str]:
    _suffix(call, "mesh", REAL2SIM_MESHES)
    _suffix(call, "reference", (".ply",))
    return _real2sim(call, "fit_pose")


def real2sim_fit_light_command(call: Any) -> list[str]:
    _suffix(call, "reference", (".exr", ".png", ".tif", ".tiff"))
    basis = _names(call, "basis", 1, REAL2SIM_LIGHTS_MAX)
    lights = call.params.get("lights") or []
    if len(lights) != len(basis) or len(set(lights)) != len(lights) \
            or not all(isinstance(n, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", n) for n in lights):
        raise refuse("params.lights names each render in params.basis, in order, once each: letters, digits, . - _")
    if not all(b.lower().endswith(".exr") for b in basis):
        raise refuse("params.basis are linear OpenEXR renders, one light alone in each")
    if call.params.get("ambient") is not None:
        _suffix(call, "ambient", (".exr",))
    if call.params.get("mask") is not None:
        _suffix(call, "mask", (".png",))
    return _real2sim(call, "fit_light")


def pixel_clean_command(call: Any) -> list[str]:
    """``image.pixel_clean`` through ``tool_run.py pixel_clean`` on the gfx interpreter (Pillow decodes, node runs
    ``worker/pixel_clean.mjs``). The pictures' names and the palette's colours are refused here."""
    frames = _names(call, "frames", 1, PIXEL_FRAMES_MAX)
    unread = [name for name in frames if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.frames names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    palette = call.params.get("palette")
    if palette is not None:
        if not 2 <= len(palette) <= 256 or not all(isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c)
                                                    for c in palette):
            raise refuse("params.palette lists 2 to 256 colours, each #rrggbb")
        if call.params.get("colors") is not None:
            raise refuse("params.colors and params.palette both set the colours: name one")
    if call.params.get("cells") is not None and call.params.get("mode") != "convert":
        raise refuse("params.cells is mode convert's width in cells; recover finds the size itself")
    return _run("python.gfx", "pixel_clean", call)


def puppet_command(call: Any) -> list[str]:
    """A 2D cut-out puppet drawn from its rig and drivers (``worker/puppet.py`` through ``tool_run.py puppet_render``
    on ``python.gfx``, for Pillow and numpy)."""
    _suffix(call, "rig", (".json",))
    if "curves" in call.params:
        _suffix(call, "curves", (".jsonl",))
    if "motion" in call.params:
        _suffix(call, "motion", (".json", ".bvh"))
    if "face" in call.params:
        _suffix(call, "face", (".json",))
    if "audio" in call.params:
        one_input(call, "audio")
    return _run("python.gfx", "puppet_render", call)


def speaker_match_command(call: Any) -> list[str]:
    one_input(call, "subject")
    one_input(call, "reference")
    return _run("python.ml", "speaker_match", call)


# -- directed dialogue (worker/voice_direction.py) ------------------------------------------------------------------

def line_check_command(call: Any) -> list[str]:
    """A rendered line heard back and scored against its script, on the system Python with whisper.cpp."""
    one_input(call, "audio")
    _suffix(call, "script", (".json",))
    if "plan" in call.params:
        _suffix(call, "plan", (".json",))
    tool(call, "whisper")
    refuse_overwrite(call, "out/check.json", "out/metrics.json")
    return _run("python", "line_check", call)


def dialogue_time_command(call: Any) -> list[str]:
    """A scene's takes placed by their turn timing and read back with Silero VAD, in the ML venv."""
    _suffix(call, "turns", (".json",))
    if len(input_names(call)) < 3:
        raise refuse("name the turns file and at least two takes among the call's inputs")
    refuse_overwrite(call, "out/scene.wav", "out/timing.json", "out/metrics.json")
    return _run("python.ml", "dialogue_time", call)


def voice_consistency_command(call: Any) -> list[str]:
    """Each character's takes compared by SpeechBrain's ECAPA-TDNN, in the ML venv."""
    takes, speakers = _names(call, "takes", 2, 32), call.params.get("speakers")
    if not isinstance(speakers, list) or len(speakers) != len(takes) \
            or not all(isinstance(s, str) and 1 <= len(s) <= 64 for s in speakers):
        raise refuse("params.speakers names the character of each take, in the order of params.takes")
    refuse_overwrite(call, "out/metrics.json")
    return _run("python.ml", "voice_consistency", call)


def adr_command(call: Any) -> list[str]:
    """One line replaced in a mix or a video's sound, fitted to the old line and read back on the face, in the tool
    venv (NumPy, MediaPipe)."""
    one_input(call, "mix")
    one_input(call, "line")
    for key in ("guide", "bed"):
        if key in call.params:
            one_input(call, key)
    if float(call.params["end_s"]) <= float(call.params["start_s"]):
        raise refuse("params.end_s is after params.start_s")
    refuse_overwrite(call, "out/mix.wav", "out/adr.mp4", "out/adr.mkv", "out/report.json", "out/metrics.json")
    return _run("python.vision", "adr", call)


def depth_command(call: Any) -> list[str]:
    one_input(call, "video")
    return _run("python.ml", "depth", call)


def depth_layers_command(call: Any) -> list[str]:
    """``media_match.py depth_layers`` in the ML venv: depth bands of one picture, each a layer."""
    one_input(call, "image")
    one_input(call, "depth", required=False)
    refuse_overwrite(call, "out/depth.png", "out/report.json")
    return _run("python.ml", "depth_layers", call)


def camera_move_command(call: Any) -> list[str]:
    """``still_move.py`` in the ML venv: one still, a camera that moves before it."""
    one_input(call, "image")
    one_input(call, "depth", required=False)
    refuse_overwrite(call, "out/move.mp4", "out/move.webm", "out/depth.png", "out/behind.png", "out/report.json")
    if round(call.params.get("seconds", 3) * call.params.get("fps", 30)) > 450:
        raise refuse("seconds times fps is at most 450 frames")
    return _run("python.ml", "camera_move", call)


def inpaint_command(call: Any) -> list[str]:
    one_input(call, "image")
    one_input(call, "mask")
    return _run("python.ml", "inpaint", call)


WATERMARK_PICTURES = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")


def watermark_command(call: Any) -> list[str]:
    """``image.watermark``: TrustMark's invisible mark (``tool_run.py watermark`` -> ``watermark.py embed``), on CPU."""
    _suffix(call, "image", WATERMARK_PICTURES)
    refuse_overwrite(call, "out/marked.png", "out/marked.jpg", "out/marked.webp", "out/watermark.json")
    return _run("python.ml", "watermark", call)


def watermark_read_command(call: Any) -> list[str]:
    """``image.watermark_read``: the mark read back (``watermark.py read_mark``), on CPU."""
    _suffix(call, "image", WATERMARK_PICTURES)
    refuse_overwrite(call, "out/watermark.json")
    return _run("python.ml", "watermark_read", call)


def remove_background_clip_command(call: Any) -> list[str]:
    """rembg's matte through a clip, steadied over time (``video_region_fix.py remove_background`` through
    ``tool_run.py remove_background_clip``), from the image's models folder, on CPU."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    refuse_overwrite(call, "out/matte.mp4", "out/matte.webm", "out/cutout.mp4", "out/cutout.webm", "out/report.json")
    return _run("python.ml", "remove_background_clip", call)


def inpaint_clip_command(call: Any) -> list[str]:
    """What a mask marks removed through a clip (``video_region_fix.py inpaint`` through ``tool_run.py
    inpaint_clip``), with LaMa from the image's models folder, on CPU."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    one_input(call, "mask")
    refuse_overwrite(call, "out/removed.mp4", "out/removed.webm", "out/report.json")
    return _run("python.ml", "inpaint_clip", call)


# -- the ML set: audio.speak, video.lip_sync, video.portrait_animate, video.grade_match, video.relight,
# video.interpolate, video.upscale, face.from_audio, image.geometry, image.lift_to_splat and video.mocap -------------

#: The in-image runner of the ML set: the file beside this one.
ML_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ml_media.py")


def _ml(verb: str, call: Any, *more: str) -> list[str]:
    """``ml_media.py <verb>`` in the ML set's interpreter, with the paths it needs and the image's default video."""
    tools = carried(call)["tools"]
    if not tools.get("python.mlg"):
        raise refuse(ML_SET_ABSENT, "NOT_IN_IMAGE")
    if "video" in call.params:
        one_input(call, "video")
    spec = _spec(call, tools={name: tool(call, name) for name in ("ffmpeg", "ffprobe", "models", *more)},
                 codec=default_video_codec(carried(call)))
    return [tools["python.mlg"], "-I", ML_RUN, verb, spec]


def speak_command(call: Any) -> list[str]:
    _suffix(call, "script", (".json",))
    return _ml("speak", call)


def speak_cpu_command(call: Any) -> list[str]:
    """``audio.speak.cpu``: Kokoro-82M in its own venv (``tool_run.py speak_kokoro`` runs ``worker/kokoro_speak.py``)."""
    _suffix(call, "script", (".json",))
    refuse_overwrite(call, "out/report.json")
    return _run("python", "speak_kokoro", call)


def direct_command(call: Any) -> list[str]:
    """A direction performed word by word on Qwen3-TTS and heard back with whisper.cpp (``ml_media.py direct``)."""
    _suffix(call, "script", (".json",))
    return _ml("direct", call, "whisper")


def lip_sync_command(call: Any) -> list[str]:
    one_input(call, "audio")
    _suffix(call, "consent", (".json",))
    return _ml("lip_sync", call)


#: ``worker/lip_sync_sharp.py`` and the image tool that names LatentSync's code folder (``lip_sync_sharp.CODE_TOOL``).
LIP_SYNC_SHARP_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lip_sync_sharp.py")
LIP_SYNC_SHARP_ABSENT = ("this engine's image has no LatentSync code folder (tool \"latentsync\"): the sharp route runs "
                         "only on a hosted GPU worker whose image carries it; use video.lip_sync, or see docs/sharp-lip-sync.md")


def lip_sync_sharp_command(call: Any) -> list[str]:
    """A filmed mouth redrawn at 512 pixels (``lip_sync_sharp.py``, in the ML set's interpreter). Its weights are not
    in the image: the module asks for them by set name and refuses ``WEIGHTS_NOT_MIRRORED:latentsync-1.6``."""
    tools = carried(call)["tools"]
    if not tools.get("python.mlg"):
        raise refuse(ML_SET_ABSENT, "NOT_IN_IMAGE")
    if not tools.get("latentsync"):
        raise refuse(LIP_SYNC_SHARP_ABSENT, "NOT_IN_IMAGE")
    one_input(call, "video")
    one_input(call, "audio")
    _suffix(call, "consent", (".json",))
    one_input(call, "transcript", required=False)
    spec = _spec(call, tools={name: tool(call, name) for name in ("ffmpeg", "ffprobe", "models", "latentsync")},
                 codec=default_video_codec(carried(call)))
    return [tools["python.mlg"], "-I", LIP_SYNC_SHARP_RUN, spec]


def portrait_animate_command(call: Any) -> list[str]:
    """A still face driven by a performance clip (``ml_media.py portrait_animate``): LivePortrait's code, its human
    parts only, from the ``liveportrait`` folder."""
    one_input(call, "source")
    one_input(call, "driving")
    _suffix(call, "consent", (".json",))
    return _ml("portrait_animate", call, "liveportrait")


#: ``worker/video_region_fix.py``: the whole-clip fixes, run as their own script in the ML set's interpreter.
REGION_FIX_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video_region_fix.py")


def _region_fix(verb: str, call: Any, name: str) -> list[str]:
    command = _ml(verb, call)
    refuse_overwrite(call, f"out/{name}.mp4", f"out/{name}.webm", "out/report.json")
    return [command[0], "-I", REGION_FIX_RUN, verb, command[4]]


def face_swap_command(call: Any) -> list[str]:
    """The person's own face put on a clip's face, on every frame (``video_region_fix.py face_swap``)."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    _suffix(call, "face", (".png", ".jpg", ".jpeg", ".webp"))
    _suffix(call, "consent", (".json",))
    return _region_fix("face_swap", call, "swapped")


def hand_repair_command(call: Any) -> list[str]:
    """The hands that fail the hand check repaired on their frames (``video_region_fix.py hand_repair``)."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    return _region_fix("hand_repair", call, "repaired")


RESTORE_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video_restore.py")


def _restore(verb: str, call: Any, name: str) -> list[str]:
    command = _ml(verb, call)
    refuse_overwrite(call, f"out/{name}.mp4", f"out/{name}.webm", "out/report.json")
    return [command[0], "-I", RESTORE_RUN, verb, command[4]]


def face_restore_command(call: Any) -> list[str]:
    """A soft face restored on every frame (``video_restore.py face_restore``); a call without its consent record is
    refused here, before any machine."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    _suffix(call, "consent", (".json",))
    if "matte" in call.params:
        _suffix(call, "matte", CAMERA_SOLVE_VIDEOS)
    return _restore("face_restore", call, "restored")


def matte_refine_command(call: Any) -> list[str]:
    """A clip's hard matte made soft at its edges (``video_restore.py matte_refine``)."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    _suffix(call, "matte", CAMERA_SOLVE_VIDEOS)
    return _restore("matte_refine", call, "soft_matte")


def grade_match_command(call: Any) -> list[str]:
    one_input(call, "reference")
    return _ml("grade_match", call)


def relight_command(call: Any) -> list[str]:
    colour = [c for c in ("red", "green", "blue") if c in call.params]
    if colour and "kelvin" in call.params:
        raise refuse("name the light by kelvin or by red, green and blue, not both")
    if colour and len(colour) < 3:
        raise refuse("a light's colour is red, green and blue together")
    return _ml("relight", call)


def interpolate_command(call: Any) -> list[str]:
    return _ml("interpolate", call)


def upscale_command(call: Any) -> list[str]:
    height, asked = int(call.params.get("height", 1080)), call.params.get("max_frames")
    most = min(600, int(600 * (1080 / height) ** 2))   # about 5 s a 1080p frame on an L4, in step with the pixels
    if asked is not None and asked > most or asked is None and height > 1700:
        raise refuse(f"at height {height} a call upscales at most {most} frames: name max_frames and cut the shot")
    return _ml("upscale", call, "seedvr2")


def geometry_command(call: Any) -> list[str]:
    one_input(call, "image")
    return _ml("geometry", call, "da3")


def mocap_command(call: Any) -> list[str]:
    """A filmed body as a skeleton's motion with MoCapAnything V2, checked, and optionally put on a figure
    (``ml_media.py mocap``, ``mocap.py``)."""
    if "figure" in call.params:
        _suffix(call, "figure", (".blend",))
    elif "options" in call.params:
        raise refuse("options is motion.retarget's options file for the figure: name figure with it")
    if "options" in call.params:
        _suffix(call, "options", (".json",))
    return _ml("mocap", call, "mocap", "blender")


def lift_to_splat_command(call: Any) -> list[str]:
    """A still and its depth as splats (``ml_media.py lift_to_splat``): image.geometry's file, or Depth Anything V2
    Small with the caller's scale and field of view; an equirectangular panorama is refused before any machine runs."""
    p = call.params
    one_input(call, "image")
    if p.get("projection") == "equirect":
        raise refuse("an equirectangular panorama has no depth here: image.geometry and Depth Anything read perspective "
                     "pictures only", "EQUIRECT_DEPTH_UNAVAILABLE")
    if "geometry" in p:
        _suffix(call, "geometry", (".npz",))
        if "depth_scale" in p or "fov_x_deg" in p:
            raise refuse("image.geometry's file carries the depth's scale and the camera: name geometry, or depth_scale "
                         "and fov_x_deg, not both")
    elif "depth_scale" not in p or "fov_x_deg" not in p:
        raise refuse("without params.geometry (image.geometry's out/geometry.npz) the depth has no scale or camera: name "
                     "depth_scale and fov_x_deg")
    return _ml("lift_to_splat", call)


def from_audio_command(call: Any) -> list[str]:
    one_input(call, "audio")
    if "emotion" in call.params:
        _suffix(call, "emotion", (".json",))
    return _ml("from_audio", call)


# -- physics: physics.batch (MuJoCo Warp on a GPU), physics.run (MuJoCo C) and physics.measure ----------------------

#: The in-image runner of the physics ops: the file beside this one.
PHYSICS_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "physics.py")
#: ``physics.py``'s ``MEASURES``, ``*_ROWS_MAX`` and ``*_WORK_MAX``, copied: that file imports NumPy, which the engine
#: that builds a command need not have (the contract test checks each copy).
PHYSICS_MEASURES = ("upright", "displacement", "energy", "penetration", "contacts", "strain", "limits", "speed")
#: ``physics.py``'s ``FRAME_CAMERAS_MAX`` and ``FRAME_SIZE_MAX``, copied (that file runs in the op's interpreter).
PHYSICS_FRAME_CAMERAS_MAX, PHYSICS_FRAME_SIZE_MAX = 4, (1280, 1024)
PHYSICS_BOUNDS = {"batch": (65_536, 40_000_000), "step": (256, 20_000_000)}


def _physics(verb: str, call: Any, python: str) -> list[str]:
    """``physics.py <verb>`` in ``python``, after the checks that need no model: the inputs' kinds, the measures'
    names, and the rows and steps bounds (``physics.py``'s ``*_ROWS_MAX`` and ``*_WORK_MAX``)."""
    _suffix(call, "model", (".xml",))
    if "policy" in call.params or "weights" in call.params:
        if "policy" not in call.params or "weights" not in call.params:
            raise refuse("params.policy (a policy.json) and params.weights (its weights.npz) go together")
        _suffix(call, "policy", (".json",))
        _suffix(call, "weights", (".npz",))
    unknown = sorted(set(call.params.get("measures") or ()) - set(PHYSICS_MEASURES))
    if unknown:
        raise refuse(f"params.measures names {', '.join(unknown)}; the measures are {', '.join(PHYSICS_MEASURES)}")
    framing = [k for k in ("frame_row", "cameras", "frame_size") if k in call.params]
    if framing and "frames" not in call.params:
        raise refuse(f"params.{framing[0]} shapes the verification frames: name params.frames too")
    cameras = call.params.get("cameras") or []
    if len(cameras) > PHYSICS_FRAME_CAMERAS_MAX or len(set(cameras)) != len(cameras):
        raise refuse(f"params.cameras names at most {PHYSICS_FRAME_CAMERAS_MAX} different cameras")
    size = call.params.get("frame_size")
    if size is not None and (len(size) != 2 or any(v != int(v) or v > m for v, m in zip(size, PHYSICS_FRAME_SIZE_MAX))):
        raise refuse(f"params.frame_size is [width, height] in whole pixels, at most {PHYSICS_FRAME_SIZE_MAX[0]} by "
                     f"{PHYSICS_FRAME_SIZE_MAX[1]}")
    if verb == "measure":
        _suffix(call, "trace", (".npz",))
        return [python, "-I", PHYSICS_RUN, verb, _spec(call)]
    if "rows" in call.params:
        _suffix(call, "rows", (".json",))
        if "count" in call.params:
            raise refuse("name the rows by a rows input or by count, not both")
    if "kernel_cache" in call.params:
        _suffix(call, "kernel_cache", (".tar",))
    steps, stride = int(call.params["steps"]), call.params.get("stride")
    if stride is not None and stride > steps:
        raise refuse("params.stride is at most params.steps")
    rows_max, work_max = PHYSICS_BOUNDS[verb]
    count = int(call.params.get("count", 1))
    if count > rows_max:
        raise refuse(f"params.count is at most {rows_max} on this op")
    if "rows" not in call.params and count * steps > work_max:
        raise refuse(f"count x steps is at most {work_max:,} a call: split the rows over calls started together")
    return [python, "-I", PHYSICS_RUN, verb, _spec(call)]


def _gpu_python(call: Any, op: str, key: str | None = None) -> str:
    """The GPU interpreter ``op`` runs in, or a refusal ``NOT_IN_IMAGE`` with ``ops.GPU_SET_OPS``'s reason."""
    from ..ops import GPU_SET_OPS  # noqa: PLC0415 - ops imports this module lazily, so this import is not circular
    wanted, why = GPU_SET_OPS[op]
    python = carried(call)["tools"].get(key or wanted)
    if not python:
        raise refuse(why, "NOT_IN_IMAGE")
    return python


#: The in-image runner of ``splat.train``, beside this file, and what it reads.
SPLAT_TRAIN_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "splat_train.py")
SPLAT_TRAIN_PICTURES = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".webp")
#: ``splat_train.py``'s ``FRAMES_MIN`` and ``FRAMES_MAX``, copied (that file imports nothing heavy at the top, but the
#: builder stays free of the runner; the contract test checks the copy).
SPLAT_TRAIN_FRAMES = (8, 600)


def splat_train_command(call: Any) -> list[str]:
    """A scene's splats trained by Brush from a camera solve (``worker/splat_train.py train`` in the ML interpreter,
    with Brush on the GPU image): ``cameras`` is video.camera_solve's ``cameras.json``, with its pictures in ``frames``
    (in the solve's order) or its clip in ``video``; ``points`` its ``points.ply`` as the start."""
    names = input_names(call)
    p = call.params
    brush = _gpu_python(call, "splat.train")
    python = carried(call)["tools"].get("python.mlg")
    if not python:
        raise refuse(ML_SET_ABSENT, "NOT_IN_IMAGE")
    _suffix(call, "cameras", (".json",))
    if "points" in p:
        _suffix(call, "points", (".ply",))
    video, frames = p.get("video"), p.get("frames")
    if (video is None) == (frames is None):
        raise refuse("name one of params.frames (the pictures video.camera_solve read, in its order) or params.video "
                     "(the clip it read)")
    if video is not None:
        _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    elif not (SPLAT_TRAIN_FRAMES[0] <= len(frames) <= SPLAT_TRAIN_FRAMES[1]
              and all(isinstance(f, str) and f in names and not f.startswith("-")
                      and f.lower().endswith(SPLAT_TRAIN_PICTURES) for f in frames)):
        raise refuse(f"params.frames lists {SPLAT_TRAIN_FRAMES[0]} to {SPLAT_TRAIN_FRAMES[1]} of the call's pictures "
                     "(.png, .jpg, .tif, .exr or .webp), in the order video.camera_solve read them")
    spec = _spec(call, tools={"brush": brush, "ffmpeg": tool(call, "ffmpeg")})
    return [python, "-I", SPLAT_TRAIN_RUN, "train", spec]


def physics_batch_command(call: Any) -> list[str]:
    return _physics("batch", call, _gpu_python(call, "physics.batch"))


def physics_run_command(call: Any) -> list[str]:
    return _physics("step", call, tool(call, "python.gfx"))


def physics_measure_command(call: Any) -> list[str]:
    return _physics("measure", call, tool(call, "python.gfx"))


def env_rollout_command(call: Any) -> list[str]:
    """``env.rollout`` through ``tool_run.py env_rollout`` on the gfx interpreter (MuJoCo; ``worker/env_rollout.py``)."""
    _suffix(call, "package", (".zip",))
    policy = _suffix(call, "policy", (".py", ".npz", ".json"))
    if "weights" in call.params:
        _suffix(call, "weights", (".npz",))
        if not policy.lower().endswith(".json"):
            raise refuse("params.weights is the weights.npz of a policy.json: give that as params.policy")
    if "randomize" in call.params:
        _suffix(call, "randomize", (".json",))
    if "episodes" in call.params and "count" in call.params:
        raise refuse("params.episodes names rows of the package's frozen list and params.count draws new resets: give one")
    if "seed" in call.params and "count" not in call.params:
        raise refuse("params.seed seeds the resets params.count draws: name params.count too")
    rows = call.params.get("episodes")
    if rows is not None and (not rows or any(row != int(row) for row in rows)):
        raise refuse("params.episodes is a list of whole row numbers of the frozen list, at least one")
    refuse_overwrite(call, "out/metrics.json", "out/rollouts.npz", "out/report.json",
                     *(("out/poses.json",) if call.params.get("poses") else ()))
    return _run("python.gfx", "env_rollout", call)


def policy_train_command(call: Any) -> list[str]:
    """``policy.train`` through ``tool_run.py policy_train`` on the gfx interpreter (MuJoCo; ``worker/policy_train.py``)."""
    _suffix(call, "package", (".zip",))
    method = call.params.get("method", "clone")
    mine = {"clone": ("episodes", "epochs", "only_success"), "search": ("iterations", "directions", "top", "resets", "step_size", "noise")}
    for other in (m for m in mine if m != method):
        wrong = [key for key in mine[other] if key in call.params]
        if wrong:
            raise refuse(f"params.{wrong[0]} belongs to method {other}: this call's method is {method}")
    if method == "clone":
        if "episodes" not in call.params:
            raise refuse("method clone learns from recorded episodes: give params.episodes (env.rollout's rollouts.npz)")
        _suffix(call, "episodes", (".npz",))
    if "hidden" in call.params and (call.params.get("kind", "mlp" if method == "clone" else "linear") != "mlp"
                                    or any(size != int(size) for size in call.params["hidden"])):
        raise refuse("params.hidden is the whole layer sizes of kind mlp")
    if call.params.get("top", 1) > call.params.get("directions", 8):
        raise refuse("params.top keeps the best of params.directions: 1 to directions")
    refuse_overwrite(call, "out/policy.json", "out/weights.npz", "out/training.json")
    return _run("python.gfx", "policy_train", call)


def sensor_simulate_command(call: Any) -> list[str]:
    """``sensor.simulate`` through ``tool_run.py sensor_simulate`` on the gfx interpreter (MuJoCo; ``worker/sensor_sim.py``)."""
    _suffix(call, "model", (".xml",))
    if "trace" in call.params:
        _suffix(call, "trace", (".npz",))
    elif "row" in call.params or "delay_s" in call.params:
        raise refuse("params.row and params.delay_s read a trace: name params.trace (out/rows.npz of physics.run)")
    lidar = [k for k in ("beams", "rings", "fov_deg", "vertical_fov_deg", "range_min", "range_max", "range_std") if k in call.params]
    if lidar and "lidar_site" not in call.params:
        raise refuse(f"params.{lidar[0]} shapes a lidar: name the site it scans from in params.lidar_site")
    refuse_overwrite(call, "out/sensors.npz", "out/sensors.json")
    return _run("python.gfx", "sensor_simulate", call)


def dataset_labels_command(call: Any) -> list[str]:
    """``dataset.labels`` through ``tool_run.py dataset_labels`` on the gfx interpreter (MuJoCo; ``worker/dataset_labels.py``)."""
    _suffix(call, "model", (".xml",))
    p = call.params
    if "trace" in p and "scatter" in p:
        raise refuse("params.trace reads states and params.scatter draws them: give one")
    if "trace" in p:
        _suffix(call, "trace", (".npz",))
    if "scatter" in p and len(p["scatter"]) != 5:
        raise refuse("params.scatter is [x min, y min, x max, y max, z]")
    stray = [k for k in ("take", "row") if k in p and "trace" not in p] + [k for k in ("settle_steps", "seed") if k in p and "scatter" not in p]
    if stray:
        raise refuse(f"params.{stray[0]} belongs to {'params.trace' if stray[0] in ('take', 'row') else 'params.scatter'}, which the call leaves out")
    if "size" in p and (len(p["size"]) != 2 or p["size"][1] > 480 or any(v != int(v) for v in p["size"])):
        raise refuse("params.size is [width, height] in whole pixels, at most 640 by 480")
    forms = p.get("forms")
    if forms is not None and (not forms or set(forms) - {"coco", "yolo", "bop"} or len(set(forms)) != len(forms)):
        raise refuse("params.forms lists some of coco, yolo, bop, once each")
    refuse_overwrite(call, "out/dataset.zip", "out/labels.json", "out/recipe.json")
    return _run("python.gfx", "dataset_labels", call)

def log_read_command(call: Any) -> list[str]:
    """``log.read`` through ``tool_run.py log_read`` in the tool venv (``worker/robot_logs.py``)."""
    _suffix(call, "log", (".mcap", ".bag", ".ulg"))
    refuse_overwrite(call, "out/topics.json", "out/report.json")
    return _run("python.vision", "log_read", call)


def log_write_command(call: Any) -> list[str]:
    """``log.write`` through ``tool_run.py log_write`` in the tool venv (``worker/robot_logs.py``; h5py for hdf5)."""
    _suffix(call, "record", (".npz",))
    refuse_overwrite(call, "out/log.mcap", "out/log.hdf5", "out/report.json")
    return _run("python.vision", "log_write", call)


def dataset_read_command(call: Any) -> list[str]:
    """``dataset.read`` through ``tool_run.py dataset_read`` in the tool venv (h5py and pyarrow; ``worker/robot_logs.py``)."""
    _suffix(call, "dataset", (".zip", ".hdf5", ".h5", ".npz"))
    refuse_overwrite(call, "out/rollouts.npz", "out/report.json")
    return _run("python.vision", "dataset_read", call)


def data_read_command(call: Any) -> list[str]:
    """``data.read`` through ``tool_run.py data_read`` in the tool venv (SciPy and h5py; ``worker/data_read.py``)."""
    _suffix(call, "data", (".nc", ".nc4", ".cdf", ".netcdf", ".h5", ".hdf5", ".he5", ".dcm", ".zip", ".tif", ".tiff"))
    refuse_overwrite(call, "out/arrays.npz", "out/data.json")
    return _run("python.vision", "data_read", call)


def demo_generate_command(call: Any) -> list[str]:
    """``demo.generate`` through ``tool_run.py demo_generate`` on the gfx interpreter (MuJoCo; ``worker/demo_generate.py``)."""
    _suffix(call, "package", (".zip", ".json"))
    if call.params.get("expert") == "waypoints":
        if "waypoints" not in call.params:
            raise refuse("params.expert waypoints needs params.waypoints, a .json of steps and actions")
        _suffix(call, "waypoints", (".json",))
    if "episodes" in call.params and "count" in call.params:
        raise refuse("params.episodes names rows of the package's frozen list and params.count draws new resets: give one")
    refuse_overwrite(call, "out/rollouts.npz", "out/metrics.json", "out/report.json")
    return _run("python.gfx", "demo_generate", call)


def rl_train_command(call: Any) -> list[str]:
    """``rl.train`` through ``tool_run.py rl_train`` on the gfx interpreter (MuJoCo; ``worker/policy_rl.py``)."""
    _suffix(call, "package", (".zip", ".json"))
    refuse_overwrite(call, "out/policy.json", "out/weights.npz", "out/training.json")
    return _run("python.gfx", "rl_train", call)


POLICY_EXPORT_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "policy_export.py")


def policy_export_command(call: Any) -> list[str]:
    """``policy.export``: the policy file as ONNX, checked in ONNX Runtime (``worker/policy_export.py``, ML Python)."""
    _suffix(call, "policy", (".json",))
    if "weights" in call.params:
        _suffix(call, "weights", (".npz",))
    if "observations" in call.params:
        _suffix(call, "observations", (".npz",))
        if "samples" in call.params or "seed" in call.params:
            raise refuse("params.samples and seed draw observations: give them or params.observations, not both")
    refuse_overwrite(call, "out/policy.onnx")
    return [tool(call, "python.ml"), "-I", POLICY_EXPORT_RUN, "export", _spec(call)]


def dataset_render_command(call: Any) -> list[str]:
    """``dataset.render`` through ``tool_run.py dataset_render`` on the gfx interpreter (MuJoCo's renderer; ``worker/robot_pictures.py``)."""
    given = [name for name in ("record", "points", "field") if name in call.params]
    if len(given) != 1:
        raise refuse("give one of params.record (with params.model), params.points (with params.camera) or params.field")
    for name, kinds in (("record", (".npz",)), ("points", (".npz",)), ("field", (".npz",)), ("model", (".zip", ".xml")),
                        ("camera", (".json",)), ("env", (".json",))):
        if name in call.params:
            _suffix(call, name, kinds)
    if "record" in call.params and ("model" in call.params) == ("env" in call.params):
        raise refuse("params.record pictures need params.model (the package .zip or MJCF .xml of the states) or "
                     "params.env (the render.sim_env.v1 .json whose step adapter recorded them), one of them")
    if ("points" in call.params or "env" in call.params) and "camera" not in call.params:
        raise refuse("params.points and params.env pictures need params.camera (the labels.points camera .json)")
    refuse_overwrite(call, "out/record.npz", "out/images.npz", "out/masks.npz", "out/sheet.png", "out/report.json")
    return _run("python.gfx", "dataset_render", call)


def policy_chunks_command(call: Any) -> list[str]:
    """``policy.chunks`` through ``tool_run.py policy_chunks`` on the gfx interpreter (NumPy; ``worker/robot_pictures.py``)."""
    _suffix(call, "record", (".npz",))
    refuse_overwrite(call, "out/policy.json", "out/weights.npz", "out/training.json")
    return _run("python.gfx", "policy_chunks", call)


def labels_points_command(call: Any) -> list[str]:
    """``labels.points`` through ``tool_run.py labels_points`` on the gfx interpreter (``worker/robot_tools.py``)."""
    if ("points" in call.params) == ("model" in call.params):
        raise refuse("give params.points (a points.npz) or params.model (a MuJoCo .xml) with params.states, one of them")
    if "model" in call.params:
        _suffix(call, "model", (".xml",))
        if "states" not in call.params:
            raise refuse("params.model needs params.states, the joint positions frame by frame (.npz)")
        _suffix(call, "states", (".npz",))
    else:
        _suffix(call, "points", (".npz",))
    _suffix(call, "camera", (".json",))
    grid = call.params.get("grid")
    if grid is not None and len(grid) != 5:
        raise refuse("params.grid is [x0, y0, x1, y1, cell] in metres")
    refuse_overwrite(call, "out/labels.json", "out/tracks.txt", "out/heightmap.npz", "out/report.json")
    return _run("python.gfx", "labels_points", call)


def filter_state_command(call: Any) -> list[str]:
    """``filter.state`` through ``tool_run.py filter_state`` in the tool venv (``worker/robot_tools.py``)."""
    _suffix(call, "series", (".csv",))
    refuse_overwrite(call, "out/filtered.csv", "out/report.json")
    return _run("python.vision", "filter_state", call)


def export_fmu_command(call: Any) -> list[str]:
    """``export.fmu`` through ``tool_run.py export_fmu`` in the tool venv (``worker/robot_tools.py``)."""
    _suffix(call, "model", (".json",))
    refuse_overwrite(call, "out/model.fmu", "out/reference.csv", "out/report.json")
    return _run("python.vision", "export_fmu", call)


def physics_control_command(call: Any) -> list[str]:
    """``session_mujoco.py control`` in the gfx venv: the same runner a ``physics.control`` session holds."""
    _suffix(call, "model", (".xml",))
    if "keyframe" in call.params and call.params.get("reset") is False:
        raise refuse("params.keyframe resets the state to that keyframe: leave reset out or make it true")
    framing = [k for k in ("cameras", "frame_size") if k in call.params]
    if framing and not call.params.get("frames"):
        raise refuse(f"params.{framing[0]} shapes the frame: name params.frames true too")
    cameras = call.params.get("cameras") or []
    if len(cameras) > PHYSICS_FRAME_CAMERAS_MAX or len(set(cameras)) != len(cameras):
        raise refuse(f"params.cameras names at most {PHYSICS_FRAME_CAMERAS_MAX} different cameras")
    size = call.params.get("frame_size")
    if size is not None and (len(size) != 2 or any(v != int(v) or v > m for v, m in zip(size, PHYSICS_FRAME_SIZE_MAX))):
        raise refuse(f"params.frame_size is [width, height] in whole pixels, at most {PHYSICS_FRAME_SIZE_MAX[0]} by "
                     f"{PHYSICS_FRAME_SIZE_MAX[1]}")
    p = call.params
    mode, shaped = p.get("controller"), [k for k in ("end_effector", "target", "arm", "kp", "kd", "damping", "joint_target", "target_quat", "base_velocity") if k in p]
    if mode is None and shaped:
        raise refuse(f"params.{shaped[0]} shapes a controller: name params.controller too")
    if mode == "joint_pd" and (not p.get("joint_target") or "end_effector" in p or "target" in p):
        raise refuse("params.controller joint_pd holds the motors of params.arm at params.joint_target (one joint position "
                     "each): name joint_target, and no end_effector or target")
    if mode == "base_velocity" and (len(p.get("base_velocity") or ()) != 3 or len(p.get("arm") or ()) != 3
                                    or "end_effector" in p or "target" in p):
        raise refuse("params.controller base_velocity drives params.arm (the actuators of the base's two slide joints, then "
                     "of its turning hinge) at params.base_velocity ([forward m/s, left m/s, turn rad/s] in the base's "
                     "own frame): name both, and no end_effector or target")
    if mode != "base_velocity" and "base_velocity" in p:
        raise refuse("params.base_velocity belongs to controller base_velocity")
    if "target_quat" in p and (mode not in ("ik_pose", "osc_pose") or len(p["target_quat"]) != 4):
        raise refuse("params.target_quat ([w, x, y, z], world frame) turns params.end_effector under controller ik_pose "
                     "or osc_pose")
    if mode not in (None, "joint_pd") and "joint_target" in p:
        raise refuse("params.joint_target belongs to controller joint_pd")
    if mode not in (None, "joint_pd", "base_velocity") and ("end_effector" not in p or len(p.get("target") or ()) != 3):
        raise refuse("params.controller moves params.end_effector (a site of the model) to params.target ([x, y, z] "
                     "in metres, world frame): name both")
    stray = {"ik_pose": ("kp", "kd", "mocap"), "osc_pose": ("damping", "mocap"),
             "mocap_weld": ("arm", "kp", "kd", "damping", "mocap_pose"), "joint_pd": ("damping", "mocap"),
             "base_velocity": ("kd", "damping", "mocap")}.get(mode, ())
    stray = [k for k in stray if k in p and not (k == "mocap" and "mocap_pose" in p)]
    if stray:
        raise refuse(f"params.{stray[0]} is not controller {mode}'s: leave it out")
    if ("mocap" in p) != (mode == "mocap_weld" or "mocap_pose" in p):
        raise refuse("params.mocap names the mocap body that controller mocap_weld moves or params.mocap_pose places: "
                     "name them together")
    if "mocap_pose" in p and len(p["mocap_pose"]) not in (3, 7):
        raise refuse("params.mocap_pose is [x, y, z] or [x, y, z, qw, qx, qy, qz]")
    both = sorted(set(p.get("equality_on") or ()) & set(p.get("equality_off") or ()))
    if both:
        raise refuse(f"params.equality_on and params.equality_off both name {both[0]}")
    return [tool(call, "python.gfx"), "-I", SERVE_RUNNER["physics.control"], "control", _spec(call)]


# -- chemistry on CPU: chem.run and chem.measure (worker/chem_run.py in python.chem) --------------------------------

#: ``chem_run.py``'s ``ROWS_MAX``, ``STRUCTURES`` and ``TRAJECTORIES``, copied: that file runs in the chemistry
#: interpreter (the contract test checks each copy).
CHEM_CPU_ROWS_MAX = 16
CHEM_CPU_MOLECULE_FILES = (".sdf", ".mol", ".xyz", ".extxyz", ".pdb")
CHEM_CPU_STRUCTURES = (".sdf", ".mol", ".xyz", ".extxyz", ".pdb", ".cif", ".vasp")
CHEM_CPU_TRAJECTORIES = (".extxyz", ".xyz", ".dcd")
#: A SMILES or SELFIES string: printable ASCII with no space, at most 500 characters.
CHEM_CPU_STRING = re.compile(r"[!-~]{1,500}")
CHEM_CPU_FORMS = ("smiles", "selfies", "structure", "script")
CHEM_CPU_MOLECULE_ONLY = ("engine", "charge", "conformers", "optimize", "fmax", "max_steps", "md_steps", "stride",
                      "timestep_fs", "temperature_k", "friction_per_ps")


def chem_run_command(call: Any) -> list[str]:
    """Molecules (SMILES, SELFIES or a structure file) built, relaxed and moved, or the call's chemistry script, in the
    chemistry interpreter (``worker/chem_run.py make`` through ``tool_run.py chem_run``, which refuses
    ``NOT_IN_IMAGE`` on an image without it)."""
    named = [k for k in CHEM_CPU_FORMS if k in call.params]
    if len(named) != 1:
        raise refuse("name one of params.smiles, params.selfies, params.structure or params.script")
    form = named[0]
    if form in ("smiles", "selfies"):
        values = call.params[form]
        if not 1 <= len(values) <= CHEM_CPU_ROWS_MAX or not all(CHEM_CPU_STRING.fullmatch(v) for v in values):
            raise refuse(f"params.{form} lists 1 to {CHEM_CPU_ROWS_MAX} strings of printable characters with no space, "
                         "at most 500 each")
    elif form == "structure":
        _suffix(call, "structure", CHEM_CPU_MOLECULE_FILES)
    else:
        _suffix(call, "script", (".py",))
        extra = sorted(set(call.params) & set(CHEM_CPU_MOLECULE_ONLY))
        if extra:
            raise refuse(f"params.{extra[0]} sets the built-in molecule run; a script sets its own")
    steps, stride = call.params.get("md_steps", 0), call.params.get("stride")
    if stride is not None and stride > max(steps, 1):
        raise refuse("params.stride is at most params.md_steps")
    tool(call, "python.chem")
    refuse_overwrite(call, "out/result.json", "out/report.json")
    return _run("python", "chem_run", call)


def chem_measure_command(call: Any) -> list[str]:
    """A run graded in the chemistry interpreter (``worker/chem_run.py measure`` through ``tool_run.py
    chem_measure``): ``out/metrics.json``."""
    if "structure" not in call.params and "trajectory" not in call.params:
        raise refuse("name params.structure or params.trajectory (or both)")
    for key, suffixes in (("structure", CHEM_CPU_STRUCTURES), ("reference", CHEM_CPU_STRUCTURES),
                          ("trajectory", CHEM_CPU_TRAJECTORIES), ("topology", (".pdb",)), ("result", (".json",))):
        if key in call.params:
            _suffix(call, key, suffixes)
    if str(call.params.get("trajectory", "")).lower().endswith(".dcd") and "topology" not in call.params:
        raise refuse("a .dcd trajectory needs params.topology, its .pdb")
    tool(call, "python.chem")
    refuse_overwrite(call, "out/metrics.json")
    return _run("python", "chem_measure", call)


# -- cinematic sound and electronic music (worker/sound_music.py) ---------------------------------------------------
# The tool interpreter (``python.vision``) carries numpy and scipy; FluidSynth, sfizz_render and Pd run as programs of
# their own, never loaded into it.

def _inputs_ending(call: Any, key: str, suffix: str) -> None:
    """``params[key]``, when named, lists the call's inputs, each ending ``suffix``; unnamed, every such input is read
    and at least one must be there."""
    named = call.params.get(key)
    names = input_names(call)
    if named is None:
        if not any(n.endswith(suffix) for n in names):
            raise refuse(f"name at least one {suffix} input (params.{key} lists them; unnamed, every {suffix} input is read)")
        return
    if not named or not all(isinstance(n, str) and n in names and n.endswith(suffix) for n in named):
        raise refuse(f"params.{key} lists the call's {suffix} inputs")


def sound_cues_command(call: Any) -> list[str]:
    _inputs_ending(call, "cues", ".cue.json")
    for key in ("tempo", "events"):
        one_input(call, key, required=False)
    return _run("python.vision", "sound_cues", call)


def score_from_cuts_command(call: Any) -> list[str]:
    _inputs_ending(call, "cues", ".cue.json")
    for key in ("tempo", "previous", "events"):
        one_input(call, key, required=False)
    p = call.params
    if p.get("bpm_min") is not None and p.get("bpm_max") is not None and p["bpm_min"] > p["bpm_max"]:
        raise refuse("params.bpm_min is at most params.bpm_max")
    if any(float(h) != int(h) for h in p.get("hits") or []):
        raise refuse("params.hits lists whole frame numbers")
    return _run("python.vision", "score_from_cuts", call)


def music_midi_command(call: Any) -> list[str]:
    _inputs_ending(call, "regions", ".region.json")
    one_input(call, "tempo", required=False)
    return _run("python.vision", "music_midi", call)


def music_render_command(call: Any) -> list[str]:
    _inputs_ending(call, "regions", ".region.json")
    one_input(call, "tempo", required=False)
    return _run("python.vision", "music_render", call)


def sound_patch_command(call: Any) -> list[str]:
    _suffix(call, "patch", (".pd",))
    if "score" in call.params:
        _suffix(call, "score", (".mid", ".midi"))
    return _run("python.vision", "sound_patch", call)


def sound_resample_command(call: Any) -> list[str]:
    one_input(call, "audio")
    p = call.params
    if "end_s" in p and p["end_s"] <= p.get("start_s", 0):
        raise refuse("params.end_s must be greater than params.start_s")
    if p.get("slice") == "grid" and "bpm" not in p:
        raise refuse("slice grid cuts every grid_beats at params.bpm: name the bpm")
    if p.get("slice") != "grid" and ("grid_beats" in p or "bpm" in p):
        raise refuse("params.grid_beats and params.bpm are read only with slice grid")
    refuse_overwrite(call, "out/resampled.wav", "out/instrument.sfz", "out/slices.json")
    return _run("python.vision", "sound_resample", call)


def sound_measure_command(call: Any) -> list[str]:
    one_input(call, "audio")
    for key in ("cues", "reference"):
        one_input(call, key, required=False)
    if ("fps" in call.params or "tolerance_frames" in call.params) and "cues" not in call.params:
        raise refuse("params.fps and params.tolerance_frames time the onsets against params.cues: name the cue sheet")
    if "music_cue" in call.params and "cues" not in call.params:
        raise refuse("params.music_cue names a cue of params.cues: name the cue sheet")
    return _run("python.vision", "sound_measure", call)


def music_beats_command(call: Any) -> list[str]:
    """``music.beats`` through ``tool_run.py music_beats`` on the ML interpreter, which holds librosa
    (``worker/music_read.py``)."""
    one_input(call, "audio")
    refuse_overwrite(call, "out/beats.json", "out/click.wav")
    return _run("python.ml", "music_beats", call)


def people_track_command(call: Any) -> list[str]:
    """``video.people_track`` through ``tool_run.py people_track`` on the ML interpreter, which holds ONNX Runtime
    (``worker/people_track.py``)."""
    _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    refuse_overwrite(call, "out/people.json", "out/report.json")
    return _run("python.ml", "people_track", call)


def words_align_command(call: Any) -> list[str]:
    """``audio.align`` through ``tool_run.py words_align`` on the ML interpreter, which holds PyTorch and transformers
    (``worker/words_align.py``)."""
    one_input(call, "audio")
    _suffix(call, "text", (".txt",))
    refuse_overwrite(call, "out/alignment.json", "out/captions.srt")
    return _run("python.ml", "words_align", call)


def _mlg_run(verb: str, call: Any) -> list[str]:
    """``tool_run.py <verb>`` in the ML set's interpreter (``python.mlg``), where the people lanes' packages are."""
    python = carried(call)["tools"].get("python.mlg")
    if not python:
        raise refuse(ML_SET_ABSENT, "NOT_IN_IMAGE")
    return [python, "-I", TOOL_RUN, verb, _spec(call)]


def voice_clone_command(call: Any) -> list[str]:
    """``audio.voice_clone`` through ``tool_run.py voice_clone`` in the ML set's interpreter (``worker/voice_clone.py``); a
    call without its consent record is refused here, before any machine."""
    _suffix(call, "text", (".txt",))
    _suffix(call, "voice", (".wav",))
    _suffix(call, "consent", (".json",))
    refuse_overwrite(call, "out/voice.wav", "out/report.json")
    return _mlg_run("voice_clone", call)


def portrait_speak_command(call: Any) -> list[str]:
    """``video.portrait_speak`` through ``tool_run.py portrait_speak`` in the ML set's interpreter
    (``worker/portrait_speak.py``); a call without its consent record is refused here, before any machine."""
    _suffix(call, "source", (".png", ".jpg", ".jpeg", ".webp"))
    _suffix(call, "audio", (".wav",))
    _suffix(call, "consent", (".json",))
    refuse_overwrite(call, "out/speaking.mp4", "out/report.json")
    return _mlg_run("portrait_speak", call)


def music_sections_command(call: Any) -> list[str]:
    """``music.sections`` through ``tool_run.py music_sections`` on the ML interpreter (``worker/music_read.py``); its
    optional ``beats`` is ``music.beats``'s ``beats.json``."""
    one_input(call, "audio")
    beats = one_input(call, "beats", required=False)
    if beats is not None and not beats.lower().endswith(".json"):
        raise refuse("params.beats is music.beats's out/beats.json")
    refuse_overwrite(call, "out/sections.json")
    return _run("python.ml", "music_sections", call)


# -- chem.batch (OpenMM or MACE) and particles.batch (Newton MPM or Warp SPH) on a GPU -------------------------------

#: The in-image runners, beside this file.
CHEM_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chem.py")
PARTICLES_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "particles.py")
#: ``chem.py``'s ``ROWS_MAX``, ``WORK_MAX`` and ``STRUCTURES`` and ``particles.py``'s ``PARTICLES_MAX`` and
#: ``BLOCK_MAX``, copied (those files import NumPy; the contract test checks each copy).
CHEM_ROWS_MAX = {"openmm": 64, "mace": 64}
CHEM_STRUCTURES = (".xyz", ".extxyz", ".cif", ".pdb", ".vasp")
PARTICLES_MAX, PARTICLES_BLOCK_MAX = 4_000_000, 100


def _stride(call: Any) -> None:
    stride = call.params.get("stride")
    if stride is not None and stride > int(call.params["steps"]):
        raise refuse("params.stride is at most params.steps")
    if "kernel_cache" in call.params:
        _suffix(call, "kernel_cache", (".tar",))


def chem_batch_command(call: Any) -> list[str]:
    engine = call.params.get("engine", "openmm")
    _stride(call)
    if engine == "openmm":
        if "system" not in call.params or "state" not in call.params:
            raise refuse("engine openmm needs a system and a state input (OpenMM's XmlSerializer form)")
        if "structure" in call.params:
            raise refuse("engine openmm reads a system and a state; structure is engine mace's input")
        _suffix(call, "system", (".xml",))
        _suffix(call, "state", (".xml",))
        return [_gpu_python(call, "chem.batch"), "-I", CHEM_RUN, "batch", _spec(call)]
    if "structure" not in call.params or "system" in call.params or "state" in call.params:
        raise refuse("engine mace reads one structure input; system and state are engine openmm's")
    _suffix(call, "structure", CHEM_STRUCTURES)
    return [_gpu_python(call, "chem.batch", "python.mace"), "-I", CHEM_RUN, "batch", _spec(call)]


def particles_batch_command(call: Any) -> list[str]:
    _stride(call)
    block = call.params.get("block")
    if block is not None:
        sizes = [int(v) for v in block if float(v).is_integer()]
        if len(block) != 3 or len(sizes) != 3 or not all(1 <= v <= PARTICLES_BLOCK_MAX for v in sizes):
            raise refuse(f"params.block is three counts of 1 to {PARTICLES_BLOCK_MAX} particles a side")
    else:
        sizes = [25, 20, 20]
    velocity = call.params.get("velocity")
    if velocity is not None and len(velocity) != 3:
        raise refuse("params.velocity is three numbers")
    if int(call.params.get("count", 1)) * sizes[0] * sizes[1] * sizes[2] > PARTICLES_MAX:
        raise refuse(f"count x the block's particles is at most {PARTICLES_MAX:,} a call: split the rows over calls")
    return [_gpu_python(call, "particles.batch"), "-I", PARTICLES_RUN, "batch", _spec(call)]


# -- hair.batch (Warp XPBD on a GPU), crowd.run, physics.fit and measure.trajectory (CPU) -------------------------

#: The in-image runners, beside this file.
HAIR_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hair.py")
CROWD_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crowd.py")
VEHICLE_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vehicle.py")
PLAN_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "planning.py")
NAV_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "navmap.py")
FLOW_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crowdflow.py")

ORBIT_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orbit.py")
COLLAPSE_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "collapse.py")
FRACTURE_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fracture.py")
HEAT_GRID = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heat_grid.py")
LINE_FLOW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "line_flow.py")
DYNAMICS_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dynamics.py")
TRACK_GROUND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "track_ground.py")
TAG_POSES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tag_poses.py")
ORBIT_PLAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orbit_plan.py")
FACTORY_CELL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "factory_cell.py")
CRACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crack.py")
EXPLODE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "explode.py")
THERMAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "thermal.py")
FIT_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "physics_fit.py")
#: ``hair.py``'s ``PARTICLES_MAX`` and ``WORK_MAX``, ``crowd.py``'s ``WORK_MAX``, copied (those files import NumPy;
#: the contract test checks each copy).
HAIR_PARTICLES_MAX, HAIR_WORK_MAX, CROWD_WORK_MAX = 4_000_000, 4_000_000_000, 50_000_000


def _vector(call: Any, key: str, length: int) -> None:
    value = call.params.get(key)
    if value is not None and len(value) != length:
        raise refuse(f"params.{key} is {length} numbers")


def _export_row(call: Any, count: int) -> None:
    row = call.params.get("export_row")
    if row is not None and row >= count:
        raise refuse(f"params.export_row is a row index below params.count ({count})")


def hair_batch_command(call: Any) -> list[str]:
    _stride(call)
    for key, length in (("center", 3), ("gravity", 3), ("wind", 3), ("head_sway", 2)):
        _vector(call, key, length)
    count = int(call.params.get("count", 1))
    _export_row(call, count)
    particles = count * int(call.params.get("strands", 2000)) * (int(call.params.get("segments", 12)) + 1)
    if particles > HAIR_PARTICLES_MAX or particles * int(call.params["steps"]) > HAIR_WORK_MAX:
        raise refuse(f"count x strands x (segments + 1) is at most {HAIR_PARTICLES_MAX:,} particles and "
                     f"{HAIR_WORK_MAX:,} particle steps a call: split the rows over calls started together")
    return [_gpu_python(call, "hair.batch"), "-I", HAIR_RUN, "batch", _spec(call)]


def crowd_run_command(call: Any) -> list[str]:
    _suffix(call, "crowd", (".json",))
    _stride(call)
    _export_row(call, int(call.params.get("count", 1)))
    return [tool(call, "python.gfx"), "-I", CROWD_RUN, "walk", _spec(call)]


def vehicle_run_command(call: Any) -> list[str]:
    _suffix(call, "vehicle", (".json",))
    for key in ("vary", "trajectory"):
        if key in call.params:
            _suffix(call, key, (".json",))
    _stride(call)
    _export_row(call, int(call.params.get("count", 1)))
    return [tool(call, "python.gfx"), "-I", VEHICLE_RUN, "drive", _spec(call)]


def plan_motion_command(call: Any) -> list[str]:
    _suffix(call, "problem", (".json",))
    refuse_overwrite(call, "out/plan.json", "out/trajectory.json", "out/metrics.json", "out/policy.json", "out/terrain.npz")
    return [tool(call, "python.gfx"), "-I", PLAN_RUN, "plan", _spec(call)]


def nav_map_command(call: Any) -> list[str]:
    _suffix(call, "nav", (".json",))
    for key in ("scans", "trace", "grid"):
        if key in call.params:
            _suffix(call, key, (".npz",))
    refuse_overwrite(call, "out/scans.npz", "out/map.npz", "out/poses.json", "out/lanes.json", "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", NAV_RUN, "simulate", _spec(call)]


def crowd_flow_command(call: Any) -> list[str]:
    _suffix(call, "flow", (".json",))
    if "rows" in call.params:
        _suffix(call, "rows", (".npz",))
    refuse_overwrite(call, "out/obstacles.json", "out/flow.json", "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", FLOW_RUN, "simulate", _spec(call)]

def orbit_run_command(call: Any) -> list[str]:
    _suffix(call, "orbit", (".json",))
    _stride(call)
    count = int(call.params.get("count", 1))
    if count > 1 and not call.params.get("jitter"):
        raise refuse("params.count above 1 needs params.jitter above 0: rows without jitter are the same run")
    _export_row(call, count)
    return [tool(call, "python.gfx"), "-I", ORBIT_RUN, "simulate", _spec(call)]


def heat_grid_command(call: Any) -> list[str]:
    _suffix(call, "heat", (".json",))
    if ("vary" in call.params) != ("values" in call.params):
        raise refuse("params.vary and params.values come together")
    rows = len(call.params.get("values", [None]))
    if call.params.get("export_row", 0) >= rows:
        raise refuse(f"params.export_row is a row index below the number of values ({rows})")
    return [tool(call, "python.gfx"), "-I", HEAT_GRID, "simulate", _spec(call)]


def line_flow_command(call: Any) -> list[str]:
    _suffix(call, "line", (".json",))
    _export_row(call, int(call.params.get("count", 1)))
    return [tool(call, "python.gfx"), "-I", LINE_FLOW, "simulate", _spec(call)]


def mesh_fracture_command(call: Any) -> list[str]:
    if ("box" in call.params) == ("mesh" in call.params):
        raise refuse("name the solid: params.box [sx, sy, sz] or params.mesh (a closed .obj), not both")
    if "mesh" in call.params:
        _suffix(call, "mesh", (".obj",))
    for key in ("box", "impact", "impactor_pos", "impactor_vel"):
        if key in call.params and len(call.params[key]) != 3:
            raise refuse(f"params.{key} is three numbers")
    keys = ("impactor_radius", "impactor_mass", "impactor_pos", "impactor_vel")
    if any(k in call.params for k in keys) and not all(k in call.params for k in keys):
        raise refuse("an impactor needs params.impactor_radius, impactor_mass, impactor_pos and impactor_vel")
    return [tool(call, "python.gfx"), "-I", FRACTURE_RUN, "cut", _spec(call)]


def structure_collapse_command(call: Any) -> list[str]:
    _suffix(call, "structure", (".json",))
    if "ground" in call.params:
        _suffix(call, "ground", (".csv",))
    if "failure" in call.params:
        _suffix(call, "failure", (".json",))
    held = input_names(call)
    for name in call.params.get("pieces") or ():
        if not isinstance(name, str) or not name.lower().endswith(".obj") or name not in held:
            raise refuse("params.pieces names .obj files among the call's inputs (mesh.fracture's out/pieces/piece_NNN.obj)")
    if "wind" in call.params and len(call.params["wind"]) != 2:
        raise refuse("params.wind is two numbers: metres a second along x and y")
    return [tool(call, "python.gfx"), "-I", COLLAPSE_RUN, "simulate", _spec(call)]


def _motion_input(call: Any, key: str) -> None:
    _suffix(call, key, (".npz", ".json"))
    if str(call.params[key]).endswith(".npz") and "model" not in call.params:
        raise refuse(f"params.{key} is a rows.npz, which is replayed in its model: name the model")


def physics_fit_command(call: Any) -> list[str]:
    _suffix(call, "model", (".xml",))
    _suffix(call, "fit", (".json",))
    if not str(call.params["target"]).lower().endswith(".csv"):
        _motion_input(call, "target")
    else:
        _suffix(call, "target", (".csv",))
    if "logs" in call.params:
        for name in _names(call, "logs", 1, 7):
            if not name.lower().endswith((".csv", ".npz", ".json")):
                raise refuse("params.logs lists robot logs (.csv tables or .npz arrays) or motions like the target "
                             "(a rows.npz or a tracks .json): several tracked throws fitted together")
    if "controls" in call.params:
        _suffix(call, "controls", (".csv", ".npz"))
    if "columns" in call.params:
        _suffix(call, "columns", (".json",))
    return [tool(call, "python.gfx"), "-I", FIT_RUN, "fit", _spec(call)]


OPTIMIZE_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "physics_optimize.py")
CONVERGENCE_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "convergence.py")


def physics_optimize_command(call: Any) -> list[str]:
    _suffix(call, "model", (".xml",))
    _suffix(call, "design", (".json",))
    samples = int(call.params.get("samples", 64))
    if samples & (samples - 1):
        raise refuse("params.samples is a power of two, 8 to 1024")
    return [tool(call, "python.gfx"), "-I", OPTIMIZE_RUN, "optimize", _spec(call)]


def convergence_command(call: Any) -> list[str]:
    _suffix(call, "errors", (".json",))
    refuse_overwrite(call, "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", CONVERGENCE_RUN, "measure", _spec(call)]

DEPTH_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "depth_mesh.py")
COLLISION_SET_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "collision_set.py")
FEM_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fem.py")
LBM_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lbm.py")


FRAME_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frame.py")
CAD_MESH_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cad_mesh.py")
FEA_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fea.py")


def structure_frame_command(call: Any) -> list[str]:
    """A frame's forces, buckling, frequencies and first failure (``worker/frame.py``, PyNite in the graphics Python)."""
    _suffix(call, "model", (".json",))
    refuse_overwrite(call, "out/results.json", "out/failure.json", "out/frame.png", "out/metrics.json")
    tool(call, "pynite")
    return [tool(call, "python.gfx"), "-I", FRAME_RUN, "frame", _spec(call)]


def mesh_from_cad_command(call: Any) -> list[str]:
    """A STEP part meshed by the ``gmsh`` program (``worker/cad_mesh.py``)."""
    _suffix(call, "part", (".step", ".stp"))
    if len(call.params.get("refine") or []) % 5:
        raise refuse("params.refine is five numbers a ball: x, y, z, radius and the element size inside it, in metres")
    if call.params.get("size_min", 0) > call.params["size"]:
        raise refuse("params.size_min is at most params.size")
    refuse_overwrite(call, "out/mesh.npz", "out/mesh.vtu", "out/faces.json", "out/faces.png", "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", CAD_MESH_RUN, "mesh", _spec(call, gmsh=tool(call, "gmsh"))]


def fea_solve_command(call: Any) -> list[str]:
    """A meshed part solved by the ``ccx`` program (``worker/fea.py``)."""
    _suffix(call, "mesh", (".npz",))
    _suffix(call, "problem", (".json",))
    refuse_overwrite(call, "out/result.npz", "out/result.vtu", "out/model.inp", "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", FEA_RUN, "solve", _spec(call, ccx=tool(call, "ccx"))]


def fea_view_command(call: Any) -> list[str]:
    """One result drawn, and held against a coarser mesh's (``worker/fea.py``)."""
    _suffix(call, "result", (".npz",))
    if "coarser" in call.params and _suffix(call, "coarser", (".npz",)) == call.params["result"]:
        raise refuse("params.coarser is another result: the same problem solved on a coarser mesh")
    refuse_overwrite(call, "out/view.png", "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", FEA_RUN, "view", _spec(call)]


def mesh_collision_set_command(call: Any) -> list[str]:
    """Every part a manifest lists made collision geometry and one MJCF scene (``worker/collision_set.py``) in the
    graphics interpreter; the parts' meshes are the call's other inputs."""
    _suffix(call, "manifest", (".json",))
    refuse_overwrite(call, "out/scene.xml", "out/parts.json", "out/metrics.json")
    if any(name.startswith("out/parts/") for name in input_names(call)):
        raise refuse("out/parts/ is where the parts are written: name no input there")
    return [tool(call, "python.gfx"), "-I", COLLISION_SET_RUN, "set", _spec(call)]


def mesh_flex_command(call: Any) -> list[str]:
    _suffix(call, "mesh", (".npz",))
    return [tool(call, "python.gfx"), "-I", FEM_RUN, "flex", _spec(call)]


def mesh_from_depth_command(call: Any) -> list[str]:
    """Depth pictures fused into a closed mesh (``worker/depth_mesh.py``); the pictures are the call's other inputs."""
    _suffix(call, "views", (".json",))
    return [tool(call, "python.gfx"), "-I", DEPTH_RUN, "fuse", _spec(call)]


def mesh_volume_command(call: Any) -> list[str]:
    has_domain, has_surface = "domain" in call.params, "surface" in call.params
    if has_domain == has_surface:
        raise refuse("give exactly one of params.domain (.json shapes) and params.surface (a closed .obj or .stl)")
    if has_domain:
        _suffix(call, "domain", (".json",))
    else:
        _suffix(call, "surface", (".obj", ".stl"))
    return [tool(call, "python.gfx"), "-I", FEM_RUN, "mesh", _spec(call)]


def fem_solve_command(call: Any) -> list[str]:
    _suffix(call, "mesh", (".npz",))
    _suffix(call, "problem", (".json",))
    return [tool(call, "python.gfx"), "-I", FEM_RUN, "solve", _spec(call)]


def _kernel_python(call: Any) -> list[str]:
    """The interpreter that holds numba, when this host has it: a runner that can do without it is told by its absence."""
    path = carried(call)["tools"].get("python.filmlut")
    return [path] if path else []


def flow_lbm_command(call: Any) -> list[str]:
    if "domain" in call.params:
        _suffix(call, "domain", (".json",))
    if "policy" in call.params:
        _suffix(call, "policy", (".py",))
    # device gpu runs in the GPU image's simulation set, which holds CuPy beside the CUDA 13 libraries
    if call.params.get("device") == "gpu":
        return [tool(call, "python.gpusim"), "-I", LBM_RUN, "flow", _spec(call)]
    # a long 2D run goes to the compiled lattice, where the host has the interpreter that holds numba (lbm.KERNEL_WORK)
    return [tool(call, "python.gfx"), "-I", LBM_RUN, "flow", _spec(call), *_kernel_python(call)]


def trajectory_command(call: Any) -> list[str]:
    if "model" in call.params:
        _suffix(call, "model", (".xml",))
    _motion_input(call, "target")
    _motion_input(call, "candidate")
    refuse_overwrite(call, "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", FIT_RUN, "measure", _spec(call)]


#: ``media_sim.py`` beside this file: cloth.sim, particles.cpu, waves.solve and tactile.patch (NumPy, CPU).
MEDIA_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media_sim.py")


def _media(call: Any, verb: str) -> list[str]:
    if call.params.get("scene") is not None:
        _suffix(call, "scene", (".json",))
    if (call.params.get("vary") is None) != (call.params.get("values") is None):
        raise refuse("params.vary and params.values come together")
    if call.params.get("fit") is not None:
        _suffix(call, "target", (".json",))
        _vector(call, "bounds", 2)
        if call.params.get("bounds") is None:
            raise refuse("params.fit needs params.bounds, [low, high]")
    elif call.params.get("target") is not None:
        raise refuse("params.target is read only by a fit: name params.fit")
    _stride(call)
    return [tool(call, "python.gfx"), "-I", MEDIA_RUN, verb, _spec(call)]


def cloth_sim_command(call: Any) -> list[str]:
    for key in ("gravity", "wind"):
        _vector(call, key, 3)
    _export_row(call, len(call.params.get("values") or ()) or int(call.params.get("count", 1)))
    _motion(call)
    swept = call.params.get("solver") == "gauss_seidel"   # it runs compiled alone; the default solver does when it can
    return _media(call, "cloth") + ([tool(call, "python.filmlut")] if swept else _kernel_python(call))


def particles_cpu_command(call: Any) -> list[str]:
    return _media(call, "particles")


def waves_solve_command(call: Any) -> list[str]:
    return _media(call, "waves")


def points_grid_command(call: Any) -> list[str]:
    _suffix(call, "points", (".ply", ".npz"))
    _vector(call, "bounds", 6)
    return [tool(call, "python.gfx"), "-I", MEDIA_RUN, "grid", _spec(call)]


def tactile_patch_command(call: Any) -> list[str]:
    _suffix(call, "contacts", (".json",))
    return [tool(call, "python.gfx"), "-I", MEDIA_RUN, "tactile", _spec(call)]


#: ``sph_fluid.py`` beside this file: fluid.sph (SPlisHSPlasH and MuJoCo's kinematics, the graphics Python).
SPH_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sph_fluid.py")


def _motion(call: Any) -> None:
    """A recorded motion and the model that made it, for the ops whose tools follow a robot."""
    if (call.params.get("trace") is None) != (call.params.get("model") is None):
        raise refuse("params.trace and params.model come together: the recorded motion and the .xml that made it")
    if call.params.get("trace") is not None:
        _suffix(call, "trace", (".npz",))
        _suffix(call, "model", (".xml",))


def fluid_sph_command(call: Any) -> list[str]:
    _suffix(call, "scene", (".json",))
    _vector(call, "gravity", 3)
    _motion(call)
    return [tool(call, "python.gfx"), "-I", SPH_RUN, "pour", _spec(call)]


#: ``soft_solid.py`` beside this file: softbody.mpm. The graphics Python reads the scene, the numba one solves it.
SOFT_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "soft_solid.py")


def softbody_mpm_command(call: Any) -> list[str]:
    _suffix(call, "scene", (".json",))
    _vector(call, "gravity", 3)
    _motion(call)
    return [tool(call, "python.gfx"), "-I", SOFT_RUN, "scene", _spec(call), tool(call, "python.filmlut")]


MECH_RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mech_sim.py")


def assembly_mjcf_command(call: Any) -> list[str]:
    _suffix(call, "assembly", (".assembly.json",))
    _vector(call, "drive_range", 2)
    _vector(call, "solref", 2)
    return [tool(call, "python.gfx"), "-I", MECH_RUN, "assembly", _spec(call)]


def terrain_track_command(call: Any) -> list[str]:
    _vector(call, "path", 4)
    return [tool(call, "python.gfx"), "-I", MECH_RUN, "terrain", _spec(call)]


def fit_actuator_command(call: Any) -> list[str]:
    _suffix(call, "logs", (".logs.json",))
    return [tool(call, "python.gfx"), "-I", MECH_RUN, "actuator", _spec(call)]


def ik_coupled_command(call: Any) -> list[str]:
    _suffix(call, "assembly", (".assembly.json",))
    return [tool(call, "python.gfx"), "-I", MECH_RUN, "ik", _spec(call)]


def sound_design_command(call: Any) -> list[str]:
    _suffix(call, "design", (".design.json",))
    refuse_overwrite(call, "out/metrics.json")
    return _run("python.vision", "sound_design", call)


def foley_events_command(call: Any) -> list[str]:
    _suffix(call, "events", (".json",))
    _suffix(call, "map", (".foley.json",))
    refuse_overwrite(call, "out/foley.wav", "out/hits.json", "out/metrics.json")
    return _run("python.vision", "foley_events", call)


def mix_build_command(call: Any) -> list[str]:
    _suffix(call, "mix", (".mix.json",))
    one_input(call, "reference", required=False)
    refuse_overwrite(call, "out/mix.wav", "out/mix.json", "out/metrics.json")
    return _run("python.vision", "mix_build", call)


def sound_spatial_command(call: Any) -> list[str]:
    _suffix(call, "spatial", (".spatial.json",))
    one_input(call, "dump", required=False)
    one_input(call, "sofa", required=False)
    if (call.params.get("hrtf") == "sofa") != ("sofa" in call.params):
        raise refuse("hrtf sofa and params.sofa (a .sofa input, an open HRTF set) go together")
    refuse_overwrite(call, "out/spatial/binaural.wav", "out/spatial/foa.wav", "out/metrics.json")
    return _run("python.vision", "sound_spatial", call)


# -- story and interactive (worker/story.py, worker/play.py) --------------------------------------------------------

def story_compile_command(call: Any) -> list[str]:
    """One story source compiled to ink, previs, board and direction files and walked on every path, on the system
    Python (inkjs in Node checks the ink)."""
    _suffix(call, "story", (".json",))
    tool(call, "node")
    refuse_overwrite(call, "out/story.ink", "out/paths.json", "out/report.json", "out/metrics.json")
    return _run("python", "story_compile", call)


def material_synth_command(call: Any) -> list[str]:
    """A material graph drawn into tileable maps and checked against the measured table (``worker/material.py``), in
    ``python.gfx`` (NumPy and Pillow)."""
    _suffix(call, "graph", (".json",))
    refuse_overwrite(call, *(f"out/{name}" for name in MATERIAL_OUTPUTS))
    return _run("python.gfx", "material_synth", call)


#: ``material.synth``'s outputs (``worker/material.py``).
MATERIAL_OUTPUTS = ("albedo.png", "normal.png", "roughness.png", "metallic.png", "height.png", "preview.png",
                    "material.json", "pb_material.py", "pb_materials.json", "metrics.json")


def interactive_play_command(call: Any) -> list[str]:
    """An ink story, a Godot project or a web build played headless by a policy, on the system Python driving inkjs,
    Godot or the image's Chrome."""
    engine = call.params.get("engine")
    project = _suffix(call, "project", (".ink", ".json", ".zip", ".pck"))
    if engine is None and project.lower().endswith(".zip"):
        raise refuse("params.engine names godot or web for a .zip project")
    for key in ("input_script", "story"):
        if key in call.params:
            _suffix(call, key, (".json",))
    if "story" in call.params and engine not in (None, "ink"):
        raise refuse("params.story is read only for an ink project")
    tool(call, "node")
    refuse_overwrite(call, "out/play.json", "out/play_log.jsonl", "out/metrics.json")
    return _run("python", "interactive_play", call)


# -- the checks the grid's project rows ask for: each a file of its own beside tool_run.py, on the gfx interpreter ----

#: ``flipbook.FRAMES_MAX``, ``palette_lock.FRAMES_MAX``, ``play_report.PLAYS_MIN``/``PLAYS_MAX`` and
#: ``token_check.STYLES_MAX`` (a contract test holds each pair equal).
FLIPBOOK_FRAMES_MAX = 256
LOCK_FRAMES_MAX = 240
PLAYS_MIN, PLAYS_MAX = 3, 200
STYLES_MAX = 32
STYLE_SUFFIXES = (".css", ".html", ".htm")


def _pictures(call: Any, key: str, least: int, most: int) -> list[str]:
    names = _names(call, key, least, most)
    unread = [name for name in names if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.{key} names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    if len(set(names)) != len(names):
        raise refuse(f"params.{key} names a picture twice")
    return names


def printability_command(call: Any) -> list[str]:
    """``measure.printability`` through ``tool_run.py printability`` (``worker/print_check.py``, numpy)."""
    _suffix(call, "mesh", (".stl",))
    refuse_overwrite(call, "out/printability.json")
    return _run("python.gfx", "printability", call)


def cad_drawing_command(call: Any) -> list[str]:
    """``cad.drawing`` through ``tool_run.py cad_drawing`` (``worker/cad_drawing.py``, numpy)."""
    _suffix(call, "mesh", (".stl",))
    refuse_overwrite(call, "out/drawing.svg", "out/drawing.json")
    return _run("python.gfx", "cad_drawing", call)


def _robot_model(call: Any, key: str = "model", suffixes: tuple[str, ...] = (".xml", ".urdf")) -> None:
    _suffix(call, key, suffixes)


def robot_fetch_command(call: Any) -> list[str]:
    """``robot.fetch`` through ``tool_run.py robot_fetch`` (``worker/robot_model.py``): a copy from the image's set."""
    refuse_overwrite(call, "out/fetch.json")
    return _run("python.gfx", "robot_fetch", call)


def robot_check_command(call: Any) -> list[str]:
    """``robot.check`` through ``tool_run.py robot_check`` (``worker/robot_model.py``, MuJoCo C)."""
    _robot_model(call)
    refuse_overwrite(call, "out/robot.json")
    return _run("python.gfx", "robot_check", call)


def robot_convert_command(call: Any) -> list[str]:
    """``robot.convert`` through ``tool_run.py robot_convert`` (``worker/robot_model.py``, MuJoCo C)."""
    _robot_model(call)
    refuse_overwrite(call, "out/model.urdf", "out/model.xml", "out/convert.json")
    return _run("python.gfx", "robot_convert", call)


def robot_place_command(call: Any) -> list[str]:
    """``robot.place`` through ``tool_run.py robot_place`` (``worker/robot_arm.py``, MuJoCo C)."""
    for name in ("scene", "robot", "hand"):
        if name in call.params:
            _suffix(call, name, (".xml",))
    _suffix(call, "place", (".json",))
    refuse_overwrite(call, "out/scene.xml", "out/place.json")
    return _run("python.gfx", "robot_place", call)


def robot_move_command(call: Any) -> list[str]:
    """``robot.move`` through ``tool_run.py robot_move`` (``worker/robot_arm.py``, MuJoCo C)."""
    _suffix(call, "model", (".xml",))
    _suffix(call, "moves", (".json",))
    if "state" in call.params:
        _suffix(call, "state", (".json",))
    refuse_overwrite(call, "out/rows.npz", "out/move.json", "out/state.json")
    return _run("python.gfx", "robot_move", call)


def robot_walk_command(call: Any) -> list[str]:
    """``robot.walk`` through ``tool_run.py robot_walk`` (``worker/robot_walk.py``, MuJoCo C and NumPy)."""
    _suffix(call, "model", (".xml",))
    _suffix(call, "walk", (".json",))
    refuse_overwrite(call, "out/rows.npz", "out/walk.json")
    return _run("python.gfx", "robot_walk", call)


def robot_pose_command(call: Any) -> list[str]:
    """``robot.pose`` through ``tool_run.py robot_pose`` (``worker/robot_pose.py``, MuJoCo C, NumPy and SciPy)."""
    _suffix(call, "model", (".xml",))
    _suffix(call, "pose", (".json",))
    refuse_overwrite(call, "out/rows.npz", "out/pose.json")
    return _run("python.gfx", "robot_pose", call)


def ros2_export_command(call: Any) -> list[str]:
    """``export.ros2`` through ``tool_run.py ros2_export`` (``worker/robot_model.py``, MuJoCo C)."""
    _robot_model(call, suffixes=(".xml",))
    if "fieldbus" in call.params:
        _suffix(call, "fieldbus", (".json",))
    refuse_overwrite(call, "out/ros2.json")
    return _run("python.gfx", "ros2_export", call)


def mechanism_command(call: Any) -> list[str]:
    """``measure.mechanism`` through ``tool_run.py mechanism`` (``worker/robot_model.py``, MuJoCo C)."""
    _robot_model(call)
    _suffix(call, "limits", (".json",))
    if "rows" in call.params:
        _suffix(call, "rows", (".npz",))
    refuse_overwrite(call, "out/mechanism.json")
    return _run("python.gfx", "mechanism", call)


def flipbook_command(call: Any) -> list[str]:
    """``sprite.flipbook`` through ``tool_run.py flipbook`` (``worker/flipbook.py``, Pillow and numpy)."""
    frames = _pictures(call, "frames", 2, FLIPBOOK_FRAMES_MAX)
    columns = call.params.get("columns")
    if columns is not None and columns > len(frames):
        raise refuse("params.columns is at most the number of frames")
    refuse_overwrite(call, "out/flipbook.png", "out/flipbook.json")
    return _run("python.gfx", "flipbook", call)


def chart_truth_command(call: Any) -> list[str]:
    """``measure.chart_truth`` through ``tool_run.py chart_truth`` (``worker/chart_truth.py``, standard library)."""
    _suffix(call, "svg", (".svg",))
    _suffix(call, "data", (".json",))
    refuse_overwrite(call, "out/chart_truth.json")
    return _run("python.gfx", "chart_truth", call)


def playtest_command(call: Any) -> list[str]:
    """``measure.playtest`` through ``tool_run.py playtest`` (``worker/play_report.py``, standard library)."""
    plays = _names(call, "plays", PLAYS_MIN, PLAYS_MAX)
    if not all(name.lower().endswith(".json") for name in plays) or len(set(plays)) != len(plays):
        raise refuse("params.plays lists interactive.play summaries (.json), each once")
    low, high = call.params.get("clear_min", 0.0), call.params.get("clear_max", 1.0)
    if low > high:
        raise refuse("params.clear_min is at most params.clear_max")
    refuse_overwrite(call, "out/playtest.json")
    return _run("python.gfx", "playtest", call)


def tokens_command(call: Any) -> list[str]:
    """``measure.tokens`` through ``tool_run.py tokens`` (``worker/token_check.py``, standard library)."""
    _suffix(call, "tokens", (".json",))
    styles = _names(call, "styles", 1, STYLES_MAX)
    unread = [name for name in styles if not name.lower().endswith(STYLE_SUFFIXES)]
    if unread:
        raise refuse(f"params.styles names {unread[0]}: a style sheet or page is {', '.join(STYLE_SUFFIXES)}")
    refuse_overwrite(call, "out/tokens.json")
    return _run("python.gfx", "tokens", call)


def slides_command(call: Any) -> list[str]:
    """``measure.slides`` through ``tool_run.py slides`` (``worker/slide_check.py``, standard library)."""
    _suffix(call, "deck", (".pptx",))
    refuse_overwrite(call, "out/slides.json")
    return _run("python.gfx", "slides", call)


def splat_path_command(call: Any) -> list[str]:
    """``splat.camera_path`` through ``tool_run.py splat_path`` (``worker/splat_path.py``, numpy)."""
    _suffix(call, "splats", (".ply",))
    if "cameras" in call.params:
        _suffix(call, "cameras", (".json",))
    for name in ("out/path.json", "out/camera_path.py", "out/report.json"):
        refuse_overwrite(call, name)
    return _run("python.gfx", "splat_path", call)


def splat_animate_command(call: Any) -> list[str]:
    """``splat.animate`` through ``tool_run.py splat_animate`` (``worker/splat_path.py``, numpy)."""
    _suffix(call, "splats", (".ply",))
    if call.params.get("mode") == "field" and "field" not in call.params:
        raise refuse("mode field carries the splats through a velocity grid: name it as params.field (.npz)")
    if "field" in call.params:
        _suffix(call, "field", (".npz",))
    for name in ("out/motion.npz", "out/splat_motion.py", "out/report.json"):
        refuse_overwrite(call, name)
    return _run("python.gfx", "splat_animate", call)


def splat_proxy_command(call: Any) -> list[str]:
    """``splat.proxy`` through ``tool_run.py splat_proxy`` (``worker/splat_path.py``, numpy)."""
    _suffix(call, "points", (".ply",))
    for name in ("out/proxy.obj", "out/proxy.json", "out/proxy.py"):
        refuse_overwrite(call, name)
    return _run("python.gfx", "splat_proxy", call)


def palette_lock_command(call: Any) -> list[str]:
    """``image.palette_lock`` through ``tool_run.py palette_lock`` (``worker/palette_lock.py``, Pillow and numpy)."""
    _pictures(call, "frames", 1, LOCK_FRAMES_MAX)
    p = call.params
    palette = p.get("palette")
    if palette is not None and (not isinstance(palette, list) or not 1 <= len(palette) <= 64 or not all(
            isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in palette)):
        raise refuse("params.palette lists 1 to 64 colours, each #rrggbb")
    outline = p.get("outline")
    if outline is not None and (not isinstance(outline, list) or len(outline) != 1
                                or not re.fullmatch(r"#[0-9a-fA-F]{6}", str(outline[0]))):
        raise refuse("params.outline is one colour, #rrggbb, in a list")
    refuse_overwrite(call, "out/palette_lock.json")
    return _run("python.gfx", "palette_lock", call)


def paint_command(call: Any) -> list[str]:
    """``image.paint`` through ``tool_run.py paint`` (``worker/paint.py``, numpy and Pillow)."""
    _suffix(call, "image", SHEET_SUFFIXES)
    p = call.params
    if p.get("stroke_min", 4) > p.get("stroke_max", 16):
        raise refuse("params.stroke_min is at most params.stroke_max")
    refuse_overwrite(call, "out/painted.png", "out/strokes.json")
    return _run("python.gfx", "paint", call)


def _pictures_in(call: Any, key: str, least: int, most: int) -> list[str]:
    names = _names(call, key, least, most)
    unread = [name for name in names if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.{key} names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    return names


def shadow_threshold_command(call: Any) -> list[str]:
    """``image.shadow_threshold`` through ``tool_run.py shadow_threshold`` (``worker/drawn_tools.py``)."""
    _pictures_in(call, "masks", 2, 16)
    refuse_overwrite(call, "out/shadow_map.png", "out/shadow_map.json")
    return _run("python.gfx", "shadow_threshold", call)


def motion_step_command(call: Any) -> list[str]:
    """``motion.step`` through ``tool_run.py motion_step`` (``worker/drawn_tools.py``)."""
    name = _suffix(call, "file", (".json", ".curves.jsonl"))
    if name.endswith(".curves.jsonl") and (call.params.get("levels") is not None or call.params.get("names")):
        raise refuse("params.levels and params.names step a face's shape weights; a .curves.jsonl is only held")
    refuse_overwrite(call, "out/step.json", f"out/{name.rsplit('/', 1)[-1]}")
    return _run("python.gfx", "motion_step", call)


def point_track_command(call: Any) -> list[str]:
    """``video.point_track`` through ``tool_run.py point_track`` (``worker/drawn_tools.py``)."""
    _pictures_in(call, "frames", 2, PIXEL_FRAMES_MAX)
    if call.params.get("dense"):
        extra = sorted({"points", "patch", "search", "min_score"} & set(call.params))
        if extra:
            raise refuse(f"params.{extra[0]} is for points; dense follows every pixel")
        refuse_overwrite(call, "out/flow.json", "out/flow.npz")
        return _run("python.gfx", "point_track", call)
    if not call.params.get("points"):
        raise refuse("params.points lists the points to follow, or params.dense follows every pixel")
    if len(call.params.get("points") or ()) % 2:
        raise refuse("params.points lists x then y for each point: an even count")
    if (call.params.get("patch") or 21) % 2 == 0:
        raise refuse("params.patch is an odd number of px, so the point sits at its centre")
    refuse_overwrite(call, "out/tracks.json")
    return _run("python.gfx", "point_track", call)


def svg_simplify_command(call: Any) -> list[str]:
    """``svg.simplify`` through ``tool_run.py svg_simplify`` (``worker/svg_simplify.py``)."""
    _suffix(call, "svg", (".svg",))
    refuse_overwrite(call, "out/simple.svg", "out/simple.json")
    return _run("python.gfx", "svg_simplify", call)


def png_shrink_command(call: Any) -> list[str]:
    """``image.png_shrink`` through ``tool_run.py png_shrink`` (``worker/png_shrink.py``)."""
    _suffix(call, "image", (".png",))
    refuse_overwrite(call, "out/shrunk.png", "out/shrunk.json")
    return _run("python.gfx", "png_shrink", call)


def camera_pose_command(call: Any) -> list[str]:
    """``image.camera_pose`` through ``tool_run.py camera_pose`` (``worker/camera_pose.py``)."""
    _suffix(call, "points", (".json",))
    refuse_overwrite(call, "out/pose.json")
    return _run("python.gfx", "camera_pose", call)


def svg_strokes_command(call: Any) -> list[str]:
    """``svg.strokes`` through ``tool_run.py svg_strokes`` (``worker/drawn_tools.py``)."""
    _suffix(call, "svg", (".svg",))
    refuse_overwrite(call, "out/strokes.svg", "out/strokes.json")
    return _run("python.gfx", "svg_strokes", call)


def steady_style_command(call: Any) -> list[str]:
    """``video.steady_style`` through ``tool_run.py steady_style`` (``worker/drawn_tools.py``)."""
    source = _pictures_in(call, "source", 2, PIXEL_FRAMES_MAX)
    if len(_pictures_in(call, "styled", 2, PIXEL_FRAMES_MAX)) != len(source):
        raise refuse("params.styled lists one painted frame for each frame of params.source")
    refuse_overwrite(call, "out/steady.json")
    return _run("python.gfx", "steady_style", call)


def _hex_colours(call: Any, most: int) -> None:
    colours = call.params.get("colours")
    if colours is not None and (not 1 <= len(colours) <= most or not all(
            isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colours)):
        raise refuse(f"params.colours lists 1 to {most} colours, each #rrggbb")


def ink_flow_command(call: Any) -> list[str]:
    """``image.ink_flow`` through ``tool_run.py ink_flow`` (``worker/drawn_tools.py``)."""
    _hex_colours(call, 5)
    if call.params.get("colours") is not None and len(call.params["colours"]) < 2:
        raise refuse("params.colours lists the paper then 1 to 4 inks")
    refuse_overwrite(call, "out/ink.json")
    return _run("python.gfx", "ink_flow", call)


def anime_fx_command(call: Any) -> list[str]:
    """``image.anime_fx`` through ``tool_run.py anime_fx`` (``worker/drawn_tools.py``)."""
    _hex_colours(call, 2)
    refuse_overwrite(call, "out/fx.json")
    return _run("python.gfx", "anime_fx", call)


def _actions(call: Any, key: str, least: int) -> None:
    value = call.params.get(key, [])
    if not isinstance(value, list) or not least <= len(value) <= 8 \
            or not all(isinstance(v, str) and 0 < len(v) <= 64 for v in value):
        raise refuse(f"params.{key} lists {least} to 8 of the game's action names")


def bots_command(call: Any) -> list[str]:
    """``interactive.bots`` through ``tool_run.py bots`` (``worker/play_bots.py``, standard library)."""
    _suffix(call, "script", (".json",))
    _actions(call, "move", 1)
    _actions(call, "act", 0)
    refuse_overwrite(call, "out/bots.json")
    return _run("python.gfx", "bots", call)


def flow_raft_command(call: Any) -> list[str]:
    """``video.flow_raft`` through ``tool_run.py flow_raft`` (``worker/sea_raft_flow.py``; SEA-RAFT on the ML venv's
    PyTorch, its code and weights under the models folder)."""
    _pictures_in(call, "frames", 2, PIXEL_FRAMES_MAX)
    refuse_overwrite(call, "out/flow.json", "out/flow.npz")
    return _run("python.ml", "flow_raft", call)


def mypaint_command(call: Any) -> list[str]:
    """``image.mypaint`` through ``tool_run.py mypaint`` (``worker/mypaint_paint.py`` driving the compiled
    ``mypaint-strokes``; Pillow in the gfx venv)."""
    _suffix(call, "strokes", (".json",))
    if call.params.get("background") is not None and not str(call.params["background"]).startswith("#"):
        one_input(call, "background")
    refuse_overwrite(call, "out/painted.png", "out/paint_layer.png", "out/mypaint.json")
    return _run("python.gfx", "mypaint", call)


def tonemap_command(call: Any) -> list[str]:
    """``image.tonemap`` through ``tool_run.py tonemap`` (``worker/tonemap.py``: the Tony McMapface LUT in NumPy, the
    EXR read by OpenEXR, in the tool venv)."""
    frames = call.params.get("frames")
    frames = frames if isinstance(frames, list) else [frames]
    if not 1 <= len(frames) <= 600 or not all(isinstance(f, str) and f.lower().endswith(".exr") for f in frames):
        raise refuse("params.frames is 1 to 600 .exr inputs")
    names = input_names(call)
    missing = [f for f in frames if f not in names]
    if missing:
        raise refuse(f"params.frames names {missing[0]}, which is not one of the call's inputs")
    refuse_overwrite(call, "out/frames", "out/tonemap.json")
    return _run("python.vision", "tonemap", call)


def slides_marp_command(call: Any) -> list[str]:
    """``slides.marp`` through ``tool_run.py marp`` (``worker/marp_deck.py``: Marp CLI with the image's Chrome)."""
    _suffix(call, "deck", (".md", ".markdown"))
    if "images" in call.params:
        _pictures(call, "images", 1, 200)
    refuse_overwrite(call, "out/deck.pdf", "out/deck.pptx", "out/deck.html", "out/slides", "out/deck.json")
    return _run("python", "marp", call)


def terminal_record_command(call: Any) -> list[str]:
    """``terminal.record`` through ``tool_run.py vhs`` (``worker/vhs_tape.py``: VHS, ttyd and the image's Chrome)."""
    _suffix(call, "tape", (".tape",))
    files = call.params.get("files") or []
    files = files if isinstance(files, list) else [files]
    names = input_names(call)
    missing = [f for f in files if f not in names]
    if missing:
        raise refuse(f"params.files names {missing[0]}, which is not one of the call's inputs")
    refuse_overwrite(call, "out/terminal.mp4", "out/terminal.gif", "out/terminal.webm", "out/terminal.json")
    return _run("python", "vhs", call)


def master_match_command(call: Any) -> list[str]:
    """``audio.master_match`` through ``tool_run.py master_match`` (``worker/master_match.py``: Matchering in its own
    Python, measured with FFmpeg and NumPy in the gfx venv)."""
    one_input(call, "audio")
    one_input(call, "reference")
    refuse_overwrite(call, "out/mastered.wav", "out/master.json")
    return _run("python.gfx", "master_match", call)


def slides_write_command(call: Any) -> list[str]:
    """``slides.write`` through ``tool_run.py slides_write`` (``worker/slide_write.py``, python-pptx in the gfx venv)."""
    _suffix(call, "deck", (".json",))
    if "images" in call.params:
        _pictures(call, "images", 1, 200)
    refuse_overwrite(call, "out/deck.pptx", "out/deck.json")
    return _run("python.gfx", "slides_write", call)


def _style_frames(call: Any, least: int) -> list[str]:
    frames = _names(call, "frames", least, PIXEL_FRAMES_MAX)
    unread = [name for name in frames if not name.lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.frames names {unread[0]}: a picture is {', '.join(SHEET_SUFFIXES)}")
    return frames


def image_hatch_command(call: Any) -> list[str]:
    """``image.hatch`` through ``tool_run.py image_hatch`` (``worker/style_frames.py``, numpy and Pillow)."""
    _style_frames(call, 1)
    colours = call.params.get("colours")
    if colours is not None and (len(colours) != 2 or not all(
            isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colours)):
        raise refuse("params.colours lists the ink then the paper, each #rrggbb")
    refuse_overwrite(call, "out/hatch.json")
    return _run("python.gfx", "image_hatch", call)


def image_boil_command(call: Any) -> list[str]:
    """``image.boil`` through ``tool_run.py image_boil`` (``worker/style_frames.py``, numpy and Pillow)."""
    frames = _style_frames(call, 1)
    if call.params.get("count") is not None and len(frames) > 1:
        raise refuse("params.count is how many frames one held drawing becomes: with more than one frame each frame "
                     "gets its own")
    refuse_overwrite(call, "out/boil.json")
    return _run("python.gfx", "image_boil", call)


def image_datamosh_command(call: Any) -> list[str]:
    """``image.datamosh`` through ``tool_run.py image_datamosh`` (``worker/style_frames.py``, numpy and Pillow)."""
    frames = _style_frames(call, 3)
    if not 1 <= (call.params.get("hold") or 1) <= len(frames) - 2:
        raise refuse("params.hold names the last clean frame, counted from 1: at least two frames follow it")
    refuse_overwrite(call, "out/datamosh.json")
    return _run("python.gfx", "image_datamosh", call)


def film_look_command(call: Any) -> list[str]:
    """``image.film_look`` through ``tool_run.py film_look`` (``worker/film_look.py``, numpy and Pillow)."""
    if "image" in call.params:
        _suffix(call, "image", SHEET_SUFFIXES)
    if "video" in call.params:
        _suffix(call, "video", CAMERA_SOLVE_VIDEOS)
    refuse_overwrite(call, "out/look.cube", "out/look.json", "out/look.png", "out/look.mp4")
    return _run("python.gfx", "film_look", call)


def report_build_command(call: Any) -> list[str]:
    """``report.build`` through ``tool_run.py report_build`` (``worker/report_build.py``, the image's Typst)."""
    _suffix(call, "doc", (".json",))
    _suffix(call, "numbers", (".json",))
    if "figures" in call.params:
        _names(call, "figures", 1, 40)
    refuse_overwrite(call, "out/report.pdf", "out/report.typ", "out/report.json")
    return _run("python.gfx", "report_build", call)


def notebook_grade_command(call: Any) -> list[str]:
    """``notebook.grade`` through ``tool_run.py notebook_grade`` (``worker/notebook_grade.py``, standard library)."""
    _suffix(call, "tests", (".py",))
    names = _names(call, "submissions", 1, 16)
    for key in ("must_pass", "must_fail"):
        if key in call.params and not set(_names(call, key, 1, 16)) <= set(names):
            raise refuse(f"params.{key} names submissions")
    refuse_overwrite(call, "out/grade.json", "out/lab.html")
    return _run("python.gfx", "notebook_grade", call)


def scene_compose_command(call: Any) -> list[str]:
    """``physics.compose`` through ``tool_run.py scene_compose`` (``worker/scene_compose.py``, standard library)."""
    _suffix(call, "scene", (".json",))
    refuse_overwrite(call, "out/scene.xml", "out/resets.json", "out/scene.json")
    return _run("python.gfx", "scene_compose", call)


def task_check_command(call: Any) -> list[str]:
    """``task.check`` through ``tool_run.py task_check`` (``worker/task_check.py``, MuJoCo in the graphics Python)."""
    _suffix(call, "model", (".xml",))
    _suffix(call, "trace", (".npz", ".json"))
    _suffix(call, "goal", (".json",))
    for name, ends in (("points", (".npz",)), ("series", (".json",)), ("labels", (".json",))):
        if name in call.params:
            _suffix(call, name, ends)
    refuse_overwrite(call, "out/task.json", "out/samples.csv")
    return _run("python.gfx", "task_check", call)


def contact_drake_command(call: Any) -> list[str]:
    """``contact.drake`` through ``tool_run.py contact_drake`` (``worker/contact_drake.py``, Drake beside the graphics Python)."""
    _suffix(call, "model", (".xml", ".urdf", ".sdf"))
    _suffix(call, "scene", (".json",))
    refuse_overwrite(call, "out/contact.json", "out/contact.csv")
    return _run("python.gfx", "contact_drake", call)


def physics_assemble_command(call: Any) -> list[str]:
    """``physics.assemble`` through ``tool_run.py physics_assemble`` (``worker/assemble.py``, standard library)."""
    _suffix(call, "assembly", (".json",))
    if not all(m.lower().endswith((".stl", ".obj")) for m in _names(call, "meshes", 1, 64)):
        raise refuse("params.meshes are .stl or .obj inputs")
    refuse_overwrite(call, "out/assembly.xml", "out/assembly.urdf", "out/assembly.json")
    return _run("python.gfx", "physics_assemble", call)


def odometry_command(call: Any) -> list[str]:
    """``measure.odometry`` through ``tool_run.py odometry`` (``worker/odometry_fit.py``, standard library)."""
    _suffix(call, "log", (".csv",))
    refuse_overwrite(call, "out/odometry.json")
    return _run("python.gfx", "odometry", call)


def physics_keys_command(call: Any) -> list[str]:
    """``physics.keys`` through ``tool_run.py physics_keys`` (``worker/physics_keys.py``, MuJoCo in the graphics Python)."""
    _suffix(call, "model", (".xml",))
    _suffix(call, "trace", (".npz",))
    refuse_overwrite(call, "out/keys.gltf", "out/keys.json")
    return _run("python.gfx", "physics_keys", call)


def fmu_run_command(call: Any) -> list[str]:
    """``fmu.run`` through ``tool_run.py fmu_run`` (``worker/fmu_run.py``, FMPy in the graphics Python)."""
    _suffix(call, "fmu", (".fmu",))
    if "inputs" in call.params:
        _suffix(call, "inputs", (".csv",))
    refuse_overwrite(call, "out/rows.csv", "out/fmu.json")
    return _run("python.gfx", "fmu_run", call)


def grade_measure_command(call: Any) -> list[str]:
    """``measure.grade`` through ``tool_run.py grade_measure`` (``worker/grade_scopes.py``, numpy and Pillow)."""
    _suffix(call, "image", SHEET_SUFFIXES)
    if "reference" in call.params:
        _suffix(call, "reference", SHEET_SUFFIXES)
    refuse_overwrite(call, "out/grade.json", "out/scopes.png")
    return _run("python.gfx", "grade_measure", call)


def print_sheet_command(call: Any) -> list[str]:
    """``image.print_sheet`` through ``tool_run.py print_sheet`` (``worker/print_sheet.py``, Pillow)."""
    _names(call, "images", 1, 144)
    unread = [name for name in call.params["images"] if not str(name).lower().endswith(SHEET_SUFFIXES)]
    if unread:
        raise refuse(f"params.images names {unread[0]}: a card face is {', '.join(SHEET_SUFFIXES)}")
    if "back" in call.params:
        _suffix(call, "back", SHEET_SUFFIXES)
    refuse_overwrite(call, "out/sheets.pdf", "out/sheets.json")
    return _run("python.gfx", "print_sheet", call)


def die_cut_command(call: Any) -> list[str]:
    """``image.die_cut`` through ``tool_run.py die_cut`` (``worker/die_cut.py``, numpy and Pillow)."""
    if ("image" in call.params) == ("frames" in call.params):
        raise refuse("name params.image (one sticker) or params.frames (an animated one)")
    if "image" in call.params:
        _suffix(call, "image", SHEET_SUFFIXES)
    else:
        _names(call, "frames", 2, 90)
    refuse_overwrite(call, "out/die_cut.json", "out/cut.svg", "out/sticker.png", "out/sticker.webp")
    return _run("python.gfx", "die_cut", call)


def comic_balloons_command(call: Any) -> list[str]:
    """``comic.balloons`` through ``tool_run.py comic_balloons`` (``worker/comic_balloons.py``, Pillow)."""
    _suffix(call, "layout", (".json",))
    if "font" in call.params:
        _suffix(call, "font", (".ttf", ".otf"))
    refuse_overwrite(call, "out/balloons.svg", "out/balloons.png", "out/balloons.json")
    return _run("python.gfx", "comic_balloons", call)
def cel_ink_command(call: Any) -> list[str]:
    """``image.cel_ink`` through ``tool_run.py cel_ink`` (``worker/cel_ink.py``, numpy and Pillow)."""
    _suffix(call, "image", SHEET_SUFFIXES)
    if "regions" in call.params:
        _suffix(call, "regions", SHEET_SUFFIXES)
    refuse_overwrite(call, "out/cel_ink.png", "out/cel_ink.json")
    return _run("python.gfx", "cel_ink", call)


def print_export_command(call: Any) -> list[str]:
    """``image.print_export`` through ``tool_run.py print_export`` (``worker/print_export.py``, numpy and Pillow)."""
    _suffix(call, "image", SHEET_SUFFIXES)
    if "lut" in call.params:
        _suffix(call, "lut", (".cube",))
    for key in ("output_profile", "source_profile"):
        if key in call.params:
            _suffix(call, key, (".icc", ".icm"))
    refuse_overwrite(call, "out/print.tif", "out/print.png", "out/print.json")
    return _run("python.gfx", "print_export", call)


#: The files ``media.credentials`` signs and reads (``worker/media_credentials.py``'s ``FORMATS``; a test keeps them equal).
CREDENTIAL_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".gif", ".avif", ".svg", ".mp4", ".mov",
                       ".m4a", ".wav", ".mp3", ".flac", ".pdf")


def stretch_command(call: Any) -> list[str]:
    """``audio.stretch`` through ``tool_run.py stretch`` (``worker/audio_stretch.py``, python-stretch)."""
    one_input(call, "audio")
    if call.params.get("duration_ratio", 1) == 1 and call.params.get("semitones", 0) == 0:
        raise refuse("name params.duration_ratio (not 1) or params.semitones (not 0): otherwise nothing changes")
    refuse_overwrite(call, "out/stretch.wav", "out/stretch.json")
    return _run("python.gfx", "stretch", call)


def credentials_command(call: Any) -> list[str]:
    """``media.credentials`` through ``tool_run.py credentials`` (``worker/media_credentials.py``, c2pa-python)."""
    _suffix(call, "file", CREDENTIAL_SUFFIXES)
    if call.params.get("mode", "sign") == "sign":
        if "cert" not in call.params or "key" not in call.params:
            raise refuse("mode sign names params.cert (the PEM chain, signer first) and params.key (its PEM key)")
        _suffix(call, "cert", (".pem", ".crt"))
        _suffix(call, "key", (".pem", ".key"))
    else:
        for key in ("cert", "key", "alg", "source_type", "title"):
            if key in call.params:
                raise refuse(f"params.{key} is for mode sign only")
    refuse_overwrite(call, "out/credentials.json", *(f"out/signed{suffix}" for suffix in CREDENTIAL_SUFFIXES))
    return _run("python.gfx", "credentials", call)


#: The pictures ``image.calibrate`` reads (``worker/calibrate.py``'s ``SUFFIXES``; a test keeps them equal).
CALIBRATE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff")


def calibrate_command(call: Any) -> list[str]:
    """``image.calibrate`` through ``tool_run.py calibrate`` (``worker/calibrate.py``, GeoCalib on the ML venv)."""
    _suffix(call, "image", CALIBRATE_SUFFIXES)
    refuse_overwrite(call, "out/calibration.json", "out/horizon.png")
    return _run("python.ml", "calibrate", call)


def watercolour_command(call: Any) -> list[str]:
    """``image.watercolour`` through ``tool_run.py watercolour`` (``worker/watercolour.py``, numpy and Pillow)."""
    _suffix(call, "image", SHEET_SUFFIXES)
    refuse_overwrite(call, "out/watercolour.png", "out/watercolour.json")
    return _run("python.gfx", "watercolour", call)


def spring_command(call: Any) -> list[str]:
    """``motion.spring`` through ``tool_run.py spring`` (``worker/spring_motion.py``, numpy)."""
    _suffix(call, "chains", (".json",))
    refuse_overwrite(call, "out/spring.json", "out/spring.curves.jsonl")
    return _run("python.gfx", "spring", call)


def puppet_layers_command(call: Any) -> list[str]:
    """``puppet.from_layers`` through ``tool_run.py puppet_layers`` (``worker/puppet_layers.py``, numpy and Pillow)."""
    _suffix(call, "drawing", (".ora",))
    refuse_overwrite(call, "out/rig.json", "out/layers.json")
    return _run("python.gfx", "puppet_layers", call)


#: The pictures ``image.match`` reads (``worker/match.py``'s ``SUFFIXES``; a test keeps them equal).
MATCH_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff")


def match_command(call: Any) -> list[str]:
    """``image.match`` through ``tool_run.py match`` (``worker/match.py``, DISK and LightGlue on the ML venv)."""
    _suffix(call, "image_a", MATCH_SUFFIXES)
    _suffix(call, "image_b", MATCH_SUFFIXES)
    refuse_overwrite(call, "out/matches.json", "out/matches.png")
    return _run("python.ml", "match", call)


def perspective_command(call: Any) -> list[str]:
    """``image.perspective`` through ``tool_run.py perspective`` (``worker/perspective.py``, numpy)."""
    if "lines" in call.params:
        _suffix(call, "lines", (".json",))
    if "image" in call.params:
        _suffix(call, "image", SHEET_SUFFIXES)
    refuse_overwrite(call, "out/perspective.json", "out/lines.json")
    return _run("python.gfx", "perspective", call)


def audio_separate_command(call: Any) -> list[str]:
    """``audio.separate`` through ``tool_run.py separate`` in the ML venv (``worker/stem_split.py``: Demucs, with
    FFmpeg for the decode)."""
    one_input(call, "audio")
    tool(call, "ffmpeg")
    refuse_overwrite(call, "out/separate.json")
    return _run("python.ml", "separate", call)


def audio_watermark_command(call: Any) -> list[str]:
    """``audio.watermark`` through ``tool_run.py audio_watermark`` in the ML venv (``worker/audio_watermark.py``:
    AudioSeal from its weight set, FFmpeg for the decodes, the resample and the MP3 read-back)."""
    one_input(call, "audio")
    tool(call, "ffmpeg")
    refuse_overwrite(call, "out/marked.wav", "out/watermark.json")
    return _run("python.ml", "audio_watermark", call)


def isolate_voice_command(call: Any) -> list[str]:
    """``audio.isolate_voice`` through ``tool_run.py isolate_voice`` in the ML venv (``worker/voice_isolate.py``: Inworld's
    voice isolator from its weight set, with FFmpeg for the decode)."""
    one_input(call, "audio")
    tool(call, "ffmpeg")
    refuse_overwrite(call, "out/voice.wav", "out/background.wav", "out/isolate.json")
    return _run("python.ml", "isolate_voice", call)


def audio_restore_command(call: Any) -> list[str]:
    """``audio.restore`` through ``tool_run.py restore`` in the ML venv (``worker/speech_restore.py``: LavaSR v2, with
    FFmpeg for the decode)."""
    one_input(call, "audio")
    tool(call, "ffmpeg")
    refuse_overwrite(call, "out/restore.json")
    return _run("python.ml", "restore", call)


def measure_dynamics_command(call: Any) -> list[str]:
    _suffix(call, "model", (".xml",))
    _suffix(call, "trace", (".npz",))
    if "limits" in call.params:
        _suffix(call, "limits", (".json",))
    return [tool(call, "python.gfx"), "-I", DYNAMICS_RUN, "measure", _spec(call)]


def track_ground_command(call: Any) -> list[str]:
    _suffix(call, "people", (".json",))
    _suffix(call, "ground", (".json",))
    return [tool(call, "python.gfx"), "-I", TRACK_GROUND, "place", _spec(call)]


def video_tag_poses_command(call: Any) -> list[str]:
    _suffix(call, "video", (".mp4", ".mov", ".mkv", ".webm"))
    _suffix(call, "camera", (".json",))
    if len(call.params.get("pairs", [])) % 2:
        raise refuse("params.pairs lists tag ids two by two: [a, b, a, b, ...]")
    return [tool(call, "python.vision"), "-I", TAG_POSES, "track", _spec(call)]


def orbit_transfer_command(call: Any) -> list[str]:
    _suffix(call, "orbit", (".json",))
    if ("tof" in call.params) == ("tof_values" in call.params):
        raise refuse("give params.tof or params.tof_values, one of them")
    if call.params["body"] == call.params["target"]:
        raise refuse("params.body and params.target are two different bodies")
    return [tool(call, "python.gfx"), "-I", ORBIT_PLAN, "transfer", _spec(call)]


def orbit_tle_command(call: Any) -> list[str]:
    _suffix(call, "tle", (".txt", ".tle"))
    return [tool(call, "python.gfx"), "-I", ORBIT_PLAN, "tle", _spec(call)]


def mjcf_conveyor_command(call: Any) -> list[str]:
    radius = float(call.params.get("roller_d", 0.05)) / 2
    if "pitch" in call.params and float(call.params["pitch"]) < 2 * radius:
        raise refuse("params.pitch is at least roller_d, or rollers overlap")
    return [tool(call, "python.gfx"), "-I", FACTORY_CELL, "conveyor", _spec(call)]


def measure_clearance_command(call: Any) -> list[str]:
    _suffix(call, "model", (".xml",))
    _suffix(call, "trace", (".npz",))
    _suffix(call, "clearance", (".json",))
    return [tool(call, "python.gfx"), "-I", FACTORY_CELL, "clearance", _spec(call)]


def fracture_crack_command(call: Any) -> list[str]:
    given = [k for k in ("G_c", "G_c_values", "target_crack_length_m", "target_break_time_s") if k in call.params]
    if len(given) != 1:
        raise refuse("give one of params.G_c, G_c_values, target_crack_length_m or target_break_time_s")
    if len(call.params.get("notches", [])) % 4 or len(call.params.get("holes", [])) % 3:
        raise refuse("params.notches is x0, y0, x1, y1 a notch and params.holes x, y, r a hole, flat")
    if len(call.params["size"]) != 2:
        raise refuse("params.size is [width, height] in metres")
    return [tool(call, "python.gfx"), "-I", CRACK, "simulate", _spec(call)]


def mesh_explode_command(call: Any) -> list[str]:
    _suffix(call, "model", (".obj",))
    if ("section_point" in call.params) != ("section_normal" in call.params):
        raise refuse("give params.section_point and section_normal together")
    if "mates" in call.params:
        _suffix(call, "mates", (".json",))
        if "mating" in call.params:
            raise refuse("give params.mates or mating touching, not both")
    return [tool(call, "python.gfx"), "-I", EXPLODE, "views", _spec(call)]


def thermal_register_command(call: Any) -> list[str]:
    _suffix(call, "thermal", (".npz", ".tif", ".tiff"))
    _suffix(call, "sim", (".npz",))
    for key in ("marks", "grid_marks"):
        if len(call.params[key]) != 8:
            raise refuse(f"params.{key} is four points, x, y each, flat")
    return [tool(call, "python.gfx"), "-I", THERMAL, "register", _spec(call)]
