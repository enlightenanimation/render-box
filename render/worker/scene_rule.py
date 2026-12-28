"""The one Blender scene rule every render path shares, in plain Python: which device renders, and what a call may
change. ``blender_scene.py`` applies it inside Blender.

Three paths use it, so a one-shot render, a session render and the node's boot probe can never disagree:

- **One-shot** (``blender.render`` on the CPU class, through ``ops_cpu.blender_render_command``, and the kept GPU row
  ``blender.render.gpu``, through ``ops_gpu.blender_command``): Blender runs this file as a script after loading the
  call's blend file (and, on the CPU, after the call's own script), ``blender -b … [<blend>] --python-exit-code 3
  [--python <script>] -o out/frame_#### --python blender_scene.py -a -- --compute cpu|gpu --patch '<json>'``; the
  script applies the patch and the device rule, then ``-a`` renders the patched frame range.
- **Session** (``session_blender.py``, inside the long-lived Blender of ``session_server.py``): ``apply`` before each
  render and ``Undo.restore`` after it, so every session render is the loaded file plus that call's own patch and
  nothing a previous call changed. A session's result therefore never depends on its history. The session's op row
  bounds its samples (``max_samples``, its ``samples`` param's maximum: 16 for ``blender.preview``, 4096 for
  ``blender.render``).
- **Probe** (``blender_probe.py``, run by ``gpu_start.sh`` on every GPU node boot; with ``--compute cpu`` it renders
  the engines the CPU rule allows, Cycles alone).

**The device rule** (``compute``):

- ``gpu``: Cycles renders with OptiX on the node's GPU and on nothing else. The rule selects every OptiX device and
  only those, prints ``BLENDER_DEVICE OPTIX <names>`` to the call's log, and raises ``BLENDER_OPTIX_UNAVAILABLE`` when
  Cycles lists none, which ``--python-exit-code 3`` turns into a failed call rather than a CPU render billed at the GPU
  node's rate. EEVEE and Workbench render through Blender's GPU backend; after the first frame the process's mapped
  libraries must include NVIDIA's (``gpu_libraries``), otherwise the render stops (exit 3) with ``EEVEE_UNAVAILABLE``
  for EEVEE and ``BLENDER_GPU_UNAVAILABLE`` for Workbench: a software renderer on a GPU node is never billed as a GPU
  render.
- ``cpu``: Cycles on the CPU device with every core of the worker (``threads_mode`` ``AUTO``, whatever the file saved)
  and, when the patch denoises, OpenImageDenoise on the CPU. One image serves both machine kinds, so on a machine with
  an NVIDIA GPU (``nvidia_gpu_present``) that Cycles lists as an OptiX device the rule renders on OptiX instead, only
  the OptiX devices selected, denoising on the GPU allowed, and prints ``BLENDER_DEVICE OPTIX <names>`` as ``gpu`` does.
  A GPU Cycles cannot use as OptiX prints one ``BLENDER_DEVICE CPU`` line saying so and renders on the CPU: the
  customer's job never fails for it. A machine with no GPU pays one file check and prints what it always did.
  EEVEE is the second engine, on a machine with an NVIDIA GPU only (13 Dec 2026): an ``engine`` patch of EEVEE,
  or a file whose engine is EEVEE when the call names none, stops with ``BLENDER_ENGINE_NEEDS_GPU`` (exit 3) on a
  machine without one, before any frame, because the image carries Mesa's GL but no proof that EEVEE renders headless
  on it and a software frame is never billed as a render. On a GPU machine EEVEE draws through Blender's GPU backend
  and prints ``BLENDER_DEVICE EEVEE``; an EEVEE that cannot start there, or that drew through anything but NVIDIA's
  driver, stops with ``EEVEE_UNAVAILABLE`` (exit 3). It is never replaced by a Cycles frame. Workbench is not rendered
  here: its patch, or a file saved with it, stops with ``BLENDER_ENGINE_NEEDS_GPU``; a caller sends ``engine: CYCLES``
  or ``BLENDER_EEVEE`` to render such a file.

Both rules refuse a file that asks more Cycles samples than the op allows (``max_samples``, ``BLENDER_SAMPLES``) when
the patch names none, so a render never runs at a file's own 4096 samples on an op that promised fewer.

**The patch** (``validate_patch``: ``ops_gpu``, ``ops_cpu`` and ``session_server`` check a call here before any
Blender starts). Its keys are the ``blender.render`` session family's (``protocol.SESSION_FAMILIES``; the
``blender`` family's are the same less ``denoise`` and ``format``), which the gateway checks with
``protocol.check_patch`` before a call reaches a worker, every one optional:

- ``engine``: ``CYCLES`` | ``BLENDER_EEVEE`` | ``BLENDER_WORKBENCH`` (Blender 5's ids); absent, the file's own;
- ``samples``: 1 to ``max_samples`` (the op's bound, at most 65536; Cycles' samples, EEVEE's ``taa_render_samples``;
  Workbench has none);
- ``frame_start``, ``frame_end``: the frame range, both or neither;
- ``camera``: the name of a camera object in the file;
- ``resolution_x``, ``resolution_y``: 16 to 16384 pixels; ``resolution_percentage``: 1 to 100;
- ``transforms``: ``{object: {location?, rotation_euler?, scale?: [x, y, z]}}``;
- ``materials``: ``{material: {"<node>/<input>": number or [4 numbers]}}``, a node input's ``default_value``;
- ``visibility``: ``{object: true | false}``, whether the object renders;
- ``denoise``: true or false, Cycles' OpenImageDenoise on the final frames; absent, the file's own setting;
- ``format``: ``PNG`` (default) or ``OPEN_EXR``, one image a frame.

``media`` (a model provider every op may name) means nothing to Blender and is dropped. At most ``MAX_TARGETS`` objects
and material inputs in all; names are Blender names (1 to 63 characters). A name the file does not hold stops the
render with ``BLENDER_PATCH_TARGET_MISSING`` naming it. Frames are PNG unless the patch names ``OPEN_EXR``, so the
output rule never depends on the file.
"""
from __future__ import annotations

