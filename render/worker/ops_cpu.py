"""The CPU tool ops' command builders on ``render-cpu-film``: ``ffmpeg.run``, ``blender.preview`` and ``blender.render``.

``ops.py`` imports this module lazily, only when such a call's command is built. Each builder takes the worker's call
and return the argv the worker runs with ``cwd`` = ``/work/scratch``, where the call's inputs sit at their names.
None runs a shell. A call the builder will not run raises ``protocol.RenderRefusal`` with ``OP_NOT_ALLOWED`` (or
``OUTPUT_SLOTS_EXCEEDED`` for a frame range that cannot fit its slots), naming what it refused.

The image recipe (``images/render_cpu.sh``) unpacks the LGPL FFmpeg and the unmodified Blender out of the pinned GPU
tools tarball to the paths the GPU node uses, ``/opt/render/bin/ffmpeg`` and ``/opt/render/blender/blender``, so both
tiers run the same two binaries. The distribution's FFmpeg beside them (GPL, with x264, x265, VP9 and SVT-AV1) is the
kernel's and the structured media ops' (``ops_media``); ``ffmpeg.run`` never runs it.

``ffmpeg_command(call)``: first refuses, by name, every part of ``params.args`` that needs a GPU (the NVENC and CUVID
codecs, the CUDA filters and the hardware-device options; no GPU is offered); then applies the one LGPL
allowlist, ``ops_gpu.ffmpeg_command``, whose options, codecs, formats, filters, inputs and ``out/`` outputs are the
rule for both builds; ``-protocol_whitelist file,pipe`` then goes before every input (``call_inputs.guard_inputs``).

``blender_preview_command(call)``: the argv ``blender_render_command`` builds, with the patch's engine the call's (Cycles unless it says ``BLENDER_EEVEE``),
``samples`` (1 to 16, required) and the frame range (required). The scene is the ``blend`` input, or Blender's empty
startup scene, and an optional ``script`` input (Python run inside Blender) builds or changes it: code to image and
video with no ``.blend`` at all. One of the two is required. The scene rule runs last, so Cycles renders at
``params.samples`` on the device the shared rule picks (the CPU, or OptiX when the machine has an NVIDIA GPU) whatever
the script set; the frame count must fit the call's output slots (all but the log's).

``blender_render_command(call)``: the final frames of the same scene, ``ops_gpu.blender_argv``'s ``blender -b
--factory-startup --disable-autoexec -noaudio [<blend>] --python-exit-code 3 [--python <script>] -o out/frame_####
--python blender_scene.py -a -- --compute cpu --patch <json>``: the preview's blend and script inputs, then the scene
rule every Blender path shares (``blender_scene.py``, GPL-3.0-or-later from render-box-blender, applying
``scene_rule``: the patch a session call would send, and the CPU device rule), so a
one-shot render equals a ``blender.render`` session's render of the same patch. The patch is the call's ``engine``
(``CYCLES`` when it names none, or ``BLENDER_EEVEE``), ``samples`` (1 to ``RENDER_SAMPLES``, required), the frame range (required), and any of ``denoise``
(OpenImageDenoise on the CPU), ``format`` (``PNG``, the default, or ``OPEN_EXR``), ``resolution_x``, ``resolution_y``
and ``resolution_percentage``.
Cycles renders on any machine. EEVEE renders on a GPU machine only (``scene_rule``'s CPU rule; the engine binds such a
call to one, ``ops.gpu_bound``), takes no ``denoise``, ``noise_limit``, ``passes`` or ``splats`` (``CYCLES_ONLY``), and fails
``EEVEE_UNAVAILABLE`` rather than draw a Cycles frame. One image a frame, ``out/frame_NNNN.png`` or ``.exr``.
"""
from __future__ import annotations

import re

from typing import Any

from ..protocol import RenderRefusal
from . import blender_extension_set, ops_gpu, scene_rule
from .call_inputs import guard_inputs, input_names, output_room, refuse_overwrite, tool

