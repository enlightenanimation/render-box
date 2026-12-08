"""Operation definitions and guidance for Superdirector Render Box.

Routing is this table. The engine reads a row to pick the tier, image, class, egress, wall and output slots; the worker
reads ``output_rule`` and ``declared_outputs`` and runs ``command``; ``GET /render/ops``, the MCP descriptions and the
REST descriptions are generated from the same rows, so a model reads the guidance the engine enforces. This file holds
the core pack, the open tools, and the pack machinery; a host that serves other packs builds them with this module's
constructors in modules of its own and hands the engine the table they make. Nothing else names an op's command,
outputs, compute, estimate or guidance. The tenant key's ``ops`` list determines who can call each operation.

Public API:

- ``OPS: dict[str, OpSpec]``, keyed by op name: the core pack's rows, offered or not, ``build_table((CORE,))``.
- ``Pack(name, rows, env, media_env, install, installed)``: a named group of rows that come and go together, with
  the environment its ops get and, when a row installs something, how a worker installs it and checks it is still
  installed. ``CORE`` is this file's pack, which installs nothing and adds no environment.
  ``build_table(packs)`` joins packs into one table in the order given and refuses a name twice. A pack's CPU rows
  are made with ``cpu_row``, its estimates with ``estimate``, ``measured`` or ``on_xl``, its sizes with ``room``.
- ``OFFERED_OPS: dict[str, OpSpec]``: the core rows a caller may call (``OpSpec.offered``), every one on the one class
  ``CLASS``. The engine lists and admits the offered rows of the table it is given; the Batch GPU rows and the
  internal join row ``web.capture.join`` are in ``OPS`` only.
- ``CLASS``: the default CPU worker class for offered operations, ``3XL``.
- ``OPEN_OPS``: every offered op that installs nothing, ``open_ops(OPS)``. ``open_ops(table)`` is that list for any
  table, the default ``ops`` of a new tenant key (the gateway passes its own to ``protocol.parse_tenants``).
- ``SESSION_FAMILIES``: the families a session (a held worker with its scene or models loaded) may host.
- ``OpSpec(name, version, family, image, tier, cls, egress, wall_s_max, output_rule, declared_outputs,
  max_output_files, command, estimate, guidance, params, members, installs, frames)``:
  ``tier`` ``aca`` | ``batch``; ``egress`` ``blob`` (Deny plus the storage hosts the call may reach) | ``vm`` (a Batch
  VM); ``output_rule`` ``tree`` (an op that changes one working tree on a warm worker: every changed file outside the
  frozen layer and ``verified/``; no core row is one) |
  ``declared`` (one-use ops, run in ``/work/scratch``; the worker collects each declared path from the scratch folder,
  a declared entry ending in ``/`` meaning every file under it, and lists the rest as ``ignored``); ``params`` maps each
  accepted key to a ``protocol.Param``; ``members`` names the required member keys; ``installs`` names the one input
  the worker installs before the op runs (None installs nothing; no core row installs one), and ``public()``
  lists it as ``needs_code``, whether the row installs anything, the field ``GET /render/ops`` has always carried;
  ``frames`` names the ``(first, last)`` frame params of a frame-range op; ``join`` names the internal row that joins
  a split page capture's parts into its one output (``web.capture.join``: the engine splits a long ``web.capture``
  into parts, ``protocol.split_items``, and runs the join after them).
- ``OpSpec.compute`` (``cpu`` on ACA, ``gpu`` on Batch; every offered row is ``cpu``), ``OpSpec.rate_key`` (the class
  whose hourly rate prices it: ``3XL``, or ``gpu_node`` on an unoffered Batch row), ``OpSpec.slot_count`` (``max_output_files + 1``, the extra slot is the log),
  ``OpSpec.one_use``, ``OpSpec.declared(params)``, ``OpSpec.worker_name(call_id)`` (``warm-<call_id>`` for a ``tree``
  op, ``<op>-<call_id>`` otherwise), ``OpSpec.units(params)``, ``OpSpec.estimate_s(params, units=None)``,
  ``OpSpec.accepts(params)`` and ``OpSpec.public()`` (what ``GET /render/ops`` and the tool descriptions show).
- ``OpSpec.user_sized``: the caller's own params or files decide how much memory and disk the op needs
  (``sandbox.run``, ``ffmpeg.run``, ``ffmpeg.nvenc``, Blender with the caller's scene), so it treats ``OP_OUT_OF_MEMORY`` and
  ``OP_DISK_FULL`` as caller resource exhaustion. ``OpSpec.declares`` identifies a row whose outputs come from its
  params, such as ``sandbox.run``'s ``outputs``.
- ``OpSpec.cacheable``: the row's outputs are a pure function of its params and its inputs' bytes, so a caller-side cache
  can reuse outputs from identical requests. Default False. Fixed-tool rows include FFmpeg and ffprobe reads,
  cuts and encodes, libvips, resvg, librsvg, vtracer, Graphviz, whisper.cpp and the CPU models (rembg, Grounding DINO,
  SAM 2.1, MediaPipe's Face Landmarker, OpenVoice V2's converter with its seeded draw, DeepFilterNet 3), none of which reads the
  network, the clock or unseeded randomness (a PDF writer's creation stamp in the file's metadata changes no content).
  Never a row that runs the caller's code or a page (``sandbox.run``, ``ffmpeg.run``'s raw argv, Blender with a
  script, Manim, web, GLSL and Lottie pages, which can read ``Date`` or ``Math.random``), Typst (``datetime.today()``),
  Mermaid (a gitGraph draws random commit ids) or a film row.
- ``OpSpec.seats``: how many of one call's items one machine may run at once (default 1). A row with more than one
  seat is shared (``shares(spec, hold_s)``): a call's items share the machines Azure gives the call, a machine that
  finishes an item takes the next, and after the call its machines stay idle a short while for the tenant's next call
  of the same scope (``dispatcher``, Batching and Machines). Only fixed tools that read nothing but their inputs, run
  no caller code, open no browser and whose memory the row bounds get more than one seat; the reason is written
  beside each row. Every other row keeps one seat and runs each item on a machine of its own, deleted after it.
- ``OpSpec.warm``: the row keeps a warm state between calls (``dispatcher``, Warm states), a function from a call's
  params to the params it sends the state (None for a call that cannot run on one). Default None. Set on
  ``blender.render`` (the scene: Blender's start, the file, its textures and BVH; a one-shot render and a session render
  share ``worker/blender_scene.py``, so a call renders the same frames either way) and on the four ML rows
  (``image.remove_background``, ``image.detect``, ``image.segment``, ``video.segment``: the models in memory), and on
  ``audio.transcribe`` (whisper.cpp's model held by one ``whisper-server``, whose answers ``tool_run.verb_transcribe``
  writes as whisper-cli's own files, falling back to whisper-cli for anything it cannot match exactly). A call's
  items run through warm states too, one a machine, so a split range loads its scene once a machine. A call sets how
  long its state is kept with ``limits.keep_warm_s`` (``protocol.KEEP_WARM_S`` = 60 s, 0 to 900, 0 for none). Not on
  ``blender.preview``: its one-shot argv (``ops_cpu.blender_preview_command``: the file, then a samples-and-device
  expression and Blender's own ``-s``/``-e``/``-F PNG``) is not the shared scene rule (``worker/blender_scene.py``) a
  state renders with, and its session family (``blender``) is not ``blender.render``'s, so it shares no scene key and
  its frames could differ on a state.
- ``Estimate(start_s, run_s, unit, measured, basis)``: seconds to start a worker and seconds per unit, each from a live
  meter (``measured``) or labelled an estimate; ``basis`` says which. ``on_xl`` labels a row measured on XL only.
- ``OpSpec.default_wall_s`` (None keeps the ceiling), ``OpSpec.default_wall(params, items=())`` (the wall of a call
  that names none, ``protocol.default_wall_s``) and ``OpSpec.wall_guidance()``; ``public()``
  lists ``default_wall_s`` (one frame's, for a frame op) and ``join``.
- ``room(seen) -> int``: the ``max_output_files`` of an op whose output count was measured live.
- What the image carries (the open image flavour, ``protocol.image_carries``): ``image_carries_of(image)`` reads an
  image's MANIFEST.json row (its ``carries``, written by the bake); ``IMAGE_CARRIES`` is ``CPU_IMAGE``'s, which this
  table's guidance is written for. ``OpSpec.encodes`` rows (the media encodes, page and Manim video) say the image's
  default video, ``OpSpec.timeline`` rows (pages) whether GSAP drives them and ``OpSpec.encoders`` rows
  (``media.transcode``, ``ffmpeg.run``) which encoders a call may name (``image_note``); ``for_image(carries)``
  is the table as it reads on another image (the open package's, from its own IMAGE.json). ``video_codec(op, params,
  carries)`` is the codec a call encodes with, which is part of a caller's cache key. An image with libx264 and
  GSAP (``render-cpu-film``) builds every argv and page as before; one without gets VP9 with Opus in WebM by default,
  the plain timeline, and ``NOT_IN_IMAGE`` for an explicit H.264 or a page that calls GSAP.

**Wall time.** Each operation defines a default and a maximum. Frame-range operations can use a longer
default for a multi-frame piece. A caller can set ``limits.wall_s`` up to the operation's maximum.
The operation's guidance describes how the default is selected.

**Worker targets and estimates.** The offered operations use CPU workers. The class and image identify the
worker target for hosts that select a machine from the table. Unoffered rows cannot be called. An operation's
estimate and basis help callers plan wall time. The result's meters record the observed use.

**Output slots.** Declared operations with a fixed set of outputs keep exactly that many slots. ``room(seen)``
adds headroom to variable output counts. See the third-party notices for the components used by the
standalone image.

The command builders live in ``worker/``: ``ops_cpu.py`` (``ffmpeg.run``, ``blender.preview``, ``blender.render``),
``ops_gpu.py`` (the GPU rows, the LGPL FFmpeg allowlist and the one-shot Blender argv), ``ops_media.py`` (the
structured FFmpeg ops on both tiers) and ``ops_tools.py`` (code to video and image, vector, image and ML ops, most through ``tool_run.py`` inside the image).
Each is imported only when such a call's command is built; a host's pack keeps its builders in its own module. This module is imported as the package ``render``
so relative imports resolve wherever the package is installed.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from .protocol import FRAME_CHUNK, FRAME_WALL_S, SHEET_COLUMNS_MAX, Param, call_pieces, default_wall_s, valid_path
from .protocol import HOSTED_CARRIES, IMAGE_TOOLS, default_container, default_video_codec, image_carries, video_encoder
from .protocol import SESSION_FAMILIES as _SESSION_FAMILY_TABLE

BLOB, VM = "blob", "vm"
ACA, BATCH = "aca", "batch"
CPU, GPU = "cpu", "gpu"
CPU_IMAGE, GPU_IMAGE = "render-cpu-film", "render-gpu"
GPU_VM = "Standard_NC4as_T4_v3"
#: What every ML op's guidance adds: its session keeps the models loaded.
_ML_SESSION = (" For several images or clips, open a session of this op (op_family = the op's name): it loads the models "
               "once and each session call names its own inputs and params; close it as soon as you are done, since "
               "a session bills each second it is held.")
#: What a cacheable row's guidance adds (``OpSpec.cacheable``): the generated MCP and REST descriptions carry it.
_CACHED = " An identical repeat call from the same workspace returns the earlier outputs at once, at no cost."
#: What a row with a warm state (``OpSpec.warm``) adds to its guidance: the generated descriptions carry it.
_WARM = (" The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same "
         "scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame "
         "range is split into items) go through it one after another, so each machine the call uses loads it once. "
         "It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to "
         "900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is "
         "released first when every machine is taken and a job waits for one. The result's warm field says what was "
         "loaded, reused and kept until when.")
#: What a shared row (``OpSpec.seats`` over 1) adds to its guidance: the generated descriptions carry it. A shared row
#: that also keeps a warm state shares machines only for a call that keeps none (``keep_warm_s`` 0); otherwise its items
#: run one after another on warm states (``_WARM``), so its sentence says so and follows ``_WARM``.
_SHARED = (" {lead} share machines: each item starts on a machine of its own as soon as one is free, one machine "
           "runs up to {seats} items at once while more are slow to start, and a machine that finishes an item "
           "takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds "
           "for that workspace's next call, and calls of one workspace started together share a busy machine's {seats} "
           "seats, so send many "
           "files or variants as one call with items, or as calls started together.")
#: The families a session may host: Blender's scene, and each ML op's models.
SESSION_FAMILIES = frozenset(_SESSION_FAMILY_TABLE)

#: The image manifest beside this file (``images/MANIFEST.json``), whose rows say what each image carries.
IMAGE_MANIFEST = Path(__file__).resolve().parent / "images" / "MANIFEST.json"


def image_carries_of(image: str = CPU_IMAGE, manifest: Path = IMAGE_MANIFEST) -> dict[str, Any]:
    """What ``image`` carries (``protocol.image_carries`` of its MANIFEST.json row, whose ``carries`` the bake writes):
    GSAP and its FFmpeg's encoders. A manifest that cannot be read, or a row without the field, means today's hosted
    image (``protocol.HOSTED_CARRIES``), as ``protocol.carried`` and ``tool_run.carries`` read a missing record: a
    tree without ``images/`` never refuses a hosted call or describes another image. A copy of the package for
    another image reads its own ``IMAGE.json`` and passes the result to ``for_image`` and ``cache_video_default``."""
    try:
        stamp = manifest.stat().st_mtime_ns
    except OSError:
        stamp = None
    key = (str(manifest), image, stamp)
    if key not in _CARRIES_READ:
        try:
            rows = json.loads(manifest.read_text()).get("images") or []
        except (OSError, ValueError, AttributeError):
            rows = []
        row = next((r for r in rows if isinstance(r, Mapping) and r.get("name") == image), None)
        _CARRIES_READ[key] = (image_carries(row) if row is not None and "carries" in row
                              else {**HOSTED_CARRIES, "encoders": list(HOSTED_CARRIES["encoders"])})
    return dict(_CARRIES_READ[key])


#: ``image_carries_of``'s reads, by manifest, image and the manifest's modification time.
_CARRIES_READ: dict[tuple, dict[str, Any]] = {}


#: What ``CPU_IMAGE``, the one image every offered op runs on, carries: the guidance of this table is written for it.
IMAGE_CARRIES = image_carries_of(CPU_IMAGE)


#: The video codecs of ``media.transcode``, as its row names them, and their encoders where a name needs one.
CODEC_LABELS = {"h264": "H.264", "hevc": "HEVC", "vp9": "VP9", "av1": "AV1", "prores": "ProRes", "gif": "GIF"}
ENCODER_LABELS = {"libx264": " (x264)", "libx265": " (x265)", "libsvtav1": " (SVT-AV1)", "libopenh264": " (OpenH264)"}
#: The encoders ``ffmpeg.run``'s allowlist holds that need no GPU (``worker/ops_gpu.CODECS``).
LGPL_ENCODERS = ("libsvtav1", "libopenh264", "libopus", "aac", "libwebp")


def _media_codecs(carries: Mapping[str, Any]) -> str:
    """``media.transcode``'s codecs on an image: each one whose encoder the image carries (``video_encoder``)."""
    made = [(label, video_encoder(codec, carries)) for codec, label in CODEC_LABELS.items()]
    named = ", ".join(label + ENCODER_LABELS.get(e, "") for label, e in made if e)
    return f" Video codecs here: {named}." if named else ""


