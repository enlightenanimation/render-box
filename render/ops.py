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
  max_output_files, command, estimate, guidance, state, params, members, installs, frames)``:
  ``state`` is the row's state class, required (``STATES``: ``world_source``, ``world_derived``, ``reads``,
  ``files``; their meaning is beside ``STATES``); ``tier`` ``aca`` | ``batch``; ``egress`` ``blob`` (Deny plus the storage hosts the call may reach) | ``vm`` (a Batch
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
- ``OpSpec.long_job``: None for every row but a declared long job, which may run past the 30-second rule
  (``LONG_JOB_RULE_S``) only on a dated ruling (``Bell, <d> <Mon> <yyyy>: <reason>``, ``LONG_JOB_RULING``, checked at
  load); ``public()`` lists it. Today only ``splat.train`` (Bell, 10 Dec 2026).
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
from .protocol import HOSTED_CARRIES, IMAGE_TOOLS, default_container, default_video_codec, image_carries, video_encoder
from .protocol import SESSION_FAMILIES as _SESSION_FAMILY_TABLE

BLOB, VM = "blob", "vm"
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
#:   source, never merged; keep it under ``derived/`` or type it ``derived`` in ``world.types.json``.
#: - ``reads``: measures, checks and probes: only reports and metrics, never source. A report kept in a world is
#:   derived from the version it read.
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
    SOURCE: " State: world source. Kept in a world, its outputs are source that people and agents go on editing; a "
            "merge merges them by unit or by line.",
    DERIVED: " State: world derived. Its outputs are built from source a world keeps: rebuild them after the source "
             "changes, keep them under derived/ in a world, never merge or hand-edit them.",
    READS: " State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to "
           "the version it read.",
    FILES: " State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged.",
}


@dataclass(frozen=True)
class MachineType:
    """One machine type of the Google tier and how many items it holds at once. ``MACHINE_TYPES`` is the one
    concurrency table (Bell, 8 Dec 2026: CPU, L4 and G4; an L4 takes fewer GPU items than a G4): the tier makes its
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
#: The 30 s rule (Bell, 8 Dec 2026): a call takes under this on the GPU; a row past it declares Bell's ruling
#: (``OpSpec.long_job``), whose form this pattern checks.
LONG_JOB_RULE_S = 30
LONG_JOB_RULING = re.compile(r"Bell, [0-9]{1,2} (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) 20[0-9]{2}: .+")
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
              "video.face_replace", "video.depth", "video.lip_sync", "video.portrait_animate", "video.grade_match", "video.relight", "video.interpolate", "video.upscale"):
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
    #: The label a Google image carries when its bake proved this row (``key``, ``value``): ops whose models, assets or
    #: runners only some images hold. The gateway lists the op unavailable on an image without it (``gce.ImageGate``);
    #: None for a row every image runs.
    image_label: tuple[str, str] | None = None
    #: Bell's ruling that lets this row's calls run past the 30 s rule (``LONG_JOB_RULE_S``: a call takes under 30 s on
    #: the GPU, and exceptions are Bell's), as he gave it, with its date: "Bell, 10 Dec 2026: ...". None for every row
    #: held to the rule. A long job keeps its wall and its estimate like any row; its guidance says it is long and why,
    #: and ``public()`` lists the ruling, so a call is planned in minutes, not seconds.
    long_job: str | None = None

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"{self.name}: state is one of {', '.join(STATES)}")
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
        if self.default_wall_s is not None and not 120 <= self.default_wall_s <= self.wall_s_max:
            raise ValueError(f"{self.name}: default_wall_s is 120 s to its wall_s_max")
        if self.long_job is not None and not LONG_JOB_RULING.fullmatch(self.long_job):
            raise ValueError(f"{self.name}: long_job is Bell's ruling with its date, 'Bell, <d> <Mon> <yyyy>: <what>'")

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
                "state": self.state, "output_rule": self.output_rule, "declared_outputs": list(self.declared_outputs),
                "max_output_files": self.max_output_files, "needs_code": self.installs is not None,
                "frames": list(self.frames),
                "user_sized": self.user_sized, "cacheable": self.cacheable, "warm": self.warm is not None,
                "seats": self.seats, "machines": list(self.machines), "vram_gib": self.vram_gib, "params": {k: _param_doc(p) for k, p in self.params.items()}, "members": list(self.members),
                "default_wall_s": self.default_wall({key: 0 for key in self.frames}), "join": self.join,
                "long_job": self.long_job, "estimate": self.estimate.public(), "guidance": self.guidance + self.wall_guidance()}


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
    return spec.tier == ACA and spec.output_rule == "declared" and spec.seats > 1 and not hold_s


def reuses(spec: Any, hold_s: int = 0) -> bool:
    """Whether a plain call (no items) of this row runs on a machine its tenant and scope may use again: a shared row's
    (``shares``), or a one-use row of one seat on ACA with no hold (8 Dec 2026). A one-seat call is alone on its
    machine, which is emptied after it before it reports its end (``WorkerSpec.alone``), then kept idle
    ``MACHINE_IDLE_S`` for the scope's next plain call of the same image and class, which skips a new machine's start.
    Items of a one-seat row still run each on a machine of its own."""
    return spec.tier == ACA and spec.output_rule == "declared" and not hold_s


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
            state: str | None = None, declared: tuple[str, ...] = ("out/",), rule: str = "declared", family: str | None = None,
            params: Mapping[str, Param] | None = None, members: tuple[str, ...] = (), installs: str | None = None,
            frames: tuple[str, ...] = (), version: int = 1, user_sized: bool = False,
            declares: Callable[[Mapping[str, Any]], tuple[str, ...]] | None = None, join: str | None = None,
            offered: bool = True, cacheable: bool = False,
            warm: Callable[[Mapping[str, Any]], dict[str, Any] | None] | None = None, seats: int = 1,
            default_wall: int | None = None, encodes: bool = False, timeline: bool = False,
            encoders: str | None = None, machines: tuple[str, ...] = CPU_ONLY, vram_gib: float = 0.0,
            image_label: tuple[str, str] | None = None, long_job: str | None = None) -> OpSpec:
    """A CPU row on ``CLASS`` and ``CPU_IMAGE``, on ACA behind blob egress: the one constructor every pack's CPU rows
    use, which also writes the tail of the guidance (the image note, a warm state, shared seats, the cache, the state
    class). ``state`` is required, one of ``STATES``, except on a ``tree`` row, whose state is always ``world_source``."""
    if state is None:
        if rule != "tree":
            raise ValueError(f"{name}: a row names its state, one of {', '.join(STATES)}")
        state = SOURCE
    return OpSpec(name=name, version=version, family=family or name, image=CPU_IMAGE, tier=ACA, cls=CLASS,
                  egress=BLOB, wall_s_max=wall, output_rule=rule, declared_outputs=declared if rule == "declared" else (),
                  max_output_files=max_files, command=command, estimate=est,
                  guidance=(guidance + image_note(encodes, timeline, IMAGE_CARRIES, encoders) + (_WARM if warm else "")
                            + (_SHARED.format(seats=seats, lead=("With keep_warm_s 0, nothing is kept warm and a "
                                                                  "call's items") if warm else "A call's items")
                               if seats > 1 and rule == "declared" else "")
                            + STATE_NOTES.get(state, "") + (_CACHED if cacheable else "")), state=state,
                  params=params or {},
                  members=members, installs=installs, frames=frames, user_sized=user_sized, declares=declares,
                  join=join, offered=offered, cacheable=cacheable, warm=warm, seats=seats, default_wall_s=default_wall,
                  encodes=encodes, timeline=timeline, encoders=encoders, machines=machines, vram_gib=vram_gib,
                  image_label=image_label, long_job=long_job)


def _scene_state(params: Mapping[str, Any]) -> dict[str, Any] | None:
    """A ``blender.render`` call on a warm scene: the patch its one-shot builder renders (``ops_cpu.render_patch``),
    which the session's Blender applies to the loaded file and undoes after, and the call's ``script`` when it names
    one: the session's Blender runs it on the loaded scene before the patch, as the one-shot render does, then loads
    the file again (``worker/session_blender.py``, Scripts). None for a call with no ``.blend``, one that asks for
    its object log (``trace``) or its depth and object-id passes (``passes``), one with splat sets (``splats``), one
    with molecules (``molecules``) or one that bakes its liquid (``liquid``), which only the one-shot render writes,
    imports or bakes."""
    if "blend" not in params or any(params.get(key) for key in ("trace", "passes", "splats", "molecules", "liquid")):
        return None
    from .worker import ops_cpu  # noqa: PLC0415 - imported only when such a call is placed
    return {**ops_cpu.render_patch(params), **({"script": params["script"]} if "script" in params else {})}


def _model_state(params: Mapping[str, Any]) -> dict[str, Any]:
    """An ML call on warm models: its own params; it brings its own inputs, as a model session's call does."""
    return dict(params)