BLENDER_OUTPUT = ops_gpu.BLENDER_OUTPUT
MAX_PREVIEW_SAMPLES = 16
#: ``blender.render``'s samples bound: Cycles' own default sample count, which adaptive sampling usually stops short of.
RENDER_SAMPLES = 4096
#: The engines ``blender.preview`` and ``blender.render`` offer: Cycles (the default, on any machine) and EEVEE (on a GPU
#: machine only: ``ops.eevee_needs_gpu`` binds such a call to one, and ``scene_rule`` refuses it anywhere else).
#: Workbench is not offered.
CALL_ENGINES = ("CYCLES", scene_rule.EEVEE)
#: What an EEVEE ``blender.render`` call may not ask, with why: each is Cycles' own.
CYCLES_ONLY = {"denoise": "OpenImageDenoise runs on Cycles' frames",
               "noise_limit": "only Cycles stops at a noise limit", "passes": "the depth and object-id passes are "
               "Cycles'", "splats": "Cycles draws the splats"}
#: ``blender.render``'s params that are the scene patch (the rest name its inputs).
RENDER_PATCH = ("samples", "frame_start", "frame_end", "denoise", "noise_limit", "format", "resolution_x",
                "resolution_y", "resolution_percentage")

#: Codecs that need the GPU node: NVENC encoders and CUVID decoders.
GPU_CODECS = frozenset({"h264_nvenc", "hevc_nvenc", "av1_nvenc", "h264_cuvid", "hevc_cuvid", "av1_cuvid",
                        "vp9_cuvid", "mjpeg_cuvid", "mpeg2_cuvid", "mpeg4_cuvid", "vc1_cuvid", "vp8_cuvid"}
                       | {c for c in ops_gpu.CODECS if c.endswith(("_nvenc", "_cuvid"))})
#: Filters that need a CUDA device or move frames to and from one.
GPU_FILTERS = frozenset({"hwupload", "hwdownload", "hwupload_cuda", "hwmap"}
                        | {f for f in ops_gpu.FILTERS if f.endswith("_cuda")})
#: Options that name a hardware device.
GPU_OPTIONS = frozenset({"hwaccel", "hwaccel_output_format", "hwaccel_device", "init_hw_device", "filter_hw_device",
                         "gpu"})

_WORD_RE = re.compile(r"[A-Za-z0-9_]+")


def _refuse(message: str, code: str = "OP_NOT_ALLOWED") -> RenderRefusal:
    return RenderRefusal(code, message, 403)


def _needs_gpu(name: str, what: str) -> RenderRefusal:
    return _refuse(f"{what} {name} needs a GPU, and ffmpeg.run runs on the CPU: use libsvtav1, or media.transcode, whose "
                   "row names the codecs this image has")


def ffmpeg_command(call: Any) -> list[str]:
    """The CPU ``ffmpeg.run`` argv: nothing that needs a GPU, then the LGPL allowlist of ``ops_gpu``."""
    args = call.params.get("args")
    if isinstance(args, list) and all(isinstance(a, str) for a in args):
        lavfi_next = False
        for k, token in enumerate(args):
            if not token.startswith("-") or token == "-":
                continue
            base = token[1:].split(":", 1)[0]
            value = args[k + 1] if k + 1 < len(args) else ""
            if base in GPU_OPTIONS:
                raise _needs_gpu(token, "option")
            if base in ops_gpu.CODEC_OPTIONS and value in GPU_CODECS:
                raise _needs_gpu(value, "codec")
            if base in ops_gpu.FILTER_OPTIONS or (base == "i" and lavfi_next):
                for word in _WORD_RE.findall(value):
                    if word in GPU_FILTERS:
                        raise _needs_gpu(word, "filter")
            if base == "i":
                lavfi_next = False
            elif base == "f":
                lavfi_next = value == "lavfi"
    return guard_inputs(ops_gpu.ffmpeg_command(call))


