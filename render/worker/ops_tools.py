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
  ``video.grade_match``, ``video.relight``, ``video.interpolate``, ``video.upscale`` with ``seedvr2``'s code);
- ``mmdc`` and ``mmdc.config``, ``dot``, ``typst`` and ``fonts``, ``resvg``, ``rsvg-convert``, ``node``, ``bash``.
"""
from __future__ import annotations

import json
import os
from typing import Any, Mapping

from ..protocol import ML_SET_ABSENT, carried, default_video_codec, missing_encoder_message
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
               "video.segment": "video_segment", "audio.transcribe": "transcribe"}
#: The interpreter a model session's resident process runs in, by its record name: the one its op's one-shot builder
#: names, so a session call runs the verb exactly as a one-shot call does (the ML interpreter unless named here).
SERVE_PYTHON = {"audio.transcribe": "python"}


def serve_command(op: str, tools: Mapping[str, str | None]) -> list[str]:
    """The resident process of a model session for ``op``: ``tool_run.py serve <verb>`` in its op's interpreter, from
    the session's record ``tools`` (``protocol.image_carries``)."""
    return [tools[SERVE_PYTHON.get(op, "python.ml")], "-I", TOOL_RUN, "serve", MODEL_VERBS[op]]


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


def face_match_command(call: Any) -> list[str]:
    """A face in ``subject`` against the one in ``reference`` (``worker/media_match.py``)."""
    one_input(call, "subject")
    one_input(call, "reference")
    return _run("python.vision", "face_match", call)


def speaker_match_command(call: Any) -> list[str]:
    one_input(call, "subject")
    one_input(call, "reference")
    return _run("python.ml", "speaker_match", call)


def depth_command(call: Any) -> list[str]:
    one_input(call, "video")
    return _run("python.ml", "depth", call)


def inpaint_command(call: Any) -> list[str]:
    one_input(call, "image")
    one_input(call, "mask")
    return _run("python.ml", "inpaint", call)


# -- the ML set: audio.speak, video.lip_sync, video.grade_match, video.relight, video.interpolate, video.upscale ----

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


def lip_sync_command(call: Any) -> list[str]:
    one_input(call, "audio")
    return _ml("lip_sync", call)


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
