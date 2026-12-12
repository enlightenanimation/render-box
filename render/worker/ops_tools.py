"""The command builders of the CPU tool ops on ``render-cpu-film``: code to video and image, vector, image and ML.

``ops.py`` imports this module lazily, only when such a call's command is built. Each builder takes the worker's call
and returns the argv the worker runs with ``cwd`` = ``/work/scratch``, where the call's inputs sit at their names, and
refuses what it will not run with ``protocol.RenderRefusal`` (``OP_NOT_ALLOWED``) naming the parameter. No builder runs
a shell.

Two shapes:

- a single program with arguments made from the op table's enums, numbers and input names: ``mermaid.render``
  (mermaid-cli in the image's Chrome), ``graphviz.render`` (``dot``), ``typst.compile`` (``typst``), ``svg.render``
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
  ``image.geometry`` with ``moge``'s code, ``image.lift_to_splat``, ``video.portrait_animate`` with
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
- ``mmdc`` and ``mmdc.config``, ``dot``, ``typst`` and ``fonts``, ``resvg``, ``rsvg-convert``, ``node``, ``bash``.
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
               "video.segment": "video_segment", "audio.transcribe": "transcribe", "physics.control": "control"}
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
    _suffix(call, "source", (".wav",))
    _suffix(call, "target", (".wav",))
    tool(call, "openvoice")
    return _run("python.ml", "voice_convert", call)


#: The params each ``audio.clean`` method reads; another method's param is refused by name rather than ignored.
CLEAN_PARAMS = {"deepfilternet3": ("atten_limit_db", "postfilter"), "ffmpeg_afftdn": ("reduction_db", "highpass_hz")}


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
        _suffix(call, "layout", (".svg", ".json"))
        if len(p.get("expect") or []) > 64 or any(len(x) > 200 for x in p.get("expect") or []):
            raise refuse("params.expect lists at most 64 texts of at most 200 characters")
    refuse_overwrite(call, "out/metrics.json")
    return _run("python.gfx", f"measure_{name}", call)


def face_match_command(call: Any) -> list[str]:
    """A face in ``subject`` against the one in ``reference`` (``worker/media_match.py``)."""
    one_input(call, "subject")
    one_input(call, "reference")
    return _run("python.vision", "face_match", call)


def face_readback_command(call: Any) -> list[str]:
    """A rendered face read back with the Face Landmarker (``worker/media_match.py``)."""
    one_input(call, "video")
    if "audio" in call.params:
        one_input(call, "audio")
    if "track" in call.params:
        _suffix(call, "track", (".json",))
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


def pose_track_command(call: Any) -> list[str]:
    """A filmed body and face read into a BVH clip, a motion file and face curves (``worker/pose_track.py`` through
    ``tool_run.py pose_track`` on ``python.vision``, which carries MediaPipe)."""
    one_input(call, "video")
    return _run("python.vision", "pose_track", call)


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


def inpaint_command(call: Any) -> list[str]:
    one_input(call, "image")
    one_input(call, "mask")
    return _run("python.ml", "inpaint", call)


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


def direct_command(call: Any) -> list[str]:
    """A direction performed word by word on Qwen3-TTS and heard back with whisper.cpp (``ml_media.py direct``)."""
    _suffix(call, "script", (".json",))
    return _ml("direct", call, "whisper")


def lip_sync_command(call: Any) -> list[str]:
    one_input(call, "audio")
    return _ml("lip_sync", call)


def portrait_animate_command(call: Any) -> list[str]:
    """A still face driven by a performance clip (``ml_media.py portrait_animate``): LivePortrait's code, its human
    parts only, from the ``liveportrait`` folder."""
    one_input(call, "source")
    one_input(call, "driving")
    return _ml("portrait_animate", call, "liveportrait")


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
    return _ml("geometry", call, "moge")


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


def _motion_input(call: Any, key: str) -> None:
    _suffix(call, key, (".npz", ".json"))
    if str(call.params[key]).endswith(".npz") and "model" not in call.params:
        raise refuse(f"params.{key} is a rows.npz, which is replayed in its model: name the model")


def physics_fit_command(call: Any) -> list[str]:
    _suffix(call, "model", (".xml",))
    _suffix(call, "fit", (".json",))
    _motion_input(call, "target")
    return [tool(call, "python.gfx"), "-I", FIT_RUN, "fit", _spec(call)]


def trajectory_command(call: Any) -> list[str]:
    if "model" in call.params:
        _suffix(call, "model", (".xml",))
    _motion_input(call, "target")
    _motion_input(call, "candidate")
    refuse_overwrite(call, "out/metrics.json")
    return [tool(call, "python.gfx"), "-I", FIT_RUN, "measure", _spec(call)]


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