def _scene_inputs(call: Any, op: str) -> tuple[str | None, str | None]:
    """The call's ``blend`` and ``script`` inputs, at least one of them, each one of the call's inputs."""
    p = call.params
    names = input_names(call)
    blend, script = p.get("blend"), p.get("script")
    if blend is None and script is None:
        raise _refuse(f"{op} needs params.blend, params.script or both")
    for key, value in (("blend", blend), ("script", script)):
        if value is not None and (not isinstance(value, str) or value.startswith("-") or value not in names):
            raise _refuse(f"params.{key} is one of the call's inputs")
    if script is not None and not script.endswith(".py"):
        raise _refuse("params.script is a Python file (.py)")
    return blend, script


def call_engine(params: Any, op: str) -> str:
    """The engine a ``blender.preview`` or ``blender.render`` call draws with: its ``engine``, Cycles when it names
    none. Anything else is refused by name."""
    engine = params.get("engine", "CYCLES")
    if engine not in CALL_ENGINES:
        raise _refuse(f"params.engine is one of {', '.join(CALL_ENGINES)}: {op} offers no other engine")
    return engine


def call_extensions(params: Any) -> list[str]:
    """``params.extensions``: ids from the image's pinned Blender extension set (``blender_extension_set.py``), none
    twice. An id the set does not hold is refused by name before any machine starts."""
    try:
        return blender_extension_set.checked(params.get("extensions"))
    except blender_extension_set.ExtensionError as error:
        raise _refuse(str(error)) from None


def blender_preview_command(call: Any) -> list[str]:
    """The headless CPU ``blender.preview`` argv for the call's blend file and/or script, frame range and samples."""
    p = call.params
    blend, script = _scene_inputs(call, "blender.preview")
    start, end = p.get("frame_start"), p.get("frame_end")
    for name, value in (("frame_start", start), ("frame_end", end)):
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise _refuse(f"params.{name} is a frame number")
    if end < start:
        raise _refuse("params.frame_end comes before params.frame_start")
    frames, room = end - start + 1, output_room(call)
    if frames > room:
        raise _refuse(f"{frames} frames do not fit the call's {room} output slots", "OUTPUT_SLOTS_EXCEEDED")
    samples = p.get("samples")
    if not isinstance(samples, int) or isinstance(samples, bool) or not 1 <= samples <= MAX_PREVIEW_SAMPLES:
        raise _refuse(f"params.samples is a whole number from 1 to {MAX_PREVIEW_SAMPLES}: a preview; blender.render "
                      f"renders final frames at up to {RENDER_SAMPLES}")
    patch = scene_rule.validate_patch({"engine": call_engine(p, "blender.preview"), "samples": samples,
                                       "frame_start": start, "frame_end": end},
                                      compute="cpu", max_samples=MAX_PREVIEW_SAMPLES)
    return ops_gpu.blender_argv(tool(call, "blender"), blend, patch, "cpu", script, extensions=call_extensions(p))


def render_patch(params: Any) -> dict[str, Any]:
    """``blender.render``'s scene patch from its params, the same for a one-shot render and a warm scene's: the call's
    engine (Cycles when it names none) and the ``RENDER_PATCH`` keys the call names (its ``blend`` and ``script`` name
    inputs, not the scene)."""
    return {"engine": call_engine(params, "blender.render"),
            **{key: params[key] for key in RENDER_PATCH if key in params}}