import math
import os
from typing import Any, Mapping

ENGINES = ("CYCLES", "BLENDER_EEVEE", "BLENDER_WORKBENCH")
#: The engines each device rule renders (the module docstring). Under ``cpu`` EEVEE needs a machine with an NVIDIA GPU
#: (``machine_refusal``); what an op offers of these is its own row's choice.
COMPUTE_ENGINES = {"cpu": ("CYCLES", "BLENDER_EEVEE"), "gpu": ENGINES}
EEVEE = "BLENDER_EEVEE"
COMPUTE = tuple(COMPUTE_ENGINES)
FORMATS = ("PNG", "OPEN_EXR")
MAX_SAMPLES = 65536
MAX_TARGETS = 256
MAX_FRAME = 1_000_000
OPTIX_UNAVAILABLE = "BLENDER_OPTIX_UNAVAILABLE"
GPU_UNAVAILABLE = "BLENDER_GPU_UNAVAILABLE"
TARGET_MISSING = "BLENDER_PATCH_TARGET_MISSING"
ENGINE_NEEDS_GPU = "BLENDER_ENGINE_NEEDS_GPU"
#: EEVEE could not start on a GPU machine, or drew through a software backend there. Never answered with Cycles.
EEVEE_UNAVAILABLE = "EEVEE_UNAVAILABLE"
TOO_MANY_SAMPLES = "BLENDER_SAMPLES"
#: Blender's exit code when this script raises or refuses (``--python-exit-code``).
EXIT_CODE = 3
MAX_RESOLUTION = 16384
TRANSFORM_KEYS = ("location", "rotation_euler", "scale")
PATCH_KEYS = frozenset({"engine", "samples", "frame_start", "frame_end", "camera", "resolution_x", "resolution_y",
                        "resolution_percentage", "transforms", "materials", "visibility", "denoise", "noise_limit",
                        "format"})
#: Keys a call may carry that the patch drops: the op-wide model provider.
DROPPED_KEYS = frozenset({"media"})
#: Library names in ``/proc/self/maps`` that mean NVIDIA's GL or Vulkan driver, and those that mean a software one.
NVIDIA_LIBS = ("libnvidia-", "_nvidia.so", "libcuda.so")
SOFTWARE_LIBS = ("swrast", "llvmpipe", "libgallium", "softpipe", "libvulkan_lvp")