def _gpu(name: str, *, wall: int, max_files: int, command: Callable, guidance: str, est: Estimate, family: str,
         state: str, params: Mapping[str, Param], frames: tuple[str, ...] = (), version: int = 1,
         user_sized: bool = False) -> OpSpec:
    """A Batch GPU row: kept for a future warm GPU node, never offered (the module docstring, One class)."""
    return OpSpec(name=name, version=version, family=family, image=GPU_IMAGE, tier=BATCH, cls=GPU_VM, egress=VM,
                  wall_s_max=wall, output_rule="declared", declared_outputs=("out/",), max_output_files=max_files,
                  command=command, estimate=est, guidance=guidance + STATE_NOTES.get(state, ""), state=state,
                  params=params, frames=frames,
                  user_sized=user_sized, offered=False, machines=GPU_MACHINES, vram_gib=8.0)


#: ``image.geometry`` and ``image.lift_to_splat`` a call, from their L4 probe: neither row has run on its own class yet.
GEOMETRY_ESTIMATE = estimate(8.2, "call", "an estimate from live 12-10 on an L4 (the row's class is unmeasured): a "
                             "1024x768 still in 8.0 to 8.2 s a call, 17.8 s the first on a cold machine; MoGe-2 ViT-B "
                             "loads in 2.0 s, infers in 0.11 s warm and peaks at 1.4 GiB")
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
SPLAT_TRAIN_RULING = ("Bell, 10 Dec 2026: splat.train may run past the 30 s rule as a declared long job, since "
                      "training a scene's splats takes minutes (7,000 steps, 77 s on an L4 in the 12-10 bench)")
SPLAT_TRAIN_ESTIMATE = estimate(77, "call", "an estimate from live 12-10 on an L4 (the row's class is unmeasured): 7,000 steps on 120 pictures at 960x540 in 76.6 s "
                                "(6 s preparing, about 10 ms a step training; more pictures, pixels and splats cost more)")
SPLAT_TRAIN_GUIDANCE = (
    "Trains a scene's Gaussian splats from its pictures and solved cameras with Brush 0.3.0 (Apache-2.0) on the L4, "
    "a declared long job (Bell, 10 Dec 2026): minutes, not seconds. cameras is out/cameras.json from "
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
                "export_row": Param("int", minimum=0, maximum=65_535), **_PHYSICS_CHECK}
_PHYSICS_OUTPUTS = ("out/rows.npz", "out/measures.json", "out/report.json", "out/")
#: ``physics.control``'s params (``worker/session_mujoco.py``): one held MuJoCo state, reset, set, driven and observed.
_PHYSICS_CONTROL = {"model": Param("input", required=True), "reset": Param("bool"),
                    "keyframe": Param("int", minimum=0, maximum=10_000),
                    "qpos": Param("numbers", minimum=-1e6, maximum=1e6, max_items=4096),
                    "qvel": Param("numbers", minimum=-1e6, maximum=1e6, max_items=4096),
                    "ctrl": Param("numbers", minimum=-1e6, maximum=1e6, max_items=4096),
                    "steps": Param("int", minimum=0, maximum=100_000), "frames": Param("bool"),
                    "cameras": Param("argv"), "frame_size": Param("numbers", minimum=16, maximum=1280, max_items=2)}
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
#: ``physics.fit``'s and ``measure.trajectory``'s params (``worker/physics_fit.py``).
_PHYSICS_FIT = {"model": Param("input", required=True), "target": Param("input", required=True),
                "fit": Param("input", required=True), "target_row": Param("int", minimum=0, maximum=65_535),
                "tolerance_m": Param("float", minimum=0.000001, maximum=100),
                "max_evals": Param("int", minimum=1, maximum=2000)}
_TRAJECTORY = {"model": Param("input"), "target": Param("input", required=True),
               "candidate": Param("input", required=True), "target_row": Param("int", minimum=0, maximum=65_535),
               "candidate_row": Param("int", minimum=0, maximum=65_535),
               "tolerance_m": Param("float", minimum=0.000001, maximum=100)}