def _lgpl_encoders(carries: Mapping[str, Any]) -> str:
    """``ffmpeg.run``'s encoders on an image. The hosted image runs it on a second FFmpeg, the LGPL build at
    ``IMAGE_TOOLS["ffmpeg.lgpl"]``, which has all of ``LGPL_ENCODERS``; every other host runs it on the one FFmpeg its
    record lists, where libopenh264 may be the person's opt-in (``enable-openh264``, which only the image has)."""
    image = (carries.get("tools") or {}).get("ffmpeg.lgpl") == IMAGE_TOOLS["ffmpeg.lgpl"]
    if image and "libx264" in carries.get("encoders", ()):
        return " Encoders here include " + ", ".join(LGPL_ENCODERS) + ". For H.264 (x264), HEVC and VP9 use media.transcode."
    held = [e for e in LGPL_ENCODERS if e in carries.get("encoders", ()) or (e == "libopenh264" and carries.get("openh264"))]
    if not held:
        return ""
    more = "; libopenh264 once the host's operator runs enable-openh264" if image and "libopenh264" not in held else ""
    return " Encoders here include " + ", ".join(held) + more + ". For the other video codecs use media.transcode."


#: What ``OpSpec.encoders`` adds to a row's image note, by op.
ENCODER_NOTES = {"media.transcode": _media_codecs, "ffmpeg.run": _lgpl_encoders}


def image_note(encodes: bool, timeline: bool, carries: Mapping[str, Any], encoders: str | None = None) -> str:
    """What a row's guidance says about its image (``OpSpec.encodes``, ``OpSpec.timeline``, ``OpSpec.encoders``): the
    default video, whether GSAP drives the page and the encoders a call may name. Empty for a row with none of them."""
    note = ENCODER_NOTES[encoders](carries) if encoders else ""
    if encodes:
        if default_video_codec(carries) == "h264":
            note += " This image's default video is H.264 (x264) with AAC in MP4."
        else:
            note += (" This image carries no x264: its default video is VP9 with Opus in WebM, so an output named .mp4 "
                     "above is .webm here (an MP4 the call asks for holds AV1), and ")
            note += ("h264 is made only when the call asks for it, with OpenH264 (bitrate only: no crf or preset)."
                     if carries.get("openh264") else
                     "a call that asks for h264 is refused NOT_IN_IMAGE until the host's operator runs enable-openh264, "
                     "which fetches Cisco's own OpenH264 library onto the host's data volume; that allows an explicit h264 "
                     "(libopenh264, bitrate only: no crf or preset), never the default.")
    if timeline:
        if carries.get("gsap"):
            note += " This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline."
        else:
            note += (" This image carries no GSAP: the engine drives its own pages on a plain timeline (seek to a "
                     "time, pause, one frame at a time), and a page that calls gsap.* is refused NOT_IN_IMAGE unless "
                     "the call sends its own vendor/gsap.min.js.")
    return note


def for_image(carries: Mapping[str, Any], table: Mapping[str, "OpSpec"] | None = None) -> dict[str, "OpSpec"]:
    """The op table as it reads on an image that carries ``carries``: each row's image note (``image_note``) written
    for that image instead of ``CPU_IMAGE``'s. Routing, commands and versions are the same rows."""
    rows = OPS if table is None else table
    out = {}
    for name, spec in rows.items():
        written = image_note(spec.encodes, spec.timeline, IMAGE_CARRIES, spec.encoders)
        wanted = image_note(spec.encodes, spec.timeline, carries, spec.encoders)
        out[name] = spec if written == wanted else replace(spec, guidance=spec.guidance.replace(written, wanted, 1))
    return out


def cache_video_default(op: str, carries: Mapping[str, Any] | None = None) -> str | None:
    """What the output cache adds to an encoding row's key (``OpSpec.encodes``): the image's default video when it is
    not H.264 (``vp9``), else None. A codec the call names is already in its params, so only the default can differ
    between images, and every key on an image with libx264 stays what it was."""
    carries = IMAGE_CARRIES if carries is None else carries
    spec = OPS.get(op)
    if spec is None or not spec.encodes:
        return None
    default = default_video_codec(carries)
    return None if default == "h264" else default


def video_codec(op: str, params: Mapping[str, Any], carries: Mapping[str, Any] | None = None) -> str | None:
    """The video codec a call of ``op`` with ``params`` encodes on an image that carries ``carries`` (default
    ``CPU_IMAGE``'s), as its builder and runner decide it: ``copy`` for a stream copy, None for an op that encodes
    no video or a call its builder will refuse. What a call will be, for notes and checks; the output cache keys on
    ``cache_video_default``."""
    carries = IMAGE_CARRIES if carries is None else carries
    if op == "media.transcode":
        from .worker import ops_media  # noqa: PLC0415 - imported only when a key is made
        holds = ops_media.CONTAINERS.get(params.get("container"))
        if holds is None:
            return None
        return params.get("video") or ops_media.container_default_video(params.get("container"), carries)
    if op == "media.join":
        if not params.get("reencode"):
            return "copy"
        container = params.get("container") or default_container(carries)
        from .worker import ops_media  # noqa: PLC0415
        return ops_media.container_default_video(container, carries)
    if op in ("media.concat", "web.capture", "glsl.render", "lottie.render", "manim.render", "video.segment",
              "video.face_replace", "video.depth", "video.lip_sync", "video.grade_match", "video.relight", "video.interpolate", "video.upscale"):
        return default_video_codec(carries)
    return None

#: The one sandbox class every offered op runs on (``sandbox.CLASSES``: 16 vCPU, 32 GiB, 320 GiB disk).
CLASS = "3XL"
#: Worker start from dispatch to the op's first second: a Google machine, CPU or L4, made for the call (live 12-01: 33
#: to 47 s from create to the worker; a film's own steps on Azure Sandboxes start in 3 s and an engine on its own machine
#: at once), and a Spot T4 from node allocation to the task's start (live A4, 11-10: 253 to 299 s over five nodes, one
#: 747 s outlier).
CPU_START_S = 45.0
GPU_START_S = 300.0


@dataclass(frozen=True)
class Estimate:
    """Seconds to start the worker and seconds per ``unit`` of work. ``measured`` is True only when ``run_s`` comes from
    a live meter; ``basis`` names the measurement or says it is a design estimate."""
    start_s: float
    run_s: float
    unit: str
    measured: bool
    basis: str

    def seconds(self, units: float) -> float:
        return round(self.start_s + self.run_s * units, 1)

    def public(self) -> dict[str, Any]:
        return {"start_s": self.start_s, "run_s": self.run_s, "unit": self.unit, "measured": self.measured,
                "basis": self.basis}


def measured(run_s: float, unit: str, basis: str, *, gpu: bool = False) -> Estimate:
    return Estimate(GPU_START_S if gpu else CPU_START_S, run_s, unit, True, basis)


def estimate(run_s: float, unit: str, basis: str = "design estimate, not yet measured", *, gpu: bool = False) -> Estimate:
    return Estimate(GPU_START_S if gpu else CPU_START_S, run_s, unit, False, basis)


def on_xl(run_s: float, unit: str, where: str) -> Estimate:
    """A row measured live on XL (4 vCPU) and not yet on 3XL: its XL seconds, an estimate and an upper bound."""
    return estimate(run_s, unit, f"estimate on 3XL, at most its XL measurement ({where})")


#: The units an ``Estimate.unit`` may name, and what one of each is.
UNITS = {"call": "one call", "frame": "one rendered frame", "output_second": "one second of output media",
         "input_second": "one second of input media", "image": "one input image", "page": "one output page"}


@dataclass(frozen=True)
class OpSpec:
    name: str
    version: int
    family: str
    image: str
    tier: str
    cls: str
    egress: str
    wall_s_max: int
    output_rule: str
    declared_outputs: tuple[str, ...]
    max_output_files: int
    command: Callable[[Any], list[str]]
    estimate: Estimate
    guidance: str
    params: Mapping[str, Param] = field(default_factory=dict)
    members: tuple[str, ...] = ()
    #: The input the worker installs before the op runs (it reaches the worker apart from the files, as ``code``);
    #: None for a row that installs nothing.
    installs: str | None = None
    frames: tuple[str, ...] = ()
    user_sized: bool = False
    declares: Callable[[Mapping[str, Any]], tuple[str, ...]] | None = None
    #: The engine admits a call of this row (``OFFERED_OPS``); False for the kept Batch GPU rows and the join row.
    offered: bool = True
    #: The internal row that joins this op's parts when the engine splits a long call (``protocol.split_items``).
    join: str | None = None
    #: Its outputs are a pure function of its params and its inputs' bytes: it reads no network, no clock and no
    #: unseeded randomness, so a workspace's identical repeat call may be answered with the earlier outputs (the
    #: external cache). A row is cacheable only once it is shown to be pure.
    cacheable: bool = False
    #: The row keeps a warm state between calls (``dispatcher``, Warm states): what it loads is costly and a session of
    #: its family (``protocol.SESSION_FAMILIES``) holds it. The function turns a call's params into the params the call
    #: sends to the state, or None when this call cannot run on one. Default None: no state.
    warm: Callable[[Mapping[str, Any]], dict[str, Any] | None] | None = None
    #: How many of one call's items one machine may run at once (module docstring, ``OpSpec.seats``). Default 1: the
    #: item runs on a machine of its own, deleted after it.
    seats: int = 1
    #: The wall a call gets when it names none (module docstring, Default walls), at least 120 s and at most
    #: ``wall_s_max``; None keeps the ceiling. A frame op's is for a piece of one frame (``protocol.frames_wall_s``).
    default_wall_s: int | None = None
    #: The row encodes video whose default codec is its image's (``protocol.default_video_codec``): its guidance says
    #: which (``image_note``), and ``video_codec`` names it for the output cache.
    encodes: bool = False
    #: The row's encoders differ by image, and its guidance names them (``ENCODER_NOTES``, by this op's name).
    encoders: str | None = None
    #: The row draws a page whose timeline is GSAP or the plain one, by what its image carries (``image_note``).
    timeline: bool = False

    def __post_init__(self) -> None:
        if self.default_wall_s is not None and not 120 <= self.default_wall_s <= self.wall_s_max:
            raise ValueError(f"{self.name}: default_wall_s is 120 s to its wall_s_max")

    @property
    def compute(self) -> str:
        return GPU if self.tier == BATCH else CPU

    @property
    def rate_key(self) -> str:
        return "gpu_node" if self.tier == BATCH else self.cls

    @property
    def slot_count(self) -> int:
        return self.max_output_files + 1

    def default_wall(self, params: Mapping[str, Any], items: Sequence[Mapping[str, Any]] = ()) -> int:
        """The wall of a call with these params and items that names none: ``protocol.default_wall_s`` over its pieces."""
        return default_wall_s(self, call_pieces(self, params, items))

    def wall_guidance(self) -> str:
        """The sentence every row's public guidance ends with: what a call that names no wall reserves, and how to ask
        for longer (``limits.wall_s`` on the engine API)."""
        ceiling, default = _minutes(self.wall_s_max), _minutes(self.default_wall(
            {key: 0 for key in self.frames}))
        how = f"ask up to {ceiling} min with wallS (limits.wall_s on the engine's own API)"
        if self.default_wall_s is None:
            return (f" With no wallS each item reserves its whole {ceiling} min wall; a shorter wallS reserves less "
                    "(limits.wall_s on the engine's own API).")
        if self.frames:
            per_frame = FRAME_WALL_S.get(self.name)
            if per_frame is None:
                return (f" With no wallS an item of one frame reserves {default} min and an item of more frames its "
                        f"whole {ceiling} min wall; a job that runs out of its time limit fails, so for a slow single "
                        f"frame {how}.")
            first, last = self.frames
            chunk = _minutes(self.default_wall({first: 0, last: FRAME_CHUNK - 1}))
            return (f" With no wallS each item reserves {default} min for one frame and {2 * per_frame:g} s more for "
                    f"each further frame ({chunk} min for a {FRAME_CHUNK}-frame item), never over {ceiling} min; a job "
                    f"that runs out of its time limit fails, so for slow frames {how}.")
        return (f" With no wallS each item reserves {default} min; a job that runs out of its time limit fails, so for a "
                f"longer job {how}.")

    @property
    def one_use(self) -> bool:
        return self.output_rule == "declared"

    def declared(self, params: Mapping[str, Any]) -> tuple[str, ...]:
        """The declared outputs for this call's params (empty for ``tree`` ops): the row's templates filled in, or what
        its ``declares`` reads from the params (``sandbox.run``'s ``outputs``)."""
        paths = (self.declares(params) if self.declares is not None
                 else tuple(template.format(**params) for template in self.declared_outputs))
        if not all(valid_path(p.rstrip("/")) for p in paths):
            raise ValueError(f"{self.name}: a declared output is not a valid path: {paths}")
        return paths

    def worker_name(self, call_id: str) -> str:
        """``warm-<call_id>`` for a ``tree`` op's warm worker, ``<op>-<call_id>`` for a one-use worker; dots become dashes."""
        return f"warm-{call_id}" if self.output_rule == "tree" else f"{self.name.replace('.', '-')}-{call_id}"

    def units(self, params: Mapping[str, Any]) -> float | None:
        """How many of ``estimate.unit`` a call with these params does, or None when only its inputs could tell."""
        if self.estimate.unit == "call":
            return 1
        if self.frames and all(isinstance(params.get(k), int) for k in self.frames):
            first, last = (params[k] for k in self.frames)
            return max(0, last - first + 1)
        if self.estimate.unit == "output_second" and isinstance(params.get("seconds"), (int, float)):
            return float(params["seconds"])
        clips = params.get("clips")
        if self.estimate.unit == "output_second" and isinstance(clips, list) and clips and all(
                isinstance(c, dict) and isinstance(c.get("out_s"), (int, float)) for c in clips):
            return float(sum(c["out_s"] - (c.get("in_s") or 0) for c in clips))
        if self.estimate.unit == "frame" and isinstance(params.get("count"), int):
            return params["count"]
        if self.estimate.unit == "frame" and isinstance(params.get("times"), list):
            return len(params["times"])
        return None

    def estimate_s(self, params: Mapping[str, Any], units: float | None = None) -> float | None:
        """Wall seconds from dispatch for these params (an estimate unless ``estimate.measured``), or None when the
        unit count is unknown and none is given."""
        count = units if units is not None else self.units(params)
        return None if count is None else self.estimate.seconds(count)

    def accepts(self, params: Mapping[str, Any]) -> bool:
        """These params' keys and values fit this row's rules (an ``input`` value is not checked: only the call's
        inputs can tell); the engine's validation stays the authority."""
        for key, value in params.items():
            rule = self.params.get(key)
            if rule is None:
                return False
            if rule.kind == "enum" and value not in rule.choices:
                return False
            if rule.kind in ("int", "float"):
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                    return False
                if rule.kind == "int" and not isinstance(value, int):
                    return False
                if (rule.minimum is not None and value < rule.minimum) or (rule.maximum is not None and value > rule.maximum):
                    return False
        return all(key in params for key, rule in self.params.items() if rule.required)

    def public(self) -> dict[str, Any]:
        """The fields ``GET /render/ops`` lists and the MCP and REST descriptions are generated from."""
        return {"name": self.name, "version": self.version, "family": self.family, "compute": self.compute,
                "tier": self.tier, "class": self.cls, "rate_key": self.rate_key, "wall_s_max": self.wall_s_max,
                "output_rule": self.output_rule, "declared_outputs": list(self.declared_outputs),
                "max_output_files": self.max_output_files, "needs_code": self.installs is not None,
                "frames": list(self.frames),
                "user_sized": self.user_sized, "cacheable": self.cacheable, "warm": self.warm is not None,
                "seats": self.seats, "params": {k: _param_doc(p) for k, p in self.params.items()}, "members": list(self.members),
                "default_wall_s": self.default_wall({key: 0 for key in self.frames}), "join": self.join,
                "estimate": self.estimate.public(), "guidance": self.guidance + self.wall_guidance()}