#: What an NVIDIA GPU leaves on a machine whose driver is loaded: the first device file, and the driver's per-GPU
#: folder. Either is enough; a test points them elsewhere.
NVIDIA_DEVICE_FILE = "/dev/nvidia0"
NVIDIA_GPU_DIR = "/proc/driver/nvidia/gpus"


class PatchError(ValueError):
    """A patch or device request this rule refuses, by name."""


def _whole(value: Any, name: str, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise PatchError(f"{name} is a whole number from {low} to {high}")
    return value


def _name(value: Any, what: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= 63 or value != value.strip():
        raise PatchError(f"{what} {value!r} is not a Blender name (1 to 63 characters)")
    return value


def _numbers(value: Any, what: str, sizes: tuple[int, ...]) -> list[float] | float:
    """A finite number (when ``1`` is an allowed size) or a list of finite numbers of one of ``sizes``."""
    if isinstance(value, bool):
        raise PatchError(f"{what} is a number or a list of numbers")
    if isinstance(value, (int, float)):
        if 1 not in sizes or not math.isfinite(value):
            raise PatchError(f"{what} is {' or '.join(str(s) for s in sizes)} finite numbers")
        return float(value)
    if (not isinstance(value, list) or len(value) not in sizes
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in value)):
        raise PatchError(f"{what} is {' or '.join(str(s) for s in sizes)} finite numbers")
    return [float(v) for v in value]


def _names_map(patch: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    value = patch[key]
    if not isinstance(value, Mapping):
        raise PatchError(f"{key} maps Blender names to their changes")
    for name in value:
        _name(name, key)
    return value


def validate_patch(patch: Any, *, compute: str, max_samples: int = MAX_SAMPLES) -> dict[str, Any]:
    """The patch, checked and normalized; ``PatchError`` names the first thing refused. ``max_samples`` is the op's
    bound on ``samples``."""
    if compute not in COMPUTE:
        raise PatchError(f"compute is one of {', '.join(COMPUTE)}")
    if not isinstance(patch, Mapping):
        raise PatchError("a patch is a JSON object")
    unknown = sorted(set(patch) - PATCH_KEYS - DROPPED_KEYS)
    if unknown:
        raise PatchError(f"a patch has no {', '.join(unknown)}; it may set {', '.join(sorted(PATCH_KEYS))}")
    out: dict[str, Any] = {}
    if "engine" in patch:
        if patch["engine"] not in ENGINES:
            raise PatchError(f"engine is one of {', '.join(ENGINES)}")
        if patch["engine"] not in COMPUTE_ENGINES[compute]:
            raise PatchError(f"{ENGINE_NEEDS_GPU}: {patch['engine']} is not rendered here; "
                             f"engine is {', '.join(COMPUTE_ENGINES[compute])}")
        out["engine"] = patch["engine"]
    if "samples" in patch:
        out["samples"] = _whole(patch["samples"], "samples", 1, min(max_samples, MAX_SAMPLES))
    if "denoise" in patch:
        if not isinstance(patch["denoise"], bool):
            raise PatchError("denoise is true or false")
        out["denoise"] = patch["denoise"]
    if "noise_limit" in patch:
        limit = patch["noise_limit"]
        if isinstance(limit, bool) or not isinstance(limit, (int, float)) or not 0.001 <= limit <= 0.5:
            raise PatchError("noise_limit is a number from 0.001 to 0.5")
        out["noise_limit"] = float(limit)
    if "format" in patch:
        if patch["format"] not in FORMATS:
            raise PatchError(f"format is one of {', '.join(FORMATS)}")
        out["format"] = patch["format"]
    if ("frame_start" in patch) != ("frame_end" in patch):
        raise PatchError("frame_start and frame_end come together")
    if "frame_start" in patch:
        out["frame_start"] = _whole(patch["frame_start"], "frame_start", 0, MAX_FRAME)
        out["frame_end"] = _whole(patch["frame_end"], "frame_end", 0, MAX_FRAME)
        if out["frame_end"] < out["frame_start"]:
            raise PatchError("frame_end comes before frame_start")
    if "camera" in patch:
        out["camera"] = _name(patch["camera"], "camera")
    for key in ("resolution_x", "resolution_y"):
        if key in patch:
            out[key] = _whole(patch[key], key, 16, MAX_RESOLUTION)
    if "resolution_percentage" in patch:
        out["resolution_percentage"] = _whole(patch["resolution_percentage"], "resolution_percentage", 1, 100)
    targets = 0
    if "transforms" in patch:
        out["transforms"] = {}
        for name, change in _names_map(patch, "transforms").items():
            if not isinstance(change, Mapping) or not change or set(change) - set(TRANSFORM_KEYS):
                raise PatchError(f"transforms.{name} changes some of {', '.join(TRANSFORM_KEYS)}")
            out["transforms"][name] = {key: _numbers(change[key], f"{name}.{key}", (3,))
                                       for key in TRANSFORM_KEYS if key in change}
            targets += 1
    if "visibility" in patch:
        out["visibility"] = {}
        for name, shown in _names_map(patch, "visibility").items():
            if not isinstance(shown, bool):
                raise PatchError(f"visibility.{name} is true or false")
            out["visibility"][name] = shown
            targets += 1
    if "materials" in patch:
        out["materials"] = {}
        for name, inputs in _names_map(patch, "materials").items():
            if not isinstance(inputs, Mapping) or not inputs:
                raise PatchError(f"material {name} sets at least one \"<node>/<input>\"")
            row = {}
            for path, value in inputs.items():
                node, slash, socket = str(path).partition("/")
                if not slash:
                    raise PatchError(f"{name}: {path!r} is \"<node>/<input>\"")
                _name(node, "node")
                _name(socket, "input")
                row[path] = _numbers(value, f"{name}/{path}", (1, 4))
                targets += 1
            out["materials"][name] = row
    if targets > MAX_TARGETS:
        raise PatchError(f"a patch changes at most {MAX_TARGETS} objects and material inputs")
    return out


def gpu_libraries(maps: str | None = None) -> str:
    """``nvidia`` when this process has NVIDIA's GL or Vulkan driver mapped, ``software`` for Mesa's software
    renderers, ``none`` otherwise. Read from ``/proc/self/maps`` after a frame has rendered."""
    if maps is None:
        try:
            with open("/proc/self/maps") as stream:
                maps = stream.read()
        except OSError:
            return "none"
    names = {line.rsplit("/", 1)[-1] for line in maps.splitlines() if "/" in line}
    if any(any(mark in name for mark in NVIDIA_LIBS) for name in names):
        return "nvidia"
    if any(any(mark in name for mark in SOFTWARE_LIBS) for name in names):
        return "software"
    return "none"


def nvidia_gpu_present() -> bool:
    """Whether this machine has an NVIDIA GPU with its driver loaded: one cheap file check, so a CPU machine pays
    nothing and never asks Cycles about devices."""
    if os.path.exists(NVIDIA_DEVICE_FILE):
        return True
    try:
        return bool(os.listdir(NVIDIA_GPU_DIR))
    except OSError:
        return False


def machine_refusal(compute: str, engine: str, gpu_present: bool | None = None) -> str | None:
    """Before a frame: the refusal when this machine does not render ``engine`` under ``compute``. EEVEE under ``cpu``
    needs an NVIDIA GPU on the machine (``nvidia_gpu_present``; a test passes ``gpu_present``)."""
    if engine not in COMPUTE_ENGINES[compute]:
        return (f"{ENGINE_NEEDS_GPU}: {engine} is not rendered here; "
                f"send engine {' or '.join(COMPUTE_ENGINES[compute])}")
    if compute == "cpu" and engine == EEVEE and not (nvidia_gpu_present() if gpu_present is None else gpu_present):
        return (f"{ENGINE_NEEDS_GPU}: EEVEE renders on a GPU machine only, and this machine has no NVIDIA GPU; "
                "choose a GPU machine, or send engine CYCLES")
    return None


def gpu_check(compute: str, engine: str) -> str | None:
    """After a frame: the refusal when EEVEE or Workbench drew through anything but NVIDIA's driver. EEVEE is checked
    under both rules (under ``cpu`` it was admitted only on a GPU machine); Workbench renders under ``gpu`` alone."""
    if engine == "CYCLES":
        return None
    found = gpu_libraries()
    if found == "nvidia":
        return None
    if engine == EEVEE:
        return (f"{EEVEE_UNAVAILABLE}: EEVEE rendered with a {found} GPU backend on a GPU machine; "
                "no Cycles frame takes its place")
    return f"{GPU_UNAVAILABLE}: {engine} rendered with a {found} GPU backend on a GPU node"
