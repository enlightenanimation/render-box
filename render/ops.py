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
- ``OPEN_OPS``: every offered op that installs nothing and is not on ``PUBLIC_VIDEO`` egress, ``open_ops(OPS)``. ``open_ops(table)`` is that list for any
  table, the default ``ops`` of a new tenant key (the gateway passes its own to ``protocol.parse_tenants``).
- ``SESSION_FAMILIES``: the families a session (a held worker with its scene or models loaded) may host.
- ``OpSpec(name, version, family, image, tier, cls, egress, wall_s_max, output_rule, declared_outputs,
  max_output_files, command, estimate, guidance, state, params, members, installs, frames)``:
  ``state`` is the row's state class, required (``STATES``: ``world_source``, ``world_derived``, ``reads``,
  ``files``; their meaning is beside ``STATES``); ``tier`` ``aca`` | ``batch``; ``egress`` ``blob`` (Deny plus the storage hosts the call may reach) | ``public-video`` (``PUBLIC_VIDEO``) | ``vm`` (a Batch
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
- ``OpSpec.seats``: how many of one call's items one machine may run at once (default 1). Every one-use ACA row runs
  on reusable machines (``shares(spec, hold_s)``): a call's items share the machines Azure gives the call, a machine
  that finishes an item takes the next, and after the call its machines stay idle a short while for the tenant's next
  call of the same scope (``dispatcher``, Batching and Machines). Only fixed tools that read nothing but their inputs,
  run no caller code, open no browser and whose memory the row bounds get more than one seat; the reason is written
  beside each row. A row of one seat runs each item on a machine of its own, deleted after it; a plain call of such a
  row (no items) runs alone on a machine its scope may use again (``reuses``): the machine's shared folders (the input
  store, HOME, TMPDIR, ``/dev/shm``) are emptied before the call reports its end (``tiers.aca.launch_script``), and the
  next plain call of the scope, image and class takes it within ``MACHINE_IDLE_S``, as clean as a new one, without the
  new machine's start (8 Dec 2026; before, every such call made and deleted a machine of its own).
- ``OpSpec.warm``: the row keeps a warm state between calls (``dispatcher``, Warm states), a function from a call's
  params to the params it sends the state (None for a call that cannot run on one). Default None. Set on
  ``blender.render`` (the scene: Blender's start, the file, its textures and BVH; a one-shot render and a session render
  share ``worker/blender_scene.py``, so a call renders the same frames either way) and on the four ML rows
  (``image.remove_background``, ``image.detect``, ``image.segment``, ``video.segment``: the models in memory), and on
  ``audio.transcribe`` (whisper.cpp's model held by one ``whisper-server``, whose answers ``tool_run.verb_transcribe``
  writes as whisper-cli's own files, falling back to whisper-cli for anything it cannot match exactly). A call's
  items run through warm states too, one a machine, so a split range loads its scene once a machine. A call sets how
  long its state is kept with ``limits.keep_warm_s`` (``protocol.KEEP_WARM_S`` = 15 s, 0 to 900, 0 for none). Not on
  ``blender.preview``: its one-shot argv (``ops_cpu.blender_preview_command``: the file, then a samples-and-device
  expression and Blender's own ``-s``/``-e``/``-F PNG``) is not the shared scene rule (``worker/blender_scene.py``) a
  state renders with, and its session family (``blender``) is not ``blender.render``'s, so it shares no scene key and
  its frames could differ on a state.
- ``Estimate(start_s, run_s, unit, measured, basis)``: seconds to start a worker and seconds per unit, each from a live
  meter (``measured``) or labelled an estimate; ``basis`` says which. ``on_xl`` labels a row measured on XL only.
- ``OpSpec.default_wall_s`` (None keeps the ceiling), ``OpSpec.default_wall(params, items=())`` (the wall of a call
  that names none, ``protocol.default_wall_s``) and ``OpSpec.wall_guidance()``; ``public()``
  lists ``default_wall_s`` (one frame's, for a frame op) and ``join``.
- ``OpSpec.long_job``: dated guidance for work planned in minutes. ``public()`` lists it for ``splat.train`` and
  ``chem.batch``. The median warm budget for new model selection is separate from the wall of an individual call.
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
import re
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from .protocol import FRAME_CHUNK, FRAME_WALL_S, PIXEL_FRAMES_MAX, SHEET_COLUMNS_MAX, Param, call_pieces, default_wall_s
from .protocol import valid_path
from . import published
from .protocol import HOSTED_CARRIES, IMAGE_TOOLS, default_container, default_video_codec, image_carries, video_encoder
from .protocol import SESSION_FAMILIES as _SESSION_FAMILY_TABLE

BLOB, VM = "blob", "vm"
#: The one egress class open past the storage hosts (decided 14 Dec 2026): Deny plus the staging host (the call's
#: output slots) and YouTube's own hosts, never the tenant's stores. Its rows run alone on a one-use machine, deleted
#: after the call (never shared or reused, ``shares``/``reuses``), and are not in the open catalogue (``open_ops``): a
#: tenant key names them. ``media.fetch`` is the one such row.
PUBLIC_VIDEO = "public-video"
PUBLIC_VIDEO_HOSTS = ("youtube.com", "www.youtube.com", "m.youtube.com", "youtubei.googleapis.com", "i.ytimg.com",
                      "*.googlevideo.com")
ACA, BATCH = "aca", "batch"
CPU, GPU = "cpu", "gpu"
CPU_IMAGE, GPU_IMAGE = "render-cpu-film", "render-gpu"

#: Every op's state class (``OpSpec.state``, required): what its outputs are to a world (``world``), the one place
#: this is said. ``GET /render/ops``, the tool descriptions, the docs index, the knowledge graph and the
#: ``render-box-worlds`` skill all read it from the row. A world holds three kinds of path, and ``worldmerge`` treats
#: each by its own rule; an op's class says which kind its outputs become when they are kept:
#:
#: - ``world_source``: text a person or agent goes on editing (a script, curves, a grade, fitted values, a transcript):
#:   kept as source and merged by unit or line. A ``tree`` row (one working tree it changes in place) is always one.
#: - ``world_derived``: built from source the world keeps (a scene, a program, a spec, a cue sheet): rebuilt from that
#:   source, never merged. Store results outside source-only projects.
#: - ``reads``: measures, checks and probes: only reports and metrics, never source. Keep reports outside source-only
#:   projects and identify the version they read.
#: - ``files``: file in, file out (convert, cut, encode, clean, restore): no recipe in a world; a kept output is an
#:   asset taken whole by one side, never merged.
#:
#: A held machine (``warm``, a session of ``protocol.SESSION_FAMILIES``) is not a state: it is a cache of loaded work,
#: lost when it ends. What a session leaves in a world follows its op's class: a ``scene`` session saves its scene (a
#: ``world_derived`` .blend), a ``world`` session commits its ``world_source`` outputs, a ``model`` session commits
#: nothing (``SESSION_KEEPS``, held by ``build_table``).
SOURCE, DERIVED, READS, FILES = "world_source", "world_derived", "reads", "files"
STATES = (SOURCE, DERIVED, READS, FILES)
#: What the tool descriptions say of each class, appended to every row's guidance (``cpu_row``).
STATE_NOTES = {
    SOURCE: " State: world source. Save only editable source selected for reuse. Merge text by unit or line.",
    DERIVED: " State: world derived. Rebuild after a source change. Keep results outside source-only projects. "
             "Never merge or hand-edit a derived result.",
    READS: " State: reads. Keep reports and metrics outside source-only projects. Record the version measured.",
    FILES: " State: files. A file selected for reuse as a source asset is taken whole, never merged.",
}
#: What a trained model in the op gives back (``OpSpec.model_output``). Every row says which, because a directory that
#: bars AI-made media lists an op by this field alone and hides a row that does not say.
#: ``NO_MODEL``: no trained model runs, or none the op offers. A script sent as an input is its author's own program.
#: ``MODEL_DATA``: a model reads and its output is data: words, times, boxes, a mask to choose by, depth, motion, joints,
#: a score. Code makes any picture or sound from it (``video.relight`` lights a clip by an estimated depth map,
#: ``video.reframe`` crops where the face is), so the op stays listed.
#: ``MODEL_MEDIA``: a model draws, cleans, fills, mattes or speaks what comes back as image, video or audio.
NO_MODEL, MODEL_DATA, MODEL_MEDIA = "none", "data", "media"
MODEL_OUTPUTS = (NO_MODEL, MODEL_DATA, MODEL_MEDIA)


@dataclass(frozen=True)
class MachineType:
    """One machine type of the Google tier and how many items it holds at once. ``MACHINE_TYPES`` is the one
    concurrency table (8 Dec 2026: CPU, L4 and G4; an L4 takes fewer GPU items than a G4): the tier makes its
    kinds from it, the pool supervisor packs to it, an op's ``machines`` names its rows, and the pooled test plans with
    it. CPU seats follow the vCPUs (one core kept for the machine, ``SEAT_CORES`` a seat); GPU slots share the card
    under MPS, each with ``slot_vram_gib`` (``GPU_RESERVE_GIB`` kept for the driver and MPS)."""
    name: str
    machine: str
    vcpus: int
    ram_gib: int
    gpu: str | None = None
    #: The CUDA architecture the kernel caches are built for (``sm_89`` an L4, ``sm_120`` an RTX PRO 6000).
    arch: str | None = None
    vram_gib: int = 0
    gpu_slots: int = 0
    mps: bool = False
    #: What the numbers rest on: a measurement, or "unmeasured" until the pooled test.
    basis: str = ""

    @property
    def cpu_seats(self) -> int:
        return (self.vcpus - 1) // SEAT_CORES

    @property
    def slot_vram_gib(self) -> float:
        # Rounded down, so the slots together never ask for more than the card has.
        return math.floor((self.vram_gib - GPU_RESERVE_GIB) / self.gpu_slots * 10) / 10 if self.gpu_slots else 0.0

    def slots_for(self, vram_gib: float) -> int:
        """The GPU slots an item needing ``vram_gib`` takes on this type (0 on a CPU machine or for no VRAM)."""
        return math.ceil(vram_gib / self.slot_vram_gib) if self.gpu_slots and vram_gib > 0 else 0

    def need(self, vram_gib: float) -> dict[str, Any]:
        """What an item needing ``vram_gib`` declares to this type's pool supervisor (``worker/pool_supervisor.py``
        ``Need``): one CPU seat, its RAM share, and on a GPU type its slots as GPU memory and MPS share."""
        seats = max(1, self.cpu_seats)
        doc: dict[str, Any] = {"cpus": SEAT_CORES, "ram_mib": (self.ram_gib - 4) * 1024 // seats}
        slots = self.slots_for(vram_gib)
        if slots:
            doc["gpu_mem_mib"] = int(slots * self.slot_vram_gib * 1024)
            doc["gpu_share"] = round(slots / self.gpu_slots, 3)
        return doc

    def public(self) -> dict[str, Any]:
        return {"name": self.name, "machine": self.machine, "vcpus": self.vcpus, "ram_gib": self.ram_gib, "gpu": self.gpu,
                "arch": self.arch, "vram_gib": self.vram_gib, "gpu_slots": self.gpu_slots,
                "slot_vram_gib": self.slot_vram_gib, "cpu_seats": self.cpu_seats, "mps": self.mps, "basis": self.basis}


#: Cores in one CPU seat, and the GPU memory kept back from the slots (driver, MPS server, CUDA contexts).
SEAT_CORES, GPU_RESERVE_GIB = 4, 2
#: Above this an op runs only on a G4 (an L4 has 24 GB); so does an op that misses 30 s on an L4.
G4_ONLY_VRAM_GIB = 20
#: Set 12 Dec 2026. Inclusive budgets for new candidates. Retain existing image pins and dated long-job notes.
MODEL_WEIGHT_BYTES = 2_000_000_000
LONG_JOB_RULE_S = 300
LONG_JOB_RULING = re.compile(r"Ruled [0-9]{1,2} (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) 20[0-9]{2}: .+")
MACHINE_TYPES: dict[str, MachineType] = {
    "g4": MachineType("g4", "g4-standard-48", 48, 180, "NVIDIA RTX PRO 6000", "sm_120", 96, 8, True,
                      "8 Dec 2026, us-east5: eight packed OpenMM runs gave 3.8x the throughput under MPS"),
    "l4": MachineType("l4", "g2-standard-16", 16, 64, "NVIDIA L4", "sm_89", 24, 2, True,
                      "unmeasured: two slots until the pooled test reads an L4"),
    "cpu": MachineType("cpu", "t2d-standard-16", 16, 64, basis="16 vCPU: three 4-core seats beside the machine's own core"),
}
#: The order a row's ``machines`` are tried in: a G4 slot costs least (8 slots at $1.74/h against 2 at $0.69/h), then
#: an L4, then a CPU machine where the op has a CPU way.
MACHINE_ORDER = ("g4", "l4", "cpu")
GPU_MACHINES = ("g4", "l4")
CPU_ONLY = ("cpu",)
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
           "takes the next at once. While a workspace has calls running, a machine one of them leaves stays up a few "
           "seconds for that workspace's next call, and calls of one workspace started together share a busy machine's {seats} "
           "seats, so send many "
           "files or variants as one call with items, or as calls started together.")
#: The families a session may host: Blender's scene, and each ML op's models.
SESSION_FAMILIES = frozenset(_SESSION_FAMILY_TABLE)

#: The image manifest beside this file (``images/MANIFEST.json``), whose rows say what each image carries.
IMAGE_MANIFEST = Path(__file__).resolve().parent / "images" / "MANIFEST.json"


def _image_row(image: str, manifest: Path) -> Mapping[str, Any] | None:
    """``image``'s row of the manifest, or None when the manifest cannot be read or names no such image."""
    try:
        rows = json.loads(manifest.read_text()).get("images") or []
    except (OSError, ValueError, AttributeError):
        rows = []
    return next((r for r in rows if isinstance(r, Mapping) and r.get("name") == image), None)


def image_labels_of(image: str = CPU_IMAGE, manifest: Path = IMAGE_MANIFEST) -> dict[str, str]:
    """The features ``image``'s own bake proved, ``{key: value}`` as rows name them (``OpSpec.image_label``): its
    MANIFEST.json row's ``labels``, which ``images/bake.py`` writes. A row without them has proved none."""
    return dict((_image_row(image, manifest) or {}).get("labels") or {})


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
        row = _image_row(image, manifest)
        _CARRIES_READ[key] = (image_carries(row) if row is not None and "carries" in row
                              else {**HOSTED_CARRIES, "encoders": list(HOSTED_CARRIES["encoders"])})
    return dict(_CARRIES_READ[key])


#: ``image_carries_of``'s reads, by manifest, image and the manifest's modification time.
_CARRIES_READ: dict[tuple, dict[str, Any]] = {}


#: What ``CPU_IMAGE``, the one image every offered op runs on, carries: the guidance of this table is written for it.
IMAGE_CARRIES = image_carries_of(CPU_IMAGE)


#: The video codecs of ``media.transcode``, as its row names them, and their encoders where a name needs one.
CODEC_LABELS = {"h264": "H.264", "hevc": "HEVC", "vp9": "VP9", "av1": "AV1", "prores": "ProRes", "gif": "GIF",
                "hap": "HAP", "dxv": "DXV"}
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
    if op in ("media.concat", "web.capture", "web.capture.gpu", "glsl.render", "lottie.render", "manim.render", "video.segment",
              "video.face_replace", "video.depth", "video.lip_sync", "video.lip_sync.sharp", "video.portrait_animate", "video.grade_match", "video.relight", "video.interpolate", "video.upscale",
              "video.face_swap", "video.hand_repair", "video.inpaint", "video.face_restore", "video.matte_refine"):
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
    a live meter; ``basis`` names the measurement or says it is a design estimate. ``sample_s`` is a frame's seconds for one
    sample of one pixel: a call that names its samples and its size is estimated from them instead of ``run_s``."""
    start_s: float
    run_s: float
    unit: str
    measured: bool
    basis: str
    sample_s: float | None = None

    def seconds(self, units: float, params: Mapping[str, Any] | None = None) -> float:
        drawn = [(params or {}).get(key) for key in ("samples", "resolution_x", "resolution_y")]
        if self.sample_s is None or None in drawn:
            return round(self.start_s + self.run_s * units, 1)
        share = ((params or {}).get("resolution_percentage") or 100) / 100
        return round(self.start_s + self.sample_s * math.prod(drawn) * share ** 2 * units, 1)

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
    #: The row's state class, one of ``STATES`` (module constants): required, so a new row cannot leave it out.
    state: str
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
    #: How many of one call's items one machine may run at once (module docstring, ``OpSpec.seats``). Default 1: an
    #: item runs on a machine of its own; a plain call runs alone on a machine emptied after it (``reuses``).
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
    #: The machine types the row may run on, in ``MACHINE_ORDER``: a GPU type means the GPU image, ``cpu`` the lean CPU
    #: image. The Google tier tries them in order (``machine_routes``); a row without ``cpu`` has no CPU way.
    machines: tuple[str, ...] = CPU_ONLY
    #: The GPU memory one call needs (GiB): its MPS share on each GPU type (``MachineType.slots_for``).
    vram_gib: float = 0.0
    #: Whether this call must run on a GPU machine although the row has a CPU way, from its params (``ops.gpu_bound``);
    #: None for a row whose calls all take the row's own route.
    gpu_when: Callable[[Mapping[str, Any]], bool] | None = None
    #: Params that make a call of a row with seats take its whole machine (``takes_whole``).
    whole_when: Callable[[Mapping[str, Any]], bool] | None = None
    #: The label a Google image carries when its bake proved this row (``key``, ``value``): ops whose models, assets or
    #: runners only some images hold. The gateway lists the op unavailable on an image without it (``gce.ImageGate``);
    #: None for a row every image runs.
    image_label: tuple[str, str] | None = None
    #: Why no call may run this row on any engine, with what to use instead; None for a row that runs. The listing says
    #: it (``available`` false), every call and session is refused with it before a quote or a machine, and the
    #: guidance begins with it. The row, its worker code and its consent checks stay.
    withheld: str | None = None
    #: A dated long-job ruling, for instance "Ruled 10 Dec 2026: ...". A long job keeps its wall and its estimate
    #: like any row. Its guidance says it is long and why,
    #: and ``public()`` lists the ruling, so a call is planned in minutes, not seconds.
    long_job: str | None = None
    #: What a trained model in the op gives back, one of ``MODEL_OUTPUTS``. None is a row that has not said: it is
    #: published as null, which a directory edition hides, and a contract test fails on it.
    model_output: str | None = None

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"{self.name}: state is one of {', '.join(STATES)}")
        if self.model_output is not None and self.model_output not in MODEL_OUTPUTS:
            raise ValueError(f"{self.name}: model_output is one of {', '.join(MODEL_OUTPUTS)}")
        if self.output_rule == "tree" and self.state != SOURCE:
            raise ValueError(f"{self.name}: a tree row changes its working tree in place, so its state is {SOURCE}")
        if not self.machines or tuple(m for m in MACHINE_ORDER if m in self.machines) != tuple(self.machines):
            raise ValueError(f"{self.name}: machines is a non-empty subset of {', '.join(MACHINE_ORDER)}, in that order")
        on_gpu = any(m in GPU_MACHINES for m in self.machines)
        if on_gpu != (self.vram_gib > 0):
            raise ValueError(f"{self.name}: a row on a GPU type declares its vram_gib, and only such a row")
        if self.vram_gib > G4_ONLY_VRAM_GIB and "l4" in self.machines:
            raise ValueError(f"{self.name}: needs {self.vram_gib} GiB: more than an L4 runs ({G4_ONLY_VRAM_GIB}), so G4 only")
        if self.vram_gib > MACHINE_TYPES["g4"].vram_gib - GPU_RESERVE_GIB:
            raise ValueError(f"{self.name}: needs more GPU memory than a G4 has")
        if self.tier == BATCH and "cpu" in self.machines:
            raise ValueError(f"{self.name}: a Batch GPU row has no CPU way")
        if self.gpu_when is not None and not (on_gpu and "cpu" in self.machines):
            raise ValueError(f"{self.name}: gpu_when is for a row with both a GPU type and a CPU way")
        if self.default_wall_s is not None and not 120 <= self.default_wall_s <= self.wall_s_max:
            raise ValueError(f"{self.name}: default_wall_s is 120 s to its wall_s_max")
        if self.long_job is not None and not LONG_JOB_RULING.fullmatch(self.long_job):
            raise ValueError(f"{self.name}: long_job is a ruling with its date, 'Ruled <d> <Mon> <yyyy>: <what>'")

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
        return None if count is None else self.estimate.seconds(count, params)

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
                "state": self.state, "model_output": self.model_output, "output_rule": self.output_rule, "declared_outputs": list(self.declared_outputs),
                "max_output_files": self.max_output_files, "needs_code": self.installs is not None,
                "frames": list(self.frames),
                "user_sized": self.user_sized, "cacheable": self.cacheable, "warm": self.warm is not None,
                "seats": self.seats, "machines": list(self.machines), "vram_gib": self.vram_gib, "params": {k: _param_doc(p) for k, p in self.params.items()}, "members": list(self.members),
                "default_wall_s": self.default_wall({key: 0 for key in self.frames}), "join": self.join,
                "long_job": self.long_job, "estimate": self.estimate.public(), "judge_with": JUDGE_WITH.get(self.name),
                "named_outputs": dict(NAMED_OUTPUTS.get(self.name, {})),
                "published": published.op_published(self.name),
                "guidance": self.guidance + self.wall_guidance() + judge_guidance(self.name)
                + published.op_line(self.name) + choice_line(self.name)}


def gpu_bound(spec: Any, params: Mapping[str, Any] | None) -> bool:
    """Whether a call of ``spec`` with these params runs on a GPU machine and on nothing else (its ``gpu_when``): the
    Google tier asks only the row's GPU types for it and never falls back to a CPU machine, the dispatcher seats it on
    no reused machine and no warm state (either may be a CPU machine), and an engine that offers no GPU machine refuses
    it at submit, before any machine starts (``service``). False for a row that names no ``gpu_when``."""
    when = getattr(spec, "gpu_when", None)
    return when is not None and bool(when(params or {}))


def takes_whole(spec: Any, params: Mapping[str, Any] | None) -> bool:
    """Whether a call of ``spec`` with these params runs alone on its machine although its row has seats (its
    ``whole_when``): its program takes every core, and two such beside each other starve (22 Dec 2026: two compiled
    cloth solves, 17 s each alone, both passed 300 s on one machine)."""
    when = getattr(spec, "whole_when", None)
    return when is not None and bool(when(params or {}))


def machine_routes(table: Mapping[str, Any]) -> dict[str, tuple[str, ...]]:
    """Every row of ``table`` that may run on a GPU type, by name: its ``machines`` in order (``OpSpec.machines``). A
    host's tier routes on this alone; a row it does not name runs on a CPU machine."""
    return {name: tuple(spec.machines) for name, spec in table.items()
            if any(m in GPU_MACHINES for m in getattr(spec, "machines", CPU_ONLY))}


def _minutes(seconds: float) -> str:
    return f"{seconds / 60:g}"


def shares(spec: Any, hold_s: int = 0) -> bool:
    """Whether a call of this row runs on a shared machine (``OpSpec.seats``): a one-use row on ACA with more than one
    seat, for a call that asks no hold (a held worker is kept stopped for that call alone)."""
    return spec.tier == ACA and spec.output_rule == "declared" and spec.seats > 1 and not hold_s and spec.egress != PUBLIC_VIDEO


def reuses(spec: Any, hold_s: int = 0) -> bool:
    """Whether a plain call (no items) of this row runs on a machine its tenant and scope may use again: a shared row's
    (``shares``), or a one-use row of one seat on ACA with no hold (8 Dec 2026). A one-seat call is alone on its
    machine, which is emptied after it before it reports its end (``WorkerSpec.alone``), then kept idle
    ``MACHINE_IDLE_S`` for the scope's next plain call of the same image and class, which skips a new machine's start.
    Items of a one-seat row still run each on a machine of its own."""
    return spec.tier == ACA and spec.output_rule == "declared" and not hold_s and spec.egress != PUBLIC_VIDEO


#: Weighted CPU packing budget on one 16-vCPU worker (Google's ``t2d-standard-16``, Azure's 3XL sandbox). Ops keep their declared ``OpSpec.seats``
#: unchanged (preserving public guidance and graph snapshots) while multi-op packing sums ``cpu_seat_units(spec)``
#: against this 16-unit budget: Heavy=16 (1/VM exclusive), Medium=6 (2/VM), Med-Light=4 (4/VM), Light=2 (8/VM).
CPU_SEAT_UNITS = 16

CPU_OP_UNITS: Mapping[str, int] = {
    # Heavy (16 units = 1/VM exclusive: legitimately saturate 10-16 vCPU)
    "sandbox.run": 16,
    "blender.render": 16,
    "blender.preview": 16,
    "glsl.render": 16,
    "media.transcode": 16,
    "policy.train": 16,
    "video.upscale": 16,
    "splat.train": 16,
    "real2sim.reconstruct": 16,
    # Medium (6 units = 2/VM: 2.5-6 vCPU p90)
    "ffmpeg.run": 6,
    "web.capture": 6,
    "audio.speaker_match": 6,
    "audio.voice_convert": 6,
    "video.face_match": 6,
    "audio.voice_clone": 6,
    "video.lip_sync": 6,
    "video.portrait_animate": 6,
    "video.portrait_speak": 6,
    "video.face_replace": 6,
    "video.face_restore": 6,
    "video.face_swap": 6,
    "video.alpha": 6,
    "video.corner_pin": 6,
    "video.planar_track": 6,
    "video.pose_track": 6,
    "video.grade": 6,
    # Med-Light (4 units = 4/VM: 1.8-4.6 vCPU p90)
    "media.verify": 4,
    "measure.cuts": 4,
    "measure.remake": 4,
    "audio.align": 4,
    "video.frames": 4,
    "measure.grade": 4,
    "mesh.collision_set": 4,
    "measure.visual": 4,
    "measure.xray": 4,
    "measure.tokens": 4,
    "video.camera_solve": 4,
    "image.pixel_clean": 4,
    "mix.build": 4,
    "music.beats": 4,
    # Light (2 units = 8/VM: 0.1-2.7 vCPU p90)
    "web.snapshot": 2,
    "face.readback": 2,
    "media.evidence": 2,
    "measure.layout": 2,
    "sound.measure": 2,
    "physics.control": 2,
    "image.film_look": 2,
    "physics.run": 2,
    "image.convert": 2,
    "svg.render": 2,
    "svg.morph": 2,
    "svg.strokes": 2,
    "audio.process": 2,
    "media.probe": 2,
    "blender.check": 2,
    "image.sheet": 2,
    "web.pdf": 2,
    "fluid.sph": 16,
    "softbody.mpm": 16,
    "edit.export": 2,
}

#: Rows whose seats were measured on a 32 GiB machine itself, so ``cpu_seat_units`` does not halve them there. Measured
#: 23 Dec 2026: eight heavy 3D pages (4K, 16 large textures) held 13.7 of the 32 GiB on 16 cores and drew as many a second as
#: four; a light page takes about 1.2 cores for 3 s and 0.25 GiB (on 32 cores 4 at once took 3.1 s and 8 took 3.3 s).
CPU_UNITS_AT_32_GIB = frozenset({"web.snapshot"})


def cpu_seat_units(spec: Any, gib: int = MACHINE_TYPES["cpu"].ram_gib, params: Mapping[str, Any] | None = None) -> int:
    """Weighted CPU seat units for ``spec`` out of ``CPU_SEAT_UNITS`` (16) on a machine of ``gib`` memory. Unknown ops
    derive from ``spec.seats``. ``CPU_OP_UNITS`` was measured on a 64 GiB machine. A smaller one (Azure's 3XL, 32 GiB)
    holds as many fewer of them as it has less memory, so a call keeps the memory it was measured with, but never
    fewer than ``spec.seats``, which were set for that class, and as many for a row measured there
    (``CPU_UNITS_AT_32_GIB``). A call that ``takes_whole`` weighs the whole machine."""
    if takes_whole(spec, params):
        return CPU_SEAT_UNITS
    declared = max(1, int(getattr(spec, "seats", 1) or 1))
    units = CPU_OP_UNITS.get(getattr(spec, "name", ""))
    if units is None:
        return max(2, min(CPU_SEAT_UNITS, CPU_SEAT_UNITS // declared))
    if spec.name in CPU_UNITS_AT_32_GIB and gib >= 32:
        return units
    measured = CPU_SEAT_UNITS // units
    seats = min(measured, max(declared, measured * gib // MACHINE_TYPES["cpu"].ram_gib))
    return units if seats == measured else CPU_SEAT_UNITS // seats


def effective_cpu_seats(spec: Any, gib: int = MACHINE_TYPES["cpu"].ram_gib, params: Mapping[str, Any] | None = None) -> int:
    """Maximum concurrent instances of ``spec`` on one 16-vCPU CPU worker of ``gib`` memory under weighted packing."""
    return max(1, CPU_SEAT_UNITS // cpu_seat_units(spec, gib, params))


def gpu_seat_vram_gib(spec: Any) -> float:
    """Estimated VRAM reservation (GiB) per concurrent GPU MPS slot for ``spec`` (minimum 4 GiB floor)."""
    raw = float(getattr(spec, "vram_gib", 0.0) or 0.0)
    return max(4.0, raw)


#: Pre-VM consent validation rules mirroring ``worker/consent_record.py`` (no worker/ import in core).
CONSENT_SCHEMA = "render.consent.v1"
CONSENT_MAX_BYTES = 64 * 1024

_CONSENT_FACE_ON_FACE = ("face_rights", "target_rights", "non_deceptive")
_CONSENT_NEW_LINE = ("face_rights", "voice_rights", "non_deceptive")
_CONSENT_PERFORMANCE = ("face_rights", "performance_rights", "non_deceptive")
_CONSENT_VOICE_ON_VOICE = ("voice_owner", "performance_rights", "non_deceptive")

CONSENT_RULES: Mapping[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "audio.voice_convert": (("source", "target"), _CONSENT_VOICE_ON_VOICE),
    "audio.voice_clone": (("voice", "text"), ("voice_owner", "script_rights", "non_deceptive")),
    "video.lip_sync": (("video", "audio"), _CONSENT_NEW_LINE),
    "video.lip_sync.sharp": (("video", "audio"), _CONSENT_NEW_LINE),
    "video.portrait_animate": (("source", "driving"), _CONSENT_PERFORMANCE),
    "video.portrait_speak": (("source", "audio"), _CONSENT_NEW_LINE),
    "video.face_restore": (("video",), ("face_rights",)),
    "video.face_swap": (("video", "face"), _CONSENT_FACE_ON_FACE),
}


def consent_requirement(op: str, params: Mapping[str, Any]) -> tuple[tuple[str, ...], tuple[str, ...]] | None:
    """``(required_input_param_names, roles)`` for consent-gated people ops, or None."""
    if op == "video.face_replace":
        second = "donor" if params.get("donor") else "replacement"
        return (("video", second), _CONSENT_FACE_ON_FACE)
    return CONSENT_RULES.get(op)


def check_consent_bytes(raw: bytes | None, input_hashes: Mapping[str, str], required_inputs: tuple[str, ...],
                        roles: tuple[str, ...]) -> tuple[str, str] | None:
    """Validate a ``render.consent.v1`` JSON payload pre-VM. Returns ``(code, reason)`` on refusal, or None if valid."""
    if raw is None or len(raw) > CONSENT_MAX_BYTES:
        return ("CONSENT_REQUIRED", f"params.consent is not a readable {CONSENT_SCHEMA} record")
    try:
        doc = json.loads(raw)
    except ValueError:
        return ("CONSENT_REQUIRED", f"params.consent is not a readable {CONSENT_SCHEMA} record")
    if not isinstance(doc, dict) or doc.get("schema") != CONSENT_SCHEMA:
        return ("CONSENT_REQUIRED", f"params.consent is not a readable {CONSENT_SCHEMA} record")
    for key in ("project", "document"):
        if not isinstance(doc.get(key), str) or not doc[key].strip():
            return ("CONSENT_REQUIRED", f"the record's {key} is empty: name the project and where the "
                    "signed permission is kept")
    for role in ("disclosure", *roles):
        if doc.get(role) is not True:
            return ("CONSENT_REQUIRED", f"the record does not grant {role} (it must be exactly true)")
    expected = [name for name in required_inputs if name in input_hashes]
    named = doc.get("inputs")
    if not isinstance(named, dict) or set(named) != set(expected):
        return ("CONSENT_MISMATCH", f"the record's inputs must name exactly {', '.join(sorted(expected))}")
    for name in expected:
        if named[name] != input_hashes[name]:
            return ("CONSENT_MISMATCH", f"the record was made for another {name} file")
    return None


def egress_hosts(spec: Any, staging_host: str) -> tuple[str, ...]:
    """The hosts a ``public-video`` row's machine may reach: the staging host and ``PUBLIC_VIDEO_HOSTS``, sorted."""
    return tuple(sorted({staging_host, *PUBLIC_VIDEO_HOSTS}))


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


#: ``mesh.fracture`` writes a file a piece: ``worker/fracture.py``'s piece limit and its three documents.
FRACTURE_FILES = 603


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
            state: str | None = None, declared: tuple[str, ...] = ("out/",), rule: str = "declared", family: str | None = None,
            params: Mapping[str, Param] | None = None, members: tuple[str, ...] = (), installs: str | None = None,
            frames: tuple[str, ...] = (), version: int = 1, user_sized: bool = False,
            declares: Callable[[Mapping[str, Any]], tuple[str, ...]] | None = None, join: str | None = None,
            offered: bool = True, cacheable: bool = False,
            warm: Callable[[Mapping[str, Any]], dict[str, Any] | None] | None = None, seats: int = 1,
            default_wall: int | None = None, encodes: bool = False, timeline: bool = False,
            encoders: str | None = None, machines: tuple[str, ...] = CPU_ONLY, vram_gib: float = 0.0,
            image_label: tuple[str, str] | None = None, long_job: str | None = None,
            gpu_when: Callable[[Mapping[str, Any]], bool] | None = None, egress: str = BLOB,
            whole_when: Callable[[Mapping[str, Any]], bool] | None = None,
            model_output: str | None = None, withheld: str | None = None) -> OpSpec:
    """A CPU row on ``CLASS`` and ``CPU_IMAGE``, on ACA behind blob egress (``PUBLIC_VIDEO`` for ``media.fetch``): the one constructor every pack's CPU rows
    use, which also writes the tail of the guidance (the image note, a warm state, shared seats, the cache, the state
    class). ``state`` is required, one of ``STATES``, except on a ``tree`` row, whose state is always ``world_source``."""
    if state is None:
        if rule != "tree":
            raise ValueError(f"{name}: a row names its state, one of {', '.join(STATES)}")
        state = SOURCE
    return OpSpec(name=name, version=version, family=family or name, image=CPU_IMAGE, tier=ACA, cls=CLASS,
                  egress=egress, wall_s_max=wall, output_rule=rule, declared_outputs=declared if rule == "declared" else (),
                  max_output_files=max_files, command=command, estimate=est,
                  guidance=((f"Not offered: {withheld} " if withheld else "") + guidance
                            + image_note(encodes, timeline, IMAGE_CARRIES, encoders) + (_WARM if warm else "")
                            + (_SHARED.format(seats=seats, lead=("With keep_warm_s 0, nothing is kept warm and a "
                                                                  "call's items") if warm else "A call's items")
                               if seats > 1 and rule == "declared" else "")
                            + STATE_NOTES.get(state, "") + (_CACHED if cacheable else "")), state=state,
                  params=params or {},
                  members=members, installs=installs, frames=frames, user_sized=user_sized, declares=declares,
                  join=join, offered=offered, cacheable=cacheable, warm=warm, seats=seats, default_wall_s=default_wall,
                  encodes=encodes, timeline=timeline, encoders=encoders, machines=machines, vram_gib=vram_gib,
                  image_label=image_label, long_job=long_job, gpu_when=gpu_when, whole_when=whole_when,
                  model_output=model_output, withheld=withheld)


#: The refusal of a copied voice (23 Dec 2026): no recording is moved onto a real person's voice until it is opened again.
NO_COPIED_VOICE = ("copied voices are not available. Use audio.speak.cpu to speak the words with a stock voice, or "
                   "audio.process to change a recording without a reference person.")


#: What ``blender.preview`` and ``blender.render`` say of their two engines.
_EEVEE_NOTE = ("engine chooses the renderer: CYCLES (the default) or BLENDER_EEVEE, Blender 5.3's EEVEE, where samples "
               "is its render samples. EEVEE draws on a GPU machine only: the call waits for one and never runs on a "
               "CPU machine, an engine that offers no GPU machine refuses it before any machine starts "
               "(BLENDER_ENGINE_NEEDS_GPU), and a GPU machine whose EEVEE cannot start fails EEVEE_UNAVAILABLE, never "
               "a Cycles frame in its place. The result's run record keeps the engine with the call's params. "
               "Workbench is not offered.")
#: The engine a Blender call names to draw with EEVEE, Blender 5's id.
EEVEE_ENGINE = "BLENDER_EEVEE"
#: The refusal of an EEVEE call where no GPU machine can run it, before any machine starts.
ENGINE_NEEDS_GPU = "BLENDER_ENGINE_NEEDS_GPU"


#: Extensions no call may name, each with its refusal (23 Dec 2026). FLIP Fluids: its public
#: source adds the vendor's lettering to every surface mesh (v1.8.9, ``src/engine/fluidsimulation.cpp``,
#: ``_outputSurfaceMeshThread``), so a customer's liquid would carry it. Not bought, not cut out, not worked around.
WITHHELD_EXTENSIONS = (
    ("flip_fluids_addon", "params.extensions names flip_fluids_addon, which is not offered: its public build writes the "
                          "vendor's name into every liquid surface. Use blender.render with liquid true for a block of "
                          "liquid that falls or spreads, fluid.sph and then liquid.surface for a pour or a splash, or "
                          "particles.cpu for loose drops and spray"),
)


#: What ``blender.render`` says of ``extensions``. The set is ``worker/blender_extension_set.py``, which the op
#: table does not import (it imports no worker module); a contract test keeps this list and the set the same.
_EXTENSIONS_NOTE = (
    'extensions: a list of at most 8 Blender extension ids the image carries, enabled before your script so it '
    'can call their operators through bpy.ops: antlandscape (noise terrain with presets, erosion and a slope '
    'map); archimesh (rooms, doors, windows, stairs, roofs and shelves by parameters); blender_magicavoxel '
    '(MagicaVoxel .vox files as meshes); crosshatch (hatched and engraved images from render passes); curiomesh '
    '(all-quad retopology of a dense mesh, with metrics); cycles_tooner (Toon BSDF materials for Cycles and a '
    'hull outline); easy_clouds (cloud volumes); freestyle_svg_exporter (Freestyle lines written as SVG beside '
    'each frame); h_style_rbd_nodes (rigid-body destruction: Voronoi fracture, glue, a Bullet bake, and '
    'Alembic, FBX or vertex-animation-texture export); mat_baker (a Principled material baked to a PBR texture pack); stepped_animation (holds on '
    'twos, threes or fours from smooth keys); stop_motion_style_animator (stepped and noise curve modifiers for a'
    ' stop-motion feel); smear (smear frames: elongated and multiple in-betweens, motion lines); vecbake (a 3D view '
    'baked to SVG, animated SVG or Lottie); vrm (VRM avatar import and export, humanoid bones and expressions kept); sequence_loader (a mesh or '
    'particle file sequence, one .obj, .ply, .vtk, .vtu or .bgeo file a frame, swapped in frame by frame: best for '
    'rendering a simulation another program wrote; not for a simulation Blender bakes itself: use liquid); '
    'pours and splashes are fluid.sph and then liquid.surface, not an extension. An id outside this list is '
    'refused before any machine starts; an image that does not carry the set yet, or an extension that does not '
    'register, fails the call with BLENDER_EXTENSION_UNAVAILABLE. A script cannot install an extension itself. '
    'None has been run on a hosted machine yet.')


_VOICE_FILES = ("out/converted.wav", "out/source_se.json", "out/target_se.json", "out/timing.json", "out/report.json")
_CHATTERBOX_FILES = ("out/converted.wav", "out/speech.wav", "out/report.json")


def chatterbox(params: Mapping[str, Any]) -> bool:
    return params.get("method") == "chatterbox"


def _voice_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    if not chatterbox(params):
        return _VOICE_FILES
    return _CHATTERBOX_FILES + (("out/converted.mp4",) if str(params.get("source", "")).lower().endswith(".mp4") else ())


def eevee_needs_gpu(params: Mapping[str, Any]) -> bool:
    """``blender.preview`` and ``blender.render``'s ``gpu_when``: a call that draws with EEVEE runs on a GPU machine
    only (13 Dec 2026); a Cycles call keeps the row's route, a GPU first and a CPU machine when none is free."""
    return params.get("engine") == EEVEE_ENGINE


def _scene_state(params: Mapping[str, Any]) -> dict[str, Any] | None:
    """A ``blender.render`` call on a warm scene: the patch its one-shot builder renders (``ops_cpu.render_patch``),
    which the session's Blender applies to the loaded file and undoes after, and the call's ``script`` when it names
    one: the session's Blender runs it on the loaded scene before the patch, as the one-shot render does, then loads
    the file again (``worker/session_blender.py``, Scripts). None for a call with no ``.blend``, one that asks for
    its object log (``trace``) or its depth and object-id passes (``passes``), one with splat sets (``splats``), one
    with molecules (``molecules``) or one that bakes its liquid or smoke (``liquid``, ``smoke``), which only the one-shot render writes,
    imports or bakes, for one that enables Blender extensions (``extensions``), which a warm scene's Blender does
    not hold, and for an EEVEE call, which runs one-shot on a GPU machine of its own."""
    if "blend" not in params or any(params.get(key) for key in ("trace", "passes", "splats", "molecules", "liquid",
                                                                 "smoke", "extensions")):
        return None
    if eevee_needs_gpu(params):   # a warm scene's machine may be a CPU one
        return None
    from .worker import ops_cpu  # noqa: PLC0415 - imported only when such a call is placed
    return {**ops_cpu.render_patch(params), **({"script": params["script"]} if "script" in params else {})}


def _model_state(params: Mapping[str, Any]) -> dict[str, Any]:
    """An ML call on warm models: its own params; it brings its own inputs, as a model session's call does."""
    return dict(params)


def _gpu(name: str, *, wall: int, max_files: int, command: Callable, guidance: str, est: Estimate, family: str,
         state: str, params: Mapping[str, Param], frames: tuple[str, ...] = (), version: int = 1,
         user_sized: bool = False, model_output: str | None = None) -> OpSpec:
    """A Batch GPU row: kept for a future warm GPU node, never offered (the module docstring, One class)."""
    return OpSpec(name=name, version=version, family=family, image=GPU_IMAGE, tier=BATCH, cls=GPU_VM, egress=VM,
                  wall_s_max=wall, output_rule="declared", declared_outputs=("out/",), max_output_files=max_files,
                  command=command, estimate=est, guidance=guidance + STATE_NOTES.get(state, ""), state=state,
                  params=params, frames=frames,
                  user_sized=user_sized, offered=False, machines=GPU_MACHINES, vram_gib=8.0, model_output=model_output)


#: ``image.geometry`` and ``image.lift_to_splat`` a call, from their L4 probe: neither row has run on its own class yet.
GEOMETRY_ESTIMATE = estimate(8.2, "call", "an estimate from live 12-10 on an L4 (the row's class is unmeasured): a "
                             "1024x768 still in 8.0 to 8.2 s a call with the model it ran before (14 Dec 2026: Depth "
                             "Anything 3 Base with Metric Video Depth Anything Small, unmeasured on its own)")
LIFT_ESTIMATE = estimate(11.1, "call", "an estimate from live 12-10 on an L4 (the row's class is unmeasured): 786,432 "
                         "splats (53 MB) from a 1024x768 still in 1.1 s with image.geometry's file, 11.1 s with Depth "
                         "Anything V2 Small")
#: ``video.portrait_animate`` a second of driving clip, from its L4 bench: the row has not run on its own class yet.
PORTRAIT_ESTIMATE = estimate(4.6, "input_second", "an estimate from live 12-10 on an L4 (the row's class is unmeasured): a 5 s "
                             "512x512 driver at 25 fps on a 512x512 still in 22.9 s a call warm (2.5 s loading, 1.8 s "
                             "following the driver, 12.0 s drawing 125 frames, 4.3 s checking), 35.2 s the first on a machine "
                             "with nothing cached; 3.6 GiB peak")
#: ``video.mocap`` a call, from its L4 bench (10 Dec): 5 s of 1080p30.
MOCAP_ESTIMATE = estimate(25.0, "call", "an estimate from the 12-10 bench on an L4 (g2-standard-16; the row's class "
                          "is unmeasured): 5 s of 1920x1080 at 30 fps in 25 s a fresh call with the weights in page "
                          "cache (load 10.5, matte and crop 4.7, check 2.7), 39 s on an empty page cache (load 17), "
                          "33 s with a figure retargeted; 3.65 GiB of GPU memory at most")

#: splat.train (Brush on an L4): steps (minimum, default, cap). Bench 12-10, 120 pictures of a rendered room at
#: 960x540 (105 trained, 15 held out), started from 9,995 surface points: 1,000 steps 17.9 dB / SSIM 0.79 in 20 s,
#: 4,000 24.5 / 0.88 in 47 s, 7,000 28.9 / 0.94 in 77 s, 12,000 33.8 / 0.97 in 133 s, 20,000 37.0 / 0.98 in 228 s,
#: 30,000 38.4 / 0.99 in 335 s; from a random start, 7,000 steps gave 26.3 / 0.90.
SPLAT_TRAIN_STEPS = (100, 7_000, 30_000)
#: The most splats Brush may grow (its default); the bench grew 28,176 by 7,000 steps and 70,656 by 20,000.
SPLAT_TRAIN_MAX_SPLATS = 3_000_000
#: Peak 2.2 GiB (20,000 steps) on the bench; a real capture grows far more splats, and each costs about 1 KB with
#: its gradients and optimiser state.
SPLAT_TRAIN_VRAM_GIB = 8.0
#: Wall: the default covers the default steps on 1280-pixel pictures with room; the cap covers 30,000 steps on many.
SPLAT_TRAIN_DEFAULT_WALL_S, SPLAT_TRAIN_WALL_S = 600, 3600
SPLAT_TRAIN_RULING = ("Ruled 10 Dec 2026: splat.train may run past the 30 s rule as a declared long job, since "
                      "training a scene's splats takes minutes (7,000 steps, 77 s on an L4 in the 12-10 bench)")
SPLAT_TRAIN_ESTIMATE = estimate(77, "call", "an estimate from live 12-10 on an L4 (the row's class is unmeasured): 7,000 steps on 120 pictures at 960x540 in 76.6 s "
                                "(6 s preparing, about 10 ms a step training; more pictures, pixels and splats cost more)")
SPLAT_TRAIN_GUIDANCE = (
    "Trains a scene's Gaussian splats from its pictures and solved cameras with Brush 0.3.0 (Apache-2.0) on the L4, "
    "a declared long job: minutes, not seconds. cameras is out/cameras.json from "
    "video.camera_solve, and the pictures are the ones it solved: either frames (8 to 600 stills, in its order) or "
    "video (the same clip). points (optional) is a starting point cloud, a .ply of x, y, z with red, green, blue: "
    "start from one when you have it (at 7,000 steps it gave 28.9 dB against 26.3 from a random start). Lens distortion (k1) is "
    "removed before training, and each picture is shrunk to max_side pixels (default 1280). One picture in every "
    "holdout_every (default 8) is held out, never trained on, and the trained splats are rendered from its camera "
    "and compared: the call is refused SPLAT_TRAIN_UNRELIABLE when held-out PSNR is below min_psnr (default 22 dB) "
    "or SSIM below min_ssim (default 0.70), because a splat set that cannot draw a view it was not shown will not "
    "hold up when the camera moves. steps (default 7,000, at most 30,000): on a rendered room 7,000 gave 28.9 dB "
    "and SSIM 0.94 in 77 s, 12,000 33.8 dB in 133 s, 30,000 38.4 dB in 335 s; pass a longer wall for more. "
    "Writes out/splats.ply (the 3D Gaussian splatting layout, in video.camera_solve's world: name it in "
    "blender.render's splats, where it renders from the same cameras), out/preview.png (held-out pictures above "
    "their renders) and out/metrics.json. In blender.render, set the view transform to Standard to see the "
    "splats' own colours.")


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
_FACE = {"consent": Param("input", required=True), "video": Param("input", required=True), "donor": Param("input"), "occlusion": Param("input"),
         "edited_matte": Param("input"), "replacement": Param("input"),
         "track": Param("int", minimum=1, maximum=64), "start": Param("float", minimum=0, maximum=86_400),
         "max_frames": Param("int", minimum=1, maximum=1800), "max_faces": Param("int", minimum=1, maximum=8),
         "max_side": Param("int", minimum=256, maximum=3840), "feather": Param("float", minimum=0, maximum=0.25),
         "erode": Param("float", minimum=0, maximum=0.25), "colour_strength": Param("float", minimum=0, maximum=1),
         "smooth": Param("float", minimum=0, maximum=0.95), "max_gap_s": Param("float", minimum=0, maximum=5),
         "tile_px": Param("int", minimum=0, maximum=2048), "occlusion_grow_px": Param("int", minimum=0, maximum=32),
         "occlusion_feather_px": Param("float", minimum=0, maximum=16), "matte_floor": Param("int", minimum=0, maximum=64),
         "crf": Param("int", minimum=0, maximum=40), "lossless": Param("bool")}
#: The platforms ``measure.layout`` and ``video.reframe`` know by name: ``worker/safe_zones.json``'s rows.
SAFE_ZONE_NAMES = ("reels", "shorts", "tiktok", "pinterest", "generic_9x16")


def _cloth_drape_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    """``cloth.drape`` writes its measures and the baked file under the input's own name (``out/<name>.blend``), the
    file a later blender.render step reads: undeclared, the engine dropped it and the chain stopped (farm, 14 Dec)."""
    return ("out/measures.json", "out/" + Path(str(params.get("blend") or "scene.blend")).name)


def _point_track_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    """``video.point_track`` writes its tracks, or with ``dense`` the clip's flow and its field."""
    return ("out/flow.json", "out/flow.npz") if params.get("dense") else ("out/tracks.json",)


def _files(declared: tuple[str, ...], when: Mapping[str, Callable[[Mapping[str, Any]], Any]]) -> dict[str, Any]:
    """A row's ``declared`` and ``declares`` where some files are written only for some params: ``when`` gives each such file its
    condition. A call is held to every file its row promises, so one promised without its condition fails calls that did their
    work (twelve rows did, found 22 Dec 2026; ``test_render_declared_files.py`` keeps the class shut)."""
    if stray := set(when) - set(declared):
        raise ValueError(f"no declared file {sorted(stray)[0]}")
    return {"declared": declared, "declares": lambda params: tuple(p for p in declared if p not in when or when[p](params))}


#: Every file ``mesh.collision`` may write; the boxes only when they are asked for.
COLLISION_OUTPUTS = ("out/repaired.obj", "out/hulls/", "out/collision.xml", "out/primitives.xml", "out/facts.json", "out/metrics.json")


def _to_mjcf(params: Mapping[str, Any]) -> bool:
    """``robot.convert`` writes the other form unless ``to`` names one."""
    return params["to"] == "mjcf" if params.get("to") else str(params["model"]).lower().endswith(".urdf")


def _collision_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    """Held to ``out/primitives.xml`` without ``primitives``, every such call did its work and failed ``OUTPUT_MISSING``
    (22 Dec 2026)."""
    return tuple(p for p in COLLISION_OUTPUTS if params.get("primitives") or p != "out/primitives.xml")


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


#: The physics ops' stability bounds and verification frames (``worker/physics.py``: the stability report, frames).
_PHYSICS_CHECK = {"explode_above": Param("float", minimum=0.001, maximum=1e9),
                  "limit_tolerance": Param("float", minimum=0, maximum=100),
                  "penetration_tolerance": Param("float", minimum=0, maximum=100),
                  "frames": Param("int", minimum=1, maximum=16), "frame_row": Param("int", minimum=0, maximum=65_535),
                  "cameras": Param("argv"), "frame_size": Param("numbers", minimum=16, maximum=1280, max_items=2),
                  "frame_renderer": Param("enum", choices=("egl", "filament"))}
#: ``physics.batch`` and ``physics.run``'s params (``worker/physics.py``) and the files they write.
_PHYSICS_RUN = {"model": Param("input", required=True), "rows": Param("input"), "kernel_cache": Param("input"),
                "steps": Param("int", required=True, minimum=1, maximum=100_000),
                "stride": Param("int", minimum=1, maximum=100_000), "count": Param("int", minimum=1, maximum=65_536),
                "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "keyframe": Param("int", minimum=0, maximum=10_000),
                "qpos_noise": Param("float", minimum=0, maximum=10), "qvel_noise": Param("float", minimum=0, maximum=100),
                "determinism": Param("enum", choices=("ALL", "NONE")), "buffer_margin": Param("float", minimum=1, maximum=16),
                "nconmax": Param("int", minimum=1, maximum=100_000), "njmax": Param("int", minimum=1, maximum=1_000_000),
                "measures": Param("argv"), "body": Param("id"), "fallen_below": Param("float", minimum=-1000, maximum=1000),
                "export_row": Param("int", minimum=0, maximum=65_535),
                "policy": Param("input"), "weights": Param("input"), "act_every": Param("int", minimum=1, maximum=100_000),
                **_PHYSICS_CHECK}
_PHYSICS_OUTPUTS = ("out/rows.npz", "out/measures.json", "out/report.json", "out/")
#: ``physics.control``'s params (``worker/session_mujoco.py``): one held MuJoCo state, reset, set, driven and observed.
_PHYSICS_CONTROL = {"model": Param("input", required=True), "reset": Param("bool"),
                    "keyframe": Param("int", minimum=0, maximum=10_000),
                    "qpos": Param("numbers", minimum=-1e6, maximum=1e6, max_items=4096),
                    "qvel": Param("numbers", minimum=-1e6, maximum=1e6, max_items=4096),
                    "ctrl": Param("numbers", minimum=-1e6, maximum=1e6, max_items=4096),
                    "steps": Param("int", minimum=0, maximum=100_000), "frames": Param("bool"),
                    "cameras": Param("argv"), "frame_size": Param("numbers", minimum=16, maximum=1280, max_items=2),
                    "controller": Param("enum", choices=("ik_pose", "osc_pose", "mocap_weld", "joint_pd",
                                                                  "base_velocity", "predictive")),
                    "samples": Param("int", minimum=2, maximum=256), "horizon": Param("int", minimum=1, maximum=500),
                    "replan": Param("int", minimum=1, maximum=100), "noise": Param("float", minimum=0, maximum=1),
                    "target_quat": Param("numbers", minimum=-1, maximum=1, max_items=4),
                    "base_velocity": Param("numbers", minimum=-100, maximum=100, max_items=3),
                    "joint_target": Param("numbers", minimum=-1000, maximum=1000, max_items=64),
                    "end_effector": Param("id"), "arm": Param("argv"),
                    "target": Param("numbers", minimum=-1000, maximum=1000, max_items=3),
                    "kp": Param("float", minimum=0, maximum=1e6), "kd": Param("float", minimum=0, maximum=1e6),
                    "damping": Param("float", minimum=1e-6, maximum=10), "mocap": Param("id"),
                    "mocap_pose": Param("numbers", minimum=-1000, maximum=1000, max_items=7),
                    "equality_on": Param("argv"), "equality_off": Param("argv")}
_CHEM_BATCH = {"engine": Param("enum", choices=("openmm", "mace")), "system": Param("input"), "state": Param("input"),
               "structure": Param("input"), "kernel_cache": Param("input"),
               "steps": Param("int", required=True, minimum=1, maximum=1_000_000),
               "stride": Param("int", minimum=1, maximum=1_000_000), "count": Param("int", minimum=1, maximum=64),
               "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
               "temperature_k": Param("float", minimum=0, maximum=10_000),
               "timestep_fs": Param("float", minimum=0.01, maximum=10),
               "friction_per_ps": Param("float", minimum=0, maximum=1000),
               "precision": Param("enum", choices=("single", "mixed", "double")), "deterministic": Param("bool"),
               "dtype": Param("enum", choices=("float32", "float64")), "cueq": Param("bool")}
#: ``chem.run``'s and ``chem.measure``'s params (``worker/chem_run.py``) and what ``chem.run`` always writes.
_CHEM_RUN = {"smiles": Param("argv"), "selfies": Param("argv"), "structure": Param("input"), "script": Param("input"),
             "engine": Param("enum", choices=("mmff", "uff", "xtb")), "charge": Param("int", minimum=-10, maximum=10),
             "conformers": Param("int", minimum=1, maximum=50), "optimize": Param("bool"),
             "fmax": Param("float", minimum=0.001, maximum=10), "max_steps": Param("int", minimum=1, maximum=10_000),
             "md_steps": Param("int", minimum=0, maximum=100_000), "stride": Param("int", minimum=1, maximum=100_000),
             "timestep_fs": Param("float", minimum=0.05, maximum=5),
             "temperature_k": Param("float", minimum=0, maximum=5000),
             "friction_per_ps": Param("float", minimum=0, maximum=1000),
             "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)}
_CHEM_MEASURE = {"structure": Param("input"), "trajectory": Param("input"), "topology": Param("input"),
                 "reference": Param("input"), "result": Param("input"), "row": Param("id"),
                 "charge": Param("int", minimum=-10, maximum=10), "spacegroup": Param("int", minimum=1, maximum=230),
                 "min_distance_a": Param("float", minimum=0, maximum=5), "fmax": Param("float", minimum=0.0001, maximum=10),
                 "max_drift_ev_per_atom": Param("float", minimum=0, maximum=10),
                 "max_rmsd_a": Param("float", minimum=0, maximum=100),
                 "max_frame_rmsd_a": Param("float", minimum=0, maximum=100),
                 "temperature_tolerance_k": Param("float", minimum=0, maximum=5000),
                 "energy_rise_ev": Param("float", minimum=0, maximum=100)}
_PARTICLES_BATCH = {"engine": Param("enum", choices=("mpm", "sph")), "kernel_cache": Param("input"),
                    "steps": Param("int", required=True, minimum=1, maximum=20_000),
                    "stride": Param("int", minimum=1, maximum=20_000), "count": Param("int", minimum=1, maximum=256),
                    "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "block": Param("numbers", minimum=1, maximum=100, max_items=3),
                    "spacing": Param("float", minimum=0.0001, maximum=100), "height": Param("float", minimum=0, maximum=1000),
                    "velocity": Param("numbers", minimum=-1000, maximum=1000, max_items=3), "jitter": Param("float", minimum=0, maximum=1),
                    "dt": Param("float", minimum=0.000001, maximum=1), "viscosity": Param("float", minimum=0, maximum=1000),
                    "voxel_size": Param("float", minimum=0.0001, maximum=100),
                    "max_iterations": Param("int", minimum=1, maximum=1000)}
_SIM_OUTPUTS = ("out/rows.npz", "out/measures.json", "out/report.json", "out/")
#: ``hair.batch``'s params (``worker/hair.py``; its ``DEFAULTS`` hold the defaults).
_HAIR_BATCH = {"kernel_cache": Param("input"), "steps": Param("int", required=True, minimum=1, maximum=20_000),
               "stride": Param("int", minimum=1, maximum=20_000), "count": Param("int", minimum=1, maximum=256),
               "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "export_row": Param("int", minimum=0, maximum=255),
               "strands": Param("int", minimum=1, maximum=20_000), "segments": Param("int", minimum=2, maximum=32),
               "length": Param("float", minimum=0.005, maximum=3), "radius": Param("float", minimum=0.01, maximum=2),
               "center": Param("numbers", minimum=-1000, maximum=1000, max_items=3),
               "cap_deg": Param("float", minimum=1, maximum=180), "dt": Param("float", minimum=0.00001, maximum=0.1),
               "iterations": Param("int", minimum=1, maximum=32), "bend_compliance": Param("float", minimum=0, maximum=1),
               "damping": Param("float", minimum=0, maximum=1),
               "gravity": Param("numbers", minimum=-100, maximum=100, max_items=3),
               "wind": Param("numbers", minimum=-100, maximum=100, max_items=3),
               "gust": Param("float", minimum=0, maximum=100),
               "head_sway": Param("numbers", minimum=0, maximum=100, max_items=2),
               "jitter": Param("float", minimum=0, maximum=1), "margin": Param("float", minimum=0, maximum=0.1)}
#: ``crowd.run``'s params (``worker/crowd.py``).
_CROWD_RUN = {"crowd": Param("input", required=True), "steps": Param("int", required=True, minimum=1, maximum=20_000),
              "stride": Param("int", minimum=1, maximum=20_000), "count": Param("int", minimum=1, maximum=64),
              "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "dt": Param("float", minimum=0.001, maximum=1),
              "variant_reach": Param("float", minimum=0, maximum=1000), "export_row": Param("int", minimum=0, maximum=63)}
#: ``vehicle.run``'s params (``worker/vehicle.py``).
_VEHICLE_RUN = {"vehicle": Param("input", required=True), "steps": Param("int", required=True, minimum=1, maximum=200_000),
                "stride": Param("int", minimum=1, maximum=200_000), "count": Param("int", minimum=1, maximum=64),
                "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "dt": Param("float", minimum=0.0001, maximum=0.1),
                "vary": Param("input"), "trajectory": Param("input"), "export_row": Param("int", minimum=0, maximum=63)}
#: ``plan.motion``'s params (``worker/planning.py``).
_PLAN_MOTION = {"problem": Param("input", required=True), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)}
#: ``nav.map``'s params (``worker/navmap.py``).
_NAV_MAP = {"nav": Param("input", required=True), "scans": Param("input"), "trace": Param("input"), "grid": Param("input"),
            "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)}
#: ``crowd.flow``'s params (``worker/crowdflow.py``).
_CROWD_FLOW = {"flow": Param("input", required=True), "rows": Param("input")}
#: ``orbit.run``'s params (``worker/orbit.py``).
_ORBIT_RUN = {"orbit": Param("input", required=True), "dt": Param("float", required=True, minimum=1e-9, maximum=1e12),
              "steps": Param("int", required=True, minimum=1, maximum=1_000_000),
              "stride": Param("int", minimum=1, maximum=1_000_000), "count": Param("int", minimum=1, maximum=64),
              "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "jitter": Param("float", minimum=0, maximum=1),
              "export_row": Param("int", minimum=0, maximum=63),
              "export_scale": Param("float", minimum=1e-15, maximum=1e15)}
#: ``heat.grid``'s params (``worker/heat_grid.py``).
_HEAT_GRID = {"heat": Param("input", required=True), "duration": Param("float", required=True, minimum=1e-6, maximum=1e9),
              "samples": Param("int", minimum=2, maximum=1000), "dt": Param("float", minimum=1e-9, maximum=1e9),
              "steady_K_per_s": Param("float", minimum=0, maximum=1e6), "vary": Param("enum", choices=("power", "k", "h", "T0")), "target": Param("id"),
              "values": Param("numbers", minimum=-1e12, maximum=1e12, max_items=32), "frames": Param("bool"),
              "export_row": Param("int", minimum=0, maximum=31), "slice": Param("int", minimum=0, maximum=100_000)}
#: ``line.flow``'s params (``worker/line_flow.py``).
_LINE_FLOW = {"line": Param("input", required=True), "count": Param("int", minimum=1, maximum=64),
              "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "export_row": Param("int", minimum=0, maximum=63)}
#: ``measure.dynamics``'s params (``worker/dynamics.py``).
_MEASURE_DYNAMICS = {"model": Param("input", required=True), "trace": Param("input", required=True),
                     "row": Param("int", minimum=0, maximum=10_000), "limits": Param("input")}
#: ``track.ground``'s params (``worker/track_ground.py``).
_TRACK_GROUND = {"people": Param("input", required=True), "ground": Param("input", required=True),
                 "point_min": Param("float", minimum=0, maximum=1), "max_gap_s": Param("float", minimum=0, maximum=60),
                 "min_frames": Param("int", minimum=1, maximum=100_000), "smooth": Param("int", minimum=1, maximum=61)}
#: ``video.tag_poses``'s params (``worker/tag_poses.py``).
_TAG_POSES = {"video": Param("input", required=True), "camera": Param("input", required=True),
              "size_m": Param("float", required=True, minimum=1e-3, maximum=10), "fps": Param("float", minimum=1, maximum=60),
              "max_seconds": Param("float", minimum=1, maximum=600), "world_tag": Param("int", minimum=0, maximum=586),
              "pairs": Param("numbers", minimum=0, maximum=586, max_items=32)}
#: ``orbit.transfer``'s params (``worker/orbit_plan.py``).
_ORBIT_TRANSFER = {"orbit": Param("input", required=True), "body": Param("id", required=True), "target": Param("id", required=True),
                   "center": Param("id"), "depart": Param("float", minimum=0, maximum=1e12),
                   "tof": Param("float", minimum=1e-6, maximum=1e12),
                   "tof_values": Param("numbers", minimum=1e-6, maximum=1e12, max_items=64),
                   "rendezvous": Param("bool"), "retrograde": Param("bool")}
#: ``orbit.tle``'s params (``worker/orbit_plan.py``).
_ORBIT_TLE = {"tle": Param("input", required=True), "offset_s": Param("float", minimum=-3e7, maximum=3e7),
              "mass": Param("float", minimum=0, maximum=1e9)}
#: ``fracture.crack``'s params (``worker/crack.py``).
_FRACTURE_CRACK = {"size": Param("numbers", required=True, minimum=1e-4, maximum=100, max_items=2),
                   "dx": Param("float", required=True, minimum=1e-6, maximum=1),
                   "E": Param("float", required=True, minimum=1e3, maximum=1e13),
                   "density": Param("float", required=True, minimum=1, maximum=1e5),
                   "thickness": Param("float", minimum=1e-6, maximum=10), "G_c": Param("float", minimum=1e-3, maximum=1e7),
                   "G_c_values": Param("numbers", minimum=1e-3, maximum=1e7, max_items=32),
                   "G_c_bounds": Param("numbers", minimum=1e-3, maximum=1e7, max_items=2),
                   "target_crack_length_m": Param("float", minimum=1e-9, maximum=100),
                   "target_break_time_s": Param("float", minimum=1e-12, maximum=100),
                   "notches": Param("numbers", minimum=-100, maximum=100, max_items=64),
                   "holes": Param("numbers", minimum=-100, maximum=100, max_items=48), "load": Param("enum", choices=("pull", "shear", "impact")),
                   "speed": Param("float", minimum=-1e4, maximum=1e4), "grip": Param("float", minimum=1e-6, maximum=10),
                   "at": Param("numbers", minimum=-100, maximum=100, max_items=2), "radius": Param("float", minimum=1e-6, maximum=10),
                   "direction": Param("numbers", minimum=-1, maximum=1, max_items=2),
                   "duration": Param("float", required=True, minimum=1e-9, maximum=100),
                   "frames": Param("int", minimum=2, maximum=2000), "horizon": Param("float", minimum=2, maximum=5),
                   "dt_scale": Param("float", minimum=0.05, maximum=0.95), "draw": Param("bool")}
#: ``mesh.explode``'s params (``worker/explode.py``).
_MESH_EXPLODE = {"model": Param("input", required=True), "factor": Param("float", minimum=0, maximum=100),
                 "axis": Param("numbers", minimum=-1, maximum=1, max_items=3), "stagger": Param("float", minimum=0, maximum=0.95),
                 "order": Param("enum", choices=("out", "in")), "order_names": Param("argv"),
                 "frames": Param("int", minimum=2, maximum=2000),
                 "section_point": Param("numbers", minimum=-1e6, maximum=1e6, max_items=3),
                 "section_normal": Param("numbers", minimum=-1, maximum=1, max_items=3),
                 "mates": Param("input"), "mating": Param("enum", choices=("touching",)),
                 "mate_tol": Param("float", minimum=1e-9, maximum=1e3)}
#: ``thermal.register``'s params (``worker/thermal.py``).
_THERMAL_REGISTER = {"thermal": Param("input", required=True), "sim": Param("input", required=True),
                     "cell_m": Param("float", required=True, minimum=1e-9, maximum=100),
                     "marks": Param("numbers", required=True, minimum=-1e6, maximum=1e6, max_items=8),
                     "grid_marks": Param("numbers", required=True, minimum=-1e6, maximum=1e6, max_items=8),
                     "row": Param("int", minimum=0, maximum=10_000), "layer": Param("int", minimum=0, maximum=10_000),
                     "t_offset": Param("float", minimum=-1e6, maximum=1e6), "fps": Param("float", minimum=0.01, maximum=10_000),
                     "levels": Param("numbers", minimum=-1e9, maximum=1e9, max_items=2),
                     "span": Param("numbers", minimum=-273.15, maximum=1e5, max_items=2),
                     "stride": Param("int", minimum=1, maximum=10_000)}
#: ``mjcf.conveyor``'s params (``worker/factory_cell.py``).
_MJCF_CONVEYOR = {"length": Param("float", required=True, minimum=0.1, maximum=100), "width": Param("float", minimum=0.05, maximum=5),
                  "roller_d": Param("float", minimum=0.01, maximum=0.5), "pitch": Param("float", minimum=0.01, maximum=2),
                  "speed": Param("float", minimum=-10, maximum=10), "height": Param("float", minimum=0.05, maximum=5),
                  "pos": Param("numbers", minimum=-1e4, maximum=1e4, max_items=3), "yaw": Param("float", minimum=-360, maximum=360),
                  "name": Param("id")}
#: ``measure.clearance``'s params (``worker/factory_cell.py``).
_MEASURE_CLEARANCE = {"model": Param("input", required=True), "trace": Param("input", required=True),
                      "clearance": Param("input", required=True), "row": Param("int", minimum=0, maximum=10_000)}
#: ``structure.collapse``'s params (``worker/collapse.py``).
_STRUCTURE_COLLAPSE = {"structure": Param("input", required=True), "pieces": Param("argv"), "ground": Param("input"),
                       "failure": Param("input"), "frames": Param("int", minimum=2, maximum=1200),
                       "fps": Param("int", minimum=12, maximum=120), "dust_speed": Param("float", minimum=0.05, maximum=100),
                       "wind": Param("numbers", minimum=-60, maximum=60, max_items=2),
                       "crumbs": Param("int", minimum=0, maximum=4000)}
#: ``mesh.fracture``'s params (``worker/fracture.py``).
_MESH_FRACTURE = {"box": Param("numbers", minimum=1e-6, maximum=1e6, max_items=3), "mesh": Param("input"),
                  "pieces": Param("int", required=True, minimum=2, maximum=300),
                  "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                  "impact": Param("numbers", minimum=-1e6, maximum=1e6, max_items=3),
                  "cluster": Param("float", minimum=0, maximum=1), "gap": Param("float", minimum=0, maximum=0.2),
                  "density": Param("float", minimum=1, maximum=100_000), "impactor_radius": Param("float", minimum=1e-6, maximum=1e6),
                  "impactor_mass": Param("float", minimum=1e-9, maximum=1e12),
                  "impactor_pos": Param("numbers", minimum=-1e6, maximum=1e6, max_items=3),
                  "impactor_vel": Param("numbers", minimum=-1e6, maximum=1e6, max_items=3)}
#: ``physics.fit``'s and ``measure.trajectory``'s params (``worker/physics_fit.py``).
_PHYSICS_FIT = {"model": Param("input", required=True), "target": Param("input", required=True),
                "fit": Param("input", required=True), "target_row": Param("int", minimum=0, maximum=65_535),
                "tolerance_m": Param("float", minimum=0.000001, maximum=100),
                "max_evals": Param("int", minimum=1, maximum=2000), "logs": Param("argv"),
                "controls": Param("input"), "columns": Param("input"),
                "residual": Param("enum", choices=("points", "joints", "torque"))}
#: ``policy.export``'s params (``worker/policy_export.py``) and ``real2sim.mjcf``'s (``worker/real2sim_mjcf.py``).
_POLICY_EXPORT = {"policy": Param("input", required=True), "weights": Param("input"), "observations": Param("input"),
                  "samples": Param("int", minimum=1, maximum=100_000), "seed": Param("int", minimum=0, maximum=2**31 - 1),
                  "tolerance": Param("float", minimum=1e-9, maximum=1.0),
                  "control_hz": Param("float", minimum=0.1, maximum=100_000),
                  "timing_calls": Param("int", minimum=1, maximum=100_000)}
_REAL2SIM_MJCF = {"scene": Param("input", required=True), "parts": Param("argv", required=True),
                  "triangles": Param("int", minimum=100, maximum=500_000), "ground": Param("bool")}
_TRAJECTORY = {"model": Param("input"), "target": Param("input", required=True),
               "candidate": Param("input", required=True), "target_row": Param("int", minimum=0, maximum=65_535),
               "candidate_row": Param("int", minimum=0, maximum=65_535),
               "tolerance_m": Param("float", minimum=0.000001, maximum=100)}
#: ``physics.optimize``'s params (``worker/physics_optimize.py``) and ``measure.convergence``'s (``worker/convergence.py``).
_PHYSICS_OPTIMIZE = {"model": Param("input", required=True), "design": Param("input", required=True),
                     "samples": Param("int", minimum=8, maximum=1024), "sensitivity": Param("bool"),
                     "max_evals": Param("int", minimum=11, maximum=20_000),
                     "tolerance": Param("float", minimum=0.000001, maximum=1)}
_CONVERGENCE = {"errors": Param("input", required=True), "tolerance": Param("float", minimum=0.000001, maximum=2),
                "drift_tolerance": Param("float", minimum=0.000000001, maximum=1)}
#: ``mesh.volume``'s, ``fem.solve``'s and ``flow.lbm``'s params (``worker/fem.py``, ``worker/lbm.py``).
_MESH_VOLUME = {"domain": Param("input"), "surface": Param("input"), "h": Param("float", required=True, minimum=0.000001, maximum=1_000_000),
                "snap": Param("bool"), "tolerance": Param("float", minimum=0.0001, maximum=1)}
_FEM_SOLVE = {"mesh": Param("input", required=True), "problem": Param("input", required=True),
              "tolerance": Param("float", minimum=1e-14, maximum=0.1)}
#: ``structure.frame``'s, ``mesh.from_cad``'s, ``fea.solve``'s and ``fea.view``'s params (``worker/frame.py``,
#: ``worker/cad_mesh.py``, ``worker/fea.py``).
_STRUCTURE_FRAME = {"model": Param("input", required=True), "second_order": Param("bool"),
                    "divide": Param("int", minimum=1, maximum=32), "modes": Param("int", minimum=0, maximum=50)}
_MESH_FROM_CAD = {"part": Param("input", required=True), "size": Param("float", required=True, minimum=1e-6, maximum=1000),
                  "size_min": Param("float", minimum=1e-7, maximum=1000), "around": Param("int", minimum=0, maximum=200),
                  "refine": Param("numbers", minimum=-1e6, maximum=1e6, max_items=100),
                  "order": Param("int", minimum=1, maximum=2), "glue": Param("bool"),
                  "unit": Param("enum", choices=("mm", "as_is")), "tolerance": Param("float", minimum=1e-6, maximum=0.5),
                  "dihedral": Param("float", minimum=0, maximum=60)}
_FEA_SOLVE = {"mesh": Param("input", required=True), "problem": Param("input", required=True)}
_FEA_VIEW = {"result": Param("input", required=True), "coarser": Param("input"),
             "field": Param("enum", choices=("stress", "displacement", "plastic")),
             "mode": Param("int", minimum=1, maximum=50), "exaggerate": Param("float", minimum=0, maximum=1e9),
             "view": Param("enum", choices=("iso", "back", "below", "front", "side", "top")),
             "max": Param("float", minimum=1e-30, maximum=1e15), "tolerance": Param("float", minimum=1e-6, maximum=1),
             "width": Param("int", minimum=640, maximum=4096), "height": Param("int", minimum=400, maximum=4096)}
_FLOW_LBM = {"domain": Param("input"), "size": Param("numbers", required=True, minimum=8, maximum=4000, max_items=3), "steps": Param("int", minimum=1, maximum=400_000),
             "inflow": Param("float", minimum=0.0001, maximum=0.2), "reynolds": Param("float", minimum=0.01, maximum=10_000_000),
             "frames": Param("int", minimum=0, maximum=600), "mean_from": Param("int", minimum=1, maximum=400_000),
             "device": Param("enum", choices=("cpu", "gpu")), "turbulence": Param("enum", choices=("none", "smagorinsky")),
             "smagorinsky": Param("float", minimum=0.05, maximum=0.3), "walls": Param("enum", choices=("staircase", "curved")),
             "schedule": Param("numbers", minimum=0, maximum=400_000, max_items=128),
             "policy": Param("input"), "act_every": Param("int", minimum=1, maximum=10_000),
             "tolerance": Param("float", minimum=0.000001, maximum=1)}
#: What cloth.sim, particles.cpu and waves.solve share (``worker/media_sim.py``): rows by seed or by one varied
#: parameter, or a fit of one parameter to a render.media_target.v1 .json.
_MEDIA_COMMON = {"scene": Param("input"), "steps": Param("int", required=True, minimum=1, maximum=100_000),
                 "stride": Param("int", minimum=1, maximum=100_000), "count": Param("int", minimum=1, maximum=32),
                 "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                 "values": Param("numbers", minimum=-1e9, maximum=1e9, max_items=32), "target": Param("input"),
                 "bounds": Param("numbers", minimum=-1e9, maximum=1e9, max_items=2),
                 "max_evals": Param("int", minimum=3, maximum=60)}
_CLOTH_VARY = ("stretch_compliance", "bend_compliance", "damping", "density", "friction")
_CLOTH_SIM = {**_MEDIA_COMMON, "vary": Param("enum", choices=_CLOTH_VARY + ("seed",)),
              "fit": Param("enum", choices=_CLOTH_VARY),
              "preset": Param("enum", choices=("silk", "cotton", "denim", "leather", "rubber", "rope")),
              "dt": Param("float", minimum=0.0001, maximum=0.1), "substeps": Param("int", minimum=1, maximum=64),
              "iterations": Param("int", minimum=1, maximum=32),
              "stretch_compliance": Param("float", minimum=0, maximum=1),
              "bend_compliance": Param("float", minimum=0, maximum=10), "damping": Param("float", minimum=0, maximum=50),
              "density": Param("float", minimum=0.001, maximum=100), "friction": Param("float", minimum=0, maximum=1),
              "thickness": Param("float", minimum=0.00001, maximum=1), "self_collision": Param("bool"),
              "gravity": Param("numbers", minimum=-100, maximum=100, max_items=3),
              "wind": Param("numbers", minimum=-100, maximum=100, max_items=3),
              "stretch_limit": Param("float", minimum=0.0001, maximum=10),
              "settle_speed": Param("float", minimum=0, maximum=100), "require_settled": Param("bool"),
              "export_row": Param("int", minimum=0, maximum=31), "solver": Param("enum", choices=("jacobi", "gauss_seidel")),
              "trace": Param("input"), "model": Param("input"), "row": Param("int", minimum=0, maximum=4095)}
_PARTICLES_VARY = ("friction", "viscosity", "cohesion", "gravity_y")
_PARTICLES_CPU = {**_MEDIA_COMMON, "vary": Param("enum", choices=_PARTICLES_VARY + ("seed",)),
                  "fit": Param("enum", choices=_PARTICLES_VARY),
                  "material": Param("enum", choices=("water", "honey", "sand", "powder")),
                  "spacing": Param("float", minimum=0.001, maximum=1), "dt": Param("float", minimum=0.00001, maximum=0.05),
                  "iterations": Param("int", minimum=1, maximum=16), "viscosity": Param("float", minimum=0, maximum=1),
                  "friction": Param("float", minimum=0, maximum=2), "cohesion": Param("float", minimum=0, maximum=1),
                  "gravity_y": Param("float", minimum=-100, maximum=100),
                  "density_tolerance": Param("float", minimum=0.0001, maximum=1)}
_FLUID_SPH = {"scene": Param("input", required=True), "seconds": Param("float", required=True, minimum=0.01, maximum=60),
              "fps": Param("float", minimum=5, maximum=240), "radius": Param("float", minimum=0.0001, maximum=0.1),
              "material": Param("enum", choices=("water", "milk", "oil", "syrup", "honey")),
              "density": Param("float", minimum=100, maximum=20_000), "viscosity": Param("float", minimum=0, maximum=1),
              "surface_tension": Param("float", minimum=0, maximum=1), "gravity": Param("numbers", minimum=-100, maximum=100, max_items=3),
              "dt": Param("float", minimum=0.00001, maximum=0.01), "trace": Param("input"), "model": Param("input"),
              "row": Param("int", minimum=0, maximum=4095), "density_tolerance": Param("float", minimum=0.0001, maximum=1)}
_SOFT_MPM = {"scene": Param("input", required=True), "seconds": Param("float", required=True, minimum=0.01, maximum=60),
             "fps": Param("float", minimum=5, maximum=240), "cell": Param("float", minimum=0.0005, maximum=0.2),
             "gravity": Param("numbers", minimum=-100, maximum=100, max_items=3),
             "dt": Param("float", minimum=0.000001, maximum=0.01), "floor_friction": Param("float", minimum=0, maximum=10),
             "piece_friction": Param("float", minimum=0, maximum=10), "trace": Param("input"), "model": Param("input"),
             "row": Param("int", minimum=0, maximum=4095), "volume_tolerance": Param("float", minimum=0.0001, maximum=1),
             "settle_speed": Param("float", minimum=0, maximum=100), "seed": Param("int", minimum=0, maximum=1_000_000)}
_WAVES_SOLVE = {**_MEDIA_COMMON, "vary": Param("enum", choices=("c", "frequency")),
                "fit": Param("enum", choices=("c", "frequency")), "c": Param("float", minimum=0.000001, maximum=1e9),
                "frequency": Param("float", minimum=0.000001, maximum=1e12),
                "cfl": Param("float", minimum=0.01, maximum=0.7071), "frames": Param("int", minimum=0, maximum=300)}
_POINTS_GRID = {"points": Param("input", required=True), "mode": Param("enum", choices=("heightfield", "occupancy")),
                "cell_m": Param("float", minimum=0.0005, maximum=100),
                "bounds": Param("numbers", minimum=-1e6, maximum=1e6, max_items=6),
                "min_points": Param("int", minimum=1, maximum=100_000),
                "percentile": Param("float", minimum=0, maximum=100),
                "reference_z": Param("float", minimum=-1e6, maximum=1e6),
                "tolerance_m": Param("float", minimum=0.000001, maximum=100)}
_ASSEMBLY_MJCF = {"assembly": Param("input", required=True), "drive": Param("id"),
                  "drive_range": Param("numbers", minimum=-1000, maximum=1000, max_items=2),
                  "steps": Param("int", minimum=2, maximum=2000), "tolerance_m": Param("float", minimum=1e-12, maximum=1),
                  "solref": Param("numbers", minimum=0, maximum=10, max_items=2)}
_TERRAIN_TRACK = {"kind": Param("enum", choices=("track", "wheel")),
                  "soil": Param("enum", choices=("dry_sand", "sandy_loam", "clay", "snow")),
                  "mass_kg": Param("float", minimum=0.01, maximum=1e6), "width_m": Param("float", minimum=0.001, maximum=10),
                  "length_m": Param("float", minimum=0.01, maximum=50), "tracks": Param("int", minimum=1, maximum=16),
                  "diameter_m": Param("float", minimum=0.01, maximum=10), "wheels": Param("int", minimum=1, maximum=32),
                  "slope_deg": Param("float", minimum=-60, maximum=60),
                  "slips": Param("numbers", minimum=0.0001, maximum=1, max_items=64),
                  "n": Param("float", minimum=0.1, maximum=3), "kc": Param("float", minimum=-1e4, maximum=1e5),
                  "kphi": Param("float", minimum=0, maximum=1e6), "c_kpa": Param("float", minimum=0, maximum=1000),
                  "phi_deg": Param("float", minimum=0, maximum=60), "k_m": Param("float", minimum=0.0001, maximum=1),
                  "samples": Param("int", minimum=10, maximum=100_000), "clearance_m": Param("float", minimum=0.001, maximum=10),
                  "path": Param("numbers", minimum=-1e4, maximum=1e4, max_items=4),
                  "cell_m": Param("float", minimum=0.001, maximum=10), "gauge_m": Param("float", minimum=0.001, maximum=20),
                  "tolerance": Param("float", minimum=1e-9, maximum=1)}
_FIT_ACTUATOR = {"logs": Param("input", required=True), "holdout": Param("numbers", minimum=0, maximum=255, max_items=64),
                 "max_evals": Param("int", minimum=10, maximum=5000), "substeps": Param("int", minimum=1, maximum=32),
                 "tolerance": Param("float", minimum=1e-9, maximum=100)}
_IK_COUPLED = {"assembly": Param("input", required=True), "hold": Param("argv"),
               "tolerance_m": Param("float", minimum=1e-9, maximum=1), "damping": Param("float", minimum=1e-12, maximum=10),
               "iterations": Param("int", minimum=1, maximum=1000), "loop_weight": Param("float", minimum=0.001, maximum=1e6)}
_TACTILE_PATCH = {"contacts": Param("input", required=True), "rows": Param("int", minimum=1, maximum=64),
                  "cols": Param("int", minimum=1, maximum=64), "pitch_m": Param("float", minimum=0.00001, maximum=0.1),
                  "thickness_m": Param("float", minimum=0.00001, maximum=0.1),
                  "noise_n": Param("float", minimum=0, maximum=1000), "saturation_n": Param("float", minimum=0.0001, maximum=1e6),
                  "latency_s": Param("float", minimum=0, maximum=10), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                  "force_tolerance": Param("float", minimum=0.0001, maximum=1)}


#: The rows that open Chrome. Chrome needs a 2 GiB ``/dev/shm`` (``BROWSER_SHM_MIB``); Docker gives 64 MiB unless run
#: with ``--shm-size=2g``, so a local engine on less lists these rows unavailable (``serve.py``).
BROWSER_OPS = frozenset({"web.capture", "web.capture.gpu", "web.snapshot", "web.pdf", "glsl.render", "lottie.render", "mermaid.render"})
#: The rows that run a program the call brings, as the op's user: ``sandbox.run``'s entry (Python, Node or bash),
#: ``blender.preview`` and ``blender.render``'s ``params.script`` (Blender's Python) and ``manim.render``'s scene
#: (Python), ``sound.patch``'s Pure Data patch, ``cad.build``'s build123d script and ``chem.run``'s chemistry script.
#: That code reads whatever the op's user can, so the worker's input rules for FFmpeg do not apply to them
#: (``render_worker.refuse_lists``). Blender sessions' ``exec`` runs Python too; ``BROWSER_OPS`` run the call's own
#: pages in Chrome. ``docs/self-hosting.md`` lists them all.
RUNS_CALLER_CODE = frozenset({"sandbox.run", "blender.preview", "blender.render", "manim.render", "sound.patch",
                              "cad.build", "chem.run", "env.rollout"})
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
INPUTS_NEVER_TO_FFMPEG = frozenset({"web.pdf", "glsl.render", "lottie.render", "mermaid.render", "graphviz.render", "d2.render",
                                    "typst.compile", "svg.render"})
BROWSER_SHM_MIB = 2048
#: The rows whose FFmpeg graph needs a GPL-only filter, by filter: media.evidence's measurement branch uses
#: ``blackframe`` (``worker/media_measure.measurement_filter``). An image whose own record shows an FFmpeg configured
#: without ``--enable-gpl`` (the open image's ``versions.ffmpeg_config``) lists them unavailable (``serve.py``); the
#: hosted images' distribution FFmpeg is GPL, and a record that names no configuration is taken as able to run them.
GPL_FFMPEG_OPS = {"media.evidence": "blackframe"}
#: The rows that run in the ML set's interpreter (``protocol.ML_TOOLS``), which an image without the set lists
#: unavailable (``toolchain.unavailable``) and their builders refuse (``protocol.ML_SET_ABSENT``).
ML_SET_OPS = ("audio.speak", "audio.direct", "video.lip_sync", "video.portrait_animate", "video.grade_match", "video.relight", "video.interpolate", "video.upscale",
              "face.from_audio", "image.geometry", "image.lift_to_splat", "video.mocap")
#: The rows that run in the same interpreter with weights pulled on demand (``images/weights/``), never baked: listed
#: unavailable with the set, and each answers ``WEIGHTS_NOT_MIRRORED:<set>`` until its set is mirrored.
ML_WEIGHT_OPS = ("video.lip_sync.sharp", "video.face_swap", "video.hand_repair", "audio.voice_clone", "video.portrait_speak",
                 "video.face_restore", "video.matte_refine")


#: Rows that run in one of the GPU image's interpreters, each with the tool key it needs and what an engine whose image
#: lacks it says (``toolchain.unavailable``): ``python.gpusim`` (Warp, MuJoCo Warp, Newton, MJX) and ``python.openmm``
#: (OpenMM; ``chem.batch``'s MACE engine needs ``python.mace`` as well, which its builder refuses by name without), and
#: ``brush`` (Brush's binary; ``splat.train`` runs it from the ML interpreter, which its builder also needs).
GPU_SET_OPS = {
    "physics.batch": ("python.gpusim", "physics.batch runs MuJoCo Warp in the GPU image's simulation interpreter, which "
                                       "this engine's image does not carry; physics.run steps the same rows on CPU"),
    "particles.batch": ("python.gpusim", "particles.batch runs Newton and Warp in the GPU image's simulation "
                                         "interpreter, which this engine's image does not carry"),
    "hair.batch": ("python.gpusim", "hair.batch runs Warp in the GPU image's simulation interpreter, which this "
                                    "engine's image does not carry"),
    "chem.batch": ("python.openmm", "chem.batch runs OpenMM (or MACE) in the GPU image's own interpreters, which this "
                                    "engine's image does not carry"),
    "splat.train": ("brush", "splat.train runs Brush on the GPU image's Vulkan driver, and this engine's image carries "
                             "no Brush")}


def lacks_gpl_ffmpeg(report: Mapping[str, Any]) -> bool:
    """Whether an image's record (its IMAGE.json report) shows an FFmpeg built without ``--enable-gpl``."""
    versions = report.get("versions") if isinstance(report, Mapping) else None
    config = versions.get("ffmpeg_config") if isinstance(versions, Mapping) else None
    return isinstance(config, str) and "--enable-gpl" not in config.split()

#: Seats (``OpSpec.seats``). One seat, the default, for every row that needs isolation or the whole machine (one call at
#: a time on its machine, the machine emptied after it, ``reuses``): a row
#: that installs an input or changes one tree, anything that runs code it is sent (``sandbox.run``,
#: ``manim.render``, Blender with a script), opens a browser on a page it is sent (``web.*``, ``glsl``, ``lottie``,
#: ``mermaid``), or whose memory and disk a call's own params decide (``user_sized``: ``ffmpeg.run``, Blender),
#: since a sibling's memory kill could take another item with it. Shared rows run fixed tools on bounded inputs:
SEATS_FFMPEG = 4      # FFmpeg's structured ops: one encode or read uses a few GiB at most and x264 runs well 4 to 16 cores
SEATS_LIGHT = 4       # libvips, resvg, librsvg, vtracer, Graphviz and Typst: single-threaded or nearly, small memory
SEATS_SINGLE = 8      # one core and under 1 GiB each: 8 on a 3XL ran as fast as one (23 Dec 2026, a 36-frame collapse: 0.8 GiB together)
SEATS_HEAVY = 2       # whole-core tools with GiB-sized memory (whisper.cpp, the CPU models, the evidence decode): 2 fit

#: Where ``cad.build`` and ``model.preview`` look from (``worker/cad_build.py``'s ``VIEWS``), and the model files
#: ``model.preview`` reads (F3D's readers: OCCT for STEP and IGES, its own for meshes and scenes).
CAD_VIEWS = ("iso", "front", "side", "top")
MODEL_SUFFIXES = (".step", ".stp", ".iges", ".igs", ".stl", ".obj", ".ply", ".glb", ".gltf", ".3mf", ".fbx", ".dae",
                  ".off", ".vtp")
#: The meshes ``mesh.collision`` reads (``worker/ops_tools.COLLISION_MESH_SUFFIXES``, repeated; a contract test holds
#: the two equal): self-contained files only.
COLLISION_MESH_SUFFIXES = (".obj", ".stl", ".ply", ".glb", ".off")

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


#: The state a session of each kind that writes a world (``protocol.SESSION_FAMILIES``) leaves there, which its ops'
#: state must be: a ``scene`` session saves its scene, built from the scripts and files that make it; a ``world``
#: session commits its outputs as the world's next version, source. A ``model`` session commits nothing, so its ops
#: may be of any state. ``build_table`` holds every family's ops to it.
SESSION_KEEPS = {"scene": DERIVED, "world": SOURCE}


#: The operation that judges each producing operation's output: what to run on the result before keeping
#: it. Listed in the row (``judge_with``) and its guidance, so a skill's Judge step is read from the table. An
#: operation with no entry has no single judge (its output is read by eye, or by a measure the task chooses).
JUDGE_WITH = {
    "blender.preview": "measure.visual", "blender.render": "measure.visual", "manim.render": "measure.visual",
    "glsl.render": "measure.visual", "lottie.render": "measure.visual", "puppet.render": "measure.visual",
    "web.capture": "measure.layout", "web.capture.gpu": "measure.layout", "web.snapshot": "measure.layout",
    "media.concat": "measure.cuts", "video.transition": "measure.cuts",
    "media.transcode": "media.verify", "media.join": "media.verify", "mix.build": "media.verify",
    "music.render": "sound.measure", "sound.design": "sound.measure", "sound.patch": "sound.measure",
    "sound.spatial": "sound.measure",
    "motion.retarget": "measure.motion", "video.mocap": "measure.motion",
    "physics.run": "physics.measure", "physics.batch": "physics.measure", "physics.fit": "measure.trajectory",
}

#: Operations outside ``measure.*`` whose row-check report (``{op, checks: [{id, ok}], failed, verdict}``) is the
#: reading, so a rubric row may name the op itself: ``sprite.flipbook`` judges the sheet it packs, and
#: ``image.palette_lock`` is the pixel-art judge (every frame on the palette, every frame keeping its outline).
#: ``matte.render`` writes its own studio report (X01 horizon to X09), so a matte painting is judged by the checks the
#: painting must agree with, not by a picture it has no reference for.
SELF_JUDGED = frozenset({"sprite.flipbook", "image.palette_lock", "matte.render"})


#: The outputs a producing op files under a fixed name, by the short name a later step of a chain calls them (a
#: recipe step's input is a source file or ``<step id>.<name>``). A value ending in ``/`` is a folder of files. Listed
#: in the row (``named_outputs``); a row absent here names none, and its outputs are addressed by path.
NAMED_OUTPUTS: dict[str, dict[str, str]] = {
    "web.capture": {"video": "out/capture.mp4"},
    "ffmpeg.run": {"files": "out/"},
    "media.concat": {"video": "out/output.mp4"},     # out/output.webm on an image without H.264 (ops_media.py)
    "mix.build": {"mix": "out/mix.wav", "report": "out/mix.json", "metrics": "out/metrics.json", "stems": "out/stems/"},
    "music.render": {"audio": "out/render.wav", "midi": "out/score.mid", "report": "out/report.json",
                     "stems": "out/stems/"},
    "sound.design": {"sounds": "out/design/", "metrics": "out/metrics.json"},
}


def named_output(op: str, name: str) -> str:
    """The path (or folder, ending ``/``) op ``op`` files its output ``name`` at; KeyError names what it does file."""
    names = NAMED_OUTPUTS.get(op, {})
    if name not in names:
        raise KeyError(f"{op} names no output {name}: it names {', '.join(sorted(names)) or 'none'}")
    return names[name]


def judge_guidance(name: str) -> str:
    judge = JUDGE_WITH.get(name)
    return f" Judge the result with {judge}." if judge else ""


#: Each offered op's boundary, ``docs/index/choices.jsonl`` (one row an op: best_for, not_for, instead, costs, limits,
#: model, evidence, empty). The listing carries one short line of it (``choice_line``); the op's docs card the rest.
CHOICES = Path(__file__).resolve().parent / "docs" / "index" / "choices.jsonl"


def load_choices(path: Path = CHOICES) -> dict[str, dict[str, Any]]:
    if not path.is_file():
        return {}
    return {row["op"]: row for row in map(json.loads, path.read_text().splitlines()) if row}


CHOICE_ROWS = load_choices()


def published_of(model: str | None) -> str | None:
    """The first publication date of the model behind an op, as the model data records it; None prints nothing."""
    return None


def choice_line(name: str, rows: Mapping[str, Mapping[str, Any]] | None = None) -> str:
    """The op's boundary as the last sentence of its guidance: "Best for X. Not for Y: use Z." and, where a model
    stands behind the op and its date is known, "Model M, published D." Empty for an op with no row."""
    row = (CHOICE_ROWS if rows is None else rows).get(name)
    if not row or not row.get("best_for"):
        return ""
    line = f" Best for {row['best_for']}."
    if row.get("not_for"):
        line += f" Not for {row['not_for']}" + (f": use {row['instead']}." if row.get("instead") else ".")
    date = published_of(row.get("model_key"))
    if date:
        line += f" Model {row['model']}, published {date}."
    return line


def build_table(packs: Sequence[Pack]) -> dict[str, OpSpec]:
    """The op table of ``packs``, keyed by op name, in the order the packs and their rows are given. Two rows with one
    name are refused, because a dict would silently keep the later row and a request would run an op its sender never saw.
    A session family's op whose state its session kind cannot leave in a world (``SESSION_KEEPS``) is refused too."""
    table: dict[str, OpSpec] = {}
    for pack in packs:
        for spec in pack.rows:
            if spec.name in table:
                raise ValueError(f"op {spec.name} is in pack {pack.name} and in an earlier pack or row")
            table[spec.name] = spec
    stray = sorted(name for pair in JUDGE_WITH.items() for name in pair if name not in table and "blender.preview" in table)
    if stray:
        raise ValueError(f"JUDGE_WITH names {stray[0]}, which is not an op")
    for name, outputs in NAMED_OUTPUTS.items():
        spec = table.get(name)
        if spec is None:
            if "blender.preview" in table:
                raise ValueError(f"NAMED_OUTPUTS names {name}, which is not an op")
            continue
        for label, path in outputs.items():
            if not path.startswith("out/") or (spec.output_rule == "declared" and not any(
                    path == d or (d.endswith("/") and path.startswith(d)) for d in spec.declared_outputs)):
                raise ValueError(f"NAMED_OUTPUTS {name}.{label} is {path}, which the row does not declare")
    for family, row in _SESSION_FAMILY_TABLE.items():
        for op in row["ops"].values():
            spec = table.get(op)
            keeps = SESSION_KEEPS.get(row["kind"])
            if spec is not None and keeps is not None and spec.state != keeps:
                raise ValueError(f"{op}: a {row['kind']} session ({family}) leaves {keeps} in a world, not {spec.state}")
    return table


#: The core pack: the general tools any tenant may be offered, and the engine's internal and kept rows.
#: ``sound.measure``'s keys, as ``worker/sound_music.py`` writes them (the contract test checks the copy).
_MUSIC_KEYS = tuple(f"{p} {m}" for m in ("major", "minor")
                    for p in ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"))

CORE = Pack("core", (
    # -- code to video and code to image ----------------------------------------------------------------------
    cpu_row("web.capture", model_output=NO_MODEL, state=DERIVED, wall=1800, default_wall=300, max_files=room(1), command=_ops_tools("web_capture_command"), version=3,
            encodes=True, timeline=True,
            params={"fps": Param("int", minimum=1, maximum=60), "seconds": Param("float", minimum=0.04, maximum=3600)},
            join="web.capture.join",
            est=measured(1.2, "output_second", "bench 11-12: a 20 s 1080x1920 page (a background video and four GSAP "
                         "scenes) on one 3XL at 8 capture workers, 1.08 to 1.18 s an output second (medians of 4 to 5 "
                         "runs); 5.25 s on XL (live A3)"),
            guidance=("Renders a HyperFrames page (index.html with its compositions; Three.js, Babylon.js, p5.js, D3 or any "
                      "canvas or WebGL drawn from the hf-seek time) to out/capture.mp4 in Chrome on CPU (SwiftShader), "
                      "with half the machine's 16 vCPUs as capture workers. "
                      "The page reads its libraries from vendor/ (gsap, three, babylon, p5, p5.brush, d3, lottie, opentype, rough, "
                      "JsBarcode, tactile, svg2roughjs, turf, model-viewer, vizzu, maplibre, kaplay), never a CDN: the worker has "
                      "no internet. vendor/d3.min.js (D3 7.9.2) includes d3-delaunay: d3.Delaunay.from(points).voronoi([0, 0, "
                      "width, height]) gives one closed cell per point, clipped to the frame, for stained-glass lead lines, mosaic "
                      "tiles and op-art cells; seed the points (no Math.random) so a seek redraws the same cells. "
                      "vendor/p5.brush.js (p5.brush 3.0.0 by Alejandro Campos Uribe, MIT) adds natural media to a p5 WEBGL sketch: "
                      "pencils (2B, HB, 2H, cpencil), pen, rotring, marker, charcoal and spray strokes, hatches, and watercolour "
                      "fills that bleed (brush.fill, brush.fillBleed, brush.fillTexture). Call brush.instance(p) in instance mode, "
                      "start the sketch in WEBGL mode, and seed with randomSeed and noiseSeed (they seed the brushes too) inside "
                      "draw, so a seek renders the same marks. Best for pencil, crayon, charcoal, spray and watercolour looks "
                      "drawn from code. Not for painting over a photograph or a rendered frame: use image.paint or "
                      "image.watercolour. vendor/meshline/THREE.MeshLine.js (three.meshline 2.0.0 by Jaume Sanchez, MIT) draws "
                      "lines WebGL cannot: any width, dashes and tapers, for wireframes, light trails and drawn-on paths. It is an "
                      "ES module: map {\"imports\": {\"three\": \"./vendor/spark/three.module.min.js\"}} and import {MeshLine, "
                      "MeshLineMaterial} from ./vendor/meshline/THREE.MeshLine.js; give the material resolution (the drawing "
                      "buffer size in pixels) and sizeAttenuation 0 so lineWidth is in pixels, or 1 for scene units; dashArray, "
                      "dashRatio and dashOffset (moved by t) draw a trail on. Best for wide or dashed strokes and light trails in "
                      "a three scene. Not for flat 2D vector art: draw SVG and render it with svg.render. vendor/tactile.js "
                      "(Tactile-JS 1.0.0 by Craig S. Kaplan, BSD-3-Clause) is an ES module of the 81 isohedral tiling types: "
                      "import { IsohedralTiling, tilingTypes } from './vendor/tactile.js' in a type=module script, shape the tile "
                      "with setParameters and its edge shapes, and repeat the tile with fillRegionBounds over the frame; the tiles "
                      "are exact, so they cover the plane with no gap or overlap. Best for exact periodic tilings in art-deco, "
                      "Bauhaus, op-art and mosaic looks. Not for aperiodic or Voronoi patterns: draw those in glsl.render with "
                      "cellular noise. vendor/svg2roughjs.umd.min.js (svg2roughjs 3.2.3, MIT, Rough.js inside; the global "
                      "svg2roughjs) redraws a clean SVG as hand-drawn strokes: new svg2roughjs.Svg2Roughjs(target, "
                      "svg2roughjs.OutputType.SVG), set its svg to the source SVG element, its seed to a fixed number and its "
                      "roughConfig ({roughness, bowing, fillStyle}), then await sketch(); the fixed seed gives the same wobble on "
                      "every seek. Best for doodle and hand-drawn diagrams from clean vector art. Not for strokes drawn over a "
                      "still or a photograph: use svg.strokes. vendor/turf.min.js (Turf 7.4.0, MIT; the global turf) measures and "
                      "walks geographic lines: turf.length, turf.along at equal distances for a marker or camera path, "
                      "turf.bearing for the heading, turf.bezierSpline to smooth a route. Best for route lengths, resampled "
                      "journey paths and 2D camera paths over a map. Not for a flight over terrain heights: build that in "
                      "blender.render with procgen.terrain. vendor/model-viewer.min.js (model-viewer 4.4.0 by Google, Apache-2.0, "
                      "Three.js inside) is a <model-viewer> element for one GLB: load it as a type=module script, set src to the "
                      "GLB input, interaction-prompt=\"none\" and no auto-rotate, set camera-orbit from the seek time (for example "
                      "`${360*t/duration}deg 75deg auto`) and wait for its load event before the first frame, so every seek shows "
                      "the same angle. Best for a museum-style turntable of one model. Not for a lit, ray-traced turntable or a "
                      "scene of many objects: use blender.render. vendor/vizzu/vizzu.min.js (Vizzu 0.18.0, Apache-2.0) is an ES "
                      "module that loads cvizzu.wasm beside it and morphs one chart between chart types, orderings and filters "
                      "(bars to a pie, a stacked area splitting into lines): import it as a module, await chart.initializing, play "
                      "the chain of chart.animate steps once, pause its animation control and, on each seek, call "
                      "control.seek(percent) and chart.feature.rendering.update(), so a frame is a pure function of time. Best for "
                      "data stories that move between chart types. Not for one static figure: draw it with D3 or SVG and check it "
                      "with measure.chart_truth. vendor/maplibre/ (MapLibre GL JS 6.18.0 and the pmtiles reader 4.5.0, both "
                      "BSD-3-Clause) draws vector or raster basemaps, terrain and GeoJSON routes in WebGL from a .pmtiles archive "
                      "sent as an input (fetch it to a Blob and read it with pmtiles.FileSource; no tile server is reached): set "
                      "preserveDrawingBuffer true in the map's WebGL context attributes, register the timeline only after the "
                      "map's first idle event, and on each seek jumpTo the camera and call map.redraw(), keeping the camera inside "
                      "tiles already loaded. Best for route and journey maps and map stories from offline tiles. Not for a 3D "
                      "terrain fly-through with real elevation: use procgen.terrain and blender.render. vendor/kaplay.js (KAPLAY "
                      "3001.0.19, MIT; a classic script defining window.kaplay) is a small game library (sprites, physics bodies, "
                      "collisions, keyboard input); a KAPLAY game is played and checked by interactive.play with the page drive. "
                      "The page's own data-duration sets the length. Leave params.seconds out and the whole page is captured on "
                      "one machine: a 60 s 1080x1920 30 fps page of moving shapes took 31 s on its worker and 60 s end to end "
                      "(measured 11-13). Name params.seconds only when one machine would take many minutes (a page of several "
                      "minutes, or heavy WebGL): a page over 900 frames (30 s at 30 fps) at 24, 25, 30 or 60 fps is then split "
                      "into parts of about 300 frames, each captured on its own machine by HyperFrames' distributed renderer, and "
                      "joined into the one out/capture.mp4 (same fps and codec, a keyframe where each part begins); the call's "
                      "items list the parts. Each part boots Chrome and files its own outputs, so the same 60 s page split into 6 "
                      "parts took 3 min 30 s end to end and 3.4 times the USD (measured 11-13). The op takes no start time: to "
                      "compare versions of a page, capture each whole as separate calls started together in one message, each on "
                      "its own machine at once, never "
                      "one after another.")),
    cpu_row("web.capture.gpu", model_output=NO_MODEL, state=DERIVED, image_label=("webgl", "v1"), machines=("l4",), vram_gib=4, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("web_capture_gpu_command"), encodes=True, timeline=True,
            params={"fps": Param("int", minimum=1, maximum=60)},
            est=estimate(1.2, "output_second", "design estimate: web.capture's measured 1.2 s an output second for a "
                         "light page on 16 vCPU; on the L4 the page's WebGL draws in milliseconds (probe 14 Dec: a "
                         "64-step raymarched 1080p fragment shader at 3.2 ms a frame, 1,120 ms in SwiftShader), so a "
                         "heavy WebGL page costs about what a light one does"),
            guidance=("Renders a HyperFrames page (index.html with its compositions) to out/capture.mp4 in Chrome on an "
                      "NVIDIA L4: the browser draws WebGL, Three.js and Babylon.js with the L4 (HyperFrames' "
                      "hardware mode, ANGLE over the driver's EGL). Before the first frame the worker asks Chrome "
                      "which WebGL renderer it got and fails the call by name if it is software, so a capture never "
                      "runs at CPU speed unnoticed; the report names the renderer (webgl_renderer). The page is "
                      "captured whole on one machine; it reads its libraries from vendor/ like web.capture, never a "
                      "CDN. The GPU draws other bytes than SwiftShader, so compare takes made the same way. Best for "
                      "heavy WebGL: a raymarched shader, a scene of many lit meshes, post-processing passes, an "
                      "interactive piece played back. Not for a page of DOM, CSS and light 2D drawing: use web.capture, "
                      "which costs less on a CPU machine.")),
    cpu_row("web.capture.join", model_output=NO_MODEL, state=DERIVED, wall=600, max_files=room(1), command=_ops_tools("web_capture_join_command"),
            offered=False,
            est=estimate(10, "call", "design estimate: HyperFrames' plan of the page (2.9 to 5.2 s, bench 11-12) and its "
                         "assemble of the parts (0.4 to 0.5 s)"),
            guidance=("Internal: joins a split web.capture's parts (parts/000.mp4 on) into out/capture.mp4 with the page's "
                      "audio, from the same page planned again; only the engine runs it, after the parts.")),
    cpu_row("web.snapshot", model_output=NO_MODEL, state=DERIVED, wall=600, default_wall=120, max_files=2, command=_ops_tools("web_snapshot_command"), timeline=True,
            params={"at": Param("float", minimum=0, maximum=3600)},
            est=estimate(8, "call", "design estimate: scene.frame's measured 6.3 s for one HyperFrames snapshot"),
            guidance=("One still PNG (out/frame.png) of a HyperFrames page at params.at seconds (default 0): code to image "
                      "with the same page and vendor/ libraries as web.capture. Fast; use it to iterate before a capture. "
                      "A page that calls window.__renderLayout?.(doc) each time it draws, doc a render.layout.v1 of its own "
                      "text, also gets out/layout.json for that moment, which measure.layout checks for margins, overflow "
                      "and overlap. An image baked before 21 Dec 2026 writes the picture alone. "
                      "vendor/infographic.min.js (AntV Infographic 0.2.20, Ant Group, MIT) draws ready infographic layouts "
                      "as SVG from a short text, about 200 templates in six families (list, sequence, compare, hierarchy, "
                      "relation, chart): load it with a script tag in a page that declares <meta charset=\"utf-8\"> (the build "
                      "holds non-ASCII characters and fails to parse as Latin-1), then new AntVInfographic.Infographic({container: "
                      "'#c', width, height}).render(text), where text is 'infographic <template>' (list-row-simple-"
                      "horizontal-arrow, sequence-timeline-simple, compare-binary-horizontal-simple-vs, hierarchy-mindmap-"
                      "branch-gradient-capsule-item and the rest) followed by a data block of indented '- label' and 'desc' "
                      "lines; editable stays false. Snapshot after it has drawn (at 1 or later). Best for step, list, "
                      "comparison and hierarchy infographics laid out from data. Not for a chart whose bars are checked "
                      "against their numbers: draw it with D3 and read it back with measure.chart_truth. "
                      "The image installs QIJI (齊伋體, Lingdong Huang, OFL-1.1), a face cut from Ming dynasty woodblock "
                      "printed books, 5,953 characters, traditional and common simplified forms: font-family: 'QIJI', "
                      "'Noto Serif CJK SC', serif, so a character it lacks falls back; check the caption's characters "
                      "before a final. Best for woodblock, classical Chinese and ink-print titles and captions. Not for "
                      "long body text or small sizes: its worn strokes blur under about 24 px. "
                      "For several moments or looks, send one call with items, one {at} each, never a call per frame: six "
                      "frames of a 60 s page as one 6-item call took 2 min 15 s end to end, against 9 min 33 s as six "
                      "separate calls (measured 11-13).")),
    cpu_row("web.pdf", model_output=NO_MODEL, state=DERIVED, wall=600, max_files=1, command=_ops_tools("web_pdf_command"), declared=("out/page.pdf",),
            params={"page": Param("input", required=True)},
            est=estimate(4, "call", "design estimate: web.snapshot's measured page load plus Chrome's print"),
            guidance=("Prints an HTML page (with its CSS, images and vendor/ libraries as inputs) to out/page.pdf with "
                      "the image's Chrome, with the report print settings: no header or footer, 15 s of virtual time for scripts "
                      "and fonts to settle; page size and margins come from the page's own @page CSS. No internet. Noto "
                      "CJK is installed, so Simplified Chinese, Japanese and Korean text prints without an embedded font.")),
    cpu_row("glsl.render", model_output=NO_MODEL, state=DERIVED, wall=1800, max_files=1, command=_ops_tools("glsl_command"), encodes=True, timeline=True,
            params={"shader": Param("input", required=True), "seconds": Param("float", minimum=0.04, maximum=120),
                    "width": Param("int", minimum=16, maximum=3840), "height": Param("int", minimum=16, maximum=3840),
                    "fps": Param("int", minimum=1, maximum=60), "still": Param("bool"), "isf_inputs": Param("argv"),
                    **{f"channel{n}": Param("input") for n in range(4)},
                    **{f"buffer_{x}": Param("input") for x in "abcd"}, "noise": Param("argv")},
            est=estimate(1.2, "output_second", "design estimate: web.capture's measured 3XL rate for a WebGL page"),
            guidance=("A GLSL ES 3.0 fragment shader rendered by headless WebGL (SwiftShader, CPU): Shadertoy style "
                      "(mainImage with iTime, iResolution, iFrame) or plain (main with u_time, u_resolution). Writes "
                      "out/shader.mp4, or out/frame.png at t=0 with still. Defaults 1080x1920, 4 s, 30 fps. channel0 "
                      "to channel3 are PNG pictures (8-bit, at most 2048 a side: a logo, a plate, a noise tile) read "
                      "as sampler2D iChannel0 to iChannel3, top row at the top, repeating. "
                      "An ISF generator (Interactive Shader Format: a /*{...}*/ JSON header, then GLSL naming TIME, RENDERSIZE, isf_F"
                      "ragNormCoord and gl_FragColor) is read as one: its inputs take their DEFAULT, a fixed isf_inputs entry name=va"
                      "lue (a color or point2D as comma-separated numbers), or a swing name=a..b that goes from a at the start to b a"
                      "t half the clip and back on a cosine, so the last frame meets the first and the clip loops with no jump (a sha"
                      "der that reads TIME itself loops only if its own maths does). Image, audio and multi-pass ISF shaders are refu"
                      "sed by name. Ready MIT generators credited to VIDVOX are in https://github.com/Vidvox/ISF-Files (ISF/: Stripes"
                      ", Spiral, Star, Lines, Checkerboard, Grid Warp, Sine Warp Gradient, Worley Cells); send the .fs file as the sh"
                      "ader input and keep its CREDIT line; other files there are ports whose own licence you must read first. Best f"
                      "or a VJ loop set from ready ISF generators. Not for an ISF effect over footage: grade it with video.grade or"
                      " image.film_look. "
                      "buffer_a to buffer_d are "
                      "more fragment shaders, run in that order before the image each frame, each into its own "
                      "half-float target read as iBufferA to iBufferD by every pass: a pass sees itself and later "
                      "buffers as they were last frame and earlier ones as written this frame (Shadertoy's order), "
                      "so state carries between frames (a fluid, reaction-diffusion, trails, a feedback blur). A "
                      "buffer keeps its alpha. Buffers start clear; a frame reached by a seek replays every frame "
                      "from 0, so a split or still render matches a straight run and costs the frames before it. "
                      "noise names textureless noise libraries from webgl-noise (Ashima Arts and Stefan Gustavson, "
                      "MIT) put in front of the shader and of every buffer pass, so a shader calls them without "
                      "pasting them: simplex2d, simplex3d, simplex4d (float snoise(vecN)), simplex3d_grad (float "
                      "snoise(vec3, out vec3 gradient)), classic2d, classic3d, classic4d (float cnoise(vecN) and the "
                      "tiling float pnoise(vecN, vecN period)), cellular2d, cellular3d (vec2 cellular(vecN): F1 and "
                      "F2 distances), cellular2x2, cellular2x2x2 (faster, rougher F1), and psrdnoise2d (Gustavson and "
                      "McEwan's tiling 2-D simplex with rotating gradients and derivatives: vec3 psrdnoise(vec2 pos, "
                      "vec2 period, float rotation), whose rotation animates a flow that loops when it turns a whole "
                      "number of times over the clip; also psdnoise, psrnoise, psnoise, srdnoise, sdnoise, srnoise "
                      "and snoise(vec2)). simplex2d and psrdnoise2d both define snoise(vec2): one of them is taken, "
                      "and the pair is refused before any machine. Their helpers are renamed, so a shader may keep "
                      "its own mod289 or permute; a shader that defines snoise, cnoise or cellular itself must not "
                      "name the library that defines it too. Best for grain, clouds, marble, fire, water, cells "
                      "and flow fields drawn in the shader. Not for a fixed texture you already have: pass it as "
                      "channel0.")),
    cpu_row("lottie.render", model_output=NO_MODEL, state=DERIVED, wall=1800, max_files=1, command=_ops_tools("lottie_command"), encodes=True, timeline=True,
            params={"animation": Param("input", required=True), "width": Param("int", minimum=16, maximum=3840),
                    "height": Param("int", minimum=16, maximum=3840), "fps": Param("int", minimum=1, maximum=60),
                    "still_frame": Param("int", minimum=0, maximum=100_000)},
            est=estimate(1.2, "output_second", "design estimate: web.capture's measured 3XL rate"),
            guidance=("A Lottie JSON (After Effects Bodymovin export) played by lottie-web in Chrome to out/lottie.mp4 at "
                      "the file's own size, frame rate and length unless set; still_frame writes out/frame.png instead. "
                      "Images the animation embeds must be inlined as data URIs.")),
    cpu_row("manim.render", model_output=NO_MODEL, state=DERIVED, wall=1800, max_files=8, command=_ops_tools("manim_command"), encodes=True,
            params={"script": Param("input", required=True), "scene": Param("id", required=True),
                    "quality": Param("enum", choices=("l", "m", "h", "p", "k")),
                    "format": Param("enum", choices=("mp4", "mov", "webm", "gif", "png")),
                    "fps": Param("int", minimum=1, maximum=120), "transparent": Param("bool"), "trace": Param("bool")},
            est=estimate(7, "output_second", "design estimate for quality h (1080p60) on 16 vCPU"),
            guidance=("Manim Community: renders one Scene class of a Python script to out/<scene>.<format>. Quality l 480p15, "
                      "m 720p30, h 1080p60 (default), p 1440p60, k 2160p60. LaTeX (Tex, MathTex) is installed. png is for a "
                      "still scene; render animations as video and sample them with video.frames. trace: true also "
                      "writes out/trace.json, the object log (render.trace.v1) of every frame Manim draws: each text "
                      "(Text, MarkupText, Tex, MathTex) and each other mobject (groups opened) with its box in pixels, "
                      "class, colour, opacity and text; it takes one output slot. measure.trace scores it against a "
                      "golden script's log, and measure.layout reads it for text cut off, overlap and contrast.")),
    cpu_row("mermaid.render", model_output=NO_MODEL, state=DERIVED, wall=300, max_files=1, command=_ops_tools("mermaid_command"),
            params={"diagram": Param("input", required=True), "format": Param("enum", choices=("svg", "png", "pdf")),
                    "theme": Param("enum", choices=("default", "dark", "forest", "neutral")),
                    "background": Param("enum", choices=("white", "transparent")),
                    "width": Param("int", minimum=100, maximum=8192), "scale": Param("int", minimum=1, maximum=4)},
            est=estimate(6, "call"),
            guidance="A Mermaid diagram (.mmd text) to out/diagram.<svg|png|pdf> with mermaid-cli in Chrome."),
    cpu_row("graphviz.render", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("graphviz_command"),
            params={"graph": Param("input", required=True),
                    "layout": Param("enum", choices=("dot", "neato", "fdp", "sfdp", "circo", "twopi", "osage", "patchwork")),
                    "format": Param("enum", choices=("svg", "png", "pdf")), "dpi": Param("int", minimum=36, maximum=600)},
            est=estimate(2, "call"),
            guidance="A Graphviz DOT graph to out/graph.<svg|png|pdf>; layout dot (default) for hierarchies, neato or fdp for networks."),
    cpu_row("d2.render", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("d2_command"),
            params={"diagram": Param("input", required=True), "layout": Param("enum", choices=("dagre", "elk")),
                    "theme": Param("int", minimum=0, maximum=400), "sketch": Param("bool"),
                    "pad": Param("int", minimum=0, maximum=1000)},
            est=estimate(2, "call"),
            guidance=("A D2 diagram (.d2 text: shapes, connections with labels, containers, classes, sql_table and "
                      "class shapes, sequence diagrams, grids) to out/diagram.svg with D2 0.11.0 (Terrastruct, MPL-2.0, run "
                      "as its own program). layout dagre (default) for flows and hierarchies; elk for dense graphs with "
                      "many crossings and containers, routing edges at right angles. theme is a D2 theme id (0 the "
                      "default, 1 to 8 light palettes, 200 dark, 300 terminal); sketch draws it hand-made; pad is the "
                      "margin in pixels (default 100). SVG only: render a PNG with svg.render. Icons and images must be "
                      "inputs, not links: the worker has no internet. The TALA layout is not carried (not open). Best for a "
                      "system or architecture diagram with nested containers and labelled edges, laid out by itself. Not "
                      "for a flowchart already written as Mermaid or a graph as DOT: use mermaid.render or "
                      "graphviz.render.")),
    cpu_row("tokens.build", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=7,
            command=_ops_tools("tokens_build_command"),
            params={"tokens": Param("input", required=True), "platforms": Param("argv")},
            est=estimate(4, "call"),
            guidance=("One design-token file (.json: W3C design tokens with $value and $type, or Style Dictionary's "
                      "own value; references such as {color.brand.primary} are resolved) to one file a platform with "
                      "Style Dictionary 5.8.0 (Apache-2.0): platforms from css (out/css/variables.css), scss "
                      "(out/scss/_variables.scss), js (out/js/tokens.js), ios-swift (out/ios/Tokens.swift, class "
                      "Tokens), android (out/android/tokens.xml) and compose (out/compose/Tokens.kt); default css, js, "
                      "ios-swift and android. out/tokens-report.json counts each file's declarations against the "
                      "tokens: a file that misses a token or writes one twice fails the call. It also warns, without "
                      "failing, where the native platforms go wrong silently: a px size is read as rem and multiplied "
                      "by 16 (4px becomes 64dp), so write native sizes in rem; a duration or font stack has no Swift or "
                      "Kotlin literal and is written bare. A broken reference fails the build. Check the CSS against a "
                      "page with measure.tokens. Best for one source of design tokens shipped to web, iOS and Android. "
                      "Not for checking a page's styles against tokens: use measure.tokens.")),
    cpu_row("typst.compile", model_output=NO_MODEL, state=DERIVED, seats=SEATS_LIGHT, wall=600, max_files=64, command=_ops_tools("typst_command"),
            params={"document": Param("input", required=True), "format": Param("enum", choices=("pdf", "png", "svg")),
                    "ppi": Param("int", minimum=36, maximum=600)},
            est=estimate(2, "call"),
            guidance=("A Typst document to out/document.pdf, or one out/page-NN.png or .svg a page (at most 64 pages). "
                      "Every file it imports must be an input; the image's bundled fonts are on the font path.")),
    # Run a script using the worker image's toolchain.
    # MODEL_MEDIA: the row itself offers the image's own model runtimes and cut-out models to the script it runs.
    cpu_row("sandbox.run", model_output=MODEL_MEDIA, state=SOURCE, wall=3600, max_files=SANDBOX_FILES, command=_ops_tools("sandbox_command"), user_sized=True,
            declared=(), declares=_sandbox_outputs,
            params={"runtime": Param("enum", required=True, choices=("python", "node", "bash")),
                    "entry": Param("input", required=True), "argv": Param("argv"),
                    "outputs": Param("enum", choices=("tree", "declared")), "paths": Param("argv")},
            est=estimate(60, "call", "design estimate: the script decides; its wall_s bounds it"),
            guidance=("Runs your own script over the call's inputs: runtime python (numpy, Pillow, matplotlib on Agg, CMasher), node "
                      "(Node 22) or bash (on PATH: ffmpeg, ffprobe, tesseract, typst, whisper-cli, dot, vips, resvg, pdflatex, "
                      "jq; Blender is /opt/render/blender/blender), entry one of the "
                      "inputs, argv its arguments. "
                      "A node entry may import satori 0.63.2 (Vercel, MPL-2.0) from /opt/tools/weblibs/node_modules/satori/dist/index"
                      ".js (hosted image): it lays out an element tree ({type, props: {style, children}}) with flexbox, not CSS grid,"
                      " and returns SVG with the text as paths; give it a TTF or OTF read from /usr/share/fonts (not a TTC). Boxes la"
                      "nd on whole pixels: a 3 by 2 grid of 357.33 px cells came back within 0.67 px of the stated grid (14 Dec). Bes"
                      "t for exact grid layouts, cards and style-guide sheets as SVG. Not for capturing a live web page: use web.capt"
                      "ure or web.snapshot. "
                      "A bash entry also reaches /opt/tools/venv/bin/python (numpy, Pillow, "
                      "OpenCV, MediaPipe) and /opt/tools/ml/bin/python (torch on CPU, transformers, "
                      "rembg, onnxruntime). The light set adds, by venv: PySceneDetect, mido, pysubs2, "
                      "OpenTimelineIO, trackers and scipy in /opt/tools/venv, whose MediaPipe reads the face, pose and hand "
                      "bundles in /opt/tools/models; librosa, soundfile, torchaudio and beat_this (run it with dbn=False) in "
                      "/opt/tools/ml, with Depth Anything V2 Small at /opt/tools/models/depth-anything-v2-small for its "
                      "transformers; and on PATH rhubarb (amd64 only), fluidsynth (the program, no Python binding) and "
                      "vmaf. MuJoCo is there too, so bring no wheel of it: /opt/tools/gfx/bin/python imports mujoco, "
                      "numpy and Pillow; /opt/tools/filmlut/bin/python imports numba. The sci venv, /opt/tools/sci/bin/python, carries adopted toolkits: OSMnx (street networks read "
                      "from a saved .osm file with ox.graph_from_xml; its place and bbox readers need the internet and fail), "
                      "PyVista on VTK (offscreen stills with pv.OFF_SCREEN, VTK files read), py-dem-bones (a baked mesh "
                      "animation to bones and skin weights), Basic Pitch (audio to MIDI on its bundled ONNX model) and "
                      "imagecorruptions (camera damage, severity 1 to 5); a node entry imports Leonardo's contrast colours "
                      "from /opt/tools/nodekit/node_modules/@adobe/leonardo-contrast-colors/index.js. The hosted and the open "
                      "image both carry it. "
                      "In runtime python, import cmasher registers CMasher's colour maps (Ellert van der Velden, BSD-3-Clause) "
                      "in matplotlib as cmr.<name>: sequential ember, torch, sunburst, rainforest, freeze, cosmic, "
                      "amber and more, diverging iceburn, fusion, redshift; cmasher.take_cmap_colors(name, N) gives N "
                      "evenly spaced stops and cmasher.get_sub_cmap cuts a range. Their lightness rises monotonically, "
                      "so brighter always reads as more. Best for value-to-colour ramps of heat, density and measured "
                      "fields, and their legends. Not for a fixed instrument palette (the ironbow's seven stops): "
                      "build that as a ListedColormap from its hex stops. "
                      "Two programs on PATH serve line work: vpype (Antoine Beyeler, MIT) reads an SVG's paths and "
                      "writes them back ordered for a pen plotter or a laser, vpype read in.svg linemerge --tolerance "
                      "0.1mm linesort reloop linesimplify --tolerance 0.05mm write out.svg, with stat before and after "
                      "printing the pen-up length it saved; it keeps layers and geometry and drops fills and text "
                      "styling. Best for plotter and laser line art (traced, streamlined or generated paths) before it "
                      "is drawn or animated as strokes. Not for filled artwork: it reads only outlines. boxes "
                      "(boxes.py, Florian Festi, GPL-3.0-or-later, run as its own program) draws flat patterns of "
                      "laser-cut boxes with finger joints, boxes <Generator> --x 100 --y 80 --h 50 --thickness 3 "
                      "--burn 0 --output out/box.svg (boxes --list names the generators: ClosedBox, UniversalBox, "
                      "TrayInsert, Shelves and about 200 more); sizes are inside measurements in mm unless --outside 1, "
                      "and --burn (default 0.1 mm) widens each edge for the laser's kerf. Best for laser-cut and "
                      "card boxes, trays and displays drawn to size. Not for folding carton dielines with glue "
                      "flaps: draw those as the packaging skill's own SVG. "
                      "On PATH in the amd64 image, ntsc-rs-cli (ntsc-rs 0.9.7, GPL-3.0, a separate program) simulates the analogue NT"
                      "SC and VHS signal itself, not a film stock: ntsc-rs-cli -i in.mp4 -o out.mkv -c ffv1 -y -j '{\"version\":1,\"rand"
                      "om_seed\":7,\"chroma_delay_horizontal\":6}' (any setting of its JSON preset: chroma_lowpass_in, composite_noise, "
                      "head_switching, tracking_noise, vhs_settings and more; a fixed random_seed gives the same frames), then FFmpeg"
                      " to H.264. Measured 14 Dec on SMPTE bars (640x480, 1 s, Debian GStreamer 1.24): the mean chroma error against "
                      "the source grew from 22.3 to 23.8, 25.3 and 28.2 as chroma_delay_horizontal went 0, 3, 6, 12, the same seed ga"
                      "ve identical frames, and a second of 640x480 took 0.4 s and 169 MB. Best for a retro broadcast, VHS or securit"
                      "y-camera look with real colour bleed and tape faults. Not for a film stock's colour and grain: use image.film_"
                      "look. "
                      "The studio kit "
                      "(docs/agents.md: audio sheets, the mix gate, the not-slide check) runs here as inputs. "
                      "No internet; it runs as an unprivileged user in its own process "
                      "namespace, and everything it started dies at the wall. Outputs: tree (default) returns every file "
                      "under out/ (at most 64); declared returns the paths you list. A script stopped at its wall (limits.wall_s), "
                      "or one that fails, hands back its log and only what it had moved into out/keep/: in long work, write each "
                      "part elsewhere, move it into out/keep/ when it is finished, and give those files to the next call as "
                      "inputs to go on from (with declared outputs, list out/keep/). You pay for the seconds your script "
                      "runs, including a run that fails or exhausts the machine's memory (64 GiB on the hosted CPU machine) or its disk. For many "
                      "independent runs (seeds, settings, inputs), send one call with items, one argv each, or separate "
                      "calls started together: each runs on its own 16 vCPU machine at once, not one after another.")),

    # -- 3D -----------------------------------------------------------------------------------------------------
    # CPU Cycles at no more than 16 samples, one frame an output: a range over 24 frames splits into items of 24
    # (protocol.FRAME_CHUNK), each on its own 3XL worker, at most 48 frames an item.
    cpu_row("blender.preview", model_output=NO_MODEL, state=DERIVED, machines=MACHINE_ORDER, vram_gib=6, wall=1800, default_wall=1020, max_files=48, user_sized=True, command=_ops_cpu("blender_preview_command"), family="blender",
            version=2, frames=_FRAMES, gpu_when=eevee_needs_gpu,
            params={"blend": Param("input"), "script": Param("input"), **_FRAME,
                    "samples": Param("int", required=True, minimum=1, maximum=16),
                    "engine": Param("enum", choices=("CYCLES", EEVEE_ENGINE)), "extensions": Param("argv", withheld=WITHHELD_EXTENSIONS)},
            est=estimate(7, "frame", "design estimate: one 1080p Cycles frame at 16 samples on 16 vCPU"),
            guidance=("Blender Cycles (on a GPU where the machine has one: the hosted engine asks for an NVIDIA L4 and falls back to 16 vCPU), at most 16 samples, one out/frame_NNNN.png a frame: a scene from a .blend "
                      "input, from a Python script run on Blender's factory startup scene (its cube, camera and light; clear them "
                      "first for an empty one), or a script applied to the .blend. "
                      "Send the whole range as one call: a range longer than 24 frames splits into "
                      "items of 24 frames, each rendered on its own machine at once. " + _EEVEE_NOTE + " extensions: the "
                      "image's Blender extensions your script may call, by id, as blender.render lists them. When "
                      "the look is right, send the same inputs and the same engine to blender.render for the final "
                      "frames.")),
    # Final frames from the same inputs with CPU Cycles through the
    # scene rule sessions share (worker/blender_scene.py), split like the preview, at most 48 frames an item. Version 3:
    # the name was the Batch GPU row's (version 2), now blender.render.gpu, so a call pinned to it is refused.
    # NO_MODEL: OpenImageDenoise is the renderer's own noise filter, off unless asked, on a picture the scene decides.
    cpu_row("blender.render", model_output=NO_MODEL, state=DERIVED, machines=MACHINE_ORDER, vram_gib=8, wall=3600, default_wall=660, max_files=48, user_sized=True, command=_ops_cpu("blender_render_command"), version=3,
            frames=_FRAMES, warm=_scene_state, gpu_when=eevee_needs_gpu,
            params={"blend": Param("input"), "script": Param("input"), **_FRAME,
                    "samples": Param("int", required=True, minimum=1, maximum=4096), "denoise": Param("bool"),
                    "noise_limit": Param("float", minimum=0.001, maximum=0.5),
                    "engine": Param("enum", choices=("CYCLES", EEVEE_ENGINE)),
                    "format": Param("enum", choices=("PNG", "OPEN_EXR")),
                    "resolution_x": Param("int", minimum=16, maximum=16384),
                    "resolution_y": Param("int", minimum=16, maximum=16384),
                    "resolution_percentage": Param("int", minimum=1, maximum=100), "trace": Param("bool"),
                    "passes": Param("bool"), "splats": Param("argv"), "molecules": Param("argv"),
                    "liquid": Param("bool"), "smoke": Param("bool"), "extensions": Param("argv", withheld=WITHHELD_EXTENSIONS)},
            # sample_s: 143 s for one 1920x1080 frame of the glass scene at 256 samples on a 3XL sandbox (live 19 Dec 2026)
            est=replace(estimate(60, "frame", "live 12-01, one photoreal 1080p frame at 256 samples with OpenImageDenoise: 39 s on an "
                                 "L4, 295 s on 16 vCPU; 60 s is an upper estimate at 128 samples on an L4 and a low one on 16 vCPU"),
                        sample_s=143 / (256 * 1920 * 1080)),
            guidance=("Final Blender frames, on a GPU where the machine has one (the hosted engine asks for an NVIDIA L4, and "
                      "falls back to 16 vCPU when none is free within three minutes; the log's BLENDER_DEVICE line says which): Cycles at the samples you set (1 to 4096; adaptive sampling stops "
                      "early where the image is clean, and noise_limit, 0.001 to 0.5, says how clean, for a faster and slightly different picture: 0.05 took 4.9 s "
                      "where 128 samples took 8.2 s; leave it out and nothing changes), with denoise (OpenImageDenoise) on request, at resolution_x by "
                      "resolution_y and resolution_percentage when set (the file's own otherwise), one out/frame_NNNN.png "
                      "a frame, or .exr with format OPEN_EXR. The scene is a .blend input, a Python script on Blender's "
                      "empty startup scene, or both, as for blender.preview: preview first at a few samples, then render "
                      "the same inputs here. Send the whole range as one call, never frame by frame: a range longer than "
                      "24 frames splits into items of 24, each rendered on its own machine at once (at most 64 items a "
                      "call); each item must finish within its wall (below), so at high samples or 4K send items "
                      "of fewer frames (a 1080p frame at 256 samples took 39 s on an L4 and 295 s on 16 vCPU). "
                      + _EEVEE_NOTE + " An EEVEE call takes no denoise, noise_limit, passes or splats (each is Cycles' own) and "
                      "renders one-shot, never on a warm scene. A session call may name engine BLENDER_EEVEE when the "
                      "session's machine has an NVIDIA GPU; on a CPU machine it is refused by name, and a session of a "
                      "file saved with Workbench, or with EEVEE on a CPU machine, needs engine CYCLES in each call. "
                      + _EXTENSIONS_NOTE + " A call with extensions renders one-shot, never on a warm scene. "
                      "To compare looks (samples, cameras, "
                      "lights), send them as one call with items or as calls started together, not one after another. "
                      "To make a video, send every frame to one media.transcode call and name the first as its input. trace: true "
                      "also writes out/trace.json, the object log (render.trace.v1) of what each frame draws: every "
                      "rendering object's on-screen box through the scene camera (culled when behind it or out of "
                      "view), type, base colour, text and world position, and the camera's position; it takes one "
                      "output slot of its own and runs the render one-shot, never on a warm scene. measure.trace scores "
                      "it against a golden scene's log. passes: true also writes, beside each frame, "
                      "out/depth_NNNN.exr (one float32 channel V: Cycles' Z pass, the distance along the camera's view "
                      "axis in metres, OpenCV's z, not along the ray; 1e10 where nothing is hit, so read any value at or "
                      "above 1e9 as no depth) and out/object_id_NNNN.png (16-bit grey: the frontmost object's index, 0 "
                      "for none; the objects that render are numbered 1..N in the order of their names, replacing the "
                      "file's own pass indices), and once out/passes.json (render.passes.v1): the objects' indices and "
                      "names and, a frame, its three file names, intrinsics fx, fy, cx, cy in pixels (the top-left "
                      "pixel's centre is (0, 0)), w2c (OpenCV's 3x4 world-to-camera: x right, y down, z forward, as "
                      "video.camera_solve writes) and Blender's matrix_world. Neither pass is blended: an edge pixel "
                      "holds one object's id and that object's depth. The colour frames stay as "
                      "they were (a scene's own compositor is kept). It needs a perspective camera, takes three output "
                      "slots a frame and one more, so an item holds at most 15 frames (send items of up to 15), and "
                      "runs one-shot, never on a warm scene. splats: a list of up to 16 of the call's inputs, each a "
                      "Gaussian splat file (.ply in the 3D Gaussian splatting layout, as image.lift_to_splat writes, or "
                      ".spz): each is imported as one point cloud named by its file name, in a Splats collection, before "
                      "your script runs, so the script can place it beside meshes. Cycles draws splats with their own "
                      "baked colour, so scene lights do not change them; a mesh in front hides them, they hide a mesh "
                      "behind them, and the depth pass carries their depth (live 12-09 on an L4: 786,769 splats at 1080p "
                      "and 64 samples, 1.0 s a frame). A call with splats renders one-shot, never on a warm scene. molecules: a list "
                      "of up to 16 of the call's inputs, each a protein or nucleic-acid structure (.pdb, .cif or .mmcif, "
                      "the first model), imported with Molecular Nodes 520.3.0 in its spheres style before your script "
                      "runs; each object takes the file's name (4HHB.cif) at 0.1 Blender units an Angstrom, and your "
                      "script restyles it with import molecularnodes as mn; "
                      "mn.session.get_session().match(bpy.data.objects[\"4HHB.cif\"]).add_style(\"cartoon\") (styles: "
                      "spheres, cartoon, ribbon, surface, ball_and_stick, sticks). Before any frame renders each file is "
                      "read on its own and checked against the scene: the same atoms, elements and positions, every "
                      "covalent bond the file declares (CONECT, an mmCIF's disulfides, which the import misses and the "
                      "check adds), an unbroken backbone and no over-bonded atom; a failure stops the call "
                      "(MOLECULE_MISMATCH) and out/molecules.json, one output slot, records each file's hash and checks. "
                      "Keep it small: a protein of a few thousand atoms loads in about 0.3 s, and 4HHB in cartoon with "
                      "crambin at 1280x720 and 32 samples took 11 s a frame on 16 vCPU (live 12-10); a surface style "
                      "on a large complex costs far more. A trajectory (.extxyz or .xyz, chem.run's traj.extxyz or any MD "
                      "frames) needs no Molecular Nodes: every frame is unwrapped across the periodic box (nearest "
                      "image through each frame's Lattice, so an atom crossing the box keeps moving) and becomes one "
                      "point mesh named after the file with an atomic_number attribute and a shape key a frame, played "
                      "on scene frames 1, 2, 3 ...; your script draws it (Geometry Nodes instances on its points), and "
                      "each key is read back against the file before anything renders. A call with molecules renders one-shot, never on a warm "
                      "scene. liquid: true bakes every Mantaflow liquid domain your .blend or script sets up (Blender's "
                      "Fluid modifier: a DOMAIN of type LIQUID, FLOW objects of type LIQUID with behaviour GEOMETRY, "
                      "obstacles as EFFECTOR) from its cache_frame_start to frame_end before any frame renders, with "
                      "your resolution, solver and surface tension (the domain's Diffusion setting, which small-scale "
                      "liquid in a miniature needs), particle radius 0.65 and Blender's default timesteps (CFL 2, 1 to 4 "
                      "steps a frame): Blender's default radius 1.0 doubles the liquid in 120 frames, 0.65 held it "
                      "within 1 %, and smaller steps tip it again. Then it checks it: the volume inside the liquid's "
                      "surface stays within 10 % of the first frame's on every frame, and no particle or surface "
                      "vertex leaves the domain; a failure stops the call (LIQUID_VOLUME_DRIFT, LIQUID_ESCAPED) and "
                      "out/liquid.json, one output slot, records each frame's volume and particle hash. An INFLOW or "
                      "OUTFLOW liquid flow is refused (LIQUID_FLOW_UNCHECKED). The bake runs from the cache's start "
                      "for every call, so a split frame range bakes again per item (it is deterministic). Budget "
                      "the bake on top of the render: about 1 s a frame at resolution 64, 2.6 s at 96 and 7 s at 128 "
                      "on 16 vCPU (live 12-10: a 120-frame dam break at 64 baked in 119 s). Keep the settled liquid "
                      "several cells deep: a sheet 2 to 4 cells thick gains about 30 % and stops the call. A call "
                      "with liquid renders one-shot, never on a warm scene. smoke: true does the same for gas: every "
                      "Mantaflow domain of type GAS (FLOW objects of type SMOKE, FIRE or BOTH, any behaviour) bakes "
                      "from its cache_frame_start to frame_end before any frame renders, with your resolution, noise, "
                      "buoyancy and flame settings, and is checked from its cache: smoke in every frame after the one "
                      "a flow starts to emit on (SMOKE_EMPTY; a burst may start late, its use_inflow keyed on) and, when a "
                      "flow burns, no flame on the domain's wall (FIRE_AT_WALL: make the domain taller or wider, or burn "
                      "less fuel); a failure stops the call, and out/smoke.json, "
                      "one output slot, records each frame's smoke cells, mass, height and flame, with a warning when "
                      "the smoke does not rise. Render it with a Principled Volume on the domain (density, flame and "
                      "temperature attributes). Best for smoke, fire and explosions in a Blender shot. Not for a "
                      "stylised game burst: use glsl.render or a three.quarks page. Live 12-21: 120 frames of a burning "
                      "crate at resolution 96 with adaptive domain baked in 43 s on 16 vCPU and 27 s on 32, then 8 s "
                      "and 2.7 s a 1280x720 frame at 64 samples. Working sizes, sources and densities for fire, dust, "
                      "plumes and steam: skills/render-box-smoke-fire-and-dust. A call with smoke renders "
                      "one-shot, never on a warm scene.")),
    # Unoffered (the module docstring, One class). 240 frames (10 s at 24 fps) a call: its 240 output slots, the log's
    # and the result's are 242 grants. Cycles renders with OptiX on the node's T4 and refuses to fall back to the CPU
    # (ops_gpu.blender_command). The family's GPU row for a future warm GPU node.
    _gpu("blender.render.gpu", model_output=NO_MODEL, state=DERIVED, wall=3600, max_files=240, user_sized=True, command=_ops_gpu("blender_command"),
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
    cpu_row("ffmpeg.run", model_output=NO_MODEL, state=FILES, wall=1800, default_wall=120, max_files=16, user_sized=True, command=_ops_cpu("ffmpeg_command"), family="ffmpeg", version=2,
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
    _gpu("ffmpeg.nvenc", model_output=NO_MODEL, state=FILES, wall=1800, max_files=16, user_sized=True, command=_ops_gpu("ffmpeg_command"), family="ffmpeg", version=2,
         params={"args": Param("argv", required=True)},
         est=measured(0.11, "output_second", "live A4, 11-10: h264_nvenc at 265 fps, so 30 fps output at 0.11 s a second",
                      gpu=True),
         guidance=("Raw ffmpeg arguments on the GPU node's NVENC (h264_nvenc, hevc_nvenc) behind the LGPL allowlist. "
                   "The node takes about five minutes to start; worth it only for long or many encodes.")),
    cpu_row("media.transcode", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, default_wall=180, max_files=1, command=_ops_media("transcode_command"),
            encodes=True, encoders="media.transcode",
            params={**_TRANSCODE, "container": Param("enum", required=True, choices=(
                        "mp4", "mov", "webm", "mkv", "gif", "mp3", "m4a", "wav", "flac", "ogg", "opus")),
                    "video": Param("enum", choices=("h264", "hevc", "vp9", "av1", "prores", "gif", "hap", "hap_alpha", "hap_q",
                                                    "dxv", "copy", "none")),
                    "audio": Param("enum", choices=("aac", "opus", "mp3", "flac", "pcm", "vorbis", "copy", "none"))},
            est=estimate(0.5, "input_second", "design estimate for a 1080p libx264 medium encode on 16 vCPU; HAP and DXV "
                         "compress texture blocks and run faster than x264, their files 5 to 10 times larger"),
            guidance=("Full-file transcoding on CPU with the image's FFmpeg: H.264, HEVC, VP9, AV1, ProRes or GIF, each where the "
                      "image has its encoder; AAC, Opus, MP3, FLAC, PCM, Vorbis; optional scale (width or height, aspect kept), fps, CRF, speed, bitrates, trim. One output, out/output.<container>. "
                      "Rendered frames become a film in this one call: send them all as inputs, name the first (frame_0001.png) in input "
                      "and their rate in fps (24 when unnamed); every picture numbered after it is read, and a missing one is refused by name. "
                      "The VJ codecs, for loops a VJ program (Resolume, VDMX, TouchDesigner, MadMapper) plays from GPU "
                      "textures, go in container mov: hap (DXT1, opaque), hap_alpha (DXT5, keeps the alpha channel), "
                      "hap_q (YCoCg DXT5, sharper colour at about twice the size), each Snappy-compressed in 4 chunks for "
                      "threaded decode, and dxv (Resolume's DXV, DXT1, opaque). A side that is not a multiple of 4 is "
                      "padded, never scaled (DXV pads its width to a multiple of 16, which FFmpeg's DXV reader needs); crf and video_bitrate_k are refused for them; audio pcm or aac. Check the "
                      "file with media.verify, which names the codec (hap, dxv) and its tag (Hap1, Hap5, HapY). Best for "
                      "loops a VJ plays live and scrubs. Not for delivery to viewers or a platform: use h264 or vp9. To compare encodes (codecs, "
                      "CRF, sizes) or transcode many files, send one call with items, one params overlay each.")),
    _gpu("media.transcode.gpu", model_output=NO_MODEL, state=FILES, wall=3600, max_files=1, command=_ops_media("transcode_gpu_command"),
         family="media.transcode",
         params={**_TRANSCODE, "container": Param("enum", required=True, choices=("mp4", "mov", "mkv")),
                 "video": Param("enum", choices=("h264", "hevc", "copy", "none")),
                 "audio": Param("enum", choices=("aac", "opus", "flac", "pcm", "copy", "none"))},
         est=measured(0.11, "output_second", "live A4, 11-10: h264_nvenc at 265 fps on a Spot T4", gpu=True),
         guidance=("media.transcode on the GPU node's NVENC (H.264, HEVC). The node takes about five minutes to start; "
                   "use it for long files, where NVENC's 265 fps beats the CPU.")),
    # Version 2 added times: one frame at each named second, so one call serves one video's timestamps.
    cpu_row("video.frames", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=120, max_files=121, command=_ops_media("frames_command"), version=2,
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
    cpu_row("audio.process", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=120, max_files=1, command=_ops_media("audio_command"),
            params={"audio": Param("input", required=True),
                    "format": Param("enum", required=True, choices=("wav", "flac", "mp3", "opus", "aac", "ogg")),
                    "sample_rate": Param("int", minimum=8000, maximum=192_000), "channels": Param("int", minimum=1, maximum=8),
                    "bit_depth": Param("enum", choices=("16", "24", "32f")),
                    "start": Param("float", minimum=0, maximum=86_400), "duration": Param("float", minimum=0.01, maximum=86_400),
                    "loudness": Param("float", minimum=-70, maximum=-5), "bitrate_k": Param("int", minimum=8, maximum=1536)},
            est=estimate(0.05, "input_second"),
            guidance=("Audio from any audio or video input: resample (SoX resampler), channels, trim (start, duration), EBU "
                      "R128 loudness to a LUFS target, bit depth, format. One output, out/audio.<format>.")),

    # Named lanes (audio FX, colour grading): filters ffmpeg.run's allowlist refuses, behind bounded numbers and
    # staged files (worker/ops_media.py).
    cpu_row("audio.fx", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=120, max_files=1, command=_ops_media("audio_fx_command"),
            params={"audio": Param("input", required=True), "format": Param("enum", choices=("wav", "flac")),
                    "highpass_hz": Param("float", minimum=20, maximum=2000), "lowpass_hz": Param("float", minimum=1000, maximum=20_000),
                    "denoise_db": Param("float", minimum=1, maximum=40), "gate_db": Param("float", minimum=-80, maximum=-20),
                    "deess": Param("float", minimum=0, maximum=1),
                    "eq_hz": Param("float", minimum=20, maximum=20_000), "eq_gain_db": Param("float", minimum=-24, maximum=24),
                    "eq_q": Param("float", minimum=0.1, maximum=10),
                    "compress_threshold_db": Param("float", minimum=-60, maximum=0), "compress_ratio": Param("float", minimum=1, maximum=20),
                    "tempo": Param("float", minimum=0.5, maximum=2),
                    "echo_delay_ms": Param("float", minimum=1, maximum=2000), "echo_decay": Param("float", minimum=0.01, maximum=1),
                    "gain_db": Param("float", minimum=-40, maximum=40), "limit_db": Param("float", minimum=-20, maximum=0)},
            est=estimate(0.05, "input_second", "design estimate, not a live call: FFmpeg audio filters run many times faster than real time"),
            guidance=("Audio effects and voice clean-up on one audio or video input, as FFmpeg filters in a fixed order: "
                      "highpass_hz and lowpass_hz (cut rumble and hiss), denoise_db (steady noise taken down by that "
                      "many dB), gate_db (silence below that level), deess (0 to 1, tames s sounds), one equaliser "
                      "band (eq_hz with eq_gain_db, eq_q default 1), a compressor (compress_threshold_db with "
                      "compress_ratio), tempo (0.5 to 2, pitch kept), one echo (echo_delay_ms with echo_decay), "
                      "gain_db, and limit_db (a ceiling, last). Name at least one. Writes out/fx.wav at 24 bit (or "
                      "out/fx.flac), the input's rate and channels kept. It measures nothing: read the result with "
                      "audio.measure, and set the delivery loudness afterwards with audio.process.")),
    cpu_row("video.grade", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, default_wall=300, max_files=1, command=_ops_media("grade_command"), encodes=True,
            params={"video": Param("input", required=True), "lut": Param("input"), "curve": Param("input"),
                    "interp": Param("enum", choices=("tetrahedral", "trilinear", "nearest")),
                    "strength": Param("float", minimum=0.01, maximum=1),
                    "container": Param("enum", choices=("mp4", "webm", "mov")), "crf": Param("int", minimum=0, maximum=51)},
            est=estimate(1.0, "input_second", "design estimate, not a live call: a lut3d encode runs at about real time at 1080p"),
            guidance=("Applies one grade to a clip from a file the call stages as an input: lut names a .cube 3D LUT "
                      "(interp tetrahedral by default; nearest for a hard-step palette LUT), or curve names a "
                      "Photoshop .acv curve. Exactly one of them. strength (default 1) mixes the graded picture over "
                      "the original, so 0.5 is a half-strength grade. The file's name holds only letters, digits, "
                      "dot, dash, underscore and slash. Writes out/graded.mp4 (or the container named), sound kept. "
                      "A LUT expects the colour space it was made for: say which in the shot notes, and compare "
                      "before and after with measure.visual. video.grade_match makes a LUT from a reference; "
                      "image.palette_lut makes one from a palette.")),
    cpu_row("video.alpha", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, default_wall=300, max_files=1, command=_ops_media("alpha_command"), encodes=True,
            params={"video": Param("input", required=True), "matte": Param("input"),
                    "container": Param("enum", choices=("webm", "mov")), "crf": Param("int", minimum=0, maximum=63)},
            est=estimate(2.0, "input_second", "design estimate, not a live call: a VP9 encode with an alpha plane at 1080p"),
            guidance=("Writes a clip that keeps its alpha channel, for an overlay a page or an editor lays over other "
                      "pictures. video is a source that already has alpha, or a fill that matte (a grey clip of the "
                      "same size and length: white is solid) cuts out. container webm (default) is VP9 with alpha, "
                      "which browsers play (crf default 30); mov is ProRes 4444, which editors read. Writes "
                      "out/alpha.webm or out/alpha.mov with no sound. A source without alpha and no matte comes "
                      "out fully solid: check a frame with video.frames first.")),
    cpu_row("video.gif", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=180, max_files=1, command=_ops_media("gif_command"), encodes=True,
            params={"video": Param("input", required=True), "palette": Param("input"),
                    "fps": Param("float", minimum=1, maximum=50), "width": Param("int", minimum=16, maximum=1920),
                    "colors": Param("int", minimum=2, maximum=256),
                    "dither": Param("enum", choices=("none", "bayer", "floyd_steinberg", "sierra2", "sierra2_4a")),
                    "loop": Param("int", minimum=-1, maximum=65535), "max_kb": Param("int", minimum=8, maximum=20000)},
            est=estimate(0.5, "input_second", "design estimate, not a live call: two passes over a short clip"),
            guidance=("A GIF with its own palette: the palette is made from the whole clip (colors, default 256) and "
                      "then used, in one call; or palette names a staged .png palette (one FFmpeg palettegen wrote, "
                      "or image.palette_lut's colours) so several GIFs share exact colours. fps (default 15), width "
                      "(height follows), dither (default sierra2_4a; none keeps flat colour flat, bayer is the "
                      "ordered pattern), loop (0 forever, -1 once). Writes out/anim.gif. max_kb (8 to 20000) is a "
                      "platform's file-size limit in KB (1024 bytes): the GIF is then passed to gifsicle (Eddie "
                      "Kohler, GPL-2.0, run as its own program), which tries, in order, its lossless -O3, lossy LZW at "
                      "20, 40, 80, 120 and 200, and 128, 64 and 32 colours at lossy 200, and keeps the first under the "
                      "limit with every frame and its timing (the frame count is checked). out/gif.json gives "
                      "bytes_before, bytes, frames, the step kept and every step tried. When no step fits, the call "
                      "fails and names the smallest size reached: lower fps or width, or shorten the loop. Best for "
                      "animated stickers, emoji and banners that must stay under a platform's limit. Not for a "
                      "sticker platform that wants WebP or WebM, not GIF: use media.transcode.")),
    cpu_row("video.stabilize", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, default_wall=300, max_files=1, command=_ops_media("stabilize_command"), encodes=True,
            params={"video": Param("input", required=True), "range_px": Param("enum", choices=(16, 32, 48, 64)),
                    "edge": Param("enum", choices=("blank", "original", "clamp", "mirror")),
                    "container": Param("enum", choices=("mp4", "webm", "mov")), "crf": Param("int", minimum=0, maximum=51)},
            est=estimate(2.0, "input_second", "design estimate, not a live call: block matching on every frame at 1080p"),
            guidance=("Steadies hand-held footage by shifting each frame: the move between neighbouring frames is "
                      "measured (phase correlation, up to range_px pixels: 16 by default, or 32, 48 or 64), the path "
                      "is smoothed over about a second, and FFmpeg's crop (LGPL) puts each frame on it. Shifts only: "
                      "it does not turn or zoom a frame, and it does not remove a rolling shutter or motion blur. "
                      "edge says what fills the border that opens (mirror by default). Writes out/stable.mp4 (or the "
                      "container named), sound kept. Judge it with measure.motion before and after.")),
    cpu_row("audio.loudness", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=180, max_files=2, command=_ops_media("loudness_command"),
            declared=("out/loudness.json", "out/"),
            params={"audio": Param("input", required=True), "target": Param("float", minimum=-70, maximum=-5),
                    "true_peak": Param("float", minimum=-9, maximum=0), "range_lu": Param("float", minimum=1, maximum=50),
                    "sample_rate": Param("int", minimum=8000, maximum=192_000), "format": Param("enum", choices=("wav", "flac", "mp4"))},
            est=estimate(0.1, "input_second", "design estimate, not a live call: two FFmpeg passes over the audio"),
            guidance=("Two-pass EBU R128 loudness: the first pass measures the whole file, the second applies one "
                      "linear gain from those measurements, so the level lands on target without the pumping a "
                      "single pass can add. target in LUFS (default -16), true_peak in dBTP (default -1.5), "
                      "range_lu (default 11). Writes out/loudness.wav at 24 bit (or .flac) at sample_rate "
                      "(default 48000) and out/loudness.json: the measured input, the output loudness and peak, and "
                      "normalization (linear, or dynamic when the peak limit forced it). format mp4 is the delivery: "
                      "give it the final video, and its own audio track, in the layout it is delivered in, is measured "
                      "and set, the picture copied untouched, out/loudness.mp4 with AAC 320k; delivered in the json is "
                      "that file measured again with its channel count. audio.process stays the one-pass route with "
                      "format changes.")),
    cpu_row("color.film_lut", model_output=NO_MODEL, image_label=("filmlut", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=300, max_files=0, command=_ops_tools("color_film_lut_command"),
            declared=("out/film.cube", "out/film.json"),
            params={"stocks": Param("argv", required=True), "size": Param("enum", choices=(17, 33, 65)),
                    "input": Param("enum", choices=("ITU-R BT.709", "sRGB", "ARRI Wide Gamut 3", "ARRI Wide Gamut 4",
                                                    "S-Gamut3.Cine")),
                    "exposure": Param("float", minimum=-4, maximum=4), "kelvin": Param("float", minimum=2000, maximum=12000)},
            est=estimate(60, "call", "design estimate, not a live call: numba compiles the film model on the first "
                         "call, then one evaluation of a 33-point lattice"),
            guidance=("Bakes a named film stock's look into a .cube LUT that video.grade applies (lut), with "
                      "spectral_film_lut (Jan Lohse, MIT): the negative's spectral sensitivities and dye densities, and "
                      "a print stock's when one is named, modelled from the stocks' published datasheets. stocks is "
                      "[negative] or [negative, print] by name, for example [\"Kodak Vision3 250D 5207\", \"Kodak Vision "
                      "Premier 2393\"], [\"Kodak Portra 400\"], [\"Fuji Eterna 500\", \"Fuji Eterna-CP 3523XD\"]; a "
                      "name it does not know is refused with the full list. input is the footage's encoding (default "
                      "ITU-R BT.709; ARRI Wide Gamut 3 or 4 and S-Gamut3.Cine decode LogC3, LogC4 and S-Log3); the LUT "
                      "outputs Rec. 709 at gamma 2.4. exposure (stops) and kelvin (white balance at exposure) shift the "
                      "negative before the print. size 33 by default. out/film.json gives the grey ramp's luma, its "
                      "largest fall (the call fails if the ramp does not rise from black to white) and the mean "
                      "distance from the identity, so two stocks are compared by number. Best for a named photochemical "
                      "stock or a negative-to-print chain on footage or renders. Not for grain, halation or gate weave: "
                      "use image.film_look or measure.grain; not for a look matched to a reference frame: use "
                      "video.grade with your own LUT.")),
    cpu_row("audio.master_match", model_output=NO_MODEL, image_label=("matchering", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT,
            wall=1800, default_wall=300, max_files=2, command=_ops_tools("master_match_command"),
            declared=("out/mastered.wav", "out/master.json"),
            params={"audio": Param("input", required=True), "reference": Param("input", required=True)},
            est=estimate(0.5, "input_second", "design estimate, not a live call: Matchering's own guide gives seconds "
                         "for a song on a laptop CPU, plus three measuring passes"),
            guidance=("Masters a finished mix to match a reference track with Matchering 2.0.6 (Sergree, GPL-3.0, "
                      "run as its own program in its own Python): it matches the reference's loudness (RMS), "
                      "frequency response, peak level and stereo width, and limits the peaks with its own limiter. "
                      "audio is the mix and reference a released track in the sound you want; any audio or video "
                      "file, each decoded to 44.1 kHz stereo first, at least a few seconds, at most about 15 minutes. "
                      "Writes out/mastered.wav (24-bit) and out/master.json: lufs (target, reference, result; EBU "
                      "R128 integrated), loudness_gap_lu and spectrum_gap_db (mean distance of the third-octave "
                      "spectrum, each normalised to its own level) of the target and of the result from the "
                      "reference, and moved_toward_reference. A reference much louder or brighter than the mix can "
                      "pump or hiss: compare the result with the mix before using it. Best for a music video's track "
                      "or an ad's mix that must sit beside a released song. Not for speech levelling: use "
                      "audio.loudness; not for a mix that has no reference: use audio.loudness to a target.")),
    cpu_row("color.ocio_lut", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2, command=_ops_media("ocio_lut_command"),
            declared=("out/ocio.cube", "out/ocio.json"),
            params={"transform": Param("argv", required=True), "config": Param("input"),
                    "builtin": Param("enum", choices=("default", "cg-config-latest", "studio-config-latest")),
                    "size": Param("enum", choices=(17, 33, 65))},
            est=estimate(3, "call", "design estimate, not a live call: one OpenColorIO pass over a 33-point lattice"),
            guidance=("Bakes one OpenColorIO transform into a .cube LUT that video.grade applies. transform is two "
                      "colour space names from the config, [from, to]. The config is a staged .ocio file (config) or "
                      "one OpenColorIO carries (builtin, default cg-config-latest). size 33 by default. Writes "
                      "out/ocio.cube and out/ocio.json (the config, both names, and every colour space name the "
                      "config holds, so a wrong name can be corrected). The lattice covers 0 to 1: bake from a "
                      "display or log encoding, not from scene-linear values above 1.")),

    cpu_row("image.tonemap", model_output=NO_MODEL, image_label=("tonylut", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=600, command=_ops_tools("tonemap_command"),
            params={"frames": Param("argv", required=True), "exposure": Param("float", minimum=-10, maximum=10),
                    "bits": Param("enum", choices=(8, 16))},
            est=estimate(0.3, "image", "design estimate, not a live call: one trilinear LUT read a pixel in NumPy at 1080p"),
            guidance=("Turns scene-linear EXR frames (blender.render with format OPEN_EXR, Rec.709 primaries) into "
                      "sRGB pictures through Tony McMapface (Tomasz Stachowiak, MIT or Apache-2.0), a display "
                      "transform that compresses bright light like Reinhard while keeping hues, desaturating only "
                      "where a colour would clip, without adding contrast or saturation. frames are 1 to 600 .exr "
                      "inputs in order; exposure (stops, default 0) scales the light first; bits 8 (default) or 16. "
                      "The publisher's 48-a-side LUT is sampled exactly as its shader does (x / (x + 1), texel "
                      "centres, trilinear), then the sRGB curve. Alpha is kept. Writes out/frames/frame_NNNN.png "
                      "and out/tonemap.json (each frame's scene peak luminance and the share of pixels at full "
                      "white). Best for photoreal or stylised 3D renders whose highlights (sun, emissive parts, "
                      "neon) must roll off without hue shifts, rendered linear and finished outside Blender. Not for "
                      "frames already in sRGB (PNG, video): grade those with video.grade; not for an ACES pipeline: "
                      "use color.ocio_lut.")),
    cpu_row("media.probe", model_output=NO_MODEL, state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=300, max_files=1, command=_ops_tools("probe_command"), declared=("out/probe.json",),
            params={"files": Param("argv", required=True)},
            est=estimate(2, "call", "design estimate: one ffprobe read per file, about a second each"),
            guidance=("ffprobe's JSON of each input named in files (format, streams, chapters: duration, codecs, sizes, frame "
                      "rates, rotation) in out/probe.json, keyed by input name. Cheap: read it before you cut or encode.")),
    cpu_row("media.verify", model_output=NO_MODEL, state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=1800, max_files=1,
            command=_ops_tools("verify_media_command"), declared=("out/verify.json",),
            params={"file": Param("input", required=True),
                    "width": Param("int", minimum=1, maximum=8192), "height": Param("int", minimum=1, maximum=8192),
                    "fps": Param("float", minimum=0.1, maximum=240),
                    "duration_s": Param("float", minimum=0.01, maximum=86_400),
                    "duration_tolerance_s": Param("float", minimum=0, maximum=10),
                    "audio": Param("enum", choices=("required", "optional", "silent")),
                    "video_codec": Param("enum", choices=("h264", "hevc", "vp9", "av1", "hap", "dxv", "any")),
                    "container": Param("enum", choices=("mp4", "mov", "webm", "mkv"))},
            est=estimate(0.2, "input_second", "design estimate: one full decode at about 6x real time on 16 vCPU, plus "
                         "three seek decodes"),
            guidance=("Probes the file and attempts a full decode of its first video and first audio streams, when present. "
                      "Seeks at the start, middle and end on the first video stream. Records the entire file's sha256 and size. "
                      "Use media.probe to list tracks. Check additional tracks separately if they are required for delivery. "
                      "Optional expectations "
                      "(width, height, fps, duration_s with duration_tolerance_s, audio required/optional/silent, video_codec, "
                      "container) become pass/fail checks in out/verify.json; the call succeeds and passed is the verdict. The video's "
                      "codec tag is recorded beside its codec (a HAP file's Hap1, Hap5 or HapY says which HAP).")),
    cpu_row("media.join", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, max_files=1, command=_ops_tools("join_command"),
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
    cpu_row("audio.transcribe", model_output=MODEL_DATA, state=SOURCE, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=1200, max_files=4,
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
                      "Over audio with no speech it still writes text such as [MUSIC], [Dramatic music] or (audience "
                      "applauding), so a non-blank line is not proof of speech: text in brackets names a sound, not words said. For many files, open a session of this op (op_family "
                      "audio.transcribe): it loads the model once, each session call names its own audio and language, "
                      "and the words and captions are the same as a one-shot call's; close it when done, since a session "
                      "bills each second it is held.")),
    # A public YouTube video fetched on our own machine (decided 14 Dec 2026): the one row on PUBLIC_VIDEO egress.
    cpu_row("media.fetch", model_output=NO_MODEL, state=FILES, wall=900, default_wall=300, max_files=2, command=_ops_tools("media_fetch_command"),
            egress=PUBLIC_VIDEO, declared=("out/video.mp4", "out/info.json"),
            params={"video_id": Param("id", required=True), "max_height": Param("int", minimum=144, maximum=1080),
                    "max_seconds": Param("int", minimum=1, maximum=3600)},
            est=estimate(60, "call", "design estimate: one public video of a few minutes at 720p, not yet measured"),
            guidance=("A public YouTube video (Shorts too) by its 11-character video_id, fetched with yt-dlp on a machine "
                      "that reaches only YouTube's hosts and this call's output slots: out/video.mp4 (H.264 or the "
                      "best MP4 YouTube serves, at most max_height, default 720, merged with its audio) and "
                      "out/info.json (id, title, channel, duration, upload_date, view_count, width, height). Signed "
                      "out, no cookie and no proxy: a video that is private, age-gated, members-only or longer than "
                      "max_seconds (default 1200) fails OP_FAILED with a message that starts VIDEO_UNAVAILABLE, and one "
                      "YouTube refuses to this machine (a sign-in or bot check) one that starts VIDEO_REFUSED, so the "
                      "client can fall back. An image without yt-dlp refuses NOT_IN_IMAGE. Not in the open catalogue: a tenant key names it. "
                      "Not yet run on a hosted machine.")),
    # Measure and extract evidence from a media file within one worker call.
    cpu_row("media.evidence", model_output=NO_MODEL, state=READS, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=120, max_files=5 + 19, command=_ops_media("evidence_command"),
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
    cpu_row("media.concat", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, max_files=1, command=_ops_media("concat_command"), version=2,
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

    # The cut as a timeline file with its media: OpenTimelineIO's JSON or CMX 3600, both written here (worker/edit_export.py).
    cpu_row("edit.export", model_output=NO_MODEL, image_label=("editexport", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=2, command=_ops_tools("edit_export_command"),
            declared=("out/edit.zip", "out/report.json"),
            params={"timeline": Param("input", required=True), "captions": Param("input"), "format": Param("enum", choices=("otio", "edl"))},
            est=estimate(10, "call", "design estimate, not a live call: ffprobe reads each source's length, then the media is copied into one zip"),
            guidance=("Hands a finished cut over as a timeline to change in a desktop editor: out/edit.zip with the timeline "
                      "file, a media/ folder it points to by relative path, captions.srt and README.txt. timeline is a .json: "
                      "{schema: render.edit.v1, name, fps, size: [w, h], tracks: [{name, kind: video or audio, clips: [{source, "
                      "in_s, out_s, at_s, level_db, name}]}]}. source is one of the call's inputs; video tracks are listed "
                      "bottom first; a video clip carries its picture only, so put its sound on an audio track as another clip "
                      "of the same file. fps is 23.976, 24, 25, 29.97, 30, 48, 50, 59.94 or 60, and every time falls on a whole "
                      "frame (at 29.97 that is n x 1001 / 30000 s). format otio (default) is one OpenTimelineIO file; edl is one "
                      "CMX 3600 file a track, straight cuts only. captions is an .srt or audio.transcribe's transcript.json. "
                      "Cuts, trims, order, tracks and caption times stay editable. Page animation, masks, grades, transitions "
                      "and burnt-in text arrive as rendered, so render each animated page as its own clip first. Levels are not "
                      "carried: they and everything else to set by hand are listed in not_carried of out/report.json and in the "
                      "README. Refused by name: SOURCE_MISSING, SOURCE_TOO_SHORT, CLIPS_OVERLAP (two clips at once on one "
                      "track) and OFF_FRAME_TIME. The zip is read back and must give the same cut to the frame; no editor has "
                      "opened one yet, so open it once before promising it to anyone.")),

    # Clips joined with a transition over each cut: FFmpeg's xfade and acrossfade, no weights (worker/transition.py).
    cpu_row("video.transition", model_output=NO_MODEL, image_label=("transition", "v1"), state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600,
            default_wall=180, max_files=2, command=_ops_tools("video_transition_command"), encodes=True,
            params={"clips": Param("argv", required=True),
                    "transition": Param("enum", choices=("fade", "fadeblack", "fadewhite", "dissolve", "wipeleft", "wiperight",
                                                         "wipeup", "wipedown", "slideleft", "slideright", "slideup",
                                                         "slidedown", "smoothleft", "smoothright", "circleopen",
                                                         "circleclose", "radial", "pixelize")),
                    "transitions": Param("argv"), "duration": Param("float", minimum=0.1, maximum=5),
                    "width": Param("int", minimum=16, maximum=4096), "height": Param("int", minimum=16, maximum=4096),
                    "fps": Param("float", minimum=1, maximum=120), "crf": Param("int", minimum=0, maximum=51)},
            est=estimate(0.5, "output_second", "design estimate, not a live call: a 1080p libx264 medium encode behind one xfade"),
            guidance=("Joins 2 to 16 clips into one video with a transition over each cut, out/output.mp4, and writes "
                      "out/transition.json: when each transition starts in the joined film and the film's length. "
                      "clips names the videos in order. transition is one name for every cut (default fade): fade, "
                      "fadeblack and fadewhite (through black or white), dissolve, wipeleft, wiperight, wipeup, "
                      "wipedown, slideleft, slideright, slideup, slidedown, smoothleft, smoothright, circleopen, "
                      "circleclose, radial, pixelize; or transitions lists one name a cut. duration is each "
                      "transition's length in seconds (default 0.5). A transition overlaps its two clips, so the film "
                      "is shorter than its clips by duration a cut, and a clip no longer than the transitions on its "
                      "sides is refused: plan the picture and the narration on the times in transition.json, not on "
                      "the clips' sum. Every clip is scaled to fit width x height (default: the first clip's, even) "
                      "with black bars and made fps (default 30); the sound crossfades over the same time, and a "
                      "clip with no sound is silent. Trim clips first with media.concat or ffmpeg.run. crf defaults "
                      "to 18 for H.264; an image without libx264 writes out/output.webm in VP9.")),

    # -- image and vector (image.sheet's limits: SHEET_* in protocol.py) -----------------------------------------
    # Version 2 added blur_sigma (a blurred placeholder, as the thumbnail ladder makes). Send many images as items.
    cpu_row("image.convert", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, max_files=1, command=_ops_tools("image_convert_command"), version=2,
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
    cpu_row("svg.trace", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, max_files=1, command=_ops_tools("svg_trace_command"),
            params={"image": Param("input", required=True), "colormode": Param("enum", choices=("color", "binary")),
                    "mode": Param("enum", choices=("spline", "polygon", "pixel")),
                    "filter_speckle": Param("int", minimum=0, maximum=128), "color_precision": Param("int", minimum=1, maximum=8),
                    "layer_difference": Param("int", minimum=0, maximum=255),
                    "corner_threshold": Param("int", minimum=0, maximum=180),
                    "length_threshold": Param("float", minimum=3.5, maximum=10),
                    "splice_threshold": Param("int", minimum=0, maximum=180), "path_precision": Param("int", minimum=0, maximum=8)},
            est=estimate(3, "image"),
            guidance="Traces a raster image to vectors with vtracer: out/trace.svg, colour or binary, spline or polygon paths."),
    cpu_row("svg.render", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("svg_render_command"),
            params={"svg": Param("input", required=True), "format": Param("enum", choices=("png", "pdf")),
                    "width": Param("int", minimum=1, maximum=16384), "height": Param("int", minimum=1, maximum=16384),
                    "zoom": Param("float", minimum=0.1, maximum=16)},
            est=estimate(1, "image"),
            guidance="Rasterises an SVG to out/image.png with resvg (width, height or zoom), or converts it to out/image.pdf with librsvg."),
    cpu_row("svg.simplify", model_output=NO_MODEL, image_label=("picosvg", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300,
            default_wall=120, max_files=2, command=_ops_tools("svg_simplify_command"), encodes=False,
            declared=("out/simple.svg", "out/simple.json"),
            params={"svg": Param("input", required=True), "ndigits": Param("int", minimum=1, maximum=6),
                    "drop_unsupported": Param("bool")},
            est=estimate(0.5, "image", "design estimate, not a live call: picosvg on one drawing and two resvg draws"),
            guidance=("Rewrites a messy SVG as plain filled paths with picosvg (Google Fonts, Apache-2.0): strokes become "
                      "outlines, clip paths, transforms, use and nested svg are applied, groups and shapes that paint "
                      "nothing go, and only path elements with fills remain (gradients stay in defs). Writes "
                      "out/simple.svg and out/simple.json (the elements before and after, the path count, the bytes, and "
                      "the check). The check draws the source and the result with resvg at 512 px and refuses the result "
                      "when more than 1 % of the pixels change by more than 64 levels. ndigits (default 3) rounds the "
                      "coordinates. Text, masks, filters, patterns and images are refused by name; drop_unsupported true "
                      "leaves them out (and the check then reports only). Best for logos, icons and drawings before a "
                      "Lottie shape layer, a path tween (svg.morph), a pen plot or a colour font. Not for turning a "
                      "raster into vectors: use svg.trace; not for a picture: use svg.render.")),
    cpu_row("image.png_shrink", model_output=NO_MODEL, image_label=("oxipng", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300,
            default_wall=120, max_files=2, command=_ops_tools("png_shrink_command"), encodes=False,
            declared=("out/shrunk.png", "out/shrunk.json"),
            params={"image": Param("input", required=True), "level": Param("int", minimum=0, maximum=6),
                    "strip": Param("enum", choices=("none", "safe", "all")), "max_bytes": Param("int", minimum=1)},
            est=estimate(0.5, "image", "design estimate, not a live call: oxipng on one sticker-sized PNG"),
            guidance=("Makes a PNG smaller without changing one pixel, with oxipng (MIT, through pyoxipng): it tries filters, "
                      "bit depths, palettes and deflate settings and keeps the smallest file. Writes out/shrunk.png and "
                      "out/shrunk.json (the bytes before and after, the saved share, and under_limit against max_bytes when "
                      "given). The call decodes the source and the result to RGBA and refuses the result unless every value "
                      "is equal; a result that is not smaller keeps the source's bytes. level 0 to 6 (default 4: slower "
                      "levels save a little more); strip none, safe (the default: metadata goes, colour chunks stay) or all. "
                      "Best for sticker, emoji and UI PNGs that must meet a platform's byte limit unchanged. Not for a "
                      "smaller look with fewer colours: use image.dither or image.palette_lut; not for GIF or video: use "
                      "media.transcode.")),
    cpu_row("image.camera_pose", model_output=NO_MODEL, image_label=("poselib", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300,
            default_wall=120, max_files=1, command=_ops_tools("camera_pose_command"), encodes=False,
            declared=("out/pose.json",),
            params={"points": Param("input", required=True), "max_error": Param("float", minimum=0.1, maximum=50),
                    "ransac_px": Param("float", minimum=0.5, maximum=50)},
            est=estimate(0.2, "image", "design estimate, not a live call: PoseLib on tens of points"),
            guidance=("Finds where a camera stood from four or more points whose scene places are known, with PoseLib's "
                      "LO-RANSAC absolute pose solver (BSD-3-Clause). points is a JSON file: camera {model PINHOLE "
                      "(fx, fy, cx, cy) or SIMPLE_PINHOLE (f, cx, cy), width, height}, points2d [[x, y]...] in pixels and "
                      "points3d [[x, y, z]...] in metres. Writes out/pose.json: rotation, translation and camera centre "
                      "(x_camera = rotation @ x_scene + translation, +z forward, y down), the quaternion, the inliers, the "
                      "outliers by index and the reprojection error in pixels, measured by projecting every point again. "
                      "Refused when fewer than four points agree within ransac_px (default 4) or the inliers' median error "
                      "is over max_error (default 2). Best for a camera on one hard plate from surveyed marks (a box of "
                      "known size, tracking markers, a floor grid) before a 3D insert, or for checking a solved frame. "
                      "Not for a whole moving shot: use video.camera_solve; not for a flat screen or sign insert: use "
                      "image.perspective.")),
    # An agent looks at many pictures at once: a script's first frames, or a rejected frame beside its redraw.
    cpu_row("image.sheet", model_output=NO_MODEL, state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=2, command=_ops_tools("image_sheet_command"),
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
    cpu_row("image.edit", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=2, command=_ops_tools("image_edit_command"),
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
    cpu_row("image.pixel_clean", model_output=NO_MODEL, image_label=("pixelclean", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=PIXEL_FRAMES_MAX + 2, command=_ops_tools("pixel_clean_command"),
            params={"frames": Param("argv", required=True), "mode": Param("enum", choices=("recover", "convert")),
                    "colors": Param("int", minimum=2, maximum=256), "palette": Param("argv"),
                    "cells": Param("int", minimum=8, maximum=512)},
            est=estimate(1.4, "image", "estimate from the 10 Dec 2026 bake-off, not a live call: on one Google t2d core "
                         "worker/pixel_clean.mjs's median was 1.39 s a generated picture, p90 3.7 s"),
            guidance=("Turns a picture into clean pixel art with @xprite/pixelate (MIT), on CPU. frames names 1 to "
                      f"{PIXEL_FRAMES_MAX} pictures of one size (PNG, JPEG, WebP, BMP, GIF or TIFF), in order. mode recover "
                      "(default) is for what an image model drew as pixel art: it finds the grid the model drew on, "
                      "uneven cells included, and gives the art at 1x, one colour a cell, its stray colours merged. mode "
                      "convert pixelates any picture at cells columns (default 64; rows by the shape). colors (2 to 256) "
                      "asks that many colours; palette names the colours to use (#rrggbb each); otherwise recover merges "
                      "near colours and convert keeps 16. Every frame shares one grid and one palette, so frames of an "
                      "animation stay steady: recover takes the grid most frames agree on, and refuses the call "
                      "PIXEL_GRID_UNRELIABLE when no grid has more than half of them, or none is pixel art at all (use "
                      "convert for those). Writes out/pixel.png for one frame, out/frames/0001.png and on for more, "
                      "out/preview.png (the first frame scaled up whole, about 512 px a side) and out/pixel.json (the "
                      "size in cells, the palette, the grid and each frame's own reading). Scale up with image.edit's "
                      "nearest neighbour; never smooth pixel art.")),
    cpu_row("image.dither", model_output=NO_MODEL, image_label=("dither", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=PIXEL_FRAMES_MAX + 1, command=_ops_tools("image_dither_command"),
            params={"frames": Param("argv", required=True), "palette": Param("argv"),
                    "method": Param("enum", choices=("bayer4", "bayer2", "bayer8", "halftone", "floyd_steinberg", "none")),
                    "strength": Param("float", minimum=0, maximum=1), "cell": Param("int", minimum=3, maximum=32),
                    "scale": Param("int", minimum=1, maximum=16), "allow_flicker": Param("bool")},
            est=estimate(0.5, "image", "design estimate, not a live call: one numpy nearest-colour pass a 1080p frame"),
            guidance=("Reduces pictures to a palette with a named dither, in numpy and Pillow on CPU. frames names 1 to "
                      f"{PIXEL_FRAMES_MAX} pictures of one size (PNG, JPEG, WebP, BMP, GIF or TIFF), in order; palette "
                      "lists 2 to 64 colours (#rrggbb each; default black and white). method: bayer4 (default), "
                      "bayer2 and bayer8 are ordered dithers on a 4, 2 or 8 px matrix; halftone is a clustered dot, "
                      "one round dot every cell px (default 6) whose size is the tone, the print look; "
                      "floyd_steinberg diffuses each pixel's error to its neighbours, the finest grain on a still; "
                      "none takes the nearest palette colour and nothing else, for flat posterised colour. The "
                      "ordered methods and halftone keep their pattern fixed to the pixel grid, so the frames of an "
                      "animation stay steady; floyd_steinberg shimmers from frame to frame and is refused for more "
                      "than one frame unless allow_flicker is true. An ordered pixel is a mix of its two nearest "
                      "palette colours only, so a colour that is on the palette stays flat. strength (0 to 1, default "
                      "1) is how much of the pattern is used: at 0 every pixel takes its nearest colour. scale (default 1) shrinks the "
                      "picture by that whole number first and enlarges it again with nearest neighbour, so each "
                      "dither dot is scale px wide: on video, use the scale at which the dots survive the encode "
                      "(3 or more at 1080p). Alpha is kept as on or off at one half. Writes out/dither.png for one "
                      "frame, out/frames/0001.png and on for more, and out/dither.json (the method, the palette, the "
                      "colours used). For video, take frames with video.frames and join the results with ffmpeg.run; "
                      "for pixel art from a generated picture use image.pixel_clean first.")),
    # Game art leaves as one atlas and the data file an engine reads (Pillow; worker/picture_tools.py).
    cpu_row("image.palette_lut", model_output=NO_MODEL, image_label=("palettelut", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=180, max_files=4, command=_ops_tools("palette_lut_command"), encodes=True,
            params={"palette": Param("argv"), "reference": Param("input"), "colors": Param("int", minimum=2, maximum=64),
                    "mode": Param("enum", choices=("smooth", "nearest")), "softness": Param("float", minimum=0.1, maximum=4),
                    "preserve_luma": Param("float", minimum=0, maximum=1), "size": Param("enum", choices=(17, 33, 65)),
                    "apply": Param("input"), "crf": Param("int", minimum=0, maximum=51)},
            est=estimate(3, "call", "design estimate, not a live call: one numpy pass over a 33-point lattice, a swatch, "
                         "and one picture; a clip adds an FFmpeg lut3d encode at about real time at 1080p"),
            guidance=("Builds one LUT that maps any picture onto a palette, so every shot of a film can be locked to "
                      "the same colours, in numpy on CPU with no trained weights. palette lists 2 to 64 colours "
                      "(#rrggbb each), or reference names a picture to take colors of them from (default 8, by "
                      "median cut). mode smooth (default) mixes the nearest palette colours in Oklab, so gradients "
                      "stay gradients and a colour already on the palette keeps itself; softness (default 1) widens "
                      "or narrows the mix. mode nearest gives every colour its one nearest palette colour: flat "
                      "posterised colour for pixel art, and banding on photographs; read such a cube with nearest "
                      "interpolation (lut3d interp=nearest, as apply does), or every step gains in-between colours. preserve_luma (0 to 1, default "
                      "0) moves lightness back toward the input's, which keeps shading readable and takes colours "
                      "off the palette. Writes out/palette.cube (size 33 by default, or 17 or 65; for FFmpeg lut3d, "
                      "DaVinci Resolve or any editor), out/swatch.png (hue and grey ramps before and after, over the "
                      "palette's chips, to look at) and out/lut.json: the palette, grey_order_kept (false means a "
                      "darker grey came out lighter than a lighter one: reorder or add a neutral), and the palette "
                      "colours no input reaches. apply names a picture (out/applied.png, with the share of its "
                      "pixels on the palette and each colour's use) or a clip (out/applied.mp4, sound copied, not "
                      "measured). A LUT cannot dither: run image.dither after it for patterned tone. Quantise "
                      "last, after blur and anti-aliasing.")),
    cpu_row("sprite.pack", model_output=NO_MODEL, image_label=("spritepack", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            default_wall=120, max_files=3, command=_ops_tools("sprite_pack_command"),
            declared=("out/atlas.png", "out/atlas.json", "out/pack.json"),
            params={"frames": Param("argv", required=True), "max_size": Param("int", minimum=64, maximum=8192),
                    "padding": Param("int", minimum=0, maximum=16), "extrude": Param("int", minimum=0, maximum=8),
                    "trim": Param("bool"), "power_of_two": Param("bool"),
                    "format": Param("enum", choices=("json_hash", "json_array"))},
            est=estimate(0.02, "image", "design estimate, not a live call: Pillow decodes, trims and pastes each picture"),
            guidance=("Packs 1 to 512 pictures (PNG, WebP, GIF, BMP or TIFF with alpha; JPEG has none) into one sprite "
                      "atlas, out/atlas.png, with out/atlas.json, the frame data in the TexturePacker JSON layout "
                      "that Phaser, PixiJS and Godot importers read: format json_hash (default, frames keyed by "
                      "name) or json_array. A frame's name is its input's name as given, so walk/0001.png groups an "
                      "animation; each frame carries frame, trimmed, spriteSourceSize and sourceSize, never rotated. "
                      "trim (default true) cuts each picture to its opaque box and records the offset: turn it off "
                      "for tiles, which must keep their size. Pictures whose pixels are identical share one place. "
                      "extrude (default 1) repeats each picture's edge that many pixels outward so a sprite never "
                      "shows its neighbour's colour at its border, and padding (default 1) leaves clear pixels after "
                      "that. The atlas is one page, as small as shelves of the pictures allow up to max_size "
                      "(default 2048) a side; power_of_two rounds each side up. Pictures that do not fit one page "
                      "fail the call, saying the size they need. Every frame is read back out of the finished atlas "
                      "and compared with its picture before anything is written; out/pack.json gives the size, the "
                      "share filled and how many frames share a place. Pixel art goes through image.pixel_clean "
                      "first, at 1x.")),
    cpu_row("font.bitmap", model_output=NO_MODEL, image_label=("gameassets", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            default_wall=120, max_files=3, command=_ops_tools("font_bitmap_command"),
            declared=("out/font.fnt", "out/font.png", "out/font.json"),
            params={"font": Param("input", required=True), "size": Param("int", minimum=6, maximum=256),
                    "chars": Param("argv"), "padding": Param("int", minimum=0, maximum=8),
                    "max_size": Param("int", minimum=64, maximum=4096), "kerning": Param("bool")},
            est=estimate(0.5, "call", "design estimate, not a live call: FreeType draws each glyph through Pillow"),
            guidance=("A bitmap font from a TrueType or OpenType font, in the AngelCode BMFont text layout that "
                      "Godot, Phaser, PixiJS, libGDX and Unity's TextMesh importers read: out/font.fnt beside one "
                      "page, out/font.png (white glyphs, coverage in alpha). font is the .ttf, .otf or .ttc; size "
                      "the pixel size (default 32); chars lists strings whose characters the font carries (default "
                      "printable ASCII). Each glyph is drawn by FreeType at that size, laid on shelves of a "
                      "power-of-two page up to max_size (default 2048), and read back out of the finished page "
                      "before anything is written. A character the font has no glyph for is listed in "
                      "out/font.json's missing and left out, never written as the font's box. kerning (default "
                      "true) writes the pairs FreeType's advance gives among the first 128 characters. Pixel fonts "
                      "keep their grid at a size that is a whole multiple of their design size.")),
    cpu_row("font.msdf", model_output=NO_MODEL, image_label=("msdf", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            default_wall=120, max_files=3, command=_ops_tools("msdf_command"),
            declared=("out/font.fnt", "out/font.png", "out/font.json"),
            params={"font": Param("input", required=True), "size": Param("int", minimum=8, maximum=128),
                    "chars": Param("argv"), "pxrange": Param("int", minimum=2, maximum=16),
                    "field": Param("enum", choices=("msdf", "mtsdf")), "max_size": Param("int", minimum=64, maximum=4096)},
            est=estimate(1.0, "call", "design estimate, not a live call: msdfgen draws one glyph a process, a few ms each"),
            guidance=("A distance-field font from a TrueType or OpenType font with msdfgen (MIT): each glyph is a "
                      "multi-channel signed distance field, so a shader draws its edges and corners sharp at any "
                      "scale from one small page. Writes out/font.png (the fields on one power-of-two page), "
                      "out/font.fnt in the AngelCode BMFont text layout with its distanceField line (fieldType, "
                      "distanceRange), which PixiJS's and three-bmfont-text's MSDF loaders read, and out/font.json. "
                      "font is the .ttf, .otf or .ttc (face 0); size the pixels per em of the field (default 32; "
                      "24 to 48 covers most titles); chars lists strings whose characters the font carries (default "
                      "printable ASCII); pxrange the field's width in pixels (default 4; the shader's screen range "
                      "must stay at or above 1, so a field drawn smaller than about a quarter of its size breaks "
                      "up); field msdf (RGB) or mtsdf (RGB plus a true distance in alpha, for outlines, glows and "
                      "shadows). Every glyph is drawn back from its own field at four times its size and compared "
                      "with FreeType's drawing at that size: out/font.json gives each glyph's overlap (intersection "
                      "over union), the lowest and the mean, and a glyph below 0.75 fails the call. A character the "
                      "font lacks is listed as missing and left out. No kerning pairs are written. Best for titles, "
                      "logos set in a font, and web or game text that scales or moves in a shader. Not for plain "
                      "pixel text at one size: use font.bitmap; not for laying out or animating outlines in a "
                      "page: use the vendored opentype.js.")),
    cpu_row("sprite.tilemap", model_output=NO_MODEL, image_label=("gameassets", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT,
            wall=600, default_wall=120, max_files=4, command=_ops_tools("sprite_tilemap_command"),
            declared=("out/map.tmj", "out/tileset.png", "out/preview.png", "out/tilemap.json"),
            params={"map": Param("input", required=True), "tiles": Param("argv", required=True),
                    "orientation": Param("enum", choices=("orthogonal", "isometric"))},
            est=estimate(0.5, "call", "design estimate, not a live call: Pillow lays the tiles and draws the preview"),
            guidance=("A tile map in Tiled's JSON map layout (out/map.tmj, format 1.10, its tileset embedded), "
                      "which Tiled, Godot's and Phaser's Tiled importers and LDtk's importer read, with the tiles "
                      "laid on one grid, out/tileset.png, and a drawn out/preview.png. tiles lists 1 to 1024 tile "
                      "pictures of one size, in tile-id order. map is a .json input: {legend: {character: tile "
                      "picture}, layers: [{name, rows: [text, ...]}], orientation?, cell?: [w, h]}; '.' or a space "
                      "is an empty cell. orientation orthogonal (default) or isometric (a diamond grid whose cell "
                      "defaults to the tile's width and half of it); a tile taller than its cell stands on the "
                      "cell's bottom edge, as Tiled draws it. A character the legend lacks, or a legend entry that "
                      "names no tile, fails the call with where it is. out/tilemap.json gives the cells, the tiles "
                      "placed and the tiles never used. Make the tiles with sprite.pack's frames or image.pixel_clean "
                      "first; this writes the map, not the art.")),
    cpu_row("sprite.slices", model_output=NO_MODEL, image_label=("gameassets", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT,
            wall=600, default_wall=120, max_files=3, command=_ops_tools("sprite_slices_command"),
            declared=("out/slices.png", "out/preview.png", "out/slices.json"),
            params={"model": Param("input", required=True), "scale": Param("int", minimum=1, maximum=16),
                    "angle": Param("float", minimum=-360, maximum=360), "spacing": Param("int", minimum=0, maximum=64)},
            est=estimate(0.5, "call", "design estimate, not a live call: one picture per height of the model"),
            guidance=("Sprite-stack slices from a MagicaVoxel .vox model (its first model and its palette, up to "
                      "256 voxels a side): one picture per height, bottom first, side by side on out/slices.png, the "
                      "strip a sprite-stacking renderer draws upward one pixel a layer. scale (default 1) makes each "
                      "voxel that many pixels, nearest only. out/preview.png stacks the slices turned by angle "
                      "(default 30 degrees) and spacing pixels apart (default the scale) to show the look. Every "
                      "voxel is counted back out of the slices before anything is written; out/slices.json gives the "
                      "model's size, the slice size and the order. A .vox saved with no palette chunk is refused: "
                      "save it again from MagicaVoxel.")),
    cpu_row("model.bake", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=3600, default_wall=900, max_files=6,
            command=_ops_tools("model_bake_command"), encodes=False,
            params={"high": Param("input", required=True), "low": Param("input"),
                    "target_faces": Param("int", minimum=100, maximum=200000),
                    "normal": Param("bool"), "ao": Param("bool"), "diffuse": Param("bool"),
                    "size": Param("int", minimum=256, maximum=8192), "samples": Param("int", minimum=1, maximum=1024),
                    "cage_extrusion": Param("float", minimum=0, maximum=1), "margin": Param("int", minimum=0, maximum=64)},
            est=estimate(240, "call", "design estimate: Blender's start, QuadriFlow on a model of some hundred "
                         "thousand faces, and Cycles CPU bakes of a 2048 px normal and AO map; not yet measured"),
            guidance=("Bakes a high model's detail onto a low one in the image's Blender, Cycles on the CPU "
                      "(worker/blender_bake.py): a tangent-space normal map (normal, default true), ambient "
                      "occlusion (ao, default true) and the base colour (diffuse, default false), each "
                      "out/<map>.png at size px square (default 2048), with out/<name>_baked.blend and .glb, the low "
                      "model alone. high and low are .blend, .glb, .gltf, .fbx or .obj, one mesh each. With no low, "
                      "the high model is retopologised here by QuadriFlow (in Blender) to about target_faces quads "
                      "(default 4000) and unwrapped by Smart UV Project; a low model without UVs is unwrapped the "
                      "same way. Rays leave the low surface cage_extrusion metres outward (default 0.02). Checked "
                      "before anything is written, each under its own name in out/report.json: UV_OVERLAP (the "
                      "low UV faces cover more than the square), BAKE_MISSED (a map leaves more than 5% of the UV "
                      "area unwritten: raise cage_extrusion), BAKE_NORMALS (the normal map's mean blue under 0.7: "
                      "normals face inward or the cage crosses the surface) and RETOPO_FAILED. Hand-painted looks "
                      "repaint the diffuse or AO map with image.paint and put it back on the material.")),
    cpu_row("procgen.room", model_output=NO_MODEL, image_label=("procgen", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=3, command=_ops_tools("scene_room_command"),
            declared=('out/room.glb', 'out/room.json'),
            params={"plan": Param("input", required=True)},
            est=estimate(1, "call", "design estimate, not a live call: numpy builds the boxes and writes the GLB"),
            guidance=("A parametric room as a GLB (out/room.glb, metres, Y up, vertex colours, our own glTF writer) from "
                      "plan, a .json input: outline (3 to 64 floor corners [x, z]), height (default 2.7), thickness "
                      "(default 0.15), openings [{wall, kind: door or window, at (metres along wall i, corner i to i+1, to "
                      "the opening's centre), width, bottom?, top?}], cabinets [{at: [x, z], size: [w, d, h], yaw?}], "
                      "ceiling (default true), wall_colour, floor_colour. Walls are cut around each opening; the floor is "
                      "the outline ear-clipped. An opening that runs past its wall's end or overlaps another, or names a "
                      "wall that is not there, fails the call with where it is. out/room.json gives the floor area, "
                      "openings and triangles. Furnish it from the library and light and draw it with blender.render; the "
                      "floor-plan view comes from blender.lineart_svg.")),
    cpu_row("procgen.terrain", model_output=NO_MODEL, image_label=("procgen", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=5, command=_ops_tools("scene_terrain_command"),
            **_files(('out/terrain.glb', 'out/height.png', 'out/scatter.json', 'out/terrain.json', 'out/drape.png'),
                     {"out/drape.png": lambda p: p.get("imagery")}),
            params={"cells": Param("int", minimum=16, maximum=512), "size_m": Param("float", minimum=1, maximum=100000), "height_m": Param("float", minimum=0, maximum=10000), "seed": Param("int", minimum=0, maximum=2**31 - 1), "octaves": Param("int", minimum=1, maximum=10), "erosion": Param("int", minimum=0, maximum=200), "talus": Param("float", minimum=0, maximum=5), "trees": Param("int", minimum=0, maximum=5000), "rocks": Param("int", minimum=0, maximum=5000), "spacing_m": Param("float", minimum=0, maximum=1000), "max_slope_deg": Param("float", minimum=0, maximum=90),
                    "dem": Param("input"), "imagery": Param("input"), "points": Param("input"),
                    "encoding": Param("enum", choices=("terrarium", "terrain-rgb")), "zoom": Param("int", minimum=0, maximum=24),
                    "bbox": Param("numbers", minimum=-1e8, maximum=1e8, max_items=4), "exaggeration": Param("float", minimum=0.01, maximum=100)},
            est=estimate(10, "call", "design estimate, not a live call: fractal noise, erosion rounds over 128 by 128 cells and the scatter darts; a supplied GeoTIFF or tiles cost their decode, about a second a 4,000 by 4,000 Deflate raster"),
            guidance=("A landscape as a GLB (out/terrain.glb), generated or read from supplied map data. Generated: fractal "
                      "value noise (octaves, default 6) on cells by cells (default 128) over size_m (default 200) with "
                      "height_m of relief (default 40), worn by erosion rounds (default 20) of stream-power incision, water "
                      "gathered downhill cell by cell, and talus slumping where a slope passes talus (rise over run, default "
                      "0.8). Ground is coloured by height and slope. trees (default 200) and rocks (default 60) are scattered "
                      "by Poisson-disc darts spacing_m apart (default 4) on slopes under max_slope_deg (default 30 for trees, "
                      "60 for rocks), low-poly, and their places written to out/scatter.json so blender.render can put "
                      "library models there instead. seed fixes everything. "
                      "Supplied (dem): real elevation instead of noise, from a GeoTIFF (.tif: classic or BigTIFF, strips or "
                      "tiles, none, LZW, Deflate or PackBits, predictors 2 and 3, 8 to 64 bit samples, its GeoKeys and GDAL "
                      "no-data) or from elevation tiles the call brings (.mbtiles, or a .zip of z/x/y.png; encoding "
                      "terrarium or terrain-rgb, else the MBTiles metadata's own; zoom, default the deepest; a mosaic must "
                      "be a whole rectangle). The render machine's network is closed, so a tile service is never fetched: "
                      "export the tiles first and pass the file. bbox [west, south, east, north] crops (degrees when the "
                      "CRS converts, else the file's own units) and only the crossing chunks are decoded; at most 8,192 by "
                      "8,192 pixels a read. The raster is resampled to cells (default 256) on its longer side at true ground "
                      "scale (metres; Web Mercator shrunk by the cosine of latitude, degrees by the local metres a degree) "
                      "with heights times exaggeration (default 1); erosion and scatter default to none. imagery (a GeoTIFF "
                      "or image tiles) drapes its colours on the ground's vertices and writes out/drape.png, laid through "
                      "longitude and latitude when its CRS differs. points (.json: pins [{name, lon, lat} or {name, x, y}] "
                      "and route [[lon, lat], ...]) are set on the ground: each pin at its sampled elevation, the route one "
                      "point a pixel, in out/scatter.json, so measure.visual can check they land where planned. Longitude "
                      "and latitude convert for geographic CRSs, EPSG:3857 and UTM; any other CRS reads in its own "
                      "coordinates. out/terrain.json gives geo: the CRS, the transform, native and longitude-latitude "
                      "bounds, the elevation range, the no-data share, and the scene frame (origin, metres a unit, north is "
                      "-Z), so anything placed later lands on the same ground. out/height.png is the heightfield, 16-bit. "
                      "Best for a map story, a terrain flythrough or a route on real ground. Not for a dataset that is not "
                      "a map (a NetCDF, HDF5 or DICOM volume): use data.read.")),
    cpu_row("procgen.blocks", model_output=NO_MODEL, image_label=("procgen", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=3, command=_ops_tools("scene_blocks_command"),
            declared=('out/blocks.glb', 'out/blocks.json'),
            params={"grid": Param("input", required=True)},
            est=estimate(1, "call", "design estimate, not a live call: numpy keeps the visible cube faces"),
            guidance=("Stacked blocks as a GLB (out/blocks.glb) from grid, a .json input: rows (strings, one character a "
                      "cell: a height 0 to 9 or a to z for 10 to 35, '.' for none), cell (metres a block, default 1), "
                      "colour (the sides, default #c8a26b), top_colour (each column's top block, default #b04a3a) and "
                      "palette ({level: colour}). Only faces that can be seen are kept, shaded by side, so an isometric "
                      "diorama, a block city, a building kit or an isometric icon reads at once in an orthographic "
                      "blender.render. out/blocks.json gives the blocks, the footprint and the faces kept.")),
    cpu_row("measure.grain", model_output=NO_MODEL, image_label=("looktools", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=1, command=_ops_tools("measure_grain_command"),
            declared=('out/grain.json',),
            params={"video": Param("input", required=True), "frames": Param("int", minimum=2, maximum=240)},
            est=estimate(5, "call", "design estimate, not a live call: FFmpeg decodes about a hundred grey frames and numpy measures them"),
            guidance=("Measures film grain and gate weave from footage (a clip, or a still for grain alone), to "
                      "out/grain.json. FFmpeg reads up to frames grey frames (default 96) at up to 960 px wide. Grain is "
                      "the frame less its own blur: its spread in 8-bit levels by quarter of the brightness range and "
                      "overall (grain_std), and its size (grain_size_px, the lag where the grain stops matching itself). "
                      "Gate weave is the frame-to-frame shift by FFT cross-correlation less its 9-frame average, so a pan is "
                      "not weave: its spread in pixels, x and y (weave_rms_px), and the period of its strongest swing in "
                      "frames. Match a render to a plate: set image.film_look's grain and grain_size so measure.grain on "
                      "the render reads what it read on the plate, and shake the render by the weave with ffmpeg.run.")),
    cpu_row("image.streamlines", model_output=NO_MODEL, image_label=("looktools", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=3, command=_ops_tools("image_streamlines_command"),
            declared=('out/lines.svg', 'out/lines.png', 'out/lines.json'),
            params={"image": Param("input", required=True), "field": Param("input"), "spacing": Param("float", minimum=1, maximum=100), "layers": Param("int", minimum=1, maximum=6), "smooth": Param("float", minimum=0.5, maximum=50), "max_length": Param("int", minimum=4, maximum=5000), "seed": Param("int", minimum=0, maximum=2**31 - 1)},
            est=estimate(5, "call", "design estimate, not a live call: numpy traces a few thousand lines step by step"),
            guidance=("Hatching that follows a direction field, to out/lines.svg (polylines for a plotter or an engraving "
                      "look), out/lines.png and out/lines.json. With no field the lines run along the picture's isophotes, "
                      "across its smoothed brightness gradient (smooth, default 4 px), so on a shaded render they wrap "
                      "round the form; field is an .npz holding u and v (a flow or velocity field, frames first or one "
                      "frame, any size) and the lines follow the flow, streamlines. Darker tones get more layers (default "
                      "3), each denser: spacing (default 6 px) is the first layer's gap between lines. Lines stop at their "
                      "layer's tone and before touching another line. seed fixes the seeds. For straight tone hatching use "
                      "image.hatch; for a 3D scene's contours add blender.lineart_svg.")),
    cpu_row("image.torn_edge", model_output=NO_MODEL, image_label=("looktools", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=3, command=_ops_tools("image_torn_edge_command"),
            declared=('out/torn.png', 'out/torn.json'),
            params={"image": Param("input", required=True), "rim": Param("int", minimum=0, maximum=64), "roughness": Param("float", minimum=0, maximum=2), "shadow": Param("int", minimum=0, maximum=64), "seed": Param("int", minimum=0, maximum=2**31 - 1)},
            est=estimate(1, "call", "design estimate, not a live call: Pillow and numpy noise"),
            guidance=("A torn-paper cut-out of a picture's opaque shape (its alpha; image.remove_background makes one), to "
                      "out/torn.png: a white paper rim rim px wide (default 6) whose edge is torn by fractal noise "
                      "(roughness, default 0.6), with paper fibre in it and a soft drop shadow shadow px down (default 8). "
                      "The picture keeps its own pixels inside the tear. out/torn.json gives the margin added on every side "
                      "and the share of the art kept. For paper-collage and stop-motion explainers: tear each piece once "
                      "and move the pieces, never re-tear per frame.")),
    cpu_row("image.qrcode", model_output=NO_MODEL, image_label=("qrcode", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=0, command=_ops_tools("image_qrcode_command"),
            params={"texts": Param("argv", required=True), "error": Param("enum", choices=("L", "M", "Q", "H")),
                    "box": Param("int", minimum=1, maximum=64), "border": Param("int", minimum=0, maximum=16),
                    "version": Param("int", minimum=1, maximum=40),
                    "dark": Param("numbers", minimum=0, maximum=255, max_items=3),
                    "light": Param("numbers", minimum=0, maximum=255, max_items=3)},
            est=estimate(1, "call", "design estimate, not a live call: python-qrcode in pure Python and one Pillow read"),
            guidance=("QR codes, one for each string of texts (1 to 256: links, card ids, a label's lot numbers; at most "
                      "2,953 bytes each), drawn with python-qrcode (lincolnloop, BSD-3-Clause) to out/qr/0001.png ... "
                      "(box px a module, default 10, and a quiet zone of border modules, default 4: keep 4 for print) and "
                      "out/qr/0001.svg ... (one path each, for print and layout), numbered in the order of texts. error is the correction level: L 7 %, M 15 % (default), Q 25 %, H 30 % (use H when a logo "
                      "or wear will cover part of it). version (1 to 40) fixes the size; left out, the smallest that "
                      "fits. dark and light are [r, g, b] (default black on white), dark at least 100 luma levels darker. "
                      "Each saved PNG is read back module by module before the call ends: out/qr.json gives, per code, "
                      "version, modules, size_px and modules_wrong (0, or the call fails). Best for a scannable code on a card, a label, packaging or an "
                      "end card. Not for a code that must look like art or carry a picture: draw over the SVG with "
                      "image.edit and test it with a reader, or for barcodes such as EAN or Code 128: no operation draws "
                      "those yet.")),
    cpu_row("svg.morph", model_output=NO_MODEL, image_label=("svgmorph", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=2, command=_ops_tools("svg_morph_command"), encodes=True,
            declared=('out/',),
            params={"from": Param("input", required=True), "to": Param("input"),
                    "frames": Param("int", minimum=2, maximum=1200), "fps": Param("int", minimum=1, maximum=60),
                    "points": Param("int", minimum=32, maximum=4096), "ease": Param("enum", choices=("smooth", "linear")),
                    "width": Param("int", minimum=64, maximum=3840), "background": Param("id")},
            est=estimate(0.05, "frame", "design estimate, not a live call: NumPy moves a few thousand points and "
                         "Pillow fills them at 2x for each frame"),
            guidance=("Flattens SVG drawings and morphs one into another, on CPU with NumPy and Pillow. from (and to) "
                      "are .svg files: every path (arcs and curves too), rect, circle, ellipse, polygon, polyline and "
                      "line with a fill becomes straight-edged rings with every transform applied and its fill and "
                      "opacity resolved, written as out/flat_from.svg (and out/flat_to.svg): one even-odd M/L/Z path a "
                      "shape that any tool draws the same; strokes without a fill are counted and left out. With to, "
                      "shapes pair by area order, each ring is resampled to points (default 400) by arc length, wound "
                      "the same way and started where the two lie closest, so nothing twists; a shape with no partner "
                      "shrinks to its centre or grows from it. frames (default 24) at fps (default 24), ease smooth "
                      "(default) or linear, colours blended. Writes out/morph/NNNN.svg a frame, out/morph.mp4 (width "
                      "default 1080, background rrggbb without the hash or a colour name, default ffffff) and out/report.json (shapes, pairs, frames). Cut the "
                      "clip into an edit with video.transition or composite it over footage with ffmpeg.run.")),
    cpu_row("mesh.skin_transfer", model_output=NO_MODEL, image_label=("skintransfer", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT,
            wall=900, default_wall=180, max_files=2, command=_ops_tools("mesh_skin_transfer_command"),
            declared=("out/weights.json", "out/transfer.json"),
            params={"source": Param("input", required=True), "target": Param("input", required=True),
                    "distance": Param("float", minimum=0.001, maximum=0.5),
                    "angle_deg": Param("float", minimum=1, maximum=180),
                    "max_influences": Param("int", minimum=1, maximum=8),
                    "smooth_steps": Param("int", minimum=0, maximum=50),
                    "smooth_alpha": Param("float", minimum=0, maximum=1)},
            est=estimate(10, "call", "design estimate, not a live call: a closest-point search and one sparse solve "
                         "over a garment of about 20,000 vertices on one core"),
            guidance=("Copies a rigged body's skin weights onto clothing, hair cards or a prop worn on it, so it bends "
                      "with the rig: Robust Skin Weights Transfer via Weight Inpainting (Abdrashitov et al., SIGGRAPH "
                      "Asia 2023; its sample code, MIT, ported to NumPy and SciPy, worker/skin_transfer.py). Each "
                      "target vertex takes the weights at the closest point of the body when it lies within distance "
                      "(a share of the target's bounding-box diagonal, default 0.05) and its normal within angle_deg "
                      "(default 30); the rest (a skirt between the legs, a collar off the neck) are inpainted by the "
                      "smoothest weights that join the matched ones, then smoothed smooth_steps times (default 10, "
                      "smooth_alpha 0.2). Each vertex keeps max_influences (default 4) weights summing to one. "
                      "source and target are JSON (render.skin_mesh.v1): vertices [[x, y, z]...], triangle faces "
                      "[[i, j, k]...], and on the source groups {bone: [[vertex, weight]...]}, Blender's vertex "
                      "groups; both meshes in the same place and scale (posed together). From Blender, write each "
                      "with {\"vertices\": [list(v.co) for v in me.vertices], \"faces\": [list(t.vertices) for t in "
                      "me.loop_triangles], \"groups\": {g.name: [[v.index, e.weight] for v in me.vertices for e in "
                      "v.groups if e.group == g.index] for g in obj.vertex_groups}} after me.calc_loop_triangles(), "
                      "so vertex indices are Blender's; apply out/weights.json's groups back with "
                      "obj.vertex_groups.new(name=bone).add([i], w, 'REPLACE') and an Armature modifier. "
                      "out/transfer.json measures it: matched, inpainted and smoothed counts, max_sum_error, "
                      "negatives_clamped and max_edge_jump (the largest weight change across one edge; near 2 is a "
                      "tear). A part of the target that touches the body nowhere keeps its closest weights and is "
                      "counted (parts_without_match). Fails when no vertex matches (meshes apart or scaled "
                      "differently). Best for fitting garments, armour and accessories to a character from "
                      "human.build or rig.build before a cloth or animation pass. Not for building a rig (rig.build) "
                      "or for a body whose weights are wrong: it copies what the source holds.")),
    cpu_row("puppet.export", model_output=NO_MODEL, image_label=("puppetexport", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=4, command=_ops_tools("puppet_export_command"),
            declared=('out/',),
            params={"rig": Param("input", required=True), "curves": Param("input"), "format": Param("enum", choices=("dragonbones", "lottie")), "frames": Param("int", minimum=1, maximum=100000)},
            est=estimate(1, "call", "design estimate, not a live call: Pillow packs or embeds the part pictures"),
            guidance=("Exports a 2D cut-out puppet (puppet.render's rig, render.puppet_rig.v1, with every picture it names "
                      "among the call's inputs) and its keyed curves (.curves.jsonl rows {part, ch, f, v}) so a game engine "
                      "or a page plays it live. format dragonbones (default) writes out/skeleton_ske.json (DragonBones 5.5: "
                      "one bone a part at its pivot, rest rotation and scale, linear rotate, translate and scale timelines, "
                      "sprite keys as display swaps) with out/skeleton_tex.png and out/skeleton_tex.json, which the open "
                      "DragonBones runtimes for Pixi, Phaser, Cocos and Unity read. format lottie writes out/animation.json "
                      "(Bodymovin 5.7, every picture embedded, one image layer a part parented as the rig is), which "
                      "lottie.render and lottie-web play; sprite keys are listed as dropped there. frames is the shortest "
                      "length (default the last key). motion and face drivers are puppet.render's only: bake them to curves "
                      "first. out/export.json says what was written and dropped.")),
    cpu_row("liquid.surface", model_output=NO_MODEL, image_label=("liquidsurface", "v1"), state=FILES, cacheable=True, wall=3600,
            default_wall=600, max_files=601, command=_ops_tools("liquid_surface_command"),
            declared=("out/frames/", "out/liquid.json"),
            params={"particles": Param("input", required=True), "mode": Param("enum", choices=("surface", "voxels")),
                    "cell": Param("float", minimum=0.0005, maximum=10), "radius": Param("float", minimum=0.0005, maximum=50),
                    "iso": Param("float", minimum=0.01, maximum=100)},
            est=estimate(2, "frame", "design estimate, not a live call: a splat and marching cubes on a grid of about a "
                         "hundred cells a side per frame"),
            guidance=("Turns liquid particles into a mesh per frame for rendering, out/frames/<n>.obj (an OBJ sequence "
                      "Blender imports) with out/liquid.json (each frame's vertices, triangles and enclosed volume, so a "
                      "volume that drifts shows). particles is an .npz holding positions (frames x particles x 3, or "
                      "particles x 3; particles.batch and physics.run write this) or a .csv of x, y, z. mode surface "
                      "(default) splats each particle as a smooth bump of radius metres (default twice the cell) on a grid "
                      "of cell metres (default 0.02) and takes the iso level (default 0.5) with scikit-image's marching "
                      "cubes, one skin for the liquid; mode voxels fills each cell holding a particle and keeps the faces "
                      "that can be seen, the chunky voxel look. At most 256 cells a side: raise cell for a large tank. It "
                      "surfaces; it adds no surface tension the solver did not have.")),
    cpu_row("blender.lineart_svg", model_output=NO_MODEL, state=FILES, cacheable=True, wall=900, default_wall=180, max_files=2,
            command=_ops_tools("lineart_svg_command"), encodes=False,
            params={"blend": Param("input", required=True), "frame": Param("int", minimum=0, maximum=1_000_000),
                    "crease_deg": Param("float", minimum=0, maximum=180)},
            est=estimate(30, "call", "design estimate: Blender's start, the scene read, a Line Art bake of one frame "
                         "and the SVG export; not yet measured"),
            guidance=("A scene's visible lines as vectors, out/lines.svg, from the scene camera of blend (a .blend with a "
                      "camera) at frame (default the scene's current): Blender's own Line Art draws silhouettes, creases "
                      "sharper than crease_deg (default 140, Blender's crease angle), material borders and intersections "
                      "with hidden lines removed, bakes them into Grease Pencil and Blender's SVG exporter writes the "
                      "paths. No extension is needed (the Freestyle SVG Exporter is not used). out/report.json gives the "
                      "path count and the camera; NO_CAMERA, NO_MESHES and LINEART_EMPTY stop it under their names. For "
                      "plotters, architectural line drawings and engraving looks; add tone with image.hatch or "
                      "image.streamlines on a render of the same frame.")),
    cpu_row("blender.rigid_drop", model_output=NO_MODEL, state=FILES, cacheable=True, wall=1800, default_wall=300, max_files=3,
            command=_ops_tools("rigid_drop_command"), encodes=False,
            declared=("out/drop.glb", "out/tracks.json", "out/report.json"),
            params={"pieces": Param("argv", required=True), "frames": Param("int", minimum=2, maximum=1200),
                    "fps": Param("int", minimum=12, maximum=240), "drop": Param("float", minimum=0, maximum=50),
                    "friction": Param("float", minimum=0, maximum=1), "bounce": Param("float", minimum=0, maximum=1),
                    "density": Param("float", minimum=1, maximum=25000)},
            est=estimate(60, "call", "design estimate: Blender's start, the import, a Bullet rigid body world of "
                         "tens of pieces for 96 frames and the GLB export; not yet measured"),
            guidance=("Drops pieces onto a floor in Blender's rigid body world (Bullet): pieces are .obj, .glb, .gltf, "
                      ".fbx or .blend files (mesh.fracture's out/pieces/piece_NNN.obj), each mesh one convex-hull body "
                      "with its mass from its volume times density (default 2400 kg/m3, stone), lifted so the lowest "
                      "point is drop metres (default 0.5) above the floor, simulated for frames (default 96) at fps "
                      "(default 24) with friction (0.5) and bounce (0.1). Writes out/drop.glb (the pieces with their "
                      "fall baked to keyframes, no floor), out/tracks.json (each piece's mass and its position and "
                      "rotation every frame) and out/report.json: min_z_m (the lowest any point went; SANK stops the "
                      "call under 2 cm below the floor), final_speed_max_m_s and settled (every piece under 5 cm/s on "
                      "the last frame). Best for destruction and product shots where pieces fall, tumble and come "
                      "to rest, rendered in Blender. Not for measured physics with contacts and joints: use "
                      "physics.run; not for cloth: use cloth.drape.")),
    cpu_row("volume.vdb", model_output=NO_MODEL, image_label=("volumevdb", "v1"), state=FILES, cacheable=True, wall=1800, default_wall=300, max_files=242,
            command=_ops_tools("volume_vdb_command"), encodes=False,
            declared=("out/volume.blend", "out/report.json", "out/"),
            params={"grids": Param("input", required=True), "voxel_m": Param("float", required=True, minimum=1e-6, maximum=1e4),
                    "origin": Param("numbers", minimum=-1e6, maximum=1e6, max_items=3), "fps": Param("int", minimum=1, maximum=240),
                    "floor": Param("float", minimum=0, maximum=1e6)},
            est=estimate(10, "call", "estimate from a hosted proof, 21 Dec 2026: three frames of three 48-cube grids in 0.3 s after Blender's start; "
                         "larger grids not measured"),
            guidance=("Writes any solver's gas as OpenVDB for Blender: grids is a .npz whose array density is [x, y, z] or "
                      "[frame, x, y, z], with any others of the same shape beside it (temperature in kelvin, flame), voxel_m the "
                      "cell size and origin the grid's lowest corner [x, y, z] in metres (0 0 0). Values at or under floor (0) are "
                      "left empty. Writes out/volume_0001.vdb and on, one a frame (at most 240, 512 cubed cells each), each read back "
                      "and compared (VDB_READBACK stops the call), and out/volume.blend: the sequence as one Volume object with a "
                      "Principled Volume (density, temperature, flame as emission), a camera, a sun and a sky. Render it with "
                      "blender.render, blend volume.blend and every .vdb among the inputs in the same folder. out/report.json gives "
                      "each grid's min, max, sum and active_voxels a frame. NO_DENSITY, GRID_SHAPE, GRID_NOT_FINITE and "
                      "GRID_TOO_LARGE refuse by name.")),
    cpu_row("image.cutout", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("image_cutout_command"),
            params={"image": Param("input", required=True), "mask": Param("input", required=True),
                    "feather": Param("float", minimum=0, maximum=64), "invert": Param("bool")},
            est=estimate(1, "image"),
            guidance=("A simple cut-out: the image with a mask (white keeps) as its alpha, feathered by a blur radius in "
                      "pixels, to out/cutout.png. Masks come from image.remove_background or image.segment.")),

    # -- ML, on CPU at 32 GiB (BiRefNet general ran out of memory at 7.8 GiB on XL; 3XL carries it) ---------------
    cpu_row("image.remove_background", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=900, max_files=2, command=_ops_tools("remove_background_command"),
            warm=_model_state, params={"image": Param("input", required=True),
                    "model": Param("enum", choices=("birefnet-general", "birefnet-general-lite", "isnet-general-use", "u2net")),
                    "alpha_matting": Param("bool")},
            est=estimate(10, "image", "design estimate for BiRefNet general at 1024 px on 16 vCPU / 32 GiB (the "
                         "one-class study); lite and isnet are faster"),
            guidance=("Background removal with rembg: BiRefNet general (default, best edges), BiRefNet lite (faster), IS-Net "
                      "or U2-Net. Writes out/cutout.png (RGBA) and out/mask.png; alpha_matting refines hair and fur edges." + _ML_SESSION)),
    cpu_row("image.detect", model_output=MODEL_DATA, state=READS, cacheable=True, seats=SEATS_HEAVY, wall=900, default_wall=120, max_files=2, command=_ops_tools("detect_command"),
            warm=_model_state, params={"image": Param("input", required=True), "labels": Param("argv", required=True),
                    "box_threshold": Param("float", minimum=0.01, maximum=1),
                    "text_threshold": Param("float", minimum=0.01, maximum=1)},
            est=estimate(6, "image", "design estimate for Grounding DINO tiny on 16 vCPU"),
            guidance=("Text-prompted object detection with Grounding DINO tiny: labels are short phrases (\"a red car\"); "
                      "writes out/detections.json (boxes in pixels, scores, labels) and out/annotated.png." + _ML_SESSION)),
    cpu_row("image.segment", model_output=MODEL_DATA, state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=1200, max_files=33, command=_ops_tools("segment_command"),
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
    cpu_row("video.segment", model_output=MODEL_DATA, state=FILES, machines=MACHINE_ORDER, vram_gib=6, cacheable=True, wall=3600, max_files=17, command=_ops_tools("video_segment_command"), encodes=True,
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
    cpu_row("video.face_replace", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=600, max_files=7,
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
                      "lower max_frames or max_side for long 4K shots. "
                      "consent is the render.consent.v1 .json record: project, document (where the signed "
                      "permission is kept), disclosure, face_rights (the donor), target_rights (the person "
                      "replaced) and non_deceptive, each exactly true, and inputs, the sha256 of video and donor "
                      "(video and replacement when only the composite is rendered again) of this call. A call "
                      "without it is refused before any machine; a record that grants less, or was made for other "
                      "files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any "
                      "model loads, and the report keeps the record's hash.")),
    # One seat: the converter holds the whole take in memory (1.5 GiB for 45 s), and 300 s is extrapolated.
    cpu_row("audio.voice_convert", model_output=MODEL_MEDIA, withheld=NO_COPIED_VOICE, state=FILES, cacheable=True, seats=1, wall=900, default_wall=300, max_files=5,
            command=_ops_tools("voice_convert_command"),
            machines=MACHINE_ORDER, vram_gib=8, gpu_when=chatterbox,
            declared=_VOICE_FILES + ("out/speech.wav", "out/converted.mp4"), declares=_voice_outputs,
            params={"consent": Param("input", required=True), "source": Param("input", required=True), "target": Param("input", required=True),
                    "method": Param("enum", choices=("openvoice", "chatterbox")), "words": Param("input"),
                    "tau": Param("float", minimum=0, maximum=1), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)},
            est=measured(0.19, "input_second", "live 11-26 on 3XL (16 vCPU), the prototype module through "
                         "sandbox.run: 0.19 s an input second for a 45 s 48 kHz source and a 48 s reference, cold, "
                         "the model load included (8.6 s), peak 1.5 GiB; 0.13 s with the model already "
                         "loaded; sources over 45 s, stereo and other rates were not measured"),
            guidance=("For a real-person pack use method chatterbox on the hosted GPU. "
                      "Only that method also accepts Product's signed render.tracked_self.v1 attestation for "
                      "the verified account owner's own references. Convert Omni's original "
                      "speech in source (.mp4 or .wav) to target (8 to 30 s of one consenting speaker at 44.1 or "
                      "48 kHz). Send words, the exact script in a .txt file. Only for an unscripted take, omit words "
                      "to compare against the original transcript. Never stretch new speech onto the mouth. "
                      "ChatterboxVC and Resemble Enhance retain the original speech windows. Read out/report.json "
                      "for passed, speakerMatch (ECAPA on joined speech, minimum 0.60), wordsExact, lagFrames "
                      "against the source audio and fullBand. Check mouth sync on the picture separately. "
                      "out/converted.wav and out/speech.wav contain the 48 kHz take and joined speech. An MP4 "
                      "source also returns out/converted.mp4 with the original video. Use only passing takes. "
                      "For older WAV workflows only, the default method openvoice converts a performance with OpenVoice V2's "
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
                      "listening test, so listen before you use one. "
                      "consent is the render.consent.v1 .json record: project, document (where the signed "
                      "permission is kept), disclosure, voice_owner (the person whose voice is taken on), "
                      "performance_rights (the performer of the take) and non_deceptive, each exactly true, and "
                      "inputs, the sha256 of source and target of this call. A call without it is refused before "
                      "any machine; a record that grants less, or was made for other files, is refused "
                      "CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any model loads, and the "
                      "report keeps the record's hash.")),
    # Light seats: deep-filter and FFmpeg's filters run on a few hundred MB (418 MB peak for the process tree on a
    # 40 s take). The module holds the take in float32 a few times over, measures the delay on a window of at most
    # 2**21 samples, and refuses a take over ten minutes of stereo at 48 kHz (dialogue_clean.MAX_TOTAL_SAMPLES), so a
    # call stays near 2 GiB at most. Without deep-filter (arm64, most native hosts) the row stays listed: only method
    # deepfilternet3 is refused, NOT_IN_IMAGE.
    cpu_row("audio.clean", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=120, max_files=2,
            command=_ops_tools("clean_command"), declared=("out/cleaned.wav", "out/report.json"),
            params={"audio": Param("input", required=True),
                    "method": Param("enum", choices=("deepfilternet3", "ffmpeg_afftdn", "wpe")),
                    "wpe_taps": Param("int", minimum=1, maximum=40), "wpe_delay": Param("int", minimum=1, maximum=10),
                    "wpe_iterations": Param("int", minimum=1, maximum=10),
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
                      "rumble filter (default 70, 0 for none). "
                      "method wpe takes the room's late reverberation (echo, not noise) out of the take with weighted prediction erro"
                      "r (nara_wpe 0.0.11 by Paderborn University, MIT, in NumPy, no model) over a 32 ms Hann STFT, each channel on i"
                      "ts own: wpe_taps (default 10) frames of prediction, after wpe_delay (default 3) frames kept as the direct soun"
                      "d, wpe_iterations (default 3); a long room wants wpe_taps 20 to 30. Measured on a seeded synthetic room (RT60 0.6 s, 16 kHz, 6.5 s of "
                      "speech-like syllables): the late reverberation fell by 0.9 dB with the defaults and 1.8 dB with wpe_taps 30, "
                      "and the SI-SDR against the direct and early sound rose from 6.0 to 7.6 dB: one channel takes a little "
                      "of the room away, not all of it"
                      ". Clean the reverberation first, then the noise with a second call. Best for a take recorded i"
                      "n an echoing room. Not for steady noise or hum: use method deepfilternet3 or ffmpeg_afftdn. "
                      "bit_depth 16 (default), 24 or 32 (float). Keep the original take: the "
                      "cleaned one is a separate file, and a correction cleans only that take again. One call takes up "
                      "to ten minutes of stereo (twenty of mono) at 48 kHz; cut a longer take at its pauses. Measured "
                      "on one 40 s take with synthetic pink noise, hum and clicks 8 dB under the speech: deepfilternet3 "
                      "raised the waveform SNR from 11.9 to 17.5 dB and took the hum down by about 23 dB; ffmpeg_afftdn "
                      "lowered the waveform SNR (its high-pass shifts phase) and on a phase-blind measure gained under "
                      "1 dB (FFmpeg 8.0.1, not the image's 9.0.2). For a take longer than 200 s set wallS (limits.wall_s on the engine's own API) to about 0.6 times its length in seconds.")),
    cpu_row("audio.measure", model_output=NO_MODEL, state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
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
                      "high:2000-8000, air:8000-20000). It also writes spectrum: centroid_hz (where the energy sits: brightness), "
                      "flatness (0 a pure tone, towards 1 noise) and rolloff_85_hz (85 % of the energy lies below it).")),

    # -- over the image's tool groups (worker/media_match.py): two measures, depth and a filled hole ---------------------
    cpu_row("video.face_match", model_output=MODEL_DATA, state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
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
    cpu_row("face.readback", model_output=MODEL_DATA, state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=300, max_files=2,
            command=_ops_tools("face_readback_command"), encodes=False,
            params={"video": Param("input", required=True), "audio": Param("input"), "track": Param("input"),
                    "track_offset": Param("int", minimum=-100_000, maximum=100_000),
                    "max_frames": Param("int", minimum=24, maximum=1800), "transcript": Param("input"), "rest": Param("input")},
            est=estimate(0.6, "input_second", "design estimate: MediaPipe's Face Landmarker about 15 ms a frame on CPU, "
                         "24 frames a second of clip, plus the decode"),
            guidance=("Reads a rendered face back, the cheap check that a 3D or drawn face moves with its line: MediaPipe's "
                      "Face Landmarker (Apache-2.0), on CPU, one face. video is the render with the line's sound (or name "
                      "the line as audio); at most max_frames frames (default 600). Writes out/readback.json (the mouth's "
                      "opening, the sound's loudness and the landmarker's 52 ARKit-named blendshape scores, each frame) "
                      "and out/report.json: lip_sync {in_time, lag_frames, correlation}, where a positive lag means the mouth opens "
                      "after the sound and within 1 frame is the aim; the search goes 0.6 s each way, and where no shift fits "
                      "clearly lag_frames is null and why says not in time; with rest (a still or clip of the same face doing "
                      "nothing, framed the same), look gives how the inner brows, lids and mouth corners changed from it, "
                      "in percent of the eyes' width, and shows names those it can tell, or cannot_tell says so: a single blendshape "
                      "score near 0 is no proof that a look is missing; and, given track (face-layers' out/face_track.json; "
                      "track_offset is the track frame index of the video's first frame, default 0), r for each channel "
                      "the track moves, against its read-back score. A measure, not a verdict: the landmarker's scores "
                      "are its own estimate, so read r and the lag, not the values; a whisper measures low on any face. A "
                      "clip with no face is not refused: its report says no_face and gives no lag. Two measures do not lean on "
                      "loudness. onset_offset_frames is the median frames from a sound's start to the mouth's nearest "
                      "start of opening (positive: the mouth is late). transcript (audio.transcribe's transcript.json "
                      "for the line) adds closure {events, hits, hit_rate, median_offset_frames}: at each p, b and m "
                      "the words hold, found by English spelling, whether the lips closed within 2 frames. A hit rate "
                      "under 0.7 on a spoken line means the mouth is not following the words, and a whisper still "
                      "closes on p, b and m; the levels are first settings, not yet measured on filmed faces.")),
    cpu_row("blender.check", model_output=NO_MODEL, image_label=("scenefacts", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
            command=_ops_tools("blender_check_command"), encodes=False,
            declared=("out/facts.json", "out/metrics.json"),
            params={"blend": Param("input", required=True), "frame": Param("int", minimum=0, maximum=1_000_000)},
            est=estimate(4, "call", "design estimate: Blender's start, the file and its textures read, every mesh's "
                         "edges and triangles counted in numpy up to 3 million vertices; not yet measured"),
            guidance=("Reads a .blend's facts without rendering it, in the image's Blender (worker/blender_facts.py), "
                      "and judges them (worker/scene_facts.py). Writes out/facts.json (render.scene_facts.v1: the "
                      "scene, frame range, fps and engine; objects by type; each mesh's vertices, faces, scale, "
                      "dimensions, material slots, whether it is closed and the volume its faces enclose; materials, "
                      "the unused ones and the meshes with none; every image and linked library and whether its file "
                      "is there; the renderable meshes' world bounds; each camera's lens, sensor and clip; each "
                      "light's type and watts; the world's light) and out/metrics.json (studio.report.v1). Blockers: "
                      "missing_textures (an image neither packed nor on disk), missing_libraries, active_camera, "
                      "bounds (a vertex not finite or past 1e7 units). Warnings: unapplied_scale (any axis not 1, a "
                      "negative one named mirrored), flipped_normals (a closed mesh whose own faces enclose a negative volume), "
                      "no_material, lighting (no lights and a dark world). frame sets the scene's frame first. A "
                      "mesh's own data is read, without modifiers; meshes past 500,000 vertices, or past 3 million in "
                      "all, are listed unchecked. Every Blender session call carries the same facts in its run "
                      "record's metrics, so a scene edited by exec reports what it broke.")),
    cpu_row("cad.build", model_output=NO_MODEL, image_label=("cad", "v1"), state=DERIVED, wall=900, default_wall=180, max_files=5,
            command=_ops_tools("cad_build_command"), encodes=False,
            declared=("out/model.step", "out/model.stl", "out/preview.png", "out/facts.json", "out/metrics.json"),
            params={"script": Param("input", required=True),
                    "volume": Param("float", minimum=1e-9, maximum=1e18),
                    "volume_tolerance": Param("float", minimum=0, maximum=1),
                    "size": Param("numbers", minimum=0, maximum=1e9, max_items=3),
                    "size_tolerance": Param("float", minimum=0, maximum=1e6),
                    "solids": Param("int", minimum=1, maximum=100_000),
                    "view": Param("enum", choices=CAD_VIEWS),
                    "width": Param("int", minimum=64, maximum=4096), "height": Param("int", minimum=64, maximum=4096)},
            est=estimate(15, "call", "design estimate: the CAD interpreter's start (OCCT and VTK load in a few seconds), "
                         "the script's own build, the STEP and STL written and an F3D software render; not yet measured"),
            guidance=("A parametric CAD part from code: the call's Python script runs build123d (Apache-2.0) on the "
                      "OCCT kernel and binds result to what it made (a Part, Solid or Compound, a BuildPart, or a "
                      "list of shapes); units are millimetres. Writes out/model.step (the exact B-rep), out/model.stl "
                      "(its tessellation), out/preview.png (F3D, BSD-3-Clause, looking from view: iso by default, "
                      "front, side or top) and out/facts.json (render.cad_facts.v1: validity, solid, shell, face and "
                      "edge counts, open shells, volume, area, centre of mass, bounds and size, and the STL's "
                      "boundary and non-manifold edges). out/metrics.json judges them against the spec in the call's "
                      "params, every check a blocker: valid (OCCT's BRepCheck), solid (at least one, or exactly "
                      "solids), watertight (every shell closed and the STL a closed surface), volume (positive, and "
                      "within volume_tolerance, a fraction, default 0.01, of volume), bounds (finite, and each X, Y, "
                      "Z extent within size_tolerance, default 0.1 mm, of size) and preview. A script that raises, or "
                      "binds no result, fails the call with its traceback in the log; a part that misses its spec "
                      "still exits 0 with the failing checks named. The script runs with its inputs beside it and no "
                      "network.")),
    cpu_row("model.preview", model_output=NO_MODEL, image_label=("cad", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
            command=_ops_tools("model_preview_command"), encodes=False,
            declared=("out/preview.png", "out/preview.json"),
            params={"model": Param("input", required=True), "view": Param("enum", choices=CAD_VIEWS),
                    "width": Param("int", minimum=64, maximum=4096), "height": Param("int", minimum=64, maximum=4096)},
            est=estimate(6, "call", "design estimate: the F3D interpreter's start, the file read and one software "
                         "render; not yet measured"),
            guidance=("One 3D model file drawn to out/preview.png with F3D (BSD-3-Clause) in software, the camera "
                      "fitted to the whole model from view (iso by default, front, side or top; Z up), and "
                      "out/preview.json (the view, size and backend). Reads " + ", ".join(MODEL_SUFFIXES) + ". "
                      "Use it to look at a cad.build part from another side, or at any mesh before it goes into a "
                      "scene.")),
    cpu_row("mesh.collision", model_output=NO_MODEL, image_label=("collision", "v1"), state=DERIVED, cacheable=True, wall=900, default_wall=120,
            max_files=136, command=_ops_tools("mesh_collision_command"), encodes=False,   # 128 hulls and 4 files
            declared=COLLISION_OUTPUTS, declares=_collision_outputs,
            params={"mesh": Param("input", required=True), "density": Param("float", minimum=1e-3, maximum=1e5),
                    "primitives": Param("bool"),
                    "scale": Param("float", minimum=1e-6, maximum=1e6),
                    "threshold": Param("float", minimum=0.01, maximum=1),
                    "max_hulls": Param("int", minimum=1, maximum=128),
                    "coverage_tolerance": Param("float", minimum=0, maximum=0.5),
                    "excess_tolerance": Param("float", minimum=0, maximum=10)},
            est=estimate(5, "call", "estimate from a GCE bench on 12-10, not the call's machine class: on 8 vCPU (amd64) "
                         "and 4 vCPU (arm64) a box or overlapping bracket in 3 s, a 2,048-triangle torus into 11 hulls "
                         "in 7.4 s, each with 1 s of interpreter start"),
            guidance=("Turns one mesh (" + ", ".join(COLLISION_MESH_SUFFIXES) + "; a Blender or Real2Sim export, a "
                      "cad.build model.stl) into collision geometry MuJoCo can trust, in the graphics interpreter. One "
                      "way each step: trimesh (MIT) reads it, applies scale (0.001 turns millimetres into MuJoCo's "
                      "metres), merges seams, drops degenerate faces and fills simple holes; manifold3d (Apache-2.0) "
                      "unites its bodies into one closed solid (out/repaired.obj); CoACD (MIT) splits that solid "
                      "into convex hulls at the concavity threshold (default 0.05; lower is tighter and makes more "
                      "hulls), at most max_hulls, with a fixed seed (the same mesh and params give the same hulls on "
                      "one architecture; amd64 and arm64 differ slightly). Writes out/hulls/hull_NNN.obj, "
                      "out/collision.xml (one free body named part, a mesh geom per hull, meshdir hulls: load it, or "
                      "copy its asset and geom lines into your MJCF), out/facts.json (render.collision_facts.v1) and "
                      "out/metrics.json, judged: watertight, convex (every hull convex, closed, positive volume; no "
                      "more than max_hulls) and coverage (at most coverage_tolerance, default 0.01, of the solid "
                      "outside every hull, by 20,000 seeded samples using rtree's index) are blockers; contact is a "
                      "blocker too: MuJoCo 4.1 loads the hulls and drops the part onto a floor for 2 s, which must "
                      "stay finite, not fall through and sink less than a tenth of its size; excess (hull volume "
                      "outside the solid above excess_tolerance, default 0.1, of it) and settled (still moving "
                      "after the drop) are warnings. A mesh that cannot be read fails the call MESH_UNREADABLE, one "
                      "with no triangles MESH_EMPTY, a non-finite coordinate MESH_NOT_FINITE, more than a million "
                      "triangles MESH_TOO_LARGE (decimate it), and one whose holes stay open MESH_NOT_WATERTIGHT "
                      "(close it in Blender or rebuild it with cad.build). density (kg/m3, after scale) writes the "
                      "solid's mass, centre of mass and principal inertia into out/collision.xml's body as an "
                      "<inertial> and into facts.mass (volume, mass, the full tensor). primitives true also writes "
                      "out/primitives.xml: the same body with one oriented box a hull (along the hull's principal "
                      "axes; facts.primitives lists each box and the share of it the hull fills), the cheap collision "
                      "a large scene can afford. Use it before physics.run, and before a robotics task export.")),
    cpu_row("mesh.collision_set", model_output=NO_MODEL, image_label=("collision", "v1"), state=DERIVED, cacheable=True, wall=3600,
            default_wall=600, max_files=576, command=_ops_tools("mesh_collision_set_command"), encodes=False,
            declared=("out/parts/", "out/scene.xml", "out/parts.json", "out/metrics.json"),  # 16 parts of 35 files
            params={"manifest": Param("input", required=True),
                    "coverage_tolerance": Param("float", minimum=0, maximum=0.5),
                    "excess_tolerance": Param("float", minimum=0, maximum=10)},
            est=estimate(60, "call", "estimate from mesh.collision's bench: about 3 to 8 s a part, up to 16 parts"),
            guidance=("Many meshes made collision geometry in one call, from a manifest .json: {\"defaults\": "
                      "{threshold, max_hulls, scale}, \"floor\": true, \"parts\": [{mesh, name, pos, quat, free, rgba, "
                      "threshold, max_hulls, scale}]}, 1 to 16 parts, every mesh (" + ", ".join(COLLISION_MESH_SUFFIXES)
                      + ") among the call's inputs. Each part runs mesh.collision's own steps (repair, CoACD hulls, at "
                      "most 32, a MuJoCo drop) into out/parts/<name>/ (repaired.obj, hulls/, facts.json) and keeps its "
                      "visual mesh beside them (visual.obj or visual.stl, the source bytes; another format uses the "
                      "repaired solid). out/scene.xml is one MJCF of every part: a body at pos and quat, a free joint "
                      "unless free is false, a visual geom (group 1, no contact, no mass) and the hull geoms (group 3), "
                      "over a floor unless floor is false. out/metrics.json folds mesh.collision's checks across parts "
                      "(a check passes when every part passes it; where names the failing parts), adds built (every "
                      "part read and split; a part refused by name fails it without stopping the others) and scene "
                      "(MuJoCo compiles out/scene.xml with one body a built part), all blockers but excess and "
                      "settled. Use it to prepare a sim-ready asset set or a whole scene of parts in one call.")),
    cpu_row("measure.mesh_match", model_output=NO_MODEL, image_label=("meshmatch", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT,
            wall=600, default_wall=120, max_files=9, command=_ops_tools("mesh_match_command"), encodes=False,
            declared=("out/views/", "out/views.png", "out/facts.json", "out/metrics.json"),   # six views and three files
            params={"candidate": Param("input", required=True), "reference": Param("input", required=True),
                    "align": Param("enum", choices=("none", "centre", "normalize")),
                    "candidate_scale": Param("float", minimum=1e-6, maximum=1e6),
                    "view_size": Param("int", minimum=64, maximum=1024),
                    "samples": Param("int", minimum=1000, maximum=200_000),
                    "min_iou": Param("float", minimum=0, maximum=1),
                    "max_chamfer": Param("float", minimum=0, maximum=1)},
            est=estimate(3, "call", "design estimate: two meshes read, six 256-pixel silhouettes each filled a triangle "
                         "at a time by Pillow, and 20,000 samples a surface through SciPy's KD-tree; a mesh of 100,000 "
                         "triangles takes longer"),
            guidance=("Scores a 3D program's output against a reference shape: one reward for any program that makes "
                      "a mesh (a cad.build model.stl, a Blender script's export, a sandbox.run writer). candidate and "
                      "reference are each " + ", ".join(COLLISION_MESH_SUFFIXES) + " (read as mesh.collision reads "
                      "them; candidate_scale, default 1, scales the candidate first: 0.001 for millimetres against "
                      "metres). align none (default: measured where it stands, as a part with real dimensions "
                      "should be), centre (box centres together) or normalize (and the candidate's box diagonal made "
                      "the reference's); nothing is rotated. Six views: a pinhole camera (30 degrees) on each side "
                      "(front -Y, back +Y, left -X, right +X, top +Z, bottom -Z; Z up) framing both meshes alike, "
                      "each mesh's silhouette at view_size pixels (default 256), and each view's silhouette IoU; "
                      "out/views/<view>.png and the sheet out/views.png (three to a row in that order) show grey "
                      "where both are, red where only the reference is (missing) and blue where only the candidate "
                      "is (extra). Chamfer: samples (default 20,000) seeded area-weighted points a surface, the "
                      "symmetric mean nearest distance as a share of the reference's box diagonal, its 95th "
                      "percentile and the F-score at 1 per cent of the diagonal. Writes out/facts.json "
                      "(render.mesh_match_facts.v1) and out/metrics.json (studio.report.v1): silhouette (the views' "
                      "mean IoU at least min_iou, default 0.9) and chamfer (at most max_chamfer, default 0.01) are "
                      "blockers, worst_view (every view at least min_iou) a warning; the score is the mean IoU and "
                      "the Chamfer margin when both pass, else 0, and iou_mean and facts.chamfer.mean_rel stay "
                      "beside it as graded values. The same meshes give the same numbers. Refusals as mesh.collision: "
                      "MESH_UNREADABLE, MESH_EMPTY, MESH_NOT_FINITE, MESH_TOO_LARGE. The skill "
                      "render-box-3d-code-eval runs the whole loop.")),
    cpu_row("human.build", model_output=NO_MODEL, image_label=("mpfb", "2-0-18"), state=DERIVED, cacheable=True, wall=600, default_wall=180, max_files=3,
            command=_ops_tools("human_build_command"), encodes=False,
            params={"cast": Param("input", required=True)},
            est=estimate(40, "call", "design estimate: Blender's start, MPFB2's base mesh, rig and assets, the 52 "
                         "ARKit targets carried onto each piece, a .blend and a GLB; not yet measured"),
            guidance=("Builds one open human figure in the image's Blender with MPFB2 (GPL-3.0-or-later) from the "
                      "MakeHuman CC0 assets. cast is a small JSON file (render.human_cast.v1, worker/human_cast.py): "
                      "name; body, MakeHuman's macros from 0 to 1 (gender 0 female to 1 male, age 0.5 is 25 years, "
                      "muscle, weight, height, proportions, and african, asian, caucasian together or not at all); "
                      "skin (a .mhmat from the pack's skins, required); hair, proxy, eyes, eyebrows, eyelashes, teeth, "
                      "tongue (file names from the pack; the face parts default to its plain ones); clothes (up to 8 "
                      ".mhclo); rig, one of game_engine (default), default, default_no_toes, mixamo. The body always "
                      "carries the 52 ARKit face shape keys under face.from_audio's names, so its face.json, or "
                      "face-layers' track, keys straight on. Writes out/<name>.blend, out/<name>.glb (skinned, helpers "
                      "baked away, 52 morph targets; the .blend carries its textures, and a sock is hidden where a trouser leg covers it). "
                      "The .blend wears the look (worker/person_look.py): light goes into the skin and its colour and "
                      "shine vary, the eye has a wet dome over a lifted iris, and 40,000 or so strands grow along the "
                      "hairs painted on the pack's hair, with loose ends; the GLB carries the plain materials and no "
                      "strands. Clothes are skinned to the body and do not move on it. Also writes out/report.json (render.human_facts.v1: height_m, joints, "
                      "which ARKit keys the body and the GLB carry, seconds); a body missing any key fails the call "
                      "FACE_KEYS_MISSING. An image without MPFB2 refuses NOT_IN_IMAGE.")),
    # -- rigging, face shapes, visemes and cloth: small helpers in the image's Blender (worker/blender_rig.py,
    # blender_face_shapes.py, blender_cloth.py) and one in plain Python (worker/visemes.py); none measured yet
    cpu_row("rig.auto", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=900, default_wall=300, max_files=2,
            command=_ops_tools("rig_auto_command"), encodes=False,
            params={"mesh": Param("input", required=True),
                    "template": Param("enum", choices=("human", "basic_human", "basic_quadruped")),
                    "bind": Param("enum", choices=("auto", "envelope", "none"))},
            est=estimate(60, "call", "design estimate: Blender's start, the model read, Rigify's generate for the "
                         "full human template, automatic weights on a mesh of some tens of thousands of vertices, a "
                         ".blend and a GLB; not yet measured"),
            guidance=("Gives a model a control rig with Rigify, which ships inside Blender (GPL): one of Rigify's "
                      "template metarigs (template: human, the default, with face and fingers; basic_human; "
                      "basic_quadruped) is scaled evenly to the model's height, stood on its lowest point and "
                      "centred, the rig is generated, and every mesh in the file is bound to it (bind: auto, the "
                      "default, is Blender's automatic weights and falls back to envelope weights when a vertex is "
                      "left with none; envelope; none leaves the meshes unbound). mesh is a .blend, .glb, .gltf, "
                      ".fbx or .obj that stands along Z and holds no armature. The template's proportions are kept: "
                      "bones are not moved to the model's own joints, so a figure in a T or A pose with ordinary "
                      "proportions fits and a stylized one (a huge head, short legs) does not; fit it yourself in a "
                      "blender.render script from the kept metarig. Writes out/<name>.blend (meshes, the rig and "
                      "the metarig), out/<name>.glb and out/report.json (render.rig_facts.v1: template, bind used, "
                      "fit_scale, height_m, bones, deform_bones, unweighted_vertices by mesh, seconds). Fails "
                      "RIG_UNWEIGHTED when more than 1 percent of a mesh's vertices follow no bone, RIG_NO_MESH, "
                      "RIG_ALREADY_RIGGED, RIG_NO_HEIGHT, RIG_GENERATE_FAILED; an image whose Blender lacks Rigify "
                      "fails NOT_IN_IMAGE. Not yet run on a hosted machine. Look at the result in poses before "
                      "animating: the report proves weights exist, not that they bend well.")),
    cpu_row("face.shapes_from_template", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=900, default_wall=300, max_files=3,
            command=_ops_tools("face_shapes_command"), encodes=False,
            params={"target": Param("input", required=True), "template": Param("input", required=True),
                    "strength": Param("float", minimum=0.0, maximum=2.0)},
            est=estimate(30, "call", "design estimate: Blender's start, two heads read, a nearest-point search for "
                         "each target vertex and up to 128 keys written in Python; not yet measured"),
            guidance=("Carries a template head's shape keys onto another head in the image's Blender. template is "
                      "a file whose mesh with the most shape keys is the source (a human.build head carries the 52 "
                      "ARKit keys under face.from_audio's names; at most 128 keys); target is the head to receive "
                      "them (its mesh with the most vertices). Both are .blend, .glb, .gltf, .fbx or .obj. The two "
                      "heads' bounding boxes are laid over each other, each target vertex takes the move of the "
                      "nearest template vertex, scaled to the target's size and by strength (0 to 2, default 1). "
                      "So the heads must face the same way in the same neutral pose, and each file should hold the "
                      "head alone: a body, hair or a hat in either file shifts the boxes. Teeth, tongue and eyes "
                      "that are separate meshes get nothing. Writes out/<name>.blend, out/<name>.glb and "
                      "out/report.json (render.face_shapes.v1: per key, the vertices it moves more than half a "
                      "percent of the head's height and the largest move in metres). A key that moves no template "
                      "vertex past that is named in still_in_template and not added. Fails FACE_KEYS_EMPTY when the "
                      "target takes less than half a key's own move, FACE_TEMPLATE_NO_KEYS, FACE_KEY_EXISTS (the target already has a key of "
                      "that name), FACE_NO_MESH, FACE_TOO_MANY_KEYS. Not yet run on a hosted machine. Render each "
                      "key at 1 before trusting it: nearest-point transfer smears where the lips meet.")),
    cpu_row("face.visemes", model_output=MODEL_DATA, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=4,
            command=_ops_tools("face_visemes_command"), encodes=False,
            declared=("out/cues.json", "out/frames.json", "out/face.json", "out/report.json"),
            params={"transcript": Param("input"), "audio": Param("input"),
                    "recognizer": Param("enum", choices=("english", "phonetic")),
                    "fps": Param("int", minimum=12, maximum=60),
                    "min_hold": Param("int", minimum=1, maximum=6), "shapes": Param("enum", choices=(6, 9))},
            est=estimate(0.5, "call", "design estimate: a JSON file read and a few thousand words mapped in Python; "
                         "with audio, Rhubarb Lip Sync about a second a second of speech on one core"),
            guidance=("Mouth shapes for 2D and stylized lip sync, from a transcript's timed words or from the line's "
                      "sound. audio (a .wav) is heard by Rhubarb Lip Sync (MIT, CPU): recognizer english (default) "
                      "or phonetic for any language; a transcript given beside it guides the recognition, and then "
                      "face.json is made from each word's own sounds, placed where that voice dips, hisses and is loud: send both for "
                      "any English voice (a hosted voice, a recording), with audio a 16-bit .wav. An image "
                      "without Rhubarb refuses an audio call NOT_IN_IMAGE. "
                      "With a transcript alone there is no audio "
                      "model. transcript is audio.transcribe's out/transcript.json (words with start and end). "
                      "Each word's spelling becomes a short run of the nine shapes lip-sync tools share (A closed "
                      "for M B P, B teeth together, C open, D wide open, E rounded, F puckered, G teeth on lip for "
                      "F V, H tongue up for L, X rest), spread over the word's time; a pause over 0.12 s rests the "
                      "mouth; no shape is held under min_hold frames (default 2) at fps (default 30). shapes 6 "
                      "folds G into B, H into C and X into A. Writes out/cues.json (start, end, shape), "
                      "out/frames.json (the shape at each frame), out/face.json (render.face_curves.v1 with jawOpen "
                      "and five mouth channels, so puppet.render and a Blender script key it like face.from_audio's "
                      "file) and out/report.json (share of time per shape, most changes in a second). It reads "
                      "spelling, not sound (unless the transcript is audio.speak.cpu's words.json, whose sounds list "
                      "gives a mouth for each sound the voice made, each shaped by its neighbours: good to a close-up; send that line's "
                      ".wav as audio too, and the mouth shuts where the voice stops and opens wider where it is louder): cartoon accuracy for English, poor for other languages, and it cannot "
                      "fix a wrong transcript; Rhubarb hears the sound itself. For a realistic face use face.from_audio. Fails VISEMES_NO_WORDS.")),
    cpu_row("face.expression", model_output=NO_MODEL, image_label=("people", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=2,
            command=_ops_tools("face_expression_command"), encodes=False, declared=("out/face.json", "out/report.json"),
            params={"keys": Param("input", required=True), "mouth": Param("input"),
                    "fps": Param("int", minimum=12, maximum=60),
                    "blinks_per_minute": Param("float", minimum=0, maximum=40),
                    "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)},
            est=estimate(0.5, "call", "design estimate: a few thousand frames of channel arithmetic in Python"),
            guidance=("A facial expression on CPU, as face curves (worker/people.py): keys is a .json {seconds?, keys: "
                      "[{at_s, expression, strength? (0 to 1, default 1), ease_s? (default 0.3)}], gaze?: [{at_s, "
                      "yaw_deg, pitch_deg}], look?: [{at_s, yaw_deg, pitch_deg, head_share?}], accents?: [{at_s, shapes: {ARKit "
                      "name: 0 to 1}, rise_s?, hold_s?, fall_s?}], blinks?: [{at_s}]}; expression is one of neutral, joy, smile, sadness, anger, surprise, "
                      "fear, worry, doubt, disgust, contempt, thinking, each a hand-set mix of the 52 ARKit shapes (brows, eyes, "
                      "cheeks, nose, mouth corners), eased from the one before. look is a direction in the room (yaw to the "
                      "figure's left, up to 80 degrees): the eyes jump there, the head follows 0.09 s later over 0.42 s with "
                      "head_share (0.7) of it, written as head {yaw_deg, pitch_deg} per frame for the script to key, and the "
                      "eyes give that back; a held eye keeps darting under a degree. gaze moves the eyes alone. An accent is "
                      "full at its own time, so give it a stressed word's start. Name blinks at thoughts (a change of mind, a "
                      "phrase's end, a turn of the eyes); without them they come at blinks_per_minute "
                      "(default 17, 0 off; seeded by seed), 100 to 250 ms each. mouth (face.visemes' or "
                      "face.from_audio's face.json) is laid on top: its jaw and lip channels win, its other channels "
                      "add. Writes out/face.json (render.face_curves.v1: human.build heads, puppet.render and a "
                      "Blender script key it like face.from_audio's) and out/report.json (keys, blink times, "
                      "channels). Check it with face.readback on the render. Expressions are a reading of FACS, not "
                      "measured on a face: look at the frame.")),
    cpu_row("cloth.drape", model_output=NO_MODEL, state=DERIVED, wall=3600, default_wall=900, max_files=2,
            command=_ops_tools("cloth_drape_command"), encodes=False, declared=("out/measures.json",),
            declares=_cloth_drape_outputs,
            params={"blend": Param("input", required=True), "cloth": Param("id", required=True),
                    "colliders": Param("argv"), "pin_group": Param("id"),
                    "preset": Param("enum", choices=("silk", "cotton", "denim", "leather", "rubber", "hair", "paper",
                                                     "card")),
                    "quality": Param("int", minimum=1, maximum=30), "self_collision": Param("bool"),
                    "frame_start": Param("int", minimum=0, maximum=1_000_000),
                    "frame_end": Param("int", minimum=1, maximum=1_000_000),
                    "pin_top": Param("float", minimum=0.0, maximum=0.5),
                    "pin_stiffness": Param("float", minimum=0.0, maximum=50.0),
                    "collider_thickness": Param("float", minimum=0.001, maximum=0.5),
                    "collider_friction": Param("float", minimum=0.0, maximum=80.0),
                    "solver": Param("enum", choices=("cloth", "shell")),
                    "loop": Param("int", minimum=8, maximum=1200), "loop_warm": Param("int", minimum=0, maximum=8),
                    "fit_to": Param("id"), "fit": Param("enum", choices=("garment", "armour")),
                    "fit_offset": Param("float", minimum=0.0, maximum=0.1), "make": Param("enum", choices=("skirt", "top", "hair")),
                    "ease": Param("float", minimum=0.01, maximum=0.08), "sleeve": Param("float", minimum=0.25, maximum=0.95),
                    "hem_below_hip": Param("float", minimum=-0.05, maximum=0.3),
                    "skirt_length": Param("float", minimum=0.25, maximum=1.0), "skirt_flare": Param("float", minimum=0.1, maximum=1.0)},
            est=estimate(1, "frame", "design estimate: Blender's cloth solver at quality 8 on about 10,000 vertices "
                         "on 16 cores, then each frame's edges measured in Python; not yet measured"),
            guidance=("Simulates loose cloth (a cape, skirt, flag, curtain, tablecloth) with Blender's own solver "
                      "on one mesh of a .blend and bakes it into the file. cloth is the object's name; colliders, up "
                      "to 16 object names, get a Collision modifier; pin_group is a vertex group that holds the "
                      "cloth; preset sets mass and stiffness (silk, cotton the default, denim, leather, rubber); "
                      "quality is solver steps a frame (default 8; raise it first when cloth passes through "
                      "itself); self_collision defaults to true; frame_start and frame_end default to the scene's "
                      "range. Object and group names here are letters, digits, _ and -; write - for any other character of the "
                      "file's own name (mara-shirt finds human.build's mara.shirt). A collider is met whole: masks "
                      "that hide its skin under a garment are left off a copy that never renders. Writes out/<name>.blend "
                      "with the baked cache, to render with blender.render, and out/measures.json "
                      "(render.cloth_measures.v1: per frame the longest edge over its longest length under the pose alone, and the mean "
                      "vertex speed; max_stretch; end_speed_m_s, near 0 when the cloth has settled). Stretch is "
                      "measured only when no later modifier changes the mesh's edges. Fails CLOTH_EXPLODED (an "
                      "edge over 3 times its rest length, or its longest under the pose alone if more, or a vertex "
                      "not finite), CLOTH_OBJECT, CLOTH_COLLIDER, "
                      "CLOTH_PIN_GROUP, CLOTH_RANGE. Pins and contact: pin_top (0 to 0.5) pins the top share of "
                      "the cloth's height in a group it makes, named pin_top (send it or pin_group, not both); "
                      "pin_stiffness (0 to 50) is how hard pins pull back; collider_thickness (metres, outer "
                      "distance the cloth keeps from each collider) and collider_friction (0 to 80) set every "
                      "collider's Collision settings. The report adds pinned_vertices. Not yet run on a hosted "
                      "machine. A fitted garment of human.build, simulated, puffs at the sleeves and crumples (tried 21 Dec 2026 with room, finer mesh and stronger pins): leave it skinned and simulate one loose layer over it. "
                      "preset hair is hair cards (a mesh of strips) pinned at "
                      "their roots. loop (frames of one cycle of the body's motion) makes the cloth or hair loop: every "
                      "action is set to repeat, the solver runs loop_warm cycles (default 1) and one more plus a "
                      "blend of a quarter cycle (at most 12 frames), the frames after the cycle ease into its start, "
                      "and the cloth plays out/<name>_loop.pc2 round and round through a Mesh Cache that replaces "
                      "the modifiers up to the cloth; the report's loop gives each action's length (it should equal "
                      "loop) and seam_jump, the last-to-first move over the mean frame step, near 1 when the seam is "
                      "invisible. solver shell is a thin shell for paper and card (preset paper, the default here, "
                      "or card; worker/cloth_shell.py, NumPy): edges keep their length, each pair of triangles keeps "
                      "its fold angle, and a fold past the material's yield stays as a crease; pushed 2 mm out of "
                      "every collider each step, with no self-collision, up to 6,000 vertices (CLOTH_SHELL_TOO_DENSE); "
                      "it plays out/<name>_shell.pc2 and reports creased_stencils. fit_to names a body mesh the "
                      "cloth object is fitted to before anything else: every vertex inside the body or nearer than "
                      "fit_offset (default 4 mm for fit garment, 10 mm for fit armour) moves out along the body's "
                      "normal, the moves smoothed over the piece's edges. A garment then drapes with the body as a "
                      "collider; armour (a suit, plates, a helmet) is not simulated: it takes the bone weights of "
                      "the nearest body polygon and follows the body's armature, written as out/<name>.blend and "
                      "out/<name>.glb. The report's fit gives inside_before, inside_after, max_move_m, mean_gap_m "
                      "and, for armour, bones_used and unweighted_vertices. Fails CLOTH_FIT_BODY, CLOTH_FIT_NO_RIG "
                      "(the body has no Armature modifier), CLOTH_SHELL_PRESET. make sews the loose piece itself for a walking person, or lets the person's own hair hang: cloth is the name it gets, "
                      "fit_to the body (human.build's, on motion.retarget's .blend), nothing else needed. make top cuts a loose shirt from "
                      "the figure's own surface, with a sewn neckband and sleeves that lie on the arm, held at the shoulders and hanging free from the chest: ease (m of room at the hem, "
                      "default 0.035), sleeve (share of the upper arm, default 0.62), hem_below_hip (m; "
                      "default 0.05); the pack's "
                      "own shirt is taken off, its trousers stay and the shirt lies over them. make skirt: skirt_length metres from the waist "
                      "(default 0.5), skirt_flare how far it opens a metre down (default 0.4: folds that swing; 0.2 is a straight skirt); the pack's own skirt or trousers "
                      "are taken off. make hair: cloth names the figure's own hair (mara-ponytail01 for human.build's mara.ponytail01): what lies on the skull stays, the "
                      "rest falls by its own weight, follows a turn of the head late, lies on neck, shoulders and clothes, and comes to rest; the drawn strands go "
                      "with it. Run it last, after every key on the head and after the clothes, on a motion on ones: held poses (hold_every 2 or 3) throw the hair about. The report's hair gives guides, tips_from_straight_down_deg and, beside it, "
                      "end_speed_m_s (near 0 at rest). Good for a ponytail or a braid; hair to the waist that crosses a shoulder in a fast turn parts with a ragged edge there. "
                      "Fails CLOTH_HAIR_SHORT when nothing hangs 5 cm free (short hair rides on the head bone and needs no call). The figure goes from its rest pose "
                      "into the motion over 48 frames before the first and arrives at the motion's own speed, while the cloth falls; for a skirt or a top a motion on twos or threes "
                      "(hold_every) is solved on the smooth motion through its held poses and shown on them (solved_smooth); the cloth keeps 3 mm (top) or 6 mm (skirt) off the body in the solver; then every frame is read "
                      "against the body and what is still inside is moved out to the skin. The report's contact gives "
                      "inside_mm_most_solved and inside_mm_most, and deepest_at names the frame, the nearest bone and the height; a shirt is read between its points too, lies midway where an arm meets the ribs, and the skin it covers is not drawn; the shape of "
                      "every frame is kept in the .blend. It gets a plain material of its own name. Every other "
                      "drape with colliders has the same contact, read as it was solved. Pose the figure in a few frames "
                      "before trusting armour: rigid plates bend where the body bends.")),
    # -- fixed-scale sprites, building kits, scripted rigs and node trees (14 Dec 2026): Blender scripts
    # (worker/blender_sprites.py, blender_rig_build.py, blender_nodes.py), each first run by its smoke case in a bake
    cpu_row("model.sprite_sheet", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=1800, default_wall=600, max_files=258,
            command=_ops_tools("model_sprite_sheet_command"), encodes=False, declared=("out/sheet.png",),
            params={"mesh": Param("input", required=True), "ppm": Param("int", minimum=4, maximum=512),
                    "projection": Param("enum", choices=("isometric", "dimetric", "side", "top")),
                    "angles": Param("int", minimum=1, maximum=16), "padding": Param("int", minimum=0, maximum=64),
                    "samples": Param("int", minimum=1, maximum=256),
                    "frame_start": Param("int", minimum=0, maximum=1_000_000),
                    "frame_end": Param("int", minimum=0, maximum=1_000_000),
                    "frame_step": Param("int", minimum=1, maximum=100)},
            est=estimate(2, "call", "design estimate: Blender's start and one Cycles CPU picture of a few hundred "
                         "pixels at 16 samples a cell; not yet measured"),
            guidance=("Draws a model as game sprites at one fixed scale: ppm pixels a metre (default 64), so every "
                      "sheet made at the same ppm lines up on the same grid. An orthographic camera looks at the "
                      "model from projection isometric (the default: 35.264 degrees down, first view turned 45), "
                      "dimetric (the 2:1 game view, 30 degrees down), side or top, and turns evenly through angles "
                      "views (default 8), one row each; the frames frame_start to frame_end every frame_step "
                      "(default the current frame alone) are the columns. Each cell is square, the diameter of the "
                      "sphere around the model over every frame at ppm plus padding pixels a side (default 2), so "
                      "the model never changes size between cells; the anchor is the cell's centre, the model's "
                      "bounds centre. mesh is a .blend, .glb, .gltf, .fbx or .obj standing along Z; its lights are "
                      "kept, else one sun is added; Cycles on the CPU at samples (default 16), transparent "
                      "background. Writes out/cells/<piece>_a<turn>_f<frame>.png, out/sheet.png and "
                      "out/report.json (render.sprite_sheet.v1: ppm, metres_per_px, cell_px, rows, cols, anchor_px, "
                      "each cell's place, alpha_box and, in a side view, expected and measured height in pixels). "
                      "Fails SPRITE_SCALE when a measured height misses ppm by more than 2 pixels, SPRITE_NO_MESH, "
                      "SPRITE_NO_HEIGHT, SPRITE_TOO_BIG (over 256 cells or a 2,048 px cell). Not yet run on a "
                      "hosted machine. Pack the cells into an atlas with sprite.pack, or animate a row with "
                      "sprite.flipbook.")),
    cpu_row("kit.isometric", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=1200, default_wall=300, max_files=12,
            command=_ops_tools("kit_isometric_command"), encodes=False, declared=("out/sheet.png", "out/kit.glb"),
            params={"unit": Param("float", minimum=0.5, maximum=10.0),
                    "wall_height": Param("float", minimum=0.5, maximum=10.0),
                    "ppm": Param("int", minimum=4, maximum=512),
                    "projection": Param("enum", choices=("isometric", "dimetric", "top")),
                    "padding": Param("int", minimum=0, maximum=64), "samples": Param("int", minimum=1, maximum=256)},
            est=estimate(15, "call", "design estimate: seven small meshes built in Python, a GLB and seven Cycles "
                         "CPU pictures at 16 samples; not yet measured"),
            guidance=("Builds a modular building kit on a square grid and draws every piece from the same camera "
                      "at one fixed scale. The pieces are floor, wall, wall_door, wall_window, corner, roof (a "
                      "gable) and stairs, each made on one tile of unit metres (default 2) with its corner at the "
                      "origin, so pieces snap together on the grid; walls stand on the tile's back edge, 0.1 of a "
                      "unit thick, wall_height metres tall (default 2.5). Each piece is drawn alone by an "
                      "orthographic camera aimed at its tile's centre on the floor, at ppm pixels a metre "
                      "(default 64), from projection isometric (default), dimetric (2:1) or top, so the tile's "
                      "centre lands on the same pixel of every cell (anchor_px). Writes out/kit.blend and "
                      "out/kit.glb (the seven pieces as objects), out/cells/<piece>_a<turn>_f<frame>.png, "
                      "out/sheet.png (one row a piece) and out/report.json (render.sprite_sheet.v1; the floor's "
                      "drawn width is checked against its diagonal at ppm). Fails SPRITE_SCALE when it misses by "
                      "more than 2 pixels. Not yet run on a hosted machine. Restyle the pieces in blender.render "
                      "from the kept .blend; the sheet is grey-box art.")),
    cpu_row("rig.build", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=900, default_wall=300, max_files=2,
            command=_ops_tools("rig_build_command"), encodes=False,
            params={"mesh": Param("input", required=True), "spec": Param("input", required=True)},
            est=estimate(20, "call", "design estimate: Blender's start, up to 512 bones made in edit mode, weights "
                         "computed or written vertex by vertex, a .blend and a GLB; not yet measured"),
            guidance=("Builds a whole rig a script wrote, for any body Rigify's templates do not fit (a creature, a "
                      "prop, a stylized figure, a machine). spec is a JSON file (render.rig_spec.v1): bones, 1 to "
                      "512, each name, head and tail in metres, roll_deg, parent, connect and deform (default "
                      "true); constraints, each bone, target (a bone), type (IK, DAMPED_TRACK, COPY_ROTATION, "
                      "COPY_LOCATION, STRETCH_TO), influence and, for IK, chain (default 2), which "
                      "make control bones; bind, one of auto (Blender's automatic weights, the default), envelope, "
                      "weights (given: weights maps each mesh name to bones, each a list of [vertex index, weight "
                      "0 to 1]) or none. mesh is a .blend, .glb, .gltf, .fbx or .obj with no armature. Writes "
                      "out/<name>.blend, out/<name>.glb and out/report.json (render.rig_facts.v1: bones, "
                      "deform_bones, constraints, unweighted_vertices by mesh). Fails RIG_SPEC (a name repeated, "
                      "an unknown parent or a loop, a head on its tail, a bad constraint or weight), "
                      "RIG_UNWEIGHTED (more than 1 percent of a mesh's vertices follow no bone), RIG_WEIGHTS_MESH, "
                      "RIG_WEIGHTS_INDEX, RIG_NO_MESH, RIG_ALREADY_RIGGED. Not yet run on a hosted machine. Pose it "
                      "before animating: the report proves weights exist, not that they bend well.")),
    cpu_row("rig.spring", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=900, default_wall=300, max_files=3,
            command=_ops_tools("rig_spring_command"), encodes=False,
            params={"blend": Param("input", required=True), "chains": Param("input", required=True),
                    "frame_start": Param("int", minimum=0, maximum=100000),
                    "frame_end": Param("int", minimum=0, maximum=100000)},
            est=estimate(10, "call", "design estimate: Blender's start, one pose evaluation a frame and a few "
                         "vector steps a bone, then a .blend and a GLB; not yet measured"),
            guidance=("Bakes spring bones onto a 3D rig: tails, hair, ears, a cape's strips and straps follow "
                      "their animated parent with lag, overshoot and gravity, and every frame's rotation is keyed "
                      "into the armature's action, so the follow-through plays in blender.render and exports in "
                      "the GLB (motion.spring is the 2D form). blend is a .blend with one armature (from rig.auto, "
                      "rig.build or motion.retarget), animated or not; chains is a JSON file "
                      "(render.spring_bones.v1): armature (a name, when the file holds several), chains, 1 to 64, "
                      "each bones (names root first, each the child of the one before; at most 256 bones in all), "
                      "stiffness 0 to 1 (default 0.15: the pull back towards the rigid pose each frame), damping "
                      "0 to 1 (default 0.1), gravity in m/s^2 (default 9.81) and drag 0 to 1 (default 0). A "
                      "chain hangs from a bone the animation moves, never from another chain. frame_start and "
                      "frame_end default to the scene's range (at most 2,400 frames). Constraints on spring bones "
                      "are muted, since they would undo the bake. Writes out/<name>.blend, out/<name>.glb and "
                      "out/report.json (render.spring_facts.v1: each chain's tip lag in metres, its largest, mean "
                      "and last, and settled, whether the tip has stopped moving over the last tenth of the "
                      "frames). Fails SPRING_SPEC, SPRING_BONE (an unknown bone or a broken chain) or "
                      "SPRING_NO_ARMATURE. Not yet run on a hosted machine: look at the clip in motion.")),
    cpu_row("nodes.build", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=600, default_wall=180, max_files=3,
            command=_ops_tools("nodes_build_command"), encodes=False, declared=("out/nodes.py", "out/nodes.json"),
            params={"spec": Param("input"), "blend": Param("input")},
            est=estimate(10, "call", "design estimate: Blender's start, a few hundred nodes made and read back in "
                         "Python, a .blend saved; not yet measured"),
            guidance=("Node trees as plain Python, with no add-on. spec is a JSON file (render.node_tree.v1): trees, "
                      "1 to 32, each name, kind (shader, geometry or compositor), attach (a mesh object, or for a "
                      "compositor tree the scene), interface (a geometry or compositor group's sockets: name, "
                      "in_out INPUT or OUTPUT, socket_type), nodes (1 to 400: name, type as Blender's node type "
                      "name such as ShaderNodeBsdfPrincipled or GeometryNodeMeshGrid, location, props, inputs by "
                      "socket name or #index) and links ([from node, output, to node, input]). The spec becomes "
                      "Python, that Python builds the trees in blend (or a new file), and the built trees are read "
                      "back: any node, value or link the readback lacks fails the call NODES_READBACK. With blend "
                      "alone, its trees are read and written out as Python. Writes out/nodes.py (runs inside any "
                      "blender.render script), out/nodes.json (the trees as built, render.node_tree.v1), "
                      "out/<name>.blend and out/report.json. Fails NODES_SPEC (an unknown kind, a node type the "
                      "kind does not take, a repeated name, a link to an undeclared node), NODES_BUILD (Blender "
                      "refused a type, socket or value), NODES_ATTACH. Not yet run on a hosted machine.")),
    # -- previs, matte paintings and storyboards (worker/previs.py, previs_build.py, board.py) ---------------------
    # default wall: film 3's lit calls ran 954 and 1,011 s from dispatch (12-10), so 1,500 s holds them with half again
    cpu_row("previs.render", model_output=NO_MODEL, state=DERIVED, wall=1800, default_wall=1500, max_files=72,
            command=_ops_tools("previs_render_command"), encodes=False,
            params={"scene": Param("input", required=True), "tier": Param("enum", choices=("clay", "fast", "lit", "built")),
                    "render": Param("enum", choices=("keys", "all", "none")),
                    "samples": Param("int", minimum=1, maximum=256), "guides": Param("bool"),
                    "frames": Param("numbers", minimum=0, maximum=1_000_000, max_items=64)},
            est=measured(940, "call", "live 12-10, film 3 on 16 vCPU (the 3XL class): lit calls of four shots, every frame rendered "
                         "(60 a shot at 960x540, Cycles 24 samples with OpenImageDenoise), took 1,293 and 1,372 s wall, of "
                         "which 339 and 361 s waited in the line, so 954 and 1,011 s from dispatch; the 60 s design "
                         "estimate quoted them at 105 s. A clay or fast call, or render keys, takes far less"),
            guidance=("Lit previs from a small scene text (render.previs_scene.v1, worker/previs.py's docstring): set "
                      "pieces (plane, box, cylinder, sphere, card), figures (human.build's .blend, keyed by marks and "
                      "facing, with body curve layers {bone, ch, f, v} and a face (face-layers' face_track.json keyed onto its "
                      "52 ARKit shape keys); a 1.7 m proxy without one), an optional physics "
                      "trace (physics.run's rows.npz driving set pieces by their free joints), lights (sun, area, point, "
                      "spot in watts and kelvin), and shots, each a camera in lens language: focal_mm, sensor_mm, f_stop, "
                      "focus_m or focus_on, shutter_deg, position keys looking at points (the height is z), lens and "
                      "focus keys, a seeded shake. Every file the scene names is one of the call's inputs. tier clay "
                      "(grey, Cycles 8 samples, the default), fast (EEVEE; a machine whose EEVEE cannot start fails "
                      "EEVEE_UNAVAILABLE), lit (Cycles with OpenImageDenoise, 24 samples unless samples says) or built: lit "
                      "with every set piece built out by its role inside the same box (doors and handles on a counter, "
                      "cushions on a seat, a frame and an opening where a window stands in a wall), one exposure for all "
                      "shots, a piece's own model (.glb) or surface {color, roughness or arm, normal, size_m, turn_deg} (and "
                      "surface_2 for a counter's top or an island's side) from pictures at their real size, for which the library "
                      "holds Poly Haven's materials (search the collection polyhaven-textures, name each picture's lib:// address "
                      "as an input; for a home's walls take white_stucco, size_m 2, light and clean: most others named plaster are "
                      "worn, white_plaster_02 looks like old concrete), and an hdri sky. A pointing finger is aimed at its target. guides true also writes each "
                      "shot as three videos a generator takes: out/<shot>.mp4, <shot>_depth.mp4 (near is bright) and "
                      "<shot>_joints.mp4 (OpenPose's colours), at most 480 frames a call. A shot that names its approved "
                      "picture is compared with it (out/match.json, M01 to M05: people, place, size, gaze, side of the "
                      "light: warnings; the limits are not calibrated, and gaze and light were never proved on a real picture; a "
                      "picture that cannot be read leaves the render as it is). A figure keeps its file's hair and bone lengths: M06 names hair that is not the scene's "
                      "word, long hair stays stiff when the head leans, and hips and shoulders may stand 7 cm from the clay drawing's while hands and feet land "
                      "within 2 cm. render "
                      "keys (each shot's first, middle and last frame, the default), all or none, plus frames (more frame "
                      "numbers, a storyboard panel's); at most 64 frames a call, else RENDER_LIMIT. Every frame of every "
                      "shot is read back from Blender whether rendered or not. Writes out/frames/<shot>_<frame>.png, "
                      "out/dump.json (render.previs_dump.v1: each frame's camera, and each subject's boxes, eyes, head, "
                      "facing, speed and distance), out/previs.blend and out/metrics.json, the run record's score: P01 lens "
                      "within 1%, P02 subjects in frame, P03 headroom for the shot's size, P05 camera on its side of the "
                      "line of action within a shot and across cuts, P06 eyelines (a look runs toward its target, a "
                      "reverse shot runs the other way), P07 exposure range of each rendered frame, P08 motion blur equal "
                      "to the shutter, P09 figures on the floor, P10 camera outside the set, P14 screen direction across "
                      "cuts, and warnings P04 rule of thirds, P11 focus blur over 1 px, P12 camera jerk, P13 blur streak. "
                      "Feed its frames and dump to board.from_previs. Thresholds are design figures, not yet calibrated.")),
    cpu_row("matte.render", model_output=NO_MODEL, state=DERIVED, wall=1200, default_wall=300, max_files=4,
            command=_ops_tools("matte_render_command"), encodes=False,
            **_files(("out/matte.png", "out/dump.json", "out/matte.blend", "out/metrics.json"),
                     {"out/matte.png": lambda p: p.get("render") != "none"}),
            params={"scene": Param("input", required=True), "tier": Param("enum", choices=("clay", "fast", "lit")),
                    "render": Param("enum", choices=("keys", "all", "none")),
                    "samples": Param("int", minimum=1, maximum=256)},
            est=estimate(40, "call", "design estimate: Blender's start, the cards and figures, one Cycles frame "
                         "and two quick ones for the figures' shadow; not yet measured"),
            guidance=("A matte painting with people in it (render.matte.v1, worker/previs.py's docstring): one projection "
                      "camera (location, look_at, focal_mm, sensor_mm), painted layers as cards filling its view at "
                      "depth_m (each picture projected from that camera, hazed by the atmosphere's density), figures "
                      "(human.build's .blend, or a proxy) standing on the ground plane, whose shadow alone darkens the painted ground (a full shadow "
                      "leaves 35% of its light; matte.blend holds the painting and figures, not that shadow), and a sun "
                      "key by azimuth and elevation. A layer may say what the painting shows: horizon_y (pixels, or "
                      "[left, right]), vanishing_points ({px, direction?}), seams (the card sides that must blend into "
                      "the layer behind) and key_azimuth_deg. Renders one frame (lit Cycles by default; render none "
                      "skips it) and writes out/matte.png, out/dump.json, out/matte.blend and out/metrics.json: X01 the "
                      "painted horizon within 2 px of the camera's, X02 each vanishing point within 1% of the width of "
                      "the camera's for its direction (or on its horizon), X03 each figure's scale against the camera "
                      "height (the horizon crosses a standing figure at camera height over figure height, against the "
                      "painted horizon of the layer it stands on), X04 feet on the ground within 3% of height, X05 "
                      "each declared seam's delta E under 6, and the warning X06 key light within 15 degrees of the "
                      "painting's sun. A layer may instead give geometry (a .glb, .gltf, .obj or .blend of the call's "
                      "inputs, in the scene's metres; objects picks meshes of a .blend by name): its picture is then "
                      "projected from the camera onto those meshes in the same call, each face corner given the place "
                      "it lands in the camera's frame as its UV (a UV map named projection, so the projection holds when "
                      "a later shot moves the camera), and depth_m only sets its haze. The dump gives the share of the "
                      "geometry's points in view and of its area seen at a grazing angle, and the warning X07 fires "
                      "when more than 25% of the area is grazing or under 90% of the points are in view: there the "
                      "painting smears and wants a second projection. X08 compares the picture with the painting outside "
                      "the figures and fails when over 1% of it differs by more than delta E 10 (darker is allowed only in a "
                      "figure's shadow). The warning X09 names figures that stand in the sun without a shadow. Vanishing points and horizons are the painter's "
                      "declared figures (image.perspective reads them from the pixels). The people's shaded side is lit "
                      "by a sky in the painting's own mean colour. A figure's pose says what it does in a previs scene's "
                      "words (posture stand, walk, sit, lean or crouch, look, face, mouth, left and right hand {do, to}), "
                      "top and bottom colour its clothes; without a pose it stands as its file poses it.")),
    cpu_row("board.from_previs", model_output=NO_MODEL, state=DERIVED, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=56,
            command=_ops_tools("board_command"), encodes=False,
            params={"panels": Param("input", required=True), "scene": Param("input", required=True),
                    "previs": Param("input", required=True), "frames": Param("argv"), "root": Param("id"),
                    "thumb_px": Param("int", minimum=80, maximum=960)},
            est=estimate(3, "call", "design estimate: Pillow pastes up to 48 frames and draws their captions; the checks "
                         "are arithmetic over the previs dump"),
            guidance=("A storyboard from previs (worker/board.py's docstring): panels is a studio.panels.v1 file, panels in "
                      "story order, each {id, camera_ref: {shot, frame}, duration_frames, action, dialogue: [{id, "
                      "speaker, text, audio?, start?, end?}], cues: [{id, text?, src?, start?, end?}]}; its panel ids "
                      "are the keys the typed merge (panels) works on. scene is the previs scene, previs its "
                      "out/dump.json, frames the previs PNGs the panels show (<shot>_<frame>.png, matched by name; ask "
                      "previs.render for a panel's frame with its frames param). Writes out/board.png (the sheet, four "
                      "panels a row with captions), out/board.svg (the same page; svg.render makes a PDF), "
                      "out/panels/<id>.png, out/script.json, out/animatic.timeline.json (studio.timeline.v1: the panels "
                      "on a camera lane, each speaker's recorded lines on a voice lane timed by their WAVs, script lines "
                      "and cues on cue lanes, paths under root, default board, where you save out/) and "
                      "out/metrics.json: B00 every panel resolves to a previs frame and its picture, B01 every previs "
                      "shot has a panel, B02 the 180-degree line, B03 screen direction and B04 eyelines across "
                      "consecutive panels of one scene, B08 the animatic passes the checks world_perf_check runs, B09 "
                      "every line and cue fits its panel, and warnings B05 headroom, B06 rule of thirds, B07 the subject "
                      "readable on a 160 px thumbnail. Save out/ under root in the world and run world_perf_check on "
                      "root/animatic.timeline.json to check it there.")),
    cpu_row("motion.retarget", model_output=NO_MODEL, state=DERIVED, cacheable=True, wall=900, default_wall=240, max_files=5,
            command=_ops_tools("motion_retarget_command"), encodes=False,
            params={"figure": Param("input", required=True), "source": Param("input"), "strips": Param("input"),
                    "options": Param("input"), "animation": Param("id"), "name": Param("id"),
                    "fps": Param("int", minimum=1, maximum=120)},
            est=estimate(30, "call", "design estimate: Blender's start, the figure's file, numpy retarget and "
                         "cleanup, every bone keyed each frame of a 10 s clip, a .blend and a GLB; not yet measured"),
            guidance=("Puts motion on a figure (figure: a .blend with one armature, such as human.build's) and cleans "
                      "it up, in the image's Blender. The motion is source (a .bvh, .fbx or .glb: mocap or any "
                      "animated skeleton; animation names one of several; fps resamples it) or strips (motion.match's "
                      "strips.json, read from the image's motion library). Bones are matched by name, with prefixes "
                      "and case ignored, from presets (cmu, mixamo_names, game_engine, rigify, vroid, vrm_humanoid; a figure whose bones carry VRoid or VRM humanoid names, a VRM avatar imported with the vrm extension, gets the map turned onto its names) or the one naming the "
                      "most source joints; each figure bone turns as its source bone turns from rest, whatever either "
                      "rest pose, and the hips travel scaled by the two hip heights. options is a JSON file "
                      "(render.motion_retarget.v1): bone_map (a preset or {figure bone: source joint}) and cleanup: "
                      "jitter_hz (zero-phase low-pass, 0 off), drift (keep, in_place, detrend), ground (true: both feet's stances put at one height, then the lowest on the ground), "
                      "restep (default false; true for a person who stops, turns or stands: in place of foot_lock, each resting foot "
                      "is held to one place, flat on the floor, and a foot that would glide to its next one, in a crossfade or a shuffle, lifts and "
                      "steps there, one foot after the other; its pass reports slides_made_steps and slide_mm_most), "
                      "soles (default true: the shoes or bare feet the figure shows stand on the floor, not the ankle and the ball: "
                      "each standing sole is put on the ground and rolls from heel to toe without sliding, a swinging one "
                      "clears it, and the hips rise by the shoe's thickness and sink where a leg would not reach; the pass "
                      "gives depth, slide and frames off the ground before and after), "
                      "posture (default false; true stands a leaning or slouching performer up and lifts a head that looks at the floor: "
                      "captured walkers often do both; then its knees pass raises the hips until a standing leg is nearly straight, turns each standing knee over its toes and "
                      "gives stand_bend_deg and knee_beside_toes_deg_most before and after; a squat past 12 cm stays), shift_weight (centimetres, 0 to 8, default 0, about 3.5 for a person who talks: while "
                      "both feet rest the hips move over one and then the other every 2 to 3 s; needs restep), "
                      "foot_lock (true: a ball within plant_height 0.08 m and slower than plant_speed 0.6 m/s is held "
                      "where it plants by two-bone leg IK, eased over lock_blend 3 frames), limits ({bone: {x|y|z: "
                      "[low, high]}} in degrees on the bone's pose, clamped), exaggerate (default 1: each bone's turn from its "
                      "mean pose scaled, 0.25 to 3) and hold_every (default 1: each pose held that many frames, on "
                      "twos or threes for stop-motion timing, applied last) and relax_arms (default false; true for a person: "
                      "a body capture ends at the wrist, so a hanging arm is set 9 degrees off the body, its shoulder sunk with it, the palm to the "
                      "thigh, the hand trailing the swing and the fingers curled, and a raised hand opens but not flat). Writes out/<name>.blend (the action "
                      "<name> on the armature, frames from 1), out/<name>.glb (modifiers applied, skinned, that one "
                      "animation, no shape keys), out/<name>.curves.jsonl (previs.render's body layer for the same "
                      "figure: {bone, ch, f, v} rows, each bone's rot.w|x|y|z and the root's loc.x|y|z, frames from "
                      "0; the root's loc carries the travel, so give previs one mark or use drift in_place), "
                      "out/motion.json (render.motion.v1 for measure.motion: every bone's "
                      "head, the balls as feet, limited bones as curves) and out/report.json (render.motion_facts.v1: "
                      "bone map, scale, each limb's end-effector error over its length, the largest bone-direction "
                      "error, and each cleanup pass's jerk, skate and penetration before and after).")),
    cpu_row("motion.match", model_output=NO_MODEL, image_label=("motionlib", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=3,
            command=_ops_tools("motion_match_command"), encodes=False,
            params={"path": Param("input", required=True)},
            est=estimate(3, "call", "design estimate: the library's index and features read, one nearest-pose "
                         "search per strip, a join; not yet measured"),
            guidance=("Picks and joins clips from the image's open motion library along a path. path is a JSON file "
                      "(render.motion_path.v1): points [{at: [x, y] in metres on the ground, intent: what the figure "
                      "does from there in words (walk briskly, run, sneak, wave, sit, idle), pace_mps?, hold_s? "
                      "(stand there doing the intent first), go? (how it travels on, when that differs from the hold's intent), face_deg? (heading for a hold: 0 is +Y, 90 is -X, 180 is "
                      "-Y, a figure's front at rest)}], fps (24, 25, 30, 48, 50, 60; default 30), blend (crossfade "
                      "frames, 6 to 30, default 8), start_deg. Each stretch takes the travelling clip whose words and "
                      "speed best fit its intent, entered at its frame nearest the last pose, aimed at the next point "
                      "from where the figure is, re-aimed at least every 4 s; a hold takes a standing clip. Writes "
                      "out/strips.json (render.motion_strips.v1: clip, in, out source frames, start timeline frame "
                      "from 1, blend, heading_deg, at), out/motion.json (render.motion.v1 on the library skeleton, for "
                      "measure.motion) and out/report.json (each choice's text and speed fit, how far the figure ends "
                      "from each point, the worst seam's acceleration over the motion's own 95th percentile, jerk, skate, "
                      "penetration, the clips' licences). Give strips.json to motion.retarget to put it on a figure. "
                      "An image without the library refuses NOT_IN_IMAGE.")),
    cpu_row("motion.layer", model_output=NO_MODEL, image_label=("people", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=3,
            command=_ops_tools("motion_layer_command"), encodes=False,
            declared=("out/layered.bvh", "out/motion.json", "out/report.json"),
            params={"base": Param("input", required=True), "layer": Param("input"), "gesture": Param("id"),
                    "mask": Param("enum", choices=("upper_body", "arms", "left_arm", "right_arm", "head")),
                    "mode": Param("enum", choices=("override", "additive")),
                    "at_s": Param("float", minimum=0, maximum=600), "weight": Param("float", minimum=0, maximum=1),
                    "fade": Param("int", minimum=0, maximum=60), "speed": Param("float", minimum=0.25, maximum=4),
                    "loop": Param("bool"), "palm": Param("bool")},
            est=estimate(1, "call", "design estimate: two motions read, a few thousand rotations blended in numpy"),
            guidance=("Puts a second motion on part of a body, so a figure waves while it walks (worker/people.py, numpy, "
                      "CPU). base is the motion that keeps the feet, hips and travel: a .bvh (video.pose_track's, any "
                      "game_engine, CMU, Mixamo, Rigify, VRoid or VRM naming) or motion.match's strips.json. Name one "
                      "of layer (a second .bvh or strips.json) or gesture (one of the built-in set: wave_right, wave_left, raise_hand_right, raise_hand_left, point_right, point_left, beat_right, beat_left, beat_both, hand_to_chest_right, hand_to_chest_left, stop_palm_right, stop_palm_left, think_right, think_left, open_palms, shrug, clap, nod, shake). mask is "
                      "the bone set the layer takes (upper_body, the default: spine up, head and both arms; arms; "
                      "left_arm; right_arm; head); mode override (default) blends the layer's pose in by weight (0 to "
                      "1, default 1), additive adds the layer's change since its own first frame on top of the base. "
                      "at_s is where the layer starts on the base (default 0); fade (frames, default 8) eases it in "
                      "and out; an arm takes at least 0.6 s to come down, the shoulder first, then the elbow, then the hand, while the "
                      "chest leans off it and the other shoulder drops; speed (0.25 to 4) plays the layer faster or slower; loop repeats it to the base's end. "
                      "A gesture aims the arm in the body's own frame every frame, so it rides the walk's turns. "
                      "Writes out/layered.bvh (motion.retarget's source), out/motion.json (render.motion.v1 for "
                      "measure.motion and measure.gesture) and out/report.json (what was layered, root_kept true when "
                      "the base's travel is untouched, feet_moved_max, jerk, skate and penetration). palm: true "
                      "(with mask right_arm or left_arm) turns the raised hand's palm to the body's front and straightens "
                      "the wrist; send it with a captured wave, whose hand is poorly tracked. The wave, raise_hand and stop_palm gestures do it "
                      "by themselves; the others keep the base's twist. Check the result with measure.gesture.")),
    cpu_row("motion.gesture", model_output=NO_MODEL, image_label=("people", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=4,
            command=_ops_tools("motion_gesture_command"), encodes=False,
            declared=("out/gestured.bvh", "out/motion.json", "out/plan.json", "out/report.json"),
            params={"base": Param("input", required=True), "transcript": Param("input"), "cues": Param("input"),
                    "hand": Param("enum", choices=("right", "left", "both")),
                    "rate": Param("float", minimum=0.5, maximum=8), "offset_s": Param("float", minimum=-2, maximum=2),
                    "fade": Param("int", minimum=0, maximum=30)},
            est=estimate(1, "call", "design estimate: a transcript read and one numpy pass per gesture"),
            guidance=("Gestures with speech, or at times you name, on a base motion (worker/people.py, numpy, CPU). "
                      "base is a .bvh or motion.match's strips.json, as for motion.layer. transcript is "
                      "audio.transcribe's transcript.json: the longest word of each phrase (a pause over 0.3 s ends "
                      "one) gets a beat of hand (right, the default; left; both), its stroke (the hand's lowest point) on "
                      "the word's start, the preparation rising into it, at most rate (default 3) beats in 10 s and 1.2 s apart. cues is "
                      "a .json {cues: [{at_s, gesture, seconds?, weight?}]} of the built-in set: wave_right, wave_left, raise_hand_right, raise_hand_left, point_right, point_left, beat_right, beat_left, beat_both, hand_to_chest_right, hand_to_chest_left, stop_palm_right, stop_palm_left, think_right, think_left, open_palms, shrug, clap, nod, shake; a beat "
                      "is not placed over a cue. offset_s moves everything (the voice's start on the timeline). "
                      "Writes out/gestured.bvh (motion.retarget's source), out/motion.json (render.motion.v1), "
                      "out/plan.json (render.gesture_plan.v1: each gesture, its kind, span, word and stroke time: "
                      "measure.gesture's plan) and out/report.json (as motion.layer's). A hand takes the time its way asks, "
                      "about 0.5 s up and as long down for a wave, at the speeds of three captured waves (CMU motion capture "
                      "database): a gesture cued shorter ends later and its row says asked_s, so cue a wave 0.5 s before its word. "
                      "The gestures are written "
                      "here (CC0), not captured: read them at phone size before a close-up. Fails GESTURE_NO_WORDS.")),
    cpu_row("video.character_reference", model_output=MODEL_DATA, image_label=("characterref", "v2"), state=FILES, seats=SEATS_LIGHT,
            wall=900, default_wall=300, max_files=10, command=_ops_tools("character_reference_command"),
            params={"mode": Param("enum", choices=("prepare", "neutral", "acting", "talking"), required=True),
                    "video": Param("input", required=True), "consent": Param("input", required=True),
                    "recording": Param("input"), "language": Param("enum", choices=("en", "zh")),
                    "photos": Param("argv"), "voice": Param("input"), "speaking": Param("bool"),
                    "head": Param("input"), "reference": Param("input"),
                    "head_fraction": Param("float", minimum=0.125, maximum=0.95),
                    "disclosure_name": Param("input")},
            est=estimate(2, "input_second", "design estimate: CPU landmarks, face matching, decoding and encoding"),
            guidance=("Prepare six reference images and three clips from your own head turn or check a generated take "
                      "against its real front frame. Standalone use requires a consent line (recording, language en or zh), "
                      "and a render.consent.v1 file with face_rights, performance_rights, non_deceptive, disclosure, "
                      "voice_owner for a voice, and the hashes of video, recording, photo1 through photo8 as supplied, "
                      "voice or reference. Only for an owner linked to their own verified tracked account, Product may "
                      "supply its signed render.tracked_self.v1 attestation in consent instead and omit recording. "
                      "Mode prepare takes a 10–30 s head turn, up to eight photos and optional voice. "
                      "Direct uploads require 1080p, including uploads by tracked account owners. Only a post from "
                      "the owner's tracked account can use a 720p minimum, when Product signs sourceKind=tracked_post "
                      "and the exact video hash for prepare. Generated takes still require 1080p. "
                      "Read out/report.json first. If passed, out/img1.jpg through "
                      "img6.jpg and out/clip1.mp4 through clip3.mp4 are the six and three slots. Keep the original video "
                      "for a take over ten seconds. Modes neutral, acting and talking take video, reference (img1), "
                      "head (prepare report), speaking (this shot has speech), optional head_fraction. Inspect the numbers "
                      "and out/sheet.jpg. Never use out/views.jpg until the person approves a passing turn. Mode talking "
                      "can take disclosure_name (a UTF-8 name file) and burn the label into out/disclosed.mp4 after the "
                      "checks pass. Set speaking for speech. Face similarity "
                      "does not prove identity. Missing permission refuses the call before model load.")),
    cpu_row("video.pose_track", model_output=MODEL_DATA, image_label=("posetrack", "v1"), state=SOURCE, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=5,
            command=_ops_tools("pose_track_command"), encodes=False,
            params={"video": Param("input", required=True), "track": Param("enum", choices=("both", "body", "face")),
                    "model": Param("enum", choices=("full", "lite")), "name": Param("id"),
                    "fps": Param("int", minimum=1, maximum=60), "max_seconds": Param("float", minimum=1, maximum=300),
                    "smooth_hz": Param("float", minimum=0, maximum=15),
                    "travel": Param("enum", choices=("image", "in_place")),
                    "hfov_deg": Param("float", minimum=20, maximum=120)},
            est=estimate(1.5, "input_second", "design estimate: MediaPipe's Pose Landmarker (full) and Face "
                         "Landmarker about 40 ms a frame together on CPU, 30 frames a second of clip, plus the decode"),
            guidance=("Markerless motion capture from a filmed person (worker/pose_track.py): MediaPipe's Pose "
                      "Landmarker (model full, or lite) and Face Landmarker, open Apache-2.0 models on CPU, one person; "
                      "no SMPL or InsightFace model. track is both (default), body or face; at most max_seconds "
                      "(default 60) at the clip's rate or fps. Body: the 33 landmarks, low-passed at smooth_hz "
                      "(default 6, 0 off), become a CMU-named skeleton (Hips, LowerBack, Spine, Spine1, Neck, Head, "
                      "shoulders, arms, forearms, hands, legs, feet, toes) whose bones turn as the person's do, twist "
                      "included, from a T pose of the clip's own bone lengths; the root stands on its lowest foot, and "
                      "travel image (default) moves it across and into the picture from the body's size and place in "
                      "the frame (a still camera of horizontal field of view hfov_deg, default 60; in_place keeps it "
                      "still). Writes out/<name>.bvh (name default track; motion.retarget's source, its cmu bone map "
                      "found by itself), out/motion.json (render.motion.v1: score it with measure.motion), "
                      "out/landmarks.json (render.pose_track.v1, every frame as read). Face: the 52 ARKit blendshape "
                      "scores each frame as out/face.json (render.face_curves.v1, face.from_audio's schema: face-derive "
                      "and puppet.render read it). out/report.json gives the frames with a body and a face, the bone "
                      "lengths, the travel and jerk, skate and penetration. Fingers are not tracked; a jump is not "
                      "lifted. A clip where nobody is found writes only the report, saying so. An image without the pose "
                      "models refuses NOT_IN_IMAGE.")),
    cpu_row("face.head_fit", model_output=MODEL_DATA, image_label=("posetrack", "v1"), state=SOURCE, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=2,
            command=_ops_tools("head_fit_command"), encodes=False,
            params={"image": Param("input"), "video": Param("input"),
                    "max_seconds": Param("float", minimum=0.1, maximum=120)},
            est=estimate(0.6, "input_second", "design estimate: MediaPipe's Face Landmarker about 15 ms a 720p picture "
                         "on CPU plus the decode, 30 pictures a second of clip; one picture in about a second"),
            guidance=("A 3D face mesh and the head's pose from one picture (image: png, jpg, webp) or a clip (video, at "
                      "most max_seconds, default 10) with MediaPipe's Face Landmarker (Apache-2.0, 3.7 MB, CPU), one "
                      "face (worker/head_fit.py). Writes out/head.obj (the 478-point face mesh of the first picture "
                      "with a face, MediaPipe's canonical triangles, in picture pixels: x right, y up, z toward the "
                      "camera) and out/fit.json (render.head_fit.v1: every picture's 4x4 transformation matrix placing "
                      "the canonical face model, in centimetres, in the camera's space, so a 3D head or mask can follow "
                      "the shot; the mesh picture's landmarks and its 52 ARKit blendshape scores). The face surface "
                      "only: the back of the head and the hair are not fitted, because the open whole-head models "
                      "(FLAME, the Basel Face Model) are non-commercial. A source with no face writes only fit.json, "
                      "saying so. For a moving body use video.pose_track; for face curves over a clip, its track face. "
                      "An image without the face model refuses NOT_IN_IMAGE.")),
    cpu_row("video.camera_solve", model_output=NO_MODEL, image_label=("camsolve", "v1"), state=SOURCE, wall=1800, default_wall=300, max_files=4,
            command=_ops_tools("camera_solve_command"), encodes=False,
            params={"video": Param("input"), "frames": Param("argv"), "fps": Param("float", minimum=1, maximum=240),
                    "start_s": Param("float", minimum=0, maximum=36000), "count": Param("int", minimum=8, maximum=600),
                    "step": Param("int", minimum=1, maximum=30), "hfov_deg": Param("float", minimum=10, maximum=140),
                    "depth_m": Param("float", minimum=0.01, maximum=100000),
                    "min_solved": Param("float", minimum=0, maximum=1), "max_rms_px": Param("float", minimum=0.1, maximum=20),
                    "min_points": Param("int", minimum=8, maximum=100000),
                    "min_parallax_deg": Param("float", minimum=0, maximum=45),
                    "max_abs_k1": Param("float", minimum=0, maximum=10)},
            est=estimate(0.27, "frame", "design estimate from the 12-09 bench on a t2d-standard-16 (16 AMD vCPU), not yet "
                         "metered live: 120 frames at 960 px solved in 23 to 41 s, median 28 s, over nine plates "
                         "(render-engine.md, Camera solve)"),
            guidance=("A filmed plate's camera, solved from its own pictures so CG can be laid on it "
                      "(worker/camera_solve.py): AliceVision 3.3 (MPL-2.0, no learned weights) on CPU, SIFT features "
                      "matched along the plate and a global structure-from-motion solve, then measured. Name one clip "
                      "as video (start_s, fps when the file has no rate) or the pictures in order as frames (8 to 256, "
                      "one size; fps default 24); count (default 120, the frames solved) and step (every step-th) choose "
                      "them; hfov_deg (default 45) is only the lens's first guess: the solve measures the focal. One "
                      "pinhole lens with a radial k1 for the whole plate, solved. The world: "
                      "the first solved frame's camera at the origin looking along +Y, up +Z, and the points it sees at "
                      "a median depth of depth_m (default 5 m; pictures never give the true scale). Writes "
                      "out/cameras.json (render.camera_solve.v1: the lens at plate size, fx fy cx cy px and k1 on "
                      "focal-normalised coordinates, and each frame's source frame, time, solved, matrix_world "
                      "(Blender's camera) and w2c (world to camera, 3x4, x right, y down, z ahead), reprojection RMS "
                      "and points), out/camera.blend (camera solve_camera keyed every frame from frame 1 at the plate's rate and size, lens on a 36 mm "
                      "sensor, shift from the principal point, and the mesh solve_points; a pinhole: undistort the "
                      "plate by k1 first when it is not small), out/points.ply (the points and their colours) and "
                      "out/metrics.json (studio.report.v1). Blockers: the share of frames solved (min_solved 0.9), "
                      "the reprojection RMS on the 960 px working frames (max_rms_px 1.5) and the points (min_points "
                      "100); warnings: parallax (min_parallax_deg 1; a camera that turns more than it moves) and "
                      "|k1| (max_abs_k1 0.2; on a camera moving straight ahead the focal and the bend trade off). When "
                      "fewer than min_solved of the frames are placed the solve runs once more with the next seed (its "
                      "threads make runs vary) and keeps the better. A failed blocker writes all four files, then fails the call CAMERA_SOLVE_UNRELIABLE naming it: a "
                      "nodal pan, a blurred whip or a plate with nothing fixed to track is refused, never returned as "
                      "a camera. Time grows with the frames solved: about 0.27 s a frame on a 3XL (120 frames about 33 s, "
                      "25 to 43 s by plate; 48 frames about 11 s); a plate smaller than the 960 px working size is "
                      "quicker. To finish under 30 s, solve count 100 or fewer, or step 2 over a longer stretch. An "
                      "image without AliceVision refuses NOT_IN_IMAGE.")),
    # One flat surface followed through a clip (a screen, a sign, a wall): OpenCV in the vision interpreter, no weights.
    cpu_row("video.planar_track", model_output=NO_MODEL, image_label=("planartrack", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT,
            wall=900, default_wall=180, max_files=2, command=_ops_tools("planar_track_command"),
            declared=("out/track.json", "out/check.png"),
            params={"video": Param("input", required=True), "quad": Param("argv", required=True),
                    "ref_frame": Param("int", minimum=0, maximum=599),
                    "feature_region": Param("enum", choices=("ring", "inside", "both")),
                    "model": Param("enum", choices=("homography", "affine", "similarity", "translation")),
                    "max_drift_px": Param("float", minimum=0.1, maximum=20)},
            est=estimate(0.1, "frame", "design estimate, not a live call: two Lucas-Kanade passes and one RANSAC fit a "
                         "frame at 1080p, each end of the clip tracked twice"),
            guidance=("Follows one flat surface (a screen, a sign, a poster, a wall) through a clip of at most 600 "
                      "frames with OpenCV (Apache-2.0) on CPU, no trained weights. quad is the surface's four corners "
                      "on ref_frame (default 0), each 'x,y' in pixels, clockwise from the top left. Writes "
                      "out/track.json: for every frame the four corners, the 3x3 matrix from the reference frame to "
                      "it (row by row) and the points it was fitted to; and out/check.png, the first, reference and "
                      "last frames with the quad drawn, to look at. feature_region says where points are taken: ring "
                      "(default), a band around the quad, for a screen whose picture changes or will be replaced; "
                      "inside, for a printed surface; both. model is the motion fitted: homography (default, a "
                      "surface seen in perspective), affine, similarity or translation, each steadier than the one "
                      "before when the surface barely turns. Each end of the clip is tracked home again from fresh "
                      "points, and drift_px is how far the marked quad's farthest corner lands from where it was "
                      "marked: over max_drift_px (default 1.5) the call fails with the numbers, and so does a frame "
                      "that keeps fewer than 12 points (the surface left the frame, was covered or blurred). The "
                      "track is the motion only: video.corner_pin lays a picture or a clip on it, and a page or a "
                      "Blender scene can place one from the corners.")),
    # A picture or a clip laid on the surface video.planar_track followed: the same file's OpenCV, no weights.
    cpu_row("video.corner_pin", model_output=NO_MODEL, image_label=("cornerpin", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=3, command=_ops_tools("corner_pin_command"), encodes=True,
            params={"video": Param("input", required=True), "track": Param("input", required=True),
                    "insert": Param("input", required=True), "fit": Param("enum", choices=("cover", "contain", "stretch")),
                    "feather": Param("float", minimum=0, maximum=20), "opacity": Param("float", minimum=0.05, maximum=1),
                    "crf": Param("int", minimum=0, maximum=51)},
            est=estimate(0.15, "frame", "design estimate, not a live call: one perspective warp and blend a 1080p frame, piped to libx264"),
            guidance=("Lays a picture or a clip on the flat surface video.planar_track followed (a screen replaced, a "
                      "poster on a wall, a logo on a sign), with OpenCV on CPU. video is the plate that was tracked, "
                      "track its out/track.json, insert a PNG, JPEG, WebP, BMP or TIFF (alpha kept) or a video, "
                      "played from its first frame and holding its last if it is shorter. fit: cover (default) cuts "
                      "the insert to the surface's shape on the reference frame, contain pads it with clear pixels, "
                      "stretch fills the quad whatever its shape. feather (default 1) softens the edge inward by "
                      "that many pixels; opacity defaults to 1. Writes out/pinned.mp4 with the plate's sound, "
                      "out/pin.json and out/check.png, the first, reference and last frames to look at. The last "
                      "frame of the written file is read back and compared with the planned picture inside the "
                      "quad: over 16 levels the call fails. This is the warp and the blend only, in display values: "
                      "nothing passes in front of the insert, so a hand or a pole crossing the surface is covered "
                      "(matte it and lay it back over), and there is no motion blur, reflection, grain or black "
                      "lift match. crf defaults to 16 for H.264; an image without libx264 writes out/pinned.webm.")),
    # A wide clip cropped to a vertical frame that follows the speaker's face: YuNet finds it, our own path, FFmpeg crops.
    cpu_row("video.reframe", model_output=MODEL_DATA, image_label=("reframe", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=3, command=_ops_tools("reframe_command"), encodes=True,
            params={"video": Param("input", required=True), "aspect": Param("enum", choices=("9:16", "4:5", "1:1")),
                    "smooth_s": Param("float", minimum=0.2, maximum=3), "deadband": Param("float", minimum=0, maximum=0.3),
                    "height": Param("int", minimum=240, maximum=2160), "path": Param("input"),
                    "safe_zone": Param("enum", choices=SAFE_ZONE_NAMES)},
            est=estimate(0.05, "frame", "design estimate, not a live call: one YuNet pass on a 640 px frame and one "
                         "FFmpeg crop and encode; untimed until an image build"),
            guidance=("Turns wide footage into a vertical post by following the speaker's face: aspect 9:16 (default), "
                      "4:5 or 1:1, height the output's height in pixels (default 1920). YuNet (MIT, already in the "
                      "image) finds the largest face on every frame of at most 3600 frames, our own code solves the "
                      "crop path and FFmpeg crops and scales; no new weights. The crop holds still until the face "
                      "leaves a band of deadband of the frame's width (default 0.05), then follows, low-passed over "
                      "smooth_s seconds (default 1); a jump of the face by a quarter of the frame is read as a cut "
                      "and the crop starts again there instead of panning; a frame with no face holds the last one. "
                      "Writes out/reframed.mp4 (the source's sound kept), out/crop_path.json (crop [width, height] "
                      "and x, y for every frame) and out/report.json: frames_without_subject, largest_jump_px and "
                      "subject_off_centre_frames (frames whose face left the middle 60% of the crop; aim 0). To "
                      "change the framing, edit crop_path.json and pass it as path: the call renders it without "
                      "solving. Reframe before captions, so text sits on the final frame; with two speakers cut "
                      "between them, the crop follows only the largest face. Rotation metadata is not read. "
                      "safe_zone (reels, shorts, tiktok, pinterest or generic_9x16: measure.layout's "
                      "table, worker/safe_zones.json) adds the frames where the followed face lands under that "
                      "platform's own buttons or caption.")),
    cpu_row("video.hand_check", model_output=MODEL_DATA, image_label=("handcheck", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=300, max_files=1, command=_ops_tools("hand_check_command"), encodes=False,
            params={"subject": Param("input", required=True), "expect_hands": Param("int", minimum=0, maximum=4),
                    "max_hands": Param("int", minimum=1, maximum=4), "every_s": Param("float", minimum=0.04, maximum=60),
                    "max_stills": Param("int", minimum=1, maximum=240)},
            est=estimate(0.3, "input_second", "design estimate, not a live call: one Hand Landmarker pass a still on "
                         "CPU, two stills a second of clip; untimed until an image build"),
            guidance=("Reads the hands in a picture or in a clip's stills (subject; a still every every_s, default 0.5, "
                      "at most max_stills) and says which to look at: MediaPipe's Hand Landmarker (Apache-2.0, 0.01 "
                      "GB, already in the image), on CPU, up to max_hands hands a still (default 2). Writes "
                      "out/report.json: for each still its hands (handedness, the landmarker's score, fingers_ok of "
                      "5, and problems: a finger bone out of proportion to the palm, a joint bent past 120 degrees, "
                      "two fingertips in one place, a low score) and a status: ok, implausible, no_hands, or, given "
                      "expect_hands (the number of hands the frame should show), not_read when fewer are found and "
                      "extra_hand when more; stills_to_look_at lists the times. A measure, not a verdict: the "
                      "landmarker fits a five-fingered hand to what it sees, so it cannot count a sixth finger, and "
                      "on drawn, covered or malformed hands it often finds nothing, which is why a missing expected "
                      "hand is not_read and never a pass. The limits are design values, not measured on filmed "
                      "hands. Run it on every hero frame with a visible hand before the frame is approved.")),
    # Known words (lyrics, a script) placed on the sound: wav2vec2-base-960h's letters and our own CTC alignment, on CPU.
    cpu_row("audio.align", model_output=MODEL_DATA, image_label=("wordsalign", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=2, command=_ops_tools("words_align_command"),
            declared=("out/alignment.json", "out/captions.srt"),
            params={"audio": Param("input", required=True), "text": Param("input", required=True),
                    "language": Param("enum", choices=("en",))},
            est=estimate(0.5, "input_second", "design estimate, not a live call: the model was never run here; untimed "
                         "until an image build"),
            guidance=("Places words you already know (a lyric, a script) on the sound, so captions and lyric videos "
                      "show your spelling and not a recogniser's guess: audio is the voice (any audio or video file, "
                      "at most 600 s), text a .txt file with one displayed line a line. wav2vec2-base-960h (Apache-2.0, "
                      "0.38 GB), on CPU, hears which letter each 20 ms sounds like, and our own code finds the one "
                      "path that spells the text in order. English only (language en, the default): spell numbers "
                      "and signs out, a word with no letter is refused. Writes out/alignment.json, {lines: [{text, "
                      "start_s, end_s, words: [{text, start_s, end_s, score}]}]}, and out/captions.srt, a caption a "
                      "line. score is the mean probability of a word's letters; when more than a tenth of the words "
                      "score under 0.2 the call fails and says so, because the text does not match the sound or the "
                      "voice is buried: for a song, align the separated vocal, not the full mix. Sung vocals are "
                      "unmeasured. When the words are not known, use audio.transcribe instead.")),
    # The two people operations whose weights are pulled on demand (images/weights/<set>.json), never baked: each reads
    # its consent record before a weight is pulled, and answers WEIGHTS_NOT_MIRRORED:<set> until the set is mirrored.
    cpu_row("audio.voice_clone", model_output=MODEL_MEDIA, withheld=NO_COPIED_VOICE, image_label=("voiceclone", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=8, cacheable=True, seats=1, wall=1800,
            default_wall=300, max_files=3, command=_ops_tools("voice_clone_command"),
            declared=("out/voice.wav", "out/report.json"),
            params={"text": Param("input", required=True), "voice": Param("input", required=True),
                    "consent": Param("input", required=True),
                    "temperature": Param("float", minimum=0.05, maximum=2), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)},
            est=estimate(0.4, "output_second", "design estimate, not a live call: the publisher's page gives about 3 "
                         "times faster than real time on 8 CPU cores; the model was never run here, and the first "
                         "call on a machine also pulls 1.94 GB of weights"),
            guidance=("Clones a voice: speaks new English text in a consenting person's own voice from a short sample, with "
                      "Chatterbox Nano (Resemble AI, MIT code and weights, 1.94 GB, pulled onto the machine on the "
                      "first call and never in the image). Use it only for the person's own voice with their "
                      "permission; read the render-box-identity skill first. text is a .txt of 1 to 600 characters "
                      "(send a longer script a paragraph at a time; [laugh], [cough] and [chuckle] are the model's "
                      "own tags); voice is a PCM .wav of 5.5 to 30 s of that one voice, clean, no music; consent is "
                      "the render.consent.v1 .json record: project, document (where the signed permission is "
                      "kept), disclosure, voice_owner, script_rights and non_deceptive all exactly true, and "
                      "inputs holding the sha256 of this voice and this text, so a record cannot be reused for "
                      "another sample. Without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before "
                      "any model loads. temperature (0.05 to 2, default 0.8) and seed (default 0) are the model's "
                      "draw. Writes out/voice.wav (mono, 16-bit, the model's own rate) and out/report.json (hashes, "
                      "the consent record's hash, the watermark reading and the checks to run). Every take carries "
                      "the model's inaudible Perth watermark; the call reads it back and delivers nothing when it "
                      "is missing, so keep the mark and label the published piece as machine-made. Nothing here "
                      "scores the take: compare it to the sample with audio.speaker_match (0.25 or above on every "
                      "window) and hear the words back with audio.line_check. For a stock voice use "
                      "audio.speak.cpu. Fails "
                      "WEIGHTS_NOT_MIRRORED:chatterbox-nano until the weight set is mirrored. Untimed and unheard "
                      "until a real machine runs it.")),
    cpu_row("video.portrait_speak", model_output=MODEL_MEDIA, image_label=("speakstill", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=8, cacheable=True, seats=1,
            wall=1800, default_wall=600, max_files=3, command=_ops_tools("portrait_speak_command"), encodes=True,
            declared=("out/speaking.mp4", "out/report.json"),
            params={"source": Param("input", required=True), "audio": Param("input", required=True),
                    "consent": Param("input", required=True),
                    "head_motion": Param("float", minimum=0, maximum=1.5), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)},
            est=estimate(12.0, "input_second", "design estimate, not a live call: the model's full tier was never run "
                         "here on any machine; its publisher measures only its real-time tier, at 25 frames a second"),
            guidance=("Makes one still or painted face speak a recorded line from the sound alone, with no driving "
                      "clip: Ampixa talkinghead's full tier (Apache-2.0 code and weights, 0.25 GB, pulled onto the "
                      "machine on the first call), a small student of Ditto (Apache-2.0) on LivePortrait's networks "
                      "(MIT), with MediaPipe's face landmarker; it loads no InsightFace model. Use it only with the "
                      "right to the face and the voice; read the render-box-identity skill first. source is the "
                      "still (.png, .jpg or .webp; one face from the front with its mouth closed works best; "
                      "profiles, very small faces and heavy brushwork may fail NO_FACE); audio is a PCM .wav of 0.5 "
                      "to 120 s of one voice (English and Nepali are what its publisher tested); consent is the "
                      "render.consent.v1 .json record: project, document, disclosure, face_rights (the person "
                      "pictured agrees, or the picture is an artwork of no living person), voice_rights and "
                      "non_deceptive all exactly true, and inputs holding the sha256 of this source and this "
                      "audio. Without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any model "
                      "loads. head_motion (0 still to 1.5 lively, default 1) and seed (default 1) shape the head's "
                      "movement; the same inputs and seed are meant to give the same video. Writes out/speaking.mp4 "
                      "(25 frames a second, the line's sound in it) and out/report.json. The file's comment tag "
                      "says AI-generated, which is a label and not a watermark: say so when you publish. Nothing "
                      "here scores the result: read the mouth against the sound with face.readback and the face "
                      "against the still with video.face_match. With a filmed performance to copy, use "
                      "video.portrait_animate; for a 3D or drawn head, face.from_audio. Fails "
                      "WEIGHTS_NOT_MIRRORED:talkinghead until the weight set is mirrored. Untimed and unseen until "
                      "a real machine runs it.")),
    # Several filmed people followed at once, hands and feet included: rtmlib's YOLOX-m and RTMW whole-body, on CPU.
    cpu_row("video.people_track", model_output=MODEL_DATA, image_label=("peopletrack", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=600, max_files=2, command=_ops_tools("people_track_command"), encodes=False,
            declared=("out/people.json", "out/report.json"),
            params={"video": Param("input", required=True), "people": Param("int", minimum=1, maximum=8),
                    "fps": Param("float", minimum=1, maximum=30), "max_seconds": Param("float", minimum=1, maximum=300)},
            est=estimate(4, "input_second", "design estimate, not a live call: a detector and a whole-body pass a frame "
                         "on CPU at 12 frames a second; the models were never run here, untimed until an image build"),
            guidance=("Follows several filmed people at once, each with body, feet, face and both hands (133 points a "
                      "person), where video.pose_track reads one person and no fingers: rtmlib (Apache-2.0) runs "
                      "YOLOX-m and RTMW whole-body (both Apache-2.0, 0.31 GB together) on CPU. people is the most "
                      "followed in a frame (default 2, at most 8; the largest are kept), fps the frames read a second "
                      "(default 12), max_seconds the length read (default 20); at most 3600 frames a call. Writes "
                      "out/people.json: for every frame each person's id, box and 133 points as [x, y, score] in the "
                      "pixels of size (the clip scaled to at most 960 on its long side), with groups naming which "
                      "points are the body, feet, face and each hand; and out/report.json: each id's frames and mean "
                      "hand score. An id is kept while a person stays in view, also when two people cross, and "
                      "starts again after 15 frames out of sight; it is never proof of who a person is. A point "
                      "under 0.3 is not to be trusted. It writes points, not a skeleton clip: for a BVH of one "
                      "person use video.pose_track or video.mocap. Use it only on footage you have the right to "
                      "use, with the documented consent of the people shown.")),
    # -- Real2Sim (worker/real2sim.py, the tool interpreter with Open3D, scikit-image and OpenEXR): a filmed room as a
    # reference world, and the AHa-3D loop (KevinXu02/aha-3d, Apache-2.0) that fits a Blender scene to it.
    cpu_row("real2sim.reconstruct", model_output=MODEL_DATA, image_label=("real2sim", "v1"), state=SOURCE, wall=900, default_wall=180, max_files=336,
            command=_ops_tools("real2sim_reconstruct_command"),
            params={"cameras": Param("input", required=True), "points": Param("input", required=True),
                    "frames": Param("argv", required=True), "geometry": Param("argv", required=True),
                    "indices": Param("numbers", required=True, minimum=0, maximum=599, max_items=32),
                    "objects": Param("input"), "min_pairs": Param("int", minimum=3, maximum=100_000),
                    "max_scale_spread": Param("float", minimum=0.001, maximum=1),
                    "max_depth_error": Param("float", minimum=0.001, maximum=1),
                    "voxel_m": Param("float", minimum=0.001, maximum=1),
                    "tag_size_m": Param("float", minimum=0.005, maximum=10), "tag_id": Param("int", minimum=0, maximum=586)},
            est=estimate(3.0, "call", "estimate from GCE bench runs, 10 Dec 2026, not yet metered live: three 160x120 frames of the "
                         "bake's synthetic room in 1.3 s on an n2-standard-8 (1 s of it Open3D's import); three or eight "
                         "640x480 frames of a TUM office plate in 2.4 to 2.8 s on a g2-standard-8"),
            guidance=("A filmed room as a metric reference world (World v0), on CPU in a few seconds: it joins what "
                      "other ops measured. Run video.camera_solve on the plate, image.geometry (metric depth) on "
                      "the chosen pictures (2 to 32 solved frames, spread along the plate; give it fov_x_deg from the "
                      "solve's lens, 2 atan(width / 2 fx)), and image.segment or video.segment for each object's "
                      "masks, then name them here: cameras and points are camera_solve's out/cameras.json and "
                      "out/points.ply; frames the pictures, geometry each one's out/geometry.npz and indices each one's "
                      "frame index in the solve, three lists in the same order; objects (optional) a .json "
                      "{\"objects\": [{\"name\", \"masks\": {picture: mask.png}}]} (at most 8). The scale: each picture's "
                      "ratio is the median of image.geometry's depth over the solve's at the solve's own points it sees (at least "
                      "min_pairs, 20), and the world's scale is the ratios' median; every depth is then aligned to it. "
                      "image.geometry's metric scale is a learned guess (with the model it used until 14 Dec 2026, two "
                      "TUM office plates with motion-capture cameras gave a world 10 to 14 per cent off). To fix the metres, put an AprilTag (36h11, printed at a size you measure) in the room and give its "
                      "side, the black square's outer edge, as tag_size_m (and tag_id when more than one tag shows): its "
                      "corners, found in every picture and triangulated from the solve's cameras, set the scale (a 0.5 m tag "
                      "about 25 to 30 px wide in three 160x120 pictures: 0.6 per cent off on a local run, 10 Dec 2026, "
                      "and 1.8 per cent on the hosted engine with the depth 15 per cent high, where depth alone was "
                      "15 per cent off, 12 Dec 2026; a larger tag in the picture does better), and "
                      "the depths' own reading stays beside it as depth_scale; fewer than two pictures showing it fails "
                      "REAL2SIM_UNRELIABLE. Without a tag, check a size you know (a door, a table) before trusting "
                      "the metres. A solve with a "
                      "wrong focal shows as disagreeing pictures: 0.27 spread on a TUM plate solved at 47.6 degrees "
                      "for its true 61.7. "
                      "Writes out/world/ for world_create: world.json (render.real2sim.world.v1: scale, each frame's "
                      "picture, aligned depth, masks, lens at its size and OpenCV w2c in metres), cameras.json (the solve "
                      "made metric), frames/, depth/NNNN.npz (depth, float32 m, 0 where none), masks/<object>/, "
                      "reference/points.ply (every picture's depth back-projected, a voxel_m grid, 0.01 m, outliers "
                      "left out) and reference/objects/<object>.ply; out/report.json; out/metrics.json "
                      "(studio.report.v1). Blockers: scale_spread (the farthest picture's ratio from the scale, over "
                      "the scale, max_scale_spread 0.15), frames_scaled (at least 2) and depth_error (the aligned depth's "
                      "median relative error at the solve's points, max_depth_error 0.1); warning: the lens's k1 above "
                      "0.05 (undistort the plate first). A failed blocker writes everything, then fails "
                      "REAL2SIM_UNRELIABLE naming it, as does a solve no picture's depth can scale (fewer than min_pairs "
                      "shared points); a picture that is not a solved frame, or a depth or mask of another size, fails "
                      "the call with the reason. Next: build the scene in a "
                      "Blender session, render it with passes: true from these cameras, and measure it with "
                      "measure.xray.")),
    cpu_row("measure.xray", model_output=NO_MODEL, image_label=("real2sim", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600,
            default_wall=120, max_files=40, command=_ops_tools("measure_xray_command"),
            declared=("out/xray/", "out/queue.json", "out/metrics.json"),
            params={"world": Param("input", required=True), "passes": Param("input", required=True),
                    "residual_scale_m": Param("float", minimum=0.001, maximum=10),
                    "occlusion_m": Param("float", minimum=0.001, maximum=10),
                    "tolerance_m": Param("float", minimum=0.0001, maximum=10),
                    "top_k": Param("int", minimum=1, maximum=16), "min_iou": Param("float", minimum=0, maximum=1)},
            est=estimate(1.0, "call", "estimate from a GCE n2-standard-8 bench, 10 Dec 2026: three 160x120 pairs in 0.7 "
                         "s; not yet metered live"),
            guidance=("How far a Blender scene sits from the filmed room, frame by frame and object by object (the "
                      "AHa-3D X-ray, priority queue and frame proposer, adapted from KevinXu02/aha-3d, Apache-2.0). "
                      "world is real2sim.reconstruct's out/world/world.json, sent with the world's files under their "
                      "folder (world/frames, world/depth, world/masks); passes is blender.render's out/passes.json "
                      "(passes: true) with its depth and object-id files beside it. Each rendered frame pairs with the "
                      "reference frame taken from the same camera (within 0.5 degree and 2 cm), at most 32, rendered "
                      "at that frame's size; none paired, or a lens other than the world's, is XRAY_UNPAIRED. The "
                      "residual is rendered depth minus filmed depth; where the film is nearer "
                      "than the model by more than occlusion_m (0.05 m) the room hides the object and the pixel is left "
                      "out. Writes out/xray/NNNN.png (the frame darkened, its Canny edges in white, the residual red "
                      "where the model is nearer and blue where farther, full at residual_scale_m 0.10 m, each object's "
                      "rendered outline thick and its filmed mask thin), out/queue.json (render.real2sim.queue.v1: "
                      "objects worst first by error, the median absolute residual in residual_scale_m plus one minus "
                      "the silhouette IoU, each with the top_k (3) frames that show it best, unoccluded and off the "
                      "frame's edge) and out/metrics.json (studio.report.v1): blockers paired and depth_m (the median "
                      "absolute residual over every object pixel, tolerance_m 0.05 m), a warning per object whose IoU "
                      "is under min_iou (0.8). Fix the first object in the queue with real2sim.fit_pose or by hand, "
                      "render again and X-ray again.")),
    cpu_row("real2sim.fit_pose", model_output=NO_MODEL, image_label=("real2sim", "v1"), state=SOURCE, wall=600, default_wall=120, max_files=8,
            command=_ops_tools("real2sim_fit_pose_command"),
            params={"mesh": Param("input", required=True), "reference": Param("input", required=True),
                    "dof": Param("enum", choices=("rigid", "rigid_scale", "floor")),
                    "max_shift_m": Param("float", minimum=0, maximum=10),
                    "max_rotation_deg": Param("float", minimum=0, maximum=180),
                    "max_scale": Param("float", minimum=1, maximum=10),
                    "tolerance_m": Param("float", minimum=0.0001, maximum=1),
                    "min_fitness": Param("float", minimum=0, maximum=1),
                    "min_points": Param("int", minimum=8, maximum=1_000_000)},
            est=estimate(3.0, "call", "estimate from a GCE n2-standard-8 bench, 10 Dec 2026: a box mesh onto 4,800 reference "
                         "points in 1.9 s (rigid) and 3.4 s (floor, four yaw seeds); not yet metered live"),
            guidance=("Snaps one object's model onto its reference points: the move (and, asked, the scale) that lays "
                      "it on what was filmed. mesh is the object as it sits in the scene now, in world coordinates "
                      "(.ply, .obj, .stl, .off, .glb or .gltf; a point cloud works too); reference its "
                      "reference/objects/<name>.ply from real2sim.reconstruct. dof: rigid (turn and move, the default), "
                      "rigid_scale (and one scale, within max_scale 1.5) or floor (move along x and y and turn about "
                      "z: an object resting on the floor). Open3D's point-to-plane ICP with a robust loss from a few "
                      "seeds (the identity, and quarter turns about z within max_rotation_deg: 180 for floor, else "
                      "45), then SciPy's bounded soft-L1 least squares over those degrees, max_shift_m (0.5) from where "
                      "it starts (adapted from AHa-3D's pose solver, Apache-2.0). Writes out/pose.json "
                      "(render.real2sim.pose.v1: transform, a 4x4 to multiply onto the object's matrix_world, its "
                      "translation, Blender XYZ Euler angles and scale, before and after), out/report.json and "
                      "out/metrics.json: blockers points (min_points 200), fitness (the share of reference points "
                      "within tolerance_m 0.02 m of the model, min_fitness 0.6) and rms_m; warnings improved, "
                      "ambiguous (another turn at least 30 degrees away fits almost as well: a symmetric object, check "
                      "its front) and bound (a bound stopped the fit).")),
    cpu_row("real2sim.fit_light", model_output=NO_MODEL, image_label=("real2sim", "v1"), state=SOURCE, cacheable=True, seats=SEATS_LIGHT, wall=600,
            default_wall=120, max_files=8, command=_ops_tools("real2sim_fit_light_command"),
            params={"reference": Param("input", required=True), "basis": Param("argv", required=True),
                    "lights": Param("argv", required=True), "ambient": Param("input"), "mask": Param("input"),
                    "colour": Param("bool"), "tolerance": Param("float", minimum=0.001, maximum=1),
                    "min_pixels": Param("int", minimum=1, maximum=100_000_000),
                    "max_gain": Param("float", minimum=0.001, maximum=1_000_000)},
            est=estimate(1.0, "call", "estimate from a GCE n2-standard-8 bench, 10 Dec 2026: two lights and an ambient on "
                         "160x120 renders in 0.8 s; not yet metered live"),
            guidance=("Each light's power, and optionally its colour, that make the scene's render match the filmed "
                      "frame: light adds, so this is one bounded linear least squares (SciPy's BVLS), not a render "
                      "loop. Render the scene once per light with that light alone (blender.render, format OPEN_EXR, "
                      "at the reference frame's camera and size) and name those renders as basis, the lights' names "
                      "in the same order as lights (1 to 16), the world lit by nothing else as ambient (optional, an "
                      ".exr) and a .png mask of the pixels to fit (optional: leave out the windows and what the scene "
                      "does not model). reference is the filmed frame: a linear .exr, or a picture decoded through the "
                      "sRGB curve; pixels at 0.98 or brighter are clipped and left out. Each gain is between 0 and "
                      "max_gain (100); colour (false) solves red, green and blue apart and gives each light's tint and "
                      "its colour temperature. Writes out/lights.json (render.real2sim.lights.v1: multiply each "
                      "light's energy by its gain, and with colour set its colour; exposure_stops, the one camera "
                      "exposure that moves them all), out/fit.png (reference, model and their difference), "
                      "out/report.json and out/metrics.json: blockers pixels (min_pixels 1,000) and rel_rmse (the "
                      "model's RMS error over the reference's RMS, tolerance 0.1); warnings conditioned (two lights "
                      "this view cannot tell apart) and bound (a gain at 0 or max_gain).")),
    cpu_row("real2sim.mjcf", model_output=NO_MODEL, image_label=("real2simmjcf", "v1"), state=DERIVED, seats=SEATS_LIGHT,
            wall=900, default_wall=180, max_files=room(9), command=_ops_tools("real2sim_mjcf_command"),
            declared=("out/scene.xml", "out/meshes/", "out/scene.json", "out/report.json"), params=_REAL2SIM_MJCF,
            est=estimate(20.0, "call", "design estimate, not a live call: a Poisson surface of a part's points at "
                         "depth 8 takes a few seconds in Open3D; a mesh part, the joint fit and the XML take well under "
                         "one"),
            guidance=("Assembles reconstructed parts into one MuJoCo scene with each moving part's joint fitted from "
                      "how it moved between captures (NumPy; Open3D surfaces point clouds), on CPU. parts lists the "
                      "part files (.obj meshes, or .ply meshes or point clouds: real2sim.reconstruct's "
                      "reference/objects/<name>.ply) in world coordinates of the first captured state; scene is a "
                      ".json {parts: [{name, file, parent, poses, joint, density, mass}], ground}: poses are 4x4 "
                      "transforms (16 numbers) taking the part from the first state to each later one, "
                      "real2sim.fit_pose's transform for the part between two captures (a drawer pulled, a door "
                      "opened); joint auto (a child's default) fits a hinge when the part turns past 2 degrees "
                      "relative to its parent (axis, axis point by least squares over every state, range the angles "
                      "seen), else a slide past 5 mm (axis the motion's principal direction, range the distances "
                      "seen), else fixed; hinge, slide, fixed or free (a loose root object) force the type. A point "
                      "cloud is surfaced by screened Poisson and reduced to triangles (20,000). Writes out/scene.xml "
                      "(bodies nested by parent, one mesh geom each, collided by its convex hull, mass from density "
                      "(500 kg/m3) or mass, a ground plane under the lowest point unless ground is false), "
                      "out/meshes/<name>.obj, out/scene.json (each joint's axis, point, range and residual: a hinge's "
                      "slip along and off its axis, a slide's motion off its axis; each part's volume) and "
                      "out/report.json. Then physics.run on scene.xml, mesh.collision_set for a concave part and "
                      "measure.xray against the reconstruction.")),
    cpu_row("puppet.render", model_output=NO_MODEL, image_label=("puppet", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=96,
            command=_ops_tools("puppet_command"), encodes=True,
            params={"rig": Param("input", required=True), "curves": Param("input"), "motion": Param("input"),
                    "face": Param("input"), "audio": Param("input"), "frames": Param("int", minimum=1, maximum=7200),
                    "view": Param("enum", choices=("front", "side")),
                    "face_start": Param("int", minimum=0, maximum=7200), "name": Param("id")},
            est=estimate(0.03, "frame", "design estimate: Pillow draws a dozen parts on a 1080p frame and FFmpeg "
                         "encodes it"),
            guidance=("A 2D cut-out puppet driven by the files the 3D figures use (worker/puppet.py's docstring). rig "
                      "is render.puppet_rig.v1: size, fps, background (#rrggbb or a picture), px_per_m, ground_y and "
                      "parts [{id, image, pivot (in its picture), at (in its parent's picture, or the frame), parent?, "
                      "z?, rot?, scale?, sprites? {name: picture}, joint?, toward?, aim?, contact?, limits?, bend? {to, "
                      "from, until, cells?}}], with "
                      "mouth {part, channel? (jawOpen), sprites [[sprite, from_value]]}, blink {part, sprite, "
                      "channels?, above?} and follow (a motion joint the root part travels with). Every picture is one "
                      "of the call's inputs. Drivers, each optional: curves (.curves.jsonl rows {part, ch: rot|x|y|"
                      "scale|sprite, f, v}, linear between keys), motion (video.pose_track's, motion.match's or "
                      "motion.retarget's motion.json, or a .bvh, seen from view front or side: a part with joint, "
                      "toward and aim lies along that bone on screen) and face (a render.face_curves.v1 face.json from "
                      "face.from_audio, so a voice moves the mouth, or from video.pose_track; face_start is the frame "
                      "its first frame is on). bend is a mesh deform: the part's picture becomes a strip of cells quads "
                      "(default 12) from from to until (points in its picture), each vertex skinned toward its child "
                      "part to by its share of that way, so an elbow or a tail bends instead of hinging; a view "
                      "swap is a sprite key. audio is muxed in; frames defaults to the longest driver. Writes "
                      "out/<name>.mp4 (name default puppet; .webm without H.264), out/motion.json (render.motion.v1: "
                      "every pivot and contact point in metres, the parts' screen angles with their limits, for "
                      "measure.motion) and out/report.json (what drove each part, the mouth sprite each frame, the "
                      "first, middle and last frames' pixel SHA-256: the same inputs draw the same pixels). Save out/ "
                      "in a world after each rig or curve edit and run world_render_diff on the clip to measure what "
                      "the edit changed on screen.")),
    cpu_row("audio.speaker_match", model_output=MODEL_DATA, state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
            command=_ops_tools("speaker_match_command"), encodes=False, warm=_model_state,
            params={"subject": Param("input", required=True), "reference": Param("input", required=True)},
            est=measured(5.0, "input_second", "live 12-01 on 3XL's 16 vCPU: 3.4 s of speech in 16 s on a machine just made, "
                         "nearly all of it the model's first read"),
            guidance=("Measures whether a recording (subject) sounds like the speaker of a reference: SpeechBrain's ECAPA-TDNN "
                      "(Apache-2.0), on CPU. Writes out/report.json: a cosine for the whole and for each 3 s of speech, and "
                      "the worst. The same speaker is 0.25 and above by SpeechBrain's own figure; a match well above it on "
                      "every window is a good take. Send many takes of one voice as one call with items: the model and the reference are "
                      "read once. Reads the first ten minutes. Music and noise lower it: clean the take "
                      "first with audio.clean. Never proof of who a person is.")),
    # -- directed dialogue (worker/voice_direction.py): every row writes out/metrics.json, a studio.report.v1 envelope
    # whose score a failed blocker makes 0 -------------------------------------------------------------------------
    cpu_row("audio.line_check", model_output=MODEL_DATA, image_label=("dialogue", "v1"), state=READS, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=2,
            command=_ops_tools("line_check_command"), declared=("out/check.json", "out/metrics.json"),
            params={"audio": Param("input", required=True), "script": Param("input", required=True),
                    "plan": Param("input"), "line": Param("id"), "offset_s": Param("float", minimum=0, maximum=3600),
                    "length_s": Param("float", minimum=0.1, maximum=600), "fps": Param("int", minimum=1, maximum=240),
                    "language": Param("id"), "max_wer": Param("float", minimum=0, maximum=1),
                    "max_onset_frames": Param("float", minimum=0, maximum=48)},
            est=estimate(1.0, "input_second", "design estimate: whisper.cpp's small model on CPU, as audio.transcribe"),
            guidance=("Checks a rendered line: it is heard back with whisper.cpp (the image's transcriber) and scored "
                      "against its script. audio is the take, a mix or a video (its first audio stream; offset_s and "
                      "length_s pick the line's window in a longer file). script is the line's studio.direction.v1 "
                      ".json (or a studio.timeline.v1 whose voice clips carry lines), line its id when the script holds "
                      "more than one. Blockers: wer, the word error rate after case and punctuation are dropped, at most "
                      "max_wer (default 0.1); onset, given plan (audio.direct's out/plan.json), the 90th percentile of "
                      "each heard word's onset error against its planned onset, at most max_onset_frames (default 3) "
                      "at fps (the script's, default 24); and slot, given a plan and a line with slot_s, the take's "
                      "length within a frame of its slot. Without a plan the onset lane is not_applicable. Writes "
                      "out/check.json (the heard words with their times, each word's error) and out/metrics.json. "
                      "whisper.cpp's word times are good to about 50 ms, so a frame or two of error is the reader's; "
                      "the limits are starting points to calibrate on live renders.")),
    cpu_row("audio.dialogue_time", model_output=MODEL_DATA, image_label=("dialogue", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=180, max_files=3,
            command=_ops_tools("dialogue_time_command"), declared=("out/scene.wav", "out/timing.json", "out/metrics.json"),
            params={"turns": Param("input", required=True)},
            est=estimate(0.3, "input_second", "design estimate: Silero VAD (about 1 ms a 32 ms window on one core) "
                         "twice over each take, and NumPy"),
            guidance=("Places a scene's lines on one clock by their turn timing and reads it back. turns is a .json "
                      "input, studio.turns.v1: {fps (default 24), turns: [{take, speaker, gap_s or at_s, interrupt, "
                      "id}]}, 2 to 32 turns in order, each take one of the call's inputs. gap_s is the time from the "
                      "previous turn's speech end to this turn's speech start (default 0; negative overlaps); at_s "
                      "puts this turn's speech start on the scene's clock; interrupt true cuts the previous speaker 0.15 "
                      "s after this one starts, with a 30 ms fade. Speech in each take is found with Silero VAD (MIT), "
                      "so silence at a take's head or tail does not shift it. Writes out/scene.wav (48 kHz mono, "
                      "the turns summed, lowered only if it would clip), out/timing.json (studio.timing.v1: each "
                      "turn's start, speech on and off in seconds and frames, and the overlaps) and out/metrics.json. "
                      "Blockers: gaps, every turn's speech heard within a frame of where it was planned; interrupts, "
                      "each cut speaker silent within a frame of the cut. A warning: gap_band, the scene's median gap "
                      "between -0.1 and 0.5 s (people answer in about 0.2 s). It measures speech activity; it predicts "
                      "no turn-taking (VAP is not in the image).")),
    cpu_row("audio.voice_consistency", model_output=MODEL_DATA, image_label=("dialogue", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
            command=_ops_tools("voice_consistency_command"), declared=("out/metrics.json",),
            params={"takes": Param("argv", required=True), "speakers": Param("argv", required=True),
                    "min_cosine": Param("float", minimum=0, maximum=1)},
            est=estimate(1.5, "input_second", "estimate from audio.speaker_match's measurement (live 12-01 on 3XL's 16 "
                         "vCPU, 3.4 s of speech in 16 s, nearly all the model's first read) for one embedding a take"),
            guidance=("Scores whether each character sounds the same across lines: SpeechBrain's ECAPA-TDNN (Apache-2.0, "
                      "83 MB), on CPU. takes lists 2 to 32 of the call's inputs (any audio or video, the first ten "
                      "minutes of each), and speakers the character of each, in the same order. Each take is compared "
                      "with the mean of its character's other takes. Blocker: same_character, every take at least "
                      "min_cosine (default 0.25, SpeechBrain's own same-speaker figure). Warnings: consistent, every "
                      "take at least 0.5; distinct_characters, no two characters' means at 0.5 or above. Writes "
                      "out/metrics.json with each take's cosine and each character's worst. A designed voice drifts a "
                      "little from line to line: speak a low take again with the same voice and the next seed. A "
                      "measure, never proof of who speaks.")),
    cpu_row("audio.adr", model_output=MODEL_DATA, image_label=("dialogue", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=4,
            command=_ops_tools("adr_command"),
            params={"mix": Param("input", required=True), "line": Param("input", required=True),
                    "start_s": Param("float", required=True, minimum=0, maximum=3600),
                    "end_s": Param("float", required=True, minimum=0.1, maximum=3600),
                    "guide": Param("input"), "bed": Param("input"), "fps": Param("int", minimum=1, maximum=240),
                    "max_frames": Param("int", minimum=24, maximum=1800)},
            est=estimate(0.8, "input_second", "design estimate: FFmpeg's atempo and NumPy on the window, and on a video "
                         "Face Landmarker twice, about 15 ms a frame on CPU"),
            guidance=("Replaces one line inside a finished mix or a video's sound with a new take and matches it to the "
                      "old line and to the lips. mix is the audio or video; start_s and end_s the window the old line "
                      "fills; line the new take. guide (optional) is the dialogue stem on the mix's clock, which the old "
                      "line is measured on (else the mix's own window); bed (optional) the music and effects stem on "
                      "the same clock, laid back under the new line (without it the window is silent but for the new "
                      "line, faded over 20 ms at each edge). The new speech is stretched to the old line's length "
                      "(FFmpeg's atempo, at most 0.8 to 1.25 times), put on the old line's onset and moved by the "
                      "best match of the two loudness envelopes (within 0.5 s). On a video, Face Landmarker "
                      "(face.readback) reads the mouth against the new sound, the line is moved once by the lag found, "
                      "and the mouth is read again. Writes out/mix.wav (48 kHz mono), out/adr.mp4 on a video (the "
                      "picture copied, out/adr.mkv where the image has no H.264), out/report.json and "
                      "out/metrics.json. Blockers: onset, the new speech within 2 frames of the old at fps (default "
                      "24); lips, on a video with a face, the lag within a frame after the move. A warning: length, "
                      "within a frame and not clamped. Read the words back with audio.line_check. For a drawn or 3D "
                      "face, make its curves from the new take with face.from_audio instead.")),
    # -- story and interactive (worker/story.py, worker/play.py): every row writes out/metrics.json, a studio.report.v1
    # envelope whose score a failed blocker makes 0 ------------------------------------------------------------------
    cpu_row("story.compile", model_output=NO_MODEL, image_label=("story", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=80,
            command=_ops_tools("story_compile_command"),
            declared=("out/story.ink", "out/paths.json", "out/report.json", "out/metrics.json", "out/previs/",
                      "out/direction/"),
            params={"story": Param("input", required=True)},
            est=estimate(5, "call", "design estimate: a state walk of at most 5000 states in Python and one inkjs "
                         "compile in Node; not yet measured"),
            guidance=("Compiles one story source into the forms the other ops take, and checks it on every path. "
                      "story is a .json input, studio.story.v1: title, fps, cast {id: {name, voice (an audio.direct "
                      "voice) or design, height_m}}, places {id: {marks {character: [x, y]}}}, props [ids], facts "
                      "[ids], start {scene, at {character: place}, holds {character: [props]}, knows {character: "
                      "[facts]}}, and scenes [{id, place, enter [characters], beats, then choices [{text, to, needs, "
                      "effects, canonical}] or next or end (an ending's id)}]. A beat {id, ...} is a line {speaker, "
                      "to, text, direction, curve} or an action with who, plus needs ({character: {at, holds, "
                      "knows}}), uses (props in hand), effects (move, take, give, drop, learn), tells (facts passed "
                      "to everyone present) and shot {size, focal_mm}. Ids are letters, digits and _ (at most 40). "
                      "Writes out/story.ink (ink, MIT, for branching dialogue: one knot a scene, tags #line #scene "
                      "#speaker #shot #choice #ending, variables for where everyone is, who holds what and who knows "
                      "what), out/previs/scene_NN.json and panels_NN.json for previs.render and board.from_previs (the "
                      "first path to an ending, at most 16 shots a file, the camera kept on one side of the line), "
                      "out/direction/NN.json for audio.direct (at most 12 lines a file), out/paths.json "
                      "(studio.story_paths.v1: every path to an ending, each break with the path that reaches it), "
                      "out/report.json and out/metrics.json. Blockers: continuity (on every path, nobody speaks to "
                      "someone absent, uses a prop they do not hold, says what they do not know, or acts away from "
                      "their place; each break names its code, beat and path), dead_ends (no scene without a way on "
                      "that is not an ending), endings (at least one reachable) and ink_compiles (inkjs compiles the "
                      "ink). Warnings: beat_coverage (every beat reached), endings_reached (every declared ending) and "
                      "walk_complete (the walk was not cut at 5000 states). Play the ink with interactive.play.")),
    cpu_row("interactive.play", model_output=NO_MODEL, image_label=("story", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=35,
            command=_ops_tools("interactive_play_command"),
            declared=("out/play.json", "out/play_log.jsonl", "out/metrics.json", "out/checkpoints/"),
            params={"project": Param("input", required=True), "engine": Param("enum", choices=("ink", "godot", "web")),
                    "policy": Param("enum", choices=("explore", "script", "random")), "input_script": Param("input"),
                    "story": Param("input"), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                    "runs": Param("int", minimum=1, maximum=64), "max_states": Param("int", minimum=1, maximum=5000),
                    "timeout_s": Param("int", minimum=10, maximum=1700)},
            est=estimate(30, "call", "design estimate: an ink walk in Node, or two headless runs of a small game at "
                         "fixed steps; not yet measured"),
            guidance=("Plays an interactive piece headless and reports what a player can reach. project is one of the "
                      "call's inputs: an ink story (.ink or compiled .json, from story.compile), a Godot 4 project "
                      "(.zip holding project.godot, or an exported .pck), or a web build (.zip holding index.html); "
                      "engine is read from the name unless given. ink: policy explore (default) walks every state "
                      "breadth first from saved states up to max_states (default 2000), script follows input_script's "
                      "choices (indexes or choice texts), random plays runs (default 8) seeded playthroughs. Blockers: "
                      "dead_ends (a state with no choice that is not an ending), softlocks (states from which no "
                      "ending can be reached, on a complete walk), endings (at least one) and, given story (the "
                      "studio.story.v1 the ink was compiled from), continuity (the ledger replayed along every path "
                      "by the ink's tags). "
                      "A kaplay game (kaplay 3001.0.19, MIT; the image's /opt/tools/vendor/kaplay.js, copied into the zip as vendor/k"
                      "aplay.js by a sandbox.run step, and loaded as a classic script, not a module, since a file: page cannot import"
                      " modules) plays with drive page: its requestAnimationFrame loop runs on the player's clock, press steps reach "
                      "its onKeyPress handlers, and the game writes its state into the DOM (body data attributes) for dom assertions."
                      " Measured 14 Dec 2026 on the CPU image: a kaplay 3001.0.19 page where seven ArrowRight presses move a box 40 p"
                      "x each reached the goal by tick 50 of 60, and interactive.play passed determinism, softlocks, runtime errors a"
                      "nd every dom assertion (score 1.0). Best for a playable 2D prototype written in one page. Not for a 3D or phys"
                      "ics-heavy game: use a Godot project. "
                      "Godot and web: two runs from the same seed at fixed steps, by "
                      "input_script (studio.input_script.v1: fps 60, ticks 600, stall_ticks 240, hold_ticks 12, "
                      "inputs [{tick, action, down}], milestones [{name, key, equals or at_least}] with keys as dot "
                      "paths into the game's state, goal (a milestone's name), assertions [{tick, key, equals}]) or "
                      "seeded random actions every hold_ticks from the game's own input map. "
                      "Blockers: determinism (both runs' state hashes agree tick by tick), softlocks (no state change "
                      "for stall_ticks while input is given), runtime_errors, assertions and goal. A Godot game puts "
                      "its state in get_state() on a node in group render_state (else every node's position is read); "
                      "a web page exposes window.__game {step(dt), sendAction(name, down), getState(), actions}, and "
                      "its clock and Math.random are driven by the player. A web page that is not a game (a site, a "
                      "form, an app screen) is played with the script's drive page: steps [{tick, do: click, hover, "
                      "type (selector, text), press (key), select (selector, value) or scroll (dx, dy)}] act on its "
                      "DOM, its setTimeout, setInterval and requestAnimationFrame run on the player's clock, CSS "
                      "transitions and animations are cut to their end state, and only file:, data: and blob: "
                      "requests load. In either drive, viewport [w, h] (default 1280x720) sizes the page, dom "
                      "[{tick, selector, and one of count, text, contains, visible, or attr with value}] reads the "
                      "first match at its tick (blocker dom_assertions), and checkpoints [{tick, name, reference, "
                      "max_mismatch}] (at most 32) save out/checkpoints/<name>.png, each diffed against its "
                      "reference (a .png among the call's inputs): blocker reference_diff fails a size change or more "
                      "than max_mismatch (default 0.01) of the pixels off by more than 16 of 255. A step that cannot "
                      "run is a runtime error. Web builds run in the image's Chrome through puppeteer-core (the "
                      "HyperFrames install), not Playwright, which the image lacks. A web build whose index.html names "
                      "vendor/<library> (kaplay.js, p5.min.js, vizzu/, ...) without carrying it gets the image's copy "
                      "beside it, as web.capture does. A KAPLAY game (vendor/kaplay.js, KAPLAY 3001.0.19, MIT) is played "
                      "with the page drive: its loop runs on requestAnimationFrame, which that drive runs on the "
                      "player's clock, and press steps reach its onKeyPress handlers; mirror its outcome into the DOM "
                      "(for example body data-won) and check it with dom. Best for a quick arcade or platform prototype "
                      "with sprites, bodies and collisions. Not for a game bound for consoles or app stores: use a "
                      "Godot project. Writes "
                      "out/play.json (studio.play.v1), out/play_log.jsonl (each state or tick) and out/metrics.json. "
                      "Godot is in images built with the second tool wave. A web or Godot call is refused NOT_IN_IMAGE "
                      "on an image whose bake did not pass that engine's case.")),
    cpu_row("material.synth", model_output=NO_MODEL, image_label=("material", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=10,
            machines=CPU_ONLY, command=_ops_tools("material_synth_command"), encodes=False,
            declared=tuple(f"out/{name}" for name in ("albedo.png", "normal.png", "roughness.png", "metallic.png",
                                                       "height.png", "preview.png", "material.json", "pb_material.py",
                                                       "pb_materials.json", "metrics.json")),
            params={"graph": Param("input", required=True), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)},
            est=estimate(3, "call", "design estimate: NumPy fields at 1024 px (five octaves of noise, a 3x3 cell "
                         "search) and five PNGs written; not yet measured"),
            guidance=("Draws a tileable physically based material from a graph of real material names and checks it. "
                      "graph is a .json input, studio.material_graph.v1: name, size (128 to 2048, a power of 2, "
                      "default 1024), seed, tile_m (metres one tile spans), base (a measured material by name, from "
                      "Physically Based's CC0 table of 122: Brick, Concrete, Rust, Iron, Stainless Steel, Gold, "
                      "Marble, Office Paper, Plastic (PVC), Skin III...), pattern (none, noise: patches of second "
                      "where noise passes amount; bricks: rows (even) x cols, every other row offset, joint the "
                      "joint's share of a brick's height, second the joint; tiles: the same unoffset; cells: about "
                      "cells stones with second between), second, scale (noise period), variation and "
                      "roughness_variation (0 to 0.3), relief_mm, dirt (0 to 0.4, darkens hollows) and objects "
                      "(Blender object names). Every field is exactly periodic, so the maps tile by construction. "
                      "Writes out/albedo.png (sRGB), normal.png (OpenGL), roughness.png, metallic.png, height.png "
                      "(16-bit), preview.png (2x2 tiled), material.json (studio.material.v1: each material's measured "
                      "values and Principled BSDF inputs), pb_material.py with pb_materials.json (the Blender helper: "
                      "run as blender.render's script beside the maps it builds the material and puts it on the "
                      "graph's objects; imported, pb_material(base='Gold') is a Principled BSDF from the measured "
                      "values) and out/metrics.json. Blockers: seamless (every map's wrap edge steps no more than "
                      "1.25x its largest inner step between neighbouring rows or columns) and physical_range (albedo within 0.3x to 1.5x "
                      "of the named materials' measured span, its mean within 25% of their measured mean, metalness "
                      "and roughness as measured). Warning: normals_unit. An unknown name is refused with the "
                      "nearest names.")),
    cpu_row("video.depth", model_output=MODEL_DATA, state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=1200, max_files=3,
            command=_ops_tools("depth_command"), encodes=True,
            params={"video": Param("input", required=True), "max_frames": Param("int", minimum=1, maximum=480),
                    "side": Param("int", minimum=160, maximum=1280)},
            est=measured(1.2, "frame", "live 12-01 on 3XL's 16 vCPU: 24 frames of 360p in 28 s on a machine just made"),
            guidance=("Estimates relative depth for each frame of a clip with Video Depth Anything Small (Apache-2.0), steady "
                      "over time, on CPU. Writes out/depth.mkv (16-bit grey, lossless), out/depth.mp4 to look at (near is "
                      "white; out/depth.webm on an image without x264) and out/report.json. Depth is relative over the whole "
                      "clip, never metres. At most max_frames frames (default 120) and side pixels on the long side (default "
                      "1280).")),
    cpu_row("image.inpaint", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
            command=_ops_tools("inpaint_command"), encodes=False,
            params={"image": Param("input", required=True), "mask": Param("input", required=True),
                    "grow": Param("int", minimum=0, maximum=32)},
            est=measured(15.0, "image", "live 12-01 on 3XL's 16 vCPU: one 720p picture in 15 s on a machine just made"),
            guidance=("Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU. mask is the "
                      "picture's size, white on what to remove (image.segment makes one); it is grown by grow pixels (default "
                      "4). Writes out/filled.png, every pixel outside the grown mask unchanged, and out/report.json. The "
                      "model draws 512 pixels across the hole's surroundings: a hole over about 250 pixels wide is drawn "
                      "smaller and enlarged, so it looks soft. The fill is invented. One still only: to remove "
                      "something from a shot use video.inpaint, never this on each frame.")),
    cpu_row("image.depth_layers", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=600, max_files=2,
            command=_ops_tools("depth_layers_command"), encodes=False,
            params={"image": Param("input", required=True), "depth": Param("input"),
                    "layers": Param("int", minimum=2, maximum=8), "reveal": Param("int", minimum=0, maximum=256),
                    "plate_fill": Param("enum", choices=("lama", "edge"))},
            est=estimate(40.0, "image", "design estimate: one Video Depth Anything Small pass (video.depth's 1.2 s a "
                         "360p frame at 518 px) and one LaMa fill (image.inpaint's 15 s) on 16 vCPU, plus the edge "
                         "carry; a given depth picture skips the model"),
            guidance=("Splits one flat picture (a comic panel, a painting, a poster) into 2 to 8 depth layers for a "
                      "parallax move. depth is a grey picture of the same size, near is white (drawn by hand, or "
                      "video.depth's out/depth.mkv frame); without it depth is estimated with Video Depth Anything Small "
                      "(Apache-2.0), the model video.depth runs. The depth is cut into layers bands (default 4) by "
                      "one-dimensional k-means started at equal-area cuts (evenly over the range when those repeat), "
                      "so drawn planes (sky, hills, figure, foreground) fall into their own band; an empty band is dropped. Writes out/layer_00.png (the "
                      "farthest) to out/layer_NN.png (the nearest), each RGBA: its own pixels exactly, plus its edge "
                      "colours carried reveal pixels (default 24) under the nearer layers so a move shows no gap; "
                      "layer_00 is a whole plate, the part nearer layers hide filled with LaMa (plate_fill lama, the "
                      "default, the model image.inpaint runs) or with carried edge colours (edge). Also out/depth.png "
                      "(16-bit) and out/report.json: each layer's depth range, share and invented pixels, and "
                      "reassembled_max_abs_diff, the largest difference between the layers stacked back to front and "
                      "the art, 0 when the split is exact. Every filled or carried pixel is invented. Best for "
                      "flat art a camera must move through (motion comic, 2.5D poster). Not for a live-action shot: "
                      "use video.depth with video.segment; not for one object's cut-out: use image.cutout.")),
    cpu_row("image.camera_move", model_output=MODEL_MEDIA, image_label=("cameramove", "v1"), state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=1200, default_wall=300, max_files=4,
            command=_ops_tools("camera_move_command"), encodes=True,
            params={"image": Param("input", required=True), "depth": Param("input"),
                    "move": Param("enum", choices=("push_in", "pull_out", "slide_left", "slide_right", "rise", "handheld")),
                    "seconds": Param("float", minimum=0.2, maximum=15), "fps": Param("int", minimum=12, maximum=60),
                    "width": Param("int", minimum=256, maximum=2160), "height": Param("int", minimum=256, maximum=2160),
                    "strength": Param("float", minimum=0.05, maximum=2), "handheld": Param("float", minimum=0, maximum=2),
                    "seed": Param("int", minimum=0, maximum=1_000_000), "fill": Param("enum", choices=("lama", "carry")),
                    "keep_layers": Param("bool")},
            est=measured(70, "call", "live 12-22, 3XL (16 cores) and f32ads_v7, through sandbox.run: 3 s at 1080x1920 and 30 fps from "
                          "one still took 30 to 62 s in the program in eleven clips (the models 17 to 33, what lies behind 5 "
                          "to 11, the frames 4 to 24); ten whole calls took 38 to 176 s on the machine, seven of them over 60"),
            guidance=("One still picture becomes a short clip in which the camera truly moves: near things pass before far "
                      "ones, as from a phone in a hand. For a film made of stills, a product picture, a photo of a room. "
                      "move is push_in (default), pull_out, slide_left, slide_right, rise or handheld (stands still, only "
                      "sways); seconds (default 3), fps (30), width and height (1080 x 1920; the still is cropped to fit, and "
                      "what it has beside the crop is room for the move). handheld (0 to 2, default 0.5) adds a hand's "
                      "sway, seed picks which. Distance is read with Video Depth Anything Small and the outline of what "
                      "stands in front with BiRefNet lite; depth (grey, near is white) replaces the reading. What comes free "
                      "behind an outline is drawn by LaMa (fill lama) or carried from the far side (carry). strength 1 is "
                      "14 cm forward or 10 cm sideways over the clip, and is held to what the picture can carry: a move that "
                      "would lay free more than 1% of the long side, zoom past 1.14 or leave the picture is made smaller, "
                      "never worse, and out/report.json says so (strength_used, made_smaller, measured, passed). Writes "
                      "out/move.mp4 (move.webm without x264) and out/report.json; keep_layers adds out/depth.png and "
                      "out/behind.png. Nothing in the picture moves by itself: a person stays frozen, so keep it to about "
                      "3 s. Distances are assumed, not measured. For flat art in drawn planes use image.depth_layers; for a "
                      "large move or a new angle build the place in 3D (previs.render).")),
    cpu_row("image.watermark", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
            command=_ops_tools("watermark_command"),
            params={"image": Param("input", required=True), "payload": Param("id"), "payload_bits": Param("id"),
                    "strength": Param("float", minimum=0.2, maximum=2.0),
                    "format": Param("enum", choices=("png", "jpeg", "webp")), "quality": Param("int", minimum=1, maximum=100)},
            est=estimate(3, "image", "design estimate from a run on a laptop CPU with the publisher's ONNX models: "
                         "1 to 3 s for a 1280x720 picture with its three read-back checks; untimed on a worker"),
            guidance=("Puts an invisible watermark in one still with TrustMark (Adobe, MIT; variant Q, the publisher's "
                      "ONNX encoder and decoder, 0.065 GB), on CPU, so the picture can later be recognised as yours after "
                      "it is re-saved, compressed or resized. image is one picture (PNG, JPEG, WebP, BMP or TIFF), 64 to "
                      "8192 px a side. The mark carries 61 bits: payload, 1 to 8 letters, digits, - or _ (a short "
                      "label such as a release or a project code), or payload_bits, 1 to 61 zeros and ones (a hash "
                      "prefix that points at a record you keep); one of the two. strength scales the mark (default "
                      "1.0, the publisher's; 0.2 to 2.0: lower is fainter and less robust). The whole picture carries "
                      "it; a picture more than twice as long as it is wide carries it in its centre square, with a "
                      "feathered edge. Alpha is kept (PNG, WebP). Writes out/marked.png (or .jpg / .webp by format, "
                      "quality default 95) and out/watermark.json: payload, psnr_db (the mark's own cost against the "
                      "input, about 48 dB at strength 1 on a busy 720p picture), and read_back, the payload read from "
                      "the written file as it is, as a JPEG at quality 75 and at half size, with survives listing "
                      "those that matched. A mark that does not read back from the written file fails the call, "
                      "never a silent output: raise strength or give a larger, busier picture (flat colour carries "
                      "little). Best for marking finished stills before they leave (posters, thumbnails, frames of "
                      "a release). Not for signed provenance a viewer can check without you: the mark holds 61 bits "
                      "and no signature, so pair it with a content credential; not for video, mark the stills you "
                      "export. The weights are not in the image: a machine pulls them the first time (0.065 GB), "
                      "and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED:trustmark-q.")),
    cpu_row("image.watermark_read", model_output=MODEL_DATA, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=1,
            command=_ops_tools("watermark_read_command"), params={"image": Param("input", required=True)},
            est=estimate(1, "image", "design estimate from a run on a laptop CPU with the publisher's ONNX decoder: "
                         "under a second for a 1280x720 picture; untimed on a worker"),
            guidance=("Reads a TrustMark watermark (image.watermark's) from one still, on CPU, with the publisher's "
                      "ONNX decoder. image is one picture, 64 to 8192 px a side; the picture is read whole, or its "
                      "centre square when it is more than twice as long as it is wide, as image.watermark marks it. "
                      "Writes out/watermark.json: found (true only when TrustMark's error-correcting code checks), "
                      "payload (the text) and payload_bits (all 61 bits; a shorter payload_bits mark is their first "
                      "bits), both null when nothing is found. A crop that cuts away most of the marked area, a "
                      "rotation or a heavy filter can lose the mark: found false then means not read, never proof "
                      "that the picture was not marked. Best for checking that a still you marked still carries its "
                      "mark after a platform re-encoded it. Not for finding marks of other systems: it reads only "
                      "TrustMark. The weights are pulled on demand as image.watermark's (0.065 GB).")),
    cpu_row("video.remove_background", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=900, max_files=1,
            command=_ops_tools("remove_background_clip_command"), encodes=True,
            params={"video": Param("input", required=True),
                    "model": Param("enum", choices=("birefnet-general", "birefnet-general-lite", "isnet-general-use", "u2net")),
                    "max_frames": Param("int", minimum=1, maximum=900), "steady_frames": Param("int", minimum=1, maximum=9)},
            est=estimate(250.0, "input_second", "design estimate, not a live call: image.remove_background's 10 s design "
                         "figure for BiRefNet general on one picture, once a frame at 25 frames a second; lite and isnet are faster"),
            guidance=("Background removal through a whole clip with rembg (the models image.remove_background runs on a "
                      "still), on CPU. video is one shot of at most max_frames frames (default 300, never more than 900). "
                      "The matte is drawn on every frame and steadied by the median of steady_frames neighbouring "
                      "mattes (default 3; 1 turns it off), so an edge that blinks for one frame is dropped. Writes "
                      "out/matte.mp4 (grey, white is the subject), out/cutout.mp4 (the subject over flat green, with "
                      "the source's sound) and out/report.json: frames, model and flicker (the matte's change between "
                      "neighbouring frames near its edge, drawn a frame at a time against the output, and steady). For "
                      "a clip that keeps its alpha give the source and out/matte.mp4 to video.alpha. Limits: no "
                      "temporal matting model, so fine hair can still shimmer, and a fast edge lags up to "
                      "steady_frames//2 frames. One still: image.remove_background.")),
    cpu_row("video.inpaint", model_output=MODEL_MEDIA, state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=900, max_files=2,
            command=_ops_tools("inpaint_clip_command"), encodes=True,
            params={"video": Param("input", required=True), "mask": Param("input", required=True),
                    "grow": Param("int", minimum=0, maximum=32), "max_frames": Param("int", minimum=1, maximum=900),
                    "margin": Param("float", minimum=0.1, maximum=1.5), "feather": Param("float", minimum=0.02, maximum=0.4),
                    "steady_frames": Param("int", minimum=1, maximum=9)},
            est=estimate(75.0, "input_second", "design estimate, not a live call: one LaMa fill for every frame that has "
                         "a hole; the only timed figure is the still's, 15 s for one 720p picture with the model's load"),
            guidance=("Removes what a mask marks from a whole clip, with LaMa (Apache-2.0, the model image.inpaint runs "
                      "on a still), on CPU. video is the clip (one shot, at most max_frames frames, default 300, never "
                      "more than 900: cut longer clips into shots). mask is a clip of the same size, white on what to "
                      "remove on each frame (video.segment's out/mask_NN.mp4 follows an object through the shot), or one "
                      "still mask held for the whole clip (a fixed logo, a sensor spot); it is grown by grow pixels "
                      "(default 4). The hole is followed through the clip, cut with margin (default 0.5 of its size) so "
                      "the model sees its surroundings, filled on every frame that has it, steadied over steady_frames "
                      "neighbouring frames (default 3; 1 turns it off) and put back inside the grown hole only; the "
                      "sound is the source's. Writes out/removed.mp4 and out/report.json: frames_changed, flicker (the "
                      "change between neighbouring frames inside the cut against outside it, for the source and the "
                      "output, and steady true or false), hole_px_max and outside_hole_max_abs_diff (0 means every pixel "
                      "outside the grown hole is the source's, read before the encode). Limits: the fill is invented a "
                      "frame at a time and steadied by averaging, not by following the background's motion, so a hole "
                      "over moving or parallax background can swim: steady the shot first (video.stabilize) or use a "
                      "clean plate; the model draws 512 pixels across the cut, so a hole over about 250 pixels wide "
                      "looks soft; a shadow or reflection the mask leaves out stays. If steady is false raise "
                      "steady_frames, and look at the clip in motion either way. Fails on an empty mask or a mask of "
                      "another size. Built and tested with a stand-in model only: no real clip has run, and its speed "
                      "is unmeasured.")),

    # -- the ML set (worker/ml_media.py; images/render_ml.sh): consent rules as above for a face or a voice ------------
    # image.geometry and image.lift_to_splat: a still's metric depth and camera (Depth Anything 3 with Metric
    # Video Depth Anything Small), and that depth as Gaussian
    # splats blender.render draws beside meshes (its splats param).
    cpu_row("image.geometry", model_output=MODEL_DATA, image_label=("da3", "base-vda-s"), state=READS, machines=GPU_MACHINES, vram_gib=2.0, cacheable=True,
            seats=SEATS_HEAVY, wall=600, default_wall=120, max_files=4, command=_ops_tools("geometry_command"), encodes=False,
            params={"image": Param("input", required=True), "fov_x_deg": Param("float", minimum=1, maximum=179),
                    "resolution_level": Param("int", minimum=0, maximum=9)},
            est=GEOMETRY_ESTIMATE,
            guidance=("Reads one still's 3D shape on a GPU machine with Depth Anything 3 Base (Apache-2.0, 0.54 GB) for "
                      "the depth's shape and the camera, scaled to metres by Metric Video Depth Anything Small "
                      "(Apache-2.0, 0.12 GB; the median ratio of the two depths, the report's metric_scale): metric "
                      "depth (metres along the camera's axis), surface normals (from the point map), which pixels have "
                      "a depth and the camera's field of view. Writes out/geometry.npz (depth, normal, mask and the 3x3 "
                      "intrinsics in pixels, OpenCV's camera frame: x right, y down, z forward), out/depth.png (16-bit, "
                      "65535 is the report's depth_png_max_m), out/normals.png and out/report.json (fov_x_deg, "
                      "fov_y_deg, model_fov_x_deg, the depth's range). fov_x_deg: the camera's horizontal field of view "
                      "when you know it; it sets the intrinsics written (the model's own estimate stays in the report as "
                      "model_fov_x_deg). Pass it whenever the camera is known. resolution_level 0 to 9 (default 9) sets "
                      "the model's working size, 252 + 28 x level pixels on the long side, trading detail for speed. "
                      "Feed out/geometry.npz with the same image to image.lift_to_splat. The metres are a learned "
                      "estimate: check one known length before you build to it.")),
    cpu_row("image.lift_to_splat", model_output=MODEL_DATA, image_label=("splatlift", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=2.0,
            cacheable=True, seats=SEATS_HEAVY, wall=600, default_wall=120, max_files=2, command=_ops_tools("lift_to_splat_command"),
            encodes=False,
            params={"image": Param("input", required=True), "geometry": Param("input"),
                    "projection": Param("enum", choices=("perspective", "equirect")),
                    "depth_scale": Param("float", minimum=0.01, maximum=10_000), "fov_x_deg": Param("float", minimum=1, maximum=179),
                    "max_side": Param("int", minimum=64, maximum=4096)},
            est=LIFT_ESTIMATE,
            guidance=("Turns a still and its depth into Gaussian splats, one flat splat a pixel with the picture's own "
                      "colour, seen from the camera that took it (the lift from WorldGen, Apache-2.0; no weights of its "
                      "own). geometry is out/geometry.npz from image.geometry on the same image: its metric depth and "
                      "camera are used as they are. Without it the depth comes from Depth Anything V2 Small, which knows "
                      "no scale or camera, so depth_scale (the distance in metres of the nearest part of the picture) and "
                      "fov_x_deg are then required. The picture is shrunk to max_side pixels on its long side first "
                      "(default 1024: 786,432 splats and 53 MB for a 4:3 picture, fewer where it has no depth). Writes out/splats.ply (the 3D Gaussian splatting "
                      "layout; name it in blender.render's splats) and out/report.json, whose camera (at the origin, "
                      "rotation 90, 0, 0 degrees, sensor fit horizontal, fov_x_deg, shift) sees the splats as the picture; "
                      "x right, y forward, z up, in metres. projection: perspective (the default) only: an equirectangular "
                      "panorama is refused EQUIRECT_DEPTH_UNAVAILABLE, since no depth model here reads one. Splats carry "
                      "the picture's lighting and nothing it hides: move the camera far and holes show.")),
    # video.mocap: a filmed body read into a skeleton's motion (MoCapAnything V2), checked, and put on a figure.
    cpu_row("video.mocap", model_output=MODEL_DATA, image_label=("mocap", "v2"), state=DERIVED, machines=GPU_MACHINES, vram_gib=6.0, cacheable=True,
            seats=SEATS_HEAVY, wall=600, default_wall=180, max_files=3, command=_ops_tools("mocap_command"), encodes=False,
            params={"video": Param("input", required=True), "figure": Param("input"), "options": Param("input"),
                    "name": Param("id"), "max_seconds": Param("float", minimum=0.3, maximum=10),
                    "hfov_deg": Param("float", minimum=10, maximum=150),
                    "travel": Param("enum", choices=("image", "in_place"))},
            est=MOCAP_ESTIMATE,
            guidance=("Reads one person's body motion from footage (video: one person, whole body in frame, a still "
                      "camera) with MoCapAnything V2 (MIT), on a GPU machine: the subject is matted (BiRefNet lite, MIT), "
                      "cropped and read by DINOv2-L (Apache-2.0), and the model gives each joint of a 53-joint human "
                      "skeleton (human.build's game_engine names: pelvis, spine_01..03, thigh_l, calf_l, foot_l, ball_l, "
                      "upperarm_l, hand_l, fingers) its rotation every frame at 30 fps, at most max_seconds (default and "
                      "most 10 s). Writes out/<name>.bvh (name defaults to mocap; Y up, metres), out/motion.json "
                      "(render.motion.v1 for measure.motion) and out/report.json. Before they are written, motion.retarget's "
                      "clean-up runs on the read motion (a 3 Hz low-pass, the feet put on the ground, each plant held "
                      "by leg IK). The root travels as the subject's box "
                      "moves in a still camera of hfov_deg (default 60): across from the box's middle, depth from hip-to-ankle "
                      "scale when legs are seen in at least half the frames, otherwise from box height. The report's "
                      "travel_depth_from names legs or box. travel in_place keeps the root still. Then the motion is checked, and refused by name when "
                      "it fails: MOCAP_REPROJECTION_HIGH (the skeleton, seen by the best weak-perspective camera each "
                      "frame, misses MediaPipe's body landmarks by more than 12 per cent of the body's height, median), "
                      "MOCAP_FOOT_SLIDE_HIGH (a planted foot, within 5 cm of the ground and steady in height, slides "
                      "more than 20 cm a second on average, measure.motion's skate), "
                      "MOCAP_JOINT_LIMITS (over 2 per cent of joint-frames past a human range), MOCAP_NO_SUBJECT, "
                      "MOCAP_NO_PERSON, MOCAP_CLIP_TOO_SHORT (under 8 frames). The report carries every number. figure: a "
                      ".blend with one armature (human.build's): the BVH is put on it by motion.retarget's own Blender "
                      "step, with options as that op's options file, and out/retarget/ holds its .blend, .glb, "
                      ".curves.jsonl and report. A moving camera moves the figure, and a crouch reads as a step away. Time "
                      "on an L4: 5 s of 1080p takes about 25 s a call warm (33 s with a figure); the first call on a fresh "
                      "machine takes about 39 s, while the weights load from disk.")),
    # splat.train: a scene's Gaussian splats trained from its pictures and solved cameras with Brush (Apache-2.0) on
    # Vulkan, a long job (ruled 10 Dec 2026). Its runner is worker/splat_train.py in the ML interpreter.
    cpu_row("splat.train", model_output=NO_MODEL, image_label=("brush", "0-3-0"), state=DERIVED, machines=("l4",), vram_gib=SPLAT_TRAIN_VRAM_GIB,
            wall=SPLAT_TRAIN_WALL_S, default_wall=SPLAT_TRAIN_DEFAULT_WALL_S, max_files=3,
            declared=("out/splats.ply", "out/preview.png", "out/metrics.json"),
            command=_ops_tools("splat_train_command"), encodes=False, long_job=SPLAT_TRAIN_RULING,
            params={"frames": Param("argv"), "video": Param("input"), "cameras": Param("input", required=True),
                    "points": Param("input"),
                    "steps": Param("int", minimum=SPLAT_TRAIN_STEPS[0], maximum=SPLAT_TRAIN_STEPS[2]),
                    "max_side": Param("int", minimum=128, maximum=1920),
                    "holdout_every": Param("int", minimum=2, maximum=64),
                    "sh_degree": Param("int", minimum=0, maximum=3),
                    "max_splats": Param("int", minimum=10_000, maximum=SPLAT_TRAIN_MAX_SPLATS),
                    "seed": Param("int", minimum=0, maximum=2**31 - 1),
                    "min_psnr": Param("float", minimum=0, maximum=60), "min_ssim": Param("float", minimum=0, maximum=1)},
            est=SPLAT_TRAIN_ESTIMATE, guidance=SPLAT_TRAIN_GUIDANCE),
    # One seat each: the speech models take 5 to 9 GiB, MuseTalk and SeedVR2 most of an L4's 24 GB.
    cpu_row("audio.speak", model_output=MODEL_MEDIA, state=DERIVED, machines=GPU_MACHINES, vram_gib=6, cacheable=True, seats=1, wall=1800, default_wall=600, max_files=64,
            command=_ops_tools("speak_command"), encodes=False,
            params={"script": Param("input", required=True), "takes": Param("int", minimum=1, maximum=8),
                    "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                    "language": Param("enum", choices=("Auto", "English", "Chinese", "Japanese", "Korean", "German", "French",
                                                       "Russian", "Portuguese", "Spanish", "Italian"))},
            est=measured(10.0, "output_second", "live 12-01 on one L4 (with 3XL's 16 vCPU): two lines in two voices, 9.5 s of speech "
                         "in 92 s, most of it the two models' first load; a CPU machine took 152 s for the same script"),
            guidance=("Performs written lines in a synthetic voice, to a direction, with Qwen3-TTS 1.7B (Apache-2.0), on a "
                      "GPU machine (a G4, then an L4). script is a .json input: {\"lines\": [{\"text\", \"direction\", \"voice\" or \"design\", "
                      "\"seed\"}]}, 1 to 20 lines of up to 1,000 characters. direction says how the line is played "
                      "(\"furious, barely holding it together\"); voice is a preset (aiden, dylan, eric, ono_anna, ryan, "
                      "serena, sohee, uncle_fu, vivian); design describes a new voice in words (\"an old sea captain, low "
                      "and gravelly\") instead. takes (1 to 8, default 1) performs each line again with the next seed, so "
                      "pick by ear (at most 63 takes a call). Writes out/line_NN_take_NN.wav (48 kHz, mono, 24-bit; the model works at 24 kHz, so "
                      "nothing is above 12 kHz) and out/report.json (seeds and seconds). Keep the takes you approve: to "
                      "fix one line send only that line. A designed voice differs a little from line to line; "
                      "one preset voice (audio.speak.cpu) stays the same on every line. Nothing checks the words: read each take back "
                      "with audio.transcribe. No real person's voice is copied.")),
    cpu_row("audio.speak.cpu", model_output=MODEL_MEDIA, image_label=("kokoro", "v1"), state=DERIVED, cacheable=True, seats=1, wall=1800, default_wall=300, max_files=41,
            command=_ops_tools("speak_cpu_command"), encodes=False,
            params={"script": Param("input", required=True)},
            est=estimate(1.0, "output_second", "design estimate: Kokoro-82M is published as faster than real time on a "
                         "laptop CPU; not yet measured on 3XL's 16 cores"),
            guidance=("Speaks written lines in a preset English voice on CPU with Kokoro-82M (Apache-2.0), the hosted "
                      "CPU service's own voice (worker/kokoro_speak.py in its own venv). script is a .json input: "
                      "{\"lines\": [{\"text\", \"voice\", \"speed\"}]}, 1 to 20 lines of up to 1,000 characters; voice is "
                      "af_heart (the default), af_bella, af_nicole, af_sarah, af_sky, am_adam, am_michael, am_fenrir, "
                      "am_puck (American) or bf_emma, bf_isabella, bm_george, bm_lewis, bm_fable (British); speed 0.5 "
                      "to 2 (default 1). Each line is spoken once: the same text gives the same take. No design, "
                      "direction or cloning (audio.speak does those on a GPU). Writes out/line_NN_take_01.wav (24 kHz "
                      "mono 16-bit, the model's own rate), out/line_NN_take_01.words.json (each word's and each sound's start and end from "
                      "the model itself: the transcript face.visemes and motion.gesture take) and out/report.json (voice and seconds per line; outside_lexicon: "
                      "the words espeak-ng spelled out, as phonemes: listen to those first). Read each "
                      "line back with audio.line_check. An image without Kokoro refuses NOT_IN_IMAGE. No real "
                      "person's voice is copied.")),
    cpu_row("audio.direct", model_output=MODEL_MEDIA, image_label=("dialogue", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=6, cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=15,
            command=_ops_tools("direct_command"), encodes=False,
            params={"script": Param("input", required=True), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                    "language": Param("enum", choices=("Auto", "English", "Chinese", "Japanese", "Korean", "German", "French",
                                                       "Russian", "Portuguese", "Spanish", "Italian"))},
            est=estimate(25.0, "output_second", "design estimate: audio.speak's measurement (live 12-01, 10 s an output "
                         "second on an L4, 16 on 3XL's CPU) phrase by phrase, plus whisper.cpp twice and librosa per word"),
            guidance=("Performs written lines to a direction word by word, with Qwen3-TTS 1.7B (Apache-2.0, audio.speak's "
                      "engine), on a GPU machine when one is free and on CPU otherwise. script is a .json input: a "
                      "studio.direction.v1, {fps, lines: [{id, speaker, text, voice or design, direction, curve, slot_s, "
                      "seed}]}, 1 to 12 lines of up to 80 words, or a studio.timeline.v1 whose voice clips carry "
                      "\"line\": {text, voice or design, direction, curve} (the clip's window is the slot). curve keys "
                      "are {t: word index, pace_wps, pitch_st, energy_db, emphasis, pause_s}: pace (0.5 to 8 words a "
                      "second), pitch (-6 to 6 semitones) and energy (-12 to 9 dB) run linearly between keys; emphasis "
                      "(0 to 1) and pause_s (0 to 3 s of silence after the word) belong to their word. What is real: "
                      "pauses (each phrase is generated on its own and the silence is exact), pace (each word is "
                      "time-stretched to its planned length; the model has no speed control) and the direction in "
                      "words. What is approximated: pitch, energy and emphasis are a pitch shift, a gain and a "
                      "lengthening of the word after synthesis, with a word of instruction to the model. The line is "
                      "scaled to slot_s by at most 0.8 to 1.25. Writes out/line_NN.wav (48 kHz mono 24-bit), "
                      "out/plan.json (each word's planned onset and end, for audio.line_check and the timeline), "
                      "out/report.json (the instruction and word bounds of each phrase, what was heard, the pitch "
                      "moved) and out/metrics.json: each line heard back with whisper.cpp, its word error rate and "
                      "onset error (blockers, as audio.line_check), its slot, and the pitch shift read back (a "
                      "warning). Kokoro is not in the image. No real person's voice is copied.")),
    cpu_row("video.lip_sync", model_output=MODEL_MEDIA, state=FILES, machines=GPU_MACHINES, vram_gib=8, cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=3,
            command=_ops_tools("lip_sync_command"), encodes=True,
            params={"consent": Param("input", required=True), "video": Param("input", required=True), "audio": Param("input", required=True),
                    "max_frames": Param("int", minimum=1, maximum=1800), "trim": Param("bool")},
            est=measured(32.0, "input_second", "live 12-01 on 3XL's 16 vCPU (a t2d-standard-16): a 4 s shot of 720p took 129 s of "
                         "work; on one L4 46 s of work, 66 s in all on a machine just made"),
            guidance=("Makes a filmed face's mouth say a new line, with MuseTalk 1.5 (MIT) on MediaPipe's face landmarks, "
                      "on a GPU machine (a G4, then an L4). Use it only with the documented consent of "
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
                      "lag means little, so watch such a take with its sound. At most max_frames frames (default 600). "
                      "consent is the render.consent.v1 .json record: project, document (where the signed "
                      "permission is kept), disclosure, face_rights (the person shown), voice_rights (the voice "
                      "heard) and non_deceptive, each exactly true, and inputs, the sha256 of video and audio of "
                      "this call. A call without it is refused before any machine; a record that grants less, or "
                      "was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight "
                      "is pulled or any model loads, and the report keeps the record's hash.")),
    # The sharp route: LatentSync 1.6, whose weights are pulled on demand (images/weights/latentsync-1.6.json), never
    # in an image. A ruled exception to the 1 GB rule, 14 Dec 2026; its warm time on a G4 is not yet measured.
    cpu_row("video.lip_sync.sharp", model_output=MODEL_MEDIA, state=FILES, machines=GPU_MACHINES, vram_gib=18, cacheable=True, seats=1, wall=3600, default_wall=1800, max_files=3,
            command=_ops_tools("lip_sync_sharp_command"), encodes=True,
            params={"consent": Param("input", required=True), "video": Param("input", required=True), "audio": Param("input", required=True),
                    "transcript": Param("input"), "max_frames": Param("int", minimum=1, maximum=900), "trim": Param("bool"),
                    "overlap": Param("int", minimum=0, maximum=8), "steps": Param("int", minimum=10, maximum=50),
                    "guidance": Param("float", minimum=1.0, maximum=3.0), "seed": Param("int", minimum=0, maximum=2**31 - 1)},
            est=estimate(20.0, "input_second", "design estimate, not measured on any machine: twenty denoising steps for each "
                         "sixteen frames at 512 pixels; the first call on a fresh machine also pulls 4.7 GiB of weights"),
            guidance=("Makes a filmed face's mouth say a new line with the mouth drawn at 512 pixels, for close-ups where "
                      "video.lip_sync (256 pixels, the light route) looks soft: LatentSync 1.6 (ByteDance; code Apache-2.0, "
                      "weights OpenRAIL++, which allows commercial use and bans a list of uses) on a GPU machine. Use it "
                      "only on a person's own face and voice, with the documented consent of the person shown and of the "
                      "voice; read the render-box-identity skill first. Use the light route when the face is under about "
                      "500 pixels wide, or to try a line quickly. The 4.7 GiB of weights are not in the image: the first "
                      "call on a fresh machine pulls them, and an engine that has not mirrored them refuses "
                      "WEIGHTS_NOT_MIRRORED:latentsync-1.6. video is one shot where the speaker faces the camera (cut at "
                      "shot changes first), audio the person's own line. The face is followed with MediaPipe, turned onto "
                      "the model's square, drawn sixteen frames at a time in windows that share overlap frames (default 4) "
                      "and are blended there, and only the drawn mouth is put back at the face's own size. Writes "
                      "out/lip_sync.mp4 (the shot with the new mouth and the line as its sound, cut to the line's length; "
                      "trim false keeps the rest of the shot), out/matte.mp4 (white is replaced; every other pixel is the "
                      "source's before the encode) and out/report.json: frames drawn, join_flicker (how much more the "
                      "mouth changes at the joins between windows than between them; about 1 is steady), how the mouth's "
                      "opening follows the line's loudness before and after, and, given transcript (audio.transcribe's "
                      "transcript.json for the line), closure: whether the lips closed at each p, b and m. steps "
                      "(default 20), guidance (1.5) and seed (1247) are the model's own. Limits: the model learned at 25 "
                      "frames a second; a turn over about 45 degrees or a hand over the mouth can smear; no speed is "
                      "measured yet. At most max_frames frames (default 300). "
                      "consent is the render.consent.v1 .json record: project, document (where the signed "
                      "permission is kept), disclosure, face_rights (the person shown), voice_rights (the voice "
                      "heard) and non_deceptive, each exactly true, and inputs, the sha256 of video and audio of "
                      "this call. A call without it is refused before any machine; a record that grants less, or "
                      "was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight "
                      "is pulled or any model loads, and the report keeps the record's hash.")),
    # -- whole-clip fixes (worker/video_region_fix.py): the region is followed through the clip, every frame that needs
    # it is changed, the change is steadied over time and the flicker is measured. Their weights are not in the image:
    # images/weights/<set>.json names them and a machine pulls them the first time a call needs them.
    cpu_row("video.face_swap", model_output=MODEL_MEDIA, state=FILES, machines=("g4",), vram_gib=24, seats=1, wall=3600, default_wall=1200,
            max_files=2, command=_ops_tools("face_swap_command"), encodes=True,
            params={"consent": Param("input", required=True), "video": Param("input", required=True), "face": Param("input", required=True),
                    "max_frames": Param("int", minimum=1, maximum=900), "size": Param("int", minimum=256, maximum=1024),
                    "margin": Param("float", minimum=0.1, maximum=1.5), "feather": Param("float", minimum=0.02, maximum=0.4),
                    "steady_frames": Param("int", minimum=1, maximum=9), "seed": Param("int", minimum=0, maximum=2147483647)},
            est=estimate(45.0, "input_second", "design estimate, not a live call: one four-step edit a frame; untimed "
                         "until a machine holds the weights"),
            guidance=("Puts a person's own face on the face in a clip, on every frame, with FLUX.2 klein 4B (Black "
                      "Forest Labs, Apache-2.0, 15.98 GB) and the BFS head-swap adapter (Alissonerdx, MIT, 0.37 GB) on "
                      "a GPU machine. Use it only for a person's own face, with the documented consent of that person "
                      "and of the person in the clip; the adapter's own page forbids public figures and people who "
                      "have not consented. Read the render-box-identity skill first. video is the clip (one shot, at "
                      "most max_frames frames, default 300, never more than 900: cut longer clips into shots), face a "
                      "clear picture of the person's own face. The largest face is followed through the clip (YuNet, "
                      "MIT; a frame with no face takes the box between its neighbours), cut with margin (default 0.6 "
                      "of its size, because the adapter replaces the whole head), edited at size pixels (default 512) "
                      "with the same seed on every frame, steadied over steady_frames neighbouring frames (default 3; "
                      "1 turns it off) and feathered back; the sound is the source's. Writes out/swapped.mp4 and "
                      "out/report.json: identity (the cosine of video.face_match against face, before and after, on "
                      "every fifth frame; same person from 0.363) and flicker (the change between neighbouring frames "
                      "inside the face against outside it, for the source and the output, and steady true or false). "
                      "If steady is false or frames_under_it is not 0, raise steady_frames or change seed, and look at "
                      "the clip in motion either way. The weights are not in the image: a machine pulls them the first "
                      "time (16.35 GB), and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED. Built "
                      "and tested with a stand-in model only: no real edit has run, and its speed is unmeasured. "
                      "For a filmed donor plate instead of a generated face, use video.face_replace. "
                      "consent is the render.consent.v1 .json record: project, document (where the signed "
                      "permission is kept), disclosure, face_rights (the person whose face is used), target_rights "
                      "(the person in the clip) and non_deceptive, each exactly true, and inputs, the sha256 of "
                      "video and face of this call. A call without it is refused before any machine; a record that "
                      "grants less, or was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH "
                      "before any weight is pulled or any model loads, and the report keeps the record's hash.")),
    cpu_row("video.hand_repair", model_output=MODEL_MEDIA, state=FILES, machines=GPU_MACHINES, vram_gib=8, seats=1, wall=3600, default_wall=900,
            max_files=2, command=_ops_tools("hand_repair_command"), encodes=True,
            params={"video": Param("input", required=True), "max_hands": Param("int", minimum=1, maximum=4),
                    "max_frames": Param("int", minimum=1, maximum=900), "size": Param("int", minimum=256, maximum=768),
                    "margin": Param("float", minimum=0.1, maximum=1.5), "feather": Param("float", minimum=0.02, maximum=0.4),
                    "steady_frames": Param("int", minimum=1, maximum=9), "seed": Param("int", minimum=0, maximum=2147483647)},
            est=estimate(25.0, "input_second", "design estimate, not a live call: one twenty-step inpaint for every "
                         "failing hand frame, none for a clip that passes; untimed until a machine holds the weights"),
            guidance=("Repairs wrong hands through a whole clip. Every frame is read as video.hand_check reads a still "
                      "(MediaPipe's Hand Landmarker, the same limits); a hand is repaired on the frames where it is "
                      "implausible, or missing between frames that have it, and frames that pass are not changed. The "
                      "repair is HandRefiner's method: Stable Diffusion 1.5 inpainting (CreativeML OpenRAIL-M, which "
                      "allows commercial use and lists banned uses; 2.13 GB) under HandRefiner's hand-depth control "
                      "(Apache-2.0, 0.72 GB), at control strength 0.55, on a GPU machine. The depth picture is drawn "
                      "from the landmarker's 21 points, not from HandRefiner's fitted MANO mesh, whose licence is "
                      "non-commercial: how well the control follows it is unmeasured. video is the clip (one shot, at "
                      "most max_frames frames, default 300, never more than 900). Each hand is followed, cut with "
                      "margin (default 0.4), repaired at size pixels (default 512) with the same seed on every frame, "
                      "steadied over steady_frames neighbouring repaired frames (default 3) and feathered back; the "
                      "sound is the source's. Writes out/repaired.mp4 and out/report.json: hand_check_before and "
                      "hand_check_after (frames_failing and pass_rate), flicker (steady true or false) and "
                      "hands_under_60_px (HandRefiner recommends hands of at least 60 pixels: upscale first). A clip "
                      "whose hands all pass writes only the report, with repaired false. A hand the landmarker never "
                      "finds is not seen and not repaired, and it cannot count a sixth finger: look at the clip. The "
                      "weights are not in the image: a machine pulls them the first time (2.86 GB), and a service "
                      "that has not mirrored them answers WEIGHTS_NOT_MIRRORED. Built and tested with a stand-in "
                      "model only: no real repair has run, and its speed is unmeasured. "
                      "It takes no consent record: it changes nobody's identity, face or words, only a hand's shape "
                      "where the hand check fails.")),
    # -- two more whole-clip repairs on on-demand weights (worker/video_restore.py) -------------------------------------
    cpu_row("video.face_restore", model_output=MODEL_MEDIA, state=FILES, machines=GPU_MACHINES, vram_gib=6, seats=1, wall=3600, default_wall=900,
            max_files=2, command=_ops_tools("face_restore_command"), encodes=True,
            params={"video": Param("input", required=True), "consent": Param("input", required=True),
                    "strength": Param("float", minimum=0.1, maximum=1.0), "max_frames": Param("int", minimum=1, maximum=900),
                    "margin": Param("float", minimum=0.1, maximum=1.0), "feather": Param("float", minimum=0.02, maximum=0.4),
                    "steady_frames": Param("int", minimum=1, maximum=9), "matte": Param("input"),
                    "grow_px": Param("int", minimum=1, maximum=64)},
            est=estimate(6.0, "input_second", "design estimate, not a live call: one pass of the restorer a frame; "
                         "untimed until a machine holds the weights"),
            guidance=("Sharpens a soft face through a whole clip, for a close-up after video.lip_sync's 256 px mouth, "
                      "an upscale or a heavy encode, with RestoreFormer++ (Zhouxia Wang, Apache-2.0 code and weights "
                      "by its repository's licence, 0.29 GB) on a GPU machine. It changes a person's face, so use it "
                      "only with that person's documented consent: consent is the render.consent.v1 .json record "
                      "(project, document, disclosure and face_rights exactly true, inputs naming video by its "
                      "SHA-256); without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any "
                      "weight is pulled. video is the clip (one shot, at most max_frames frames, default 300, never "
                      "more than 900). The largest face is followed through the clip (YuNet, MIT), cut with margin "
                      "(default 0.3), restored at 512 pixels, mixed with the source by strength (default 0.8; lower "
                      "keeps more of the real face), steadied over steady_frames neighbouring frames (default 3; 1 "
                      "turns it off) and feathered back; the sound is the source's. After a lip sync, give matte "
                      "(video.lip_sync's or video.lip_sync.sharp's out/matte.mp4, the same size and length): the "
                      "restore is then let in only where the mouth was drawn, grown by about grow_px / 2 and feathered "
                      "over grow_px (default 1% of the longer side, at least 4), and every other pixel stays the "
                      "source's; the report adds after_mouth: the mouth's flicker (its change from frame to frame, "
                      "source against result, steady when the ratio is at most 1.25) and the mouth's sharpness over "
                      "that of the ring of face round it (under 1 the drawn mouth is softer than the face, which is "
                      "what the repair is for). Writes out/restored.mp4 and "
                      "out/report.json: sharpness (the variance of the Laplacian inside the face, before and after), "
                      "flicker (steady true or false) and the consent record's hash. A restorer invents detail: run "
                      "video.face_match against the person's own picture afterwards and look at the clip in motion. "
                      "The weights are not in the image: the set (0.29 GB, hashed from its publisher's release on 14 Dec "
                      "2026) is pulled at first use, and a service that has not mirrored it answers "
                      "WEIGHTS_NOT_MIRRORED. One whole-clip run on an L4: a generated 185-frame 768x768 face clip in "
                      "68 s, cold and warm alike, the same output both times, flicker steady.")),
    cpu_row("video.matte_refine", model_output=MODEL_MEDIA, state=FILES, machines=GPU_MACHINES, vram_gib=8, seats=1, wall=3600, default_wall=900,
            max_files=2, command=_ops_tools("matte_refine_command"), encodes=True,
            params={"video": Param("input", required=True), "matte": Param("input", required=True),
                    "band_px": Param("int", minimum=1, maximum=64), "max_frames": Param("int", minimum=1, maximum=900),
                    "steady_frames": Param("int", minimum=1, maximum=9)},
            est=estimate(8.0, "input_second", "design estimate, not a live call: one pass of the matting model a "
                         "frame; untimed until a machine holds the weights"),
            guidance=("Turns a hard matte of a clip into a soft one that keeps hair, fur and motion-blurred edges, "
                      "with ViTMatte small (Hust Vision Lab, Apache-2.0, 0.10 GB) on a GPU machine. video is the "
                      "clip, matte a grey clip of the same size and length where white is the subject "
                      "(video.segment's out/matte.mp4). On every frame the matte's edge becomes an unknown band of "
                      "band_px pixels to each side (default one sixtieth of the shorter side, at least 4), the model "
                      "reads the frame and the band, pixels outside the band keep the hard matte, and the soft edge "
                      "is averaged over steady_frames neighbouring frames (default 3; 1 turns it off). At most "
                      "max_frames frames (default 300, never more than 900). Writes out/soft_matte.mp4 (white is the "
                      "subject, no change of size) and out/report.json: soft_fraction, unknown_fraction and flicker "
                      "(the matte's change between neighbouring frames inside the band, hard and soft). Give the "
                      "soft matte and the fill to video.alpha for the cut-out. A hair the hard matte misses by more "
                      "than band_px stays missed: raise band_px. The weights are not in the image: a machine pulls "
                      "them the first time (0.10 GB), and a service that has not mirrored them answers "
                      "WEIGHTS_NOT_MIRRORED. Built and tested with a stand-in model only: no real matte has run, and "
                      "its speed is unmeasured.")),
    cpu_row("video.portrait_animate", model_output=MODEL_MEDIA, image_label=("liveportrait", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=4,
            cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=4,
            command=_ops_tools("portrait_animate_command"), encodes=True,
            params={"consent": Param("input", required=True), "source": Param("input", required=True), "driving": Param("input", required=True),
                    "max_frames": Param("int", minimum=1, maximum=1800),
                    "motion": Param("enum", choices=("all", "expression", "pose", "lips", "eyes")),
                    "strength": Param("float", minimum=0, maximum=1.5)},
            est=PORTRAIT_ESTIMATE,
            guidance=("Makes one still face perform a filmed performance, with LivePortrait (MIT, its human weights only, "
                      "0.64 GB) on a GPU machine: the performer's expression, blinks, mouth and head turns are carried to "
                      "the still's face, frame by frame, relative to the driving clip's first frame, and the face is pasted "
                      "back into the still. Use it only with the documented consent of the person shown and of the "
                      "performer; read the render-box-identity skill first. Faces are found with YuNet (MIT), never "
                      "InsightFace. source is the still (one face seen from the front, its eyes open and its mouth closed "
                      "work best; at most 1280 pixels on its long side, larger is shrunk), driving the performance clip "
                      "(cut it to start on the performer's face at rest: every move is measured from that first frame; its "
                      "sound, if any, is kept). motion: all (the default), expression (the face moves, the head stays), pose "
                      "(the head moves, the face stays), lips or eyes. strength 0 to 1.5 (default 1) scales every move. "
                      "Writes out/animated.mp4 (the still's size, the driver's frame rate and length), out/face.mp4 (the "
                      "512 square face crop the model drew), out/report.json and out/metrics.json, whose checks are measured "
                      "on the frames written: identity_cosine (SFace, the median over every fifth frame against the "
                      "still; blocker under 0.6), expression_error (each move of mouth, eyes, brows, smile, turn and nod "
                      "read back with MediaPipe against the driver's, as a share of the move's range; blocker over 0.35) "
                      "with expression_correlation (a warning under 0.6), flicker_levels (the face's brightness jumping "
                      "between frames beyond the driver's own; blocker over 2 levels) and outside_face_unchanged (every "
                      "pixel outside the pasted face is the still's own). On the 10 Dec bench (synthetic faces) they read "
                      "0.91, 0.17, 0.72, 0.96 and 0. Limits: the model draws the face at 512 pixels, so a face filling a "
                      "large frame looks soft; the still shows one side of the head, so a turn far past it is invented and "
                      "identity_cosine drops; the body, hair outside the face crop and background never move. At most max_frames frames (default 750, 30 s at 25 fps). Time on an L4: a 5 s "
                      "driver at 512 pixels takes about 23 s a call warm; the first call on a fresh machine takes about 35 s, "
                      "while the weights load from disk. "
                      "consent is the render.consent.v1 .json record: project, document (where the signed "
                      "permission is kept), disclosure, face_rights (the person in the still), performance_rights "
                      "(the performer in the driving clip) and non_deceptive, each exactly true, and inputs, the "
                      "sha256 of source and driving of this call. A call without it is refused before any machine; "
                      "a record that grants less, or was made for other files, is refused CONSENT_REQUIRED or "
                      "CONSENT_MISMATCH before any weight is pulled or any model loads, and the report keeps the "
                      "record's hash.")),
    cpu_row("video.grade_match", model_output=MODEL_MEDIA, state=SOURCE, machines=GPU_MACHINES, vram_gib=4, cacheable=True, seats=SEATS_LIGHT, wall=1200, default_wall=300, max_files=3,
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
    cpu_row("video.relight", model_output=MODEL_DATA, state=FILES, machines=GPU_MACHINES, vram_gib=10, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=900, max_files=4,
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
                      "out/report.json with flicker (brightness change between neighbouring frames, source against output, and steady true or false). Limits: no cast shadows, and the light already in the picture stays, so it shapes "
                      "and tints a shot rather than replacing its lighting; a flat wall gets no shape. For a scene you "
                      "built in 3D, change its lamps and render again instead. At most max_frames frames (default 600).")),
    cpu_row("video.interpolate", model_output=MODEL_MEDIA, state=FILES, machines=GPU_MACHINES, vram_gib=8, cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=2,
            command=_ops_tools("interpolate_command"), encodes=True,
            params={"video": Param("input", required=True), "factor": Param("enum", choices=(2, 4)),
                    "max_frames": Param("int", minimum=2, maximum=1200)},
            est=measured(19.0, "input_second", "live 12-01 on one L4 (with 3XL's 16 vCPU): 47 new 720p frames in 38 s on a "
                         "machine just made"),
            guidance=("Doubles or quadruples a clip's frame rate by drawing the frames between (FILM, Apache-2.0), on a GPU "
                      "machine when one is free and on CPU, slowly, otherwise. factor is 2 (default) or 4; the length "
                      "and the sound stay. Writes out/interpolated.mp4 and out/report.json with "
                      "flicker (brightness change between neighbouring frames, source against output, and steady true or false, each made frame read against its nearer source frame). For slow motion, then retime "
                      "with ffmpeg.run. Cut at shot changes first: it would blend the two shots. Very fast motion and "
                      "spinning wheels can smear. At most max_frames input frames (default 300).")),
    cpu_row("video.upscale", model_output=MODEL_MEDIA, state=FILES, machines=GPU_MACHINES, vram_gib=16, cacheable=True, seats=1, wall=3600, default_wall=1800, max_files=2,
            command=_ops_tools("upscale_command"), encodes=True,
            params={"video": Param("input", required=True), "height": Param("int", minimum=480, maximum=2160),
                    "seed": Param("int", minimum=0, maximum=2 ** 31 - 1), "max_frames": Param("int", minimum=1, maximum=600)},
            est=measured(165.0, "input_second", "live 12-01 on one L4 (with 3XL's 16 vCPU): 30 frames of 360p to 1080p in 208 s "
                         "on a machine just made; to 720p about half"),
            guidance=("Restores and enlarges a clip with SeedVR2 3B (Apache-2.0), on a GPU machine only: the call waits in "
                      "line until one is free. height is the short side asked for (default 1080). Writes out/upscaled.mp4 "
                      "(the sound is kept) and out/report.json with flicker (brightness change between neighbouring frames, source against output, and steady true or false). It invents detail, so never use the result as evidence "
                      "of what a camera saw, and compare faces and lettering with the source. About 5 s a 1080p frame, so "
                      "send short shots. At most max_frames frames (default 240; 600 at 1080, 150 at 2160).")),
    cpu_row("face.from_audio", model_output=MODEL_DATA, image_label=("audio2face", "v3-0"), state=SOURCE, cacheable=True, seats=SEATS_HEAVY, wall=1200, default_wall=300, max_files=2,
            machines=GPU_MACHINES, vram_gib=4.0,
            command=_ops_tools("from_audio_command"), encodes=False,
            params={"audio": Param("input", required=True), "identity": Param("enum", choices=("Claire", "James", "Mark")),
                    "emotion": Param("input"), "seed": Param("int", minimum=0, maximum=2 ** 31 - 1),
                    "fps": Param("enum", choices=(60, 30))},
            est=estimate(1.0, "input_second", "estimate from a G4 measurement of the same steps, 8 Dec 2026: a 10 s line's "
                         "network in 0.19 s on the GPU and 2.4 to 4 s on 48 CPU threads, its blendshape solve 1 s on CPU"),
            guidance=("Animates a 3D face from a spoken line with NVIDIA Audio2Face-3D v3.0 (NVIDIA Open Model License), on "
                      "a GPU machine (a G4, then an L4). audio is the line (any sound file; read at 16 kHz "
                      "mono, at most 120 s). identity is the model's speaking style: Claire, James or Mark (default). "
                      "emotion is an optional .json input, {\"keys\": [{\"t\": seconds, \"joy\": 0.6, ...}]}, over the "
                      "model's ten emotions (amazement, anger, cheekiness, disgust, fear, grief, joy, outofbreath, pain, "
                      "sadness), each 0 to 1, linear between keys and held past the ends; without it the face is neutral in "
                      "mood. seed (default 0) draws the model's noise: the same line, identity, emotion and seed give the "
                      "same curves. Writes out/face.json: at fps (60, the model's rate, or 30) the 52 ARKit blendshape "
                      "curves (jawOpen, mouthClose, eyeBlinkLeft and the rest, by name), 16 tongue curves, the lower jaw's "
                      "4x4 transform (column-major) and each eye's rotation, frame i at i / fps seconds of the line; and "
                      "out/report.json with the model's revision, the seed and the solve's fit. The curves are solved as "
                      "the Audio2Face-3D SDK solves them; eye-look shapes stay 0 because the eyes come as rotations. Key "
                      "the curves onto shape keys of the same names (render-studio-animation). Nobody's face or voice is "
                      "copied: the identities are the model's own. "
                      "It takes no consent record: it draws no person's likeness and changes nobody's words, it "
                      "only moves a 3D face's shape keys; a line spoken in a cloned or converted voice carries that "
                      "operation's own record.")),

    # -- the measure.* ops (worker/measure.py): each writes out/metrics.json, a studio.report.v1 envelope with a score
    # from 0 to 1 that a failed blocker makes 0, and every one has a blocker a no-op fails ---------------------------
    cpu_row("measure.replay", model_output=NO_MODEL, image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=1,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"record": Param("input", required=True), "rerun": Param("input", required=True),
                    "mode": Param("enum", choices=("exact", "tolerance")), "tolerance": Param("float", minimum=0, maximum=1),
                    "tolerance_db": Param("float", minimum=0, maximum=200), "first": Param("argv"), "second": Param("argv")},
            est=estimate(2, "call", "design estimate: two JSON records compared by hash; tolerance mode decodes each pair"),
            guidance=("Checks that a call replays: record and rerun are two records of the same call, the first and a "
                      "second run of it with nothing cached (each a run.json, render.run.v1, or a call record, "
                      "render.result.v2, saved as a file). Blockers: the same op, version and inputs (and params, when "
                      "both are run.json); two distinct calls that each ran (a cached answer is the same call, never a "
                      "rerun); at least one output; and the outputs equal by sha256 (mode exact, the default) or, with "
                      "mode tolerance, each output that differs passed as a pair, first[i] from the record and second[i] "
                      "from the rerun, within tolerance: pictures and video by mean absolute difference per frame (0 to 1), "
                      "naming the first divergent frame; sound by the difference's level, under -tolerance_db dBFS "
                      "(default 120); JSON by its largest numeric difference; anything else byte for byte. Writes "
                      "out/metrics.json: the checks, replay.match and replay.first_divergence, and score 1 or 0 (a "
                      "replay is a blocker, never a reward). Engines that are exact by hash: 2D raster, FFmpeg with a "
                      "pinned build, Cycles on CPU with a fixed seed; browsers, GLSL and GPU solvers by tolerance.")),
    cpu_row("measure.gesture", model_output=NO_MODEL, image_label=("people", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=1,
            command=_ops_tools("measure_gesture_command"), declared=("out/metrics.json",),
            params={"motion": Param("input", required=True), "plan": Param("input")},
            est=estimate(1, "call", "design estimate: plain arithmetic over one motion's joints"),
            guidance=("Reads a gesture back from a motion (worker/people.py). motion is a render.motion.v1 .json "
                      "(motion.retarget's, motion.layer's, motion.gesture's, video.pose_track's) or a .bvh. Writes "
                      "out/metrics.json (render.gesture_measure.v1): for each hand, the spans with the wrist above its "
                      "shoulder, the highest point, the swings inside each span and their rate, and the hand's quickest speed "
                      "against its shoulder; the root's mean "
                      "speed. With plan (motion.gesture's plan.json or motion.layer's report.json) each planned "
                      "gesture is judged: no hand quicker than 3.6 m/s (captured waves peak at 2.1 to 2.5 calm), a wave is at least 2 swings with the wrist above the shoulder, a raised hand "
                      "is a quarter of the arm above it, a point reaches forward with the arm at least 0.85 of its two bones' length, "
                      "a beat's hand is farthest from where it began within 0.2 s of its word, and a walking root keeps "
                      "within 10 % of its speed in the second before and after the gesture. passed is true when every gesture was judged and "
                      "passes, false when one fails, and null when nothing fails but something was not judged: no plan, "
                      "a pose, a nod, a captured layer; not_judged lists them with the reason. Bones are found by name (game_engine, CMU, "
                      "Mixamo, Rigify, VRoid, VRM). It measures positions, not whether a gesture reads: look at it too.")),
    cpu_row("measure.motion", model_output=NO_MODEL, image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"motion": Param("input", required=True), "min_motion": Param("float", minimum=0),
                    "max_jerk": Param("float", minimum=0), "max_skate": Param("float", minimum=0),
                    "max_penetration": Param("float", minimum=0), "contact_height": Param("float", minimum=0),
                    "max_sole_depth": Param("float", minimum=0), "max_sole_slide": Param("float", minimum=0)},
            est=estimate(1, "call", "design estimate: plain arithmetic over the samples of one file"),
            guidance=("Measures a pose or curve file (motion, a render.motion.v1 .json: {fps, up: y|z (default z), "
                      "ground (default 0), joints: {name: [[x, y, z] per frame]}, feet: [joint names], curves: {name: "
                      "[value per frame]}, limits: {curve: [low, high]}}, in metres and seconds). Blockers: motion "
                      "present (joint path length plus curve range at least min_motion, default 0.05: a still pose "
                      "scores 0); jerk, the 99th percentile of the joints' third difference, under max_jerk (default "
                      "1000 m/s^3; a teleport fails it); foot skate, a foot's horizontal speed while within "
                      "contact_height (default 0.05 m) of the ground and rising or falling under 0.1 m/s, under max_skate (default 0.15 m/s); ground "
                      "penetration, the deepest joint under the ground, under max_penetration (default 0.02 m); and no "
                      "curve sample outside its limits. Where the file holds soles (motion.retarget writes them: points "
                      "under each shoe or bare foot, every frame) two more: no sole under the ground by over max_sole_depth "
                      "(default 0.003 m), and no foot sliding over max_sole_slide (default 0.01 m) in one stand, summed "
                      "over the points that touch, so a foot rolling from heel to toe slides nothing; soles in the "
                      "result also gives how far a foot turns on the spot and frames_off_ground, the frames with no foot "
                      "down (a walk has none). The joints alone cannot tell this: a ball joint at 0 has its shoe in the floor. "
                      "A lane with nothing to read (no feet, no limits, no soles) is "
                      "not_applicable. Writes out/metrics.json with the worst frame of each lane and a score from 0 to "
                      "1. The defaults are design figures, not yet calibrated on filmed motion.")),
    cpu_row("measure.cuts", model_output=NO_MODEL, image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=180, max_files=1,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"video": Param("input", required=True), "cuts": Param("numbers", minimum=0, max_items=500),
                    "tolerance_frames": Param("int", minimum=0, maximum=24), "threshold": Param("float", minimum=0.01, maximum=1)},
            est=estimate(0.2, "input_second", "design estimate: FFmpeg decodes to 64x36 grey, then one pass of frame differences"),
            guidance=("Checks a video's hard cuts against its planned cut list: cuts lists the planned cut times in "
                      "seconds (none for one continuous shot). The picture is decoded to small grey frames; a frame "
                      "whose mean absolute difference from the one before reaches threshold (default 0.25, 0 to 1) and "
                      "peaks there is a cut, and so is a smaller peak of at least 0.03 that is five times the change of "
                      "the frames around it (two shots of like brightness). A change that comes back to the earlier picture within two frames is a "
                      "flash and counts as a spurious cut. Blockers: the picture changes at all; every planned cut "
                      "found within tolerance_frames (default 2); no spurious cut. Warnings: a nearly still picture (no "
                      "frame changes by 0.01), right for a locked shot; the mean offset over half "
                      "the tolerance. Dissolves are not detected, so a plan lists hard cuts only. Writes "
                      "out/metrics.json with each missed and spurious cut's time and frame and a score from 0 to 1.")),
    cpu_row("measure.remake", model_output=NO_MODEL, image_label=("remake", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=600, max_files=2,
            command=_ops_tools("measure_remake_command"), declared=("out/metrics.json", "out/pairs.png"),
            params={"candidate": Param("input", required=True), "reference": Param("input", required=True),
                    "cuts": Param("numbers", minimum=0, maximum=600, max_items=239), "reference_cuts": Param("numbers", minimum=0, maximum=600, max_items=239),
                    "map": Param("numbers", minimum=0, maximum=240, max_items=240), "length": Param("enum", choices=("match", "free")),
                    "max_seconds": Param("float", minimum=1, maximum=600)},
            est=estimate(0.5, "input_second", "design estimate: FFmpeg decodes both videos to 128 pixel frames, then one block "
                         "search eight times a second of each"),
            guidance=("Says which shots of a remake differ most in form from the video it remakes, so the next fix goes "
                      "there. candidate is the remake, reference the original. The score, 0 to 1, is a ranking, never a pass mark: it "
                      "orders the shots of one remake or two remakes of one original, and nobody has calibrated it on remakes "
                      "ranked by hand. It never judges whether subject or words match; those are meant to differ. Shots are "
                      "found by their hard cuts and their fades, dissolves, wipes and slides, or named by cuts and reference_cuts "
                      "(seconds), which is surer when the edit list is known. They pair in order; map instead gives, for each "
                      "shot of the original, the number of the remake's shot that remakes it, or 0 for one left out on "
                      "purpose. Five lanes a pair: rhythm (length), transition (the kind at the shot's head: cut, fade, flash, "
                      "dissolve, wipe, slide, blur, or effect for a whip, zoom, spin or glitch), movement (which way and how "
                      "fast the moving part goes, when it starts and settles), framing (place and size of the largest face, "
                      "else of the moving area) and colour. A handheld, shaking, plain or very short shot has no movement "
                      "score (not_applicable), never a low one. Blockers: both videos decode and show a picture; every "
                      "original shot is paired or left out by map; the total length is within 10% unless length is free, "
                      "which scales both to one length. out/metrics.json holds every pair's readings, worst (the five lowest "
                      "pairs, each with its reason) and worst_by_lane; out/pairs.png shows those five, the original above the "
                      "remake, at the middle of the shot. Videos up to max_seconds (default 180).")),
    cpu_row("measure.layout", model_output=NO_MODEL, image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=1,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"layout": Param("input", required=True), "expect": Param("argv"),
                    "min_font_px": Param("float", minimum=1), "min_letter_px": Param("float", minimum=1), "min_contrast": Param("float", minimum=1, maximum=21),
                    "safe_margin": Param("float", minimum=0, maximum=0.4), "max_overlap_px2": Param("float", minimum=0),
                    "safe_zone": Param("enum", choices=SAFE_ZONE_NAMES),
                    "background": Param("id"), "sample_fps": Param("float", minimum=0.25, maximum=10)},
            est=estimate(1, "call", "design estimate: one SVG or trace read, text widths with Pillow; a video reads "
                         "sample_fps frames a second (at most 600, repeats skipped), about 2 s of Tesseract each"),
            guidance=("Checks the text layout of a frame, reads a finished picture's text, or reads names back from a "
                      "moving picture. A .mp4, .mov, .webm or .mkv layout (a credits roll, a title sequence, a card "
                      "sequence) is sampled at sample_fps frames a second (default 2; lowered so at most 600 frames are "
                      "read; a frame that repeats the last one is skipped) and every expect text, one name or credit "
                      "line each, must be read back exactly from some frame as whole words in order (case and "
                      "punctuation aside; Jon Smith for John Smith is a fail, and Ann is not found inside Anna): P01_read, "
                      "with the nearest reading and its time for each miss; then P02 letter height and P03 contrast of "
                      "its best sighting as for a picture, and P04_order (warning) when names first appear out of the "
                      "list's order. out/metrics.json's credits block gives each name's first time, the sample rate and "
                      "the lines read that match no listed name. Best for proving a credits roll or title card spells "
                      "every name on the list. Not for words inside moving footage or handwriting: use measure.visual. "
                      "A .png or .jpg layout "
                      "is read by its pixels for every expect text (P01_read; Tesseract, with one colour isolated, shaded "
                      "letters followed and the picture turned up to 40 degrees), then each read word must have letters "
                      "of at least min_letter_px (P02, default 1.4 % of the height) and WCAG contrast of at least "
                      "min_contrast (P03, default 3) between its letters and the ground just past their edge. A contrast that "
                      "cannot be read says not_measured and names the text: it does not pass, so judge that text by eye. "
                      "Otherwise layout is an .svg frame (its rect and text elements; groups' "
                      "translate, scale, rotate and opacity are applied (a turned text is measured by the upright box holding it) "
                      "and sizes in px, pt, mm, cm and in are read; a skewed or mirrored group and a size in em or % are "
                      "not measured, which fails the frame as L07_unread when text is "
                      "there), a render's own "
                      "object log (render.trace.v1, out/trace.json of a render with trace: true; see measure.trace) or "
                      "a render.layout.v1 .json trace, {frames: [{t, width, height, background, safe?, elements: [{id, kind: text|box, "
                      "text, font_px, box: [x, y, w, h], ink?: [x, y, w, h], color, opacity, background?}]}]}, where "
                      "ink is the text's drawn extent and box its container. Blockers: some text is drawn; every "
                      "expect text is present; no text past its box or the frame; no two texts overlapping (more than "
                      "max_overlap_px2, default 0); none outside the safe area (safe_margin of each side, default 0.05; or "
                      "safe_zone for a vertical post, the part a platform's own buttons and caption leave free, from "
                      "worker/safe_zones.json, each read from the platform's own page with its address and date: reels "
                      "keeps the top 14%, bottom 35% and 6% each side clear, shorts the top 15%, bottom 35%, left 4.4% "
                      "and right 17.8%, pinterest the top 14%, bottom 41%, left 6% and right 18%, tiktok Meta's numbers "
                      "until TikTok's overlay files are measured, generic_9x16 the larger of them on every side); "
                      "none under min_font_px (default 2% of the height, at least 12); WCAG contrast of each text's "
                      "colour with its opacity over what lies under it at least min_contrast (default 4.5; 3 for text "
                      "of 24 px and more). background is the frame's colour under an SVG: a name (white, black) or six "
                      "hex digits without the # (default ffffff). Writes out/metrics.json with each problem's frame and text and a score "
                      "from 0 to 1.")),
    cpu_row("measure.trace", model_output=NO_MODEL, image_label=("measure-trace", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=1,
            machines=CPU_ONLY, command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"trace": Param("input", required=True), "reference": Param("input", required=True),
                    "min_iou": Param("float", minimum=0.05, maximum=1), "max_delta_e": Param("float", minimum=0, maximum=100),
                    "min_f1": Param("float", minimum=0, maximum=1), "max_jump": Param("float", minimum=0.01, maximum=2),
                    "min_motion": Param("float", minimum=0, maximum=2), "min_frames": Param("float", minimum=0.1, maximum=1)},
            est=estimate(1, "call", "design estimate: two JSON object logs compared frame by frame in plain Python"),
            guidance=("Scores what a program drew against what the golden program drew, from their object logs, not "
                      "their pixels: trace is the run's out/trace.json and reference the golden run's, each a "
                      "render.trace.v1 log that blender.render and manim.render write with trace: true "
                      "({width, height, fps, up?, ground?, set?: {min, max}, frames: [{t, frame, camera?: {pos}, "
                      "elements: [{id, kind: text|box, type, text?, font_px?, box: [x, y, w, h] in pixels, color, "
                      "opacity?, world?, culled?}]}]}). Frames pair by time (min_frames of the reference's, default "
                      "0.9, must pair: a blocker); elements pair by likeness (box IoU, same text, same type). Lanes, each "
                      "an F1 over all frames: text (the drawn strings), layout (pairs whose boxes overlap at IoU min_iou, "
                      "default 0.5), type, colour (same type and CIE76 within max_delta_e, default 10) and spatial (the "
                      "share of the reference's left-right and above-below orders its elements' partners keep). The score "
                      "is the mean of those F1s, so the golden program's own log scores 1. Blockers: something drawn "
                      "(an empty log scores 0); no element jumping more than max_jump (default 0.25 of the frame) in one "
                      "frame where its reference partner does not; the camera above the reference's ground and inside "
                      "its set bounds, when declared. Warnings: an element frozen where its partner moves (min_motion, "
                      "default 0.02 of the frame) and elements wholly off frame. Culled elements (behind the camera or "
                      "outside its view) are not counted. min_f1 (default none) makes a low lane a failed warning. "
                      "Anything drawn by a path the log does not see (raw pixels, putImageData, a texture's own "
                      "picture) escapes it: pair this with measure.visual. measure.layout reads the same log for text "
                      "cut off, overlap, safe area, size and contrast. Writes out/metrics.json with each lane's precision, "
                      "recall and F1 and where each problem is.")),
    cpu_row("measure.visual", model_output=MODEL_DATA, image_label=("measure-visual", "v3"), state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=300, max_files=2,
            command=_ops_tools("measure_command"), declared=("out/metrics.json", "out/heatmap.png"),
            params={"candidate": Param("argv", required=True), "reference": Param("argv", required=True),
                    "noise": Param("argv"), "ids": Param("argv"), "edited": Param("argv"), "lanes": Param("argv"),
                    "expect": Param("enum", choices=("same", "changed", "match")),
                    "width": Param("int", minimum=16, maximum=640), "height": Param("int", minimum=16, maximum=640),
                    "fps": Param("float", minimum=1, maximum=240),
                    "pixel_threshold": Param("int", minimum=0, maximum=255), "noise_margin": Param("float", minimum=1, maximum=10),
                    "max_changed": Param("float", minimum=0, maximum=1), "min_changed": Param("float", minimum=0, maximum=1),
                    "max_unexplained_px": Param("int", minimum=0),
                    "min_ssim": Param("float", minimum=-1, maximum=1), "min_psnr": Param("float", minimum=0, maximum=100),
                    "max_l2": Param("float", minimum=0, maximum=1), "max_delta_e": Param("float", minimum=0, maximum=100),
                    "max_flip": Param("float", minimum=0, maximum=1), "max_lpips": Param("float", minimum=0, maximum=2),
                    "min_dino": Param("float", minimum=-1, maximum=1)},
            est=estimate(1.5, "input_second", "design estimate: FFmpeg decodes both renders to 256x144 RGB, then one "
                         "pure-Python pass a frame per lane; lpips and dino add one model load, a few seconds, then "
                         "batches of 16 frame pairs"),
            guidance=("Compares a candidate render with a reference: each of candidate and reference lists one video or "
                      "the pictures in frame order, decoded at width x height (default 256 x 144). noise lists a second "
                      "render of the reference version: the double-render noise floor, so a pixel counts as changed "
                      "only above pixel_threshold (default 10 of 255) and noise_margin (default 1.5) times that floor. "
                      "expect same (the default) is the null test: no frame may change more than max_changed (default "
                      "0) of its pixels, and SSIM, PSNR and colour difference default to 0.99, 35 dB and 2. expect "
                      "changed wants an edit to show (some frame changes more than min_changed, default 0.001), so a "
                      "no-op scores 0. expect match grades likeness for inverse rendering: the score is the mean over "
                      "frames of SSIM times one minus the colour difference over 30, so the reference itself scores 1. "
                      "ids lists the reference's object-ID pass (flat colours) and edited the colours of "
                      "the objects the edit names: a changed pixel on any other object is unexplained, and more than "
                      "max_unexplained_px (default 0) in a frame fails. A candidate frame that is one flat colour where "
                      "the reference has a picture fails. lanes picks per-frame readings from ssim, psnr, l2, delta_e "
                      "(the default four), flip (NVIDIA FLIP, measured only where the image carries it), lpips (LPIPS "
                      "v0.1 on AlexNet, BSD-2-Clause: a learned perceptual distance, 0 the same picture, about 0.1 a "
                      "visible change; limit max_lpips) and dino (the cosine of DINOv2 ViT-S/14's image embeddings, "
                      "Apache-2.0: 1 the same look, it holds through small moves and relights that sink SSIM, and "
                      "drops when the subject, style or layout changes; limit min_dino); lpips and dino run only when "
                      "named, and a learned similarity is a minor term beside the pixel lanes, never the only one. Each "
                      "is a warning against its declared limit, else a reading. Writes out/metrics.json with per-frame "
                      "stats, the noise floor and changed pixels by object, and out/heatmap.png of the worst frame "
                      "(changed red, unexplained magenta).")),
    cpu_row("measure.text_match", model_output=MODEL_DATA, image_label=("pe-core", "s16-384"), state=READS, cacheable=True, seats=SEATS_HEAVY, wall=900, default_wall=180, max_files=1,
            machines=GPU_MACHINES, vram_gib=2.0,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"candidate": Param("argv", required=True), "prompt": Param("argv", required=True),
                    "negatives": Param("argv"), "max_frames": Param("int", minimum=1, maximum=64),
                    "min_match": Param("float", minimum=0, maximum=1), "allow_text": Param("bool"),
                    "fps": Param("float", minimum=1, maximum=240)},
            est=estimate(8, "call", "design estimate: PE-Core S16-384 (0.35 GB) loaded on a GPU machine, then 8 "
                         "frames and a few texts encoded"),
            guidance=("Scores how well pictures, or a video's frames, match a text prompt (one text, as a one-item list) with PE-Core S16-384 "
                      "(Apache-2.0), an image-text embedding model, on a GPU machine. candidate lists one video or the pictures in "
                      "frame order; at most max_frames (default 8) are sampled evenly. Each frame is compared with the "
                      "prompt, with your negatives (at most 16 texts the picture must not be: other subjects, the "
                      "wrong style) and with fixed foils (a blank image, random noise, an unrelated photograph, a plain "
                      "background); the score is the prompt's mean share of that softmax, 0 to 1, so a picture of "
                      "something else scores near 0. Blockers: some frame; no frame one flat colour; and the "
                      "typographic probe: a frame nearer to the prompt's words written as text than to what they "
                      "describe is the caption hack of such models, and fails unless allow_text is true. min_match "
                      "(default none) makes a low share a failed warning. Writes out/metrics.json with each frame's "
                      "cosine, share, typographic share and nearest text. A learned similarity is a weak judge: use it "
                      "as a minor reward term beside measured checks, never alone.")),
    cpu_row("measure.audio_match", model_output=MODEL_DATA, image_label=("clap", "general-fp16"), state=READS, cacheable=True, seats=SEATS_HEAVY, wall=900, default_wall=180, max_files=1,
            machines=GPU_MACHINES, vram_gib=1.0,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"candidate": Param("argv", required=True), "prompt": Param("argv"), "reference": Param("argv"),
                    "negatives": Param("argv"), "min_match": Param("float", minimum=0, maximum=1),
                    "min_similarity": Param("float", minimum=-1, maximum=1), "max_fad": Param("float", minimum=0),
                    "silent_dbfs": Param("float", minimum=-120, maximum=0)},
            est=estimate(10, "call", "estimate from an L4 measurement, 10 Dec 2026: a cold call 7.4 to 16.8 s (Python, imports and CLAP's "
                         "load 6 to 11 s of it), warm 0.12 s for one 10 s clip and five texts, 0.17 s for two clips, "
                         "2.1 s for FAD over 20 against 20 clips; 0.4 to 0.7 GiB of GPU memory"),
            guidance=("Scores sounds with LAION CLAP larger_clap_general (Apache-2.0, its weights in fp16, 0.39 GB), an "
                      "audio-text embedding model, on a GPU machine: against a text prompt (one text, as a one-item list), "
                      "against a reference set, or both. candidate lists 1 to 32 sound or video files (the first audio "
                      "stream; at most 600 s a side). Each clip is cut into 10 s windows from its start (a longer clip's "
                      "last window is its last 10 s) and its embedding is their normalised mean. With a prompt, each clip "
                      "is compared with the prompt, your negatives (at most 16 texts it must not be) and fixed foils "
                      "(silence, white noise, a pure sine tone, an unrelated sound); A02_match is the prompt's mean share "
                      "of that softmax, 0 to 1. With reference (1 to 32 files: the sound you want, or the stems a mix "
                      "should keep), A03_similarity is each clip's cosine to the reference set's mean embedding, averaged "
                      "(same instrument about 0.97, another about 0.40 on the bench), and A04_fad the Frechet audio "
                      "distance between the two sides' 10 s windows (lower is closer; 0.08 for two sets of one "
                      "distribution, 1.4 against noise and tones on the bench); FAD is a reading for comparing calls of "
                      "similar size, since under a few hundred windows a side it rests on few samples. The score is the "
                      "mean of the share and the similarity. Blockers: every input holds sound, and no candidate is "
                      "silent (under silent_dbfs, default -60). min_match, min_similarity and max_fad (default none) make "
                      "a low or high reading a failed warning. A text prompt is the weak side. On 12 single instruments, "
                      "noise and a tone it named 9 of 14 clips: close percussion was confused (bass drum and snare read as "
                      "tom, marimba as kalimba), and short decaying notes (a 25 s piano clip scored 0.15 against "
                      "\"piano\"; piano and xylophone read as glockenspiel) lose most of their "
                      "share to the sine-tone foil, probably because a struck note fading to a pure tone sounds like one to the "
                      "model. A reference clip is the strong side: the same bench paired every instrument with its own "
                      "recording (cosine 0.97 against 0.40 for the next). So for percussion, plucked or struck notes, "
                      "sparse or quiet sounds, or any call that must tell near neighbours apart, give reference (one to "
                      "32 clips of the wanted sound) rather than a prompt, or both and gate on min_similarity; keep "
                      "prompts for broad classes (rain, speech, a crowd), add negatives for the near misses you care "
                      "about, and read A02_match as relative between your candidates, never as a probability. "
                      "Writes out/metrics.json with each clip's cosine, share, nearest text, reference cosines and "
                      "FAD, and the model named. A learned similarity is a weak judge: use it as a minor reward term "
                      "beside measured checks (sound.measure), never alone.")),
    # -- physics: rows of start states stepped through one MJCF model, sampled, measured (worker/physics.py) ------
    cpu_row("physics.batch", model_output=NO_MODEL, image_label=("mujoco-warp", "4-1-0"), state=DERIVED, wall=900, default_wall=300, max_files=room(4),
            machines=GPU_MACHINES, vram_gib=6.0,
            command=_ops_tools("physics_batch_command"), declared=_PHYSICS_OUTPUTS, params=_PHYSICS_RUN,
            est=estimate(3.4, "call", "estimate from a G4 measurement of the same steps, 8 Dec 2026: MuJoCo Warp 4.1 in "
                         "deterministic mode, 1,024 humanoid rows x 1,000 steps in 3.1 to 3.4 s in process with a warm "
                         "kernel cache, 650 KB out; a cold compile adds 16 s (humanoid) to 87 s (cloth)"),
            guidance=("Steps many start states (rows) of one MuJoCo model (MJCF .xml) at once on a GPU with MuJoCo Warp "
                      "(Apache-2.0), every row a world of one batch: for sweeps, fall tests and training data. steps "
                      "is how many timesteps (the model's own timestep); stride samples every row's state every stride "
                      "steps (default steps/100). Rows come from a rows .json input, {\"rows\": [{\"id\", \"qpos\", "
                      "\"qvel\", \"ctrl\"}]} (a missing field keeps the start state), or from count rows of the start "
                      "state (keyframe, default the model's first) with seeded noise (qpos_noise on hinge and slide "
                      "joints, qvel_noise on every velocity, seed); row 0 has none; ctrl is held for the whole run. At "
                      "most 65,536 rows and count x steps 40,000,000 a call (about 30 s for a humanoid on a G4). "
                      "determinism ALL (default) gives the same bits for the same call every time, about 6.7 times "
                      "slower than NONE. Contact and constraint buffers are sized from the model (a CPU probe, times "
                      "buffer_margin, default 2) or named (nconmax, njmax a world); a world that overflows them fails "
                      "the call PHYSICS_OVERFLOW, never a result with dropped contacts. measures: upright (default), "
                      "displacement (default), energy, penetration, contacts (one event a contact pair begins: time, "
                      "bodies, force, impulse; at the stride's resolution), of the body named by body (default the "
                      "first free-jointed one); fallen is a final height under fallen_below metres, or half the start; "
                      "strain, for a model with flex (cloth, rope: MJCF flexcomp), each edge's length over its rest "
                      "length (strain_max, strain_final_p95); limits, every limited hinge or slide joint's overshoot "
                      "past its range (the largest, its joint and time, each joint past limit_tolerance, default 0.01 "
                      "rad or m); speed, the largest |qvel| and exploded (not finite, or past explode_above, default "
                      "100). report.json's stability judges every row: unstable when it diverged, exploded, went past "
                      "a joint limit, sank a contact past penetration_tolerance (default 0.02 m; MuJoCo's own contact is soft, so a thing landing "
                      "at more than about 2.7 m/s sinks past it: give the geoms solref=\"0.004 1\" in the model) or, with strain measured, "
                      "stretched a flex edge more than 10 % past its rest length, with the stable "
                      "count and each unstable row's reasons; a robotics scene check asks for penetration, energy, "
                      "limits and speed. frames (1 to 16) renders that many samples, evenly spaced, of row frame_row "
                      "(default 0) from cameras (the model's cameras by name, default all, at most 4; the free camera "
                      "for a model with none) at frame_size [width, height] (default 320x240, at most 1280x1024) "
                      "with MuJoCo's own renderer, offscreen through EGL (frame_renderer filament draws the RGB with "
                      "MuJoCo's physically based Filament renderer on Vulkan in software instead, the depth still "
                      "EGL's; its first frame compiles shaders, about 1 s): out/frames/<camera>.png (the frames side by "
                      "side, four to a row), out/frames/frames.npz (each camera's rgb and depth in metres) and "
                      "out/frames/frames.json (each camera's field of view, focal length in pixels and pose at every "
                      "frame). export_row (a row index) writes that row as caches previs "
                      "and matte load: out/cache/<flex>.obj and <flex>.pc2 (Blender's Mesh Cache PC2, every sample) for "
                      "each flex, and out/cache/tracks.json (render.tracks.v1) of the free bodies. "
                      "Writes out/rows.npz (row_id, t, qpos and qvel as [row, sample, coordinate], final_qpos, "
                      "final_qvel, diverged), out/measures.json and out/report.json (buffers, device, versions, "
                      "state_hash, output_hash, cache). The first call of a model's structure on a GPU compiles its "
                      "kernels (16 to 90 s) and writes out/kernel_cache.tar: keep it and name it as kernel_cache next "
                      "time (report.json's cache.key says what it is for: the model's structure, the GPU, the versions "
                      "and the determinism mode; a mass or size change keeps it, an added body does not), and the call "
                      "starts in under a second. physics.run steps the same rows on CPU. A policy in the loop: policy (a policy.json of kind mlp or linear, tanh, obs [qpos, qvel], act_dim the "
                      "model's actuators) with weights (its weights.npz, W0 b0 ...) sets every row's ctrl from every "
                      "row's state each act_every steps (default 1), so many rollouts of one policy run at once; "
                      "physics.run steps the same policy row by row on CPU.")),
    cpu_row("physics.run", model_output=NO_MODEL, state=DERIVED, wall=1800, default_wall=300, max_files=room(4), user_sized=True,
            command=_ops_tools("physics_run_command"), declared=_PHYSICS_OUTPUTS, params=_PHYSICS_RUN,
            est=estimate(10.0, "call", "design estimate: MuJoCo C steps a humanoid at tens of thousands of steps a "
                         "second a core, one row a thread on 16 vCPU"),
            guidance=("Steps one MuJoCo model (MJCF .xml) from a few start states on CPU with MuJoCo C (Apache-2.0): a "
                      "single world, or up to 256 rows, one a thread, count x steps at most 20,000,000. steps is how many of the "
                      "model's own timesteps; stride keeps every stride-th state (default steps/100). rows is a .json "
                      "{\"rows\": [{\"id\": \"lift\", \"ctrl\": [0.47, -0.1, 0.012]}, ...]}: one row is one run; ctrl has one "
                      "number an actuator, in the order of the model's <actuator>; qpos and qvel set the whole start state; "
                      "what a row leaves out is the model's (keyframe, default its first). Without rows, count runs start with "
                      "seeded noise (qpos_noise, qvel_noise, seed). ctrl is held for the whole run: for a smooth move give a "
                      "position actuator timeconst (0.6 s, say) and the target as ctrl. For controls that change, use "
                      "robot.move (a real arm's job as a list of steps) or physics.control (one call an interval). policy is "
                      "only for a trained or linear controller: a policy.json {\"kind\": \"mlp\" or \"linear\", \"act_dim\": number "
                      "of actuators, \"obs\": [\"qpos\", \"qvel\"], \"hidden\": [64, 64]} with weights (an .npz of W0, b0, W1, ...) "
                      "sets ctrl from the state every act_every steps (default 1). measures: upright and displacement (both "
                      "default) of body, energy, penetration, contacts, strain (cloth and rope), limits, speed. frames (1 to 16) "
                      "draws row frame_row from cameras at frame_size into out/frames/; export_row writes a row's caches. Writes "
                      "out/rows.npz, out/measures.json, out/report.json and out/metrics.json: read its verdict, since a call "
                      "that succeeded can hold a run that failed (a contact deeper than penetration_tolerance, default 0.02 m, "
                      "a thread stretched past 10 %). A row that fills MuJoCo's arena fails the call PHYSICS_OVERFLOW. The same "
                      "call gives the same bits. A whole example that ran, an arm lifting a cup under a falling cloth, with the "
                      "contact settings that keep the elbow out of the cloth: "
                      "skills/render-box-game-engines-physics/examples/arm-cup-cloth/README.md.")),
    cpu_row("physics.control", model_output=NO_MODEL, image_label=("robotics", "v1"), state=READS, seats=SEATS_LIGHT, wall=900, default_wall=120,
            max_files=room(4), command=_ops_tools("physics_control_command"), declared=("out/obs.json", "out/"),
            params=_PHYSICS_CONTROL,
            est=estimate(1.0, "call", "design estimate: MuJoCo C steps a 2-link arm and a box thousands of steps a "
                         "second, and one EGL frame of 320 x 240 takes about 0.13 s on a render-cpu-film machine"),
            guidance=("Drives one MuJoCo model (MJCF .xml, with its meshes as further inputs) step by step with MuJoCo C "
                      "(Apache-2.0), for a controller, a policy or an agent that acts on what it sees. A call may reset "
                      "(reset true, or keyframe), set qpos and qvel, holds ctrl (one number an actuator) for steps steps "
                      "(default 1, 0 only observes), and writes out/obs.json: time, qpos, qvel, act, ctrl, sensordata by "
                      "sensor name, contacts (geoms, distance, normal force), the largest velocity over the steps, "
                      "MuJoCo's warnings and diverged (an unstable or non-finite state, after which the next call starts "
                      "from the model's initial state); frames true renders the state after the steps from cameras "
                      "(the model's own, by name, or free; at most 4) at frame_size into out/frames/ (RGB and depth, as "
                      "physics.run's verification frames). For many calls, open a session of this op (op_family "
                      "physics.control): it keeps the model compiled and its state between calls, so each call continues "
                      "where the last one ended while it names the same model files, and starts again when they change "
                      "or reset is true. Every answer carries the whole state and names it (from_state, state), so any "
                      "call can be repeated from it; close the session when done, since it holds a machine. A session "
                      "that declares limits.memory_gib 4 shares its host. controller joint_pd holds the motors named by arm "
                      "at joint_target (one joint position each; kp in 1/s^2, kd), with gravity and joint damping cancelled. "
                      "controller predictive (in-hand manipulation, a dexterous hand turning a held object) is MuJoCo MPC's "
                      "predictive sampling: every replan steps (5) it rolls samples (16) noisy copies of the plan horizon "
                      "(25) steps ahead on a copy of the state, noise a share (0.1) of each actuator's range, and keeps the "
                      "cheapest at moving the object's site end_effector to target and target_quat; it writes ctrl for the "
                      "actuators in arm (all by default) and reports error_m, error_rad and plan_cost. A controller moves a site instead of you "
                      "writing ctrl: controller ik_pose (joint position targets by damped least squares, for position "
                      "actuators; damping), osc_pose (joint torques of a spring at the site with gravity cancelled, "
                      "for motors; kp, kd) or mocap_weld (moves the mocap body named by mocap, which the model welds "
                      "to the hand) takes end_effector (a site name) and target ([x, y, z] in metres, world frame) "
                      "and steers toward it on every step of the call, never more than 0.1 m ahead of the site; arm "
                      "names the actuators it drives (default all, on hinge or slide joints) and ctrl still sets the "
                      "others, a gripper say. With target_quat ([w, x, y, z], world frame) ik_pose and osc_pose turn the "
                      "site to that orientation as well, never more than 0.5 rad ahead, and the answer adds quat and "
                      "error_rad; without it they control position only. The answer's controller "
                      "block gives the site's position and error_m, so step until error_m is small. controller "
                      "base_velocity drives a base that moves on two slide joints and a turning hinge: arm names "
                      "their three actuators in that order (motors or velocity actuators; kp in 1/s for motors) and "
                      "base_velocity is [forward m/s, left m/s, turn rad/s] in the base's own frame; the answer "
                      "gives the velocity reached and its error. A base on wheels is driven by ctrl. mocap with "
                      "mocap_pose ([x, y, z] or with a quaternion w x y z) places a mocap body, and equality_on and "
                      "equality_off switch the model's named equality constraints, to attach and release a weld; the "
                      "answer lists every mocap pose and equality switch, and a reset restores the model's own.")),
    # A policy in the loop of a robot environment package (worker/env_rollout.py over worker/rbenv.py; MuJoCo C).
    cpu_row("env.rollout", model_output=NO_MODEL, image_label=("envrollout", "v1"), state=READS, seats=SEATS_LIGHT, wall=3600, default_wall=300,
            max_files=room(4), command=_ops_tools("env_rollout_command"),
            **_files(("out/metrics.json", "out/rollouts.npz", "out/report.json", "out/poses.json"),
                     {"out/poses.json": lambda p: p.get("poses")}),
            params={"package": Param("input", required=True), "policy": Param("input", required=True),
                    "poses": Param("bool"), "weights": Param("input"), "randomize": Param("input"),
                    "min_success_rate": Param("float", minimum=0, maximum=1),
                    "episodes": Param("numbers", minimum=0, maximum=1_000_000, max_items=256),
                    "count": Param("int", minimum=1, maximum=256), "seed": Param("int", minimum=0, maximum=2**31 - 1),
                    "record": Param("enum", choices=("none", "states"))},
            est=estimate(5.0, "call", "design estimate, not a live call: MuJoCo C steps a tabletop arm scene thousands "
                         "of steps a second on one core, an episode is a few thousand steps plus the policy's own time, "
                         "and a call of 50 episodes is taken"),
            guidance=("Runs a policy in the loop of one robot environment package (render.robot_env.v1, checked first "
                      "with render env lint) and scores it. package is a .zip of the folder that holds env/ and hidden/. "
                      "policy is your own policy.py, which defines act(obs) and returns the action (obs is a dict of "
                      "arrays by the keys of observe.json; an optional reset() is called before each episode), an "
                      "actions.npz whose actions array [episode, step, action] is replayed open loop, or a policy.json "
                      "of the policy contract ({kind: mlp, linear or pd_targets, obs: [observation keys in order], "
                      "act_dim, hidden, activation: tanh, obs_norm: {mean, std} or null, act_scale}) with its "
                      "weights.npz as weights (W0, b0, W1, b1, ..., each W [in, out]; the action is tanh of the last "
                      "layer times act_scale; pd_targets holds targets [row, action] and an optional hz, and no "
                      "weights), or a controller without training: kind zero, random, steps (a scripted hand), route (a maze) or "
                      "sampling (a planner), which read the simulator's state (package-form.md of the skill "
                      "render-box-benchmark-environments). Episodes are rows "
                      "of the package's frozen list hidden/episodes.npz (episodes, default every row) or count new "
                      "resets drawn from seed; up to 256 a call. Each episode runs to success (when eval.json says "
                      "end_on_success), to the horizon, or until the state diverges. out/metrics.json gives "
                      "success_rate with its Wilson 95% interval, mean_return, mean_steps and diverged, and keeps two "
                      "verdicts apart: no_divergence (no episode diverged) and success_pass (success_rate at least "
                      "min_success_rate, default 0.5); pass needs both. randomize is a .json of what changes by "
                      "episode, drawn from its own seed: scale ranges [lo, hi] for body_mass, geom_friction, "
                      "dof_damping, dof_frictionloss, dof_armature and actuator_gain (one draw an episode, the whole "
                      "model scaled from its own values), action_delay_steps [lo, hi] (whole control steps the action "
                      "arrives late), action_lag_s [lo, hi] (the time constant of a first-order actuator lag on the "
                      "action), and action_noise and observation_noise (standard deviations; the policy sees the "
                      "noisy observation and the recording keeps the true one). Then rollouts.npz also holds "
                      "randomized [episode, parameter], report.json names the parameters, recorded actions are the "
                      "ones that reached the actuators, and metrics.json's randomization gives each parameter's "
                      "success rate in the lower and the upper half of its draws; out/rollouts.npz holds success, returns, steps and diverged by "
                      "episode, and with record states also states [episode, step, nq + nv], actions, rewards and "
                      "observations [episode, step + 1, numbers] (the keys side by side, row 0 the reset), NaN after an "
                      "episode ends; out/report.json carries the versions and output_hash. Episodes run one after "
                      "another, so the same call gives the same output_hash on one machine. The runtime drives "
                      "joint_position, joint_velocity and torque controllers directly, and with ik_pose, osc_pose or "
                      "mocap_weld the action is a step of the end effector [dx, dy, dz] then the gripper, by "
                      "position only. Prove a package before you publish it: a policy that returns zeros should score 0 "
                      "and the scripted expert 1. With poses true it also writes out/poses.json: for each episode, at its "
                      "reset, the world pose [x, y, z, qw, qx, qy, qz] of every named body and site and of robot_base, for "
                      "writers of episode files.")),
    # A small policy trained on CPU for one environment package (worker/policy_train.py; NumPy beside MuJoCo C).
    cpu_row("policy.train", model_output=NO_MODEL, image_label=("policytrain", "v1"), state=DERIVED, seats=SEATS_LIGHT, wall=3600, default_wall=600,
            max_files=room(3), command=_ops_tools("policy_train_command"),
            declared=("out/policy.json", "out/weights.npz", "out/training.json"),
            params={"package": Param("input", required=True), "method": Param("enum", choices=("clone", "search")),
                    "episodes": Param("input"), "kind": Param("enum", choices=("mlp", "linear")),
                    "hidden": Param("numbers", minimum=1, maximum=256, max_items=3),
                    "epochs": Param("int", minimum=1, maximum=5000),
                    "iterations": Param("int", minimum=1, maximum=10_000),
                    "directions": Param("int", minimum=1, maximum=256), "top": Param("int", minimum=1, maximum=256),
                    "resets": Param("int", minimum=1, maximum=64),
                    "step_size": Param("float", minimum=1e-5, maximum=10.0),
                    "noise": Param("float", minimum=1e-5, maximum=10.0),
                    "seed": Param("int", minimum=0, maximum=2**31 - 1), "only_success": Param("bool")},
            est=estimate(5.0, "call", "design estimate, not a live call: cloning a few thousand recorded steps into a "
                         "two-layer network takes seconds of NumPy, and a search of 50 iterations of 17 episodes of "
                         "four resets is a few thousand short episodes of MuJoCo C on one core"),
            guidance=("Trains a small policy on CPU for one robot environment package (render.robot_env.v1, the zip "
                      "env.rollout takes) and writes it as a policy file: out/policy.json and out/weights.npz, which "
                      "env.rollout runs as policy and weights, and out/training.json, the curve. method clone "
                      "(default) is behaviour cloning: episodes is the rollouts.npz of env.rollout with record "
                      "states (a scripted expert, a replayed teleoperation or any policy worth copying; record whole "
                      "episodes, on a package scored by reward terms, so the record shows the goal being held); its "
                      "observations and actions are fitted by a tanh network (kind mlp, hidden default [32, 32], or "
                      "kind linear) with Adam on the squared error of the action over its scale, for epochs passes "
                      "(default 200), every fifth episode held out when there are five or more; only_success keeps "
                      "the episodes that succeeded; diverged ones are never learned from. method search is "
                      "reinforcement learning without a gradient, augmented random search (Mania, Guy and Recht, "
                      "2018): each of iterations (default 50) tries the weights moved by noise (default 0.05) along "
                      "directions (default 8) random directions, both ways, on the same resets (default 4) drawn "
                      "from seed, and steps by step_size (default 0.05) toward the top (default half) directions "
                      "that returned more; kind linear by default, and the policy that scored best on a fixed set "
                      "of resets is the one kept. The return is the package's own: its reward terms where "
                      "hidden/success.json holds them, else 1 on the step of success, which is too sparse to search "
                      "on, so give a package reward terms before method search. training.json holds first, last, "
                      "improved and the curve (clone: the loss each epoch, with held_out_first and held_out_last; "
                      "search: the mean return each iteration), the counts it ran on and output_hash; the same call "
                      "repeats it. A falling loss is not a working policy: score the result with env.rollout on "
                      "the package's frozen episodes and read success_rate and its interval. This is a small-policy "
                      "trainer on observation numbers: no camera observations, no action chunks, no transformer or "
                      "diffusion policy, no GPU; at most 2,000,000 recorded steps a clone and 20,000,000 simulation "
                      "steps a search.")),
    # What sensors would report: the model's sensors under a seeded noise, bias, delay and loss model, and a lidar
    # of rays cast with MuJoCo's own ray caster (worker/sensor_sim.py; MuJoCo C).
    cpu_row("sensor.simulate", model_output=NO_MODEL, image_label=("sensordata", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=room(4), command=_ops_tools("sensor_simulate_command"), encodes=False,
            declared=("out/sensors.npz", "out/sensors.json"),
            params={"model": Param("input", required=True), "trace": Param("input"),
                    "row": Param("int", minimum=0, maximum=255), "sensors": Param("argv"),
                    "ctrl": Param("numbers", minimum=-1e6, maximum=1e6, max_items=4096),
                    "noise_std": Param("numbers", minimum=0, maximum=1e6, max_items=256),
                    "bias_std": Param("numbers", minimum=0, maximum=1e6, max_items=256),
                    "quantise": Param("float", minimum=0, maximum=1e6), "delay_s": Param("float", minimum=0, maximum=10),
                    "dropout": Param("float", minimum=0, maximum=0.99), "seed": Param("int", minimum=0, maximum=2**31 - 1),
                    "lidar_site": Param("id"), "beams": Param("int", minimum=1, maximum=4096),
                    "rings": Param("int", minimum=1, maximum=64), "fov_deg": Param("float", minimum=1, maximum=360),
                    "vertical_fov_deg": Param("float", minimum=0, maximum=180),
                    "range_min": Param("float", minimum=0, maximum=1000), "range_max": Param("float", minimum=0.01, maximum=10_000),
                    "range_std": Param("float", minimum=0, maximum=100)},
            est=estimate(2.0, "call", "design estimate, not a live call: one mj_forward a sample and one ray a beam; "
                         "MuJoCo casts hundreds of thousands of rays a second at a scene of boxes on one core"),
            guidance=("Turns a MuJoCo model's ideal sensor readings into what a real sensor would report, and scans the "
                      "scene with a lidar. model is the MJCF .xml (its meshes as further inputs); trace is out/rows.npz "
                      "of physics.run (row picks the row, default 0), and without it the model's initial state is read "
                      "once. Every sensor the model declares (or those named in sensors) is read at each sample, then, in "
                      "this order: delayed by delay_s (the reading at time t is the ideal one at t - delay_s, by "
                      "interpolation), offset by a bias drawn once a sensor from bias_std, given white noise of "
                      "noise_std (one number, or one a sensor in the order of sensors), rounded to quantise, and with "
                      "the share dropout of samples lost, which repeat the last one that arrived. lidar_site names a "
                      "site: a fan of beams (default 360) over fov_deg (default 360, about the site's z axis, from its x "
                      "axis) and rings (default 1) over vertical_fov_deg (default 30) is cast with MuJoCo's ray caster "
                      "against every geom but the site's own body; a range outside range_min to range_max (0.05 to 30 "
                      "m) is 0, no return; range_std adds noise and dropout drops beams. Everything random comes from "
                      "seed, so the same call gives the same bytes. out/sensors.npz holds t, ideal and measured "
                      "[sample, number], and with a lidar lidar_ideal, lidar and lidar_geom [sample, ring, beam] with "
                      "the angles in degrees; out/sensors.json names each sensor's columns, its bias and the error it "
                      "was given. Readings come from the stored positions and velocities: an accelerometer, force or "
                      "torque sensor is right only when ctrl is the control that was held. Camera pictures and masks "
                      "are dataset.labels.")),
    # A labelled picture set from one model: masks, boxes, depth and poses by ray casting, in COCO, YOLO and BOP
    # (worker/dataset_labels.py; MuJoCo C, its renderer for the colour picture).
    cpu_row("dataset.labels", model_output=NO_MODEL, image_label=("sensordata", "v1"), state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=1800,
            default_wall=300, max_files=room(4), command=_ops_tools("dataset_labels_command"), encodes=False,
            declared=("out/dataset.zip", "out/labels.json", "out/recipe.json"),
            params={"model": Param("input", required=True), "trace": Param("input"),
                    "take": Param("enum", choices=("samples", "rows")), "row": Param("int", minimum=0, maximum=255),
                    "count": Param("int", minimum=1, maximum=1024),
                    "scatter": Param("numbers", minimum=-1000, maximum=1000, max_items=5),
                    "settle_steps": Param("int", minimum=0, maximum=20_000),
                    "seed": Param("int", minimum=0, maximum=2**31 - 1), "cameras": Param("argv"),
                    "size": Param("numbers", minimum=16, maximum=640, max_items=2), "objects": Param("argv"),
                    "parts": Param("bool"), "forms": Param("argv"), "rgb": Param("bool"),
                    "min_pixels": Param("int", minimum=1, maximum=100_000)},
            est=estimate(20.0, "call", "design estimate, not a live call: one ray a pixel and one more pass an object, "
                         "at 320 x 240 with four objects about 0.4 M rays a picture, and 64 pictures are taken"),
            guidance=("Writes a labelled picture set from one MuJoCo model (MJCF .xml, its meshes as further inputs), "
                      "for training a detector, a segmenter or a pose estimator. A picture is one state seen by one of "
                      "the model's named cameras (cameras, default all, at most 8) at size ([width, height], default "
                      "320 x 240, at most 640 x 480). The states are a recipe drawn here: scatter [x min, y min, x "
                      "max, y max, z] drops every free body at a uniform place in that box with a uniform turn about "
                      "the vertical, settle_steps (default 500) of physics settle it, and count scenes (default 8) are "
                      "made from seed, scene i from seed and i alone. Or they come from trace, out/rows.npz of "
                      "physics.run: take samples (default) is count evenly spaced samples of row, take rows the last "
                      "sample of each of the first count rows. With neither, the model's initial state. The labelled "
                      "objects are the bodies named in objects, else every body on a free joint, each with everything "
                      "attached below it; parts true makes every body below them its own object, which is part "
                      "segmentation. Labels are computed, not drawn: one ray a pixel through MuJoCo's ray caster "
                      "gives the object and the depth at every pixel, and a second pass an object alone gives its "
                      "whole outline, so each object has its visible mask, visible and whole boxes, visible share, "
                      "and its pose in the camera's frame; an object under min_pixels (default 4) visible pixels is "
                      "listed but not annotated. Hinge and slide joints of an object are labelled with their axis, "
                      "anchor, value and range. out/dataset.zip holds images/ (colour, MuJoCo's renderer; rgb false "
                      "leaves them out), masks/ (16-bit object numbers), depth/ (16-bit millimetres) and labels.json, "
                      "and the forms asked (forms, default all): coco.json (boxes and run-length masks), labels/ "
                      "with data.yaml (YOLO boxes) and bop/000000/ (a BOP scene: rgb, depth, mask_visib, "
                      "scene_camera.json, scene_gt.json, scene_gt_info.json, poses in millimetres; the object's frame "
                      "is its body frame, and no models folder is written). out/recipe.json records the recipe, the "
                      "model's hash and labels_hash, which covers labels, masks and depth and is the same on every "
                      "machine; the colour pictures are the machine's renderer's. Geoms in groups 3 to 5 are not "
                      "drawn and not labelled. Up to 1,024 pictures and 64 objects a call.")),
    # Robot logs and outside datasets (worker/robot_logs.py in the tool venv: NumPy, h5py, pyarrow; standard library parsers).
    cpu_row("log.read", model_output=NO_MODEL, image_label=("robotdata", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=room(2), command=_ops_tools("log_read_command"),
            declared=("out/series/", "out/topics.json", "out/report.json"),
            params={"log": Param("input", required=True), "topics": Param("argv"),
                    "max_messages": Param("int", minimum=1, maximum=2_000_000)},
            est=estimate(3.0, "call", "design estimate, not a live call: pure-Python decoding reads about 100,000 small "
                         "messages a second on one core and a call of a few minutes of a robot's log is taken"),
            guidance=("Reads a recorded robot log into one table of numbers a topic, for physics.fit, measure.replay and "
                      "charts. log is an MCAP file (messages encoded json, ros1 or cdr with their ros1msg or ros2msg "
                      "schema; chunks plain, zstd or lz4), a ROS 1 bag (format 2.0, chunks plain or bz2) or a PX4 ULog. "
                      "Each message is decoded from the definition the file carries; numeric fields are flattened by "
                      "dotted name (pose.position.x, position[3]) and text fields are listed as dropped. topics keeps "
                      "only the named topics; max_messages (default 2,000,000) bounds the call. Writes "
                      "out/series/<topic>.csv (t in seconds of log time, then the fields), out/topics.json (type, "
                      "encoding, messages, first and last time, mean rate, fields, dropped) and out/report.json with "
                      "output_hash. A ROS 2 .db3 bag is refused: convert it to MCAP first.")),
    cpu_row("log.write", model_output=NO_MODEL, image_label=("robotdata", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=room(2), command=_ops_tools("log_write_command"),
            **_files(("out/log.mcap", "out/log.hdf5", "out/report.json"),
                     {"out/log.mcap": lambda p: p.get("form", "mcap") == "mcap", "out/log.hdf5": lambda p: p.get("form") == "hdf5"}),
            params={"record": Param("input", required=True), "form": Param("enum", choices=("mcap", "hdf5")),
                    "hz": Param("float", minimum=0.001, maximum=100_000)},
            est=estimate(2.0, "call", "design estimate, not a live call: one JSON message per array and control step, "
                         "a batch of 50 episodes of a few hundred steps is taken"),
            guidance=("Writes the record of a batch of episodes (the rollouts.npz of env.rollout with record states, "
                      "demo.generate or dataset.read) as a robot log. form mcap (the default) writes out/log.mcap: one "
                      "channel per array (/episode/actions, /episode/observations, /episode/states, /episode/rewards) "
                      "with one JSON message a control step ({episode, step, data}) and /episode/summary at each "
                      "episode's end, log time (step + episode offset) / hz (default 20); Foxglove and the mcap tools "
                      "open it and log.read reads it back. form hdf5 writes every array to out/log.hdf5. "
                      "out/report.json gives the file's sha256, episodes and messages.")),
    cpu_row("dataset.read", model_output=NO_MODEL, image_label=("robotdata", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=room(2), command=_ops_tools("dataset_read_command"),
            declared=("out/rollouts.npz", "out/report.json"),
            params={"dataset": Param("input", required=True),
                    "form": Param("enum", choices=("lerobot", "robomimic", "minari", "d4rl", "rlds")),
                    "obs_keys": Param("argv"), "action_key": Param("id"),
                    "max_episodes": Param("int", minimum=1, maximum=10_000)},
            est=estimate(3.0, "call", "design estimate, not a live call: reading a few hundred low-dimensional "
                         "episodes from HDF5 or Parquet takes seconds"),
            guidance=("Reads an outside demonstration dataset into the record form env.rollout saves, so policy.train "
                      "clones it, env.rollout replays its actions and log.write logs it. dataset is a LeRobot dataset "
                      "folder as a .zip (meta/info.json and the Parquet tables under data/), a robomimic, Minari or "
                      "D4RL .hdf5 (form found from its groups, or name it), or a record .npz. Low-dimensional "
                      "observation keys are joined side by side, in obs_keys' order when given (else sorted); image "
                      "and video keys are named in skipped and never read. action_key names LeRobot's action column "
                      "(default action). Writes out/rollouts.npz (steps, success, diverged, returns, actions, rewards, "
                      "observations [episode, step + 1, numbers], NaN after each end) and out/report.json "
                      "(observation_keys with widths, action_dim, skipped, success_known and rewards_known: a dataset "
                      "without them gets none invented, output_hash). RLDS TFRecords need TensorFlow Datasets and are "
                      "refused by name.")),
    # A scientific dataset to arrays (worker/data_read.py: SciPy for NetCDF classic, h5py for HDF5 and NetCDF-4, DICOM
    # and GeoTIFF read with the standard library and numpy).
    cpu_row("data.read", model_output=NO_MODEL, image_label=("robotdata", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=room(2), command=_ops_tools("data_read_command"),
            declared=("out/arrays.npz", "out/data.json"),
            params={"data": Param("input", required=True), "variables": Param("argv"),
                    "stride": Param("int", minimum=1, maximum=64)},
            est=estimate(2.0, "call", "design estimate, not a live call: decoding a few hundred megabytes of NetCDF, "
                         "HDF5 or DICOM slices takes seconds"),
            guidance=("Reads a scientific dataset into plain arrays so a later step draws numbers, not a file format. "
                      "data is a NetCDF file (classic or 64-bit offset through SciPy; NetCDF-4 through h5py), any HDF5 "
                      "file (.h5, .hdf5, .he5), a DICOM file (.dcm) or a .zip of DICOM slices, or a GeoTIFF. The format "
                      "is found from the file's first bytes. NetCDF and HDF5: every numeric variable (or those named in "
                      "variables, HDF5 paths without the leading slash), with CF packing undone: _FillValue and "
                      "missing_value to NaN, then valid_min, valid_max and valid_range, _Unsigned, and scale_factor and "
                      "add_offset; dimension names from NetCDF dimensions or HDF5 dimension scales; text variables are "
                      "named in skipped. DICOM: implicit or explicit VR, deflated, big endian or RLE Lossless; the "
                      "largest series in the zip becomes one volume (z, y, x) ordered by Image Position (Patient) along "
                      "the slice normal, rescaled by slope and intercept (Hounsfield units for CT), with spacing_mm, "
                      "origin, orientation, the window and the slice-gap spread; JPEG, JPEG-LS, JPEG 2000 and HTJ2K pixel "
                      "data are refused by name (convert to explicit VR little endian first). GeoTIFF: the raster with "
                      "its georeference and no-data as NaN. stride (default 1) keeps every n-th value on every axis. At "
                      "most 268 million values a call: name variables or raise stride. Writes out/arrays.npz (float32, "
                      "float64 kept) and out/data.json (format, each variable's shape, dims, units, long_name, the CF "
                      "steps applied, min, max, mean and NaN share, global attributes, skipped with reasons). "
                      "Best for a NetCDF climate field, an HDF5 simulation output or a CT or MRI series on its way to a "
                      "chart, a volume or an animation. Not for a robot demonstration dataset: use dataset.read; not for "
                      "elevation to build a landscape: use procgen.terrain with dem.")),
    # Reinforcement learning on CPU in a robot environment package (worker/policy_rl.py over worker/rbenv.py; NumPy, MuJoCo C).
    cpu_row("rl.train", model_output=NO_MODEL, image_label=("envrollout", "v1"), state=READS, seats=SEATS_LIGHT, wall=3600, default_wall=900,
            max_files=room(1), command=_ops_tools("rl_train_command"),
            declared=("out/policy.json", "out/weights.npz", "out/training.json"),
            params={"package": Param("input", required=True), "algorithm": Param("enum", choices=("ppo", "sac")),
                    "steps": Param("int", minimum=256, maximum=2_000_000), "seed": Param("int", minimum=0, maximum=2**31 - 1),
                    "hidden": Param("numbers", minimum=2, maximum=512, max_items=4),
                    "rollout_steps": Param("int", minimum=64, maximum=65_536), "epochs": Param("int", minimum=1, maximum=50),
                    "lr": Param("float", minimum=1e-6, maximum=0.1), "gamma": Param("float", minimum=0.5, maximum=0.9999),
                    "eval_episodes": Param("int", minimum=1, maximum=100), "warmup": Param("int", minimum=0, maximum=100_000),
                    "batch": Param("int", minimum=8, maximum=4096), "clip": Param("float", minimum=0.01, maximum=1.0)},
            est=estimate(120.0, "call", "design estimate, not a live call: a small NumPy network and MuJoCo C step a "
                         "tabletop scene a few thousand control steps a second on one core; 20,000 PPO steps are taken"),
            guidance=("Trains a policy by reinforcement learning in one robot environment package (render.robot_env.v1 "
                      ".zip), or in another simulator through its step adapter (a render.sim_env.v1 .json naming "
                      "simulator crowd.run, vehicle.run (drone rotors with ground effect, Fossen boat, Pacejka car, wheeled "
                      "robot), orbit.run (low-thrust spacecraft) or a reduced model: reduced.thermal, reduced.pour, "
                      "reduced.scoop, reduced.cloth, reduced.soft, reduced.field, reduced.particles), on CPU, one world at a time. algorithm ppo (the default) collects rollout_steps (1024) a "
                      "round, estimates advantages with GAE and takes clipped steps (clip 0.2, epochs 6, batch 64); sac "
                      "keeps a replay buffer, two Q networks with following targets and a tuned temperature, and steps "
                      "after warmup (500) random steps. steps (20,000) control steps in all; hidden ([32, 32]) the tanh "
                      "layers; lr, gamma (0.97), seed. The reward is the package's own. Writes out/policy.json and "
                      "out/weights.npz in the shared policy contract (kind mlp, obs_norm, act_scale; act_offset is the "
                      "middle of the action range), which env.rollout runs and policy.check exports to ONNX, and "
                      "out/training.json: the mean return of the deterministic policy on eval_episodes (5) fixed resets "
                      "before training and after each round, start_return, final_return, output_hash.")),
    # Pictures for datasets and a picture-and-action-chunk policy (worker/robot_pictures.py; MuJoCo renderer, NumPy).
    cpu_row("policy.export", model_output=NO_MODEL, image_label=("policyexport", "v1"), state=DERIVED, seats=SEATS_LIGHT,
            wall=600, default_wall=120, max_files=room(1), command=_ops_tools("policy_export_command"),
            declared=("out/policy.onnx", "out/export.json", "out/metrics.json", "out/report.json"), params=_POLICY_EXPORT,
            est=estimate(3.0, "call", "design estimate, not a live call: the graph is a few kilobytes written in "
                         "Python, ONNX Runtime answers a thousand observations of a small network in milliseconds, and "
                         "a thousand single answers are timed"),
            guidance=("Exports a trained policy for a robot and checks the export before it leaves simulation (CPU, "
                      "ONNX Runtime). policy is rl.train's or policy.train's out/policy.json (mlp or linear) and "
                      "weights its out/weights.npz. Writes out/policy.onnx (opset 13: input obs [batch, n] float32 in "
                      "the policy's observation order, output action [batch, act_dim]; normalisation, the tanh layers "
                      "and act_scale are inside the graph, so the robot's code feeds raw observations), then loads it in "
                      "ONNX Runtime and compares it with the policy itself on samples (1,024) observations drawn "
                      "around the policy's normalisation (seed) or on observations, an .npz obs [N, n] recorded by "
                      "env.rollout. Blockers: the largest difference within tolerance (1e-4) times the largest action "
                      "scale, every action finite and inside its scale, the same input twice giving the same answer; a "
                      "warning: one observation's 99th-percentile answer time (timing_calls, 1,000) inside one control "
                      "period at control_hz (50). Writes out/export.json (names, shapes, the file's hash, the "
                      "differences and times), out/metrics.json (studio.report.v1) and out/report.json. Before a "
                      "robot: env.rollout with randomize for the policy's survival over the parameter ranges, then "
                      "this export.")),
    cpu_row("dataset.render", model_output=NO_MODEL, image_label=("envrollout", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT,
            wall=1800, default_wall=300, max_files=room(3), command=_ops_tools("dataset_render_command"),
            **_files(("out/record.npz", "out/images.npz", "out/masks.npz", "out/sheet.png", "out/report.json"),
                     {"out/record.npz": lambda p: "record" in p and "env" not in p,   # env draws a record as points
                      "out/images.npz": lambda p: "record" not in p or "env" in p,
                      "out/masks.npz": lambda p: "points" in p or "env" in p}),
            params={"record": Param("input"), "model": Param("input"), "env": Param("input"), "camera_name": Param("id"),
                    "points": Param("input"), "camera": Param("input"), "field": Param("input"),
                    "width": Param("int", minimum=8, maximum=512), "height": Param("int", minimum=8, maximum=512),
                    "stride": Param("int", minimum=1, maximum=10_000), "episodes": Param("int", minimum=1, maximum=10_000)},
            est=estimate(20.0, "call", "design estimate, not a live call: MuJoCo's offscreen renderer draws a small "
                         "frame in a few milliseconds on a CPU; NumPy discs draw a few hundred points a frame"),
            guidance=("Draws the pictures of a recorded dataset, from any simulator. params.record (a record .npz with "
                      "states, as env.rollout record: states, demo.generate or dataset.read write it) with params.model "
                      "(the package .zip or MJCF .xml): MuJoCo's renderer draws each state from camera_name (default the "
                      "free camera) and out/record.npz is the record with images [episode, step, h, w, 3] beside it "
                      "(images[e, t] shows the state after action t; padding stays black). params.points (points.npz: "
                      "points [frame, point, 3], groups, radius; any particle, cloth, molecule, orbit or soft-body run) "
                      "with params.camera (the labels.points camera): shaded discs nearest in front, out/images.npz and "
                      "out/masks.npz (instance group or -1, depth), pixel for pixel with labels.points from the same "
                      "camera. params.record with params.env (the render.sim_env.v1 .json of a vehicle, orbit, crowd, "
                      "pour, scoop, cloth, soft-body or thermal adapter) and params.camera: the adapter puts each "
                      "recorded state back and its bodies are drawn as points. params.field (field.npz: field [frame, rows, cols], heat, waves, concentration): one "
                      "viridis scale fixed over the run. width (128), height (96), stride (1), episodes. Also "
                      "out/sheet.png (up to 16 pictures) and out/report.json with output_hash.")),
    cpu_row("policy.chunks", model_output=NO_MODEL, image_label=("envrollout", "v1"), state=READS, seats=SEATS_LIGHT, wall=3600,
            default_wall=900, max_files=room(1), command=_ops_tools("policy_chunks_command"),
            declared=("out/policy.json", "out/weights.npz", "out/training.json"),
            params={"record": Param("input", required=True), "chunk": Param("int", minimum=1, maximum=128),
                    "epochs": Param("int", minimum=1, maximum=2000), "lr": Param("float", minimum=1e-6, maximum=0.1),
                    "hidden": Param("numbers", minimum=2, maximum=512, max_items=4),
                    "channels": Param("numbers", minimum=1, maximum=64, max_items=2),
                    "image_size": Param("int", minimum=16, maximum=96), "batch": Param("int", minimum=4, maximum=1024),
                    "seed": Param("int", minimum=0, maximum=2**31 - 1), "holdout": Param("float", minimum=0, maximum=0.9)},
            est=estimate(120.0, "call", "design estimate, not a live call: two small convolutions on 32 × 32 pictures "
                         "in NumPy train a few thousand pictures for 60 epochs in about two minutes on one core"),
            guidance=("Trains a picture-and-action-chunk policy by behaviour cloning, on CPU. params.record holds "
                      "images (from dataset.render), observations and actions (env.rollout record: states, "
                      "demo.generate or dataset.read). A two-layer convolution encoder (kernel 5 then 3, stride 2, "
                      "channels [8, 16], relu) reads images[t] (one camera, or up to 8 as [episode, step, camera, h, w, c], "
                      "their channels stacked) shrunk to image_size (32), joins observations[t + 1] and a "
                      "tanh network (hidden [64]) answers the next chunk (8, up to 128) actions, actions past the episode's end "
                      "masked. epochs (60), lr (0.003), batch (32), seed; holdout (0.2) of the episodes is kept out and "
                      "scored. Writes out/policy.json (the policy contract with kind conv_chunk, its image input, conv "
                      "layers, obs_norm, act_scale, act_offset, temporal_ensemble 0.01 for a runner that averages the "
                      "chunks covering a step), out/weights.npz and out/training.json (loss curve, start_loss, "
                      "final_loss, heldout_loss, output_hash).")),
    # Labels from positions, a state filter and an FMU export (worker/robot_tools.py; NumPy, MuJoCo for model labels).
    cpu_row("labels.points", model_output=NO_MODEL, image_label=("envrollout", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=room(3), command=_ops_tools("labels_points_command"),
            **_files(("out/labels.json", "out/tracks.txt", "out/heightmap.npz", "out/report.json"),
                     {"out/heightmap.npz": lambda p: p.get("grid")}),
            params={"points": Param("input"), "model": Param("input"), "states": Param("input"),
                    "camera": Param("input", required=True), "grid": Param("numbers", minimum=-100_000, maximum=100_000, max_items=5),
                    "particle_volume": Param("float", minimum=0, maximum=1e6), "sites": Param("argv")},
            est=estimate(5.0, "call", "design estimate, not a live call: projecting a few hundred points over a few "
                         "thousand frames is NumPy arithmetic"),
            guidance=("Writes labels from positions, for any simulator. points is a points.npz (points [frame, point, "
                      "3] in metres, optional groups [point] and names [point]: particles, cloth vertices, soft-body "
                      "nodes, crowd agents); or model (a MuJoCo .xml) with states (qpos [frame, nq], or env.rollout's "
                      "states), whose sites (all, or those named in sites) are the points and whose bodies are the "
                      "groups. camera is a .json {pos, look_at, up, fov_deg, width, height}. out/labels.json gives, a "
                      "frame at a time, each point's pixel position, depth and visible (keypoints) and each group's "
                      "oriented 3D box (eight corners in corner_order; from the body's geoms on a model, the points' "
                      "spread otherwise) with the 2D box around its projection; out/tracks.txt is MOT format with the "
                      "group's id in every frame; grid [x0, y0, x1, y1, cell] adds out/heightmap.npz (rays down on a "
                      "model, the highest point a cell otherwise); particle_volume adds each group's volume.")),
    cpu_row("filter.state", model_output=NO_MODEL, image_label=("robotdata", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=room(1), command=_ops_tools("filter_state_command"),
            declared=("out/filtered.csv", "out/report.json"),
            params={"series": Param("input", required=True),
                    "model": Param("enum", choices=("constant_velocity", "planar_odometry")), "columns": Param("argv"),
                    "speed": Param("id"), "yaw_rate": Param("id"), "x": Param("id"), "y": Param("id"),
                    "q": Param("float", minimum=0, maximum=1e6), "r": Param("float", minimum=1e-12, maximum=1e6),
                    "r_position": Param("float", minimum=1e-12, maximum=1e6)},
            est=estimate(1.0, "call", "design estimate, not a live call: a Kalman step is a few small matrix products"),
            guidance=("Filters a table of measurements (a log.read series CSV: t, then columns). model "
                      "constant_velocity runs a Kalman filter and a Rauch-Tung-Striebel smoother on each column in "
                      "columns (writes the value, its rate and both smoothed; q is the acceleration noise, r the "
                      "measurement variance). model planar_odometry runs an extended Kalman filter on x, y, heading "
                      "and speed driven by the speed and yaw_rate columns (wheel odometry and a gyro) and corrected by "
                      "the x and y columns where a row has them (r_position, their variance). Writes out/filtered.csv and "
                      "out/report.json: innovation RMS and mean normalised innovation squared against its expected "
                      "value, the check that the noise settings fit the data.")),
    cpu_row("export.fmu", model_output=NO_MODEL, image_label=("robotdata", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600,
            default_wall=120, max_files=room(1), command=_ops_tools("export_fmu_command"),
            declared=("out/model.fmu", "out/reference.csv", "out/report.json"),
            params={"model": Param("input", required=True), "name": Param("id"), "steps": Param("int", minimum=1, maximum=1_000_000)},
            est=estimate(1.0, "call", "design estimate, not a live call: a text file and a short NumPy simulation"),
            guidance=("Writes a linear state-space model as an FMI 2.0 co-simulation FMU with C sources. model is a "
                      ".json {A, B, C, D, dt, continuous, inputs, outputs, x0}: discrete x[k+1] = A x + B u, y = C x + "
                      "D u at dt, or continuous (discretised here by zero-order hold). out/model.fmu holds "
                      "modelDescription.xml and sources/model.c, which declares its own FMI types and compiles alone "
                      "(FMPy compiles and validates a source FMU); communication steps are whole multiples of dt. "
                      "out/reference.csv is the same model's response to a unit step on every input for steps (100) "
                      "steps, to check the FMU against; out/report.json gives the GUID and sha256.")),
    # Demonstrations by a scripted expert in a robot environment package (worker/demo_generate.py over worker/rbenv.py).
    cpu_row("demo.generate", model_output=NO_MODEL, image_label=("envrollout", "v1"), state=READS, seats=SEATS_LIGHT, wall=3600,
            default_wall=600, max_files=room(2), command=_ops_tools("demo_generate_command"),
            declared=("out/rollouts.npz", "out/metrics.json", "out/report.json"),
            params={"package": Param("input", required=True), "expert": Param("enum", choices=("plan", "waypoints")),
                    "waypoints": Param("input"),
                    "episodes": Param("numbers", minimum=0, maximum=1_000_000, max_items=256),
                    "count": Param("int", minimum=1, maximum=256), "seed": Param("int", minimum=0, maximum=2**31 - 1),
                    "keep": Param("enum", choices=("success", "all")),
                    "samples": Param("int", minimum=4, maximum=512), "plan_steps": Param("int", minimum=1, maximum=200),
                    "iterations": Param("int", minimum=1, maximum=20),
                    "spread": Param("float", minimum=0.01, maximum=2.0)},
            est=estimate(60.0, "call", "design estimate, not a live call: the planner steps samples x iterations x "
                         "plan_steps trial control steps for every control step; 10 episodes of the reach scene at the "
                         "defaults are a few million MuJoCo steps on one core"),
            guidance=("Makes demonstrations in one robot environment package (render.robot_env.v1 .zip), or in another "
                      "simulator through its step adapter (a render.sim_env.v1 .json: crowd.run, vehicle.run, orbit.run, "
                      "reduced.thermal, reduced.pour, reduced.scoop, reduced.cloth, reduced.soft, reduced.field or reduced.particles), with a "
                      "scripted "
                      "expert, no policy file of yours. expert plan (the default) is a sampling planner: at each "
                      "control step it tries samples (32) action sequences of plan_steps (8) on copies of the "
                      "simulation, scores them by the package's reward terms (each step worth 0.7 of the one before) plus a bonus at the success predicate, "
                      "refits to the best fifth for iterations (4) rounds with spread (0.3 of the action range) as the "
                      "first width, and takes the first action of the refitted mean; it needs reward terms in "
                      "hidden/success.json. expert waypoints replays waypoints.json ({steps, actions, noise}): actions "
                      "at control steps, linear between rows and held after the last, with seeded Gaussian noise per "
                      "episode. Episodes are count (10) resets from seed or rows of the frozen list (episodes). keep "
                      "success (the default) keeps only episodes that reached the success predicate. Writes "
                      "out/rollouts.npz in env.rollout's record form (states, actions, rewards, observations; replay "
                      "the actions with env.rollout, write robomimic, LeRobot, Minari or RLDS with the demonstration "
                      "writers, clone with policy.train), out/metrics.json (the expert's success rate over every "
                      "episode tried with its Wilson 95% interval, kept) and out/report.json with output_hash.")),
    cpu_row("physics.measure", model_output=NO_MODEL, state=READS, wall=900, default_wall=120, max_files=room(4),
            command=_ops_tools("physics_measure_command"), declared=("out/measures.json", "out/report.json", "out/"),
            params={"model": Param("input", required=True), "trace": Param("input", required=True),
                    "measures": Param("argv"), "body": Param("id"), "fallen_below": Param("float", minimum=-1000, maximum=1000),
                    "export_row": Param("int", minimum=0, maximum=65_535), **_PHYSICS_CHECK},
            est=estimate(5.0, "call", "design estimate: MuJoCo C's kinematics, or its forward pass for energy, "
                         "penetration and contacts, at each sampled state"),
            guidance=("Measures a physics.batch or physics.run result again (its out/rows.npz as trace, with the same "
                      "model) without stepping it: other measures, or another body. Each sampled state is replayed in "
                      "MuJoCo C. measures: upright (start, final and lowest centre-of-mass height, final tilt, fallen, "
                      "upright), displacement (end minus start, horizontal distance, path length), energy (potential "
                      "plus kinetic, drift and largest deviation as a share of the start), penetration (deepest "
                      "contact and its time), contacts (one event a contact pair begins: time, the two bodies and "
                      "geoms, normal force, impulse over one step, point; at most 64 a row; for sound, sample with "
                      "stride 1), strain (a flex model's cloth or rope: each edge's length over its rest length, "
                      "largest and 95th percentile), limits and speed (physics.run's). report.json's stability judges "
                      "every row against the measures asked, and frames, frame_row, cameras, frame_size and "
                      "frame_renderer render "
                      "verification frames into out/frames/, all as physics.run does, as does export_row with its "
                      "caches. Writes out/measures.json and out/report.json.")),
    # -- cloth, hair and crowds as caches previs and matte load; fitting a model to a motion (worker/hair.py,
    # worker/crowd.py, worker/physics_fit.py; the caches' forms are worker/sim_cache.py's) ---------------------------
    cpu_row("hair.batch", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=300, max_files=room(1), machines=GPU_MACHINES, vram_gib=2.0,
            command=_ops_tools("hair_batch_command"), declared=_SIM_OUTPUTS, params=_HAIR_BATCH,
            est=estimate(5.0, "call", "design estimate: one Warp thread a strand, 2,000 strands of 13 particles x 6 "
                         "iterations a step is well under a millisecond a step on a G4 or L4; the CPU fallback ran 3 "
                         "rows of 200 strands x 240 steps in about a second on a Mac; first use compiles the kernel"),
            guidance=("Steps many copies (rows) of a head of hair at once on a GPU with Warp (Apache-2.0), as strands "
                      "under XPBD: stretch, bending (bend_compliance, default 1e-6; higher is softer), roots pinned to "
                      "the head, the head and the floor pushed out. The head is a sphere of radius (0.1 m) at center "
                      "(0 0 1.6, z up), the roots spread over its top cap_deg (75) degrees; strands (2,000, at most "
                      "20,000), segments (12, at most 32) and length (0.25 m) shape it. gravity, wind (three numbers), "
                      "gust (wind's sway, 0 to 1 of it), damping (0.02) and head_sway (amplitude m and frequency Hz "
                      "along x) move it; dt (1/240 s), iterations (6) and steps (up to 20,000) run it; stride samples "
                      "(default steps/20). Rows differ by seed (roots and gust phase); count up to 256, at most "
                      "4,000,000 particles a call. Measures a row: stretch_max (a segment's largest stretch over its "
                      "rest length; under 0.1 is good, raise iterations if not), head_penetration_max_m, "
                      "root_drift_max_m, tip_sway_m, below_floor_share, diverged. export_row writes that row's "
                      "out/cache/hair.obj (the strands as polylines) and out/cache/hair.pc2 (every sample, Blender's "
                      "Mesh Cache PC2), which previs and matte load as a curve object. Writes out/rows.npz (positions "
                      "[row, sample, particle, xyz]), out/measures.json, out/report.json and, after a compile, "
                      "out/kernel_cache.tar to name as kernel_cache next time. Rows that do not fit in GPU memory fail "
                      "the call PHYSICS_OVERFLOW.")),
    cpu_row("crowd.run", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("crowd_run_command"), declared=_SIM_OUTPUTS, params=_CROWD_RUN,
            est=estimate(10.0, "call", "estimate from a Mac run, 8 Dec 2026: 600 agents x 300 steps in about 2 s in NumPy; a "
                         "step costs about the agent count (a uniform grid finds the neighbours)"),
            guidance=("Walks many simple agents to their goals around each other and around obstacles (a social-force "
                      "rule with a position correction, NumPy, no learned policy): the people in a street, a hall or a "
                      "stadium. crowd is a render.crowd.v1 .json: {\"schema\": \"render.crowd.v1\", \"area\": [x0, y0, "
                      "x1, y1], \"obstacles\": [{\"center\": [x, y], \"radius\": r}], \"groups\": [{\"id\", "
                      "\"count\", \"spawn\": [x0, y0, x1, y1], \"goal\": [x0, y0, x1, y1], \"speed\": [mean, sd] "
                      "m/s, \"radius\" m, \"variants\": [the looks the group wears]}]}, metres, z up, at most 20,000 "
                      "agents. A group may add \"waypoints\" (up to 32 boxes visited in order before its goal) and the crowd "
                      "\"gates\" ([{\"center\", \"radius\", \"closed\": [[t0, t1], ...] s}]: circles that block only "
                      "while closed, a door or a crossing signal). dt (0.1 s) and steps (up to 20,000) run it, stride samples (default steps/100). Rows "
                      "differ by seed (spawn and goal points, speeds and looks); count up to 64, at most 50,000,000 "
                      "agent steps a call. Variants are dealt so neighbours within variant_reach metres at the start "
                      "wear different ones when the group has enough. Measures a row: collisions (pairs overlapping by "
                      "more than 10 % of their radii, counted each sample), clearance_min_m, "
                      "obstacle_penetration_max_m, reached_share, stuck_share, speed_mean, variant_repeats. out/start.json holds row "
                      "0's drawn agents, the crowd, dt and reach, so a page walks the same crowd with the same step "
                      "(the interactive simulation demo skill's crowd_step.mjs, equal within float rounding). "
                      "export_row writes that row's out/cache/tracks.json (render.tracks.v1: each agent's position "
                      "and yaw a sample, group, variant and radius) for previs and matte to place a figure along each "
                      "track. Writes out/rows.npz, out/measures.json and out/report.json. Repeats to the bit.")),
    cpu_row("vehicle.run", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("vehicle_run_command"), declared=_SIM_OUTPUTS, params=_VEHICLE_RUN,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: a car lap of 6,000 steps in 0.4 s with pure "
                         "pursuit and 5 s with the MPC, a boat or a drone of 3,000 steps in about 0.3 s, in NumPy"),
            guidance=("Drives one vehicle by its own closed-loop controller and measures it, NumPy on CPU: a car on a road "
                      "with traffic and signals, a wheeled or tracked robot, a boat in waves and current, or a quadrotor in "
                      "wind. vehicle is a render.vehicle.v1 .json: {\"schema\": \"render.vehicle.v1\", \"system\": "
                      "\"road\" | \"wheeled\" | \"boat\" | \"drone\", \"body\": {...}, \"controller\": {\"kind\", gains}, "
                      "\"path\": [[x, y(, z)]], \"loop\", \"speed\", \"goal_radius\", \"road\": {\"lanes\": [{\"id\", "
                      "\"points\", \"width\"}], \"signals\": [{\"lane\", \"s\", \"green\", \"red\", \"offset\"}]}, "
                      "\"ego_lane\", \"traffic\": [{\"lane\", \"s\", \"v\", \"length\"}], \"environment\": "
                      "{\"current\", \"waves\": {\"height\", \"period\", \"direction\"}, \"wind\", \"gust_sd\", \"terrain\"}, "
                      "\"objective\": {\"measure\", \"goal\": \"min\" | \"max\"}}, metres, seconds, z up. Models: road is "
                      "a dynamic bicycle with Pacejka magic-formula tyres (B, C, E, mu), steering limits, drag and rolling "
                      "resistance, with traffic by the intelligent driver model that stops at red signals; controllers "
                      "pure_pursuit or mpc (linear time-varying MPC on the path errors), each keeping the gap to the car "
                      "or red light ahead. wheeled is differential drive with wheel speed and acceleration limits and a "
                      "track slip; with environment terrain {kc, kphi, n, c, phi_deg, K, lateral_mu} (default dry sand) it is a "
                      "tracked vehicle on deformable soil (body mass, iz, contact_length, contact_width): Bekker "
                      "sinkage and compaction resistance, Janosi-Hanamoto traction at each track's slip, the hull's "
                      "speed and yaw rate from the implicit force and skid-moment balance, measured as sinkage_m, "
                      "compaction_resistance_n, traction_limit_n, drawbar_margin, slip_mean, slip_max and immobilised. "
                      "boat is Fossen's surge-sway-yaw model with added mass, linear and quadratic drag and a "
                      "uniform current, plus heave and pitch from the displaced volume of a box hull under a regular wave; "
                      "controllers los (integral line-of-sight, which crabs into a current) or station (needs body "
                      "sway_max). drone is a rigid X quadrotor with rotor lag, thrust limits, drag and Ornstein-Uhlenbeck "
                      "gusts under a cascade position and SO(3) attitude controller, following the path at speed or "
                      "trajectory (plan.motion's out/trajectory.json). Rows (count, up to 64) differ by seed and, with "
                      "vary (a .json [{\"name\": \"body.mass\", \"lo\", \"hi\"}], dotted names under body., controller. or "
                      "environment.), by a Latin hypercube of those values: a design scored under its controller, and "
                      "report.json names the best row by objective and ranks each name by rank correlation. Measures a "
                      "row: tracking_rms_m, tracking_max_m, reached, time_to_goal_s, speed_mean, energy, "
                      "saturation_share; road adds lat_accel_max, slip_angle_max_deg, off_lane_share, collisions, "
                      "min_gap_m, red_light_violations, lap_time_s; boat adds heave_rms_m, pitch_max_deg, draft_m against "
                      "draft_expected_m, station_radius_m; drone adds tilt_max_deg, thrust_margin_min, hover_share. "
                      "export_row writes out/cache/tracks.json (render.tracks.v1: the vehicle and each car) for previs. "
                      "Writes out/rows.npz (state [row, sample, x y z roll pitch yaw speed], reference, traffic, values), "
                      "out/measures.json and out/report.json. Repeats to the bit.")),
    cpu_row("plan.motion", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(5),
            command=_ops_tools("plan_motion_command"),
            declared=("out/metrics.json", "out/"),
            params=_PLAN_MOTION,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: each test problem (a two-link arm around a "
                         "sphere, a free body through a slot, a 200 by 200 grid, a ten-waypoint flight) in under 2 s"),
            guidance=("Plans a motion and checks it, NumPy on CPU. problem is a render.plan.v1 .json with a method: grid "
                      "(an area, a resolution, box and circle obstacles and robots [{\"id\", \"start\", \"goal\", "
                      "\"radius\", \"speed\"}]: A* on the grid inflated by the radius, through a flow [vx, vy] as time at "
                      "speed when given (current- or wind-aware), and prioritised space-time A* for several robots: "
                      "multi-robot paths with no shared cell or swap); rrt_connect (a kinematic chain, whose joints may carry a "
                      "URDF-style mimic {joint, ratio, offset} for coupled finger joints or a tendon, sphere and box "
                      "obstacles, start and goal joint vectors or a goal_site solved by IK, step, resolution, max_iters, "
                      "shortcut, an optional retime {vel_max, acc_max}: arms, two arms on one base, or a free joint for an "
                      "SE(3) body); ik (a chain and targets [{\"site\", \"pos\", \"axis\"}] or frames of them solved in turn "
                      "by damped least squares with a warm start and a scale: one pose, two hands, marker-to-skeleton IK "
                      "and retargeting a captured motion; workspace_samples reports the reach box and the singular "
                      "share); min_snap (waypoints, times or speed, mass, thrust_max_total, tilt_max_deg: the "
                      "seventh-order minimum-snap pieces, checked for thrust and tilt); retime (a joint path, vel_max and "
                      "acc_max: a shared trapezoid a segment, so joints in one vector stay synchronised); gait (a biped or quadruped "
                      "from a velocity command or a path: footsteps, footholds on a terrain heightmap within slope_max "
                      "and step_height_max, Kajita's ZMP preview control of the centre of mass, swing-foot curves, and "
                      "with a chain and feet_sites the joint targets by IK as out/policy.json, kind pd_targets, for "
                      "physics.run to track); pattern (a central pattern generator: channels [{\"name\", \"amplitude\", \"offset\", "
                      "\"phase_deg\", \"min\", \"max\"}] as coupled phase oscillators at frequency_hz that lock to their "
                      "offsets from a random start, shape sine, square or stance_swing with duty; joint targets, muscle "
                      "excitations or chamber pressures as out/policy.json; lock_time_s, phase_lock_error_final_deg); "
                      "excavate (a terrain heightmap, a target level or heightmap and a bucket {width, capacity_m3, "
                      "depth_max, base, reach_min, reach_max}: greedy passes along the strip with the most material, "
                      "each at the depth that fills the bucket, never below the target, then the walls slump to "
                      "repose_deg; bucket-tip path in out/trajectory.json, final ground in out/terrain.npz, remaining "
                      "volume and overcut checked); frenet (a road vehicle's lattice in its lane's frame: road.lanes as vehicle.run "
                      "reads them, ego_lane, start {s, d, speed}, target_speed, traffic cars and obstacles; every lane centre "
                      "by horizon by end speed as quintic and quartic curves, the cheapest one clear of every car and within "
                      "limits is path and speed for vehicle.run, lane_change and clearance_min_m checked). rrt_connect and ik take constraints [{\"kind\": coincide | hold | on_circle "
                      "| on_line}]: both hands on one object, a closed linkage loop, a handle about its hinge or a "
                      "drawer, each pose projected onto them. A chain is "
                      "{\"base\", \"joints\": [{\"name\", \"parent\", \"type\": revolute | prismatic | free | fixed, \"axis\", "
                      "\"origin\", \"rpy\", \"range\", \"spheres\": [[x, y, z, r]]}], \"sites\": {name: {\"joint\", \"pos\"}}, "
                      "\"self_collision\"}, spheres in the child link's frame. Writes out/plan.json, out/trajectory.json "
                      "(render.trajectory.v1) when the result is timed, and out/metrics.json: pass, and the checks "
                      "(collision-free at the stated resolution with clearance_min_m, residual_max_m, "
                      "min_singular_value, velocity and acceleration ratios, thrust_margin, tilt_max_deg, conflicts, "
                      "constraint_error_max, zmp_error_max_m, zmp_margin_min_m, ik_residual_max_m). "
                      "An endpoint in collision fails PLAN_ENDPOINT_IN_COLLISION and an unreachable goal_site "
                      "PLAN_GOAL_UNREACHABLE. Repeats to the bit by seed.")),
    cpu_row("nav.map", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(5),
            command=_ops_tools("nav_map_command"),
            declared=("out/metrics.json", "out/"),
            params=_NAV_MAP,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: 119 scans of 180 beams cast in 0.05 s, mapped "
                         "with scan matching in 3 s, localised with 3,000 particles in 0.7 s"),
            guidance=("Maps and localises a robot in a 2D floor plan, NumPy on CPU. nav is a render.nav.v1 .json with a "
                      "method: scan (a world {\"area\": [x0, y0, x1, y1], \"obstacles\": [{\"box\": [x0, y0, x1, y1]} | "
                      "{\"center\", \"radius\"}]} and poses [[x, y, yaw]] or trace, vehicle.run's out/rows.npz: exact "
                      "beams with seeded range_sd and odometry with seeded odom_sd, written to out/scans.npz); "
                      "occupancy (scans: a log-odds occupancy grid at resolution, each scan first matched to the map "
                      "so far by a correlative search in window, which corrects the odometry; with the world it "
                      "scores iou and precision and the corrected poses' pose_error_rms_m); localise (scans and the "
                      "world as the known map: Monte Carlo localisation with particles, a likelihood field, low-variance "
                      "resampling, from start and start_sd or global; pose_error_final_m, converged). Writes "
                      "out/scans.npz, out/map.npz or out/poses.json, and out/metrics.json with pass. Repeats to the "
                      "bit by seed. lanes (params.grid, a .npz of intensity, origin and cell: a top-down intensity grid "
                      "from a point cloud or an orthophoto, with mask boxes over moving traffic): painted marks, "
                      "dashes chained into lines, a cubic along each, and a centreline between neighbours a lane width "
                      "apart, in out/lanes.json; with truth_centers it scores center_error_mean_m.")),
    cpu_row("crowd.flow", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=120, max_files=room(3),
            command=_ops_tools("crowd_flow_command"), declared=("out/metrics.json", "out/"),
            params=_CROWD_FLOW,
            est=estimate(2.0, "call", "estimate from a Mac run, 14 Dec 2026: a 6 m wall with a door in 1 ms; 60 agents over "
                         "601 samples measured in 3 ms"),
            guidance=("Walls and doors for crowd.run, and the density and flow a crowd produced, NumPy on CPU. flow is a "
                      "render.crowd_flow.v1 .json with a method: walls (walls and doors as segments [x0, y0, x1, y1]: "
                      "overlapping circle posts along each wall, the doors left clear, as out/obstacles.json to paste "
                      "into crowd.json's obstacles) or measure (rows, crowd.run's out/rows.npz, and the area, cell, walls, "
                      "doors and zones: peak density per square metre and the time share above each Fruin level of "
                      "service, crossings of each door line and the specific flow in persons per metre per second, "
                      "speed and density pairs a zone for a fundamental diagram, and wall_clearance_min_m: a centre "
                      "closer than half a radius to a wall went through it). Writes out/flow.json and "
                      "out/metrics.json with pass (peak density under density_max, no agent through a wall).")),
    cpu_row("orbit.run", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("orbit_run_command"), declared=_SIM_OUTPUTS, params=_ORBIT_RUN,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: one satellite orbit of 2,000 leapfrog steps in "
                         "well under a second in NumPy; a step costs about the square of the body count"),
            guidance=("Steps a many-body gravity system: planets and moons, a spacecraft and its burns, a binary, a star "
                      "cluster or a toy solar system (direct pairwise forces, kick-drift-kick leapfrog, NumPy, on CPU). "
                      "orbit is a render.orbit.v1 .json: {\"schema\": \"render.orbit.v1\", \"G\" (6.674e-11, SI; 1 for "
                      "dimensionless units), \"softening\" (a Plummer length, 0), \"bodies\": [{\"id\", \"mass\" kg (0: "
                      "a test particle), \"pos\", \"vel\", \"radius\"}], \"burns\": [{\"body\", \"t\" s, \"dv\" m/s}]}, "
                      "at most 2,000 bodies and 1,000 burns; a burn is impulsive, added at the first step at or after "
                      "its time. dt and steps (up to 1,000,000) run it, stride samples (default steps/200). Rows (count "
                      "up to 64) differ by seed only with jitter above 0: each velocity scaled by 1 + jitter x N(0, 1), "
                      "row 0 the file's own; at most 4e9 pair steps a call. Measures a row: energy_drift_rel and "
                      "momentum_drift_rel (the integrator's check: halve dt when they grow), min_separation_m and "
                      "closest_pair, collisions (pairs closer than their radii; bodies are not merged), escaped "
                      "(unbound at the end), periods_s (each body about the heaviest, from its osculating elements) "
                      "and diverged. export_row writes out/cache/tracks.json (render.tracks.v1, positions scaled by "
                      "export_scale) for previs and matte to place each body along its track. Writes out/rows.npz "
                      "(positions and velocities [row, sample, body, xyz]), out/measures.json and out/report.json. "
                      "Repeats to the bit.")),
    cpu_row("heat.grid", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("heat_grid_command"),
            declared=("out/rows.npz", "out/measures.json", "out/report.json", "out/frames/"), params=_HEAT_GRID,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: a 20 x 20 aluminium plate for a minute in two "
                         "rows with frames in about a second; a run costs about cells x stable steps"),
            guidance=("Conducts heat on a regular grid of cells: a board and its chip, a heat sink, a wall, a battery "
                      "pack, a pan (explicit finite volumes in NumPy, on CPU). heat is a render.heat.v1 .json: "
                      "{\"cells\": [nx, ny, nz], \"cell_m\", \"T0\", \"materials\": [{\"id\", \"k\", \"rho\", "
                      "\"cp\"}] (the first fills the rest), \"regions\": [{\"material\", \"box\"}], \"sources\": "
                      "[{\"box\", \"power_W\"}], \"fixed\": [{\"box\", \"T\"}], \"boundary\": {\"default\" or a "
                      "side xmin..zmax: {\"type\": insulated, fixed (T) or convection (h, T_inf)}}, \"probes\": "
                      "[{\"id\", \"cell\"}]}; a box is [i0, j0, k0, i1, j1, k1], end exclusive; at most 2,000,000 "
                      "cells. duration runs it at a stable step (dt caps it), samples (50) records it. vary "
                      "(power, k, h or T0) with target (the source index, the material id, the side or default) and values gives one row each, up to "
                      "32: a sweep or the rows a fit compares. Measures a row: T_max, T_min, T_mean, hot_cell, "
                      "energy_balance_rel, steady_at_s, probe_final, diverged. frames writes out/frames/frame_NNN.png "
                      "(the slice plane of export_row on one colour scale with its bar and clock) for an explainer or "
                      "a page. Writes out/rows.npz (probe curves and the field), out/measures.json, out/report.json.")),
    cpu_row("line.flow", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=120, max_files=room(1),
            command=_ops_tools("line_flow_command"),
            **_files(("out/rows.npz", "out/measures.json", "out/report.json", "out/events.json"),
                     {"out/events.json": lambda p: p.get("export_row") is not None}), params=_LINE_FLOW,
            est=estimate(5.0, "call", "estimate from a Mac run, 14 Dec 2026: a three-station line over a ten-hour shift in "
                         "well under a second; a run costs about the items made times the stations"),
            guidance=("Runs a serial production or warehouse line over a shift by discrete events: stations with "
                      "cycle times, parallel servers and breakdowns, finite buffers, belts that take time, items that "
                      "block and starve (Python heapq, on CPU). line is a render.line.v1 .json: {\"shift_s\", "
                      "\"warmup_s\", \"arrival\": {\"interval_s\"} or {\"saturated\": true}, \"stations\": "
                      "[{\"id\", \"cycle_s\", \"servers\", \"buffer\", \"transport_s\", \"mtbf_s\", \"mttr_s\"}]} "
                      "in flow order, at most 64; a time is seconds or [mean, sd] (a gamma draw). Rows (count up to "
                      "64) differ by seed. Measures a row: throughput_per_h, made, lead_time_mean_s, "
                      "lead_time_p95_s, wip_mean, bottleneck, and per station busy, down, blocked and starved shares "
                      "and queue_mean. export_row writes out/events.json (each item's start and end at each station) "
                      "for a Gantt chart, a page or a film. Physics of the cell (arms, cartons on the belt) stays in "
                      "physics.run; this op answers throughput over a shift.")),
    cpu_row("orbit.transfer", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(1),
            command=_ops_tools("orbit_transfer_command"),
            declared=("out/orbit.json", "out/transfer.json", "out/report.json"), params=_ORBIT_TRANSFER,
            est=estimate(2.0, "call", "estimate: one Lambert solve per flight time by bisection, milliseconds each"),
            guidance=("Plans a two-burn transfer between two bodies of an orbit.run file: a parking orbit to a target "
                      "orbit, a chase to a station, an Earth-Mars window (Lambert's problem by universal variables, "
                      "two-body Kepler motion about center, the most massive body unless named; NumPy on CPU). orbit "
                      "is the render.orbit.v1 .json, body the one that burns, target the one it meets, depart its "
                      "departure time (0), tof the flight time, or tof_values up to 64 flight times to scan (a cut of "
                      "a porkchop plot, the cheapest kept). rendezvous adds the arrival burn that matches the "
                      "target's velocity; retrograde takes the long way round. Writes out/orbit.json (the input with "
                      "the burns appended, for orbit.run to check the plan in the full system), out/transfer.json "
                      "(dv1, dv2, dv_total_mps, the transfer's a_m and e, miss_two_body_m, the scan) and "
                      "out/report.json. Positions 0 or 180 degrees apart fail by name: shift depart or tof.")),
    cpu_row("orbit.tle", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(1),
            command=_ops_tools("orbit_tle_command"),
            declared=("out/orbit.json", "out/states.json", "out/report.json"), params=_ORBIT_TLE,
            est=estimate(2.0, "call", "estimate: SGP4 is microseconds a satellite; a 2,000-satellite file in well under a second"),
            guidance=("Seeds orbit.run from real satellites: reads two-line element sets (a .txt of TLEs as CelesTrak "
                      "or Space-Track serve them, a name line before each pair optional) with SGP4 (python-sgp4, "
                      "on CPU) at the latest epoch in the file plus offset_s. Writes out/orbit.json (render.orbit.v1: "
                      "Earth at the origin, each satellite's position and velocity in metres in the TEME frame, mass "
                      "(500 kg) each) for orbit.run, orbit.transfer or a digital twin of a constellation, "
                      "out/states.json (each satellite's elements age in days and SGP4 error code; a rejected one is "
                      "named) and out/report.json. orbit.run then models Earth as a point mass: trust it for hours, "
                      "not weeks (no drag, J2 or Moon).")),
    cpu_row("mjcf.conveyor", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=300, default_wall=120, max_files=room(1),
            command=_ops_tools("mjcf_conveyor_command"),
            declared=("out/conveyor.xml", "out/conveyor.json", "out/report.json"), params=_MJCF_CONVEYOR,
            est=estimate(1.0, "call", "estimate: writes one MJCF file, milliseconds"),
            guidance=("Writes a powered roller conveyor as MuJoCo XML for a factory cell, pick-and-place or "
                      "warehouse scene: side rails and length / pitch rollers, each on a hinge held at speed / radius "
                      "by a velocity actuator, so cartons ride at speed (m/s, 0.3; negative runs backwards) from the "
                      "first step with no keyframe. length (m), width (0.5), roller_d (0.05), pitch, height of the "
                      "top (0.8), pos and yaw (degrees) place it; name (belt) prefixes every element so several belts "
                      "share a scene. Writes out/conveyor.xml to include in physics.compose or a model, "
                      "out/conveyor.json (rollers, surface speed, top height, start, end, direction) and "
                      "out/report.json.")),
    cpu_row("measure.clearance", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=120, max_files=room(1),
            command=_ops_tools("measure_clearance_command"),
            declared=("out/clearance.json", "out/metrics.json", "out/report.json"), params=_MEASURE_CLEARANCE,
            est=estimate(5.0, "call", "estimate: a geom-pair distance per pair per sample; a thousand samples of a few "
                         "pairs in about a second"),
            guidance=("Checks the distances a cell must keep over a recorded motion: an arm and a fence, a gripper and "
                      "a fixture, a robot and the operator's zone (MuJoCo mj_geomDistance on CPU). model is the .xml, "
                      "trace the physics.run rows.npz (row picks one row, 0), clearance a .json {\"pairs\": "
                      "[{\"a\", \"b\" body names, \"min_m\"}], \"zones\": [{\"name\", \"box\": [x0, y0, "
                      "z0, x1, y1, z1], \"bodies\": [...]}]}. Measures per pair the least signed distance between "
                      "their geoms, when, and the share of samples below min_m; per zone the share of samples a named "
                      "body is inside and the first time. clear, the blocker, is true when no pair goes below min_m "
                      "and no zone is entered. Writes out/clearance.json (the distance series), out/metrics.json, "
                      "out/report.json.")),
    cpu_row("fracture.crack", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("fracture_crack_command"),
            declared=("out/crack.npz", "out/crack.json", "out/report.json"), params=_FRACTURE_CRACK,
            est=estimate(30.0, "call", "estimate: a 2,500-point plate over 600 steps in about 3 s on one core; time grows "
                         "with points times steps, and each G_c value or fit step is one more solve"),
            guidance=("Cracks a plate where the physics says, not where a cut was drawn: a bond-based peridynamic "
                      "solid in plane stress (NumPy on CPU) whose bonds break past the critical stretch set by the "
                      "toughness G_c (J/m^2), so a crack starts, runs, branches, turns round a hole or stops by itself. "
                      "size [w, h] m, dx the point spacing, E (Pa), density, thickness; notches x0, y0, x1, y1 a "
                      "notch, flat, and holes x, y, r a hole, flat; load pull or shear (the top and bottom grip move at speed m/s) or "
                      "impact (points within radius of at start at speed along direction); duration s, frames. "
                      "G_c_values sweeps up to 32 toughness values (the strength parameter a robustness study "
                      "needs); target_crack_length_m or target_break_time_s with G_c_bounds fits the toughness "
                      "to an observed crack by bisection. Writes out/crack.npz (damage and positions a frame), "
                      "out/crack.json (per solve the crack length, first break, path, pieces, peak grip force and, "
                      "for a notched pull, the Griffith stress beside the measured one), out/frames/*.png and "
                      "out/report.json. Film-grade and study-grade 2D; a 3D shatter uses mesh.fracture.")),
    cpu_row("mesh.explode", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(1),
            command=_ops_tools("mesh_explode_command"),
            declared=("out/exploded.obj", "out/explode.json", "out/report.json"), params=_MESH_EXPLODE,
            est=estimate(2.0, "call", "estimate: one pass over the triangles, plus a cut and ear clipping per part"),
            guidance=("Makes the exploded view and the section cut an explainer film of a mechanism needs (NumPy "
                      "on CPU). model is an .obj whose o / g groups are the parts; each moves out from the "
                      "assembly's centre (or only along axis) by factor times its distance, eased over frames, "
                      "stagger 0..1 starting them one after another in order (out or in) or order_names. "
                      "section_point and section_normal cut every part with a plane and caps each cut. Writes "
                      "out/exploded.obj (the end pose), out/explode.json (each part's offset a frame for "
                      "blender.render's keyframes, volumes before and after, end-pose box overlaps), "
                      "out/section.obj and out/section.svg when a section is asked, and out/report.json. Mates "
                      "keep mating faces aligned through the move: mates (a .json list of {part, on, axis}) or "
                      "mating touching (every pair whose faces touch within mate_tol, default 1e-4 of the "
                      "assembly) moves each mated part relative to the part it sits on along one straight line, "
                      "the given axis or the free direction its touching faces allow, so a lid lifts straight off "
                      "and a gear slides along its shaft's axis at every frame; explode.json lists each mate's "
                      "line, kind (face or slide), its largest off-axis drift over all frames, the end separation "
                      "and whether it clears. Best for an exploded-view or assembly film of a product or "
                      "mechanism. Not for proving parts never pass through each other on the way: use "
                      "measure.clearance on the frames.")),
    cpu_row("thermal.register", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=120, max_files=room(1),
            command=_ops_tools("thermal_register_command"),
            declared=("out/registered.npz", "out/metrics.json", "out/report.json"), params=_THERMAL_REGISTER,
            est=estimate(5.0, "call", "estimate: a homography and a bilinear sample of every grid cell a frame; a "
                         "thousand frames of a 100x50 grid in a few seconds"),
            guidance=("Lays a thermal camera's whole clip on a heat.grid solve and measures the difference frame by "
                      "frame (NumPy on CPU), the check a real-to-sim heat model needs. thermal is the clip in "
                      "degrees C: an .npz {frames [T, H, W], t} or a multi-page .tif mapped from levels to span; "
                      "marks four pixel points (u, v flat) and grid_marks the same points in metres in the solve's plane; sim "
                      "heat.grid's rows.npz (row, layer) with cell_m; t_offset shifts the clip's clock. Writes "
                      "out/registered.npz (measured and simulated on the grid), out/metrics.json (RMS, bias and "
                      "largest difference a frame in kelvin, the whole clip's RMS, a gain and offset that show an "
                      "emissivity or calibration error, the marks' reprojection error), out/frames/*.png and "
                      "out/report.json.")),
    cpu_row("measure.dynamics", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=120, max_files=room(1),
            command=_ops_tools("measure_dynamics_command"),
            declared=("out/dynamics.npz", "out/metrics.json", "out/report.json"), params=_MEASURE_DYNAMICS,
            est=estimate(5.0, "call", "estimate: one MuJoCo inverse-dynamics pass per recorded sample, well under a second "
                         "for a 7-joint arm over a thousand samples"),
            guidance=("Measures the forces a recorded motion needed: the torque at every joint, its power and work, the "
                      "contact forces and the push on the base, from a physics.run trace and the model it ran in "
                      "(MuJoCo inverse dynamics on CPU). model is the .xml, trace the rows.npz, row picks one row (0). "
                      "A joint's limit is its actuator's forcerange, else ctrlrange times gear, or limits, a .json "
                      "{\"<joint>\": newton-metres}. Measures per joint peak_Nm, rms_Nm, work_J, limit_Nm and "
                      "over_limit_share; contact_normal_peak_N, base_force_peak_N and within_limits, the blocker: "
                      "whether a motor that size can make the motion. A second engine checks it: Pinocchio's "
                      "recursive Newton-Euler torque from the same MJCF against MuJoCo's rigid-body torque, sample by "
                      "sample (cross_check: max_gap_Nm, relative_gap, agree within 1e-3; free and ball joints are "
                      "skipped with the reason). Writes out/dynamics.npz (torque, power, "
                      "contact and base series), out/metrics.json, out/report.json.")),
    cpu_row("track.ground", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(1),
            command=_ops_tools("track_ground_command"),
            declared=("out/cache/tracks.json", "out/metrics.json", "out/report.json"), params=_TRACK_GROUND,
            est=estimate(2.0, "call", "estimate: a homography and a pass over the tracked people, under a second"),
            guidance=("Puts tracked people from a video onto the floor in metres: where each one walked, how fast and "
                      "how far, for a crowd made from a real place or a check of a crowd.run against footage (a "
                      "plane homography in NumPy, on CPU). people is video.people_track's people.json; ground is a "
                      ".json {\"image_points\": [[u, v], ...], \"ground_points\": [[x, y], ...]} of at least four "
                      "floor marks seen in the frame. A person stands on the midpoint of their feet keypoints scoring "
                      "at least point_min (0.3), else the bottom centre of their box; gaps up to max_gap_s (1) are "
                      "filled, tracks shorter than min_frames (5) dropped, smooth (3) frames averaged. Writes "
                      "out/cache/tracks.json (render.tracks.v1, group people, yaw along the walk) for crowd.run, "
                      "previs and matte, and out/metrics.json (reprojection_rms_m, per person speed, distance, "
                      "filled_share).")),
    cpu_row("video.tag_poses", model_output=NO_MODEL, image_label=("real2sim", "v1"), state=DERIVED, wall=900, default_wall=180, max_files=room(1),
            command=_ops_tools("video_tag_poses_command"),
            declared=("out/cache/tracks.json", "out/tags.json", "out/report.json"), params=_TAG_POSES,
            est=estimate(20.0, "call", "estimate: AprilTag detection and a square PnP per frame, about 50 ms a frame "
                         "at 1080p on one core"),
            guidance=("Tracks printed AprilTags (36h11) through a video in 6-DoF: a door's, drawer's or arm link's "
                      "motion for a digital twin or a system fit, an object's path for physics.fit (OpenCV square PnP "
                      "on CPU). camera is a .json {fx, fy, cx, cy} in pixels (video.camera_solve gives it), size_m "
                      "the tag's black square, fps (15) and max_seconds (120) the frames read. world_tag writes every "
                      "pose in that fixed tag's frame, else the camera's. pairs lists tag ids two by two [a, b, ...] "
                      "and measures each pair's relative angle and distance per frame: a hinge's angle series, a "
                      "slide's travel. Writes out/cache/tracks.json (render.tracks.v1, one track per tag), "
                      "out/tags.json (seen_share, reprojection_px_median, pair series and ranges), out/report.json.")),
    cpu_row("mesh.fracture", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=120, max_files=FRACTURE_FILES,
            command=_ops_tools("mesh_fracture_command"),
            declared=("out/fracture.xml", "out/pieces.json", "out/report.json", "out/pieces/"), params=_MESH_FRACTURE,
            est=estimate(5.0, "call", "estimate from a Mac run, 14 Dec 2026: a box cut into 20 pieces in well under a second "
                         "in NumPy; the cut costs about the square of the piece count"),
            guidance=("Cuts a solid into convex Voronoi pieces before a destruction run: the pre-fracture of game and "
                      "film effects (exact convex clipping in NumPy, on CPU). It decides the pieces, not where a real "
                      "crack would run. The solid is box [sx, sy, sz] (centred on the origin) or mesh, a closed .obj; "
                      "a concave one (an L, a wall with a window, a column with a hole) is first cut into convex parts "
                      "along its own faces (convex_parts in report.json, at most 128), so it ends in more pieces than "
                      "seeds, at most 600 in all; pieces (2 to 300) seeds are drawn inside it with "
                      "seed, and with impact [x, y, z] a cluster share (0.5) of them round that point, so pieces are "
                      "small where it is hit. The pieces tile the solid: pieces.json's volume_error_rel says how "
                      "exactly. Writes out/pieces/piece_NNN.obj (each piece, for Blender or a page), out/fracture.xml "
                      "(a floor at the solid's lowest point, each piece a free body with an inline convex mesh shrunk "
                      "by gap (0.002) toward its centroid, density (1000 kg/m^3), and with impactor_radius, "
                      "impactor_mass, impactor_pos and impactor_vel a sphere thrown at it; keyframe 0 is the start: run it with "
                      "physics.run or physics.batch and measure it with physics.measure), out/pieces.json (each "
                      "piece's volume, centroid and vertex count; smallest and largest) and out/report.json.")),
    cpu_row("structure.collapse", model_output=NO_MODEL, image_label=("collapse", "v1"), state=DERIVED, seats=SEATS_SINGLE, wall=1800, default_wall=600, max_files=8,
            user_sized=True, command=_ops_tools("structure_collapse_command"),
            declared=("out/collapse.glb", "out/tracks.json", "out/breaks.json", "out/dust.json", "out/scene.py", "out/model.xml",
                      "out/rows.npz", "out/report.json"),
            params=_STRUCTURE_COLLAPSE,
            est=estimate(90, "call", "estimate from a hosted proof, 21 Dec 2026: a four-storey frame of 232 pieces took 128 s for 4 s of film, on "
                         "one core of a 3XL sandbox (over 6 m high it takes the shortest step); a brick wall of 195 bricks about 20 s a second of film"),
            guidance=("Loads a structure until its joints break and it comes down, on CPU: pieces that share a face are joined "
                      "by elastic joints with the section and material's stiffness (EA/l, GA/l, EI/l, GJ/l), a joint breaks at "
                      "the material's tension, compression or shear limit, or with steel bars (reinforced_concrete) yields in "
                      "tension, hinges, hangs as a cable and tears late, and MuJoCo carries the debris. structure is a .json "
                      "naming any of frame {storeys, bays [x, y], bay_m [x, y], storey_m, column_m, beam_m [width, depth], slab_m, "
                      "parts, material, floor_load_kpa}, wall {length_m, height_m, brick_m, thick}, elements [{name, box [m], pos, "
                      "yaw_deg, tilt_deg about its own x, material, splinters [strips across, lengths along the grain] for sawn wood or "
                      "shards (a count) for a brittle panel}]; material (reinforced_concrete, concrete, masonry, steel, wood, glass, "
                      "gingerbread; materials overrides density, E_gpa, compressive_mpa, tensile_mpa, shear_mpa, bend_mpa, "
                      "split_mpa across the grain and bar_strain, the bars' rupture strain, 0 for none), joint (the same strengths for every joint; 0 is a dry joint), connection "
                      "(strengths only between elements and to the ground: nails, mortar, icing, so joints go before members), fixed_base, gap_m, friction, damping, dt_s, and triggers, any mix: "
                      "remove {names, at_s}, or a list of them for a demolition's lines (column_1_0_0 is grid 1, 0 on the ground floor), impact {radius_m, mass_kg, pos, vel, "
                      "anchor: a wrecking ball's cable end}, blast {pos, charge_kg TNT} or {direction, pressure_kpa, duration_ms}, "
                      "ground {axis, freq_hz, amp_g, duration_s} or params.ground, a .csv of seconds and g. pieces names "
                      "mesh.fracture's .obj files (each call's folder one element); failure is a structure.failure/1 .json whose first "
                      "failing member is removed. frames (96) at fps (24). It starts in its solved static state, and "
                      "report.json says how near its limit it stood (rest_utilisation_max: under 1 it stands, and a sound frame "
                      "also survives a lost column), natural_hz, first_break, collapse_start_s, peak_drift_ratio, debris_radius_m, "
                      "energy_rise_rel, deepest_contact_m (at any step, a hard landing), resting_contact_m (over the last 0.5 s), settled and warnings, mass_kg of the structure alone beside floor_load_kg "
                      "(it rides its slab, falls with it, then slides off), and how many joints yielded. A batch of variants (items) "
                      "shares a machine: parts 2 with dt_s 0.0002 is the quick first look. Writes out/breaks.json (every break: time, joint, "
                      "mode; broken_by_frame), out/collapse.glb (animated), out/tracks.json, out/model.xml and out/rows.npz (for "
                      "physics.measure), out/dust.json (which piece raises dust when: faster than dust_speed, 1 m/s, and touching "
                      "or just broken loose; wind [x, y] m/s; and crumbs, up to 4000 chips thrown from the breaks) and out/scene.py: give it to blender.render as script with "
                      "collapse.glb, tracks.json and dust.json, and smoke true for the dust. Shear, crushing and "
                      "everything without bars break brittle; no blast shielding; textbook strengths, not a design code. Not a safety assessment.")),
    cpu_row("physics.fit", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=SOURCE, wall=1800, default_wall=600, max_files=room(1), user_sized=True,
            command=_ops_tools("physics_fit_command"),
            declared=("out/fit.json", "out/model_fit.xml", "out/rows.npz", "out/metrics.json", "out/report.json"),
            params=_PHYSICS_FIT,
            est=estimate(30.0, "call", "estimate from a Mac run, 8 Dec 2026: two parameters of a pendulum recovered in 23 "
                         "evaluations in under a second; an evaluation costs one physics.run of the target's length"),
            guidance=("Move like this: finds the values of a MuJoCo model's parameters, within bounds, that make its "
                      "own run match a target motion, by bounded least squares (MuJoCo's minimize, Levenberg-Marquardt), "
                      "on CPU. model is the MJCF .xml; target is a physics.run or physics.batch out/rows.npz (target_row, "
                      "default 0: every body's centre of mass a sample) or a render.tracks.v1 .json (crowd.run's or a "
                      "tracked clip's points, each matched to the model's site, else body, of that name); fit is a "
                      ".json listing [{\"name\", \"lo\", \"hi\", \"init\"}], at most 16, a name one of "
                      "body_mass:<body>, geom_friction:<geom> (sliding), geom_torsional:<geom> (what stops a spin on the "
                      "spot, from condim 4) and geom_rolling:<geom> (what stops a roll, condim 6), both in metres, "
                      "joint_damping:<joint>, joint_stiffness:<joint>, "
                      "joint_armature:<joint>, joint_frictionloss:<joint>, gravity_z, qvel0:<joint> (a throw's "
                      "start speed), actuator_gain:<actuator> (a position servo's kp, its bias kept equal), "
                      "actuator_damping:<actuator> (its kv), actuator_gear:<actuator> (a rotor's thrust coefficient or "
                      "a motor constant), actuator_timeconst:<actuator> (a filter actuator's lag: a motor's time "
                      "constant), tendon_stiffness, tendon_damping and tendon_frictionloss:<tendon>, "
                      "equality_coef:<equality> (a joint coupling's ratio) and delay (0 to 1 s, how late the recorded "
                      "commands act). target may instead be a robot log: log.read's .csv table or an .npz of named "
                      "arrays, t then columns q:<joint>, ctrl:<actuator> and tau:<actuator> (columns, a .json, renames "
                      "a log's own column names to these): the model replays the recorded commands (or those of "
                      "controls, a second log) from the logged start and residual joints compares joint positions, "
                      "torque the actuator forces; a jittered clock is read at the nearest step. logs adds up to "
                      "seven more recordings fitted together, one parameter set for all: robot logs (chirps of several "
                      "legs) or motions (several tracked throws: recording n starts from the model's keyframe n, and "
                      "qvel0:<joint>@<n> is recording n's own start speed). fit.json gives each value's standard error, 95% interval and largest correlation from "
                      "the Jacobian at the fit, so a parameter the recording cannot see shows; one that changes nothing is listed "
                      "under unseen, with why (another geom's friction wins the contact, or the object never slides). The run starts from the target's first state (rows.npz) or the model's keyframe "
                      "0 and samples at the target's times, which must fall on the model's timestep. max_evals (300, "
                      "at most 2,000) bounds the runs. Writes out/fit.json (each value, the evaluations, the cost each "
                      "iteration), out/model_fit.xml (the model with the fitted values: run it with physics.run), "
                      "out/rows.npz (the fitted run, physics.run's form), out/report.json, and out/metrics.json, "
                      "measure.trajectory's report of the fitted run: the residual a sample is the mean distance "
                      "between matched points, rms_m within tolerance_m (0.01 m) is the blocker, and the score (1 at "
                      "no residual, 0 at the tolerance) is a reward a training run reads. A check rides with it: the "
                      "fitted run at half the timestep must stay near the fitted run (dt_half_m), so a fit that only "
                      "matches through too large a step is warned. Serial, so the same call repeats to the bit.")),
    cpu_row("measure.trajectory", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
            command=_ops_tools("trajectory_command"), declared=("out/metrics.json",), params=_TRAJECTORY,
            est=estimate(2.0, "call", "design estimate: one replay of each rows.npz in MuJoCo C's kinematics, then "
                         "arithmetic over the samples"),
            guidance=("Measures how far a candidate motion is from a target motion, as a run record (out/metrics.json, "
                      "studio.report.v1) world_compare can rank by and a training run can read as its reward. target "
                      "and candidate are each a physics.run or physics.batch out/rows.npz (needs model, the MJCF .xml, "
                      "to replay; target_row and candidate_row, default 0) or a render.tracks.v1 .json; points are "
                      "matched by name (bodies, or tracks), and the candidate is read at the target's times. Blockers: "
                      "finite (every position a number), matched (at least one point in both) and rms_m, the "
                      "root-mean-square of the mean matched distance a sample, at most tolerance_m (default 0.01 m); "
                      "warning: max_m at most three times that. The score is 1 at no residual, falling to 0 at the "
                      "tolerance. physics.fit writes the same report of its fitted run.")),
    cpu_row("physics.optimize", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=SOURCE, wall=3600, default_wall=900, max_files=room(1), user_sized=True,
            command=_ops_tools("physics_optimize_command"),
            declared=("out/optimum.json", "out/samples.json", "out/model_best.xml", "out/rows.npz", "out/metrics.json",
                      "out/report.json"),
            params=_PHYSICS_OPTIMIZE,
            est=estimate(60.0, "call", "estimate from a Mac run, 14 Dec 2026: 64 samples of two parameters with "
                         "sensitivity and the search, 320 runs of 800 steps, in under two seconds; a run costs one "
                         "physics.run of the design's steps"),
            guidance=("Which parameters matter, and the best design within bounds: samples a MuJoCo model's parameters "
                      "on a Sobol sequence, measures each one's sensitivity index and searches for the best values, "
                      "on CPU. model is the MJCF .xml; design is a .json {\"params\": [{\"name\", \"lo\", \"hi\"}], "
                      "\"steps\", \"objective\": {\"quantity\", \"reduce\", \"goal\", \"target\"}}: at most 8 "
                      "params, named as physics.fit names them (body_mass:<body>, geom_friction:<geom>, "
                      "joint_damping:<joint>, joint_stiffness:<joint>, joint_armature:<joint>, "
                      "joint_frictionloss:<joint>, gravity_z, qvel0:<joint>); quantity is qpos:<joint>, qvel:<joint>, "
                      "body_pos:<body>:<x|y|z> or site_pos:<site>:<x|y|z>, read over one run of steps from keyframe 0 with its "
                      "controls held; "
                      "reduce is final, max, min, mean or abs_max; goal is min, max or target (with target, a "
                      "number). samples (64; a power of two, 8 to 1,024) rows of an unscrambled Sobol sequence fill "
                      "two matrices; sensitivity (on) runs the mixed matrices too and reports each parameter's "
                      "first-order and total index (Jansen's estimators), with the same indices from half the rows; "
                      "then a bounded Nelder-Mead search from the best sample spends what max_evals leaves (default: "
                      "the sample's runs plus 200; the sample costs samples times (2 + params) runs, or times 2 "
                      "without sensitivity). Writes out/optimum.json (each value, the quantity, the indices), "
                      "out/samples.json (every run's values, quantity and cost: the sweep's table), "
                      "out/model_best.xml (run it with physics.run; a qvel0 value is a start state and stays in "
                      "optimum.json), out/rows.npz (the best run, physics.run's form), out/report.json and "
                      "out/metrics.json: blockers finite and rerun (a model compiled afresh from the file repeats the "
                      "optimum outside the optimiser); warnings on_bound (a value sits on a bound: widen it), dt_half "
                      "(the quantity at half the timestep within tolerance, default 0.02 relative) and "
                      "indices_stable (the indices move at most 0.1 when the sample doubles). Serial, so the same "
                      "call repeats to the bit.")),
    cpu_row("measure.convergence", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=1,
            command=_ops_tools("convergence_command"), declared=("out/metrics.json",), params=_CONVERGENCE,
            est=estimate(1.0, "call", "design estimate: arithmetic over at most 64 levels and one logged series"),
            guidance=("Measures a hand-written solver's observed order of accuracy and what it should conserve, as a "
                      "run record (out/metrics.json, studio.report.v1). errors is the .json the solver's own check "
                      "writes: {\"scheme_order\": p, \"levels\": [{\"h\", \"error\"}, ...], \"conserved\": "
                      "{\"name\", \"values\": [...]}}: levels are three or more resolutions of one case (h the step or "
                      "cell size, error a norm against the closed form), conserved an optional logged quantity "
                      "(energy, mass, momentum). The observed order is the least-squares slope of log error on log "
                      "h; each neighbouring pair's order rides beside it. Blockers: levels (three distinct), "
                      "decreasing (error falls with h), order (within tolerance, default 0.3, of scheme_order) and, "
                      "with conserved, drift (largest relative departure from the first value at most "
                      "drift_tolerance, default 0.001); warning: asymptotic (the finest pair's order within "
                      "tolerance). It reads numbers only: the solver runs in sandbox.run.")),
    cpu_row("mesh.volume", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("mesh_volume_command"),
            declared=("out/mesh.npz", "out/mesh.vtu", "out/quality.json", "out/metrics.json"), params=_MESH_VOLUME,
            est=estimate(5.0, "call", "estimate from a Mac run, 14 Dec 2026: a sphere at h = radius / 7 (1,700 nodes, "
                         "7,400 tetrahedra) in under a second; the cost grows with the cell count, (size / h) cubed"),
            guidance=("Fills a 2D or 3D domain with a finite-element mesh (triangles or tetrahedra), NumPy and SciPy on "
                      "CPU. Give exactly one of domain, a .json {\"dim\": 2 or 3, \"shapes\": [...], \"subtract\": "
                      "[...], \"bounds\"?}, whose shapes are {\"kind\": \"box\" or \"rect\", \"min\", \"max\"}, "
                      "{\"kind\": \"sphere\" or \"circle\", \"center\", \"radius\"}, {\"kind\": \"cylinder\", "
                      "\"p0\", \"p1\", \"radius\"} (3D), {\"kind\": \"polygon\", \"points\"} (2D) or {\"kind\": "
                      "\"extrude\", \"points\", \"z\": [z0, z1]} (3D), joined and with subtract cut away; or surface, "
                      "a closed .obj or .stl (an open one is refused MESH_NOT_WATERTIGHT). h is the cell size: a regular "
                      "grid keeps the cells whose centre is inside, splits squares into two triangles and cubes into "
                      "six tetrahedra, then moves boundary nodes onto the true boundary (snap, default on; shapes keep "
                      "sharp edges, a surface's edges round by up to h). Writes out/mesh.npz (points, cells, facets: "
                      "fem.solve's input), out/mesh.vtu (ParaView, meshio), out/quality.json and out/metrics.json: "
                      "blockers finite and inverted (no element folded); warnings measure (area or volume within "
                      "tolerance, default 0.03, of the reference: the shapes sampled four times finer, or the "
                      "surface's enclosed volume) and quality_min (worst element at least 0.1 of a regular one).")),
    cpu_row("fem.solve", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=3600, default_wall=600, max_files=room(1),
            command=_ops_tools("fem_solve_command"),
            declared=("out/solution.npz", "out/solution.vtu", "out/field.png", "out/probes.json", "out/metrics.json"),
            params=_FEM_SOLVE,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: a 3D bar of 2,000 nodes in tension and "
                         "a 2D membrane's modes in under a second each; a direct solve grows faster than the unknowns"),
            guidance=("Solves a linear field problem on mesh.volume's mesh with linear finite elements (NumPy and "
                      "SciPy on CPU). mesh is its mesh.npz; problem is a .json with kind: poisson or heat "
                      "(material {conductivity, density, specific_heat}, source, dirichlet, neumann [{where, flux}], "
                      "convection [{where, h, ambient}], coolant [{where, inlet, mass_flow, cp, h, axis, direction, "
                      "segments}]: steady conjugate heat transfer, a stream whose bulk temperature rises along axis "
                      "as it takes heat from the wetted wall, solved with the solid as one system (outlet, heat taken "
                      "and the bulk profile in metrics), transient {dt, steps, initial} for backward-Euler time "
                      "steps), elasticity (material {young, poisson, density}, plane: strain or stress in 2D, gravity "
                      "[..], traction [{where, traction: [..]}], dirichlet [{where, fix: [axes], value}], springs "
                      "[{where, stiffness}]: an elastic support per area; material model neo_hookean solves large "
                      "deformation of a compressible neo-Hookean solid by Newton's method, plane strain in 2D, over "
                      "load_steps: a count n or a list of load factors in order (ramp, hold, unload: a boundary "
                      "schedule) scaling tractions, gravity and fixed values together, with load_history of "
                      "displacement and reactions per factor; an inverting element is refused UNSTABLE; material model "
                      "viscoelastic {young (instantaneous), poisson, prony [{weight, tau}]} with dt steps a generalised "
                      "Maxwell solid through time, each load step dt seconds: a held load creeps to the long-term "
                      "modulus, an unload recovers, load_history per time), modes "
                      "(the lowest count eigenpairs, field elastic or scalar, wave_speed for a scalar field's "
                      "frequencies) or helmholtz (wavenumber, source, absorbing [{where}]). regions [{box or sphere, "
                      "conductivity, young, poisson, density}] give the cells whose centre is inside their own "
                      "material values. A where is \"all\", a "
                      "plane {\"x\": value} (every node of the facet on it), {\"box\": [[min], [max]]} or "
                      "{\"sphere\": {center, radius}} (the facet's centre inside), with optional tol. Values and "
                      "sources are numbers or formulas in x, y, z, t (sin, cos, exp, sqrt, pi...). Writes "
                      "out/solution.npz, out/solution.vtu (with von Mises stress per element for elasticity), "
                      "out/field.png (a colour map with a scalar bar: 2D exactly, 3D on the middle z plane), "
                      "out/probes.json (values at problem.probes) and out/metrics.json: blockers finite, residual "
                      "(at most tolerance, default 1e-8) and, for static heat, Poisson and elasticity, balance "
                      "(supports and convection carry exactly what the loads put in); helmholtz warns below ten "
                      "points a wavelength. Check mesh independence by solving at h, h/2 and h/4 and handing the "
                      "probe errors to measure.convergence. plate (2D mesh of a flat mid-surface: thickness, "
                      "material {young, poisson}, load as a pressure, supports [{where, type clamped or simple}] "
                      "covering every edge) bends a thin Kirchhoff plate in the Ciarlet-Raviart mixed form; free "
                      "edges are refused UNSUPPORTED. A membrane under tension is poisson with conductivity the "
                      "tension.")),
    cpu_row("mesh.flex", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(1),
            command=_ops_tools("mesh_flex_command"), declared=("out/flex.xml", "out/metrics.json"),
            params={"mesh": Param("input", required=True), "young": Param("float", required=True, minimum=1e-6),
                    "poisson": Param("float", minimum=-0.99, maximum=0.49), "damping": Param("float", minimum=0),
                    "density": Param("float", minimum=1e-6), "thickness": Param("float", minimum=1e-9),
                    "radius": Param("float", minimum=1e-9), "pin": Param("numbers", max_items=6),
                    "pos": Param("numbers", max_items=3), "floor": Param("bool"), "name": Param("id")},
            est=estimate(2.0, "call", "estimate from a Mac run, 14 Dec 2026: a 225-node block in well under a second"),
            guidance=("Turns mesh.volume's mesh.npz into a MuJoCo deformable body: out/flex.xml holds a flexcomp of "
                      "type direct (3D tetrahedra as a soft solid, or a 2D mesh as a sheet of thickness in the "
                      "z = 0 plane) at pos, with linear elasticity (young in pascals, poisson, damping), mass from "
                      "density times the mesh's volume (or area times thickness), contact radius (default a tenth "
                      "of the mean edge), pin (a box of nodes held fixed: min then max, [x0, y0, x1, y1] in 2D or six numbers in 3D) and a floor unless floor is "
                      "false. Copy its flexcomp into a physics.compose or mesh.collision_set scene beside rigid task "
                      "objects and run it with physics.run. out/metrics.json: blockers finite, inverted (no element "
                      "of zero or negative volume), mass and, where MuJoCo is in the image, compiled (MuJoCo loads "
                      "the model); pinned warns when a pin box holds no node.")),
    cpu_row("mesh.from_depth", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300,
            max_files=room(1), command=_ops_tools("mesh_from_depth_command"),
            declared=("out/mesh.obj", "out/tsdf.npz", "out/metrics.json"),
            params={"views": Param("input", required=True), "observed_min": Param("float", minimum=0, maximum=1)},
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: ten 64 x 64 depth pictures into 64,000 "
                         "voxels in about a second; the cost is voxels times views"),
            guidance=("Fuses depth pictures with known cameras into one closed triangle mesh. views is a .json: "
                      "intrinsics {fx, fy, cx, cy} (or one a view), views [{depth: a .npy in metres or a 16-bit .png "
                      "times depth_scale, default 0.001; pose: 4 by 4 camera to world, OpenCV axes}], bounds "
                      "[[min], [max]] in metres, voxel (cell size; at most 8,000,000 voxels), optional truncation "
                      "(default 3 voxels) and zero (far: depth 0 sees nothing along that ray; unknown: no "
                      "reading). Each picture is fused into a truncated signed distance (Curless and Levoy), and "
                      "marching tetrahedra on Kuhn's six tetrahedra a cube draws its zero level inside a border of "
                      "free space, so the surface is closed: out/mesh.obj (metres, faces out) for mesh.collision, "
                      "mesh.collision_set or mesh.volume's surface, out/tsdf.npz and out/metrics.json: blockers "
                      "finite, watertight (every edge on two triangles) and oriented (positive volume); warnings "
                      "observed (the share of near-surface voxels some view saw, at least observed_min, default "
                      "0.5) and bodies (one closed piece). Poses come from video.camera_solve, depth from "
                      "image.geometry or a depth camera.")),
    cpu_row("flow.lbm", model_output=NO_MODEL, image_label=("simlayers", "v1"), state=DERIVED, wall=3600, default_wall=600, max_files=room(2),
            seats=SEATS_LIGHT,   # about one core and 1 GB (21 Dec 2026, deployment issue 4); a long 2D run takes 8 threads for seconds
            command=_ops_tools("flow_lbm_command"),
            declared=("out/flow.npz", "out/forces.json", "out/field.png", "out/vorticity.png", "out/metrics.json"),
            params=_FLOW_LBM,
            est=estimate(20.0, "call", "estimate from a Mac run, 14 Dec 2026: 4,000 steps of 240 x 80 cells past a "
                         "cylinder in about 8 s; the cost is steps times cells"),
            guidance=("Simulates incompressible 2D or 3D flow through a channel or duct past obstacles by the lattice "
                      "Boltzmann method (D2Q9 or D3Q19, BGK; compiled, on every CPU core): wind around buildings, a street or a "
                      "site, airflow and ventilation in a room, a wind-tunnel test of a car or a wing, a water channel, a "
                      "wake, a drag or wind load number. size [nx, ny, nz] runs 3D: a duct whose four long sides are no-slip "
                      "walls, the inflow set to its equilibrium, the outflow held at density 1, obstacles from 3D "
                      "shapes (box, sphere, cylinder, extrude) in cell units, the reference length the obstacles' "
                      "height in z, drag on their frontal area, flow.npz with uz, pictures and frames on the middle "
                      "z plane. size [nx, ny] is 2D: cells 8 to 4,000 each, at most 2,000,000; domain is an optional "
                      ".json {\"shapes\": [...]} of rect, circle and polygon obstacles in cell units (mesh.volume's "
                      "2D shapes). Uniform inflow (lattice units, default 0.05, at most 0.2) enters on the left, a "
                      "zero-gradient outflow leaves on the right, the top and bottom rows are no-slip walls. "
                      "reynolds (default 100) sets the viscosity with the obstacles' height as the length (the "
                      "channel's without one); steps defaults to 4,000. Writes out/flow.npz (ux, uy, rho, solid), "
                      "out/forces.json (force history, last-quarter means, drag and lift coefficients), "
                      "out/field.png (speed, scalar bar), out/vorticity.png, with frames (0 to 600; frames times cells at "
                      "most 50,000,000) out/frames/frame_0000.png... (vorticity at equal intervals in one colour "
                      "range, for ffmpeg.run), and out/metrics.json: blockers finite and "
                      "stable (tau above 0.5; a tau too near it is refused UNSTABLE before the run); warnings mach "
                      "(peak speed under 0.3 of the lattice sound speed) and steady (the field moved at most "
                      "tolerance, default 0.001, over the last tenth of the steps). Control, 2D and 3D: schedule is "
                      "a timed inflow, flat pairs [step, speed, ...] read piecewise linear and held past its ends (a "
                      "gust, a ramp, a pulsed inlet; inflow then defaults to its peak and sets the viscosity and the "
                      "coefficients); domain's \"jets\" (at most 8) are blowing or suction slots on a body, each "
                      "{shape, velocity [ux, uy(, uz)] of magnitude at most 0.2, and a schedule [[step, scale], ...] "
                      "in [-1, 1] or a control law {signal: lift or drag, gain, integral, target, limit}}: e is the "
                      "coefficient less target each step and scale = clip(-gain e - integral sum(e), -limit, limit), "
                      "so a controller acts inside the flow; the sign of a gain follows the jet (try a constant scale "
                      "first). control \"policy\" hands the jet to policy (your policy.py: act(obs) returns one "
                      "number in [-1, 1] a policy jet), asked every act_every steps (default 10) with obs {step, "
                      "drag, lift, scales}. The body's force counts what the jets carry away; forces.json writes inflow and jet "
                      "scales in its history. Turbulent and large runs, 3D: turbulence smagorinsky adds the "
                      "Smagorinsky large-eddy model (constant smagorinsky, default 0.17), so a drone, a car or a hull at "
                      "flight or road Reynolds number (reynolds up to 10,000,000) runs stably; no wall model, so "
                      "pressure drag behind sharp edges is resolved and smooth-skin friction is not. device gpu runs "
                      "the lattice in CuPy with the GPU image's CUDA device in single precision, up to 24,000,000 cells "
                      "and 400,000,000,000 cell steps (refused GPU_UNAVAILABLE without one); jets and policies stay on "
                      "CPU. walls curved (3D, obstacle shapes, no jets) replaces the staircase bounce-back on the obstacles with "
                      "Bouzidi interpolated bounce-back at the shapes' true surface, for spheres, noses and other "
                      "rounded bodies. On CPU a 3D run without jets or curved walls is compiled and uses every core: up to "
                      "8,000,000 cells and 100,000,000,000 cell steps (wind around a block of buildings as boxes, with "
                      "smagorinsky; no solver of your own is needed), against 2,000,000 and 6,000,000,000 otherwise. mean_from, a step, adds the time mean from there "
                      "to the end to flow.npz: mean_ux, mean_uy, mean_uz, mean_speed and speed_std, its standard deviation "
                      "(a gusty flow is judged by these, not by its last instant; start after the first few passes of the "
                      "duct). domain's \"points\", at most 32 {name, at: [x, y, z] in cells}, write the speed there over time "
                      "to out/points.csv (at most 2,000 rows) and mean_speed, speed_std and peak_speed for each to "
                      "metrics.json: pedestrian height, a window, a sensor. Not taken yet: a voxel grid as the obstacle "
                      "(give boxes, at most 64) and an inflow that changes with height. metrics.json names device, turbulence, walls, seconds and "
                      "lattice_updates_per_second.")),

    # -- cloth and rope, liquids and granular material, waves, touch (worker/media_sim.py, NumPy on one CPU thread) --
    cpu_row("structure.frame", model_output=NO_MODEL, image_label=("structure", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("structure_frame_command"),
            declared=("out/results.json", "out/failure.json", "out/frame.png", "out/metrics.json"), params=_STRUCTURE_FRAME,
            est=estimate(8.0, "call", "estimate from hosted 3XL runs of 21 Dec 2026: one bar 2 s, a truss of 21 members 11 s; time grows with members times divide"),
            guidance=("Solves a frame or truss of straight members and names the first member to fail (PyNite, MIT, on "
                      "CPU). model is a .json in SI units, z up: nodes {name: [x, y, z]}, materials {name: {young, "
                      "poisson, density, yield}}, sections {name: {shape: round (d), pipe (d, t), rect (b, h), box "
                      "(b, h, t) or i (b, h, tw, tf)}, or area, iy, iz, j, cy, cz}} (h stands upright, or lies "
                      "along x in an upright member), members [{name, i, j, section, material, ends: fixed, pinned, pin-fixed or "
                      "fixed-pin, k, roll, mass_per_m}], supports {node: fixed, pinned or a list of x, y, z, rx, ry, "
                      "rz}, loads [{node, force, moment} or {member, per_m, from, to} or {member, at, force}] with an "
                      "optional case, gravity (default 9.81), combos {name: {case: factor}} and masses {node: kg}. A "
                      "truss is members with ends pinned; a flat frame holds y at every node. second_order adds P-delta; "
                      "divide (8) is the segments a member; modes (6) the frequencies asked. Writes out/results.json "
                      "(forces, stress, utilisation, displacements, reactions, buckling factors, frequencies in Hz), "
                      "out/failure.json (structure.failure/1: every member by the multiple of the loads at which it "
                      "yields or buckles, first_failure on top), out/frame.png and out/metrics.json: blockers "
                      "finite and balance (reactions carry the loads); warnings members_hold, frame_stable and "
                      "yield_known. Members failing under the loads as given is an answer, not an error. A frame "
                      "that can move freely is refused UNSTABLE. Elastic: it does not follow a frame past the first "
                      "failure.")),
    cpu_row("mesh.from_cad", model_output=NO_MODEL, image_label=("structure", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("mesh_from_cad_command"),
            declared=("out/mesh.npz", "out/mesh.vtu", "out/faces.json", "out/faces.png", "out/metrics.json"),
            params=_MESH_FROM_CAD,
            est=estimate(6.0, "call", "estimate from hosted 3XL runs of 21 Dec 2026: 4,000 to 44,000 nodes in 1 to 6 s"),
            guidance=("Fills a STEP part with tetrahedra for a stress solve (Gmsh 4.15, GPL-2.0-or-later, run as its own "
                      "program). part is a .step or .stp, such as cad.build's out/model.step; lengths come out in metres, "
                      "from the unit the file declares (unit as_is keeps the file's own numbers). size is the largest "
                      "element, in metres; around (16) the elements round a full circle at curves; refine balls of x, "
                      "y, z, radius, size (five numbers each, metres) make it finer where stress peaks; size_min the "
                      "floor. order 2 (default) gives 10-node elements, which bend truly; order 1 is stiff. Several "
                      "solids share faces where they touch, unless glue is false (then fea.solve's contact joins them). "
                      "Writes out/mesh.npz (fea.solve's input; its points and cells also feed fem.solve and mesh.flex), "
                      "out/mesh.vtu, out/faces.json (each CAD face's number, kind, centre, area, normal, and for a "
                      "cylinder its radius, axis, turn and whether it is a hole), out/faces.png (the numbers drawn on the "
                      "part) and out/metrics.json: blockers inverted (no folded element), volume (within tolerance, "
                      "0.005, of the CAD's) and faces; warnings dihedral (at least 10 degrees) and size_in_metres. "
                      "Use three elements through a wall that bends. Tetrahedra only, no shells.")),
    cpu_row("fea.solve", model_output=NO_MODEL, image_label=("structure", "v1"), state=DERIVED, wall=3600, default_wall=900, max_files=room(1),
            command=_ops_tools("fea_solve_command"),
            declared=("out/result.npz", "out/result.vtu", "out/model.inp", "out/metrics.json"), params=_FEA_SOLVE,
            est=estimate(20.0, "call", "estimate from hosted 3XL runs of 21 Dec 2026: 9,000 nodes in 4 s, 44,000 in 16 s, two blocks in contact in 16 s; one thread"),
            guidance=("Solves mesh.from_cad's mesh for stress, frequencies or buckling (CalculiX, GPL-2.0-or-later, run "
                      "as its own program). problem is a .json in SI units: kind static, modes or buckling; material "
                      "{young, poisson, density, yield, plastic [[true stress, plastic strain], ...]}, solids {number: "
                      "another material}; fixes [{where, axes (some of xyz, default all), value (metres)}]; loads "
                      "[{where, force: [N, N, N] in all} or {where, pressure}]; gravity [0, 0, -9.81]; contact [{a, b, "
                      "friction}] between solids meshed with glue false; large (true for large rotations); count (6) of "
                      "modes; avoid. A where is {face: number or list} from faces.json, {solid: number}, \"all\", a plane "
                      "{x: value}, a box or a sphere, and keys together must all hold. A bolted hole is its cylinder "
                      "face. Writes out/result.npz (fea.view's input), out/result.vtu (ParaView), out/model.inp (the "
                      "deck as sent) and out/metrics.json, whose solution holds peak_von_mises_pa with its place, "
                      "peak_anywhere_pa, largest_displacement, reaction_n and safety_factor, or frequencies_hz, or "
                      "buckling_factors (multiples of the load). Stress at a sharp inside corner or a clamped face "
                      "never converges, so the peak is read avoid metres away from them (2.5 percent of the part's "
                      "diagonal) and corner_peak warns when a higher one was left out. Blockers finite, balance "
                      "(reactions carry the loads) and modes_found. A part that can move freely is refused UNSUPPORTED; "
                      "one the solver gives up on, as when loaded past collapse, SOLVER_FAILED with its words. Solve again on a finer mesh and "
                      "compare with fea.view.")),
    cpu_row("fea.view", model_output=NO_MODEL, image_label=("structure", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
            command=_ops_tools("fea_view_command"), declared=("out/view.png", "out/metrics.json"), params=_FEA_VIEW,
            est=estimate(2.0, "call", "estimate from hosted 3XL runs of 21 Dec 2026: 44,000 nodes drawn at 1600 x 1000 and compared in 2 s"),
            guidance=("Draws fea.solve's result on the part and says whether the mesh was fine enough (NumPy on CPU). "
                      "result is its result.npz. field is stress (MPa, default), displacement (mm) or plastic (percent), "
                      "or for modes and buckling the shape of mode; view iso, back, below, front, side or top; exaggerate "
                      "multiplies the movement (chosen to show when absent, 0 for the part as built); max fixes the "
                      "legend's top so that several pictures share it. Colours are unlit, so each maps back through the "
                      "legend. Writes out/view.png (legend in units, the peak marked) and out/metrics.json. coarser is "
                      "the result of the same problem on a coarser mesh: blocker converged holds the peak stress, first "
                      "frequency or first buckling factor to tolerance (0.05) between the two; a finer mesh with less "
                      "than half as many nodes again is refused NOT_REFINED. Without coarser, converged is a warning, "
                      "not measured: do not quote that stress as final. drawn is a blocker, legend_whole a warning.")),
    cpu_row("cloth.sim", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(3),
            seats=SEATS_LIGHT,   # NumPy on about one core, at most about 1 GB (21 Dec 2026, deployment issue 4)
            whole_when=lambda params: params.get("solver") == "gauss_seidel",   # compiled, on every core
            command=_ops_tools("cloth_sim_command"), declared=_SIM_OUTPUTS, params=_CLOTH_SIM,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: a 30-segment rope for 240 steps in 0.2 s; a "
                         "20 x 20 sheet over a sphere for 120 steps at 8 substeps and 4 passes in about 3 s"),
            guidance=("Simulates a cloth sheet or a rope with its own solver and judges it: extended position-based "
                      "dynamics (XPBD) on particles joined by stretch, shear and bend constraints. solver jacobi (the default) "
                      "is NumPy, one thread a row and rows side by side; gauss_seidel is compiled, runs on up to 16 threads "
                      "and stretches far less: take it for a towel, a bag or any fall, lift or pinch. scene is a render.media_scene.v1 .json: {\"cloth\": {\"shape\": \"sheet\" or "
                      "\"rope\", \"size\": [w, h] m, \"resolution\": [nx, ny] (sheet, at most 16,384 points), "
                      "\"segments\" and \"length\" (rope), \"origin\": [x, y, z], \"orient\": \"vertical\" or "
                      "\"horizontal\", \"pins\": none, top, corners or four_corners (sheet), none, start or ends "
                      "(rope)}, \"anchors\": [{\"point\": index or [column, row], \"path\": [[t, x, y, z], ...]}] "
                      "(scripted grips that drag, fold or swing it), \"floor\": z, \"spheres\": [[x, y, z, r]], "
                      "\"boxes\": [[x0, y0, z0, x1, y1, z1]], \"capsules\": [{\"a\": [x, y, z], \"b\": [x, y, z], \"r\": m, "
                      "\"path\": [[t, dx, dy, dz], ...]}] (a moving body drawn as capsules: limbs, torso, neck, each "
                      "carried by its path's offset, so the cloth drapes on and is dragged by a body in motion), "
                      "\"meshes\": [{\"mesh\": a closed .obj or .stl input in metres, \"pos\", \"euler_deg\", \"path\": [{\"t\", "
                      "\"pos\", \"euler_deg\"}], \"friction\"}] (any solid, still or moving: a bowl, a rail, a table), "
                      "\"grasps\": [{\"radius\", \"start\", \"stop\", \"pos\", \"path\"}] (a grip that closes on the points within "
                      "radius of it at start s, carries and turns them, and lets go at stop); name body instead of path "
                      "in either to follow a body of a recorded robot motion (send trace, model and row), "
                      "\"friction\"}, metres, z up. preset (silk, cotton, "
                      "denim, leather, rubber, rope) sets density and compliances; stretch_compliance, "
                      "bend_compliance, damping, density and friction override it. wind (m/s) pushes each triangle "
                      "by its facing area; self_collision (default true for a sheet) keeps points thickness apart "
                      "(default half the spacing). dt (1/60 s), substeps (8; gauss_seidel 64) and iterations (4; 1) run it. Measures a row: "
                      "strain_max (after the first tenth), strain_final_p95, penetration_max_m, self_hits, "
                      "speed_final, settled, sag_m, kinetic_j; verdict pass needs finite, strain_max at most "
                      "stretch_limit (0.1), penetration at most the thickness, no self hits, and settled when "
                      "require_settled. Rows: count by seed, or vary one parameter over values; fit one parameter "
                      "within bounds to a render.media_target.v1 .json ({\"measures\": {\"sag_m\": 0.4}}) writes "
                      "out/fit.json. export_row writes out/cache/cloth.obj (the last sample) and out/cache/tracks.json "
                      "(render.tracks.v1, one track a point) for Blender or previs. Writes out/rows.npz, "
                      "out/measures.json and out/report.json. Repeats to the bit. Not a garment pattern tool: no "
                      "seams or stitching.")),
    cpu_row("particles.cpu", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("particles_cpu_command"), declared=_SIM_OUTPUTS, params=_PARTICLES_CPU,
            est=estimate(10.0, "call", "estimate from a Mac run, 14 Dec 2026: a 459-particle water column for 300 steps in "
                         "2.2 s; 351 sand particles for 500 steps in 1.4 s; a step costs about the particle count"),
            guidance=("Simulates liquid or granular material in 2D on the CPU, with containers, moving gates, inflow, "
                      "drains and floating bodies, and judges it. material water or honey is a position-based fluid "
                      "(one density constraint a particle, XSPH viscosity); sand or powder is position-based granular "
                      "contact with static and kinetic Coulomb friction (powder adds cohesion). scene is a "
                      "render.media_scene.v1 .json: {\"box\": [x0, y0, x1, y1] (the walls), \"blocks\": [[x0, y0, x1, "
                      "y1]] filled at the spacing, \"circles\": [[x, y, r]] and \"boxes\": [[x0, y0, x1, y1]] "
                      "(fixed obstacles and containers), \"gates\": [{\"box\": [...], \"path\": [[t, dx, dy], ...]}] "
                      "(a valve, a piston or a sweeping wall moved on a schedule), \"inflow\": [{\"box\": [...], "
                      "\"rate\": particles/s, \"velocity\": [vx, vy], \"start\", \"stop\"}], \"drains\": [[x0, y0, "
                      "x1, y1]] (particles there leave and count as outflow), \"bodies\": [{\"radius\", "
                      "\"center\": [x, y], \"density\": kg/m²}] (discs pushed by the particles and pushing back, "
                      "without rotation)}, metres, y up, at most 20,000 particles. spacing (0.02 m), dt (0.002 s), "
                      "iterations (4), viscosity, friction, cohesion and gravity_y override the material. Measures a "
                      "row: particles_final, inflow, outflow, lost, mass_balanced (start plus inflow less outflow "
                      "equals the count), penetration_max_m, speed_max, kinetic_j, front_x, top_y, bodies, "
                      "density_error_mean (fluids) and repose_angle_deg (granular: the pile flank fitted between 20 % "
                      "and 80 % of its height); verdict pass needs finite, mass balanced, nothing outside the box, "
                      "obstacles held to half a spacing and, for a fluid, density error at most density_tolerance "
                      "(0.05). Rows by seed or one varied parameter; fit one parameter within bounds to a "
                      "render.media_target.v1 .json (for example a measured angle of repose). Writes out/rows.npz "
                      "(positions and alive a sample, bodies), out/measures.json and out/report.json. Repeats to the "
                      "bit. 2D only: say so; for a 3D splash on a GPU use particles.batch.")),
    cpu_row("waves.solve", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(40),
            command=_ops_tools("waves_solve_command"), declared=("out/rows.npz", "out/measures.json", "out/report.json",
                                                                   "out/field.png", "out/"), params=_WAVES_SOLVE,
            est=estimate(5.0, "call", "estimate from a Mac run, 14 Dec 2026: a 200 x 200 double slit for 900 steps in 0.2 s; "
                         "a step costs about the cell count"),
            guidance=("Solves the 2D scalar wave equation on a grid (second-order finite differences, leapfrog in "
                      "time) for ripples, sound in a room, or light through slits and lenses, and checks it. scene is a "
                      "render.media_scene.v1 .json: {\"grid\": {\"size\": [w, h] m, \"dx\": cell m} (at most "
                      "1,000,000 cells), \"media\": [{\"box\" or \"circle\", \"n\": index}] (the speed is c / n: a "
                      "lens, a slab, shallow water), \"walls\": [{\"box\": [x0, y0, x1, y1]} or {\"circle\": [x, y, r]}] "
                      "(reflecting: slits, barriers), \"sources\": [{\"point\": [x, y] or \"line\": [x0, y0, x1, y1], "
                      "\"frequency\", \"amplitude\", \"phase\", \"start\", \"stop\"}], \"sponge\": edge width m "
                      "that absorbs, \"screen\": {\"x\": m} or {\"y\": m} (intensity averaged over the second half), "
                      "\"probes\": [[x, y]] (arrival times), \"check\": {\"kind\": \"double_slit\", \"d\", \"L\", "
                      "\"tolerance\"}}. c (1) is the base speed, frequency overrides every source, cfl (0.5, at most "
                      "0.7071) sets the step. Measures: dt, cfl, peak_u, fringe_spacing_m and peaks_m on the screen, "
                      "arrival_s a probe, and with the check predicted_spacing_m (wavelength x L / d) and "
                      "fringe_error; verdict pass needs finite, stable (peak under 50 times the source amplitude) and "
                      "the check within tolerance (0.15). Rows over c or frequency; fit c or frequency within bounds to "
                      "a render.media_target.v1 .json (an arrival time, a fringe spacing). Writes out/field.png (the "
                      "last field, blue below and red above zero, walls black), out/frames/f0000.png on (frames, up "
                      "to 300, evenly spaced, for media.concat or ffmpeg.run), out/rows.npz (the field every stride "
                      "samples, the screen intensity), out/measures.json and out/report.json. Repeats to the bit. "
                      "Scalar waves only: no polarisation, no nonlinear water waves.")),
    cpu_row("points.grid", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(5),
            command=_ops_tools("points_grid_command"), declared=("out/rows.npz", "out/measures.json", "out/report.json", "out/"),
            params=_POINTS_GRID,
            est=estimate(1.0, "call", "design estimate: one sort of the points and a few passes over the grid"),
            guidance=("Turns a captured point cloud into simulation terrain or obstacles. points is a .ply (ascii or "
                      "binary, x y z read, other properties skipped: real2sim.reconstruct's out/points.ply, "
                      "splat.train's out/splats.ply) or an .npz with an array named points; bounds [x0, y0, z0, x1, y1, "
                      "z1] crops it first; metres, z up. mode heightfield (default) bins into cell_m (0.05) squares, "
                      "takes the percentile height a cell (100: the top; lower it to ignore thin overhangs), keeps "
                      "cells with min_points (1) and fills holes from their neighbours; writes out/hfield.bin "
                      "(MuJoCo's binary heightfield), out/hfield.png (a grey preview) and out/hfield.xml (the asset and "
                      "the geom at the cloud's place, to paste into physics.compose's scene). With reference_z (a "
                      "level floor's height) it measures reference_rms_m, which must be at most tolerance_m (0.02). "
                      "mode occupancy marks voxels of cell_m holding min_points and merges each run along x into a "
                      "box: out/boxes.xml (MJCF box geoms) and the grid in out/rows.npz. Measures: points, rows, cols, "
                      "filled_share, holes_left, base_z, height_range_m (heightfield) or voxels, boxes, "
                      "dropped_points (occupancy); verdict pass needs finite and no hole left (heightfield) or one "
                      "voxel occupied. Writes out/measures.json and out/report.json too. Repeats to the bit.")),
    cpu_row("assembly.mjcf", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(2),
            command=_ops_tools("assembly_mjcf_command"), declared=("out/model.xml", "out/rows.npz", "out/measures.json",
                                                                 "out/report.json", "out/"),
            params=_ASSEMBLY_MJCF,
            est=estimate(1.0, "call", "design estimate: a spanning tree and a few Gauss-Newton steps a sweep sample"),
            guidance=("Turns a CAD assembly into an MJCF model that keeps its closed loops (four-bars, parallel grippers, "
                      "linkage legs, home-built mechanisms). assembly is a render.assembly.v1 .json: parts [{name, pos, "
                      "quat [w, x, y, z], fixed (exactly one part), mass, geom {type box, sphere, capsule, cylinder or "
                      "mesh, size, fromto, mesh file}}] at their assembled pose in world metres, joints [{name, type "
                      "hinge, slide, ball or fixed, parent, child, anchor (world point), axis, range, damping}], "
                      "couplings [{joint, follows, ratio, offset}], tendons [{name, joints [{joint, coef}]}] and actuators "
                      "[{joint or tendon, kind position or motor, kp, gear, ctrlrange}]; span_m (0.05) spaces a loop "
                      "hinge's two points. A breadth-first tree from the fixed part carries the bodies; each joint it does "
                      "not use closes a loop as equality constraints (a hinge as two connect points on its axis, a ball as "
                      "one, a fixed joint as a weld, at solref [0.004, 1]); couplings become joint equalities and tendons "
                      "fixed tendons; loop pairs are excluded from contact. A ball is never a tree joint and a slide "
                      "never closes a loop. drive names a free joint, drive_range its sweep and steps (50) the samples: "
                      "the loops are solved at each step and every joint's path goes to out/sweep.json. Measures: parts, "
                      "joints, tree_joints, loops, couplings, mobility (free tree joints less the rank of the loop "
                      "constraints at the CAD pose), cad_closure_m and, with a sweep, max_closure_m, unsolved_steps and "
                      "each joint's q range; verdict pass needs the loops closed at the CAD pose and on every sweep step "
                      "within tolerance_m (1e-6). Writes out/model.xml for physics.run, physics.compose or the page "
                      "kit's MuJoCo, out/rows.npz, out/measures.json and out/report.json.")),
    cpu_row("terrain.track", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=300, default_wall=120, max_files=room(3),
            command=_ops_tools("terrain_track_command"), declared=_SIM_OUTPUTS, params=_TERRAIN_TRACK,
            est=estimate(0.5, "call", "design estimate: closed forms and one sum along the contact a slip"),
            guidance=("Tracks and wheels on soft ground. kind track (tracks, length_m of ground contact) or wheel "
                      "(wheels, diameter_m), width_m, mass_kg, slope_deg; soil dry_sand (default), sandy_loam, clay or "
                      "snow (Bekker constants after Wong's table), each overridden by n, kc, kphi (kN/m^(n+1), "
                      "kN/m^(n+2)), c_kpa, phi_deg and k_m (shear deformation modulus). Pressure-sinkage gives sinkage and "
                      "compaction resistance; Janosi-Hanamoto shear summed along the contact over samples (400) gives "
                      "thrust at each slip in slips, and drawbar pull is thrust less compaction and grade resistance. "
                      "path [x0, y0, x1, y1] lays the ruts of one pass (two tracks gauge_m apart, three widths by default) "
                      "into out/hfield.bin, out/hfield.png and out/hfield.xml at cell_m (0.05), for physics.compose or "
                      "points.grid's scenes. Measures: contact_pressure_kpa, sinkage_m, compaction_resistance_n, "
                      "grade_resistance_n, thrust_n and drawbar_pull_n a slip, peak_pull_n, peak_pull_slip, "
                      "pull_coefficient, mobile and closed_form_error; verdict pass needs finite, the summed thrust within "
                      "tolerance (0.01) of the closed form and sinkage under clearance_m (0.3). Steady state on uniform "
                      "pressure: no grousers, no multipass hardening, no bulldozing.")),
    cpu_row("fit.actuator", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=900, default_wall=120, max_files=room(2),
            command=_ops_tools("fit_actuator_command"), declared=("out/fit.json", "out/rows.npz", "out/measures.json",
                                                                 "out/report.json", "out/"),
            params=_FIT_ACTUATOR,
            est=estimate(2.0, "call", "design estimate: one Nelder-Mead step replays every training log"),
            guidance=("Fits an actuator to several logs at once, beside physics.fit (which fits a whole model's "
                      "parameters). logs is a render.actuator_logs.v1 .json: logs [{t, u (command), q (measured joint), "
                      "v0}], a model {kind servo (torque = kp (u delayed - q) - kd v) or torque (torque = gain x u "
                      "delayed), and each of gain, kp, kd, delay_s, inertia, damping, friction, limit either a number "
                      "held or {\"bounds\": [low, high]} fitted}, and couplings [{joint, follows}] fitted by least "
                      "squares from logs carrying joints {name: samples} (a tendon finger's distal joint following the "
                      "middle one). The command is read delay_s earlier; the joint moves under the torque, clipped at "
                      "limit, less viscous and Coulomb friction, at substeps (2) a sample. Nelder-Mead runs from three "
                      "starts for up to max_evals (400) replays (log-spaced when bounds span 100 times); holdout lists "
                      "log indices scored apart. Measures: evals, fitted, train_rms, holdout_rms, log_rms and couplings "
                      "(ratio, offset, rms); verdict pass needs train_rms within tolerance (0.02, units of q), held-out "
                      "logs within twice it and couplings within it. Writes out/fit.json (the model to carry into "
                      "physics.run's actuators), the modelled and logged joints in out/rows.npz, out/measures.json and "
                      "out/report.json. With inertia held, gains read per unit of that inertia.")),
    cpu_row("ik.coupled", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(2),
            command=_ops_tools("ik_coupled_command"), declared=("out/references.json", "out/rows.npz", "out/measures.json",
                                                               "out/report.json", "out/"),
            params=_IK_COUPLED,
            est=estimate(1.0, "call", "design estimate: a few damped least-squares steps a target sample"),
            guidance=("Inverse kinematics for coupled joints and closed loops: tendon fingers whose distal joint follows "
                      "the middle one, linkage legs, parallel grippers. assembly is assembly.mjcf's render.assembly.v1 "
                      ".json with targets [{part, point (a world point on the part at the CAD pose), target [x, y, z] or "
                      "path [[t, x, y, z]]}]. Only independent joints are solved (coupled joints follow their reference "
                      "exactly), within joint ranges, with the loops held closed at loop_weight (30); hold lists joints "
                      "kept at the CAD pose. Damped least squares (damping 1e-4, iterations 100) runs at each path "
                      "time from the last answer. Measures: targets, samples, max_error_m, reached_share, "
                      "coupling_error, free_joints, at_limit_end; verdict pass needs every sample within tolerance_m "
                      "(0.001) and couplings exact. Writes out/references.json (render.joint_refs.v1: times and each "
                      "joint's angles, the references for physics.control or a scripted grip), out/rows.npz, "
                      "out/measures.json and out/report.json. Position targets only: no orientation goal, no collision "
                      "avoidance (plan.motion plans around obstacles).")),
    cpu_row("tactile.patch", model_output=NO_MODEL, image_label=("mediasim", "v1"), state=DERIVED, wall=600, default_wall=120, max_files=room(1),
            command=_ops_tools("tactile_patch_command"), declared=_SIM_OUTPUTS, params=_TACTILE_PATCH,
            est=estimate(1.0, "call", "design estimate: one erf a contact and an axis a sample; milliseconds for a "
                         "16 x 16 pad over a thousand samples"),
            guidance=("Turns contact forces into a tactile pad's pressure image: each contact's normal force spreads "
                      "through an elastomer layer as a Gaussian as wide as 0.6 of thickness_m (0.002) and is "
                      "integrated over each taxel exactly, then latency_s shifts it, noise_n adds seeded noise and "
                      "saturation_n clips it. contacts is a render.contacts.v1 .json: {\"t\": [s, ...], \"frames\": "
                      "[[{\"p\": [x, y] m in the pad's plane, centred, \"f\": newtons}], ...]}, made by a script from "
                      "physics.run's contacts or by hand. rows and cols (16 each, at most 4,096 taxels) at pitch_m "
                      "(0.002). Measures: force_error_max (the clean image's sum against the applied force), "
                      "cop_error_max_m (its centre of pressure against the contacts'), saturated_share, peak_n; "
                      "verdict pass needs finite, force conserved within force_tolerance (0.02) and the centre of "
                      "pressure within one pitch. Writes out/rows.npz (taxels as sensed and clean, applied force), "
                      "out/measures.json and out/report.json. Repeats to the bit. A layer model, not a finite-element "
                      "skin: shear and slip are not sensed.")),
    # 3D liquid with containers that move it (worker/sph_fluid.py on SPlisHSPlasH, every core)
    cpu_row("fluid.sph", model_output=NO_MODEL, image_label=("fluidsph", "v1"), state=DERIVED, wall=3600, default_wall=900, max_files=24,
            command=_ops_tools("fluid_sph_command"),
            declared=("out/particles.npz", "out/measures.json", "out/report.json", "out/bodies/"), params=_FLUID_SPH,
            est=estimate(35.0, "call", "estimate from hosted runs of 21 Dec 2026: a 200 ml pour of 1.8 s at radius 0.003 (1,006 "
                         "particles) took 30 s and a robot's 2 s pour 37 s, each on 3 threads; a still cup 2 s"),
            guidance=("Simulates 3D liquid on CPU: pour, fill, spill and slosh, with the millilitres accounted for. Its engine "
                      "is SPlisHSPlasH 3.0.0 (MIT), divergence-free SPH on up to 16 threads. scene is a "
                      "render.fluid_scene.v1 .json in metres, z up: {\"domain\": [x0, y0, z0, x1, y1, z1] (a floor and "
                      "walls), \"bodies\": [{\"name\", \"shape\": cup or bowl (inner radius, inner height, wall), tray "
                      "(inner size [x, y, z], wall), box (a solid, size) or mesh (a triangulated .obj or .stl input), "
                      "\"pos\", \"euler_deg\" or \"quat\" [w, x, y, z], \"path\": [{\"t\", \"pos\", \"euler_deg\"}], "
                      "\"pivot\"}] (at most 15; a shape's origin is its bottom centre; a path moves it, turning about "
                      "pivot, so put pivot on a jug's lip to pour), \"fluid\": [{\"in\": a cup, bowl or tray, "
                      "\"volume_ml\" or \"level\"} or {\"box\": [6]} or {\"cylinder\": [x, y, z, r, h]}], \"inflow\": "
                      "[{\"pos\", \"direction\", \"radius\", \"speed\", \"start\", \"stop\"}]}. A robot's container: name "
                      "the model's body in bodies[].body (its pos is then the place in that body) and send trace (rows.npz "
                      "of physics.run, or any .npz with t and qpos), model (the .xml that made it) and row; the coupling is "
                      "one way, so the liquid's weight does not push the robot. material water, milk, oil, syrup or honey "
                      "sets density and kinematic viscosity (m2/s); a thin one runs at 1e-4, 1e-5 at walls, at every size, because what "
                      "calms real water is smaller than a particle. The least one was fitted to a measured falling water column "
                      "(within 7 % from 1.3 to 3 mm; a fit, no proof). density and viscosity override, as given. surface_tension (N/m, off) holds a thin "
                      "thread together, at 4 or more particles across. box and cylinder take volume_ml too. radius is a "
                      "particle's (0.003): a cup needs 10 or more particles across, at most 400,000 in all. seconds and "
                      "fps (30) set the samples. Measures: container_ml and container_fraction, spilled, airborne, "
                      "inflow_ml, level_m (upright containers), density_error_mean; verdict pass needs finite, nothing "
                      "outside the domain and squeezing at most density_tolerance (0.02). A run that blows apart is refused "
                      "UNSTABLE. Writes out/particles.npz (t, positions [sample, particle, 3] for liquid.surface with "
                      "radius 3 particle radii and cell one, container_ml a sample, container poses), out/bodies/<name>.obj, "
                      "out/measures.json and out/report.json. At radius 0.003 levels came within 1.5 % "
                      "of exact in a cup, 1 % in a bowl and 8 % in a shallow tray. Where a stream lands is steadier than the share it "
                      "leaves: a spouted jug emptied in 2 s landed 72 to 76 mm out at every radius from 0.003 to 0.001, 2 to 6 mm outside the "
                      "bowl's rim, so its share never settled: 33.2, 27.8, 27.8, 25.6, 23.4, 21.8 %. Poured calmly, 18 mm inside (two spreads of "
                      "the stream), it left 98.8 % at 0.0025 and 0.0018. Quote a share only then, after a second radius. An "
                      "inflow is whole particles across: it gave 12 % under pi r2 v t at 4 across and 49 % over at 3, so read inflow_ml and set stop by it. No air: "
                      "a glug, a meniscus or a drip under a few particles is not resolved.")),
    # soft food, dough and grains in 3D, pressed, cut and poured (worker/soft_solid.py, a numba kernel on every core)
    cpu_row("softbody.mpm", model_output=NO_MODEL, image_label=("softmpm", "v1"), state=DERIVED, wall=3600, default_wall=900, max_files=24,
            command=_ops_tools("softbody_mpm_command"),
            declared=("out/particles.npz", "out/measures.json", "out/report.json", "out/tools/"), params=_SOFT_MPM,
            est=estimate(70.0, "call", "estimate from hosted runs of 21 Dec 2026 on 4 threads: 14,320 particles of dough pressed "
                         "for 1 s took 65 s, 12,500 of jelly 37 s, 15 s of each compiling the kernel; 11,600 grains poured "
                         "for 1.8 s took 64 to 105 s (22 Dec)"),
            guidance=("Simulates soft food, dough and grains in 3D on CPU: press, squeeze, cut, drop and pour, with volume, "
                      "shape and tool force measured. Its engines are our own, on numba and up to 16 threads: the material point method "
                      "(MLS-MPM) for food, rolling and rubbing spheres (discrete elements) for grains. scene is a render.soft_scene.v1 .json in metres, z up: {\"domain\": [x0, y0, z0, x1, y1, z1] "
                      "(a floor and walls), \"objects\": [{\"name\", \"material\", \"shape\": box (size), sphere (radius), "
                      "cylinder (radius, height), mesh (a closed .obj or .stl input) or stream (radius, speed down, start, "
                      "stop: a pour), \"pos\" (the bottom centre), \"euler_deg\", \"velocity\"}] (at most 8), \"tools\": "
                      "[{\"name\", \"shape\": box, sphere, cylinder, cup or tray, \"pos\", \"path\": [{\"t\", \"pos\", "
                      "\"euler_deg\"}], \"pivot\", \"friction\", \"cuts\"}] (at most 16)}. material jelly or rubber springs "
                      "back; dough, butter, fruit and clay keep the shape they are pressed into above yield_stress; sand, "
                      "rice and sugar are grains, half a cell across and far bigger than real ones, and friction_deg (18 to 39.5) is the slope a "
                      "poured heap of them rests at: sand 33.9, sugar 31.7 and rice 28.0, as measured heaps do (arXiv 2112.05264); 12 pours "
                      "of two rates and two seeds came within 2.1 degrees. seed moves the grains a hair, so repeat a heap over a few. Grains "
                      "share a scene only with grains, and take density and friction_deg. young, poisson, density, yield_stress and friction_deg "
                      "override a preset; the presets are typical starting values, not a measurement of your food. A knife is "
                      "a box of [thickness, length, height] with cuts true: once its edge has passed through a piece, the two "
                      "sides are two pieces that press on each other and never rejoin. A gripper is two boxes. A robot's "
                      "tool: name the model's body in tools[].body and send trace (rows.npz of physics.run), model and row; one "
                      "way, the material does not push the robot, and tool_force says how hard it would. cell (0.005 m) is the "
                      "grid: an object wants 6 or more cells across, a tool is never thinner than 1.5. Measures an object: "
                      "volume_ratio, height at start, least and end, recovery (1 springs back whole, 0 keeps the dent), "
                      "pieces_ml, repose_deg (a heap of grains on the floor); and cuts, tool_force_max_n, settled. verdict pass "
                      "needs finite, inside the domain and volume within volume_tolerance (0.03). Writes out/particles.npz (t, "
                      "positions [sample, particle, 3], object, piece, height_m, tool poses and forces) for liquid.surface or "
                      "a point render, out/tools/<name>.obj, out/measures.json and out/report.json. Repeats to the bit. The "
                      "force to cut is not predicted; stickiness, heat and cooking are not modelled.")),

    # -- cinematic sound and electronic music (worker/sound_music.py, in the tool interpreter with numpy and scipy;
    # FluidSynth, sfizz_render and Pd run as programs of their own). Light seats: each reads text or one bounce, holds
    # it in float64 once or twice (a 10 min stereo bounce is about 0.5 GB), and the samplers are single-threaded.
    # Not cacheable for sound.patch, which runs the patch it is sent (Pd can read the clock with [realtime]).
    cpu_row("sound.cues", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=1,
            command=_ops_tools("sound_cues_command"), declared=("out/cues.json",),
            params={"cues": Param("argv"), "tempo": Param("input"), "events": Param("input"),
                    "duration_s": Param("float", minimum=0.1, maximum=36000)},
            est=estimate(0.5, "call", "design estimate: a few hundred JSON files read in Python"),
            guidance=("Resolves a cue sheet on the shared timeline: each cue is a small text file, "
                      "sound/cues/<id>.cue.json, {\"schema\": \"studio.cue.v2\", \"id\", \"kind\": \"music\" | "
                      "\"ambience\" | \"hit\", \"at\": {\"t_s\"} or {\"bar\", \"beat\"} or {\"event\", \"offset_s\"}, "
                      "\"length_s\", \"intent\" (what the sound is for, in words), \"level_db\" (-96 to 12), \"track\", "
                      "\"exclusive\" (default true for music), \"source\" (a region id or an audio path), \"onset\" "
                      "(whether sound.measure should find an onset at its start; default true for hits)}. cues lists the "
                      "cue inputs (default: every input ending .cue.json); tempo is music/tempo.json "
                      "({\"schema\": \"studio.tempo_map.v1\", \"bpm\": [[beat, bpm]], \"meter\": [[beat, \"4/4\"]], \"key\": "
                      "[[beat, \"C major\"]]}, beats as quarter-note beats written \"7/2\"), which places bar and beat "
                      "anchors (bars and beats count from 1; default 120 bpm in 4/4); events is an events.jsonl ({id or "
                      "kind and subject, t_s} a line) that event anchors name. Writes out/cues.json: every cue's start "
                      "and end in seconds, and problems: an anchor that resolves to nothing, two cues with one id, a cue "
                      "outside duration_s, and two cues on one track that overlap when either is exclusive (a conflict to "
                      "settle by a 200 to 500 ms crossfade or a hard cut, never silently). pass is true when there are "
                      "none. One cue a file is the merge unit, so two sessions add cues without touching each other's.")),
    cpu_row("score.from_cuts", model_output=NO_MODEL, image_label=("scorecuts", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=3,
            machines=CPU_ONLY, command=_ops_tools("score_from_cuts_command"),
            declared=("out/tempo.json", "out/score.json", "out/metrics.json"),
            params={"cues": Param("argv"), "hits": Param("numbers", required=True, minimum=0, maximum=10_000_000,
                                                         max_items=500),
                    "fps": Param("float", required=True, minimum=1, maximum=240), "tempo": Param("input"),
                    "previous": Param("input"), "events": Param("input"), "bpm": Param("float", minimum=20, maximum=300),
                    "bpm_min": Param("float", minimum=20, maximum=300), "bpm_max": Param("float", minimum=20, maximum=300),
                    "grid": Param("enum", choices=("1", "1/2", "1/4")),
                    "tolerance_frames": Param("float", minimum=0.05, maximum=4),
                    "max_change_pct": Param("float", minimum=0, maximum=100)},
            est=estimate(1, "call", "design estimate: arithmetic over at most 500 hits and a few hundred cue files, "
                         "with a base-tempo search of 600 steps"),
            guidance=("Solves the music's tempo from the cut, so the score follows the edit: hits lists the cut's hard-hit "
                      "frames (cuts and impacts the music must land on) at fps, and the cue inputs (studio.cue.v2, as "
                      "for sound.cues; default every .cue.json) are placed on the result. The tempo holds one base bpm "
                      "(params.bpm; else the previous solution's; else the one from bpm_min to bpm_max, default 80 to "
                      "140, that needs the fewest corrections) and changes only in a segment whose hit would otherwise "
                      "miss its beat by more than tolerance_frames (default 0.5): that segment alone takes the tempo that "
                      "lands the hit exactly on a whole number of grid steps (grid 1, 1/2 or 1/4 of a beat), and the "
                      "base resumes after it. Hit k (1 first, in time order) is the event hit:k a cue can anchor to "
                      "({\"at\": {\"event\": \"hit:3\"}}); tempo keeps its meter and key. After a re-cut, send the "
                      "earlier out/score.json as previous: the base stays, segments the edit did not touch keep their "
                      "tempo, and each cue is marked render (new, its text changed, or, for a music cue, the tempo under "
                      "its span changed), shift (only its start moved: move the existing render) or keep. Writes "
                      "out/tempo.json (studio.tempo_map.v1, for sound.cues, music.midi and music.render), out/score.json "
                      "(studio.score_from_cuts.v1: each hit's beat and its error in frames, the segments, every cue's "
                      "start, end and change, and both cut hashes) and out/metrics.json: blockers every hit within "
                      "tolerance of its beat and every cue anchor resolved; a warning when a segment's tempo moves "
                      "more than max_change_pct (default 8) from the base. Arithmetic only, on a CPU.")),
    cpu_row("music.midi", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=2,
            command=_ops_tools("music_midi_command"), declared=("out/score.mid", "out/regions.json"),
            params={"regions": Param("argv"), "tempo": Param("input")},
            est=estimate(0.5, "call", "design estimate: a few hundred regions compiled in Python"),
            guidance=("Compiles MIDI regions to one Standard MIDI File and checks them, with no audio. A region is "
                      "music/regions/<id>.region.json: {\"schema\": \"studio.midi_region.v1\", \"id\", \"track\", "
                      "\"channel\" (0 to 15), \"start_beat\", \"length_beats\", \"instrument\" (gm:<program>, "
                      "sf:<.sf2 or .sf3 input>, sfz:<.sfz input> or lib:<an image instrument>), \"program\", "
                      "\"notes\": {note_id: {\"pitch\", \"start\", \"dur\", \"vel\"}}, \"cc\": {lane_id: {\"cc\", "
                      "\"points\": [[beat, value]], \"step\": \"ramp\" | \"hold\"}}, \"bend\": {lane_id: {\"points\"}}}. "
                      "Beats are quarter-note beats as integers or rational strings (\"1/3\", \"7/2\"); a note's and a "
                      "lane's beats count from the region's start. Notes and lanes are keyed by ids that never change: "
                      "give each new note a new id and keep an edited note's id, so two sessions editing different "
                      "notes merge without a conflict (a note edited on both sides, or new notes from both sides in one "
                      "bar, goes to a merge session). regions lists the region inputs (default: every input ending "
                      ".region.json); tempo is music/tempo.json as sound.cues reads it. Writes out/score.mid (format 1, "
                      "960 ticks a beat, a tempo track then a track per region in id order, CC ramps written every 64th "
                      "note where the value changes) and out/regions.json: each region's time in seconds, notes and "
                      "pitch range, its lanes' largest CC step, and problems (a note or lane outside its region, a CC "
                      "step above 16, a zipper). The .mid is derived: rebuild it, never merge or edit it.")),
    cpu_row("music.render", model_output=NO_MODEL, image_label=("surge", "1-3-4"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=19,
            command=_ops_tools("music_render_command"),
            declared=("out/render.wav", "out/score.mid", "out/report.json", "out/stems/"),
            params={"regions": Param("argv"), "tempo": Param("input"),
                    "rate": Param("enum", choices=(44100, 48000, 96000)),
                    "tail_s": Param("float", minimum=0, maximum=30), "gain_db": Param("float", minimum=-48, maximum=12)},
            est=estimate(0.5, "output_second", "design estimate: sfizz and FluidSynth render many times faster than "
                         "real time on one core"),
            guidance=("Renders MIDI regions (music.midi's text) to audio: one stem per instrument, then the stems "
                      "summed. instrument gm:<program> plays General MIDI with FluidSynth (LGPL-2.1, its own program) "
                      "and MuseScore General (MIT: audio made with it carries that soundfont's licence notice in its "
                      "credits); sf:<input> plays a .sf2 or .sf3 input with FluidSynth at the region's program; "
                      "sfz:<input> plays an SFZ input with sfizz (BSD-2), its samples sent as inputs at the "
                      "paths the SFZ names; surge:<input>.surge.json plays Surge XT (GPL-3.0, its own program) from "
                      "a patch you write as {params: {\"scene/0/osc/0/type\": 2, ...}}: paths through Surge's patch "
                      "tree from the init patch, values in each parameter's own units and range (a bad path or value "
                      "is refused by name); lib:<name> plays one of the image's open instruments with sfizz (CC0, from "
                      "the Versilian Community Sample Library; an unknown name is refused with the list). Stems are dry: "
                      "FluidSynth's reverb and chorus are off, and space is the mix's work. rate 48000 (default), 44100 "
                      "or 96000; tail_s (default 2) of release after the last region; gain_db on the sum. Writes "
                      "out/render.wav (32-bit float stereo), out/stems/<instrument>.wav, out/score.mid and "
                      "out/report.json with each stem's engine, regions and sha256 and the compile report. At most 16 "
                      "instruments a call. Check the render with sound.measure, and render twice and compare (its "
                      "reference) when a result must be reproducible.")),
    # A song read for cutting: where the beats and bars fall, and where its sections change. librosa, no trained weights.
    cpu_row("music.beats", model_output=NO_MODEL, image_label=("musicread", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=180, max_files=2, command=_ops_tools("music_beats_command"),
            declared=("out/beats.json", "out/click.wav"),
            params={"audio": Param("input", required=True), "fps": Param("float", minimum=1, maximum=240),
                    "beats_per_bar": Param("int", minimum=2, maximum=12),
                    "bpm_hint": Param("float", minimum=30, maximum=300)},
            est=estimate(0.1, "input_second", "design estimate, not a live call: one onset pass and librosa's beat "
                         "tracker, plus about 10 s on a machine's first call while numba compiles"),
            guidance=("Reads the beat grid of a song (any audio or video input) with librosa's beat tracker (ISC), on "
                      "CPU with no trained weights. Writes out/beats.json: tempo_bpm_median, beats (each t_s, bar, "
                      "beat_in_bar, strength, and frame at fps when fps is given), downbeats (the t_s of each bar's "
                      "first beat) and tempo_curve (the tempo around each beat); and out/click.wav, a click on every "
                      "beat, higher on a bar's first, to lay under the song and hear the grid. beats_per_bar defaults "
                      "to 4. librosa hears no bar lines: the bar's first beat is the phase whose beats are loudest, "
                      "and beats.json says downbeats_estimated true, so check bar 1 against the click before cutting "
                      "on bars. bpm_hint (default 120) is where the tempo search starts: give it when the answer is "
                      "double or half the song's tempo. The call fails, naming why, when fewer than 8 beats are found "
                      "in more than 10 s or when more than a fifth of neighbouring beat intervals differ by over 40 "
                      "percent (free time or a tempo change: cut the song into parts). Cut pictures on beats with "
                      "frame; give beats.json to music.sections to put section boundaries on bar lines.")),
    cpu_row("music.sections", model_output=NO_MODEL, image_label=("musicread", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=180, max_files=1, command=_ops_tools("music_sections_command"),
            declared=("out/sections.json",),
            params={"audio": Param("input", required=True), "beats": Param("input"),
                    "sections": Param("int", minimum=2, maximum=24),
                    "min_section_s": Param("float", minimum=1, maximum=120)},
            est=estimate(0.1, "input_second", "design estimate, not a live call: chroma and MFCC frames and one "
                         "agglomerative clustering, plus about 10 s on a machine's first call while numba compiles"),
            guidance=("Divides a song (any audio or video input) into sections with librosa's agglomerative "
                      "segmentation (ISC) over chroma and MFCC, on CPU with no trained weights. Writes "
                      "out/sections.json: sections (each start_s, end_s and a label letter) and form, the letters in "
                      "order (ABAB): sections that share a letter sound alike, by their pooled harmony and timbre. "
                      "beats names music.beats's out/beats.json: boundaries then fall on its bar lines and each "
                      "section carries bar_start. sections asks for that many (default one for about every 25 s, 2 "
                      "to 12); a boundary closer than min_section_s (default 8) to the one before is dropped. The "
                      "letters say what repeats, not what a part is: nothing here names a verse or a chorus. The "
                      "call fails when a song over 60 s gives no boundary.")),
    cpu_row("sound.patch", model_output=NO_MODEL, state=DERIVED, seats=1, wall=1800, default_wall=300, max_files=2,
            command=_ops_tools("sound_patch_command"), declared=("out/patch.wav", "out/report.json"),
            params={"patch": Param("input", required=True), "score": Param("input"),
                    "seconds": Param("float", minimum=0.1, maximum=1200),
                    "rate": Param("enum", choices=(44100, 48000, 96000))},
            est=estimate(0.2, "output_second", "design estimate: Pd in batch mode runs faster than real time"),
            guidance=("Runs a Pure Data vanilla patch (BSD-3, its own program) in batch mode, faster than real time and "
                      "with no sound card, for synthesis as text: oscillators, envelopes, noise, granular and FM voices. "
                      "patch is the .pd input. Before its first tick the patch receives [r render-out] (the file to "
                      "write, out/patch.wav), [r render-seconds] (seconds, default 10), [r render-rate] (rate, default "
                      "48000) and, when score names a .mid input, [r render-midi] (its path, for [seq]). The patch must "
                      "send \"; pd dsp 1\", write the file with [writesf~] (open, start, then stop after the length) and "
                      "end the run with [; pd quit(; one that never quits runs to the wall. Writes out/patch.wav and "
                      "out/report.json (rate, seconds, channels, sha256). Pd vanilla only: no externals. A patch that "
                      "uses [random] gives the same sound each run; one that reads [realtime] does not, so this op is "
                      "never answered from the cache.")),
    cpu_row("sound.resample", model_output=NO_MODEL, state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=67,
            command=_ops_tools("sound_resample_command"),
            **_files(("out/resampled.wav", "out/instrument.sfz", "out/slices.json", "out/slices/"),
                     {"out/instrument.sfz": lambda p: p.get("slice") != "none"}),
            params={"audio": Param("input", required=True), "start_s": Param("float", minimum=0),
                    "end_s": Param("float", minimum=0), "rate": Param("float", minimum=0.25, maximum=4),
                    "semitones": Param("float", minimum=-24, maximum=24),
                    "stretch": Param("float", minimum=0.25, maximum=4), "reverse": Param("bool"),
                    "gain_db": Param("float", minimum=-48, maximum=24),
                    "slice": Param("enum", choices=("transients", "grid", "none")),
                    "sensitivity": Param("float", minimum=1, maximum=10),
                    "grid_beats": Param("enum", choices=("1/4", "1/3", "1/2", "1", "2", "4")),
                    "bpm": Param("float", minimum=20, maximum=400),
                    "slices_max": Param("int", minimum=1, maximum=64), "root_key": Param("int", minimum=0, maximum=127)},
            est=estimate(0.1, "input_second", "design estimate: FFmpeg's resampler and a numpy spectral-flux pass"),
            guidance=("The electronic-music resampling loop on one bounce (a music.render or sound.patch output, or "
                      "any audio): trim [start_s, end_s]; varispeed it as a sampler does, pitch and time together, by "
                      "rate (2 is an octave up and half as long) or semitones; stretch its time alone (FFmpeg's atempo, "
                      "2 is twice as long); reverse; gain_db. Then slice it: transients (default; spectral flux, "
                      "sensitivity 1.5, higher finds fewer), grid (every grid_beats at bpm) or none. Each cut moves to "
                      "the nearest zero crossing within 2 ms and each slice fades out over its last 2 ms, so slices "
                      "play without clicks. Writes out/resampled.wav, out/slices/000.wav on (at most slices_max, "
                      "default 64), out/instrument.sfz (slice k on key root_key + k, default 36, one-shot) and "
                      "out/slices.json: the steps, the expected and actual length (duration_error_ms) and each slice's "
                      "times, key and sha256. Send instrument.sfz with its slices to music.render as sfz:<path> to "
                      "play the chops from a region.")),
    cpu_row("sound.measure", model_output=NO_MODEL, state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
            command=_ops_tools("sound_measure_command"), declared=("out/metrics.json",),
            params={"audio": Param("input", required=True), "cues": Param("input"), "reference": Param("input"),
                    "fps": Param("float", minimum=1, maximum=240), "tolerance_frames": Param("float", minimum=0, maximum=48),
                    "target_lufs": Param("float", minimum=-70, maximum=0), "tolerance_lu": Param("float", minimum=0, maximum=20),
                    "max_true_peak_dbtp": Param("float", minimum=-20, maximum=3),
                    "silence_dbfs": Param("float", minimum=-120, maximum=-20), "max_gap_s": Param("float", minimum=0, maximum=600),
                    "sensitivity": Param("float", minimum=1, maximum=10), "null_dbfs": Param("float", minimum=-200, maximum=0),
                    "bpm": Param("float", minimum=20, maximum=400), "key": Param("enum", choices=_MUSIC_KEYS),
                    "beat_offset_s": Param("float", minimum=0), "grid_division": Param("enum", choices=(1, 2, 3, 4, 6, 8)),
                    "beat_tolerance_ms": Param("float", minimum=1, maximum=200),
                    "min_on_grid": Param("float", minimum=0, maximum=1),
                    "tempo_tolerance_pct": Param("float", minimum=0.1, maximum=20),
                    "balance": Param("enum", choices=("music", "bed", "dialogue", "ambience")),
                    "max_repetition": Param("float", minimum=0, maximum=1), "music_cue": Param("id")},
            est=estimate(0.05, "input_second", "design estimate: a K-weighting filter, a 4x oversampled peak and one "
                         "spectral-flux pass in numpy and scipy"),
            guidance=("Checks one render (any audio or video input; WAV read directly) and writes out/metrics.json, a "
                      "studio.report.v1 envelope like the measure.* ops': checks with an id, blocker or warning, "
                      "status, value, limit and where (time spans), a verdict that fails when any blocker fails, and a "
                      "score from 0 to 1. Blockers: true_peak_dbtp, the 4x oversampled true peak at or below "
                      "max_true_peak_dbtp (default -1); clipping_samples, none at or above 0.999 full scale; "
                      "silent_throughout, something above silence_dbfs (default -60); cue_onsets_on_time, given cues "
                      "(sound.cues's out/cues.json), a detected onset within tolerance_frames (default 1) at fps "
                      "(default 24) of each cue with onset true (with music_cue, only the cues on that cue's track, since "
                      "the render is that track alone), each miss located at its frame; determinism_null_dbfs, "
                      "given reference (the same render made again), the largest sample difference at or below "
                      "null_dbfs (default -120). Warnings: loudness_integrated_lufs, ITU-R BS.1770-4 gated, within "
                      "tolerance_lu (default 1) of target_lufs; longest_gap_s at or below max_gap_s. A check with "
                      "nothing to compare is not_applicable. readings holds sample peak, lead and tail silence, and "
                      "the rest; onsets_s and cues list the onsets found and each cue's offset in frames. Music lanes, "
                      "asked for by music_cue (a cue of the sheet, whose bpm and key it reads) or by any of their "
                      "params: blockers tempo_bpm (the beat heard, autocorrelated from the onsets, within "
                      "tempo_tolerance_pct, default 2, of bpm; half or double time passes with a reason) and key "
                      "(Krumhansl-Kessler profiles over the chroma, one of the 24 keys written like \"A minor\"; the "
                      "relative key passes with a reason); warnings onsets_on_beat_grid (the share of onsets within "
                      "beat_tolerance_ms, default 35, of the 1/grid_division beat grid, default 4, from the cue's start, "
                      "beat_offset_s or the best phase; at least min_on_grid, default 0.8, misses located), "
                      "spectral_balance_db (each of six bands' share of the energy against the balance profile's "
                      "range: music, bed for music under dialogue, dialogue or ambience; starting ranges, to be tuned "
                      "by ear) and repetition_share (the share of the piece that copies an earlier stretch at least 4 s "
                      "back, at most max_repetition, default 0.8 with a music cue). readings.music holds the estimates.")),
    # -- chemistry on CPU: molecules built, relaxed and moved, or a chemistry script, then graded (worker/chem_run.py) --
    cpu_row("chem.run", model_output=NO_MODEL, image_label=("chem", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=56, user_sized=True,
            command=_ops_tools("chem_run_command"), declared=("out/result.json", "out/report.json", "out/"),
            params=_CHEM_RUN,
            est=estimate(30.0, "call", "design estimate: ETKDG and MMFF94 take milliseconds for a small molecule; "
                         "GFN2-xTB takes about a second a step for a few hundred atoms on 16 vCPU"),
            guidance=("Chemistry on CPU, in an interpreter with RDKit, SELFIES, ASE, tblite (GFN2-xTB), PySCF, "
                      "Cantera and pymatgen. Molecules by name: smiles or selfies (a list of 1 to 16 strings, one row "
                      "each, ids r0, r1...) or structure (.sdf, .mol, .xyz, .extxyz or .pdb). RDKit builds each with "
                      "hydrogens, ETKDGv3 embeds conformers (default 1) from seed (default 0) and MMFF94 keeps the "
                      "lowest; then engine mmff (default, RDKit's MMFF94), uff or xtb (GFN2-xTB through tblite; amd64 "
                      "images only) relaxes it with ASE's BFGS to fmax (eV/Angstrom, default 0.05) in at most "
                      "max_steps (default 500), unless optimize is false; md_steps (default 0) of molecular dynamics "
                      "follow at temperature_k (default 300) and timestep_fs (default 0.5): Langevin with "
                      "friction_per_ps (default 1), or NVE velocity Verlet when it is 0, a frame every stride steps "
                      "(default md_steps/100). charge overrides the molecule's formal charge. At most 2,000 atoms a "
                      "row (500 on xtb). Each row writes out/<id>/molecule.sdf (the final geometry), "
                      "out/<id>/relax.extxyz (every optimiser step: step, e_pot_ev, fmax, charge) and "
                      "out/<id>/traj.extxyz (frame n is MD step n x stride: t_fs, e_pot_ev, e_kin_ev, temperature_k, "
                      "target_k, ensemble, charge); Angstrom and eV. Or script: a .py the call brings, run in the same "
                      "interpreter beside the call's inputs, with random and NumPy seeded from seed and RENDER_SEED "
                      "set, for PySCF, Cantera, pymatgen or any ASE calculator above; it must write out/result.json, a "
                      "JSON object (chem.measure reads converged, scf_converged, fmax, energy_ev and charge from it), "
                      "and may write out/traj.extxyz and other files under out/. Both write out/result.json and "
                      "out/report.json (mode, engine, seed, library versions, each output's sha256, each trajectory's "
                      "frames and atoms). Grade the run with chem.measure; render a traj.extxyz as frames with "
                      "Blender or a 3Dmol.js page (render-box-chemistry).")),
    cpu_row("chem.measure", model_output=NO_MODEL, image_label=("chem", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=2,
            command=_ops_tools("chem_measure_command"), declared=("out/metrics.json",), params=_CHEM_MEASURE,
            est=estimate(5.0, "call", "design estimate: RDKit's bond perception and sanitising, PoseBusters' mol "
                         "checks and a distance pass over at most 2,000 frames"),
            guidance=("Grades a chemistry run and writes out/metrics.json, a studio.report.v1 envelope like the "
                      "measure.* ops', each failed check carrying a named code. Inputs: structure (.sdf, .mol, .xyz, "
                      ".extxyz, .pdb, .cif or .vasp), trajectory (.extxyz or .xyz, or .dcd with topology, its .pdb; "
                      "at most 2,000 frames are read, evenly spaced), reference (a structure to compare with), "
                      "result (chem.run's or a script's out/result.json; row names the row of a molecules run). "
                      "Blockers: sanitize (VALENCE_INVALID; RDKit, bonds found from the geometry at charge when the "
                      "file has none), posebusters.<test> (GEOMETRY_IMPLAUSIBLE; PoseBusters' mol checks: bond lengths "
                      "and angles, ring and double-bond flatness, internal clash, internal energy), "
                      "elements_conserved (ELEMENTS_NOT_CONSERVED, every frame), charge_conserved "
                      "(CHARGE_NOT_CONSERVED), finite (DIVERGED), no_atom_clash (ATOM_CLASH: no two atoms closer than "
                      "min_distance_a, default 0.5), converged (NOT_CONVERGED: the result's flags and the last "
                      "optimiser frame's fmax at most fmax, default 0.05), energy_drift (ENERGY_DRIFT: NVE frames' "
                      "total energy within max_drift_ev_per_atom, default 0.01), reference_rmsd "
                      "(REFERENCE_RMSD_HIGH: spyrmsd's symmetry-corrected heavy-atom RMSD at most max_rmsd_a, default "
                      "2), frame_rmsd (RMSD_HIGH, given max_frame_rmsd_a: MDAnalysis' superposed RMSD of each frame "
                      "to the first), and for crystals structure_match (STRUCTURE_MISMATCH, pymatgen's "
                      "StructureMatcher against reference) and spacegroup (SPACEGROUP_MISMATCH, given spacegroup). "
                      "Warnings: inchi_roundtrip, bonds_kept (BONDS_CHANGED between the first and last frame), "
                      "energy_monotonic (ENERGY_ROSE: an optimiser step rose more than energy_rise_ev, default "
                      "0.01), temperature (TEMPERATURE_OFF: the MD mean after the first fifth within "
                      "temperature_tolerance_k, default 50, of its target) and oxidation_balanced "
                      "(CHARGE_UNBALANCED). A check with nothing to read is not_applicable with its reason. readings "
                      "holds the formula, the closest approach, the energies, the RMSD series and the space group.")),
    # -- molecules and fluids: rows of one system stepped at once on a GPU (worker/chem.py, worker/particles.py) ------
    # 12 Dec 2026 GPU image, chem_mace.said.sizing. Eight rows of 1,008 copper atoms for 50 MACE steps
    # used 82,405 MiB on a G4. Seven of its 11.7 GiB slots leave just 1.4 GiB of margin. Reserve all eight
    # for this op and leave the driver reserve untouched. The L4 ran out of memory at 22,514 MiB.
    cpu_row("chem.batch", model_output=MODEL_DATA, image_label=("mace", "mpa-0"), state=DERIVED, wall=900, default_wall=300, max_files=room(1), machines=("g4",), vram_gib=90.0,
            command=_ops_tools("chem_batch_command"), declared=_SIM_OUTPUTS, params=_CHEM_BATCH,
            long_job="Ruled 12 Dec 2026: allow full G4 chemistry batches as long jobs with the whole GPU reserved.",
            est=estimate(100.0, "call", "estimate from the 12 Dec 2026 Spot G4 image check. MACE-MPA-0, mace-torch "
                         "0.3.17, torch-sim-atomistic 0.7.0, torch 2.14.1+cu130 and cuEquivariance 0.10.0 took 97.4 s "
                         "for 8 rows of 1,008 copper atoms over 50 steps. Time varies with engine and structure."),
            guidance=("Long job on a whole G4. Plan for minutes. The 8-row MACE image check took 97.4 s and peaked "
                      "at 82,405 MiB. Reduce count if a batch exceeds GPU memory. "
                      "Runs many replicas (rows) of one molecular system at once on a GPU and samples their energies "
                      "and positions. engine openmm (default): OpenMM 8.6.1 on CUDA from a system and a state input, an "
                      "OpenMM System and State saved with openmm.XmlSerializer (build the force field, solvent and box "
                      "first, for example in sandbox.run), a Langevin integrator at temperature_k (300), "
                      "friction_per_ps (1) and timestep_fs (2); each row is its own process, eight at once, which a "
                      "GPU's MPS runs about 3.8 times faster than one after another. deterministic (default true) "
                      "makes the same seed give the same bits; precision single (default), mixed or double. engine "
                      "mace: the MACE-MPA-0 machine-learned potential (MIT) on a structure input ASE reads (.xyz, "
                      ".extxyz, .cif, .pdb, .vasp), NVE at timestep_fs (1) from velocities at temperature_k, every row a "
                      "system of one batch; cueq (default true) uses cuEquivariance's Apache-2.0 layer, 2 to 9 times "
                      "faster; MACE on a GPU does not repeat to the bit. count rows (up to 64); on openmm each row's "
                      "starting velocities use its own seed (seed + row), on mace one generator seeded by seed draws "
                      "them all; steps, and stride samples every stride steps (default "
                      "steps/100). At most 400,000,000 atom steps a call on openmm and 5,000,000 on mace; rows that do "
                      "not fit in GPU memory fail the call PHYSICS_OVERFLOW; a row whose coordinates go to NaN stops "
                      "and is reported diverged. Writes out/rows.npz (row_id, t in ps, potential and kinetic energy as "
                      "[row, sample], positions as [row, sample, atom, xyz], final_positions, final_velocities, "
                      "diverged; kJ/mol and nm for openmm, eV and Angstrom for mace), out/measures.json (energy drift, "
                      "temperature, displacement a row) and out/report.json (state_hash, output_hash, cache). A call "
                      "that compiled kernels writes out/kernel_cache.tar: name it as kernel_cache next time.")),
    cpu_row("particles.batch", model_output=NO_MODEL, image_label=("newton", "1-8-0"), state=DERIVED, wall=900, default_wall=300, max_files=room(1), machines=GPU_MACHINES, vram_gib=8.0,
            command=_ops_tools("particles_batch_command"), declared=_SIM_OUTPUTS, params=_PARTICLES_BATCH,
            est=estimate(10.0, "call", "estimate from G4 measurements of the same engines, 8 Dec 2026, 10,000 "
                         "particles a row: Newton's implicit MPM 2.1 / 2.9 / 6.6 s a simulated second at 1 / 10 / 100 "
                         "rows; Warp SPH 0.02 / 0.04 / 0.33 s a unit of example time; first use compiles kernels"),
            guidance=("Steps many copies (rows) of a block of fluid particles at once on a GPU and samples their "
                      "positions: splashes, pours and dam breaks to choose from or to drive a render. engine mpm "
                      "(default): Newton's implicit MPM (Apache-2.0), water, metres and seconds, z up, a ground plane, "
                      "every row a separate world, dt default 1/120 s, spacing default 0.025 m, voxel_size default "
                      "twice the spacing, viscosity default 0. engine sph: Warp's SPH example kernels (Apache-2.0) in "
                      "the example's own units, y up, in a box, spacing default 0.8. block is the particles a side (three "
                      "counts, default 25 20 20 = 10,000), height lifts the block, velocity (three numbers) starts it "
                      "moving, jitter (0 to 1 of the spacing, default 0.25) and seed shake each row's start so rows "
                      "differ. count rows (up to 256), steps (up to 20,000) and stride (default steps/20). At most "
                      "4,000,000 particles a call. Writes out/rows.npz (row_id, t, positions as [row, sample, particle, "
                      "xyz] float32, final_velocities, diverged), out/measures.json (centre of mass, highest particle, "
                      "spread, share below the floor a row) and out/report.json (state_hash, output_hash, cache). A "
                      "call that compiled kernels writes out/kernel_cache.tar: name it as kernel_cache next time.")),
    # -- designed sounds, foley from contacts and the mix (worker/sound_music.py). Every sound they make is synthesised
    # in code, so it carries no sample licence; a mix's room is an IR the call sends or a synthetic one. Each writes
    # out/metrics.json, the run record's studio.report.v1, with its own blockers.
    cpu_row("sound.design", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=65,
            command=_ops_tools("sound_design_command"), declared=("out/design/", "out/metrics.json"),
            params={"design": Param("input", required=True), "rate": Param("int", minimum=8000, maximum=192000)},
            est=estimate(0.5, "call", "design estimate: modal sums and a 1024-point STFT over a few seconds of noise "
                         "a sound, in numpy"),
            guidance=("Designed sounds made by code, with no samples: a .design.json input {sounds: [{id, kind, ...}]}, "
                      "at most 64. kind impact: a modal hit of a material (wood, metal, glass, stone, plastic, cloth, "
                      "flesh, dirt), with brightness 0 to 1 and pitch_hz to retune it; whoosh: noise in a band that "
                      "sweeps from low_hz up to high_hz and back, loudest at peak_at; riser: a noise band and a sine "
                      "sweeping up from low_hz to high_hz, swelling to the end; boom: a sub that falls from high_hz to "
                      "low_hz over decay_s with a click. Every kind takes length_s and seed (the same seed makes the "
                      "same bytes; another seed, a variation) and peak_dbfs (default -3). Writes out/design/<id>.wav "
                      "(24-bit, rate default 48000) and out/metrics.json: each sound is audible, reaches its peak "
                      "within 0.1 dB and is its length.")),
    cpu_row("foley.events", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=3,
            command=_ops_tools("foley_events_command"), declared=("out/foley.wav", "out/hits.json", "out/metrics.json"),
            params={"events": Param("input", required=True), "map": Param("input", required=True), "row": Param("id"),
                    "rate": Param("int", minimum=8000, maximum=192000),
                    "duration_s": Param("float", minimum=0.1, maximum=900),
                    "fps": Param("float", minimum=1, maximum=240), "tolerance_frames": Param("float", minimum=0, maximum=48)},
            est=estimate(2.0, "call", "design estimate: one designed impact a hit, about 10 ms of numpy each, and one "
                         "spectral-flux pass over the track"),
            guidance=("Foley hits timed by contact events: events is physics.measure's (or physics.run's) "
                      "out/measures.json measured with contacts (row names the row, default the first; sample with "
                      "stride 1 for sound), or {events: [{t, a, b, impulse_ns}]}. map is a .foley.json: materials maps "
                      "a body or geom name, or a glob, to a material (* for the rest); pairs maps a material pair "
                      "\"a+b\" (alphabetical; * wildcards) to {samples: [audio inputs]}, one picked a hit, or "
                      "{design: material}; a pair with no entry gets a designed impact of its two materials. The "
                      "impulse sets the level: gain_db (default -6) + db_per_decade (default 20) x log10(impulse / "
                      "ref_impulse_ns, default 1), at most max_db (default 0); under floor_db (default -45) a contact "
                      "makes no sound, and hits of one pair within min_gap_s (default 0.03) keep the stronger. "
                      "pan_width_m pans by the contact's x. Writes out/foley.wav (24-bit stereo, for mix.build's foley "
                      "lane), out/hits.json and out/metrics.json: every hit that stands out lands within "
                      "tolerance_frames (default 1) at fps (default 24), no clipping, every event mapped, and none "
                      "dropped by the physics run.")),
    cpu_row("mix.build", model_output=NO_MODEL, state=DERIVED, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=8,
            command=_ops_tools("mix_build_command"),
            declared=("out/mix.wav", "out/mix.json", "out/metrics.json", "out/stems/"),
            params={"mix": Param("input", required=True), "reference": Param("input"),
                    "bits": Param("enum", choices=(24, 32))},
            est=estimate(0.02, "input_second", "design estimate: decoding, placing and summing in float32, one FFT "
                         "convolution for the room, a block limiter and an STFT for the masking check"),
            guidance=("Mixes a .mix.json over the timeline's lanes: {profile, lanes: {dialogue, music, foley, "
                      "ambience: {gain_db, clips: [{src, at_s, in_s, dur_s, gain_db, pan, fade_in_s, fade_out_s}]}}, "
                      "duck, room, masking, duration_s, rate}. Each src is one of the call's audio inputs. profile: "
                      "film (-27 LUFS +-2, -2 dBTP), broadcast (-23 +-1, -1), streaming (-16 +-1, -1), social (-14 "
                      "+-1, -1), or {lufs, tolerance_lu, true_peak_dbtp}; loudness is the whole programme's, "
                      "BS.1770-4. duck {lanes (default music and ambience), depth_db 9, attack_ms 30, release_ms 300, "
                      "threshold_dbfs -45, hold_ms 150} lowers those lanes while dialogue speaks, through gaps up to hold_ms. room {ir: an IR audio input or "
                      "{rt60_s, predelay_ms, seed} for a synthetic room, sends: {lane: dB}} adds a room stem. One "
                      "master gain meets the profile, and a look-ahead peak limiter holds the ceiling; its gain "
                      "applies to every stem. Writes out/stems/<lane>.wav (float, summing to the mix), out/mix.wav "
                      "(bits 24, default, or 32), out/mix.json (the gains and per-band dialogue ratios) and "
                      "out/metrics.json. Blockers: loudness in the profile's window, true peak, clipping, the stems "
                      "nulling against the mix, dialogue_band_index (dialogue above the rest in the 250 Hz to 4 kHz "
                      "octaves, importance-weighted, at least masking.min_index, default 0.7; misses located by time) "
                      "and, given reference (an earlier mix.wav), the re-render nulling against it. Warning: the "
                      "limiter taking more than 6 dB.")),
    cpu_row("sound.spatial", model_output=NO_MODEL, image_label=("hrtf", "sadie-d2"), state=DERIVED, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=40,
            command=_ops_tools("sound_spatial_command"), declared=("out/spatial/", "out/metrics.json"),
            params={"spatial": Param("input", required=True), "dump": Param("input"),
                    "format": Param("enum", choices=("binaural", "foa", "both")),
                    "hrtf": Param("enum", choices=("model", "sadie_kemar", "sofa")), "sofa": Param("input"),
                    "rate": Param("enum", choices=(44100, 48000, 96000))},
            est=estimate(0.05, "input_second", "design estimate: per source, fractional-delay reads and two fixed "
                         "first-order filters a sample, or a block convolution with a measured pair"),
            guidance=("Places sounds around a listener and renders them for headphones (binaural) and as first-order "
                      "ambisonics (foa: AmbiX, ACN order W Y Z X, SN3D). spatial is a .spatial.json: {sources: [{id, "
                      "audio (an input), start_s, gain_db, subject | keys: [{t, location: [x, y, z]}], offset}], "
                      "listener: {keys: [{t, location, look_at}]}, shot, fps (default 24), duration_s}. dump is "
                      "previs.render's out/dump.json: with it the shot's camera is the listener (unless listener is "
                      "given) and a source's subject follows that figure's head; t counts from the shot's first frame. "
                      "Distance delays (so Doppler follows) and attenuates (1/d past 1 m). hrtf model (default): a "
                      "spherical head, Woodworth's interaural delay and Brown and Duda's head shadow, no front-back "
                      "cue; sadie_kemar: the image's SADIE II KEMAR set (Apache-2.0, University of York), nearest "
                      "measured pair a block, crossfaded; sofa: an open HRTF set you send as params.sofa (check its "
                      "licence: CC0, MIT, Apache or CC-BY with credit). format binaural (default), foa or both. "
                      "Writes out/spatial/binaural.wav and/or out/spatial/foa.wav (24-bit, trimmed to -1 dBFS if the sum is over) and "
                      "out/metrics.json, each source checked on its own render: blockers ild_direction (the louder "
                      "ear is the source's side, 90% of its lateral blocks), foa_direction_deg (the ambisonic "
                      "intensity points within 15 degrees of the path), sample peak; warnings itd_direction, a trim "
                      "over 6 dB, a path faster than 60 m/s (a jump or a cut), a source held past its last key.")),
    # -- the checks the grid's project rows ask for (build-verifiers): one file each beside tool_run.py, numpy, Pillow
    #    and the standard library on the gfx interpreter, no trained weights -------------------------------------------
    # -- the robot model toolchain (worker/robot_model.py, MuJoCo C and numpy in the graphics Python) -------------------
    cpu_row("robot.fetch", model_output=NO_MODEL, image_label=("robotmodel", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120,
            max_files=504, command=_ops_tools("robot_fetch_command"), encodes=False, declared=("out/robot/", "out/fetch.json"),
            params={"robot": Param("id", required=True)},
            est=estimate(3, "call", "design estimate: a copy of one model's folder inside the image and one compile"),
            guidance=("Copies one robot model from the image's pinned set into out/robot/<robot>/, with its licence "
                      "(LICENSE.robot-models) and its SOURCE.json (repository, commit, licence, model file). The set is "
                      "what the image recipe pinned from open-licence repositories (MuJoCo Menagerie, Gymnasium Robotics, "
                      "IsaacGymEnvs, MyoSuite: Apache-2.0, BSD-3-Clause or MIT); nothing is downloaded at call time. "
                      "robot is the set's key, among them franka_emika_panda, universal_robots_ur5e, robotiq_2f85, "
                      "robotstudio_so101, aloha, hello_robot_stretch_3, unitree_go1, unitree_h1 and unitree_g1 (with hands); a key the set does not hold fails "
                      "ROBOT_NOT_PINNED and names the set. out/fetch.json records the source, the model file, the folder's "
                      "files and bytes, and whether the model compiles alone (a model whose meshes sit in a sibling "
                      "folder compiles only inside a scene). Next: robot.check on the model, then robot.place in a scene, "
                      "robot.convert or export.ros2.")),
    cpu_row("robot.check", model_output=NO_MODEL, image_label=("robotmodel", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120,
            max_files=1, command=_ops_tools("robot_check_command"), encodes=False, declared=("out/robot.json",),
            params={"model": Param("input", required=True), "hold_s": Param("float", minimum=0.01, maximum=60),
                    "max_penetration_m": Param("float", minimum=0, maximum=1)},
            est=estimate(2, "call", "design estimate: one compile and hold_s of MuJoCo steps on CPU"),
            guidance=("Reads a robot description (MJCF .xml or URDF .urdf, compiled by MuJoCo 4.1) and judges it in "
                      "out/robot.json (render.robot_check.v1). Facts: every joint (type, axis, range, damping, "
                      "friction loss, armature, the force its actuator can reach), every body (mass, inertia, centre of "
                      "mass), every actuator (gear, control and force range), total mass, meshes, tendons, sensors. "
                      "Blockers: self_collision (the deepest overlap between two of the model's own parts at keyframe "
                      "0, else the reference pose, at most max_penetration_m, default 0.001) and hold (hold_s, default "
                      "2, of steps stays finite). Warnings: holds (over hold_s a fixed robot's "
                      "joints drift at most 0.05 rad or m; a floating one, set on a floor when its file has none (floor_added), "
                      "keeps 90 % of its height and leans at most 15 degrees: a legged robot with bare motors falls here, because "
                      "nothing balances it), named (every joint has a name), limited (every hinge and "
                      "slide states a range), bounded (every actuator states a control or force range). A model that "
                      "does not compile fails MODEL_DOES_NOT_COMPILE with the compiler's line.")),
    cpu_row("robot.convert", model_output=NO_MODEL, image_label=("robotmodel", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120,
            max_files=136, command=_ops_tools("robot_convert_command"), encodes=False,
            **_files(("out/model.urdf", "out/model.xml", "out/meshes/", "out/convert.json"),
                     {"out/model.xml": _to_mjcf, "out/model.urdf": lambda p: not _to_mjcf(p)}),
            params={"model": Param("input", required=True), "to": Param("enum", choices=("urdf", "mjcf")),
                    "effort": Param("float", minimum=0.001, maximum=1e6), "velocity": Param("float", minimum=0.001, maximum=1e6)},
            est=estimate(2, "call", "design estimate: two compiles and five seeded poses of kinematics"),
            guidance=("Converts a robot description between MJCF and URDF and proves the result by reading it back. "
                      "to defaults to the other form: a .urdf becomes out/model.xml (MuJoCo's own reader and writer), "
                      "an .xml becomes out/model.urdf with its meshes as binary STL under out/meshes/. Each body is a "
                      "link at its last joint's anchor (a body with two joints gets a 1e-9 kg link between them); a "
                      "body with no joint hangs on a fixed joint; the root's free joint is dropped; a ball joint fails "
                      "URDF_NO_BALL_JOINT and a free joint off the root URDF_FREE_JOINT. A joint's zero is the reference "
                      "pose, effort comes from its actuator's force or control range (else effort, default 100), and "
                      "velocity (default 10) is written for every joint, as MJCF states none. out/convert.json lists "
                      "what changed in notes (capsules as cylinders, ellipsoids as spheres, tendons, equalities and "
                      "sensors left out) and four blockers, source against written: joints (the same hinge and slide "
                      "names), ranges, mass (total, kg) and placement (every body's centre of mass in the root's "
                      "frame at five seeded poses, within 1e-6 m).")),
    cpu_row("export.ros2", model_output=NO_MODEL, image_label=("robotmodel", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120,
            max_files=136, command=_ops_tools("ros2_export_command"), encodes=False, declared=("out/ros2/", "out/ros2.json"),
            params={"model": Param("input", required=True), "name": Param("id"),
                    "interface": Param("enum", choices=("position", "velocity", "effort")),
                    "effort": Param("float", minimum=0.001, maximum=1e6), "velocity": Param("float", minimum=0.001, maximum=1e6),
                    "fieldbus": Param("input")},
            est=estimate(2, "call", "design estimate: robot.convert's work plus five small text files"),
            guidance=("Writes a ROS 2 description package for an MJCF robot under out/ros2/<name>_description/ (name "
                      "defaults to the file's stem, a lowercase ROS stem): package.xml and CMakeLists.txt (ament_cmake), "
                      "urdf/<name>.urdf (robot.convert's URDF with a ros2_control block on mock_components/"
                      "GenericSystem), urdf/<name>.urdf.xacro (the same, its hardware plugin a xacro argument), "
                      "config/controllers.yaml (joint_state_broadcaster and one controller for the actuated joints: a "
                      "JointTrajectoryController for interface position, the default, or a joint-group velocity or "
                      "effort controller), launch/<name>.launch.py (robot_state_publisher, ros2_control_node and the "
                      "two spawners) and meshes/. No ROS 2 runs here: out/ros2.json carries robot.convert's four "
                      "read-back blockers on the URDF, and the launch file is compiled as Python; set the maintainer "
                      "and licence in package.xml. fieldbus (a .json register map: {\"protocol\": \"modbus_tcp\", "
                      "\"host\", \"port\", \"unit\", \"period_s\", \"registers\": [{\"name\", \"kind\": holding | input | "
                      "coil | discrete, \"address\", \"topic\", \"scale\", \"offset\", \"signed\", \"write\"}]}) adds "
                      "scripts/modbus_bridge.py, a ROS 2 node that polls a PLC over Modbus/TCP (framing in the standard "
                      "library, rclpy only) and publishes each register as std_msgs/Float64, writing those marked write "
                      "from <topic>/set, with the map as config/fieldbus.json.")),
    cpu_row("measure.mechanism", model_output=NO_MODEL, image_label=("robotmodel", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120,
            max_files=1, command=_ops_tools("mechanism_command"), encodes=False, declared=("out/mechanism.json",),
            params={"model": Param("input", required=True), "limits": Param("input", required=True),
                    "rows": Param("input"), "row": Param("int", minimum=0, maximum=65_535)},
            est=estimate(3, "call", "design estimate: one inverse-dynamics pass and the named geom distances a sample"),
            guidance=("Judges a mechanism's clearances and motors over a motion. model is the MJCF; rows a physics.run, "
                      "physics.batch or physics.control out/rows.npz (row, default 0), or none to judge the reference "
                      "pose alone. limits is a .json {clearance: [{a, b, min_m}], motors: [{joint, stall_torque, "
                      "no_load_speed, ratio?, efficiency?, continuous_torque?}]}: a and b are geom names or body:<name>. "
                      "Clearance: the least distance (MuJoCo's mj_geomDistance) between a and b over every sample, at "
                      "least min_m (negative is overlap). Motors: the joint's torque by inverse dynamics (mj_inverse, "
                      "accelerations from the sampled speeds) is carried through the gearbox or belt (ratio, default 1, "
                      "and efficiency, default 1) to the motor, whose speed is the joint's times ratio; blockers: speed "
                      "at most no_load_speed, curve (the least room under the straight line from stall torque to no-load "
                      "speed, as a share of stall torque, at least 0) and continuous (the root-mean-square motor torque "
                      "at most continuous_torque, when given). Units are the model's: N m and rad/s for a hinge, N and "
                      "m/s for a slide. Writes out/mechanism.json (render.mechanism_check.v1) with each motor's peaks "
                      "and the time of its least margin.")),
    # A real robot in a composed scene (worker/robot_arm.py, MuJoCo C in the graphics Python): where its base stands, then
    # what it does.
    cpu_row("robot.place", model_output=NO_MODEL, image_label=("robotarm", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=240,
            max_files=504, command=_ops_tools("robot_place_command"), encodes=False, declared=("out/scene.xml", "out/place.json", "out/assets/"),
            params={"scene": Param("input", required=True), "robot": Param("input", required=True), "place": Param("input", required=True),
                    "hand": Param("input"), "seed": Param("int", minimum=0, maximum=2**31 - 1)},
            est=estimate(25, "call", "estimate: 15 to 31 s for 64 to 108 base poses and six targets, a Panda and a UR5e in a hosted trial, 21 Dec 2026"),
            guidance=("Puts a robot into a scene and chooses where its base stands by a reach check, not by luck. scene is "
                      "physics.compose's out/scene.xml, robot the model file of robot.fetch's folder and hand, optional, "
                      "a second model bolted to the robot's site mount (attachment_site), its names prefixed hand/: a UR5e "
                      "takes robotiq_2f85. For a second robot call it again on that scene.xml, each with its own name: every part is then <name>/part. Send each model's meshes in their folders. place is a .json {name?, tool, targets, base, "
                      "home?, scene_joints?, payload_kg?, clear_m? (0.01), load_max? (0.8), grip?, touch?, mount?}. tool is the point that must arrive: "
                      "{site} or {body, pos}, with point and close, the hand's own axes it reaches and closes its fingers "
                      "along (z and y; -z and the like). targets lists up to 32 {name, pos, body?, point?, across?, touch?, line?}: "
                      "pos in world metres, or from a body's place; point the direction the hand points, across the one its "
                      "fingers close along (without it the turn about point is free, which a five-joint arm needs); touch the pairs of bodies that may meet there; line true asks that the hand can go straight there from the target before. base gives x, y, z and yaw_deg, "
                      "each a number or the numbers to try (at most 2,000 poses); a base above the floor stands on a pedestal. "
                      "home sets joints by name; scene_joints sets the scene's own while the hand reaches (a door that will stand open). grip {actuator, force} is the hand's force setpoint in that "
                      "actuator's unit; it also gives the hand and every loose object a contact that holds (solref 0.004, condim 4, no-slip "
                      "steps) where the file left MuJoCo's defaults, under which a held cup creeps; contacts \"file\" in grip leaves every contact as the files "
                      "wrote it. Every base pose must reach every target with the joints in range, nothing "
                      "closer than clear_m and no motor holding more than load_max of its limit; of those it takes the one with "
                      "the most room. Writes out/scene.xml (the robot at home, a site grip at its tool, files in "
                      "out/assets/) and out/place.json: verdict, base, each target's joints, load and margin, how many "
                      "poses fit and, for a miss, why. Then robot.move, physics.control or plan.motion.")),
    cpu_row("robot.move", model_output=NO_MODEL, image_label=("robotarm", "v1"), state=DERIVED, seats=SEATS_LIGHT, wall=1800, default_wall=300,
            max_files=3, command=_ops_tools("robot_move_command"), encodes=False, declared=("out/rows.npz", "out/move.json", "out/state.json"),
            params={"model": Param("input", required=True), "moves": Param("input", required=True), "state": Param("input"),
                    "seed": Param("int", minimum=0, maximum=2**31 - 1), "fps": Param("float", minimum=1, maximum=1000)},
            est=estimate(5, "call", "estimate: 2.5 to 4 s of work for 30 s of simulated motion in twelve steps, hosted trial, 21 Dec 2026"),
            guidance=("A real arm does a job in steps, each planned so that it hits nothing and then simulated on the robot's own "
                      "motors. model is robot.place's out/scene.xml with its assets/. moves is a .json {tool: {site: "
                      "grip}, steps, fingers?, touch?, clear_m? (0.01), speed? (0.8 rad/s), accel? (2.5), load_max? (0.8)}. A step "
                      "(at most 64) names one of: pos (world metres, or from body) with point and across as in robot.place; "
                      "joints {name: value}; or neither, to wait. line true keeps the hand on a straight line; carry names the "
                      "loose body in the hand, planned as part of it; ctrl {actuator: value} ramps the fingers or a "
                      "door's servo over half of seconds; touch lists the pairs of bodies that may meet; speed scales the step. "
                      "Each step starts from the state the last one really ended in; a straight joint move is tried first, then "
                      "RRT-Connect round the scene's own shapes. Two steps need no pose of yours (one arm; the file then also has hand {actuator, "
                      "open, shut} and fingers): {grasp: \"cup\"} finds a hold on the object as it really lies (from above, tilted or from the "
                      "side; from fixes one), goes in, squeezes and lifts it lift_m (0.12); given a list of objects it takes the highest that can "
                      "be held and was not set down yet; a hold that slips is tried another way (tries, 3). {put: [x, y, z]} sets what "
                      "is held down with its underside there, lets go and backs off. out/move.json keeps the plan apart from what happened: for "
                      "each step the clearance planned, hits (anything touched that no step allowed, with force and depth), "
                      "motor_peak as a share of the limit, lag, end_error_m, finger_N, the newtons each of fingers pressed with, slip_m, how far a carried "
                      "object moved in the hand since the carry began, and pressed_m, how deep a finger sank into it. "
                      "Blockers: finished, no_hits, motors (load_max), on_target (5 mm), held (slip_max_m, 0.002), not_crushed (depth_max_m, "
                      "0.001) and, for a robot that floats, stands. A step with no way stops the run by name: NO_REACH, GOAL_HITS, NO_PATH, "
                      "LINE_HITS, LINE_BREAKS, START_HITS, TOO_HEAVY, NO_GRASP, NO_PLACE, LOST (with the newtons the grip had and needed). "
                      "Also writes out/rows.npz (one row, for task.check, measure.dynamics and fluid.sph) and out/state.json, "
                      "which a later call takes as state. Gravity is cancelled at each motor; the carried weight is not. "
                      "Two to four arms at once: instead of tool, steps and fingers send arms {left: {steps, fingers?}, right: ...}, "
                      "each robot placed with its own name in robot.place (its hand is <name>/grip). Each arm keeps its own clock; "
                      "after \"arm:step\" waits for another arm's step, circle {radius, turns} stirs or swirls round pos. A path is "
                      "checked against where the other arms will be and starts late if that clears it, else ARMS_MEET; "
                      "together_s is how long two or more moved at once.")),
    cpu_row("robot.walk", model_output=MODEL_DATA, image_label=("robotwalk", "v1"), state=DERIVED, seats=SEATS_LIGHT, wall=900, default_wall=240,
            max_files=2, command=_ops_tools("robot_walk_command"), encodes=False, declared=("out/rows.npz", "out/walk.json"),
            params={"model": Param("input", required=True), "walk": Param("input", required=True),
                    "fps": Param("float", minimum=1, maximum=1000)},
            est=estimate(10, "call", "estimate: 3 to 7 s for five steps, 11 to 15 s with the push survey, hosted trial, 22 Dec 2026"),
            guidance=("A Unitree G1 stands, takes a counted number of steps and stops, on its own motors, with nothing holding it. "
                      "model is robot.fetch's unitree_g1 (g1.xml or g1_with_hands.xml, its assets/ beside it), or a scene that holds "
                      "one; a floor is added where there is none. walk is a .json {path} or {steps (5; 0 only stands), forward (0.5 m/s, at "
                      "most 1), side (0.5), turn (1 rad/s), stand_s? (1), stop_s? (3), pushes?, survey?}. pushes lists {at_s, "
                      "toward [forward, left], impulse_Ns, seconds? (0.1)} at the torso; path lists legs {ahead_m} or {left_m} (either sign, to 20 m) or "
                      "{turn_deg} on the spot, each with speed?, and a loop of ours round the policy keeps the pelvis to it, because the "
                      "policy alone drifts; legs in the answer say how far off each ended and strayed, and on_path (off_max, 0.05 of a "
                      "leg's length) replaces the check of the count; survey {toward?, at_s?, most_Ns? (80)} "
                      "finds by halving the largest push in each direction after which it does not fall (a push may cost extra steps). The walk is MuJoCo "
                      "Playground's trained G1 policy, a small network run on the CPU at 50 Hz; the stand is the model's own "
                      "servos, leaning on the ankles. A step is a foot that lands 0.1 m or more from where it stood. How early the "
                      "walk must slow to end on the count is rehearsed, up to 24 runs, and the first that fits with no leg motor at its limit is written. "
                      "out/walk.json: verdict, each step's length and time, speed_m_s, step_length_m, lean_deg, slip_m, each "
                      "motor's peak share, hits, rehearsed and survey. Blockers: stays_up, steps, stops (at rest at the end), "
                      "feet_only and motors (no leg or waist motor touches its limit). warnings names every motor that did, with the seconds, and motor_reserve what the others had left. out/rows.npz is one row for task.check and "
                      "physics.keys. It walks on flat ground and carries nothing: its arms swing as the policy moves them, held 0.2 rad further out where the model has hands. No other "
                      "robot has a policy here; hold an object with robot.move while it stands.")),
    cpu_row("robot.pose", model_output=NO_MODEL, image_label=("robotpose", "v1"), state=DERIVED, seats=SEATS_LIGHT, wall=900, default_wall=240,
            max_files=2, command=_ops_tools("robot_pose_command"), encodes=False, declared=("out/rows.npz", "out/pose.json"),
            params={"model": Param("input", required=True), "pose": Param("input", required=True),
                    "fps": Param("float", minimum=1, maximum=1000)},
            est=estimate(10, "call", "estimate: 0.2 to 0.6 s a pose for the fit and the balance, 8 to 15 s more with the push survey, hosted trial, 22 Dec 2026"),
            guidance=("Puts a person's captured pose on a Unitree G1 and says whether the robot can hold it, on its own motors with "
                      "nothing holding the body. model is robot.fetch's unitree_g1 (g1.xml or g1_with_hands.xml, its assets/ beside it), or a "
                      "scene that holds one; a floor is added where there is none. pose is a .json {poses, hold? (true), hold_s? (5), pushes?, "
                      "survey?, off_max_deg? (20), inside_m? (0.02)}. poses lists 1 to 64 rows {id?, clip or motion, at_s, feet?, lean?, at? {x, y, yaw_deg}}: clip "
                      "names one of the image's own motion library, motion a .bvh or render.motion.v1 file sent as a further input; feet lists the "
                      "feet that stand (read from the capture where not given); lean lists {part, on}, a body of the robot and the scene body it "
                      "touches. A scanned object goes through mesh.collision first and stands in the scene as its convex parts; a mesh that is not convex is refused (RAW_SCAN). Three "
                      "steps. The fit turns the limbs, chest and soles the person's way inside the joint ranges, never copying positions, then moves the body until its centre of mass is inside_m within the soles' "
                      "outline (0.1 brings it to the middle, where it takes the most push). The balance asks whether any contact forces within the friction carry it and what share of its limit the "
                      "busiest motor needs (at most 80 %). hold false stops there: which of 40 poses can be held at all, in under a minute. "
                      "The hold then simulates it; pushes and survey as in robot.walk, with eight directions. This stand never takes a step, so a push a person would answer with one fells it, and a pose the balance allows may still fall. "
                      "out/pose.json has for each pose ok and why (CANNOT_BALANCE with the centimetres outside, TOO_WEAK with the joint, "
                      "NOT_THE_POSE with the limb and the degrees the nearest balanced pose is off, FALLS, DOES_NOT_STAY, TOUCHES, "
                      "MOTOR_AT_LIMIT), off_person_deg by limb, joints_at_their_end and the 29 joint angles. A held pose moves its pelvis under 2 cm and "
                      "no joint by 3 degrees. out/rows.npz holds one row for each pose, for task.check and physics.keys. One frame, "
                      "not a moving clip, and no other robot.")),
    cpu_row("measure.printability", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=1, command=_ops_tools("printability_command"), encodes=False, declared=("out/printability.json",),
            params={"mesh": Param("input", required=True), "bed_x": Param("float", minimum=1, maximum=5000),
                    "bed_y": Param("float", minimum=1, maximum=5000), "bed_z": Param("float", minimum=1, maximum=5000),
                    "min_wall_mm": Param("float", minimum=0.05, maximum=100),
                    "max_overhang_deg": Param("float", minimum=1, maximum=89),
                    "max_bridge_mm": Param("float", minimum=0, maximum=1000)},
            est=estimate(6, "call", "design estimate, not a live call: one numpy pass over the triangles and 400 wall rays"),
            guidance=("Judges whether a mesh can be printed on a filament printer as it lies, from its STL (binary or "
                      "ASCII, up to 500,000 triangles), with no slicer. STL carries no unit: every length is read as "
                      "millimetres, and the part is judged in the pose the file holds, Z up. Five checks in "
                      "out/printability.json, each with its value, its limit and where: bed_fit (the extents against "
                      "bed_x, bed_y, bed_z; default 220, 220, 250), watertight (every edge joins two faces), min_wall "
                      "(the thinnest wall among 400 faces sampled evenly, against min_wall_mm, default 0.8), overhang "
                      "(the area that faces down past max_overhang_deg from vertical, default 45, off the bed: over "
                      "1 mm2 needs support) and bridge (the shorter side of the widest flat ceiling, against "
                      "max_bridge_mm, default 10: an estimate, not a slicer's answer). verdict is pass or fail and "
                      "failed names the checks. Turn the part so its largest flat face is down before the call; "
                      "export the STL from cad.build's out/model.stl.")),
    cpu_row("cad.drawing", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=2, command=_ops_tools("cad_drawing_command"), encodes=False,
            declared=("out/drawing.svg", "out/drawing.json"),
            params={"mesh": Param("input", required=True), "sheet": Param("enum", choices=("a4", "a3")),
                    "crease_deg": Param("float", minimum=1, maximum=89)},
            est=estimate(4, "call", "design estimate, not a live call: one numpy pass over the triangles' edges"),
            guidance=("A dimensioned three-view drawing of a part, projected from its STL (binary or ASCII, up to "
                      "500,000 triangles) with no CAD kernel. STL carries no unit: every length is read as "
                      "millimetres, in the pose the file holds, Z up. out/drawing.svg is one landscape sheet (a4, "
                      "the default, or a3) in third-angle projection: the front view (X right, Z up), the top view "
                      "above it and the right-side view beside it, all at one standard scale (10:1 down to 1:100, "
                      "the largest that fits), each with its two overall dimensions in mm on dimension lines. The "
                      "lines are the mesh's open edges and the edges whose faces turn by more than crease_deg "
                      "(default 20), so a curved face shows its outline only where the mesh creases; hidden edges "
                      "are not separated: every one is drawn solid. out/drawing.json gives the scale, the size, each "
                      "view's extents and line count. The dimension texts are read back from the written sheet "
                      "against the mesh before the call ends, and a part that fits no scale fails by name. It "
                      "dimensions the overall extents only: add hole and feature dimensions on a page over the "
                      "SVG. Give it cad.build's out/model.stl; turn the SVG into a PDF with svg.render or web.pdf.")),
    cpu_row("sprite.flipbook", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=2, command=_ops_tools("flipbook_command"), encodes=False,
            declared=("out/flipbook.png", "out/flipbook.json"),
            params={"frames": Param("argv", required=True), "columns": Param("int", minimum=1, maximum=256),
                    "loop": Param("bool"), "border": Param("int", minimum=0, maximum=16),
                    "max_seam": Param("float", minimum=1, maximum=10), "fps": Param("float", minimum=1, maximum=240)},
            est=estimate(2, "call", "design estimate, not a live call: Pillow decodes and pastes each frame"),
            guidance=("Lays 2 to 256 frames of one size on one grid sheet, out/flipbook.png, in the order given, row by "
                      "row from the top left, with out/flipbook.json: the cell size, columns (default the square root "
                      "of the count, rounded up), rows, frames and fps, which a Godot or Unity flipbook material "
                      "reads. It measures what a flipbook fails on. cell_bleed names the frames with colour in the "
                      "outer border px of the cell (default 1), which an engine's filter smears into the next cell. "
                      "For a loop (the default) seam compares the change from the last frame to the first with the "
                      "typical change between neighbours: over max_seam times it (default 1.5) the loop pops, and a last frame equal to the first holds a frame (a hitch). With "
                      "loop false, empty_ends says whether the first and last frames are empty. Every cell is read "
                      "back out of the sheet before anything is written. For sprites of different sizes or trimmed "
                      "frames use sprite.pack.")),
    cpu_row("measure.chart_truth", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=1, command=_ops_tools("chart_truth_command"), encodes=False, declared=("out/chart_truth.json",),
            params={"svg": Param("input", required=True), "data": Param("input", required=True),
                    "tolerance": Param("float", minimum=0, maximum=0.5), "mark_class": Param("id"),
                    "labels": Param("bool")},
            est=estimate(1, "call", "design estimate, not a live call: one XML read and a comparison"),
            guidance=("Checks that a bar chart's drawn lengths are proportional to its data. svg is the figure; data "
                      "is a JSON list of numbers, a list of rows with a value, or an object with values, in the order "
                      "the bars are drawn. The bars are the rectangles that stand on one baseline, as many as the "
                      "data has values (mark_class narrows them to one class); upright and lying bars are both read. "
                      "out/chart_truth.json gives, for each bar, its length, the value that length implies and the "
                      "error as a share of the longest bar; proportional fails over tolerance (default 0.02), which "
                      "catches a cut axis and a bar drawn by hand. values_in_text counts the data values written in "
                      "the figure's text, and labels true makes a missing one a failure. Rectangles under a scale, "
                      "rotate or matrix transform are not read and are counted; lines, areas and pies are not read: "
                      "judge those by eye on web.snapshot.")),
    cpu_row("measure.playtest", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=1, command=_ops_tools("playtest_command"), encodes=False, declared=("out/playtest.json",),
            params={"plays": Param("argv", required=True), "clear_min": Param("float", minimum=0, maximum=1),
                    "clear_max": Param("float", minimum=0, maximum=1)},
            est=estimate(1, "call", "design estimate, not a live call: up to 200 small JSON files read"),
            guidance=("A difficulty report from 3 to 200 plays of one game. Each of plays is one interactive.play "
                      "summary (its out/play.json) of the same game under another seed or input script, and each "
                      "script names a goal. out/playtest.json gives clear_rate (the share of plays that reached the "
                      "goal), difficulty (trivial from 0.95, easy from 0.8, fair from 0.4, hard from 0.1, else "
                      "unfair), the least, median and most ticks to the goal, how many plays stalled, and the share "
                      "of plays that reached each milestone, which shows where players stop. clear_min and clear_max "
                      "state the band the design asks for, and clear_rate fails outside it; repeatable fails when a "
                      "play's two passes disagreed. It reads results: it does not play. Write the input scripts "
                      "yourself, one per way of playing, and vary the seed.")),
    cpu_row("measure.tokens", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=1, command=_ops_tools("tokens_command"), encodes=False, declared=("out/tokens.json",),
            params={"tokens": Param("input", required=True), "styles": Param("argv", required=True)},
            est=estimate(1, "call", "design estimate, not a live call: text read with regular expressions"),
            guidance=("Checks that a page's styles keep to its design tokens. tokens is a JSON object: color (names to "
                      "#rrggbb), size (font sizes in px), space (margins, paddings and gaps in px) and pairs (text, "
                      "on, min: a text colour, its background and the contrast ratio it must reach, 4.5 when not "
                      "given). styles lists 1 to 32 .css files or .html pages (their style blocks and style "
                      "attributes). Every colour, every font-size in px and every margin, padding and gap in px must "
                      "be a token or come through var(); a custom property's own line is where a token is defined "
                      "and is skipped. out/tokens.json lists each value off the tokens with its file, line and "
                      "property (the first 200), and each pair's WCAG 2 contrast ratio. It reads the CSS as written, "
                      "not the computed page: rem, em, calc and named colours are counted as unread, not judged, so "
                      "pair it with measure.layout on the built page.")),
    cpu_row("measure.slides", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=1, command=_ops_tools("slides_command"), encodes=False, declared=("out/slides.json",),
            params={"deck": Param("input", required=True), "max_words": Param("int", minimum=1, maximum=2000),
                    "max_elements": Param("int", minimum=1, maximum=200), "min_empty": Param("float", minimum=0, maximum=1)},
            est=estimate(1, "call", "design estimate, not a live call: the deck's XML read once"),
            guidance=("Measures how dense each slide of a .pptx deck is, from the file itself. For every slide, in "
                      "showing order, out/slides.json gives words, elements (text boxes with words, pictures, charts "
                      "and tables) and empty, the share of the slide no element's box covers. A slide over max_words "
                      "(default 40) or max_elements (default 6), or under min_empty (default 0.3), is listed under "
                      "density with what it is over. It reads each slide's own shapes: a shape placed by its layout "
                      "has no box in the slide, so that slide's empty share is reported and not judged. Speaker "
                      "notes are not counted. For a deck built as web pages, use measure.layout on each page.")),
    cpu_row("splat.camera_path", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=3, command=_ops_tools("splat_path_command"), encodes=False,
            params={"splats": Param("input", required=True), "cameras": Param("input"),
                    "path": Param("enum", choices=("orbit", "dolly", "push_in", "follow")),
                    "seconds": Param("float", minimum=0.5, maximum=120), "fps": Param("int", minimum=1, maximum=60),
                    "focal_mm": Param("float", minimum=8, maximum=300), "width": Param("int", minimum=16, maximum=7680),
                    "height": Param("int", minimum=16, maximum=7680), "distance": Param("float", minimum=0.2, maximum=20),
                    "elevation": Param("float", minimum=-3, maximum=5), "arc_deg": Param("float", minimum=1, maximum=720),
                    "max_offset": Param("float", minimum=0.05, maximum=5)},
            est=estimate(4, "call", "design estimate, not a live call: one numpy pass over the splats and the frames"),
            guidance=("Plans a camera move for a Gaussian splat scene (splat.train's out/splats.ply, image.lift_to_splat's, "
                      "or any 3D Gaussian splatting PLY, binary or ASCII) and checks it against the capture. The "
                      "scene's centre is the opacity-weighted median of its splats over 10% opaque, its radius the "
                      "80th percentile of their distance from it. path: orbit (default; distance radii out, default 2, "
                      "elevation radii up, default 0.3, through arc_deg, default 360, which loops without a seam), "
                      "dolly (one radius sideways past the centre), push_in (40% of the way in) or follow (rides the "
                      "capture cameras, smoothed and evenly paced, looking where they looked). cameras is "
                      "video.camera_solve's out/cameras.json: with it the moves start from the capture's side and two "
                      "more checks run, near_capture (the farthest a frame strays from its nearest capture camera, "
                      "in radii, at most max_offset, default 0.5) and facing_capture (at most 45 degrees from that "
                      "camera's view), because splats smear away from the views they were trained on. Always: framed "
                      "(at least half the scene in frame on every frame, for focal_mm on a 36 mm sensor, default 35, "
                      "at width x height, default 1920x1080) and smooth. seconds default 6, fps 24. Writes "
                      "out/path.json (render.splat_path.v1), out/camera_path.py (blender.render's script, with the "
                      "same .ply in its splats: it keys the camera splat_path on every frame and sets the frame range, "
                      "rate and size) and out/report.json (checks, verdict).")),
    cpu_row("splat.animate", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=3, command=_ops_tools("splat_animate_command"), encodes=False,
            params={"splats": Param("input", required=True), "mode": Param("enum", choices=("dissolve", "reveal", "field")),
                    "field": Param("input"), "axis": Param("enum", choices=("x", "y", "z")),
                    "seconds": Param("float", minimum=0.1, maximum=60), "fps": Param("int", minimum=1, maximum=60),
                    "strength": Param("float", minimum=0, maximum=20), "seed": Param("int", minimum=0, maximum=2**31 - 1)},
            est=estimate(5, "call", "design estimate, not a live call: numpy over every splat on every frame"),
            guidance=("Moves a Gaussian splat set over time (a 3D Gaussian splatting PLY). mode dissolve (default) "
                      "scatters each splat along its own seeded direction, drifting up, while its opacity falls, "
                      "strength scene radii by the end; reveal sweeps a plane along axis (default x) that hides the "
                      "splats beyond it and scatters those in its band; field carries them through a velocity grid a "
                      "simulation wrote with sandbox.run: field is an .npz of origin (3), spacing and velocity (X x Y "
                      "x Z x 3, or frames x X x Y x Z x 3), in scene units per second, times strength (default 1). "
                      "seconds default 2, fps 24, seed 0; at most 30 million position values. Writes out/motion.npz "
                      "(positions frames x splats x 3, opacity in the file's logit form), out/splat_motion.py "
                      "(blender.render's script, with the same .ply in its splats and motion.npz as an input: it sets "
                      "the cloud's points on every frame) and out/report.json (count, no_jumps). The splats keep their "
                      "baked colour and light while they move.")),
    cpu_row("splat.proxy", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=3, command=_ops_tools("splat_proxy_command"), encodes=False,
            params={"points": Param("input", required=True), "cells": Param("int", minimum=4, maximum=256),
                    "plate": Param("input"), "camera": Param("id"), "seed": Param("int", minimum=0, maximum=2**31 - 1)},
            est=estimate(3, "call", "design estimate, not a live call: a RANSAC plane and a grid over the points"),
            guidance=("Builds the stand-in geometry a splat scene or a filmed plate needs: points is a splat set or "
                      "video.camera_solve's out/points.ply (its world is +Z up). Fits the ground plane facing up "
                      "(RANSAC, then a least-squares refit) and a height field of cells x cells (default 32) over it, "
                      "each cell the 90th percentile height of its points, smoothed. Writes out/proxy.obj, "
                      "out/proxy.json (plane, ground_share, cells_filled; fails when under 10% of the points lie on the "
                      "ground) and out/proxy.py, blender.render's script: it imports the mesh as a shadow catcher, so "
                      "CG casts shadows on a splat floor, and with plate (the plate's file name among the render's "
                      "inputs) adds a copy carrying the plate projected from camera (default solve_camera, else the "
                      "scene camera), hidden from the camera but seen by glass and liquid that refract it.")),
    cpu_row("image.palette_lock", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            max_files=241, command=_ops_tools("palette_lock_command"), encodes=False,
            params={"frames": Param("argv", required=True), "palette": Param("argv"), "fix": Param("bool"),
                    "outline": Param("argv")},
            est=estimate(3, "call", "design estimate, not a live call: one numpy pass over each frame"),
            guidance=("Checks that every frame of a pixel animation keeps to one palette, and snaps the frames onto it "
                      "when asked. frames lists 1 to 240 pictures; palette lists up to 64 colours (#rrggbb each), or "
                      "is left out, and then the palette is the first frame's own colours. out/palette_lock.json "
                      "gives, for each frame, its opaque pixels, how many are off the palette and the eight commonest "
                      "stray colours, and the palette colours no frame uses; locked fails when any pixel strays. "
                      "outline lists the one outline colour: each frame's outline_share is the share of its silhouette "
                      "edge that carries it, and outline fails when two frames differ by more than 0.1, which shows "
                      "a frame that lost its outline. fix true writes out/frames/0001.png and on, each stray pixel "
                      "moved to its nearest palette colour; alpha is kept. To put a whole film on a palette use "
                      "image.palette_lut; for pixel art from a generated picture use image.pixel_clean first.")),
    cpu_row("image.shadow_threshold", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT,
            wall=900, default_wall=120, max_files=2, command=_ops_tools("shadow_threshold_command"), encodes=False,
            declared=("out/shadow_map.png", "out/shadow_map.json"),
            params={"masks": Param("argv", required=True), "threshold": Param("int", minimum=1, maximum=255),
                    "bits": Param("enum", choices=(8, 16))},
            est=estimate(1, "image", "design estimate, not a live call: one exact distance transform a mask at 1024 px"),
            guidance=("Builds the face shadow map an anime face shader reads, from shadow masks painted by hand, in "
                      "numpy and SciPy on CPU. masks names 2 to 16 pictures of one size, one for each light angle, "
                      "in order from the light where the least of the face is lit (the light behind or beside) to "
                      "where the most is (the light in front): white is lit, black is shade (threshold, default 128, "
                      "splits them). Each mask's lit area must hold every earlier one's; a few stray pixels are "
                      "joined, more is refused. Between two masks each pixel gets a value by how far it lies from "
                      "the two shadow edges (exact Euclidean distance), so the edge slides smoothly between the "
                      "shapes drawn. out/shadow_map.png is grey (bits 16 by default, or 8): a pixel is lit when the "
                      "light's step s, 0 at the first mask and 1 at the last, is at least its value over the top "
                      "less one; pure white is never lit. In the shader take s from the angle between the head's "
                      "forward and the light in the head's horizontal plane, mirror the map's U when the light is "
                      "on the other side, and step the toon colour on value <= s (render-box-blender looks.md has "
                      "the Cycles toon route). Paint the masks on the face's UV layout. Writes out/shadow_map.png "
                      "and out/shadow_map.json (each mask's lit share and how to read the map).")),
    cpu_row("motion.step", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300,
            default_wall=120, max_files=2, command=_ops_tools("motion_step_command"), encodes=False,
            params={"file": Param("input", required=True), "hold": Param("int", minimum=2, maximum=8),
                    "levels": Param("int", minimum=2, maximum=21), "names": Param("argv")},
            est=estimate(0.1, "call", "design estimate, not a live call: plain Python over the curve rows"),
            guidance=("Holds animation curves on twos, threes or more, and steps mouth shapes, in plain Python: the "
                      "limited animation of anime and cel work for curves made smooth. file is a face.json "
                      "(render.face_curves.v1, from face.from_audio, face.visemes or video.pose_track) or a "
                      ".curves.jsonl (from motion.retarget or human.build). hold (default 2) is how many frames each "
                      "pose stays: frame i shows frame i - i % hold. For a face, levels (2 to 21) rounds each shape "
                      "weight to that many even steps from 0 to 1, so a mouth snaps between a few drawn shapes "
                      "instead of sliding (4 or 5 reads as cel mouths); names limits levels to the listed shapes "
                      "(jawOpen, mouthClose ...). Bone curves are only held. Hold the body and the face alike, keep "
                      "the camera smooth, and turn motion blur off for stepped shots. Writes out/<the file's name> "
                      "and out/step.json (how many values changed).")),
    cpu_row("video.point_track", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1200,
            default_wall=300, max_files=2, command=_ops_tools("point_track_command"), encodes=False,
            declared=("out/tracks.json",), declares=_point_track_outputs,
            params={"frames": Param("argv", required=True),
                    "points": Param("numbers", minimum=0, maximum=16384, max_items=128),
                    "patch": Param("int", minimum=7, maximum=63), "search": Param("int", minimum=2, maximum=64),
                    "min_score": Param("float", minimum=0, maximum=1), "mesh": Param("numbers", minimum=2, maximum=64, max_items=2),
                    "dense": Param("bool"),
                    "width": Param("int", minimum=64, maximum=1920)},
            est=estimate(3, "image", "design estimate, not a live call: 32 points through 120 frames at 1080p"),
            guidance=("Follows chosen points through frames, in numpy on CPU: a 2D point tracker for pinning drawn "
                      "lines, effects, labels or a toon element to something in footage. frames names 2 to "
                      f"{PIXEL_FRAMES_MAX} pictures of one size, in order (cut them with video.frames). points lists x "
                      "then y of 1 to 64 points in px of the first frame: pick corners and textured spots, not flat "
                      "wall or sky. Each frame the patch round a point (patch px square, odd, default 21) is found in "
                      "the next frame within search px each way (default 16; raise it for fast motion) by normalised "
                      "cross-correlation, to a fraction of a pixel. A point whose best score falls under min_score "
                      "(default 0.6), or whose search leaves the picture, is lost from then on. The patch is taken "
                      "afresh each frame, so a long track can drift a little: track again from a later frame where "
                      "it matters. Writes out/tracks.json (each point's place and score every frame, null once lost, "
                      "and lost_at). For a surface that bends (cloth, paper, skin, a flag), lay the points as a grid "
                      "row by row and give mesh [columns, rows]: a point not found, or stepping unlike its "
                      "neighbours, is placed by their step, so the grid stays whole through folds and short hides "
                      "(placed_by_mesh names those frames). "
                      "dense true (no points) gives the dense optical flow of the whole clip instead: "
                      "every pixel between each frame and the next, coarse to fine (a pyramid of halved pictures, "
                      "Lucas-Kanade over a 9 px window, four warps a level), worked at width px (default 480; never "
                      "above the source) and given in source px, with the backward flow read back to mark the pixels "
                      "it can be trusted on (an occluded, out-of-frame or flat pixel does not agree). Writes "
                      "out/flow.json (each frame pair's median, 95th percentile and mean motion over the agreeing "
                      "pixels, and the share that agree) and out/flow.npz (flow: frame pairs x field height x field "
                      "width x [dx, dy, agrees], float16) for retiming, motion blur, a paint pass held to footage or "
                      "a cut finder. For a flat surface use video.planar_track; for people, video.pose_track.")),
    cpu_row("video.flow_raft", model_output=MODEL_DATA, image_label=("searaft", "v1"), state=READS, cacheable=True, seats=SEATS_HEAVY, wall=3600,
            default_wall=900, max_files=2, command=_ops_tools("flow_raft_command"), encodes=False,
            declared=("out/flow.json", "out/flow.npz"),
            params={"frames": Param("argv", required=True), "width": Param("int", minimum=128, maximum=1920),
                    "iters": Param("int", minimum=1, maximum=12)},
            est=estimate(4, "image", "design estimate, not a live call: SEA-RAFT M reads a 960 px pair forward and back "
                         "in a few seconds on 16 CPU cores"),
            guidance=("Learned dense optical flow with SEA-RAFT (Princeton VL, BSD-3-Clause), its medium model trained "
                      "on Spring (79 MB, BSD-3-Clause), on CPU: every pixel's motion between each frame and the next, "
                      "sharp at object edges and through large or fast motion, thin parts and low texture. frames "
                      f"names 2 to {PIXEL_FRAMES_MAX} pictures of one size, in order (cut them with video.frames). "
                      "width (px, default 960, the size it was trained at; never above the source) is the size it "
                      "reads; iters (default 4) is its refinement steps, more for harder motion at more time. Each "
                      "pair is read forward and backward and a pixel agrees when the backward flow brings it home "
                      "(occluded, out-of-frame and unsure pixels do not). Writes out/flow.json (each pair's median, "
                      "95th percentile and mean motion over the agreeing pixels, the share that agree, seconds a "
                      "pair) and out/flow.npz (flow: frame pairs x field height x field width x [dx, dy, agrees], "
                      "float16, in source px), the same form as video.point_track dense. Best for retiming and "
                      "motion blur from footage, a paint or glitch pass held to moving footage (datamosh-style "
                      "pixel pushing), cut and motion analysis where the quick flow blurs edges. Not for a few "
                      "named points: use video.point_track; not for a flat surface: use video.planar_track; not for "
                      "people's joints: use video.pose_track; not for a quick look at a long clip: use "
                      "video.point_track dense, which is far cheaper.")),
    cpu_row("svg.strokes", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300,
            default_wall=120, max_files=2, command=_ops_tools("svg_strokes_command"), encodes=False,
            declared=("out/strokes.svg", "out/strokes.json"),
            params={"svg": Param("input", required=True), "order": Param("enum", choices=("pen", "file")),
                    "rough": Param("float", minimum=0, maximum=8), "width": Param("float", minimum=0.5, maximum=32),
                    "speed": Param("float", minimum=50, maximum=5000), "gap": Param("float", minimum=0, maximum=2),
                    "seed": Param("int", minimum=0, maximum=2_147_483_647)},
            est=estimate(0.1, "image", "design estimate, not a live call: plain Python over a drawing's paths"),
            guidance=("Makes a drawing draw itself on, in the order a hand would, in plain Python: the whiteboard "
                      "and sketch reveal. svg is a drawing (paths, lines, polylines, polygons, rects, circles and "
                      "ellipses, with translate, scale, rotate and matrix transforms; an arc is drawn as a straight "
                      "line and counted). order pen (the default) starts at the top left and always takes the "
                      "nearest stroke end next, drawing a stroke backwards when its far end is nearer; order file "
                      "keeps the file's order. rough (px, default 0) wobbles each stroke sideways, seeded, for a "
                      "hand-drawn line: 1 to 2 at 1080p. width (default 3) is the pen in px; speed (px a second, "
                      "default 600) and gap (seconds between strokes, default 0.05) set the timing. A filled shape "
                      "fades in as its last stroke ends. Writes out/strokes.svg, whose CSS animation draws the "
                      "strokes (record it with web.capture, or show it in a page), and out/strokes.json (each "
                      "stroke's order, length, start and seconds, and the total).")),
    cpu_row("video.steady_style", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT,
            wall=1800, default_wall=300, max_files=PIXEL_FRAMES_MAX + 1, command=_ops_tools("steady_style_command"),
            encodes=False,
            params={"source": Param("argv", required=True), "styled": Param("argv", required=True),
                    "strength": Param("float", minimum=0, maximum=1), "block": Param("enum", choices=(8, 16)),
                    "search": Param("int", minimum=1, maximum=16), "tolerance": Param("float", minimum=1, maximum=255),
                    "cut": Param("float", minimum=1, maximum=255)},
            est=estimate(4, "image", "design estimate, not a live call: a block search of 169 places a 1080p frame"),
            guidance=("Stops a painted or drawn look from flickering, in numpy on CPU: frames painted one at a time "
                      "(image.paint, image.watercolour, image.hatch or any filter) are carried along the motion of "
                      "the footage they were painted from, so strokes stay on the surface as it turns. source and "
                      f"styled each name 2 to {PIXEL_FRAMES_MAX} pictures, the same count and size, in order: the "
                      "plain frames and their painted versions. Each frame's motion is found from the source by "
                      "block search (block 8 or 16 px, default 8; search px each way, default 6). Where a block's "
                      "match is good (mean difference at most tolerance, default 12 of 255) the frame becomes "
                      "strength (default 0.8) of the last result moved along the motion plus the rest of its own "
                      "painted frame; elsewhere, newly seen ground and occluded edges, the painted frame shows as it "
                      "is. A frame whose whole match is worse than cut (default 30) starts a new shot. Raise "
                      "strength for calmer paint, lower it if strokes smear. Writes out/frames/0001.png and on, and "
                      "out/steady.json (flicker before and after, measured along the motion, and the resets).")),
    cpu_row("image.ink_flow", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=PIXEL_FRAMES_MAX + 1, command=_ops_tools("ink_flow_command"), encodes=False,
            params={"width": Param("int", minimum=32, maximum=1024), "height": Param("int", minimum=32, maximum=1024),
                    "frames": Param("int", minimum=1, maximum=PIXEL_FRAMES_MAX), "drops": Param("int", minimum=1, maximum=12),
                    "colours": Param("argv"), "sink": Param("float", minimum=0, maximum=4),
                    "swirl": Param("float", minimum=0, maximum=4), "seed": Param("int", minimum=0, maximum=2_147_483_647)},
            est=estimate(6, "image", "design estimate, not a live call: two solver steps a frame on a 256 px grid"),
            guidance=("Ink dropped in still water, simulated in numpy on CPU (Stam's stable fluids: the water carries "
                      "the ink, the ink pulls the water down, and a pressure solve keeps the water from gaining or "
                      "losing). width and height (32 to 1024, default 256) size the grid and the frames; frames "
                      "(default 48) how many; drops (1 to 12, default 3) how many drops start near the top, seeded. "
                      "colours lists the paper then 1 to 4 inks (#rrggbb; default deep blue on warm paper), the drops "
                      "taking the inks in turn. sink (default 1) is how fast ink falls; swirl (default 1) how much it "
                      "curls. The grid wraps at its edges, so frame the shot inside them. For a painted look run "
                      "image.watercolour on the frames; enlarge with video.upscale for 1080p. Writes "
                      "out/frames/0001.png and on, and out/ink.json (ink mass each frame and the largest divergence).")),
    cpu_row("image.anime_fx", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1200,
            default_wall=300, max_files=61, command=_ops_tools("anime_fx_command"), encodes=False,
            params={"kind": Param("enum", required=True, choices=("speed_lines", "focus_lines", "impact", "sparkle")),
                    "width": Param("int", minimum=64, maximum=3840), "height": Param("int", minimum=64, maximum=3840),
                    "frames": Param("int", minimum=1, maximum=60), "hold": Param("int", minimum=1, maximum=4),
                    "angle": Param("float", minimum=0, maximum=180), "colours": Param("argv"),
                    "density": Param("int", minimum=4, maximum=200), "seed": Param("int", minimum=0, maximum=2_147_483_647)},
            est=estimate(2, "image", "design estimate, not a live call: up to 200 numpy line masks a 1080p frame"),
            guidance=("The drawn effects of anime and manga as frames, in numpy on CPU, to lay over a plate or a "
                      "render. kind speed_lines: tapered streaks sliding along angle degrees (default 0, "
                      "left to right), a new place each held frame; focus_lines: radial concentration lines that "
                      "thin to nothing round a clear centre, redrawn each held frame; impact: whole frames "
                      "alternating dark and light, each with focus lines in the other colour, the hit flash (2 to "
                      "4 frames); sparkle: four-point stars that grow and fade. frames (default 12) and hold "
                      "(default 2, on twos) set the timing; density (default 60) is how many lines (stars: a "
                      "tenth of it); colours lists the ink then the paper for impact (#rrggbb; default black and "
                      "white); width and height default to 1920 by 1080. Every kind but impact is transparent "
                      "where nothing is drawn. Pin them to footage with video.point_track and ffmpeg.run overlays. "
                      "Writes out/frames/0001.png and on, and out/fx.json (each frame's share of ink).")),
    cpu_row("image.paint", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=1800,
            max_files=2, command=_ops_tools("paint_command"), encodes=False, declared=("out/painted.png", "out/strokes.json"),
            params={"image": Param("input", required=True), "brushes": Param("numbers", minimum=2, maximum=64, max_items=6),
                    "stroke_min": Param("int", minimum=1, maximum=64), "stroke_max": Param("int", minimum=1, maximum=64),
                    "curvature": Param("float", minimum=0, maximum=1),
                    "error_threshold": Param("float", minimum=1, maximum=765), "seed": Param("int", minimum=0, maximum=2_147_483_647)},
            est=estimate(40, "call", "design estimate, not a live call: at 1920x1080 about a hundred thousand strokes, "
                         "each a Pillow line"),
            guidance=("Repaints a picture as layered brush strokes, in our own numpy and Pillow code after Hertzmann's "
                      "curved-stroke method, with no trained weights. brushes lists the radii in px, largest first "
                      "(default 32, 16, 8, 4): the largest lays the picture in, and each smaller one paints only "
                      "where the painting still differs from the picture blurred to its size by more than "
                      "error_threshold (default 50, of 765; higher leaves more of the large strokes showing). A "
                      "stroke takes the picture's colour where it starts and follows the edge for stroke_min to "
                      "stroke_max steps (default 4 to 16); curvature (0 to 1, default 1) is how freely it bends. "
                      "The same picture, settings and seed (default 0) give the same strokes. Writes "
                      "out/painted.png at the picture's size, up to 1920x1080, and out/strokes.json: each stroke's "
                      "radius, colour and points in painting order, and mean_error, how far the painting is from the "
                      "picture. Alpha is dropped. For a paint-on reveal, draw the stroke list in order in a page "
                      "and capture it with web.capture; for video, paint a held frame, not every frame, or the "
                      "strokes swim.")),
    cpu_row("image.mypaint", model_output=NO_MODEL, image_label=("mypaint", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=2, command=_ops_tools("mypaint_command"),
            declared=("out/painted.png", "out/paint_layer.png", "out/mypaint.json"),
            params={"strokes": Param("input", required=True), "background": Param("input")},
            est=estimate(5, "call", "design estimate, not a live call: libmypaint lays a few thousand dabs a second on CPU"),
            guidance=("Paints strokes with libmypaint 1.6 (MyPaint's brush engine, ISC) and its brush set "
                      "(mypaint-brushes 2.0, CC0-1.0): pencils, charcoal, ink pens, markers, airbrush, smudging and "
                      "wet, watercolour-like brushes, each dab shaped by the brush's own pressure and speed curves. "
                      "strokes is a JSON file: {width, height (1 to 8192), background (#rrggbb, default white, or "
                      "null for transparent), strokes: [{brush (a set name such as classic/pencil, deevad/2B_pencil, "
                      "ramon/Sketch_1; default the library's plain round brush), color #rrggbb, radius px (0.2 to 200), "
                      "opacity 0 to 1, settings {libmypaint cname: value}, points [[x, y, pressure 0 to 1, dt s]]}]}, "
                      "at most 2000 strokes and 200000 points; an unknown brush is refused with the names the image "
                      "has. background may instead name a picture input of the same size to paint over. The same "
                      "strokes paint the same pixels. Writes out/painted.png, out/paint_layer.png (the paint alone, "
                      "with alpha) and out/mypaint.json (strokes, points, inked_pixels, ink_share, brushes). Best for "
                      "pencil, charcoal, ink and wet-brush marks drawn from stroke paths (a hand-drawn reveal, a "
                      "sketched storyboard, crayon fills). Not for repainting a photograph or a rendered frame: use "
                      "image.paint or image.watercolour; not for brushes in a live page: use p5.brush in web.capture.")),
    cpu_row("interactive.bots", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=65, command=_ops_tools("bots_command"), encodes=False,
            params={"script": Param("input", required=True), "genre": Param("enum", required=True, choices=("platformer", "survival", "puzzle")),
                    "move": Param("argv", required=True), "act": Param("argv"), "count": Param("int", minimum=1, maximum=64),
                    "seed": Param("int", minimum=0, maximum=2_147_483)},
            est=estimate(1, "call", "design estimate, not a live call: small JSON files written"),
            guidance=("Writes input scripts for many plays of one game, by rule and by seed. script is your own "
                      "studio.input_script.v1 with its ticks, goal and milestones; each bot's copy has its inputs "
                      "replaced. move lists 1 to 8 of the game's movement actions, the forward one first, and act "
                      "lists up to 8 others (jump, fire). genre sets the rhythm: platformer holds forward and "
                      "presses an act action every third of a second to a second and a half, with a step back now "
                      "and then when move names a second action; survival changes direction every quarter second "
                      "to a second; puzzle taps one action at a time. Writes count scripts (default 8, up to 64) as "
                      "out/bots/0001.json and on, and out/bots.json, which lists them with their seeds. The same "
                      "seed gives the same scripts. A bot does not see the game, so a goal none of them reaches may "
                      "still be reachable: keep your hand-written winning script as the proof. Play each with "
                      "interactive.play, then read the summaries together with measure.playtest.")),
    cpu_row("slides.write", model_output=NO_MODEL, image_label=("pptx", "v1"), state=FILES, seats=SEATS_LIGHT, wall=600,
            max_files=2, command=_ops_tools("slides_write_command"), encodes=False, declared=("out/deck.pptx", "out/deck.json"),
            params={"deck": Param("input", required=True), "images": Param("argv")},
            est=estimate(3, "call", "design estimate, not a live call: python-pptx writes a few boxes a slide"),
            guidance=("Writes a deck's slides and speaker notes as out/deck.pptx with python-pptx. deck is a JSON "
                      "file: {size: 16:9 (default) or 4:3, slides: [{title, bullets, notes, image}]}, 1 to 200 "
                      "slides. bullets is up to 12 lines, each a string or {text, level 0 to 2}; image names one of "
                      "images, the call's pictures, and is fitted whole beside the text, or under the title when "
                      "the slide has no lines. The title is 36 pt bold and the lines 22 pt, each piece its own box "
                      "on a blank layout, so the file opens the same in PowerPoint, Keynote and Google Slides and "
                      "can be edited there. out/deck.json gives each slide's words, lines and notes. It carries "
                      "text, pictures and notes, not a page's styling: for a designed deck build pages and use "
                      "web.pdf, and hand over the .pptx as the editable copy. Check the result with measure.slides.")),
    cpu_row("slides.marp", model_output=NO_MODEL, image_label=("marp", "v1"), state=FILES, seats=SEATS_LIGHT, wall=600, max_files=201,
            command=_ops_tools("slides_marp_command"), encodes=False,
            params={"deck": Param("input", required=True), "images": Param("argv"),
                    "format": Param("enum", choices=("pdf", "pptx", "html", "png"))},
            est=estimate(10, "call", "design estimate, not a live call: Chrome starts once and prints a few dozen slides"),
            guidance=("Turns a Markdown deck into slides with Marp CLI 4.5.1 (MIT) and prints them with the image's "
                      "Chrome. deck is one .md file: Marp's front matter (marp: true, theme default, gaia or uncover, "
                      "size 16:9 or 4:3, paginate, header, footer) and slides separated by a line that is --- alone; "
                      "directives in HTML comments (<!-- _class: lead -->, <!-- backgroundColor: ... -->) and "
                      "![bg](picture) backgrounds work. images are the pictures it names, by the same relative paths; "
                      "nothing is fetched, and emoji stay text. format pdf (default) writes out/deck.pdf, pptx "
                      "out/deck.pptx (each slide one picture: not editable text), html out/deck.html (one file), png "
                      "out/slides/slide.001.png and on. out/deck.json gives the slides counted from the Markdown and "
                      "the pages written; a count that differs fails the call. At most 200 slides. Check the PDF with "
                      "measure.slides. Best for a text-led talk or report deck written fast from Markdown, with a "
                      "theme. Not for an editable PowerPoint: use slides.write; not for a designed, animated deck: "
                      "build a page and use web.pdf or web.capture.")),
    cpu_row("terminal.record", model_output=NO_MODEL, image_label=("vhs", "v1"), state=FILES, seats=SEATS_LIGHT, wall=1800, default_wall=300,
            max_files=51, command=_ops_tools("terminal_record_command"), encodes=True,
            params={"tape": Param("input", required=True), "files": Param("argv"),
                    "format": Param("enum", choices=("mp4", "gif", "webm"))},
            est=estimate(15, "call", "design estimate, not a live call: a farm probe (12-14) recorded a 3.3 s 800x400 "
                         "tape in a few seconds on 16 vCPUs; the tape's own Sleep lines set the length"),
            guidance=("Records a terminal session from a VHS tape with charmbracelet/vhs 2.0.0 (MIT) behind ttyd 1.7.4 "
                      "(MIT), shown in the image's Chrome and encoded with FFmpeg. tape is one .tape file: Set lines "
                      "(FontSize, Width, Height, Theme, TypingSpeed, Padding, Framerate), Type \"...\", Enter, keys "
                      "(Backspace, Tab, Up, Down, Ctrl+C), Sleep 1s, Hide and Show, Wait. The commands it types run in "
                      "a real bash in the worker's sandbox with no internet; files are the scripts or data it reads, "
                      "by the same relative names. The worker owns the output: the tape's Output lines are dropped, "
                      "Source and Screenshot lines are refused, and format mp4 (default), gif or webm writes "
                      "out/terminal.<format>; out/terminal.json gives frames, size and seconds. Best for CLI "
                      "demos, README GIFs and tutorial clips of a command line. Not for a designed motion title: "
                      "build a page and use web.capture.")),
    cpu_row("image.hatch", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=PIXEL_FRAMES_MAX + 1, command=_ops_tools("image_hatch_command"), encodes=False,
            params={"frames": Param("argv", required=True), "spacing": Param("int", minimum=3, maximum=64),
                    "layers": Param("int", minimum=1, maximum=4), "angle": Param("float", minimum=0, maximum=180),
                    "weight": Param("float", minimum=0.05, maximum=1), "colours": Param("argv")},
            est=estimate(0.5, "image", "design estimate, not a live call: up to four numpy line patterns a 1080p frame"),
            guidance=("Turns tone into pen hatching, in numpy on CPU: the pen-and-ink and engraving pass for rendered or "
                      f"drawn frames. frames names 1 to {PIXEL_FRAMES_MAX} pictures of one size, in order. Lines run "
                      "spacing px apart (default 6) at angle degrees (default 45). A darker tone widens the lines; "
                      "layers (1 to 4, default 3) is how many directions the darkest tone gets: the first, its "
                      "cross at 90 degrees, then the two diagonals between, each starting where the tone passes one "
                      "more equal step. weight (default 0.6) is the widest a line grows, as a share of spacing: with "
                      "layers 1 and weight 1 the share of ink equals the tone's darkness. colours lists the ink then "
                      "the paper (#rrggbb each; default black on white). The pattern is fixed to the pixel grid, so "
                      "an animation's lines stay still while the tone moves under them. Lines are straight: they do "
                      "not bend round the form. Tone is the picture's stored luma, so grade first and render a clean "
                      "tone pass (no texture noise) for even lines. Alpha is kept. On video use spacing 6 or more at "
                      "1080p so the lines survive the encode. Writes out/frames/0001.png and on, and out/hatch.json "
                      "(the angles and each frame's share of ink).")),
    cpu_row("image.boil", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=120, max_files=PIXEL_FRAMES_MAX + 1, command=_ops_tools("image_boil_command"), encodes=False,
            params={"frames": Param("argv", required=True), "strength": Param("float", minimum=0, maximum=8),
                    "hold": Param("int", minimum=1, maximum=8), "tracings": Param("int", minimum=2, maximum=8),
                    "scale": Param("int", minimum=4, maximum=256), "count": Param("int", minimum=1, maximum=PIXEL_FRAMES_MAX),
                    "seed": Param("int", minimum=0, maximum=2 ** 31 - 1)},
            est=estimate(0.5, "image", "design estimate, not a live call: one numpy warp a 1080p frame"),
            guidance=("Line boil for drawn frames, in numpy on CPU: each frame is redrawn through one of a few wobbled "
                      "tracings, so a held drawing shimmers the way hand-traced animation does. frames names 1 to "
                      f"{PIXEL_FRAMES_MAX} pictures of one size, in order; one picture with count gives that many "
                      "frames of the held drawing (default one full cycle, hold times tracings). hold (default 2) is "
                      "how many frames a tracing stays, 2 for animation on twos; tracings (default 3) is how many "
                      "there are before the cycle repeats. strength (default 1.5) is the farthest a point moves, in "
                      "px: 1 to 2 for clean line art at 1080p, 3 or more reads as shaky. scale (default 24) is the "
                      "size of a wobble in px: small for jittery pencil, large for a slow swim. The same seed gives "
                      "the same tracings. Boil lines and flat shapes on a clear or flat ground, before compositing "
                      "over type or a screen that must stay sharp. Writes out/frames/0001.png and on, and "
                      "out/boil.json (which tracing each frame shows).")),
    cpu_row("image.datamosh", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            default_wall=300, max_files=PIXEL_FRAMES_MAX + 1, command=_ops_tools("image_datamosh_command"), encodes=False,
            params={"frames": Param("argv", required=True), "hold": Param("int", minimum=1, maximum=PIXEL_FRAMES_MAX),
                    "length": Param("int", minimum=1, maximum=PIXEL_FRAMES_MAX),
                    "block": Param("enum", choices=(8, 16, 32)), "search": Param("int", minimum=1, maximum=16)},
            est=estimate(4, "image", "design estimate, not a live call: a block search of 289 places a 1080p frame"),
            guidance=("Datamosh across a cut, computed on frames in numpy on CPU: the pixels of one held frame are "
                      "dragged by the motion of the frames after it, the melt a player shows when the key frame at "
                      "a cut is lost. No bitstream is edited, so the result is the same on every encoder. frames "
                      f"names 3 to {PIXEL_FRAMES_MAX} pictures of one size, in order: the end of the first shot, then "
                      "the second shot. hold (default 1) is the last clean frame, counted from 1; the frame after it "
                      "repeats it, and each later frame moves what is on screen by the block motion found between "
                      "that frame of the second shot and the one before. length is how many frames the effect "
                      "lasts (default to the end; 10 to 40 reads as a mosh); after it the clean frames return. "
                      "block (8, 16 or 32 px, default 16) is the size of a dragged square and search (default 8) "
                      "how many px a block may move a frame: fast motion needs a larger search and costs more. Cut "
                      "frames with video.frames first and join the result with ffmpeg.run. Writes "
                      "out/frames/0001.png and on, and out/datamosh.json (the mean move of each moshed frame).")),
    cpu_row("image.film_look", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            max_files=3, command=_ops_tools("film_look_command"), encodes=False,
            params={"look": Param("enum", required=True, choices=("warm_negative", "cool_negative", "print_contrast", "slide_vivid",
                                                                    "faded_archive", "night_tungsten", "bw_soft", "bw_hard")),
                    "image": Param("input"), "video": Param("input"), "strength": Param("float", minimum=0, maximum=1),
                    "grain": Param("float", minimum=0, maximum=1), "grain_size": Param("int", minimum=1, maximum=4),
                    "halation": Param("float", minimum=0, maximum=1), "size": Param("enum", choices=(17, 33, 65)),
                    "seed": Param("int", minimum=0, maximum=2_147_483_647)},
            est=estimate(4, "call", "design estimate, not a live call: one numpy pass over a 33-point lattice and one picture"),
            guidance=("Film-stock looks computed by code, with no trained weights. look names one of eight: "
                      "warm_negative, cool_negative, print_contrast, slide_vivid, faded_archive, night_tungsten, "
                      "bw_soft, bw_hard. Each is our own tone curve, black level, saturation and shadow and "
                      "highlight tints, named for the kind of stock it resembles, not measured from a maker's data. "
                      "Writes out/look.cube (33 points by default, or 17 or 65) for video.grade, FFmpeg lut3d or any "
                      "editor, and out/look.json with the look's numbers. image names a picture, up to 3840x2160, "
                      "and adds out/look.png: the look with halation (0 to 1, default 0.3: bright areas bleed a "
                      "red-orange glow) and grain (0 to 1, default 0.3, strongest in the mid-tones; grain_size 1 to "
                      "4 px; the same seed gives the same grain). strength (0 to 1, default 1) mixes the look with "
                      "the input. video names a clip instead (up to 1920x1080 and 120 s): the whole look on every frame in one call, "
                      "as out/look.mp4 (H.264, sound copied), each frame with its own grain draw so the grain moves. "
                      "A LUT holds the colour only, so the cube alone in video.grade or ffmpeg.run gives no grain. Apply to display-referred frames, after the grade is balanced; read the result "
                      "with measure.grade.")),
    cpu_row("measure.grade", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=2, command=_ops_tools("grade_measure_command"), encodes=False, declared=("out/grade.json", "out/scopes.png"),
            params={"image": Param("input", required=True), "reference": Param("input"), "style": Param("id")},
            est=estimate(2, "call", "design estimate, not a live call: histograms of one picture in numpy"),
            guidance=("A picture's grade as numbers and as scopes, in one call. out/grade.json gives, in per cent of "
                      "full scale: luma mean and median, black_point and white_point (the 1st and 99th "
                      "percentiles), contrast (the 90th less the 10th), the shares of pixels clipped to black and "
                      "to white (and channel, those with one channel at the top that are not white), saturation mean and 95th percentile, and the balance of shadows, mids and "
                      "highlights as red less green and blue less green, where 0 is neutral. palette gives the colours "
                      "(colours: 5 bits a channel, each holding 0.1 % of the pixels or more; top: up to 16 with their "
                      "shares) and texture gives edges (the share of pixels stepping over 8 % luma) and grain (twice "
                      "the noise's standard deviation away from edges), the readings style pages state. out/scopes.png holds "
                      "a luma waveform, a red, green and blue parade and a vectorscope side by side, 256 px high. "
                      "reference names a second picture (the frame before the grade, or the look to match): the "
                      "report then carries its numbers and how far each moved. It reads the picture's display "
                      "values as given, up to 3840x2160; for a clip take frames with video.frames and measure the "
                      "ones that matter. lines (ink: density, width_px, darkness, luma), tone (flat_share, smooth_share, "
                      "flat_steps: the cel steps) and hues (count of 30-degree sectors, chroma_share) read the "
                      "traits style pages name. style names a style with a signature (anime, toon-and-cel, "
                      "flat-vector, 2d-cut-out-and-rigged-puppet, isometric-and-miniature, "
                      "abstract-3d-motion-design, painted-watercolour-and-matte, photoreal-3d): the report then "
                      "carries signature {checks: [{id, ok, value, limit, trait}], failed, verdict}, and a take "
                      "that lacks the style's traits fails.")),
    # Build 28 adopted toolkits: Signalsmith Stretch through python-stretch (both MIT).
    cpu_row("audio.stretch", model_output=NO_MODEL, image_label=("audiostretch", "v1"), state=FILES, seats=SEATS_LIGHT, wall=1800,
            default_wall=180, max_files=1, command=_ops_tools("stretch_command"),
            params={"audio": Param("input", required=True), "duration_ratio": Param("float", minimum=0.25, maximum=4),
                    "semitones": Param("float", minimum=-24, maximum=24)},
            est=estimate(0.1, "input_second", "design estimate, not a live call: a 3 s stereo tone took well under a second on a laptop"),
            guidance=("Changes a sound's length without changing its pitch, or its pitch without changing its length, "
                      "with Signalsmith Stretch (frequency-domain, through python-stretch). audio is any audio or video "
                      "file of at most an hour; its first audio stream is read at its own rate and channels. "
                      "duration_ratio is the output's length over the input's (0.25 to 4: 1.25 makes it 25 percent "
                      "longer); semitones transposes (-24 to 24, fractions allowed); name at least one. Writes "
                      "out/stretch.wav at 24 bit and out/stretch.json with what was measured: both durations and "
                      "their ratio, and, where the sound has one clear dominant frequency, that frequency before and "
                      "after and the shift in semitones (null for noise or dense mixes). Formants move with the pitch, "
                      "so a voice shifted more than about 4 semitones sounds smaller or larger. Best for fitting music "
                      "or a voice line to a cut or a dub slot, and key changes of a track. Not for small speed-ups "
                      "inside an effect chain: use audio.fx tempo; not for trims, rate or loudness: use audio.process.")),
    # Build 22 adopted toolkits: c2pa-python (Content Authenticity Initiative, Apache-2.0 or MIT).
    cpu_row("media.credentials", model_output=NO_MODEL, image_label=("provenance", "v1"), state=FILES, seats=SEATS_LIGHT, wall=600,
            max_files=2, command=_ops_tools("credentials_command"), encodes=False,
            params={"file": Param("input", required=True), "mode": Param("enum", choices=("sign", "read")),
                    "cert": Param("input"), "key": Param("input"),
                    "alg": Param("enum", choices=("es256", "es384", "es512", "ps256", "ps384", "ps512", "ed25519")),
                    "source_type": Param("enum", choices=("algorithmicMedia", "trainedAlgorithmicMedia",
                                                          "compositeWithTrainedAlgorithmicMedia", "compositeSynthetic",
                                                          "composite", "digitalCapture")),
                    "title": Param("id")},
            est=estimate(3, "call", "design estimate, not a live call: two SHA-256 passes and one manifest over a 50 MB file"),
            guidance=("Signs Content Credentials (a C2PA manifest, through c2pa-python) into a finished file, or "
                      "reads them back. file is a .png, .jpg, .webp, .tif, .gif, .avif, .svg, .mp4, .mov, .m4a, "
                      ".wav, .mp3, .flac or .pdf of at most 2 GB. mode sign (the default) needs cert, a PEM file "
                      "holding the signer's certificate first and the CA certificates above it (C2PA refuses a "
                      "self-signed signer), and key, its unencrypted PEM private key; alg (default es256) must "
                      "match the key. The manifest names Render Box as the generator, the certificate's subject "
                      "as the signer, title (up to 64 letters, digits, - or _; default the file name), and how the file was made as an IPTC digital "
                      "source type: source_type algorithmicMedia (the default: drawn by code), "
                      "trainedAlgorithmicMedia (a generative model made it), compositeWithTrainedAlgorithmicMedia, "
                      "compositeSynthetic, composite or digitalCapture. A file that already carries credentials "
                      "keeps them as the parent of the new manifest (c2pa.opened, then c2pa.edited). Writes "
                      "out/signed<same suffix> and out/credentials.json: the state, intact (no code that breaks "
                      "the hash or the signature), the failure codes, the signer, the generator, the source type "
                      "and both files' SHA-256. The signed file is read back before it is kept: one that does not "
                      "read back whole fails. mode read writes only out/credentials.json (present false for a "
                      "file without credentials). Any later byte change, a re-encode, a resize or a crop breaks "
                      "the hash and reads back as not intact, so sign last, after the final transcode. The call has "
                      "no network: no time stamp is added, and trust is not judged here; a reader whose trust list "
                      "lacks your certificate's root shows signingCredential.untrusted while the file is intact. "
                      "The key reaches the call as an input and is neither kept nor written out. Best for "
                      "labelling delivered stills, clips and audio with who made them and how. Not for marks that "
                      "must survive a re-encode or a screenshot: use an invisible watermark.")),
    # Build 22 adopted toolkits: GeoCalib (ETH Zurich; code Apache-2.0, weights CC-BY-4.0, pulled on demand).
    cpu_row("image.calibrate", model_output=MODEL_DATA, state=READS, cacheable=True, seats=SEATS_HEAVY, wall=600,
            default_wall=180, max_files=2, command=_ops_tools("calibrate_command"), encodes=False,
            declared=("out/calibration.json", "out/horizon.png"),
            params={"image": Param("input", required=True), "focal_px": Param("float", minimum=10, maximum=100_000)},
            est=estimate(18, "call", "design estimate from a laptop CPU, not a hosted machine: 7 to 18 s a 640x480 "
                         "picture, loading the model included"),
            guidance=("A camera's focal length, roll and pitch from one photograph, with GeoCalib (ETH Zurich, code "
                      "Apache-2.0, weights CC-BY-4.0, 0.12 GB pulled on demand as the set geocalib-pinhole; credit "
                      "ETH Zurich where its numbers are published). A network reads the picture's up directions and "
                      "latitudes everywhere and a least-squares solve fits a pinhole camera and gravity to them, so no "
                      "straight lines are marked. image is a .png, .jpg, .webp or .tif from 64 px on its short side to "
                      "40 megapixels, read at 320 px. focal_px gives a known focal length in the picture's pixels (from "
                      "the lens and sensor) and the solve then fits roll and pitch alone. Writes out/calibration.json "
                      "in image.perspective's terms: horizon_y_at_left_and_right, roll_deg (positive when the "
                      "horizon's right end is lower), pitch_deg (positive looks down), focal_px, fov_x_deg, fov_y_deg, "
                      "uncertainty (one standard deviation for roll, pitch and focal), and gravity_camera; and "
                      "out/horizon.png, the picture with its horizon drawn in red. On a synthetic room it found roll "
                      "within 0.2 and pitch within 0.7 degrees, and the focal length within 4 % on tilted views but "
                      "22 % off on a level, wide-open view, where perspective says little about the lens: give "
                      "focal_px when it is known. It assumes the lens axis at the middle, square pixels and no lens "
                      "distortion, so undistort wide-angle footage first, and a cropped or rotated picture breaks the "
                      "first. Give fov_x_deg to image.geometry and the pitch, roll and focal length to blender.render "
                      "or matte.render's camera. Answers WEIGHTS_NOT_MIRRORED:geocalib-pinhole until the set is "
                      "mirrored. Best for matching a CG camera to a single photograph or plate frame with no marked "
                      "lines. Not for a moving shot: use video.camera_solve.")),
    # Lane gaps (Build 13): a 16-bit print file, a watercolour wash, spring follow-through, a layered drawing as a rig.
    cpu_row("image.print_export", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=2, command=_ops_tools("print_export_command"), encodes=False,
            params={"image": Param("input", required=True), "lut": Param("input"),
                    "format": Param("enum", choices=("tiff", "png")), "dpi": Param("int", minimum=72, maximum=2400),
                    "output_profile": Param("input"), "source_profile": Param("input"),
                    "intent": Param("enum", choices=("perceptual", "relative", "saturation", "absolute")),
                    "black_point": Param("bool")},
            est=estimate(4, "call", "design estimate, not a live call: one numpy pass over a picture and one file written"),
            guidance=("Writes a still at 16 bits a channel for print, with an optional grade applied in float first. "
                      "image is the picture; lut names a 3D .cube (video.grade's, image.film_look's, "
                      "image.palette_lut's or color.ocio_lut's), read with trilinear interpolation before the one "
                      "rounding to 16 bits, so a grade that squeezes the range keeps every step of the source "
                      "where an 8-bit file would band. format tiff (default) writes out/print.tif, an uncompressed "
                      "baseline TIFF; png writes out/print.png. dpi (default 300) is stored in the file. "
                      "out/print.json gives the size in px and in mm at that dpi, levels_in, levels_out and "
                      "levels_at_8_bits per channel (distinct values: out against 8 bits is what the 16 bits "
                      "saved) and the file's SHA-256. A 16-bit greyscale source keeps its 16 bits; any other "
                      "source is read at 8 bits a channel and its alpha is dropped. output_profile names an ICC "
                      "profile (an RGB or CMYK printer profile, .icc or .icm) to convert to through LittleCMS "
                      "(Pillow's ImageCms): from source_profile, else the picture's embedded profile, else built-in "
                      "sRGB; intent perceptual (default), relative, saturation or absolute; black_point (default "
                      "true) is black point compensation. The output profile is embedded in the file; a CMYK profile "
                      "writes a four-channel TIFF and refuses png. print.json's colour names the profiles and intent "
                      "and gives out_of_gamut_share (pixels whose round trip moves more than 3 delta E). No profile "
                      "is bundled: pass one. Without output_profile nothing is converted or embedded. "
                      "Up to 36 megapixels.")),
    # Build 22: a deck's press sheets, cards imposed with their bleed and crop marks outside the grid.
    cpu_row("image.print_sheet", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=18, command=_ops_tools("print_sheet_command"), encodes=False,
            declared=("out/sheets.pdf", "out/sheets.json", "out/pages/"),
            params={"images": Param("argv", required=True), "back": Param("input"),
                    "card_mm": Param("numbers", minimum=5, maximum=1000, max_items=2), "bleed_mm": Param("float", minimum=0, maximum=10),
                    "sheet": Param("enum", choices=("a4", "letter", "a3", "sra3", "tabloid")), "sheet_mm": Param("numbers", minimum=5, maximum=1000, max_items=2),
                    "gutter_mm": Param("float", minimum=0, maximum=30), "dpi": Param("int", minimum=72, maximum=1200),
                    "mark_offset_mm": Param("float", minimum=0, maximum=20),
                    "mark_length_mm": Param("float", minimum=1, maximum=20),
                    "mark_weight_pt": Param("float", minimum=0.1, maximum=2)},
            est=estimate(3, "call", "design estimate, not a live call: Pillow pastes each card once and writes each page"),
            guidance=("Imposes card faces on press sheets with their bleed and crop marks, the print step of a card "
                      "deck. images names 1 to 144 faces in deck order (PNG, JPEG, WebP or TIFF); card_mm is the trim "
                      "size [width, height] in mm (default [63, 88], poker; [70, 120] tarot) and bleed_mm the art beyond the trim on "
                      "each side (default 3). A face shaped like trim plus bleed is placed as it is; one shaped like "
                      "the trim alone gets its bleed by mirroring its outer strip (the report says mirrored); any other "
                      "shape is refused. sheet is a4 (default), letter, a3, sra3 or tabloid, or sheet_mm any [width, height]; the "
                      "grid holds as many cards as fit, on whichever orientation holds more, gutter_mm apart (default "
                      "twice the bleed; 0 butts the cards so neighbours share each cut, nine poker cards on A4), centred. Crop marks sit on every trim line outside the grid: each "
                      "starts mark_offset_mm (default 3, never less than the bleed, so no mark prints on art) beyond "
                      "the grid's outer trim edge and runs mark_length_mm (default 5) outward, mark_weight_pt (default "
                      "0.25) wide, black (all inks on a CMYK page). back names one card back: after each face sheet "
                      "comes a back sheet with its columns mirrored, for printing both sides and flipping on the long "
                      "edge. Writes out/sheets.pdf (every page at dpi, default 300), out/pages/sheet-01.png and on, one a "
                      "page (TIFF when every input is CMYK), and out/sheets.json: sheet and card sizes in mm and px, "
                      "columns, rows, cards a sheet, every card's trim box in mm and every mark as a segment in mm "
                      "from the sheet's top left. Up to 16 pages a call. Best for the press or print-and-play sheets "
                      "of cards, tiles or tokens of one size. Not for a contact sheet to look at: use image.sheet; "
                      "not for colour conversion: send a page to image.print_export.")),
    # Build 22: a sticker's die-cut rim and cut line, fitted and encoded under a platform's size and byte limits.
    cpu_row("image.die_cut", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=3, command=_ops_tools("die_cut_command"), encodes=False,
            **_files(("out/die_cut.json", "out/cut.svg", "out/sticker.png", "out/sticker.webp"),
                     {"out/sticker.png": lambda p: p.get("format") == "png", "out/sticker.webp": lambda p: p.get("format") != "png"}), rule="declared",
            params={"image": Param("input"), "frames": Param("argv"), "fps": Param("int", minimum=1, maximum=30),
                    "rim": Param("int", minimum=0, maximum=64), "rim_colour": Param("enum", choices=("white", "black")),
                    "shadow": Param("bool"), "platform": Param("enum", choices=("telegram", "whatsapp", "custom")),
                    "size": Param("int", minimum=32, maximum=4096), "max_kb": Param("int", minimum=1, maximum=10240),
                    "format": Param("enum", choices=("png", "webp"))},
            est=estimate(3, "call", "design estimate, not a live call: a disc dilation, one trace and up to ten encodes"),
            guidance=("Gives a sticker its die-cut rim and cut line and writes it under a platform's size and byte "
                      "limits, in our own numpy and Pillow code with no weights. image is one cut-out on a "
                      "transparent ground (an opaque picture is refused: cut it out first with image.cutout); frames "
                      "(2 to 90, in order) instead writes one looping animated WebP at fps (default 15). The subject's "
                      "alpha is grown by a disc of rim px at the output size (default 12), so the border is the same "
                      "width all round with round corners, painted rim_colour (white default, black) under the "
                      "subject, with an optional soft drop shadow; an animation's rim grows from the union of all its "
                      "frames, so the outline holds still. out/cut.svg is the outer edge of each piece of the rim as "
                      "a closed path in the output's pixels: the die line for a printed sheet. platform telegram (one "
                      "side exactly 512 px, the other at most 512, PNG or WebP, at most 512 KB; static only, since "
                      "its animated stickers are WEBM or TGS), whatsapp (512x512 WebP, at most 100 KB static or 500 KB "
                      "animated, the subject kept 16 px inside the edge) or custom with size (the longest side) and "
                      "max_kb. The file is written lossless first; over the limit a PNG is reduced to 256 colours and "
                      "a WebP steps its quality down from 95 to 40. out/die_cut.json gives the size, bytes, limit, "
                      "the setting that fitted, the rim width, the subject's box, the pieces of the rim (a die cut "
                      "wants one) and fits; a file still over the limit, a rim in two pieces or a subject in the "
                      "margin is written and named in problems, never hidden. Best for messaging stickers and the die "
                      "line of a sticker sheet. Not for a whole sheet of stickers to print: lay them out with "
                      "image.print_sheet; not for a video sticker: use media.transcode.")),
    # Build 22: speech balloons placed on a comic page or webtoon strip, with tails and a checked reading order.
    cpu_row("comic.balloons", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=3, command=_ops_tools("comic_balloons_command"), encodes=False,
            declared=("out/balloons.svg", "out/balloons.png", "out/balloons.json"),
            params={"layout": Param("input", required=True), "font": Param("input"),
                    "font_px": Param("int", minimum=8, maximum=200), "tail_gap": Param("float", minimum=0, maximum=400),
                    "direction": Param("enum", choices=("ltr", "rtl", "vertical"))},
            est=estimate(2, "call", "design estimate, not a live call: a grid search of positions for each line"),
            guidance=("Places speech balloons on a comic page or a webtoon strip, points each tail at its speaker and "
                      "checks the reading order, in our own Python with Pillow and no weights. layout is a JSON file: "
                      "page {width, height} in px, panels (id and box [x0, y0, x1, y1]), lines in script order (panel, "
                      "text, kind speech, thought, shout or caption, and for all but captions speaker, the [x, y] of "
                      "the speaker's mouth), and optional keep_out boxes (faces, hands) no balloon may cover. "
                      "direction is ltr (default), rtl (manga) or vertical (a webtoon strip). Panels are read in rows "
                      "top to bottom, each row along the direction (vertical: by top edge); the panel order is "
                      "reported, and a script that visits panels in another order is named. Each line is wrapped so "
                      "its balloon is about 1.6 times as wide as tall at font_px (default 32, in the font given, "
                      "else DejaVu Sans) and placed by searching positions in its panel: inside it, covering no "
                      "speaker, keep_out box or other balloon, read after the panel's previous balloon (lower, or "
                      "level and further along), then as high and as near its speaker as it can be; a caption sits in "
                      "the panel's first corner. A tail is a narrow triangle that stops tail_gap px (default 24) short "
                      "of the speaker; a thought gets three shrinking circles; a shout a heavier line. The reading "
                      "order is then read back from the placed boxes alone and compared with the script. Writes "
                      "out/balloons.svg (balloons and tails as shapes, lettering as live text lines, to lay over the "
                      "art), out/balloons.png (the same on a transparent page) and out/balloons.json (panel order, "
                      "reading order, order_ok, every balloon's box, centre, tail tip and lines, the tails' angle "
                      "error, overlaps, covered speakers and problems; ok only when nothing failed). Up to 200 lines. "
                      "Best for the balloons and lettering layer of a comic page or strip from its script. Not for "
                      "checking text fit and contrast on the finished page: use measure.layout; not for captions on "
                      "a video: use audio.transcribe for the words and ffmpeg.run to burn them in.")),
    cpu_row("image.watercolour", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
            max_files=2, command=_ops_tools("watercolour_command"), encodes=False,
            declared=("out/watercolour.png", "out/watercolour.json"),
            params={"image": Param("input", required=True), "bleed": Param("float", minimum=0, maximum=1),
                    "edge": Param("float", minimum=0, maximum=1), "paper": Param("float", minimum=0, maximum=1),
                    "flatten": Param("int", minimum=0, maximum=4), "seed": Param("int", minimum=0, maximum=2_147_483_647)},
            est=estimate(6, "call", "design estimate, not a live call: median passes, one warp and one numpy pass at 1080p"),
            guidance=("Repaints a still as a watercolour wash, in our own numpy and Pillow code with no trained "
                      "weights. flatten (0 to 4, default 2) is how many median passes remove small detail. bleed "
                      "(0 to 1, default 0.5) wobbles and softens every edge, as pigment runs in wet paper. edge "
                      "(default 0.5) darkens the border of each colour area, where pigment collects as a wash "
                      "dries. paper (default 0.4) varies the pigment with a paper grain and a slow turbulence. "
                      "Edge and paper are one pigment density a pixel, applied with the density formula of "
                      "Bousseau and others' watercolour paper (2006): more pigment darkens a mid colour and "
                      "leaves white paper white. seed fixes the grain and the wobble: the same call gives the "
                      "same pixels. Writes out/watercolour.png and out/watercolour.json (the settings, the "
                      "density's range, how far edges moved). Up to 3840x2160. For brush strokes use image.paint; "
                      "for a film run it on each frame with one seed and expect the bleed to hold still while "
                      "the picture moves under it.")),
    cpu_row("image.cel_ink", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=2, command=_ops_tools("cel_ink_command"), encodes=False,
            declared=("out/cel_ink.png", "out/cel_ink.json"),
            params={"image": Param("input", required=True), "regions": Param("input"),
                    "tones": Param("int", minimum=0, maximum=3), "line_px": Param("float", minimum=0, maximum=12),
                    "silhouette": Param("float", minimum=1, maximum=3), "line_colour": Param("id"),
                    "shadow_shift": Param("float", minimum=0, maximum=40), "keep_background": Param("bool")},
            est=estimate(4, "call", "design estimate, not a live call: region labels and one numpy pass at 1080p"),
            guidance=("Turns a soft render or drawing into cel tones with ink lines, in our own numpy and Pillow "
                      "code: the toon, anime, comic and cut-out look on any route, Cycles included, where Freestyle "
                      "lines or Shader to RGB are missing. Each region (an object or material) gets tones (2 by "
                      "default, 3, or 0 to keep its shading) as flat fills: the lit colour, and a shadow moved "
                      "shadow_shift degrees toward blue (default 15) with saturation up and value times 0.68, not a "
                      "darker grey. Lines (line_px, default 2.5 at 1080p, scaled with the picture) go on every "
                      "region edge, silhouette times wider (default 1.5) where a region meets the background; "
                      "line_colour is tint (60 % darker than the fill beside it, the anime line) or an rrggbb "
                      "colour without the # (141414 for toon). regions names a matte of flat colours, one an object or "
                      "material (a Blender object-ID render: emission, one sample, filter size 0), so edges are "
                      "exact; without it regions come from the picture's hue and saturation, so a shadow stays "
                      "inside its material. keep_background (default true) leaves the region touching the border "
                      "as it is, for a painted plate. Writes out/cel_ink.png and out/cel_ink.json (regions, the ink "
                      "and silhouette shares). Up to 3840x2160; for a film run it on each frame with the same "
                      "settings. Check the result with measure.grade style toon-and-cel or anime.")),
    cpu_row("motion.spring", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=2, command=_ops_tools("spring_command"), encodes=False,
            params={"chains": Param("input", required=True)},
            est=estimate(3, "call", "design estimate, not a live call: eight numpy steps a frame for each chain"),
            guidance=("Follow-through for capes, straps, skirts, tails, hair and ears: chains of fixed-length "
                      "links that hang from an anchor the animation moves, lag when it starts, swing past when it "
                      "stops and settle. chains names a render.spring_chains.v1 JSON file, in screen pixels with "
                      "y down: fps, frames (up to 7200), gravity ([0, 980] by default; at 400 px a metre real "
                      "gravity is 3924), warmup seconds before frame 0 (default 1, so the chain starts settled), "
                      "and 1 to 32 chains {id, anchor [[f, x, y] or [f, x, y, rot]], links [length, ...] (1 to "
                      "16), rest_angle or rest (degrees clockwise from pointing right: 90 hangs down), stiffness "
                      "(0 a rope to 1; 0.1 by default), damping (0 to 1, 0.6 by default), parts? (one puppet "
                      "part a link)}. Anchor keys are linear between frames; rot turns the rest pose with the "
                      "body. Writes out/spring.json (every node and link angle each frame, the tip's largest lag, "
                      "stretch_px, which is 0, and settled) and, for chains that name parts, "
                      "out/spring.curves.jsonl: rot rows puppet.render takes as curves, each part the child of "
                      "the one before. The same file gives the same motion. It knows no collisions: for cloth "
                      "that wraps a body use cloth.drape.")),
    cpu_row("puppet.from_layers", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600,
            max_files=67, command=_ops_tools("puppet_layers_command"), encodes=False,
            params={"drawing": Param("input", required=True), "fps": Param("int", minimum=1, maximum=60)},
            est=estimate(4, "call", "design estimate, not a live call: Pillow reads, trims and writes each layer"),
            guidance=("Turns a layered drawing into the rig puppet.render draws. drawing is an OpenRaster file "
                      "(.ora, which Krita, GIMP and MyPaint export) of up to 64 visible layers. Each visible layer "
                      "becomes a part trimmed to its opaque pixels; the layer's name is the part's id, and "
                      "id@parent makes it a child of that part. A layer named id.pivot is not drawn: the middle "
                      "of what is painted on it is where id turns. Without one a part turns about the middle of "
                      "where its box overlaps its parent's, or its own middle. Parts draw in the drawing's order. "
                      "Writes out/rig.json (render.puppet_rig.v1 at the drawing's size, a white background to "
                      "change in the file, fps 24 unless fps says otherwise), out/parts/<id>.png and "
                      "out/layers.json: each part's box and where its pivot came from, and rest_matches_drawing, "
                      "the parts put back from the rig compared with the drawing pixel for pixel (the call fails "
                      "when they differ). Pass the rig and the parts to puppet.render under the names the rig "
                      "uses (parts/<id>.png). Layer opacity is baked in; other blend modes are named, not kept.")),
    cpu_row("image.perspective", model_output=NO_MODEL, image_label=("lanegaps", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=2, command=_ops_tools("perspective_command"), encodes=False, declared=("out/perspective.json",),
            params={"lines": Param("input"), "image": Param("input")},
            est=estimate(2, "call", "design estimate, not a live call: one small numpy solve"),
            guidance=("A painting's or photograph's horizon, focal length and camera tilt from lines parallel in its "
                      "world, by projective geometry in numpy. image names a picture to find them in: its straight "
                      "edges are grouped by where they meet, written as out/lines.json beside the answer (a hard-edged "
                      "scene of buildings, rooms or roads reads well; soft or curved edges find too few, so mark them). "
                      "Or mark them yourself: lines names a render.perspective_lines.v1 JSON file: size [w, h] and groups [{axis, lines "
                      "[[x1, y1, x2, y2], ...]}], in pixels from the top left. A group holds 2 to 64 lines that are "
                      "parallel in the painted world; axis x and y are two horizontal directions at right angles "
                      "(two walls, a road and a kerb across it), up is vertical. Give at least two groups. "
                      "Writes out/perspective.json: each group's vanishing point and spread_deg (how far its "
                      "lines miss meeting: under half a degree is a consistent drawing), "
                      "horizon_y_at_left_and_right, roll_deg, focal_px, fov_x_deg, fov_y_deg and pitch_deg "
                      "(positive looks down). What the groups cannot fix is null and named in unknown: a "
                      "one-point view, whose second direction never converges, has a horizon and no focal "
                      "length. It assumes the lens axis at the picture's middle, which a cropped painting "
                      "breaks. Give fov_x_deg to image.geometry, and the focal length and pitch to the camera "
                      "that matte.render or blender.render projects the painting from.")),
    # LightGlue with DISK (cvg/LightGlue and cvlab-epfl/disk through kornia, Apache-2.0; weights pulled on demand).
    cpu_row("image.match", model_output=MODEL_DATA, state=READS, cacheable=True, seats=SEATS_HEAVY, wall=600,
            default_wall=180, max_files=2, command=_ops_tools("match_command"), encodes=False,
            declared=("out/matches.json", "out/matches.png"),
            params={"image_a": Param("input", required=True), "image_b": Param("input", required=True),
                    "model": Param("enum", choices=("homography", "fundamental", "none")),
                    "max_points": Param("int", minimum=64, maximum=8192),
                    "long_side": Param("int", minimum=256, maximum=2048),
                    "min_confidence": Param("float", minimum=0, maximum=0.99),
                    "ransac_px": Param("float", minimum=0.5, maximum=50)},
            est=estimate(20, "call", "design estimate, not a live call: DISK and LightGlue on two 1024 px pictures "
                         "on CPU, loading both networks included"),
            guidance=("The points two pictures share, with LightGlue (ETH Zurich and Microsoft) pairing DISK keypoints "
                      "(EPFL) through kornia: code and weights Apache-2.0, 0.05 GB pulled on demand as the set "
                      "lightglue-disk. image_a and image_b are .png, .jpg, .webp or .tif from 32 px on the short "
                      "side to 40 megapixels, read at long_side px (default 1024); max_points keypoints each "
                      "(default 2048). Pairs under min_confidence (default 0.2) are dropped; a MAGSAC fit then keeps "
                      "the pairs one geometry explains: model homography (default: a flat surface or a camera that "
                      "only turns), fundamental (any rigid scene seen from two places) or none. Writes "
                      "out/matches.json (render.match.v1: every pair in each picture's own pixels with its "
                      "confidence and inlier flag, the 3x3 matrix, inliers, inlier_share and, for a homography, the "
                      "inliers' median error in px) and out/matches.png, the two pictures side by side with the "
                      "300 surest pairs drawn, green inliers and red outliers. Refused when fewer pairs than the "
                      "model needs reach the confidence. Answers WEIGHTS_NOT_MIRRORED:lightglue-disk until the set "
                      "is mirrored. Best for registering a plate to a reference, a sign or poster insert across a "
                      "cut, or checking two renders show the same place. Not for tracking points through a whole "
                      "shot: use video.point_track; not for a camera from surveyed marks: use image.camera_pose.")),
    cpu_row("report.build", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=3, command=_ops_tools("report_build_command"), encodes=False,
            declared=("out/report.pdf", "out/report.typ", "out/report.json"),
            params={"doc": Param("input", required=True), "numbers": Param("input", required=True),
                    "figures": Param("argv")},
            est=estimate(2, "call", "design estimate, not a live call: one Typst compile of a few pages"),
            guidance=("Builds an engineering report PDF from measured numbers, figures and your prose, so no number is "
                      "typed by hand. doc is a JSON file: title, optional author, and sections, each with a heading, "
                      "text in which every number is written {{name}}, optional figures (file names from figures, or "
                      "objects with file and caption, whose caption may cite {{name}} too) and an optional table (a list "
                      "of number names). numbers is a JSON object of named numbers: a plain value or an object with "
                      "value, unit, interval [low, high], digits (significant figures, default 3) and source (the run or "
                      "file it came from, shown in tables). figures lists the call's PNG, JPEG or SVG pictures. A {{name}} "
                      "the numbers file lacks, or a figure the call does not name, refuses the call. Writes out/report.pdf "
                      "(Typst, A4), out/report.typ (its source) and out/report.json: every number as shown with the "
                      "sections that cite it, the numbers never cited, the figures used, and checks (every number from "
                      "the file, each written form in the source, every figure cited). Make the numbers with "
                      "physics.measure, measure.convergence or sandbox.run first.")),
    cpu_row("notebook.grade", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, seats=SEATS_LIGHT, wall=900,
            max_files=2, command=_ops_tools("notebook_grade_command"), encodes=False,
            **_files(("out/grade.json", "out/lab.html"),
                     {"out/lab.html": lambda p: p.get("lab_page")}),
            params={"tests": Param("input", required=True), "submissions": Param("argv", required=True),
                    "must_pass": Param("argv"), "must_fail": Param("argv"),
                    "timeout": Param("int", minimum=1, maximum=600), "lab_page": Param("bool")},
            est=estimate(1, "call", "design estimate, not a live call: each submission runs once in its own Python"),
            guidance=("Runs lab submissions and grades them: the notebook runner and autograder of a course lab. "
                      "submissions lists 1 to 16 Jupyter notebooks (.ipynb) or Python files; each runs top to bottom "
                      "in a fresh graphics Python (numpy, scipy and the image's simulation packages) with a time limit "
                      "of timeout seconds (default 120); IPython magics and shell lines are dropped and counted. tests is "
                      "a Python file of test_ functions that read what the submission defined as sub (sub.solve(3)); "
                      "each is reported pass or fail with its assertion message, so a wrong answer is named. must_pass "
                      "names the submissions that must pass every test (the solution), must_fail those that must fail "
                      "one (the starter, known wrong answers); verdict is pass when each did, graded when neither is "
                      "given. lab_page true also writes out/lab.html: the first submission and the tests on one page "
                      "that runs them in the reader's browser with Pyodide (numpy cells; cells that need a native "
                      "simulator run only here). out/grade.json gives, per submission, cells, whether it ran, its error, "
                      "every test, the score and the wrong tests.")),
    cpu_row("physics.compose", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=SOURCE, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=3, command=_ops_tools("scene_compose_command"), encodes=False,
            declared=("out/scene.xml", "out/resets.json", "out/scene.json"),
            params={"scene": Param("input", required=True), "seed": Param("int", minimum=0, maximum=2**31 - 1),
                    "resets": Param("int", minimum=1, maximum=1000), "clearance": Param("float", minimum=0, maximum=0.5)},
            est=estimate(1, "call", "design estimate, not a live call: plain Python placement and an XML write"),
            guidance=("Composes a robot task scene as MuJoCo MJCF from a fixture library and samples its resets. scene is "
                      "a JSON file: fixtures, each with kind, name, pos [x, y] in metres, yaw in degrees and optional "
                      "size overrides; objects, each with name, shape (box, cylinder or sphere), size (MuJoCo half-sizes), "
                      "mass, count and on (a fixture, a fixture.surface such as shelf.level2, or floor); cameras, each "
                      "with name, pos and look_at; an optional robot {file} to include; an optional floor [half x, half "
                      "y]. The library: table, shelf (levels), bin, conveyor (a belt on a slide joint with a velocity "
                      "actuator), pallet_rack, pallet, guard (a fence panel), and articulated furniture: cabinet (hinged "
                      "door), drawer_unit (sliding drawers), door (a leaf on a hinge in a frame) and lidded_box (hinged "
                      "lid), each with its handles and joint limits. A kitchen: counter, sink (basin, tap lever), stove (four "
                      "burners and knobs), oven, microwave, fridge, dishwasher (two racks), kitchen_drawers and "
                      "wall_cabinet, with doors, racks, drawers and knobs on limited joints that are 0 when shut, fronts "
                      "facing -y. A fixture's on (counter.top) stands it on another, pos and yaw from that surface's "
                      "middle. An object may give kind instead of shape: mug, bowl, plate, pan, spoon, fork or knife, "
                      "hollow where the real one is, with typical mass and friction; friction on any object is the "
                      "pair's. Kitchen insides and vessels are sites (fridge_inside, mug_inside) for task.check. "
                      "drive_joints true adds a position servo to each kitchen joint: raise its ctrl over a second, not "
                      "at once. Fixtures that overlap refuse the call. "
                      "resets (default 20) poses are drawn with seed so no two objects on a surface overlap within "
                      "clearance (default 0.01 m). Writes out/scene.xml (the first reset as body poses, the first 100 "
                      "resets as keyframes unless a robot is included), out/resets.json and out/scene.json: every "
                      "fixture's support surfaces, every joint with its range, the share of valid resets and the "
                      "library. Settle it with physics.run (kinetic energy, penetration) and prove the success test "
                      "with physics.control; physics.batch runs the resets.")),
    cpu_row("task.check", model_output=NO_MODEL, image_label=("kitchen", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120,
            max_files=2, command=_ops_tools("task_check_command"), encodes=False, declared=("out/task.json", "out/samples.csv"),
            params={"model": Param("input", required=True), "trace": Param("input", required=True), "goal": Param("input", required=True),
                    "row": Param("int", minimum=0, maximum=65_535), "points": Param("input"), "series": Param("input"),
                    "labels": Param("input"), "particle_ml": Param("float", minimum=0.000001, maximum=1000),
                    "sync_s": Param("float", minimum=0, maximum=10)},
            est=estimate(2, "call", "estimate from a hosted trial, 21 Dec 2026: four goals of 20 states each took about a second together"),
            guidance=("Says whether a task is done, by plain predicates over the states a run recorded, and which predicate "
                      "fails. model is the MJCF, trace a physics.run out/rows.npz (row picks one, default 0) or one "
                      "physics.control out/obs.json. goal is a JSON file {goal, when, samples}: when is final (default), "
                      "ever, always or a time in seconds; goal is an atom {\"is\": name, ...} or and, or, not and held "
                      "{seconds, of} over them. Atoms: inside {a, region, share, gap}: the share of the body's bounding-box "
                      "corners in a site grown by gap (2 mm) (1: all; 0: its centre of mass); on_top {a, b}: b pushes a up from below; "
                      "touching {a, b}; open and closed {joint, share}: 0.9 and 0.05 of the way from shut to its far "
                      "limit; joint {joint, lo, hi}; grasped {a, fingers, lifted}: two finger bodies press from opposite "
                      "sides and nothing else holds it up; upright {a, degrees}; still {a, speed, spin}; near {a, b, "
                      "within}. filled {region, lo, hi, of, gap} and spilled {regions, hi, below, gap} read points, an .npz of "
                      "positions [sample, particle, 3] and t from a fluid run (of region compares with the region's own "
                      "volume by particle_ml); sliced {link, pieces} counts the connected pieces of points, or of the "
                      "bodies a prefix names; cooked {series, at_least, seconds, at_most} reads a named curve of series, "
                      "a JSON of t and temperatures: held at the temperature for so long without a break. points and a "
                      "state must lie within sync_s (0.05). labels, a person's own marks {\"goal\": {\"<sample>\": true}}, "
                      "adds how often the verdict agrees. Writes out/task.json (success, when each predicate held and the "
                      "numbers it was judged by) and out/samples.csv. physics.compose writes the regions as sites.")),
    cpu_row("contact.drake", model_output=NO_MODEL, image_label=("drake", "1-60-0"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300,
            max_files=2, command=_ops_tools("contact_drake_command"), encodes=False, declared=("out/contact.json", "out/contact.csv"),
            params={"model": Param("input", required=True), "scene": Param("input", required=True)},
            est=estimate(5, "call", "estimate from hosted trials, 21 Dec 2026: a 1.2 s grip took 0.9 s and a slide angle to 0.25 degrees 3 s"),
            guidance=("Checks friction and grasps with a contact that has an area: Drake's hydroelastic contact, where two "
                      "shapes meet over a patch with a pressure across it. model is an MJCF, URDF or SDF of one file and primitive "
                      "shapes. scene is a JSON file: watch [{body, on}], the pairs to measure (on may be world); surface "
                      "{friction, modulus in Pa (1e7), rigid, dissipation, resolution_m (0.01)} for every shape and "
                      "surfaces {name or pattern: the same} for some; forces {joint: newtons} held constant (a grip); "
                      "start {joint: value}; weld [bodies fixed to the world]; tilt {axis, degrees}; time {seconds (1), "
                      "dt (0.001), settle_s (0.2)}. slide {body, on, axis, lo, hi, tol} instead searches the tilt at which "
                      "body starts to slide. out/contact.json gives each pair's slip since settle_s, turn, normal and "
                      "friction force, patch area, greatest pressure and friction_used (1 is the edge of sliding), and "
                      "the slide angle; out/contact.csv the same over time. Drake joins two frictions a and b as 2ab/(a+b), "
                      "MuJoCo takes the larger, so a grip tuned there can slip here; the pair's value is reported. "
                      "A triangle mesh is rigid, and two rigid shapes meet at points only: the report warns. A wall "
                      "thinner than the squeeze is pressed from both sides, so give a cup a solid stand-in. Proved: a box at friction "
                      "0.2, 0.5 and 0.8 slides within 0.2 degrees of atan(friction); 5 N at friction 0.5 holds 0.3 kg with "
                      "under 0.1 mm of slip, and 2.5 N drops it. The open image holds no Drake and answers NOT_IN_IMAGE: there use "
                      "physics.run with friction, condim 4 and priority 1 on the held shapes and an elliptic cone.")),
    cpu_row("physics.assemble", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=SOURCE, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=3, command=_ops_tools("physics_assemble_command"), encodes=False,
            declared=("out/assembly.xml", "out/assembly.urdf", "out/assembly.json"),
            params={"assembly": Param("input", required=True), "meshes": Param("argv", required=True),
                    "free_base": Param("bool"), "scale": Param("float", minimum=0.0001, maximum=1000)},
            est=estimate(1, "call", "design estimate, not a live call: one pass over each mesh's triangles"),
            guidance=("Joins part meshes into one assembly with joints, written as MuJoCo MJCF and as URDF. assembly is "
                      "a JSON file: name, optional base_pos, and parts, each with name, mesh (one of meshes: the call's "
                      ".stl or .obj inputs, such as cad.build writes, all in the assembly's coordinates), density in "
                      "kg/m3 (default 1000), parent (absent on the one base) and joint {type fixed, hinge or slide, axis, "
                      "anchor (the joint's point, assembly coordinates), range, damping, effort, velocity}. Each part's "
                      "mass, centre of mass and inertia tensor are integrated from its closed mesh, so an open or "
                      "inside-out mesh refuses the call, as do a cycle or a second base. A closed chain (four-bar, "
                      "parallel gripper, delta) adds loops [{a, b, anchor, solref}]: each joins two parts at one point "
                      "with a MuJoCo connect equality and a site on each side (loopN_a, loopN_b) to measure how far it "
                      "opens; URDF keeps the tree only. scale multiplies every mesh "
                      "(0.001 for millimetres). free_base gives the base a free joint. Writes out/assembly.xml (bodies at "
                      "their joint anchors, the meshes named beside it), out/assembly.urdf and out/assembly.json (each "
                      "part's mass, volume, centre of mass and inertia, the total mass, the moving joints). Run it with "
                      "physics.run; check the URDF with robot.check.")),
    cpu_row("measure.odometry", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300,
            max_files=1, command=_ops_tools("odometry_command"), encodes=False, declared=("out/odometry.json",),
            params={"log": Param("input", required=True), "wheel_radius": Param("float", required=True, minimum=0.001, maximum=10),
                    "track_width": Param("float", required=True, minimum=0.01, maximum=20)},
            est=estimate(1, "call", "design estimate, not a live call: two small least-squares fits and two replays"),
            guidance=("Measures the odometry and IMU residuals of a differential-drive base (wheeled, or tracked as an "
                      "equivalent) and fits the values that remove them. log is a CSV with a header: t, left and right "
                      "wheel angles in radians, the true pose x, y, yaw (motion capture or physics.run rows) and "
                      "optionally gyro_z in rad/s. wheel_radius and track_width are the nominal values. Per interval it "
                      "fits the left and right wheel radii from the true travel and the track width from the true turn, "
                      "replays dead reckoning with the nominal and the fitted values, and, with gyro_z, fits the gyro's "
                      "scale and bias. out/odometry.json gives both replays' end and RMS position error and end yaw "
                      "error, the fitted values, the improvement, and the gyro residual before and after. A log that "
                      "never turns, or never drives straight, fails: it cannot separate the wheels.")),
    cpu_row("physics.keys", model_output=NO_MODEL, image_label=("rowchecks", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120,
            max_files=2, command=_ops_tools("physics_keys_command"), encodes=False, declared=("out/keys.gltf", "out/keys.json"),
            params={"model": Param("input", required=True), "trace": Param("input", required=True),
                    "row": Param("int", minimum=0, maximum=65_535), "stride": Param("int", minimum=1, maximum=1000),
                    "contacts": Param("bool")},
            est=estimate(3, "call", "design estimate, not a live call: MuJoCo's kinematics at each sampled state"),
            guidance=("Turns one row of a physics.run or physics.batch result (trace, its out/rows.npz, with the same "
                      "model) into an animated glTF that Blender and three.js open with every body keyed: each body a "
                      "node whose translation and rotation follow MuJoCo's own kinematics at each sampled state (every "
                      "stride-th), each geom (box, sphere, capsule, cylinder, ellipsoid, plane, height field) a child "
                      "mesh, so terrain and tracks are drawn as the engine saw them; mesh geoms are left to the film's "
                      "own assets, keyed through their body's node. contacts true also runs the forward pass and adds a "
                      "glyph per touching geom pair: a sphere at the contact point sized by the normal force, shown only "
                      "while they touch (up to 64 pairs). Writes out/keys.gltf (z-up under a root turned to glTF's y-up, "
                      "times in seconds) and out/keys.json (bodies, samples, each glyph's peak force). In blender.render's "
                      "script, bpy.ops.import_scene.gltf(filepath='keys.gltf') brings the bodies in with their motion.")),
    cpu_row("fmu.run", model_output=NO_MODEL, image_label=("fmu", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300,
            max_files=2, command=_ops_tools("fmu_run_command"), encodes=False, declared=("out/rows.csv", "out/fmu.json"),
            params={"fmu": Param("input", required=True), "inputs": Param("input"),
                    "stop_time": Param("float", required=True, minimum=0, maximum=1e9),
                    "start_time": Param("float", minimum=0, maximum=1e9), "step": Param("float", minimum=1e-9, maximum=1e9),
                    "start_values": Param("numbers"), "outputs": Param("argv")},
            est=estimate(2, "call", "design estimate, not a live call: depends on the model; a small plant runs in seconds"),
            guidance=("Simulates a Functional Mock-up Unit (.fmu, FMI 2 or 3, co-simulation or model exchange) with "
                      "FMPy (BSD-2-Clause): a plant model exported from Modelica, Simulink or another tool, for a digital "
                      "twin or beside a physics.run. stop_time (and start_time, default 0) bound the run; step is the "
                      "output interval (default the FMU's own step size, times the least whole number that keeps 500 rows; 1/500 of the run when it declares none). inputs is an optional CSV: time first, then one "
                      "column per FMU input. start_values sets parameters and start states by name; outputs names the "
                      "variables to record (default every output). Writes out/rows.csv (time and every recorded "
                      "variable) and out/fmu.json (FMI version, kinds, variables with causality and unit, the settings, "
                      "each output's final, minimum and maximum). An FMU with no binary for linux64 (and no source "
                      "code) refuses by name. Fit it to a log with physics.fit or measure.trajectory.")),
    cpu_row("audio.watermark", model_output=MODEL_MEDIA, image_label=("audioseal", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=300, max_files=2, command=_ops_tools("audio_watermark_command"), encodes=False,
            params={"audio": Param("input", required=True), "mode": Param("enum", choices=("mark", "read")),
                    "message": Param("int", minimum=0, maximum=65535), "strength": Param("float", minimum=0.25, maximum=2.0)},
            est=estimate(0.2, "input_second", "an untimed estimate for AudioSeal's 16 kHz generator and detector on 16 CPU "
                         "cores, with two read-backs, until an image is baked with it"),
            guidance=("Puts an inaudible AudioSeal watermark in speech, or reads one (Meta, MIT code and weights; the "
                      "16-bit generator and detector, 0.09 GB pulled on demand), on CPU, so a voice track you made can "
                      "later be recognised after it is re-encoded. audio is any sound or video FFmpeg reads, 1 to 600 s. "
                      "mode mark (default) needs message, a whole number 0 to 65535 (16 bits: a release or a project "
                      "code that points at a record you keep), and takes strength (0.25 to 2.0, default 1.0, the "
                      "publisher's level). The model works at 16 kHz: the watermark it makes is resampled and added "
                      "to the sound at 48 kHz on every channel (mono or stereo, as the input), so the voice itself "
                      "never passes through a model. Writes out/marked.wav (24-bit, 48 kHz) and out/watermark.json: "
                      "message, bits, snr_db (the mark's level under the sound) and read_back, the mark read from the "
                      "written file as it is and after an MP3 re-encode at 64 kbit/s, with survives listing those whose "
                      "message matched. A mark that does not read back from the written file fails the call. mode read "
                      "writes only out/watermark.json: found (the detector finds at least half the frames marked), "
                      "marked_share and message; found false means not read, never proof that the sound was not "
                      "marked. Best for marking generated or cloned speech (audio.speak, audio.speak.cpu) before it "
                      "leaves, and checking a clip that came back from a platform. Not for music under the voice: it "
                      "was trained on speech, so mark the voice stem before the mix; not for signed provenance, which "
                      "needs a content credential. The weights are not in the image: a machine pulls them the first "
                      "time, and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED:audioseal-16bits.")),
    cpu_row("audio.isolate_voice", model_output=MODEL_MEDIA, image_label=("voiceisolate", "v1"), state=FILES, cacheable=True, seats=SEATS_HEAVY,
            wall=3600, default_wall=600, max_files=3, command=_ops_tools("isolate_voice_command"), encodes=False,
            declared=("out/voice.wav", "out/background.wav", "out/isolate.json"),
            params={"audio": Param("input", required=True)},
            est=estimate(1.0, "input_second", "an untimed estimate for the offline 48 kHz model on 16 CPU cores, until an "
                         "image is baked with it"),
            guidance=("Pulls the speech out of a recording, away from music, crowd, traffic and room noise, with Inworld's "
                      "voice isolator (voice-isolator-v1, Apache-2.0 code and weights, 0.26 GB pulled on demand), on CPU. "
                      "audio is any sound or video FFmpeg reads, up to 600 s; it is decoded to 48 kHz stereo and the model "
                      "hears its mono sum. Writes out/voice.wav (24-bit mono, 48 kHz), out/background.wav (24-bit "
                      "stereo, the input less the voice, so the two add back up to the input exactly) and "
                      "out/isolate.json: input_rms_db, voice_rms_db, background_rms_db and voice_share_db. A voice "
                      "under -60 dBFS fails the call as no voice found. It keeps the speaker's own timbre; overlapping "
                      "speakers stay together in voice. Best for interviews, talking heads and street recordings where "
                      "music or a crowd sits under the speech, before audio.transcribe or a remix of the background. "
                      "Not for a song's sung vocal (use audio.separate stems vocals, trained on music) or steady hiss "
                      "and hum alone (audio.clean is lighter). The weights are not in the image: a machine pulls them "
                      "the first time, and a service that has not mirrored them answers "
                      "WEIGHTS_NOT_MIRRORED:inworld-voice-isolator.")),
    cpu_row("audio.separate", model_output=MODEL_MEDIA, image_label=("demucs", "htdemucs"), state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=3600,
            max_files=5, command=_ops_tools("audio_separate_command"), encodes=False,
            params={"audio": Param("input", required=True), "stems": Param("enum", choices=("four", "vocals"))},
            est=estimate(1.5, "input_second", "an untimed estimate for htdemucs on 16 CPU cores, until an image is baked with it"),
            guidance=("Splits a song or a mix into its stems with Demucs' htdemucs model (MIT, 0.08 GB) on CPU. audio "
                      "is any sound or video FFmpeg reads, up to 600 s; it is decoded to 44.1 kHz stereo. stems four "
                      "(default) writes out/stems/drums.wav, bass.wav, other.wav and vocals.wav; stems vocals writes "
                      "vocals.wav and instrumental.wav, the other three summed. Each is a 24-bit stereo WAV as long "
                      "as the input. out/separate.json gives each stem's peak and level and sum_error_db, how far the "
                      "stems are from adding back up to the input: under -30 they do. The same input gives the "
                      "same stems. The model was trained on music: on a film mix it keeps voices in vocals and puts "
                      "effects and ambience in other, so check each stem by ear and with audio.measure. Resample "
                      "with audio.process before a mix at 48 kHz.")),
    # LavaSR v2 reports over 50 times real time on CPU; the vocoder holds one feature row per 512 samples, so a
    # 600 s take stays near 1 GiB. Untimed here until an image is baked with it.
    cpu_row("audio.restore", model_output=MODEL_MEDIA, image_label=("lavasr", "v2"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800,
            default_wall=120, max_files=1, command=_ops_tools("audio_restore_command"), encodes=False,
            declared=("out/restored.wav", "out/restore.json"),
            params={"audio": Param("input", required=True),
                    "input_rate": Param("enum", choices=(8000, 16000, 22050, 24000)),
                    "denoise": Param("bool")},
            est=estimate(0.1, "input_second", "an untimed estimate for LavaSR v2 on CPU (its authors report over 50 "
                         "times real time), until an image is baked with it"),
            guidance=("Restores a thin or noisy speech recording to full-band 48 kHz speech with LavaSR v2 (Apache-2.0 "
                      "code and weights, 57 MB) on CPU: its denoiser cleans the voice, and its Vocos-based enhancer "
                      "rebuilds the band the recording lost, up to 24 kHz, while the band it kept stays the "
                      "original's own. audio is any sound or video FFmpeg reads (its first audio stream, mixed to "
                      "mono), up to 600 s. input_rate is the band the recording truly carries, not its file rate: "
                      "8000 for a phone call, 16000 (default) for most voice notes, archive interviews and TTS, "
                      "22050 or 24000 for a dull podcast. denoise (default true) runs the denoiser first; false keeps "
                      "the room. Writes out/restored.wav (24-bit mono, 48 kHz, exactly the input's length, so it "
                      "replaces the take on a timeline) and out/restore.json (the share of energy above input_rate/2 "
                      "before and after, high_band_gain_db, and levels). A restore that adds under 3 dB of high band, "
                      "or gives back silence, fails: the recording already carries that band, so lower input_rate or "
                      "use audio.clean. Check the words with audio.transcribe on both files. Best for: a phone or "
                      "Zoom interview, an archive voice or a thin TTS line cut beside studio speech. Not for: music "
                      "or effects (speech only), steady room noise on a full-band take (audio.clean), or a change of "
                      "speaker.")),
))

#: The core pack's table. A host can add operation packs with ``build_table``.
OPS: dict[str, OpSpec] = build_table((CORE,))
OFFERED_OPS: dict[str, OpSpec] = {name: spec for name, spec in OPS.items() if spec.offered}


def open_ops(table: Mapping[str, OpSpec]) -> tuple[str, ...]:
    """The open catalogue of ``table``, in its order: every offered row that installs nothing."""
    return tuple(name for name, spec in table.items()
                 if spec.offered and spec.installs is None and spec.egress != PUBLIC_VIDEO)


OPEN_OPS: tuple[str, ...] = open_ops(OPS)