def _minutes(seconds: float) -> str:
    return f"{seconds / 60:g}"


def shares(spec: Any, hold_s: int = 0) -> bool:
    """Whether a call of this row runs on a shared machine (``OpSpec.seats``): a one-use row on ACA with more than one
    seat, for a call that asks no hold (a held worker is kept stopped for that call alone)."""
    return spec.tier == ACA and spec.output_rule == "declared" and spec.seats > 1 and not hold_s


def _param_doc(rule: Param) -> dict[str, Any]:
    doc: dict[str, Any] = {"kind": rule.kind, "required": rule.required}
    if rule.choices:
        doc["choices"] = list(rule.choices)
    if rule.minimum is not None:
        doc["minimum"] = rule.minimum
    if rule.maximum is not None:
        doc["maximum"] = rule.maximum
    if rule.max_items is not None:
        doc["max_items"] = rule.max_items
    return doc


def room(seen: int) -> int:
    """``max_output_files`` for an op that committed ``seen`` outputs at most in a live call: four times that,
    rounded up to a multiple of 8, never under 8."""
    return max(8, -(-4 * seen // 8) * 8)


# -- tool commands, built in worker/ and imported only for such a call ---------------------------------------

def _ops_cpu(builder: str) -> Callable[[Any], list[str]]:
    def build(call: Any) -> list[str]:
        from .worker import ops_cpu  # noqa: PLC0415 - imported only when such a call's command is built
        return getattr(ops_cpu, builder)(call)
    return build


def _ops_gpu(builder: str) -> Callable[[Any], list[str]]:
    def build(call: Any) -> list[str]:
        from .worker import ops_gpu  # noqa: PLC0415 - the GPU tier's builders, imported only for a GPU call
        return getattr(ops_gpu, builder)(call)
    return build


def _ops_media(builder: str) -> Callable[[Any], list[str]]:
    def build(call: Any) -> list[str]:
        from .worker import ops_media  # noqa: PLC0415 - imported only when such a call's command is built
        return getattr(ops_media, builder)(call)
    return build


def _ops_tools(builder: str) -> Callable[[Any], list[str]]:
    def build(call: Any) -> list[str]:
        from .worker import ops_tools  # noqa: PLC0415 - imported only when such a call's command is built
        return getattr(ops_tools, builder)(call)
    return build


# -- the table ---------------------------------------------------------------------------------------------

def cpu_row(name: str, *, wall: int, max_files: int, command: Callable, guidance: str, est: Estimate,
            declared: tuple[str, ...] = ("out/",), rule: str = "declared", family: str | None = None,
            params: Mapping[str, Param] | None = None, members: tuple[str, ...] = (), installs: str | None = None,
            frames: tuple[str, ...] = (), version: int = 1, user_sized: bool = False,
            declares: Callable[[Mapping[str, Any]], tuple[str, ...]] | None = None, join: str | None = None,
            offered: bool = True, cacheable: bool = False,
            warm: Callable[[Mapping[str, Any]], dict[str, Any] | None] | None = None, seats: int = 1,
            default_wall: int | None = None, encodes: bool = False, timeline: bool = False,
            encoders: str | None = None) -> OpSpec:
    """A CPU row on ``CLASS`` and ``CPU_IMAGE``, on ACA behind blob egress: the one constructor every pack's CPU rows
    use, which also writes the tail of the guidance (the image note, a warm state, shared seats, the cache)."""
    return OpSpec(name=name, version=version, family=family or name, image=CPU_IMAGE, tier=ACA, cls=CLASS,
                  egress=BLOB, wall_s_max=wall, output_rule=rule, declared_outputs=declared if rule == "declared" else (),
                  max_output_files=max_files, command=command, estimate=est,
                  guidance=(guidance + image_note(encodes, timeline, IMAGE_CARRIES, encoders) + (_WARM if warm else "")
                            + (_SHARED.format(seats=seats, lead=("With keep_warm_s 0, nothing is kept warm and a "
                                                                  "call's items") if warm else "A call's items")
                               if seats > 1 and rule == "declared" else "")
                            + (_CACHED if cacheable else "")), params=params or {},
                  members=members, installs=installs, frames=frames, user_sized=user_sized, declares=declares,
                  join=join, offered=offered, cacheable=cacheable, warm=warm, seats=seats, default_wall_s=default_wall,
                  encodes=encodes, timeline=timeline, encoders=encoders)


def _scene_state(params: Mapping[str, Any]) -> dict[str, Any] | None:
    """A ``blender.render`` call on a warm scene: the patch its one-shot builder renders (``ops_cpu.render_patch``),
    which the session's Blender applies to the loaded file and undoes after; None for a call with a script, whose
    Python is no patch, or with no ``.blend``."""
    if "script" in params or "blend" not in params:
        return None
    from .worker import ops_cpu  # noqa: PLC0415 - imported only when such a call is placed
    return ops_cpu.render_patch(params)


def _model_state(params: Mapping[str, Any]) -> dict[str, Any]:
    """An ML call on warm models: its own params; it brings its own inputs, as a model session's call does."""
    return dict(params)


def _gpu(name: str, *, wall: int, max_files: int, command: Callable, guidance: str, est: Estimate, family: str,
         params: Mapping[str, Param], frames: tuple[str, ...] = (), version: int = 1,
         user_sized: bool = False) -> OpSpec:
    """A Batch GPU row: kept for a future warm GPU node, never offered (the module docstring, One class)."""
    return OpSpec(name=name, version=version, family=family, image=GPU_IMAGE, tier=BATCH, cls=GPU_VM, egress=VM,
                  wall_s_max=wall, output_rule="declared", declared_outputs=("out/",), max_output_files=max_files,
                  command=command, estimate=est, guidance=guidance, params=params, frames=frames,
                  user_sized=user_sized, offered=False)


#: ``sandbox.run`` may name at most this many declared outputs, and write at most this many files.
SANDBOX_FILES = 64


def _sandbox_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    """``outputs: tree`` (the default) is every file under ``out/``; ``outputs: declared`` is the ``paths`` it lists,
    a path ending in ``/`` meaning every file under that folder."""
    if params.get("outputs", "tree") == "tree":
        return ("out/",)
    paths = params.get("paths")
    if not isinstance(paths, list) or not 1 <= len(paths) <= SANDBOX_FILES or not all(isinstance(p, str) for p in paths):
        raise ValueError(f"sandbox.run: outputs declared needs paths, 1 to {SANDBOX_FILES} relative paths")
    return tuple(paths)


_FRAMES = ("frame_start", "frame_end")
_FRAME = {"frame_start": Param("int", required=True, minimum=0, maximum=1_000_000),
          "frame_end": Param("int", required=True, minimum=0, maximum=1_000_000)}
_SPEED = Param("enum", choices=("fast", "medium", "slow"))
_TRANSCODE = {"input": Param("input", required=True), "width": Param("int", minimum=16, maximum=8192),
              "height": Param("int", minimum=16, maximum=8192), "fps": Param("float", minimum=1, maximum=240),
              "crf": Param("int", minimum=0, maximum=63), "speed": _SPEED,
              "video_bitrate_k": Param("int", minimum=50, maximum=200_000),
              "audio_bitrate_k": Param("int", minimum=8, maximum=1536),
              "audio_rate": Param("int", minimum=8000, maximum=192_000), "audio_channels": Param("int", minimum=1, maximum=8),
              "start": Param("float", minimum=0, maximum=86_400), "duration": Param("float", minimum=0.01, maximum=86_400)}
_PROMPTED = {"labels": Param("argv"), "prompts": Param("input"),
             "box_threshold": Param("float", minimum=0.01, maximum=1), "text_threshold": Param("float", minimum=0.01, maximum=1)}
#: ``video.face_replace``'s params: its five inputs and ``worker/face_replace.PARAMS``'s bounds.
_FACE = {"video": Param("input", required=True), "donor": Param("input"), "occlusion": Param("input"),
         "edited_matte": Param("input"), "replacement": Param("input"),
         "track": Param("int", minimum=1, maximum=64), "start": Param("float", minimum=0, maximum=86_400),
         "max_frames": Param("int", minimum=1, maximum=1800), "max_faces": Param("int", minimum=1, maximum=8),
         "max_side": Param("int", minimum=256, maximum=3840), "feather": Param("float", minimum=0, maximum=0.25),
         "erode": Param("float", minimum=0, maximum=0.25), "colour_strength": Param("float", minimum=0, maximum=1),
         "smooth": Param("float", minimum=0, maximum=0.95), "max_gap_s": Param("float", minimum=0, maximum=5),
         "tile_px": Param("int", minimum=0, maximum=2048), "occlusion_grow_px": Param("int", minimum=0, maximum=32),
         "occlusion_feather_px": Param("float", minimum=0, maximum=16), "matte_floor": Param("int", minimum=0, maximum=64),
         "crf": Param("int", minimum=0, maximum=40), "lossless": Param("bool")}
#: Every file ``video.face_replace`` may write: its row's declared list, which ``GET /render/ops`` shows.
FACE_OUTPUTS = ("out/track.json", "out/matte.mp4", "out/matte.webm", "out/matte.json", "out/replacement.webm",
                "out/composite.mp4", "out/composite.webm", "out/composite.mkv", "out/report.json")


def _face_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    """What one ``video.face_replace`` call must file: ``out/matte.json`` and ``out/report.json`` always, the track and
    the warped plate when a donor is replaced (no ``replacement``), ``out/composite.mkv`` with ``lossless``, and
    ``out/`` for the matte and the composite, whose extension is the image's default video (``.mp4`` with libx264,
    ``.webm`` without), which only the worker's image knows. Declaring every alternative held a call to files it
    never writes: on the open image (VP9) every call failed ``OUTPUT_MISSING`` for ``matte.mp4`` and
    ``composite.mp4`` (rc-4 identity job)."""
    paths = ["out/matte.json", "out/report.json"]
    if params.get("replacement") is None:
        paths += ["out/track.json", "out/replacement.webm"]
    if params.get("lossless"):
        paths.append("out/composite.mkv")
    return (*sorted(paths), "out/")


#: The rows that open Chrome. Chrome needs a 2 GiB ``/dev/shm`` (``BROWSER_SHM_MIB``); Docker gives 64 MiB unless run
#: with ``--shm-size=2g``, so a local engine on less lists these rows unavailable (``serve.py``).
BROWSER_OPS = frozenset({"web.capture", "web.snapshot", "web.pdf", "glsl.render", "lottie.render", "mermaid.render"})
#: The rows that run a program the call brings, as the op's user: ``sandbox.run``'s entry (Python, Node or bash),
#: ``blender.preview`` and ``blender.render``'s ``params.script`` (Blender's Python) and ``manim.render``'s scene
#: (Python). That code reads whatever the op's user can, so the worker's input rules for FFmpeg do not apply to them
#: (``render_worker.refuse_lists``). Blender sessions' ``exec`` runs Python too; ``BROWSER_OPS`` run the call's own
#: pages in Chrome. ``docs/self-hosting.md`` lists them all.
RUNS_CALLER_CODE = frozenset({"sandbox.run", "blender.preview", "blender.render", "manim.render"})
#: The session families whose calls run code the call brings: a Blender scene session's ``exec`` (``protocol.SCENE_ACTIONS``)
#: runs its Python against the live scene. A model session's calls run the engine's own verbs only.
SESSIONS_RUN_CALLER_CODE = frozenset(family for family, row in _SESSION_FAMILY_TABLE.items()
                                     if row.get("kind") == "scene")


def private_inputs(op: str, session_family: str | None = None) -> bool:
    """Whether a call's stored inputs reach its op as private, writable copies (``render_worker.copy_input``) rather
    than read-only hard links to the machine's store: only where the op runs code the call brings
    (``RUNS_CALLER_CODE``, or a session of ``SESSIONS_RUN_CALLER_CODE``), whose code may edit an input in place. Engine code never writes an input in place, so every other op keeps the read-only link."""
    return op in RUNS_CALLER_CODE or (session_family is not None and session_family in SESSIONS_RUN_CALLER_CODE)


#: The rows that never hand a call's input to FFmpeg: Chrome prints or draws it (a page, a shader, a Lottie or a
#: Mermaid diagram, the last three on a page the tool writes itself), or Graphviz, Typst or the SVG renderer reads it.
#: FFmpeg's input rules (``render_worker.refuse_lists``) have nothing to guard there. ``web.capture`` and
#: ``web.snapshot`` are not among them: HyperFrames hands the page's audio and video files to FFmpeg.
INPUTS_NEVER_TO_FFMPEG = frozenset({"web.pdf", "glsl.render", "lottie.render", "mermaid.render", "graphviz.render",
                                    "typst.compile", "svg.render"})
BROWSER_SHM_MIB = 2048
#: The rows whose FFmpeg graph needs a GPL-only filter, by filter: media.evidence's measurement branch uses
#: ``blackframe`` (``worker/media_measure.measurement_filter``). An image whose own record shows an FFmpeg configured
#: without ``--enable-gpl`` (the open image's ``versions.ffmpeg_config``) lists them unavailable (``serve.py``); the
#: hosted images' distribution FFmpeg is GPL, and a record that names no configuration is taken as able to run them.
GPL_FFMPEG_OPS = {"media.evidence": "blackframe"}
#: The rows that run in the ML set's interpreter (``protocol.ML_TOOLS``), which an image without the set lists
#: unavailable (``toolchain.unavailable``) and their builders refuse (``protocol.ML_SET_ABSENT``).
ML_SET_OPS = ("audio.speak", "video.lip_sync", "video.grade_match", "video.relight", "video.interpolate", "video.upscale")


def lacks_gpl_ffmpeg(report: Mapping[str, Any]) -> bool:
    """Whether an image's record (its IMAGE.json report) shows an FFmpeg built without ``--enable-gpl``."""
    versions = report.get("versions") if isinstance(report, Mapping) else None
    config = versions.get("ffmpeg_config") if isinstance(versions, Mapping) else None
    return isinstance(config, str) and "--enable-gpl" not in config.split()

#: Seats (``OpSpec.seats``). One seat, the default, for every row that needs isolation or the whole machine: a row
#: that installs an input or changes one tree, anything that runs code it is sent (``sandbox.run``,
#: ``manim.render``, Blender with a script), opens a browser on a page it is sent (``web.*``, ``glsl``, ``lottie``,
#: ``mermaid``), or whose memory and disk a call's own params decide (``user_sized``: ``ffmpeg.run``, Blender),
#: since a sibling's memory kill could take another item with it. Shared rows run fixed tools on bounded inputs:
SEATS_FFMPEG = 4      # FFmpeg's structured ops: one encode or read uses a few GiB at most and x264 runs well 4 to 16 cores
SEATS_LIGHT = 4       # libvips, resvg, librsvg, vtracer, Graphviz and Typst: single-threaded or nearly, small memory
SEATS_HEAVY = 2       # whole-core tools with GiB-sized memory (whisper.cpp, the CPU models, the evidence decode): 2 fit

@dataclass(frozen=True)
class Pack:
    """A named group of rows that come and go together: a tool's ops, built from this module's helpers, and what a
    worker needs to run them beyond the image's own tools, which only the pack knows:

    - ``env``: variables the pack's ops get over the image's environment (``IMAGE.json``'s ``env``);
    - ``media_env``: the variable a call's ``params.media`` reaches the pack's ops as (None: it reaches them as none);
    - ``install(archive, root)``: lays out under ``root`` the archive a row of the pack installs (its ``installs``
      input), raising ``ValueError`` for one it may not install, and returns the names it installed;
      ``installed(root)``: whether ``root`` still holds what ``install`` laid out. A pack with a row that installs
      something names both; a pack whose rows install nothing names neither."""

    name: str
    rows: tuple[OpSpec, ...]
    env: Mapping[str, str] = field(default_factory=dict)
    media_env: str | None = None
    install: Callable[[Path, Path], Sequence[str]] | None = None
    installed: Callable[[Path], bool] | None = None

    def __post_init__(self) -> None:
        installs = any(spec.installs is not None for spec in self.rows)
        if installs != (self.install is not None) or installs != (self.installed is not None):
            raise ValueError(f"pack {self.name}: install and installed are named exactly when a row installs something")


def build_table(packs: Sequence[Pack]) -> dict[str, OpSpec]:
    """The op table of ``packs``, keyed by op name, in the order the packs and their rows are given. Two rows with one
    name are refused, because a dict would silently keep the later row and a request would run an op its sender never saw."""
    table: dict[str, OpSpec] = {}
    for pack in packs:
        for spec in pack.rows:
            if spec.name in table:
                raise ValueError(f"op {spec.name} is in pack {pack.name} and in an earlier pack or row")
            table[spec.name] = spec
    return table


#: The core pack: the general tools any tenant may be offered, and the engine's internal and kept rows.
CORE = Pack("core", (
    # -- code to video and code to image ----------------------------------------------------------------------
    cpu_row("web.capture", wall=1800, default_wall=300, max_files=room(1), command=_ops_tools("web_capture_command"), version=3,
            encodes=True, timeline=True,
            params={"fps": Param("int", minimum=1, maximum=60), "seconds": Param("float", minimum=0.04, maximum=3600)},
            join="web.capture.join",
            est=measured(1.2, "output_second", "bench 11-12: a 20 s 1080x1920 page (a background video and four GSAP "
                         "scenes) on one 3XL at 8 capture workers, 1.08 to 1.18 s an output second (medians of 4 to 5 "
                         "runs); 5.25 s on XL (live A3)"),
            guidance=("Renders a HyperFrames page (index.html with its compositions; Three.js, Babylon.js, p5.js, D3 or any "
                      "canvas or WebGL drawn from the hf-seek time) to out/capture.mp4 in Chrome on CPU (SwiftShader), "
                      "with half the machine's 16 vCPUs as capture workers. "
                      "The page reads its libraries from vendor/ (gsap, three, babylon, p5, d3, lottie), never a CDN: the "
                      "worker has no internet. The page's own data-duration sets the length. Leave params.seconds out "
                      "and the whole page is captured on one machine: a 60 s 1080x1920 30 fps page of moving shapes took 31 s "
                      "on its worker and 60 s end to end (measured 11-13). Name params.seconds only when one machine would take many minutes (a page of "
                      "several minutes, or heavy WebGL): a page over 900 frames (30 s at 30 fps) at 24, 25, 30 or 60 fps "
                      "is then split into parts of about 300 frames, each captured on its own machine by HyperFrames' "
                      "distributed renderer, and joined into the one out/capture.mp4 (same fps and codec, a keyframe "
                      "where each part begins); the call's items list the parts. Each part boots Chrome and files its "
                      "own outputs, so the same 60 s page split into 6 parts took 3 min 30 s end to end and 3.4 times "
                      "the USD (measured 11-13). The op takes no start time: to compare versions of a page, capture each "
                      "whole as separate calls started together in one message, each on its own machine at once, never "
                      "one after another.")),
    cpu_row("web.capture.join", wall=600, max_files=room(1), command=_ops_tools("web_capture_join_command"),
            offered=False,
            est=estimate(10, "call", "design estimate: HyperFrames' plan of the page (2.9 to 5.2 s, bench 11-12) and its "
                         "assemble of the parts (0.4 to 0.5 s)"),
            guidance=("Internal: joins a split web.capture's parts (parts/000.mp4 on) into out/capture.mp4 with the page's "
                      "audio, from the same page planned again; only the engine runs it, after the parts.")),
    cpu_row("web.snapshot", wall=600, default_wall=120, max_files=1, command=_ops_tools("web_snapshot_command"), timeline=True,
            params={"at": Param("float", minimum=0, maximum=3600)},
            est=estimate(8, "call", "design estimate: scene.frame's measured 6.3 s for one HyperFrames snapshot"),
            guidance=("One still PNG (out/frame.png) of a HyperFrames page at params.at seconds (default 0): code to image "
                      "with the same page and vendor/ libraries as web.capture. Fast; use it to iterate before a capture. "
                      "For several moments or looks, send one call with items, one {at} each, never a call per frame: six "
                      "frames of a 60 s page as one 6-item call took 2 min 15 s end to end, against 9 min 33 s as six "
                      "separate calls (measured 11-13).")),
    cpu_row("web.pdf", wall=600, max_files=1, command=_ops_tools("web_pdf_command"), declared=("out/page.pdf",),
            params={"page": Param("input", required=True)},
            est=estimate(4, "call", "design estimate: web.snapshot's measured page load plus Chrome's print"),
            guidance=("Prints an HTML page (with its CSS, images and vendor/ libraries as inputs) to out/page.pdf with "
                      "the image's Chrome, with the report print settings: no header or footer, 15 s of virtual time for scripts "
                      "and fonts to settle; page size and margins come from the page's own @page CSS. No internet. Noto "
                      "CJK is installed, so Simplified Chinese, Japanese and Korean text prints without an embedded font.")),
    cpu_row("glsl.render", wall=1800, max_files=1, command=_ops_tools("glsl_command"), encodes=True, timeline=True,
            params={"shader": Param("input", required=True), "seconds": Param("float", minimum=0.04, maximum=120),
                    "width": Param("int", minimum=16, maximum=3840), "height": Param("int", minimum=16, maximum=3840),
                    "fps": Param("int", minimum=1, maximum=60), "still": Param("bool")},
            est=estimate(1.2, "output_second", "design estimate: web.capture's measured 3XL rate for a WebGL page"),
            guidance=("A GLSL ES 3.0 fragment shader rendered by headless WebGL (SwiftShader, CPU): Shadertoy style "
                      "(mainImage with iTime, iResolution, iFrame) or plain (main with u_time, u_resolution). Writes "
                      "out/shader.mp4, or out/frame.png at t=0 with still. Defaults 1080x1920, 4 s, 30 fps.")),
    cpu_row("lottie.render", wall=1800, max_files=1, command=_ops_tools("lottie_command"), encodes=True, timeline=True,
            params={"animation": Param("input", required=True), "width": Param("int", minimum=16, maximum=3840),
                    "height": Param("int", minimum=16, maximum=3840), "fps": Param("int", minimum=1, maximum=60),
                    "still_frame": Param("int", minimum=0, maximum=100_000)},
            est=estimate(1.2, "output_second", "design estimate: web.capture's measured 3XL rate"),
            guidance=("A Lottie JSON (After Effects Bodymovin export) played by lottie-web in Chrome to out/lottie.mp4 at "
                      "the file's own size, frame rate and length unless set; still_frame writes out/frame.png instead. "
                      "Images the animation embeds must be inlined as data URIs.")),
    cpu_row("manim.render", wall=1800, max_files=8, command=_ops_tools("manim_command"), encodes=True,
            params={"script": Param("input", required=True), "scene": Param("id", required=True),
                    "quality": Param("enum", choices=("l", "m", "h", "p", "k")),
                    "format": Param("enum", choices=("mp4", "mov", "webm", "gif", "png")),
                    "fps": Param("int", minimum=1, maximum=120), "transparent": Param("bool")},
            est=estimate(7, "output_second", "design estimate for quality h (1080p60) on 16 vCPU"),
            guidance=("Manim Community: renders one Scene class of a Python script to out/<scene>.<format>. Quality l 480p15, "
                      "m 720p30, h 1080p60 (default), p 1440p60, k 2160p60. LaTeX (Tex, MathTex) is installed. png is for a "
                      "still scene; render animations as video and sample them with video.frames.")),
    cpu_row("mermaid.render", wall=300, max_files=1, command=_ops_tools("mermaid_command"),
            params={"diagram": Param("input", required=True), "format": Param("enum", choices=("svg", "png", "pdf")),
                    "theme": Param("enum", choices=("default", "dark", "forest", "neutral")),
                    "background": Param("enum", choices=("white", "transparent")),
                    "width": Param("int", minimum=100, maximum=8192), "scale": Param("int", minimum=1, maximum=4)},
            est=estimate(6, "call"),
            guidance="A Mermaid diagram (.mmd text) to out/diagram.<svg|png|pdf> with mermaid-cli in Chrome."),
    cpu_row("graphviz.render", cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("graphviz_command"),
            params={"graph": Param("input", required=True),
                    "layout": Param("enum", choices=("dot", "neato", "fdp", "sfdp", "circo", "twopi", "osage", "patchwork")),
                    "format": Param("enum", choices=("svg", "png", "pdf")), "dpi": Param("int", minimum=36, maximum=600)},
            est=estimate(2, "call"),
            guidance="A Graphviz DOT graph to out/graph.<svg|png|pdf>; layout dot (default) for hierarchies, neato or fdp for networks."),
    cpu_row("typst.compile", seats=SEATS_LIGHT, wall=600, max_files=64, command=_ops_tools("typst_command"),
            params={"document": Param("input", required=True), "format": Param("enum", choices=("pdf", "png", "svg")),
                    "ppi": Param("int", minimum=36, maximum=600)},
            est=estimate(2, "call"),
            guidance=("A Typst document to out/document.pdf, or one out/page-NN.png or .svg a page (at most 64 pages). "
                      "Every file it imports must be an input; the image's bundled fonts are on the font path.")),
    # Run a script using the worker image's toolchain.
    cpu_row("sandbox.run", wall=3600, max_files=SANDBOX_FILES, command=_ops_tools("sandbox_command"), user_sized=True,
            declared=(), declares=_sandbox_outputs,
            params={"runtime": Param("enum", required=True, choices=("python", "node", "bash")),
                    "entry": Param("input", required=True), "argv": Param("argv"),
                    "outputs": Param("enum", choices=("tree", "declared")), "paths": Param("argv")},
            est=estimate(60, "call", "design estimate: the script decides; its wall_s bounds it"),
            guidance=("Runs your own script over the call's inputs: runtime python (numpy, Pillow, matplotlib on Agg), node "
                      "(Node 22) or bash (on PATH: ffmpeg, ffprobe, tesseract, typst, whisper-cli, dot, vips, resvg, pdflatex, "
                      "jq; Blender is /opt/render/blender/blender), entry one of the "
                      "inputs, argv its arguments. A bash entry also reaches /opt/tools/venv/bin/python (numpy, Pillow, "
                      "OpenCV, MediaPipe) and /opt/tools/ml/bin/python (torch on CPU, transformers, "
                      "rembg, onnxruntime). The light set adds, by venv: PySceneDetect, mido, pysubs2, "
                      "OpenTimelineIO, trackers and scipy in /opt/tools/venv, whose MediaPipe reads the face, pose and hand "
                      "bundles in /opt/tools/models; librosa, soundfile, torchaudio and beat_this (run it with dbn=False) in "
                      "/opt/tools/ml, with Depth Anything V2 Small at /opt/tools/models/depth-anything-v2-small for its "
                      "transformers; and on PATH rhubarb (amd64 only), fluidsynth (the program, no Python binding) and "
                      "vmaf. The hosted and the open image both carry it. The studio kit "
                      "(docs/agents.md: audio sheets, the mix gate, the not-slide check) runs here as inputs. "
                      "No internet; it runs as an unprivileged user in its own process "
                      "namespace, and everything it started dies at the wall. Outputs: tree (default) returns every file "
                      "under out/ (at most 64); declared returns the paths you list. You pay for the seconds your script "
                      "runs, including a run that fails or exhausts the machine's memory (64 GiB on the hosted CPU machine) or its disk. For many "
                      "independent runs (seeds, settings, inputs), send one call with items, one argv each, or separate "
                      "calls started together: each runs on its own 16 vCPU machine at once, not one after another.")),

    # -- 3D -----------------------------------------------------------------------------------------------------
    # CPU Cycles at no more than 16 samples, one frame an output: a range over 24 frames splits into items of 24
    # (protocol.FRAME_CHUNK), each on its own 3XL worker, at most 48 frames an item.
    cpu_row("blender.preview", wall=1800, default_wall=1020, max_files=48, user_sized=True, command=_ops_cpu("blender_preview_command"), family="blender",
            version=2, frames=_FRAMES,
            params={"blend": Param("input"), "script": Param("input"), **_FRAME,
                    "samples": Param("int", required=True, minimum=1, maximum=16)},
            est=estimate(7, "frame", "design estimate: one 1080p Cycles frame at 16 samples on 16 vCPU"),
            guidance=("Blender Cycles (on a GPU where the machine has one: the hosted engine asks for an NVIDIA L4 and falls back to 16 vCPU), at most 16 samples, one out/frame_NNNN.png a frame: a scene from a .blend "
                      "input, from a Python script run on Blender's factory startup scene (its cube, camera and light; clear them "
                      "first for an empty one), or a script applied to the .blend. "
                      "Send the whole range as one call: a range longer than 24 frames splits into "
                      "items of 24 frames, each rendered on its own machine at once. EEVEE and Workbench are not offered. When "
                      "the look is right, send the same inputs to blender.render for the final frames.")),
    # Final frames from the same inputs with CPU Cycles through the
    # scene rule sessions share (worker/blender_scene.py), split like the preview, at most 48 frames an item. Version 3:
    # the name was the Batch GPU row's (version 2), now blender.render.gpu, so a call pinned to it is refused.
    cpu_row("blender.render", wall=3600, default_wall=660, max_files=48, user_sized=True, command=_ops_cpu("blender_render_command"), version=3,
            frames=_FRAMES, warm=_scene_state,
            params={"blend": Param("input"), "script": Param("input"), **_FRAME,
                    "samples": Param("int", required=True, minimum=1, maximum=4096), "denoise": Param("bool"),
                    "format": Param("enum", choices=("PNG", "OPEN_EXR")),
                    "resolution_x": Param("int", minimum=16, maximum=16384),
                    "resolution_y": Param("int", minimum=16, maximum=16384),
                    "resolution_percentage": Param("int", minimum=1, maximum=100)},
            est=estimate(60, "frame", "live 12-01, one photoreal 1080p frame at 256 samples with OpenImageDenoise: 39 s on an "
                         "L4, 295 s on 16 vCPU; 60 s is an upper estimate at 128 samples on an L4 and a low one on 16 vCPU"),
            guidance=("Final Blender frames, on a GPU where the machine has one (the hosted engine asks for an NVIDIA L4, and "
                      "falls back to 16 vCPU when none is free within three minutes; the log's BLENDER_DEVICE line says which): Cycles at the samples you set (1 to 4096; adaptive sampling stops "
                      "early where the image is clean), with denoise (OpenImageDenoise) on request, at resolution_x by "
                      "resolution_y and resolution_percentage when set (the file's own otherwise), one out/frame_NNNN.png "
                      "a frame, or .exr with format OPEN_EXR. The scene is a .blend input, a Python script on Blender's "
                      "empty startup scene, or both, as for blender.preview: preview first at a few samples, then render "
                      "the same inputs here. Send the whole range as one call, never frame by frame: a range longer than "
                      "24 frames splits into items of 24, each rendered on its own machine at once (at most 64 items a "
                      "call); each item must finish within its wall (below), so at high samples or 4K send items "
                      "of fewer frames (a 1080p frame at 256 samples took 39 s on an L4 and 295 s on 16 vCPU). Cycles "
                      "only: EEVEE and Workbench are not offered; a call always renders Cycles, and a session of a file "
                      "saved with EEVEE or Workbench needs engine CYCLES in each call. To compare looks (samples, cameras, "
                      "lights), send them as one call with items or as calls started together, not one after another. "
                      "To make a video, encode the frames "
                      "with ffmpeg.run (the frames as inputs, an image sequence pattern such as frame_%04d.png).")),
    # Unoffered (the module docstring, One class). 240 frames (10 s at 24 fps) a call: its 240 output slots, the log's
    # and the result's are 242 grants. Cycles renders with OptiX on the node's T4 and refuses to fall back to the CPU
    # (ops_gpu.blender_command). The family's GPU row for a future warm GPU node.
    _gpu("blender.render.gpu", wall=3600, max_files=240, user_sized=True, command=_ops_gpu("blender_command"),
         family="blender.render", version=2, frames=_FRAMES,
         params={"blend": Param("input", required=True),
                 "engine": Param("enum", choices=("CYCLES", "BLENDER_EEVEE", "BLENDER_WORKBENCH")), **_FRAME,
                 "samples": Param("int", minimum=1, maximum=65536)},
         est=estimate(10, "frame", "design estimate: one 1080p Cycles OptiX frame at 128 samples on a T4", gpu=True),
         guidance=("Blender on a Spot T4 GPU node: Cycles with OptiX, EEVEE or Workbench, one out/frame_NNNN.png a frame "
                   "(240 a call). The node takes about five minutes to start (live A4: 253 to 299 s), so send long ranges "
                   "or high samples here and short previews to blender.preview.")),

    # -- media --------------------------------------------------------------------------------------------------
    # The LGPL FFmpeg on render-cpu-film (the GPU node's own binary), raw argv behind the allowlist. Not measured on CPU.
    cpu_row("ffmpeg.run", wall=1800, default_wall=120, max_files=16, user_sized=True, command=_ops_cpu("ffmpeg_command"), family="ffmpeg", version=2,
            encoders="ffmpeg.run",
            params={"args": Param("argv", required=True)},
            est=estimate(0.4, "input_second", "design estimate for a 1080p libopenh264 encode on 16 vCPU"),
            guidance=("Raw ffmpeg arguments on the CPU, behind an allowlist of options, codecs, filters and formats (no GPL "
                      "encoder or filter); inputs are the call's, outputs go under out/. A drawtext that names no font file "
                      "draws in DejaVu Sans Bold; for another face send its font file as an input and name it in fontfile. "
                      "Prefer media.transcode, "
                      "video.frames or audio.process. To compare encodes, send one call with items, one args each, so "
                      "each runs on its own machine at once.")),
    # Unoffered. NVENC on the Batch GPU node (live A4, 11-10: h264_nvenc at 265 fps on a Spot T4).
    _gpu("ffmpeg.nvenc", wall=1800, max_files=16, user_sized=True, command=_ops_gpu("ffmpeg_command"), family="ffmpeg", version=2,
         params={"args": Param("argv", required=True)},
         est=measured(0.11, "output_second", "live A4, 11-10: h264_nvenc at 265 fps, so 30 fps output at 0.11 s a second",
                      gpu=True),
         guidance=("Raw ffmpeg arguments on the GPU node's NVENC (h264_nvenc, hevc_nvenc) behind the LGPL allowlist. "
                   "The node takes about five minutes to start; worth it only for long or many encodes.")),
    cpu_row("media.transcode", cacheable=True, seats=SEATS_FFMPEG, wall=3600, default_wall=180, max_files=1, command=_ops_media("transcode_command"),
            encodes=True, encoders="media.transcode",
            params={**_TRANSCODE, "container": Param("enum", required=True, choices=(
                        "mp4", "mov", "webm", "mkv", "gif", "mp3", "m4a", "wav", "flac", "ogg", "opus")),
                    "video": Param("enum", choices=("h264", "hevc", "vp9", "av1", "prores", "gif", "copy", "none")),
                    "audio": Param("enum", choices=("aac", "opus", "mp3", "flac", "pcm", "vorbis", "copy", "none"))},
            est=estimate(0.5, "input_second", "design estimate for a 1080p libx264 medium encode on 16 vCPU"),
            guidance=("Full-file transcoding on CPU with the image's FFmpeg: H.264, HEVC, VP9, AV1, ProRes or GIF, each where the "
                      "image has its encoder; AAC, Opus, MP3, FLAC, PCM, Vorbis; optional scale (width or height, aspect kept), fps, CRF, speed, bitrates, trim. One output, out/output.<container>. To compare encodes (codecs, "
                      "CRF, sizes) or transcode many files, send one call with items, one params overlay each.")),
    _gpu("media.transcode.gpu", wall=3600, max_files=1, command=_ops_media("transcode_gpu_command"),
         family="media.transcode",
         params={**_TRANSCODE, "container": Param("enum", required=True, choices=("mp4", "mov", "mkv")),
                 "video": Param("enum", choices=("h264", "hevc", "copy", "none")),
                 "audio": Param("enum", choices=("aac", "opus", "flac", "pcm", "copy", "none"))},
         est=measured(0.11, "output_second", "live A4, 11-10: h264_nvenc at 265 fps on a Spot T4", gpu=True),
         guidance=("media.transcode on the GPU node's NVENC (H.264, HEVC). The node takes about five minutes to start; "
                   "use it for long files, where NVENC's 265 fps beats the CPU.")),
    # Version 2 added times: one frame at each named second, so one call serves one video's timestamps.
    cpu_row("video.frames", cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=120, max_files=121, command=_ops_media("frames_command"), version=2,
            params={"video": Param("input", required=True), "every_s": Param("float", minimum=0.01, maximum=3600),
                    "count": Param("int", minimum=1, maximum=120),
                    "times": Param("numbers", minimum=0, maximum=86_400, max_items=120),
                    "width": Param("int", minimum=16, maximum=8192),
                    "format": Param("enum", choices=("png", "jpeg")), "sheet": Param("bool"),
                    "columns": Param("int", minimum=1, maximum=16), "start": Param("float", minimum=0, maximum=86_400),
                    "duration": Param("float", minimum=0.01, maximum=86_400)},
            est=estimate(0.2, "frame"),
            guidance=("Samples frames from a video: every_s seconds, count frames spread evenly, or one frame at each "
                      "second in times, in the order given (at most 120), as out/frame_NNNN.<png|jpeg>, optionally "
                      "scaled to width; sheet adds out/sheet.<format>, a contact sheet of them in columns. A time at or "
                      "past the video's end fails the call by name.")),
    cpu_row("audio.process", cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=120, max_files=1, command=_ops_media("audio_command"),
            params={"audio": Param("input", required=True),
                    "format": Param("enum", required=True, choices=("wav", "flac", "mp3", "opus", "aac", "ogg")),
                    "sample_rate": Param("int", minimum=8000, maximum=192_000), "channels": Param("int", minimum=1, maximum=8),
                    "bit_depth": Param("enum", choices=("16", "24", "32f")),
                    "start": Param("float", minimum=0, maximum=86_400), "duration": Param("float", minimum=0.01, maximum=86_400),
                    "loudness": Param("float", minimum=-70, maximum=-5), "bitrate_k": Param("int", minimum=8, maximum=1536)},
            est=estimate(0.05, "input_second"),
            guidance=("Audio from any audio or video input: resample (SoX resampler), channels, trim (start, duration), EBU "
                      "R128 loudness to a LUFS target, bit depth, format. One output, out/audio.<format>.")),

    cpu_row("media.probe", cacheable=True, seats=SEATS_FFMPEG, wall=300, max_files=1, command=_ops_tools("probe_command"), declared=("out/probe.json",),
            params={"files": Param("argv", required=True)},
            est=estimate(2, "call", "design estimate: one ffprobe read per file, about a second each"),
            guidance=("ffprobe's JSON of each input named in files (format, streams, chapters: duration, codecs, sizes, frame "
                      "rates, rotation) in out/probe.json, keyed by input name. Cheap: read it before you cut or encode.")),
    cpu_row("media.verify", cacheable=True, seats=SEATS_FFMPEG, wall=1800, max_files=1,
            command=_ops_tools("verify_media_command"), declared=("out/verify.json",),
            params={"file": Param("input", required=True),
                    "width": Param("int", minimum=1, maximum=8192), "height": Param("int", minimum=1, maximum=8192),
                    "fps": Param("float", minimum=0.1, maximum=240),
                    "duration_s": Param("float", minimum=0.01, maximum=86_400),
                    "duration_tolerance_s": Param("float", minimum=0, maximum=10),
                    "audio": Param("enum", choices=("required", "optional", "silent")),
                    "video_codec": Param("enum", choices=("h264", "hevc", "vp9", "av1", "any")),
                    "container": Param("enum", choices=("mp4", "mov", "webm", "mkv"))},
            est=estimate(0.2, "input_second", "design estimate: one full decode at about 6x real time on 16 vCPU, plus "
                         "three seek decodes"),
            guidance=("Probes the file and attempts a full decode of its first video and first audio streams, when present. "
                      "Seeks at the start, middle and end on the first video stream. Records the entire file's sha256 and size. "
                      "Use media.probe to list tracks. Check additional tracks separately if they are required for delivery. "
                      "Optional expectations "
                      "(width, height, fps, duration_s with duration_tolerance_s, audio required/optional/silent, video_codec, "
                      "container) become pass/fail checks in out/verify.json; the call succeeds and passed is the verdict.")),
    cpu_row("media.join", cacheable=True, seats=SEATS_FFMPEG, wall=3600, max_files=1, command=_ops_tools("join_command"),
            encodes=True,
            params={"parts": Param("argv", required=True), "container": Param("enum", choices=("mp4", "mov", "mkv", "webm")),
                    "reencode": Param("bool"), "width": Param("int", minimum=16, maximum=8192),
                    "height": Param("int", minimum=16, maximum=8192), "fps": Param("float", minimum=1, maximum=120)},
            est=estimate(0.3, "input_second", "design estimate: a stream copy is near free; a 1080p libx264 re-encode "
                         "about 0.5 s an input second on 16 vCPU"),
            guidance=("Joins 2 to 64 inputs in order into out/join.<container> (default mp4). Parts that share codecs and "
                      "sizes join by stream copy in seconds; set reencode to fit mixed parts into width x height (default "
                      "1080x1920, letterboxed) at fps (default 30) with 48 kHz stereo; every re-encoded part needs audio. Use it to "
                      "put back together pieces rendered at the same time: separate calls, or a batch's items/<i>/ "
                      "outputs.")),
    # Warm: a state (or a session of the op) holds one whisper-server with the model loaded, whose answer is rebuilt
    # into whisper-cli's own files, byte for byte (tool_run.verb_transcribe); anything it cannot match runs whisper-cli.
    cpu_row("audio.transcribe", cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=1200, max_files=4,
            command=_ops_tools("transcribe_command"),
            warm=_model_state, declared=("out/transcript.json", "out/transcript.srt", "out/transcript.vtt", "out/transcript.ass"),
            params={"audio": Param("input", required=True), "language": Param("id")},
            est=measured(1.5, "input_second", "live 11-17 on 3XL, whisper.cpp small, slower than real time: 1.4 to 1.6 s an "
                         "input second over four calls of 34 to 91 s of audio (jobs 24bbb062, 47e2897f, 9fafb74f on a "
                         "machine two heavy calls share, 39d0142e alone); all four were music, ambience, crowd and sung "
                         "audio with no speech, so speech is not measured and may differ"),
            guidance=("Speech to text with whisper.cpp (the small multilingual model) from any audio or video input: "
                      "out/transcript.json (language, text, and every word with its start, end and probability), and "
                      "captions as out/transcript.srt, .vtt and .ass. language is a code like en (default auto-detect). "
                      "Over audio with no speech it still writes text such as [MUSIC] or (audience applauding), so a "
                      "non-blank line is not proof of speech. For many files, open a session of this op (op_family "
                      "audio.transcribe): it loads the model once, each session call names its own audio and language, "
                      "and the words and captions are the same as a one-shot call's; close it when done, since a session "
                      "bills each second it is held.")),
    # Measure and extract evidence from a media file within one worker call.
    cpu_row("media.evidence", cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=120, max_files=5 + 19, command=_ops_media("evidence_command"),
            params={"source": Param("input", required=True), "mode": Param("enum", choices=("video", "audio", "dense")),
                    "start": Param("float", minimum=0, maximum=86_400), "end": Param("float", minimum=0.01, maximum=86_400),
                    "dense": Param("windows", minimum=0, maximum=86_400, max_items=64),
                    "max_seconds": Param("float", minimum=1, maximum=86_400),
                    "audio_window_samples": Param("int", minimum=24_000, maximum=(25_000_000 - 44) // 2)},
            est=estimate(0.5, "input_second", "design estimate: one 1080p decode with four branches on 16 vCPU and a "
                         "Pillow measurement of each stored frame"),
            guidance=("Reads one video or audio source for analysis with the distribution FFmpeg: out/probe.json (ffprobe), "
                      "out/cuts.json (the printed source times of every decoded frame, of the first frame of each second, of "
                      "each scene change over 0.25 and of each dense window's quarter-seconds), out/measure.json (each "
                      "consecutive pair's difference, the texture of each stored frame, a 96 px grey thumbnail a second), "
                      "out/frames.tar (each stored frame as a JPEG inside 768 px) and out/audio/ (24 kHz mono WAV windows "
                      "and audio.json). start and end bound the window (seconds); dense lists [from, to] seconds from start "
                      "to read four times a second; mode audio reads only the sound, mode dense only the dense windows.")),

    # The concatenation preset uses x264 at CRF 18 and AAC 96 kbps at 44.1 kHz. Version 2: version 1
    # was the plain join, now media.join.
    cpu_row("media.concat", cacheable=True, seats=SEATS_FFMPEG, wall=3600, max_files=1, command=_ops_media("concat_command"), version=2,
            encodes=True,
            params={"clips": Param("clips", required=True, minimum=0, maximum=86_400, max_items=64),
                    "width": Param("int", minimum=16, maximum=4096), "height": Param("int", minimum=16, maximum=4096),
                    "fps": Param("float", minimum=1, maximum=120), "crf": Param("int", minimum=0, maximum=51)},
            est=estimate(0.4, "output_second", "design estimate: a 1080x1920 libx264 medium encode at crf 18 on 16 vCPU"),
            guidance=("Cuts and joins clips into one video, out/output.mp4: each clip is {input, in_s, out_s} (seconds; "
                      "out_s absent runs to the clip's end), scaled only down and padded with black to width x height "
                      "(default 1080x1920, even), optional fps, its audio made stereo (silence for a clip with "
                      "none). A clip's caption and cta are drawn in white on a dark box near the bottom, the cta lowest and "
                      "largest; a line feed starts a new line. crf defaults to 18 for H.264 "
                      "and 32 for VP9; the sound is AAC at 44.1 kHz or Opus at 48 kHz, 96 kbit/s.")),

    # -- image and vector (image.sheet's limits: SHEET_* in protocol.py) -----------------------------------------
    # Version 2 added blur_sigma (a blurred placeholder, as the thumbnail ladder makes). Send many images as items.
    cpu_row("image.convert", cacheable=True, seats=SEATS_LIGHT, wall=600, max_files=1, command=_ops_tools("image_convert_command"), version=2,
            params={"image": Param("input", required=True),
                    "format": Param("enum", required=True, choices=("png", "jpeg", "webp", "avif", "tiff", "gif")),
                    "width": Param("int", minimum=1, maximum=16384), "height": Param("int", minimum=1, maximum=16384),
                    "fit": Param("enum", choices=("contain", "cover", "fill")), "quality": Param("int", minimum=1, maximum=100),
                    "blur_sigma": Param("float", minimum=0.1, maximum=100)},
            est=estimate(1, "image"),
            guidance=("Converts and resamples one image with libvips: format, a width and/or height box with fit contain "
                      "(default, inside the box), cover (fills it, cropped to the most interesting part) or fill "
                      "(stretched), quality, and blur_sigma, a Gaussian blur in output pixels after the resample. One "
                      "output, out/image.<format>; send many images as items, one image each.")),
    cpu_row("svg.trace", cacheable=True, seats=SEATS_LIGHT, wall=600, max_files=1, command=_ops_tools("svg_trace_command"),
            params={"image": Param("input", required=True), "colormode": Param("enum", choices=("color", "binary")),
                    "mode": Param("enum", choices=("spline", "polygon", "pixel")),
                    "filter_speckle": Param("int", minimum=0, maximum=128), "color_precision": Param("int", minimum=1, maximum=8),
                    "layer_difference": Param("int", minimum=0, maximum=255),
                    "corner_threshold": Param("int", minimum=0, maximum=180),
                    "length_threshold": Param("float", minimum=3.5, maximum=10),
                    "splice_threshold": Param("int", minimum=0, maximum=180), "path_precision": Param("int", minimum=0, maximum=8)},
            est=estimate(3, "image"),
            guidance="Traces a raster image to vectors with vtracer: out/trace.svg, colour or binary, spline or polygon paths."),
    cpu_row("svg.render", cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("svg_render_command"),
            params={"svg": Param("input", required=True), "format": Param("enum", choices=("png", "pdf")),
                    "width": Param("int", minimum=1, maximum=16384), "height": Param("int", minimum=1, maximum=16384),
                    "zoom": Param("float", minimum=0.1, maximum=16)},
            est=estimate(1, "image"),
            guidance="Rasterises an SVG to out/image.png with resvg (width, height or zoom), or converts it to out/image.pdf with librsvg."),
    # An agent looks at many pictures at once: a script's first frames, or a rejected frame beside its redraw.
    cpu_row("image.sheet", cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=2, command=_ops_tools("image_sheet_command"),
            params={"images": Param("argv", required=True), "labels": Param("argv"),
                    "columns": Param("int", minimum=1, maximum=SHEET_COLUMNS_MAX),
                    "cell": Param("int", minimum=64, maximum=1024), "mode": Param("enum", choices=("grid", "pairs")),
                    "format": Param("enum", choices=("png", "jpeg"))},
            est=estimate(0.1, "image", "design estimate: Pillow decodes and fits each picture, about a tenth of a second"),
            guidance=("Lays 1 to 64 pictures (PNG, JPEG, WebP, BMP, GIF or TIFF inputs named in images, in that order) side "
                      "by side as one sheet for an agent or a person to look at, to out/sheet.png (or .jpg) and "
                      "out/sheet.json. Every cell has the same box: cell px wide (default 256) and as tall as the tallest "
                      "picture's shape; each picture is fitted whole and centred, never cropped or stretched, with a thin "
                      "grey edge. labels, one per picture, are drawn under the cells on two lines, the first filled before "
                      "the second, in DejaVu Sans Bold, or in Noto Sans CJK Bold for every label once any has Chinese, "
                      "Japanese or Korean. Before the run each label is laid out as it will be drawn, from tables of the "
                      "two fonts' advance widths: one that cannot fit its two lines whole is refused, saying how many "
                      "characters to cut, and so is one with an emoji. At cell 256 two lines hold about 67 characters of "
                      "lowercase text (81 in the CJK font) or 38 Chinese, Japanese or Korean; at 64, 22 (27) or 12. A "
                      "character beyond Latin, Latin-1, Latin Extended-A, common punctuation and CJK counts as the "
                      "widest glyph, so a label with one can be refused though it would fit. Kerning, which the tables "
                      "leave out, can widen a line by a pixel or two: a label that close to the edge can still be cut "
                      "with an ellipsis, and out/sheet.json marks it label_cut true. columns defaults to min(8, "
                      "pictures). mode pairs takes an even count in "
                      "(before, after) order and keeps each pair on one row: columns must be even and defaults to 4 (two "
                      "pairs a row), with a wider gap between pairs and between rows. A sheet wider than 4096 px is "
                      "refused before it runs; one taller fails by name. out/sheet.json gives the sheet's size and each "
                      "cell's box and picture box by its input and label.")),
    cpu_row("image.edit", cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=2, command=_ops_tools("image_edit_command"),
            params={"image": Param("input", required=True), "ops": Param("argv", required=True),
                    "overlays": Param("argv"), "format": Param("enum", choices=("png", "jpeg", "webp")),
                    "quality": Param("int", minimum=1, maximum=100)},
            est=estimate(1, "image", "design estimate: deterministic Pillow edits, about one second"),
            guidance=("Applies 1 to 32 deterministic edits in order to one picture (PNG, JPEG, WebP, BMP, GIF or TIFF) "
                      "to out/edited.<ext> and out/edit.json. Each entry of ops is a JSON object naming an op: "
                      "crop {op:'crop', x, y, width, height}; "
                      "resize {op:'resize', width, height, fit?:'contain'|'cover'|'fill'}; "
                      "rotate {op:'rotate', angle}; flip {op:'flip', axis:'horizontal'|'vertical'}; "
                      "grade {op:'grade', brightness?, contrast?, saturation?, sharpness?}; "
                      "rect {op:'rect', x, y, width, height, fill?, stroke?, stroke_width?, radius?}; "
                      "composite {op:'composite', image, x, y, width?, height?, opacity?}; "
                      "text {op:'text', text, x, y, size?, color?, stroke_color?, stroke_width?, bg?, padding?, align?, max_width?}. "
                      "Every overlay image named by composite must also be listed in overlays (each an input file). "
                      "Uses DejaVu Sans Bold or Noto Sans CJK Bold when text contains CJK. Output is capped at 8192 px a side.")),
    cpu_row("image.cutout", cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("image_cutout_command"),
            params={"image": Param("input", required=True), "mask": Param("input", required=True),
                    "feather": Param("float", minimum=0, maximum=64), "invert": Param("bool")},
            est=estimate(1, "image"),
            guidance=("A simple cut-out: the image with a mask (white keeps) as its alpha, feathered by a blur radius in "
                      "pixels, to out/cutout.png. Masks come from image.remove_background or image.segment.")),

    # -- ML, on CPU at 32 GiB (BiRefNet general ran out of memory at 7.8 GiB on XL; 3XL carries it) ---------------
    cpu_row("image.remove_background", cacheable=True, seats=SEATS_HEAVY, wall=900, max_files=2, command=_ops_tools("remove_background_command"),
            warm=_model_state, params={"image": Param("input", required=True),
                    "model": Param("enum", choices=("birefnet-general", "birefnet-general-lite", "isnet-general-use", "u2net")),
                    "alpha_matting": Param("bool")},
            est=estimate(10, "image", "design estimate for BiRefNet general at 1024 px on 16 vCPU / 32 GiB (the "
                         "one-class study); lite and isnet are faster"),
            guidance=("Background removal with rembg: BiRefNet general (default, best edges), BiRefNet lite (faster), IS-Net "
                      "or U2-Net. Writes out/cutout.png (RGBA) and out/mask.png; alpha_matting refines hair and fur edges." + _ML_SESSION)),
    cpu_row("image.detect", cacheable=True, seats=SEATS_HEAVY, wall=900, default_wall=120, max_files=2, command=_ops_tools("detect_command"),
            warm=_model_state, params={"image": Param("input", required=True), "labels": Param("argv", required=True),
                    "box_threshold": Param("float", minimum=0.01, maximum=1),
                    "text_threshold": Param("float", minimum=0.01, maximum=1)},
            est=estimate(6, "image", "design estimate for Grounding DINO tiny on 16 vCPU"),
            guidance=("Text-prompted object detection with Grounding DINO tiny: labels are short phrases (\"a red car\"); "
                      "writes out/detections.json (boxes in pixels, scores, labels) and out/annotated.png." + _ML_SESSION)),
    cpu_row("image.segment", cacheable=True, seats=SEATS_HEAVY, wall=1200, max_files=33, command=_ops_tools("segment_command"),
            warm=_model_state, params={"image": Param("input", required=True), **_PROMPTED, "max_objects": Param("int", minimum=1, maximum=16)},
            est=estimate(12, "image", "design estimate for Grounding DINO tiny plus SAM 2.1 small on 16 vCPU"),
            guidance=("Object segmentation and separation with SAM 2.1 small: prompt by labels (Grounding DINO finds the "
                      "boxes) or by a prompts JSON input ({\"objects\": [{\"box\": [x1,y1,x2,y2]} or {\"points\": [[x,y]], "
                      "\"point_labels\": [1]}]}, or a box and points together for one object, in the picture's pixels; "
                      "a point label is 1 to keep, 0 to leave out). For someone half "
                      "hidden, send a box round all of them or a point on each part that shows: a label can bring back "
                      "the head alone. Writes out/mask_NN.png and out/object_NN.png (the cut-out) per object, "
                      "and out/objects.json." + _ML_SESSION)),
    # One seat: SAM 2.1's video propagation holds every frame's features in memory, so it takes the whole machine.
    cpu_row("video.segment", cacheable=True, wall=3600, max_files=17, command=_ops_tools("video_segment_command"), encodes=True,
            warm=_model_state, params={"video": Param("input", required=True), **_PROMPTED, "frame": Param("int", minimum=0, maximum=100_000),
                    "max_objects": Param("int", minimum=1, maximum=8), "max_frames": Param("int", minimum=1, maximum=240)},
            est=measured(2.4, "frame", "live 12-01 on 3XL's 16 vCPU (a t2d-standard-16): 96 frames of 720p, two objects, about "
                         "233 s after a 14 s load; an L4 took 83 s for the same 96 frames"),
            guidance=("Tracks objects through a video with SAM 2.1 small: prompt one frame (default 0) by labels or a prompts "
                      "JSON as image.segment (a label can bring back only the head of someone half hidden, where a box "
                      "round all of them, or a point on each part that shows, brings back the rest; the numbers are the clip's own "
                      "pixels at any size); writes out/mask_NN.mp4 (white keeps) and out/cutout_NN.webm (VP9 with alpha) "
                      "per object and out/objects.json, at most 1280 px on the long side. At most max_frames frames from "
                      "the start (default 120, at most 240); a CPU machine took about 2.4 s a frame for two objects at 720p and an "
                      "L4 about 0.9 s, so trim long clips first."
                      + _ML_SESSION)),

    # -- identity: a face, a voice, a cleaned take (only with the documented consent of the person shown or heard) ----
    # Two seats: MediaPipe and numpy hold a few GiB (at most 4,363 MiB measured on a 1080p shot, an upper bound), the
    # call's own max_frames and max_side bound it, and face_replace.RAW_BUDGET_BYTES (64 GiB) bounds the raw frames
    # one call decodes to disk, so two calls fit the machine's disk. The report holds no clock or memory figure (they
    # go to the call's notes), so the row stays cacheable.
    cpu_row("video.face_replace", cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=600, max_files=7,
            command=_ops_tools("face_replace_command"), encodes=True,
            declared=FACE_OUTPUTS, declares=_face_outputs, params=_FACE,
            est=measured(4.9, "input_second", "live 11-26 on 3XL (16 vCPU), the prototype module through sandbox.run: "
                         "4.92 s an input second over 8.0 s of a 1920x1080 23.976 fps two-shot (192 frames, lossless "
                         "check on), peak 4,363 MiB; with an occluder 5.02 s, and a composite-only "
                         "re-render 3.25 s; larger frames, more faces and the tile sweep take longer"),
            guidance=("Replaces one person's face in one shot with an approved donor plate, on CPU. Use it only with the "
                      "documented consent of the person whose face is used (the donor) and of the person replaced; "
                      "read the render-box-identity skill first. Inputs: video (the shot), donor (a still or a clip "
                      "of the cleared face, front on and evenly lit) and, optionally, occlusion (video.segment's "
                      "out/mask_NN.mp4 of a hand or object that must stay in front, aligned to start). MediaPipe Face "
                      "Landmarker tracks every face: out/track.json holds each face's 478 landmarks, box and yaw a "
                      "frame under one id a person; the call replaces the track seen on most frames unless params.track "
                      "names one from an earlier track.json. The donor is warped onto that track's landmarks and colour "
                      "matched in Lab. Each output is separately editable: out/matte.mp4 (white is replaced) with "
                      "out/matte.json (its erosion and feather), out/replacement.webm (the warped plate alone, VP9 with "
                      "alpha), out/composite.mp4 (the shot with the plate composited; with the matte, .webm in VP9 on an "
                      "image without x264) and out/report.json, whose "
                      "outside_matte_max_abs_diff is 0: every pixel outside the matte is the decoded source's, unchanged "
                      "(lossless adds out/composite.mkv, FFV1, and checks that again after the encode). To correct the "
                      "matte, edit matte.mp4 and send it as edited_matte with replacement.webm as replacement and no "
                      "donor: only the composite is rendered again, and a matte grown past the plate is cut back to "
                      "it (matte.edited_pixels_beyond_plate). One shot a call: a person seen again after "
                      "max_gap_s gets a new id, so identities do not survive a shot cut; cut the shot first, and send "
                      "again only the shot you change. Limits, from a 1080p two-shot: a still plate cannot move its "
                      "mouth or eyes, so in a close-up the result reads as a mask; past a turn of about 45 degrees "
                      "only a cheek patch is replaced; faces under about a tenth of the frame height are found by the "
                      "tile sweep (tile_px, 0 turns it off, else at least 160). At most max_frames frames from start "
                      "(default 300); a call whose raw frames would need over 64 GiB of scratch disk is refused, so "
                      "lower max_frames or max_side for long 4K shots.")),
    # One seat: the converter holds the whole take in memory (1.5 GiB for 45 s), and 300 s is extrapolated.
    cpu_row("audio.voice_convert", cacheable=True, seats=1, wall=900, default_wall=300, max_files=5,
            command=_ops_tools("voice_convert_command"),
            declared=("out/converted.wav", "out/source_se.json", "out/target_se.json", "out/timing.json",
                      "out/report.json"),
            params={"source": Param("input", required=True), "target": Param("input", required=True),
                    "tau": Param("float", minimum=0, maximum=1), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)},
            est=measured(0.19, "input_second", "live 11-26 on 3XL (16 vCPU), the prototype module through "
                         "sandbox.run: 0.19 s an input second for a 45 s 48 kHz source and a 48 s reference, cold, "
                         "the model load included (8.6 s), peak 1.5 GiB; 0.13 s with the model already "
                         "loaded; sources over 45 s, stereo and other rates were not measured"),
            guidance=("Converts the voice identity of one performance to a cleared reference voice with OpenVoice V2's "
                      "tone colour converter, on CPU. Use it only with the documented consent of the person whose voice "
                      "is the target and of the performer; read the render-box-identity skill first. source is one "
                      "voice with no music, a .wav of 0.75 to 300 s (at least 0.75 s of it speech) at a "
                      "common rate (8, 11.025, 16, 22.05, 24, 32, 44.1, 48, 88.2 or 96 kHz); target is a .wav with at least 3 s of speech (10 s "
                      "or more is better). Convert other audio with audio.process first, and cut a longer take at its "
                      "pauses. The words, timing and delivery stay the source's; the timbre becomes the target's. Each "
                      "output is separately editable: out/converted.wav (mono, 24-bit, at the source's rate and exactly "
                      "its sample count, nothing time-stretched), out/source_se.json and out/target_se.json (the two "
                      "speaker embeddings), out/timing.json (the take's lag against the source overall and for each "
                      "stretch of speech, and its pauses matched to the source's) and out/report.json (pins, sha256s, "
                      "levels and a weak same-model identity score). tau (0 to 1, default 0.3) is how much of the "
                      "model's spread is sampled and seed (default 0) fixes the draw; torch always runs 16 threads, and "
                      "on the machine where it was checked the same inputs, tau and seed gave the same take (other "
                      "machines were not checked, so keep approved takes rather than regenerating them); to fix one "
                      "line, convert only that take again. Limits: the model works at 22,050 Hz, so by design the take "
                      "carries nothing above about 11 kHz (not measured); noisy, music-bed and multi-voice sources "
                      "were not tested, expect poor results; no watermark is added; the measured take has had no "
                      "listening test, so listen before you use one.")),
    # Light seats: deep-filter and FFmpeg's filters run on a few hundred MB (418 MB peak for the process tree on a
    # 40 s take). The module holds the take in float32 a few times over, measures the delay on a window of at most
    # 2**21 samples, and refuses a take over ten minutes of stereo at 48 kHz (dialogue_clean.MAX_TOTAL_SAMPLES), so a
    # call stays near 2 GiB at most. Without deep-filter (arm64, most native hosts) the row stays listed: only method
    # deepfilternet3 is refused, NOT_IN_IMAGE.
    cpu_row("audio.clean", cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=120, max_files=2,
            command=_ops_tools("clean_command"), declared=("out/cleaned.wav", "out/report.json"),
            params={"audio": Param("input", required=True),
                    "method": Param("enum", choices=("deepfilternet3", "ffmpeg_afftdn")),
                    "atten_limit_db": Param("float", minimum=0, maximum=100), "postfilter": Param("bool"),
                    "reduction_db": Param("float", minimum=6, maximum=40),
                    "highpass_hz": Param("float", minimum=0, maximum=400), "bit_depth": Param("enum", choices=(16, 24, 32)),
                    "max_lag_s": Param("float", minimum=0.01, maximum=2), "tail_pad_s": Param("float", minimum=0, maximum=1)},
            est=measured(0.185, "input_second", "live 11-26 on 3XL (16 vCPU), a machine other jobs shared, the "
                         "prototype module through sandbox.run: deepfilternet3 0.185 s an input second on a 40 s 48 kHz "
                         "mono speech take (7.5 s), 418 MB peak for the process tree; ffmpeg_afftdn 0.027 s "
                         "an input second"),
            guidance=("Takes steady noise, hum and room tone out of a speech recording and gives back a take with the "
                      "same length, sample rate and channel count, with the same number of samples, so it lines up "
                      "with the original: out/cleaned.wav has the input's sample rate, channel count and number of "
                      "samples (each method's delay is measured against the input and removed), so it replaces the "
                      "original on a timeline without drifting; out/report.json holds the delay removed, loudness and "
                      "peak before and after, and clipping. Any audio or video input; its first audio stream is read. "
                      "method deepfilternet3 (default) is DeepFilterNet 3, a neural speech enhancer (amd64 "
                      "engines only; elsewhere use ffmpeg_afftdn): atten_limit_db caps "
                      "the reduction (100, the default, is none) and postfilter is stronger on faint noise but can thin "
                      "the voice. ffmpeg_afftdn is FFmpeg's FFT denoiser (reduction_db, default 12) after a highpass_hz "
                      "rumble filter (default 70, 0 for none). bit_depth 16 (default), 24 or 32 (float). Keep the original take: the "
                      "cleaned one is a separate file, and a correction cleans only that take again. One call takes up "
                      "to ten minutes of stereo (twenty of mono) at 48 kHz; cut a longer take at its pauses. Measured "
                      "on one 40 s take with synthetic pink noise, hum and clicks 8 dB under the speech: deepfilternet3 "
                      "raised the waveform SNR from 11.9 to 17.5 dB and took the hum down by about 23 dB; ffmpeg_afftdn "
                      "lowered the waveform SNR (its high-pass shifts phase) and on a phase-blind measure gained under "
                      "1 dB (FFmpeg 8.0.1, not the image's 9.0.2). For a take longer than 200 s set wallS (limits.wall_s on the engine's own API) to about 0.6 times its length in seconds.")),
    cpu_row("audio.measure", cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
            command=_ops_tools("audio_measure_command"), declared=("out/audio_measure.json",), encodes=False,
            params={"audio": Param("input", required=True),
                    "start_s": Param("float", minimum=0),
                    "end_s": Param("float", minimum=0),
                    "bands": Param("argv")},
            est=estimate(1, "input_second", "design estimate: FFmpeg decode + numpy FFT band energy and loudness on CPU"),
            guidance=("Measures loudness (RMS dBFS, peak dBFS) and frequency-band energy over a time window [start_s, end_s] "
                      "of any audio or video input (first audio stream) to out/audio_measure.json. start_s defaults to 0; "
                      "end_s defaults to the full length (must exceed start_s). bands optionally lists up to 16 bands as "
                      "'name:low-high' or 'low-high' Hz strings (default: sub_bass:20-80, low:80-250, mid:250-2000, "
                      "high:2000-8000, air:8000-20000).")),

    # -- over the image's tool groups (worker/media_match.py): two measures, depth and a filled hole ---------------------
    cpu_row("video.face_match", cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
            command=_ops_tools("face_match_command"), encodes=False,
            params={"subject": Param("input", required=True), "reference": Param("input", required=True),
                    "every_s": Param("float", minimum=0.04, maximum=60), "max_stills": Param("int", minimum=1, maximum=240)},
            est=measured(0.8, "input_second", "live 12-01 on 3XL's 16 vCPU: 8 stills of a 4 s clip in 3 s"),
            guidance=("Measures whether a clip or picture (subject) shows the face of a reference clip or picture: YuNet "
                      "(MIT) and SFace (Apache-2.0), on CPU. Writes out/report.json: a cosine for a still every every_s "
                      "seconds (default 1, at most max_stills, default 120), the median and the worst. The same person is "
                      "0.363 and above by SFace's own figure. The largest face of each still is read. A measure for a "
                      "casting or a continuity check, never proof of who a person is; read the render-box-identity skill "
                      "before using a real person's face.")),
    cpu_row("audio.speaker_match", cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
            command=_ops_tools("speaker_match_command"), encodes=False,
            params={"subject": Param("input", required=True), "reference": Param("input", required=True)},
            est=measured(5.0, "input_second", "live 12-01 on 3XL's 16 vCPU: 3.4 s of speech in 16 s on a machine just made, "
                         "nearly all of it the model's first read"),
            guidance=("Measures whether a recording (subject) sounds like the speaker of a reference: SpeechBrain's ECAPA-TDNN "
                      "(Apache-2.0), on CPU. Writes out/report.json: a cosine for the whole and for each 3 s of speech, and "
                      "the worst. The same speaker is 0.25 and above by SpeechBrain's own figure; a match well above it on "
                      "every window is a good take. Reads the first ten minutes. Music and noise lower it: clean the take "
                      "first with audio.clean. Never proof of who a person is.")),
    cpu_row("video.depth", cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=1200, max_files=3,
            command=_ops_tools("depth_command"), encodes=True,
            params={"video": Param("input", required=True), "max_frames": Param("int", minimum=1, maximum=480),
                    "side": Param("int", minimum=160, maximum=1280)},
            est=measured(1.2, "frame", "live 12-01 on 3XL's 16 vCPU: 24 frames of 360p in 28 s on a machine just made"),
            guidance=("Estimates relative depth for each frame of a clip with Video Depth Anything Small (Apache-2.0), steady "
                      "over time, on CPU. Writes out/depth.mkv (16-bit grey, lossless), out/depth.mp4 to look at (near is "
                      "white; out/depth.webm on an image without x264) and out/report.json. Depth is relative over the whole "
                      "clip, never metres. At most max_frames frames (default 120) and side pixels on the long side (default "
                      "1280).")),
    cpu_row("image.inpaint", cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
            command=_ops_tools("inpaint_command"), encodes=False,
            params={"image": Param("input", required=True), "mask": Param("input", required=True),
                    "grow": Param("int", minimum=0, maximum=32)},
            est=measured(15.0, "image", "live 12-01 on 3XL's 16 vCPU: one 720p picture in 15 s on a machine just made"),
            guidance=("Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU. mask is the "
                      "picture's size, white on what to remove (image.segment makes one); it is grown by grow pixels (default "
                      "4). Writes out/filled.png, every pixel outside the grown mask unchanged, and out/report.json. The "
                      "model draws 512 pixels across the hole's surroundings: a hole over about 250 pixels wide is drawn "
                      "smaller and enlarged, so it looks soft. The fill is invented.")),

    # -- the ML set (worker/ml_media.py; images/render_ml.sh): consent rules as above for a face or a voice ------------
    # One seat each: the speech models take 5 to 9 GiB, MuseTalk and SeedVR2 most of an L4's 24 GB.
    cpu_row("audio.speak", cacheable=True, seats=1, wall=1800, default_wall=600, max_files=64,
            command=_ops_tools("speak_command"), encodes=False,
            params={"script": Param("input", required=True), "takes": Param("int", minimum=1, maximum=8),
                    "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                    "language": Param("enum", choices=("Auto", "English", "Chinese", "Japanese", "Korean", "German", "French",
                                                       "Russian", "Portuguese", "Spanish", "Italian"))},
            est=measured(10.0, "output_second", "live 12-01 on one L4 (with 3XL's 16 vCPU): two lines in two voices, 9.5 s of speech "
                         "in 92 s, most of it the two models' first load; a CPU machine took 152 s for the same script"),
            guidance=("Performs written lines in a synthetic voice, to a direction, with Qwen3-TTS 1.7B (Apache-2.0), on a "
                      "GPU machine when one is free and on CPU otherwise. script is a .json input: {\"lines\": [{\"text\", \"direction\", \"voice\" or \"design\", "
                      "\"seed\"}]}, 1 to 20 lines of up to 1,000 characters. direction says how the line is played "
                      "(\"furious, barely holding it together\"); voice is a preset (aiden, dylan, eric, ono_anna, ryan, "
                      "serena, sohee, uncle_fu, vivian); design describes a new voice in words (\"an old sea captain, low "
                      "and gravelly\") instead. takes (1 to 8, default 1) performs each line again with the next seed, so "
                      "pick by ear (at most 63 takes a call). Writes out/line_NN_take_NN.wav (48 kHz, mono, 24-bit; the model works at 24 kHz, so "
                      "nothing is above 12 kHz) and out/report.json (seeds and seconds). Keep the takes you approve: to "
                      "fix one line send only that line. A designed voice differs a little from line to line; "
                      "audio.voice_convert brings lines to one reference. Nothing checks the words: read each take back "
                      "with audio.transcribe. No real person's voice is copied.")),
    cpu_row("video.lip_sync", cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=3,
            command=_ops_tools("lip_sync_command"), encodes=True,
            params={"video": Param("input", required=True), "audio": Param("input", required=True),
                    "max_frames": Param("int", minimum=1, maximum=1800), "trim": Param("bool")},
            est=measured(32.0, "input_second", "live 12-01 on 3XL's 16 vCPU (a t2d-standard-16): a 4 s shot of 720p took 129 s of "
                         "work; on one L4 46 s of work, 66 s in all on a machine just made"),
            guidance=("Makes a filmed face's mouth say a new line, with MuseTalk 1.5 (MIT) on MediaPipe's face landmarks, "
                      "on a GPU machine when one is free and on CPU otherwise. Use it only with the documented consent of "
                      "the person shown and of the voice; read the render-box-identity skill first. video is one shot "
                      "where the speaker faces the camera (cut at shot changes first), audio the new line. The largest "
                      "face is followed. Writes out/lip_sync.mp4 (the shot with the new mouth and the line as its sound, "
                      "cut to the line's length; trim false keeps the rest of the shot, silent; a line up to half a second longer than the shot is cut to it, a longer one is refused), out/matte.mp4 (white is replaced; "
                      "every other pixel is the source's before the encode) and out/report.json: frames with a face, how "
                      "the mouth's opening follows the line's loudness and at what lag, before and after, and warnings, which "
                      "says in words when the face was lifted as far as it goes or the mouth follows weakly. A dark face is "
                      "lifted for the model and put back by the same factor. Limits: the mouth is drawn at 256 pixels, so "
                      "a close-up over about 500 pixels wide looks soft; a turn over about 45 degrees, a hand over the "
                      "mouth or a beard can smear; teeth look soft on a dark face. The measure depends on the line: a "
                      "spoken one gave 0.62 on a lit face (-0.03 before) and 0.73 on a dark one, whose own mouth scored 0.79 three "
                      "frames early, so there only the timing improved; a whispered one 0.26 and 0.32, where the "
                      "lag means little, so watch such a take with its sound. At most max_frames frames (default 600).")),
    cpu_row("video.grade_match", cacheable=True, seats=SEATS_LIGHT, wall=1200, default_wall=300, max_files=3,
            command=_ops_tools("grade_match_command"), encodes=True,
            params={"video": Param("input", required=True), "reference": Param("input", required=True),
                    "strength": Param("float", minimum=0, maximum=1)},
            est=measured(5.0, "input_second", "live 12-01 on 3XL's 16 vCPU: 20 s for 4 s of 720p on a machine just made"),
            guidance=("Grades a clip or a picture to a reference picture or clip with a learned colour model (ModFlows, MIT), "
                      "on CPU, and gives the grade back as a LUT so it stays editable. Writes out/grade.cube (33 points, "
                      "for FFmpeg lut3d, DaVinci Resolve or any editor), out/graded.mp4 (out/graded.png for a picture; "
                      "the sound is kept) and out/report.json (mean Lab of the shot, the result and the reference). "
                      "strength (0 to 1, default 1) is how far it goes: each channel of the result's mean is held to that share "
                      "of the way from the shot to the reference, and kept_of_the_move in the report says how much of the "
                      "model's own move was left (a dark shot of lightness 27.4 came out at 22.2 for a reference of 22.9). "
                      "Send 0.5 and 1 as items and compare by eye. One grade is fitted to the whole shot (nine frames over its length), "
                      "so it does not flicker; grade one shot a call, and reuse the .cube on the same setup. Limits: it moves colour only, so it cannot relight; a far brighter reference "
                      "lifts noise; check skin.")),
    cpu_row("video.relight", cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=900, max_files=4,
            command=_ops_tools("relight_command"), encodes=True,
            params={"video": Param("input", required=True), "azimuth": Param("float", minimum=-180, maximum=180),
                    "elevation": Param("float", minimum=-90, maximum=90), "kelvin": Param("int", minimum=1000, maximum=20_000),
                    "red": Param("float", minimum=0, maximum=1), "green": Param("float", minimum=0, maximum=1),
                    "blue": Param("float", minimum=0, maximum=1), "key": Param("float", minimum=0, maximum=10),
                    "ambient": Param("float", minimum=0, maximum=2), "max_frames": Param("int", minimum=1, maximum=1800)},
            est=measured(18.0, "input_second", "live 12-01 on 3XL's 16 vCPU: 48 frames of 720p in 43 s on a machine just made"),
            guidance=("Adds one directional light to a clip from depth it estimates (Depth Anything V2 Small, Apache-2.0), "
                      "on CPU. azimuth (degrees, negative is from the left, default -45), elevation (default 25), the "
                      "light's colour by kelvin (default 3200) or red, green and blue together, key (its strength, default 2) and "
                      "ambient (how much of the original light stays, default 0.5). Writes out/relit.mp4 (the sound is "
                      "kept), out/light.mp4 (the light alone, to composite yourself), out/depth.mp4 (near is white) and "
                      "out/report.json. Limits: no cast shadows, and the light already in the picture stays, so it shapes "
                      "and tints a shot rather than replacing its lighting; a flat wall gets no shape. For a scene you "
                      "built in 3D, change its lamps and render again instead. At most max_frames frames (default 600).")),
    cpu_row("video.interpolate", cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=2,
            command=_ops_tools("interpolate_command"), encodes=True,
            params={"video": Param("input", required=True), "factor": Param("enum", choices=(2, 4)),
                    "max_frames": Param("int", minimum=2, maximum=1200)},
            est=measured(19.0, "input_second", "live 12-01 on one L4 (with 3XL's 16 vCPU): 47 new 720p frames in 38 s on a "
                         "machine just made"),
            guidance=("Doubles or quadruples a clip's frame rate by drawing the frames between (FILM, Apache-2.0), on a GPU "
                      "machine when one is free and on CPU, slowly, otherwise. factor is 2 (default) or 4; the length "
                      "and the sound stay. Writes out/interpolated.mp4 and out/report.json. For slow motion, then retime "
                      "with ffmpeg.run. Cut at shot changes first: it would blend the two shots. Very fast motion and "
                      "spinning wheels can smear. At most max_frames input frames (default 300).")),
    cpu_row("video.upscale", cacheable=True, seats=1, wall=3600, default_wall=1800, max_files=2,
            command=_ops_tools("upscale_command"), encodes=True,
            params={"video": Param("input", required=True), "height": Param("int", minimum=480, maximum=2160),
                    "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "max_frames": Param("int", minimum=1, maximum=600)},
            est=measured(165.0, "input_second", "live 12-01 on one L4 (with 3XL's 16 vCPU): 30 frames of 360p to 1080p in 208 s "
                         "on a machine just made; to 720p about half"),
            guidance=("Restores and enlarges a clip with SeedVR2 3B (Apache-2.0), on a GPU machine only: the call waits in "
                      "line until one is free. height is the short side asked for (default 1080). Writes out/upscaled.mp4 "
                      "(the sound is kept) and out/report.json. It invents detail, so never use the result as evidence "
                      "of what a camera saw, and compare faces and lettering with the source. About 5 s a 1080p frame, so "
                      "send short shots. At most max_frames frames (default 240; 600 at 1080, 150 at 2160).")),
))

#: The core pack's table. A host can add operation packs with ``build_table``.
OPS: dict[str, OpSpec] = build_table((CORE,))
OFFERED_OPS: dict[str, OpSpec] = {name: spec for name, spec in OPS.items() if spec.offered}


def open_ops(table: Mapping[str, OpSpec]) -> tuple[str, ...]:
    """The open catalogue of ``table``, in its order: every offered row that installs nothing."""
    return tuple(name for name, spec in table.items() if spec.offered and spec.installs is None)


OPEN_OPS: tuple[str, ...] = open_ops(OPS)