#: The rows that open Chrome. Chrome needs a 2 GiB ``/dev/shm`` (``BROWSER_SHM_MIB``); Docker gives 64 MiB unless run
#: with ``--shm-size=2g``, so a local engine on less lists these rows unavailable (``serve.py``).
BROWSER_OPS = frozenset({"web.capture", "web.snapshot", "web.pdf", "glsl.render", "lottie.render", "mermaid.render"})
#: The rows that run a program the call brings, as the op's user: ``sandbox.run``'s entry (Python, Node or bash),
#: ``blender.preview`` and ``blender.render``'s ``params.script`` (Blender's Python) and ``manim.render``'s scene
#: (Python), ``sound.patch``'s Pure Data patch, ``cad.build``'s build123d script and ``chem.run``'s chemistry script.
#: That code reads whatever the op's user can, so the worker's input rules for FFmpeg do not apply to them
#: (``render_worker.refuse_lists``). Blender sessions' ``exec`` runs Python too; ``BROWSER_OPS`` run the call's own
#: pages in Chrome. ``docs/self-hosting.md`` lists them all.
RUNS_CALLER_CODE = frozenset({"sandbox.run", "blender.preview", "blender.render", "manim.render", "sound.patch",
                              "cad.build", "chem.run"})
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
ML_SET_OPS = ("audio.speak", "audio.direct", "video.lip_sync", "video.portrait_animate", "video.grade_match", "video.relight", "video.interpolate", "video.upscale",
              "face.from_audio", "image.geometry", "image.lift_to_splat", "video.mocap")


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
    cpu_row("web.capture", state=DERIVED, wall=1800, default_wall=300, max_files=room(1), command=_ops_tools("web_capture_command"), version=3,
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
    cpu_row("web.capture.join", state=DERIVED, wall=600, max_files=room(1), command=_ops_tools("web_capture_join_command"),
            offered=False,
            est=estimate(10, "call", "design estimate: HyperFrames' plan of the page (2.9 to 5.2 s, bench 11-12) and its "
                         "assemble of the parts (0.4 to 0.5 s)"),
            guidance=("Internal: joins a split web.capture's parts (parts/000.mp4 on) into out/capture.mp4 with the page's "
                      "audio, from the same page planned again; only the engine runs it, after the parts.")),
    cpu_row("web.snapshot", state=DERIVED, wall=600, default_wall=120, max_files=1, command=_ops_tools("web_snapshot_command"), timeline=True,
            params={"at": Param("float", minimum=0, maximum=3600)},
            est=estimate(8, "call", "design estimate: scene.frame's measured 6.3 s for one HyperFrames snapshot"),
            guidance=("One still PNG (out/frame.png) of a HyperFrames page at params.at seconds (default 0): code to image "
                      "with the same page and vendor/ libraries as web.capture. Fast; use it to iterate before a capture. "
                      "For several moments or looks, send one call with items, one {at} each, never a call per frame: six "
                      "frames of a 60 s page as one 6-item call took 2 min 15 s end to end, against 9 min 33 s as six "
                      "separate calls (measured 11-13).")),
    cpu_row("web.pdf", state=DERIVED, wall=600, max_files=1, command=_ops_tools("web_pdf_command"), declared=("out/page.pdf",),
            params={"page": Param("input", required=True)},
            est=estimate(4, "call", "design estimate: web.snapshot's measured page load plus Chrome's print"),
            guidance=("Prints an HTML page (with its CSS, images and vendor/ libraries as inputs) to out/page.pdf with "
                      "the image's Chrome, with the report print settings: no header or footer, 15 s of virtual time for scripts "
                      "and fonts to settle; page size and margins come from the page's own @page CSS. No internet. Noto "
                      "CJK is installed, so Simplified Chinese, Japanese and Korean text prints without an embedded font.")),
    cpu_row("glsl.render", state=DERIVED, wall=1800, max_files=1, command=_ops_tools("glsl_command"), encodes=True, timeline=True,
            params={"shader": Param("input", required=True), "seconds": Param("float", minimum=0.04, maximum=120),
                    "width": Param("int", minimum=16, maximum=3840), "height": Param("int", minimum=16, maximum=3840),
                    "fps": Param("int", minimum=1, maximum=60), "still": Param("bool")},
            est=estimate(1.2, "output_second", "design estimate: web.capture's measured 3XL rate for a WebGL page"),
            guidance=("A GLSL ES 3.0 fragment shader rendered by headless WebGL (SwiftShader, CPU): Shadertoy style "
                      "(mainImage with iTime, iResolution, iFrame) or plain (main with u_time, u_resolution). Writes "
                      "out/shader.mp4, or out/frame.png at t=0 with still. Defaults 1080x1920, 4 s, 30 fps.")),
    cpu_row("lottie.render", state=DERIVED, wall=1800, max_files=1, command=_ops_tools("lottie_command"), encodes=True, timeline=True,
            params={"animation": Param("input", required=True), "width": Param("int", minimum=16, maximum=3840),
                    "height": Param("int", minimum=16, maximum=3840), "fps": Param("int", minimum=1, maximum=60),
                    "still_frame": Param("int", minimum=0, maximum=100_000)},
            est=estimate(1.2, "output_second", "design estimate: web.capture's measured 3XL rate"),
            guidance=("A Lottie JSON (After Effects Bodymovin export) played by lottie-web in Chrome to out/lottie.mp4 at "
                      "the file's own size, frame rate and length unless set; still_frame writes out/frame.png instead. "
                      "Images the animation embeds must be inlined as data URIs.")),
    cpu_row("manim.render", state=DERIVED, wall=1800, max_files=8, command=_ops_tools("manim_command"), encodes=True,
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
    cpu_row("mermaid.render", state=DERIVED, wall=300, max_files=1, command=_ops_tools("mermaid_command"),
            params={"diagram": Param("input", required=True), "format": Param("enum", choices=("svg", "png", "pdf")),
                    "theme": Param("enum", choices=("default", "dark", "forest", "neutral")),
                    "background": Param("enum", choices=("white", "transparent")),
                    "width": Param("int", minimum=100, maximum=8192), "scale": Param("int", minimum=1, maximum=4)},
            est=estimate(6, "call"),
            guidance="A Mermaid diagram (.mmd text) to out/diagram.<svg|png|pdf> with mermaid-cli in Chrome."),
    cpu_row("graphviz.render", state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("graphviz_command"),
            params={"graph": Param("input", required=True),
                    "layout": Param("enum", choices=("dot", "neato", "fdp", "sfdp", "circo", "twopi", "osage", "patchwork")),
                    "format": Param("enum", choices=("svg", "png", "pdf")), "dpi": Param("int", minimum=36, maximum=600)},
            est=estimate(2, "call"),
            guidance="A Graphviz DOT graph to out/graph.<svg|png|pdf>; layout dot (default) for hierarchies, neato or fdp for networks."),
    cpu_row("typst.compile", state=DERIVED, seats=SEATS_LIGHT, wall=600, max_files=64, command=_ops_tools("typst_command"),
            params={"document": Param("input", required=True), "format": Param("enum", choices=("pdf", "png", "svg")),
                    "ppi": Param("int", minimum=36, maximum=600)},
            est=estimate(2, "call"),
            guidance=("A Typst document to out/document.pdf, or one out/page-NN.png or .svg a page (at most 64 pages). "
                      "Every file it imports must be an input; the image's bundled fonts are on the font path.")),
    # Run a script using the worker image's toolchain.
    cpu_row("sandbox.run", state=SOURCE, wall=3600, max_files=SANDBOX_FILES, command=_ops_tools("sandbox_command"), user_sized=True,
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
    cpu_row("blender.preview", state=DERIVED, machines=MACHINE_ORDER, vram_gib=6, wall=1800, default_wall=1020, max_files=48, user_sized=True, command=_ops_cpu("blender_preview_command"), family="blender",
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
    cpu_row("blender.render", state=DERIVED, machines=MACHINE_ORDER, vram_gib=8, wall=3600, default_wall=660, max_files=48, user_sized=True, command=_ops_cpu("blender_render_command"), version=3,
            frames=_FRAMES, warm=_scene_state,
            params={"blend": Param("input"), "script": Param("input"), **_FRAME,
                    "samples": Param("int", required=True, minimum=1, maximum=4096), "denoise": Param("bool"),
                    "format": Param("enum", choices=("PNG", "OPEN_EXR")),
                    "resolution_x": Param("int", minimum=16, maximum=16384),
                    "resolution_y": Param("int", minimum=16, maximum=16384),
                    "resolution_percentage": Param("int", minimum=1, maximum=100), "trace": Param("bool"),
                    "passes": Param("bool"), "splats": Param("argv"), "molecules": Param("argv"),
                    "liquid": Param("bool")},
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
                      "with ffmpeg.run (the frames as inputs, an image sequence pattern such as frame_%04d.png). trace: true "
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
                      "on a large complex costs far more. A call with molecules renders one-shot, never on a warm "
                      "scene. liquid: true bakes every Mantaflow liquid domain your .blend or script sets up (Blender's "
                      "Fluid modifier: a DOMAIN of type LIQUID, FLOW objects of type LIQUID with behaviour GEOMETRY, "
                      "obstacles as EFFECTOR) from its cache_frame_start to frame_end before any frame renders, with "
                      "your resolution and solver, particle radius 0.65 and Blender's default timesteps (CFL 2, 1 to 4 "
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
                      "with liquid renders one-shot, never on a warm scene.")),
    # Unoffered (the module docstring, One class). 240 frames (10 s at 24 fps) a call: its 240 output slots, the log's
    # and the result's are 242 grants. Cycles renders with OptiX on the node's T4 and refuses to fall back to the CPU
    # (ops_gpu.blender_command). The family's GPU row for a future warm GPU node.
    _gpu("blender.render.gpu", state=DERIVED, wall=3600, max_files=240, user_sized=True, command=_ops_gpu("blender_command"),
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
    cpu_row("ffmpeg.run", state=FILES, wall=1800, default_wall=120, max_files=16, user_sized=True, command=_ops_cpu("ffmpeg_command"), family="ffmpeg", version=2,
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
    _gpu("ffmpeg.nvenc", state=FILES, wall=1800, max_files=16, user_sized=True, command=_ops_gpu("ffmpeg_command"), family="ffmpeg", version=2,
         params={"args": Param("argv", required=True)},
         est=measured(0.11, "output_second", "live A4, 11-10: h264_nvenc at 265 fps, so 30 fps output at 0.11 s a second",
                      gpu=True),
         guidance=("Raw ffmpeg arguments on the GPU node's NVENC (h264_nvenc, hevc_nvenc) behind the LGPL allowlist. "
                   "The node takes about five minutes to start; worth it only for long or many encodes.")),
    cpu_row("media.transcode", state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, default_wall=180, max_files=1, command=_ops_media("transcode_command"),
            encodes=True, encoders="media.transcode",
            params={**_TRANSCODE, "container": Param("enum", required=True, choices=(
                        "mp4", "mov", "webm", "mkv", "gif", "mp3", "m4a", "wav", "flac", "ogg", "opus")),
                    "video": Param("enum", choices=("h264", "hevc", "vp9", "av1", "prores", "gif", "copy", "none")),
                    "audio": Param("enum", choices=("aac", "opus", "mp3", "flac", "pcm", "vorbis", "copy", "none"))},
            est=estimate(0.5, "input_second", "design estimate for a 1080p libx264 medium encode on 16 vCPU"),
            guidance=("Full-file transcoding on CPU with the image's FFmpeg: H.264, HEVC, VP9, AV1, ProRes or GIF, each where the "
                      "image has its encoder; AAC, Opus, MP3, FLAC, PCM, Vorbis; optional scale (width or height, aspect kept), fps, CRF, speed, bitrates, trim. One output, out/output.<container>. To compare encodes (codecs, "
                      "CRF, sizes) or transcode many files, send one call with items, one params overlay each.")),
    _gpu("media.transcode.gpu", state=FILES, wall=3600, max_files=1, command=_ops_media("transcode_gpu_command"),
         family="media.transcode",
         params={**_TRANSCODE, "container": Param("enum", required=True, choices=("mp4", "mov", "mkv")),
                 "video": Param("enum", choices=("h264", "hevc", "copy", "none")),
                 "audio": Param("enum", choices=("aac", "opus", "flac", "pcm", "copy", "none"))},
         est=measured(0.11, "output_second", "live A4, 11-10: h264_nvenc at 265 fps on a Spot T4", gpu=True),
         guidance=("media.transcode on the GPU node's NVENC (H.264, HEVC). The node takes about five minutes to start; "
                   "use it for long files, where NVENC's 265 fps beats the CPU.")),
    # Version 2 added times: one frame at each named second, so one call serves one video's timestamps.
    cpu_row("video.frames", state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=120, max_files=121, command=_ops_media("frames_command"), version=2,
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
    cpu_row("audio.process", state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=120, max_files=1, command=_ops_media("audio_command"),
            params={"audio": Param("input", required=True),
                    "format": Param("enum", required=True, choices=("wav", "flac", "mp3", "opus", "aac", "ogg")),
                    "sample_rate": Param("int", minimum=8000, maximum=192_000), "channels": Param("int", minimum=1, maximum=8),
                    "bit_depth": Param("enum", choices=("16", "24", "32f")),
                    "start": Param("float", minimum=0, maximum=86_400), "duration": Param("float", minimum=0.01, maximum=86_400),
                    "loudness": Param("float", minimum=-70, maximum=-5), "bitrate_k": Param("int", minimum=8, maximum=1536)},
            est=estimate(0.05, "input_second"),
            guidance=("Audio from any audio or video input: resample (SoX resampler), channels, trim (start, duration), EBU "
                      "R128 loudness to a LUFS target, bit depth, format. One output, out/audio.<format>.")),

    cpu_row("media.probe", state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=300, max_files=1, command=_ops_tools("probe_command"), declared=("out/probe.json",),
            params={"files": Param("argv", required=True)},
            est=estimate(2, "call", "design estimate: one ffprobe read per file, about a second each"),
            guidance=("ffprobe's JSON of each input named in files (format, streams, chapters: duration, codecs, sizes, frame "
                      "rates, rotation) in out/probe.json, keyed by input name. Cheap: read it before you cut or encode.")),
    cpu_row("media.verify", state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=1800, max_files=1,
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
    cpu_row("media.join", state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, max_files=1, command=_ops_tools("join_command"),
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
    cpu_row("audio.transcribe", state=SOURCE, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=1200, max_files=4,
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
    cpu_row("media.evidence", state=READS, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=120, max_files=5 + 19, command=_ops_media("evidence_command"),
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
    cpu_row("media.concat", state=FILES, cacheable=True, seats=SEATS_FFMPEG, wall=3600, max_files=1, command=_ops_media("concat_command"), version=2,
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
    cpu_row("image.convert", state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, max_files=1, command=_ops_tools("image_convert_command"), version=2,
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
    cpu_row("svg.trace", state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, max_files=1, command=_ops_tools("svg_trace_command"),
            params={"image": Param("input", required=True), "colormode": Param("enum", choices=("color", "binary")),
                    "mode": Param("enum", choices=("spline", "polygon", "pixel")),
                    "filter_speckle": Param("int", minimum=0, maximum=128), "color_precision": Param("int", minimum=1, maximum=8),
                    "layer_difference": Param("int", minimum=0, maximum=255),
                    "corner_threshold": Param("int", minimum=0, maximum=180),
                    "length_threshold": Param("float", minimum=3.5, maximum=10),
                    "splice_threshold": Param("int", minimum=0, maximum=180), "path_precision": Param("int", minimum=0, maximum=8)},
            est=estimate(3, "image"),
            guidance="Traces a raster image to vectors with vtracer: out/trace.svg, colour or binary, spline or polygon paths."),
    cpu_row("svg.render", state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("svg_render_command"),
            params={"svg": Param("input", required=True), "format": Param("enum", choices=("png", "pdf")),
                    "width": Param("int", minimum=1, maximum=16384), "height": Param("int", minimum=1, maximum=16384),
                    "zoom": Param("float", minimum=0.1, maximum=16)},
            est=estimate(1, "image"),
            guidance="Rasterises an SVG to out/image.png with resvg (width, height or zoom), or converts it to out/image.pdf with librsvg."),
    # An agent looks at many pictures at once: a script's first frames, or a rejected frame beside its redraw.
    cpu_row("image.sheet", state=READS, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=2, command=_ops_tools("image_sheet_command"),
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
    cpu_row("image.edit", state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=2, command=_ops_tools("image_edit_command"),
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
    cpu_row("image.pixel_clean", image_label=("pixelclean", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900,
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
    cpu_row("image.cutout", state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=300, max_files=1, command=_ops_tools("image_cutout_command"),
            params={"image": Param("input", required=True), "mask": Param("input", required=True),
                    "feather": Param("float", minimum=0, maximum=64), "invert": Param("bool")},
            est=estimate(1, "image"),
            guidance=("A simple cut-out: the image with a mask (white keeps) as its alpha, feathered by a blur radius in "
                      "pixels, to out/cutout.png. Masks come from image.remove_background or image.segment.")),

    # -- ML, on CPU at 32 GiB (BiRefNet general ran out of memory at 7.8 GiB on XL; 3XL carries it) ---------------
    cpu_row("image.remove_background", state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=900, max_files=2, command=_ops_tools("remove_background_command"),
            warm=_model_state, params={"image": Param("input", required=True),
                    "model": Param("enum", choices=("birefnet-general", "birefnet-general-lite", "isnet-general-use", "u2net")),
                    "alpha_matting": Param("bool")},
            est=estimate(10, "image", "design estimate for BiRefNet general at 1024 px on 16 vCPU / 32 GiB (the "
                         "one-class study); lite and isnet are faster"),
            guidance=("Background removal with rembg: BiRefNet general (default, best edges), BiRefNet lite (faster), IS-Net "
                      "or U2-Net. Writes out/cutout.png (RGBA) and out/mask.png; alpha_matting refines hair and fur edges." + _ML_SESSION)),
    cpu_row("image.detect", state=READS, cacheable=True, seats=SEATS_HEAVY, wall=900, default_wall=120, max_files=2, command=_ops_tools("detect_command"),
            warm=_model_state, params={"image": Param("input", required=True), "labels": Param("argv", required=True),
                    "box_threshold": Param("float", minimum=0.01, maximum=1),
                    "text_threshold": Param("float", minimum=0.01, maximum=1)},
            est=estimate(6, "image", "design estimate for Grounding DINO tiny on 16 vCPU"),
            guidance=("Text-prompted object detection with Grounding DINO tiny: labels are short phrases (\"a red car\"); "
                      "writes out/detections.json (boxes in pixels, scores, labels) and out/annotated.png." + _ML_SESSION)),
    cpu_row("image.segment", state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=1200, max_files=33, command=_ops_tools("segment_command"),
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
    cpu_row("video.segment", state=FILES, machines=MACHINE_ORDER, vram_gib=6, cacheable=True, wall=3600, max_files=17, command=_ops_tools("video_segment_command"), encodes=True,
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
    cpu_row("video.face_replace", state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=600, max_files=7,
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
    cpu_row("audio.voice_convert", state=FILES, cacheable=True, seats=1, wall=900, default_wall=300, max_files=5,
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
    cpu_row("audio.clean", state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=120, max_files=2,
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
    cpu_row("audio.measure", state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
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
    cpu_row("video.face_match", state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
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
    cpu_row("face.readback", state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=300, max_files=2,
            command=_ops_tools("face_readback_command"), encodes=False,
            params={"video": Param("input", required=True), "audio": Param("input"), "track": Param("input"),
                    "track_offset": Param("int", minimum=-100_000, maximum=100_000),
                    "max_frames": Param("int", minimum=24, maximum=1800)},
            est=estimate(0.6, "input_second", "design estimate: MediaPipe's Face Landmarker about 15 ms a frame on CPU, "
                         "24 frames a second of clip, plus the decode"),
            guidance=("Reads a rendered face back, the cheap check that a 3D or drawn face moves with its line: MediaPipe's "
                      "Face Landmarker (Apache-2.0), on CPU, one face. video is the render with the line's sound (or name "
                      "the line as audio); at most max_frames frames (default 600). Writes out/readback.json (the mouth's "
                      "opening, the sound's loudness and the landmarker's 52 ARKit-named blendshape scores, each frame) "
                      "and out/report.json: lip_sync {lag_frames, correlation}, where a positive lag means the mouth opens "
                      "after the sound and within 1 frame is the aim; and, given track (face-layers' out/face_track.json; "
                      "track_offset is the track frame index of the video's first frame, default 0), r for each channel "
                      "the track moves, against its read-back score. A measure, not a verdict: the landmarker's scores "
                      "are its own estimate, so read r and the lag, not the values; a whisper measures low on any face. A "
                      "clip with no face is not refused: its report says no_face and gives no lag.")),
    cpu_row("blender.check", image_label=("scenefacts", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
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
    cpu_row("cad.build", image_label=("cad", "v1"), state=DERIVED, wall=900, default_wall=180, max_files=5,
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
    cpu_row("model.preview", image_label=("cad", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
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
    cpu_row("mesh.collision", image_label=("collision", "v1"), state=DERIVED, cacheable=True, wall=900, default_wall=120,
            max_files=136, command=_ops_tools("mesh_collision_command"), encodes=False,   # 128 hulls and 4 files
            declared=("out/repaired.obj", "out/hulls/", "out/collision.xml", "out/facts.json", "out/metrics.json"),
            params={"mesh": Param("input", required=True),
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
                      "(close it in Blender or rebuild it with cad.build). Use it before physics.run, and before a "
                      "robotics task export.")),
    cpu_row("measure.mesh_match", image_label=("meshmatch", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT,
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
    cpu_row("human.build", image_label=("mpfb", "2-0-18"), state=DERIVED, cacheable=True, wall=600, default_wall=180, max_files=3,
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
                      "baked away, 52 morph targets) and out/report.json (render.human_facts.v1: height_m, joints, "
                      "which ARKit keys the body and the GLB carry, seconds); a body missing any key fails the call "
                      "FACE_KEYS_MISSING. An image without MPFB2 refuses NOT_IN_IMAGE.")),
    # -- previs, matte paintings and storyboards (worker/previs.py, previs_build.py, board.py) ---------------------
    # default wall: film 3's lit calls ran 954 and 1,011 s from dispatch (12-10), so 1,500 s holds them with half again
    cpu_row("previs.render", state=DERIVED, wall=1800, default_wall=1500, max_files=72,
            command=_ops_tools("previs_render_command"), encodes=False,
            params={"scene": Param("input", required=True), "tier": Param("enum", choices=("clay", "fast", "lit")),
                    "render": Param("enum", choices=("keys", "all", "none")),
                    "samples": Param("int", minimum=1, maximum=256),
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
                      "EEVEE_UNAVAILABLE) or lit (Cycles with OpenImageDenoise, 24 samples unless samples says). render "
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
    cpu_row("matte.render", state=DERIVED, wall=1200, default_wall=300, max_files=4,
            command=_ops_tools("matte_render_command"), encodes=False,
            declared=("out/matte.png", "out/dump.json", "out/matte.blend", "out/metrics.json"),
            params={"scene": Param("input", required=True), "tier": Param("enum", choices=("clay", "fast", "lit")),
                    "render": Param("enum", choices=("keys", "all", "none")),
                    "samples": Param("int", minimum=1, maximum=256)},
            est=estimate(40, "call", "design estimate: Blender's start, the cards and figures, one Cycles frame with a "
                         "shadow catcher; not yet measured"),
            guidance=("A matte painting with people in it (render.matte.v1, worker/previs.py's docstring): one projection "
                      "camera (location, look_at, focal_mm, sensor_mm), painted layers as cards filling its view at "
                      "depth_m (each picture projected from that camera, hazed by the atmosphere's density), figures "
                      "(human.build's .blend, or a proxy) standing on the ground plane with a shadow catcher, and a sun "
                      "key by azimuth and elevation. A layer may say what the painting shows: horizon_y (pixels, or "
                      "[left, right]), vanishing_points ({px, direction?}), seams (the card sides that must blend into "
                      "the layer behind) and key_azimuth_deg. Renders one frame (lit Cycles by default; render none "
                      "skips it) and writes out/matte.png, out/dump.json, out/matte.blend and out/metrics.json: X01 the "
                      "painted horizon within 2 px of the camera's, X02 each vanishing point within 1% of the width of "
                      "the camera's for its direction (or on its horizon), X03 each figure's scale against the camera "
                      "height (the horizon crosses a standing figure at camera height over figure height, against the "
                      "painted horizon of the layer it stands on), X04 feet on the ground within 3% of height, X05 "
                      "each declared seam's delta E under 6, and the warning X06 key light within 15 degrees of the "
                      "painting's sun. Vanishing points and horizons are the painter's declared figures; reading them "
                      "from the pixels is not built yet.")),
    cpu_row("board.from_previs", state=DERIVED, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=56,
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
    cpu_row("motion.retarget", state=DERIVED, cacheable=True, wall=900, default_wall=240, max_files=5,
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
                      "and case ignored, from presets (cmu, mixamo_names, game_engine, rigify) or the one naming the "
                      "most source joints; each figure bone turns as its source bone turns from rest, whatever either "
                      "rest pose, and the hips travel scaled by the two hip heights. options is a JSON file "
                      "(render.motion_retarget.v1): bone_map (a preset or {figure bone: source joint}) and cleanup: "
                      "jitter_hz (zero-phase low-pass, 0 off), drift (keep, in_place, detrend), ground (true), "
                      "foot_lock (true: a ball within plant_height 0.08 m and slower than plant_speed 0.6 m/s is held "
                      "where it plants by two-bone leg IK, eased over lock_blend 3 frames), limits ({bone: {x|y|z: "
                      "[low, high]}} in degrees on the bone's pose, clamped). Writes out/<name>.blend (the action "
                      "<name> on the armature, frames from 1), out/<name>.glb (modifiers applied, skinned, that one "
                      "animation, no shape keys), out/<name>.curves.jsonl (previs.render's body layer for the same "
                      "figure: {bone, ch, f, v} rows, each bone's rot.w|x|y|z and the root's loc.x|y|z, frames from "
                      "0; the root's loc carries the travel, so give previs one mark or use drift in_place), "
                      "out/motion.json (render.motion.v1 for measure.motion: every bone's "
                      "head, the balls as feet, limited bones as curves) and out/report.json (render.motion_facts.v1: "
                      "bone map, scale, each limb's end-effector error over its length, the largest bone-direction "
                      "error, and each cleanup pass's jerk, skate and penetration before and after).")),
    cpu_row("motion.match", image_label=("motionlib", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=3,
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
    cpu_row("video.pose_track", image_label=("posetrack", "v1"), state=SOURCE, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=1,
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
    cpu_row("video.camera_solve", image_label=("camsolve", "v1"), state=SOURCE, wall=1800, default_wall=300, max_files=4,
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
    # -- Real2Sim (worker/real2sim.py, the tool interpreter with Open3D, scikit-image and OpenEXR): a filmed room as a
    # reference world, and the AHa-3D loop (KevinXu02/aha-3d, Apache-2.0) that fits a Blender scene to it.
    cpu_row("real2sim.reconstruct", image_label=("real2sim", "v1"), state=SOURCE, wall=900, default_wall=180, max_files=336,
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
                      "other ops measured. Run video.camera_solve on the plate, image.geometry (MoGe-2, metric depth) on "
                      "the chosen pictures (2 to 32 solved frames, spread along the plate; give it fov_x_deg from the "
                      "solve's lens, 2 atan(width / 2 fx)), and image.segment or video.segment for each object's "
                      "masks, then name them here: cameras and points are camera_solve's out/cameras.json and "
                      "out/points.ply; frames the pictures, geometry each one's out/geometry.npz and indices each one's "
                      "frame index in the solve, three lists in the same order; objects (optional) a .json "
                      "{\"objects\": [{\"name\", \"masks\": {picture: mask.png}}]} (at most 8). The scale: each picture's "
                      "ratio is the median of MoGe's depth over the solve's at the solve's own points it sees (at least "
                      "min_pairs, 20), and the world's scale is the ratios' median; every depth is then aligned to it. "
                      "MoGe's metric scale is a learned guess: on two TUM office plates with motion-capture cameras the "
                      "world's scale came out 14 and 10 per cent off from three pictures, 11 per cent from eight (10 Dec "
                      "2026). To fix the metres, put an AprilTag (36h11, printed at a size you measure) in the room and give its "
                      "side, the black square's outer edge, as tag_size_m (and tag_id when more than one tag shows): its "
                      "corners, found in every picture and triangulated from the solve's cameras, set the scale (a 0.5 m tag "
                      "about 25 to 30 px wide in three 160x120 pictures: 0.6 per cent off on a local run, 10 Dec 2026, "
                      "and 1.8 per cent on the hosted engine with MoGe's depth 15 per cent high, where depth alone was "
                      "15 per cent off, 12 Dec 2026; a larger tag in the picture does better), and "
                      "MoGe's own reading stays beside it as depth_scale; fewer than two pictures showing it fails "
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
    cpu_row("measure.xray", image_label=("real2sim", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600,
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
    cpu_row("real2sim.fit_pose", image_label=("real2sim", "v1"), state=SOURCE, wall=600, default_wall=120, max_files=8,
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
    cpu_row("real2sim.fit_light", image_label=("real2sim", "v1"), state=SOURCE, cacheable=True, seats=SEATS_LIGHT, wall=600,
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
    cpu_row("puppet.render", image_label=("puppet", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=96,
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
                      "z?, rot?, scale?, sprites? {name: picture}, joint?, toward?, aim?, contact?, limits?}], with "
                      "mouth {part, channel? (jawOpen), sprites [[sprite, from_value]]}, blink {part, sprite, "
                      "channels?, above?} and follow (a motion joint the root part travels with). Every picture is one "
                      "of the call's inputs. Drivers, each optional: curves (.curves.jsonl rows {part, ch: rot|x|y|"
                      "scale|sprite, f, v}, linear between keys), motion (video.pose_track's, motion.match's or "
                      "motion.retarget's motion.json, or a .bvh, seen from view front or side: a part with joint, "
                      "toward and aim lies along that bone on screen) and face (a render.face_curves.v1 face.json from "
                      "face.from_audio, so a voice moves the mouth, or from video.pose_track; face_start is the frame "
                      "its first frame is on). audio is muxed in; frames defaults to the longest driver. Writes "
                      "out/<name>.mp4 (name default puppet; .webm without H.264), out/motion.json (render.motion.v1: "
                      "every pivot and contact point in metres, the parts' screen angles with their limits, for "
                      "measure.motion) and out/report.json (what drove each part, the mouth sprite each frame, the "
                      "first, middle and last frames' pixel SHA-256: the same inputs draw the same pixels). Save out/ "
                      "in a world after each rig or curve edit and run world_render_diff on the clip to measure what "
                      "the edit changed on screen.")),
    cpu_row("audio.speaker_match", state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
            command=_ops_tools("speaker_match_command"), encodes=False,
            params={"subject": Param("input", required=True), "reference": Param("input", required=True)},
            est=measured(5.0, "input_second", "live 12-01 on 3XL's 16 vCPU: 3.4 s of speech in 16 s on a machine just made, "
                         "nearly all of it the model's first read"),
            guidance=("Measures whether a recording (subject) sounds like the speaker of a reference: SpeechBrain's ECAPA-TDNN "
                      "(Apache-2.0), on CPU. Writes out/report.json: a cosine for the whole and for each 3 s of speech, and "
                      "the worst. The same speaker is 0.25 and above by SpeechBrain's own figure; a match well above it on "
                      "every window is a good take. Reads the first ten minutes. Music and noise lower it: clean the take "
                      "first with audio.clean. Never proof of who a person is.")),
    # -- directed dialogue (worker/voice_direction.py): every row writes out/metrics.json, a studio.report.v1 envelope
    # whose score a failed blocker makes 0 -------------------------------------------------------------------------
    cpu_row("audio.line_check", image_label=("dialogue", "v1"), state=READS, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=2,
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
    cpu_row("audio.dialogue_time", image_label=("dialogue", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=180, max_files=3,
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
    cpu_row("audio.voice_consistency", image_label=("dialogue", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=420, max_files=1,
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
                      "little from line to line: bring a low take to its character with audio.voice_convert. A "
                      "measure, never proof of who speaks.")),
    cpu_row("audio.adr", image_label=("dialogue", "v1"), state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=4,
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
    cpu_row("story.compile", image_label=("story", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=80,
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
    cpu_row("interactive.play", image_label=("story", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=35,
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
                      "by the ink's tags). Godot and web: two runs from the same seed at fixed steps, by "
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
                      "HyperFrames install), not Playwright, which the image lacks. Writes "
                      "out/play.json (studio.play.v1), out/play_log.jsonl (each state or tick) and out/metrics.json. "
                      "Godot is in images built with the second tool wave. A web or Godot call is refused NOT_IN_IMAGE "
                      "on an image whose bake did not pass that engine's case.")),
    cpu_row("material.synth", image_label=("material", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=10,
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
    cpu_row("video.depth", state=FILES, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=1200, max_files=3,
            command=_ops_tools("depth_command"), encodes=True,
            params={"video": Param("input", required=True), "max_frames": Param("int", minimum=1, maximum=480),
                    "side": Param("int", minimum=160, maximum=1280)},
            est=measured(1.2, "frame", "live 12-01 on 3XL's 16 vCPU: 24 frames of 360p in 28 s on a machine just made"),
            guidance=("Estimates relative depth for each frame of a clip with Video Depth Anything Small (Apache-2.0), steady "
                      "over time, on CPU. Writes out/depth.mkv (16-bit grey, lossless), out/depth.mp4 to look at (near is "
                      "white; out/depth.webm on an image without x264) and out/report.json. Depth is relative over the whole "
                      "clip, never metres. At most max_frames frames (default 120) and side pixels on the long side (default "
                      "1280).")),
    cpu_row("image.inpaint", state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=2,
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
    # image.geometry and image.lift_to_splat: a still's metric depth and camera (MoGe-2), and that depth as Gaussian
    # splats blender.render draws beside meshes (its splats param).
    cpu_row("image.geometry", image_label=("moge", "2-vitb"), state=READS, machines=GPU_MACHINES, vram_gib=2.0, cacheable=True,
            seats=SEATS_HEAVY, wall=600, default_wall=120, max_files=4, command=_ops_tools("geometry_command"), encodes=False,
            params={"image": Param("input", required=True), "fov_x_deg": Param("float", minimum=1, maximum=179),
                    "resolution_level": Param("int", minimum=0, maximum=9)},
            est=GEOMETRY_ESTIMATE,
            guidance=("Reads one still's 3D shape with MoGe-2 ViT-B (MIT, 0.42 GB of weights), on a GPU machine: metric "
                      "depth (metres along the camera's axis), surface normals, which pixels have a depth (sky and "
                      "anything at infinity do not) and the camera's field of view. Writes out/geometry.npz (depth, "
                      "normal, mask and the 3x3 intrinsics in pixels, OpenCV's camera frame: x right, y down, z forward), "
                      "out/depth.png (16-bit, 65535 is the report's depth_png_max_m), out/normals.png and out/report.json "
                      "(fov_x_deg, fov_y_deg, the depth's range). fov_x_deg: the camera's horizontal field of view when you "
                      "know it, so the depth is solved for that camera instead of a guessed one. Pass it whenever the "
                      "camera is known: on ten photos of known lens (10 Dec) the guess was within 2 degrees at 93 "
                      "degrees and within 10 at 65 to 74, but read 20 to 39 degrees too wide at 20 to 41, so a long lens "
                      "always reads wide. resolution_level 0 to 9 (default 9) trades detail for speed. Feed "
                      "out/geometry.npz with the same image to image.lift_to_splat. The depth's shape held (1.6 to 8 per "
                      "cent from a rendered room's true depth once scaled) but its metres did not (that room read 3.5 to "
                      "5.4 times too near): check one known length before you build to it.")),
    cpu_row("image.lift_to_splat", image_label=("splatlift", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=2.0,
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
    cpu_row("video.mocap", image_label=("mocap", "v2"), state=DERIVED, machines=GPU_MACHINES, vram_gib=6.0, cacheable=True,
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
                      "moves in a still camera of hfov_deg (default 60): across from the box's middle, depth from its "
                      "height; travel in_place keeps the root still. Then the motion is checked, and refused by name when "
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
    # Vulkan, the one long job (Bell, 10 Dec 2026). Its runner is worker/splat_train.py in the ML interpreter.
    cpu_row("splat.train", image_label=("brush", "0-3-0"), state=DERIVED, machines=("l4",), vram_gib=SPLAT_TRAIN_VRAM_GIB,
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
    cpu_row("audio.speak", state=DERIVED, machines=GPU_MACHINES, vram_gib=6, cacheable=True, seats=1, wall=1800, default_wall=600, max_files=64,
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
                      "audio.voice_convert brings lines to one reference. Nothing checks the words: read each take back "
                      "with audio.transcribe. No real person's voice is copied.")),
    cpu_row("audio.direct", image_label=("dialogue", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=6, cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=15,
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
    cpu_row("video.lip_sync", state=FILES, machines=GPU_MACHINES, vram_gib=8, cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=3,
            command=_ops_tools("lip_sync_command"), encodes=True,
            params={"video": Param("input", required=True), "audio": Param("input", required=True),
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
                      "lag means little, so watch such a take with its sound. At most max_frames frames (default 600).")),
    cpu_row("video.portrait_animate", image_label=("liveportrait", "v1"), state=DERIVED, machines=GPU_MACHINES, vram_gib=4,
            cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=4,
            command=_ops_tools("portrait_animate_command"), encodes=True,
            params={"source": Param("input", required=True), "driving": Param("input", required=True),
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
                      "while the weights load from disk.")),
    cpu_row("video.grade_match", state=SOURCE, machines=GPU_MACHINES, vram_gib=4, cacheable=True, seats=SEATS_LIGHT, wall=1200, default_wall=300, max_files=3,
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
    cpu_row("video.relight", state=FILES, machines=GPU_MACHINES, vram_gib=10, cacheable=True, seats=SEATS_HEAVY, wall=3600, default_wall=900, max_files=4,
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
    cpu_row("video.interpolate", state=FILES, machines=GPU_MACHINES, vram_gib=8, cacheable=True, seats=1, wall=3600, default_wall=1200, max_files=2,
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
    cpu_row("video.upscale", state=FILES, machines=GPU_MACHINES, vram_gib=16, cacheable=True, seats=1, wall=3600, default_wall=1800, max_files=2,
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
    cpu_row("face.from_audio", image_label=("audio2face", "v3-0"), state=SOURCE, cacheable=True, seats=SEATS_HEAVY, wall=1200, default_wall=300, max_files=2,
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
                      "copied: the identities are the model's own.")),

    # -- the measure.* ops (worker/measure.py): each writes out/metrics.json, a studio.report.v1 envelope with a score
    # from 0 to 1 that a failed blocker makes 0, and every one has a blocker a no-op fails ---------------------------
    cpu_row("measure.replay", image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=1,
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
    cpu_row("measure.motion", image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"motion": Param("input", required=True), "min_motion": Param("float", minimum=0),
                    "max_jerk": Param("float", minimum=0), "max_skate": Param("float", minimum=0),
                    "max_penetration": Param("float", minimum=0), "contact_height": Param("float", minimum=0)},
            est=estimate(1, "call", "design estimate: plain arithmetic over the samples of one file"),
            guidance=("Measures a pose or curve file (motion, a render.motion.v1 .json: {fps, up: y|z (default z), "
                      "ground (default 0), joints: {name: [[x, y, z] per frame]}, feet: [joint names], curves: {name: "
                      "[value per frame]}, limits: {curve: [low, high]}}, in metres and seconds). Blockers: motion "
                      "present (joint path length plus curve range at least min_motion, default 0.05: a still pose "
                      "scores 0); jerk, the 99th percentile of the joints' third difference, under max_jerk (default "
                      "1000 m/s^3; a teleport fails it); foot skate, a foot's horizontal speed while within "
                      "contact_height (default 0.05 m) of the ground and rising or falling under 0.1 m/s, under max_skate (default 0.15 m/s); ground "
                      "penetration, the deepest joint under the ground, under max_penetration (default 0.02 m); and no "
                      "curve sample outside its limits. A lane with nothing to read (no feet, no limits) is "
                      "not_applicable. Writes out/metrics.json with the worst frame of each lane and a score from 0 to "
                      "1. The defaults are design figures, not yet calibrated on filmed motion.")),
    cpu_row("measure.cuts", image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=180, max_files=1,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"video": Param("input", required=True), "cuts": Param("numbers", minimum=0, max_items=500),
                    "tolerance_frames": Param("int", minimum=0, maximum=24), "threshold": Param("float", minimum=0.01, maximum=1)},
            est=estimate(0.2, "input_second", "design estimate: FFmpeg decodes to 64x36 grey, then one pass of frame differences"),
            guidance=("Checks a video's hard cuts against its planned cut list: cuts lists the planned cut times in "
                      "seconds (none for one continuous shot). The picture is decoded to small grey frames; a frame "
                      "whose mean absolute difference from the one before reaches threshold (default 0.25, 0 to 1) and "
                      "peaks there is a cut. A change that comes back to the earlier picture within two frames is a "
                      "flash and counts as a spurious cut. Blockers: the picture changes at all; every planned cut "
                      "found within tolerance_frames (default 2); no spurious cut. A warning: the mean offset over half "
                      "the tolerance. Dissolves are not detected, so a plan lists hard cuts only. Writes "
                      "out/metrics.json with each missed and spurious cut's time and frame and a score from 0 to 1.")),
    cpu_row("measure.layout", image_label=("measure", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=1,
            command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"layout": Param("input", required=True), "expect": Param("argv"),
                    "min_font_px": Param("float", minimum=1), "min_contrast": Param("float", minimum=1, maximum=21),
                    "safe_margin": Param("float", minimum=0, maximum=0.4), "max_overlap_px2": Param("float", minimum=0),
                    "background": Param("id")},
            est=estimate(1, "call", "design estimate: one SVG or trace read, text widths with Pillow"),
            guidance=("Checks the text layout of a frame: layout is an .svg frame (its rect and text elements; groups' "
                      "translate and opacity are applied, other transforms are listed as unread), a render's own "
                      "object log (render.trace.v1, out/trace.json of a render with trace: true; see measure.trace) or "
                      "a render.layout.v1 .json trace, {frames: [{t, width, height, background, safe?, elements: [{id, kind: text|box, "
                      "text, font_px, box: [x, y, w, h], ink?: [x, y, w, h], color, opacity, background?}]}]}, where "
                      "ink is the text's drawn extent and box its container. Blockers: some text is drawn; every "
                      "expect text is present; no text past its box or the frame; no two texts overlapping (more than "
                      "max_overlap_px2, default 0); none outside the safe area (safe_margin of each side, default 0.05); "
                      "none under min_font_px (default 2% of the height, at least 12); WCAG contrast of each text's "
                      "colour with its opacity over what lies under it at least min_contrast (default 4.5; 3 for text "
                      "of 24 px and more). background is the frame's colour under an SVG: a name (white, black) or six "
                      "hex digits without the # (default ffffff). Writes out/metrics.json with each problem's frame and text and a score "
                      "from 0 to 1.")),
    cpu_row("measure.trace", image_label=("measure-trace", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=1,
            machines=CPU_ONLY, command=_ops_tools("measure_command"), declared=("out/metrics.json",),
            params={"trace": Param("input", required=True), "reference": Param("input", required=True),
                    "min_iou": Param("float", minimum=0.05, maximum=1), "max_delta_e": Param("float", minimum=0, maximum=100),
                    "min_f1": Param("float", minimum=0, maximum=1), "max_jump": Param("float", minimum=0.01, maximum=2),
                    "min_motion": Param("float", minimum=0, maximum=2), "min_frames": Param("float", minimum=0.1, maximum=1)},
            est=estimate(1, "call", "design estimate: two JSON object logs compared frame by frame in plain Python"),
            guidance=("Scores what a program drew against what the golden program drew, from their object logs, not "
                      "their pixels: trace is the run's out/trace.json and reference the golden run's, each a "
                      "render.trace.v1 log that blender.render, manim.render and web.capture write with trace: true "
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
    cpu_row("measure.visual", image_label=("measure-visual", "v3"), state=READS, cacheable=True, seats=SEATS_FFMPEG, wall=1800, default_wall=300, max_files=2,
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
    cpu_row("measure.text_match", image_label=("pe-core", "s16-384"), state=READS, cacheable=True, seats=SEATS_HEAVY, wall=900, default_wall=180, max_files=1,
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
    cpu_row("measure.audio_match", image_label=("clap", "general-fp16"), state=READS, cacheable=True, seats=SEATS_HEAVY, wall=900, default_wall=180, max_files=1,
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
    cpu_row("physics.batch", image_label=("mujoco-warp", "4-1-0"), state=DERIVED, wall=900, default_wall=300, max_files=room(4),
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
                      "a joint limit, or sank a contact past penetration_tolerance (default 0.02 m), with the stable "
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
                      "starts in under a second. physics.run steps the same rows on CPU.")),
    cpu_row("physics.run", state=DERIVED, wall=1800, default_wall=300, max_files=room(4), user_sized=True,
            command=_ops_tools("physics_run_command"), declared=_PHYSICS_OUTPUTS, params=_PHYSICS_RUN,
            est=estimate(10.0, "call", "design estimate: MuJoCo C steps a humanoid at tens of thousands of steps a "
                         "second a core, one row a thread on 16 vCPU"),
            guidance=("Steps one MuJoCo model (MJCF .xml) from a few start states on CPU with MuJoCo C (Apache-2.0): a "
                      "single world, or up to 256 rows, one a thread, count x steps at most 20,000,000. Rows, steps, "
                      "stride, measures and outputs are physics.batch's, in float64; it needs no GPU, no kernel cache and "
                      "no determinism switch (each row steps alone, so the same call gives the same bits). A row whose "
                      "contacts or constraints fill MuJoCo's arena fails the call PHYSICS_OVERFLOW. Use it to try a "
                      "model before a sweep, and physics.batch for many rows.")),
    cpu_row("physics.control", image_label=("robotics", "v1"), state=READS, seats=SEATS_LIGHT, wall=900, default_wall=120,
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
                      "that declares limits.memory_gib 4 shares its host.")),
    cpu_row("physics.measure", state=READS, wall=900, default_wall=120, max_files=room(4),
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
    cpu_row("hair.batch", image_label=("simlayers", "v1"), state=DERIVED, wall=900, default_wall=300, max_files=room(1), machines=GPU_MACHINES, vram_gib=2.0,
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
    cpu_row("crowd.run", image_label=("simlayers", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=room(1),
            command=_ops_tools("crowd_run_command"), declared=_SIM_OUTPUTS, params=_CROWD_RUN,
            est=estimate(10.0, "call", "estimate from a Mac run, 8 Dec 2026: 600 agents x 300 steps in about 2 s in NumPy; a "
                         "step costs about the agent count (a uniform grid finds the neighbours)"),
            guidance=("Walks many simple agents to their goals around each other and around obstacles (a social-force "
                      "rule with a position correction, NumPy, no learned policy): the people in a street, a hall or a "
                      "stadium. crowd is a render.crowd.v1 .json: {\"schema\": \"render.crowd.v1\", \"area\": [x0, y0, "
                      "x1, y1], \"obstacles\": [{\"center\": [x, y], \"radius\": r}], \"groups\": [{\"id\", "
                      "\"count\", \"spawn\": [x0, y0, x1, y1], \"goal\": [x0, y0, x1, y1], \"speed\": [mean, sd] "
                      "m/s, \"radius\" m, \"variants\": [the looks the group wears]}]}, metres, z up, at most 20,000 "
                      "agents. dt (0.1 s) and steps (up to 20,000) run it, stride samples (default steps/100). Rows "
                      "differ by seed (spawn and goal points, speeds and looks); count up to 64, at most 50,000,000 "
                      "agent steps a call. Variants are dealt so neighbours within variant_reach metres at the start "
                      "wear different ones when the group has enough. Measures a row: collisions (pairs overlapping by "
                      "more than 10 % of their radii, counted each sample), clearance_min_m, "
                      "obstacle_penetration_max_m, reached_share, stuck_share, speed_mean, variant_repeats. "
                      "export_row writes that row's out/cache/tracks.json (render.tracks.v1: each agent's position "
                      "and yaw a sample, group, variant and radius) for previs and matte to place a figure along each "
                      "track. Writes out/rows.npz, out/measures.json and out/report.json. Repeats to the bit.")),
    cpu_row("physics.fit", image_label=("simlayers", "v1"), state=SOURCE, wall=1800, default_wall=600, max_files=room(1), user_sized=True,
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
                      "body_mass:<body>, geom_friction:<geom>, joint_damping:<joint>, joint_stiffness:<joint>, "
                      "joint_armature:<joint>, joint_frictionloss:<joint>, gravity_z and qvel0:<joint> (a throw's "
                      "start speed). The run starts from the target's first state (rows.npz) or the model's keyframe "
                      "0 and samples at the target's times, which must fall on the model's timestep. max_evals (300, "
                      "at most 2,000) bounds the runs. Writes out/fit.json (each value, the evaluations, the cost each "
                      "iteration), out/model_fit.xml (the model with the fitted values: run it with physics.run), "
                      "out/rows.npz (the fitted run, physics.run's form), out/report.json, and out/metrics.json, "
                      "measure.trajectory's report of the fitted run: the residual a sample is the mean distance "
                      "between matched points, rms_m within tolerance_m (0.01 m) is the blocker, and the score (1 at "
                      "no residual, 0 at the tolerance) is a reward a training run reads. A check rides with it: the "
                      "fitted run at half the timestep must stay near the fitted run (dt_half_m), so a fit that only "
                      "matches through too large a step is warned. Serial, so the same call repeats to the bit.")),
    cpu_row("measure.trajectory", image_label=("simlayers", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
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

    # -- cinematic sound and electronic music (worker/sound_music.py, in the tool interpreter with numpy and scipy;
    # FluidSynth, sfizz_render and Pd run as programs of their own). Light seats: each reads text or one bounce, holds
    # it in float64 once or twice (a 10 min stereo bounce is about 0.5 GB), and the samplers are single-threaded.
    # Not cacheable for sound.patch, which runs the patch it is sent (Pd can read the clock with [realtime]).
    cpu_row("sound.cues", state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=1,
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
    cpu_row("score.from_cuts", image_label=("scorecuts", "v1"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=3,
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
    cpu_row("music.midi", state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=300, default_wall=120, max_files=2,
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
    cpu_row("music.render", image_label=("surge", "1-3-4"), state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=1800, default_wall=300, max_files=19,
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
    cpu_row("sound.patch", state=DERIVED, seats=1, wall=1800, default_wall=300, max_files=2,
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
    cpu_row("sound.resample", state=FILES, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=67,
            command=_ops_tools("sound_resample_command"),
            declared=("out/resampled.wav", "out/instrument.sfz", "out/slices.json", "out/slices/"),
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
    cpu_row("sound.measure", state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=1,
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
    cpu_row("chem.run", image_label=("chem", "v1"), state=DERIVED, wall=1800, default_wall=300, max_files=56, user_sized=True,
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
    cpu_row("chem.measure", image_label=("chem", "v1"), state=READS, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=2,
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
    # MACE with cuEquivariance's Apache layer fit 32 rows of 1,000 atoms in 30 GiB on a G4 (8 Dec 2026), under 1 GiB a
    # row, so one L4 slot (10 GiB) holds a call of about eight; a larger one fails PHYSICS_OVERFLOW by name. The GPU
    # bake's chem_mace case reads the peak of 8 rows x 1,008 atoms on each type it warms (CACHES.json, its "said").
    # G4 only (10 Dec 2026): the L4 warm's sizing, 8 rows x 1,008 atoms x 50 MACE steps, took 52.5 s at a 22,514 MiB
    # peak of the L4's 24 GiB and exited 1; the plan put chem.batch on the G4 alone past 10 GiB or 30 s.
    cpu_row("chem.batch", image_label=("mace", "mpa-0"), state=DERIVED, wall=900, default_wall=300, max_files=room(1), machines=("g4",), vram_gib=24.0,
            command=_ops_tools("chem_batch_command"), declared=_SIM_OUTPUTS, params=_CHEM_BATCH,
            est=estimate(10.0, "call", "estimate from G4 measurements of the same engines, 8 Dec 2026: OpenMM 8.6.1 "
                         "ran a 1,000-atom system at about 4,000 ns/day alone and eight at 15,633 together under MPS; "
                         "MACE-MPA-0 with cuEquivariance's Apache layer stepped eight 1,000-atom systems 24 times a "
                         "second; first use compiles kernels"),
            guidance=("Runs many replicas (rows) of one molecular system at once on a GPU and samples their energies "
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
    cpu_row("particles.batch", image_label=("newton", "1-8-0"), state=DERIVED, wall=900, default_wall=300, max_files=room(1), machines=GPU_MACHINES, vram_gib=8.0,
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
    cpu_row("sound.design", state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=600, default_wall=120, max_files=65,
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
    cpu_row("foley.events", state=DERIVED, cacheable=True, seats=SEATS_LIGHT, wall=900, default_wall=120, max_files=3,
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
    cpu_row("mix.build", state=DERIVED, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=8,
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
    cpu_row("sound.spatial", image_label=("hrtf", "sadie-d2"), state=DERIVED, cacheable=True, seats=SEATS_HEAVY, wall=1800, default_wall=300, max_files=40,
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
))

#: The core pack's table. A host can add operation packs with ``build_table``.
OPS: dict[str, OpSpec] = build_table((CORE,))
OFFERED_OPS: dict[str, OpSpec] = {name: spec for name, spec in OPS.items() if spec.offered}


def open_ops(table: Mapping[str, OpSpec]) -> tuple[str, ...]:
    """The open catalogue of ``table``, in its order: every offered row that installs nothing."""
    return tuple(name for name, spec in table.items() if spec.offered and spec.installs is None)


OPEN_OPS: tuple[str, ...] = open_ops(OPS)