def blender_render_command(call: Any) -> list[str]:
    """The headless CPU ``blender.render`` argv: the preview's inputs, then the shared scene rule with the call's patch."""
    p = call.params
    blend, script = _scene_inputs(call, "blender.render")
    if "frame_start" not in p or "frame_end" not in p or "samples" not in p:
        raise _refuse("blender.render needs params.frame_start, params.frame_end and params.samples")
    patch = render_patch(p)
    if patch["engine"] != "CYCLES":
        for key, why in CYCLES_ONLY.items():
            if p.get(key):
                raise _refuse(f"params.{key} needs engine CYCLES: {why}")
    try:
        patch = scene_rule.validate_patch(patch, compute="cpu", max_samples=RENDER_SAMPLES)
    except scene_rule.PatchError as error:
        raise _refuse(str(error)) from None
    trace, passes = bool(p.get("trace")), bool(p.get("passes"))
    molecules = molecule_inputs(call)
    liquid, smoke = bool(p.get("liquid")), bool(p.get("smoke"))
    reports = [name for name, wanted in (("the trace", trace), ("the molecule report", molecules),
                                         ("the liquid report", liquid), ("the smoke report", smoke),
                                         ("the pass record", passes)) if wanted]
    frames, room = patch["frame_end"] - patch["frame_start"] + 1, output_room(call)
    # passes: each frame writes its depth and object-id files beside its colour (blender_passes.py)
    if frames * (PASS_FILES if passes else 1) + len(reports) > room:
        raise _refuse(f"{frames} frames{' with their passes' if passes else ''}"
                      f"{''.join(' and ' + name for name in reports)} do not fit the call's {room} output slots",
                      "OUTPUT_SLOTS_EXCEEDED")
    if trace:
        refuse_overwrite(call, "out/trace.json")
    if molecules:
        refuse_overwrite(call, "out/molecules.json")
    if liquid:
        refuse_overwrite(call, "out/liquid.json")
    if smoke:
        refuse_overwrite(call, "out/smoke.json")
    if passes:
        refuse_overwrite(call, "out/passes.json", *(f"out/{kind}_{n:04d}.{ext}" for n in range(
            patch["frame_start"], patch["frame_end"] + 1) for kind, ext in (("depth", "exr"), ("object_id", "png"))))
    return ops_gpu.blender_argv(tool(call, "blender"), blend, patch, "cpu", script, trace=trace,
                                splats=splat_inputs(call), molecules=molecules,
                                molnodes=tool(call, "molnodes") if molecules else None, liquid=liquid, passes=passes,
                                extensions=call_extensions(p), smoke=smoke)


#: The files one frame writes with ``passes: true``: its colour, ``depth_NNNN.exr`` and ``object_id_NNNN.png``.
PASS_FILES = 3


#: The most splat files one ``blender.render`` call imports.
MAX_SPLATS = 16


def splat_inputs(call: Any) -> list[str]:
    """``params.splats``: each one of the call's inputs, a ``.ply`` or ``.spz`` Gaussian splat file, at most
    ``MAX_SPLATS`` and none twice; ``worker/blender_splats.py`` imports them before the call's script."""
    splats = call.params.get("splats") or []
    names = input_names(call)
    if not isinstance(splats, list) or len(splats) > MAX_SPLATS or len(set(splats)) != len(splats):
        raise _refuse(f"params.splats lists at most {MAX_SPLATS} different inputs")
    for value in splats:
        if not isinstance(value, str) or value.startswith("-") or value not in names:
            raise _refuse("each of params.splats is one of the call's inputs")
        if not value.lower().endswith((".ply", ".spz")):
            raise _refuse(f"{value} is not a splat file: params.splats names .ply or .spz inputs")
    return splats


#: The most structure files one ``blender.render`` call imports.
MAX_MOLECULES = 16


def molecule_inputs(call: Any) -> list[str]:
    """``params.molecules``: each one of the call's inputs, a ``.pdb``, ``.cif`` or ``.mmcif`` structure or an
    ``.extxyz`` or ``.xyz`` trajectory, at most
    ``MAX_MOLECULES`` and none twice; ``worker/blender_molecules.py`` imports and checks them before the call's script."""
    molecules = call.params.get("molecules") or []
    names = input_names(call)
    if not isinstance(molecules, list) or len(molecules) > MAX_MOLECULES or len(set(molecules)) != len(molecules):
        raise _refuse(f"params.molecules lists at most {MAX_MOLECULES} different inputs")
    for value in molecules:
        if not isinstance(value, str) or value.startswith("-") or value not in names:
            raise _refuse("each of params.molecules is one of the call's inputs")
        if not value.lower().endswith((".pdb", ".cif", ".mmcif", ".extxyz", ".xyz")):
            raise _refuse(f"{value} is not a structure file: params.molecules names .pdb, .cif or .mmcif structures "
                          "or .extxyz or .xyz trajectories")
    return molecules
