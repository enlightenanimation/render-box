"""Superdirector Render Box's wire protocol (contract 2): the call a tenant sends, the session it may hold, the call a
worker runs, and the results.

The engine is a stateless render service. A call names its inputs by signed link and content hash and gets its
outputs back in the engine's staging area or in write slots the caller brings. The engine, its clients and the
worker image use this standard-library module to read and write the same wire format.

Public API (used by the dispatcher, the service routes, the tiers, the worker, ``gw`` and ``vklib/remote.py``):

- Schemas: ``CALL_SCHEMA`` (``render.call.v2``), ``RESULT_SCHEMA`` (``render.result.v2``), ``WORKER_CALL_SCHEMA``,
  ``WORKER_RESULT_SCHEMA``, ``SESSION_OPEN_SCHEMA``, ``SESSION_SCHEMA``, ``SESSION_CALL_SCHEMA``,
  ``WORKER_SESSION_SCHEMA``; ``STATES``, ``TERMINAL_STATES``, ``ERROR_CODES``, ``PRIORITIES``, ``TRAINING``, ``MEDIA``.
- ``Tenant(name, ops, priorities, max_running, blob_hosts)`` and ``parse_tenants(raw, open_ops)``: the
  ``RENDER_TENANTS`` map ``{key: {tenant, ops, priorities, max_running, blob_hosts}}`` keyed by the sha256 of each key,
  so no key is held in the clear after start; ``open_ops`` is the host's default ``ops`` for an entry that names none. ``Tenant.allows(op)``, ``Tenant.lowest``.
- ``validate_call(body, op_table, tenant, *, images) -> RenderCall | RenderRefusal``: the only parser of a call body.
  ``validate_session_open`` and ``validate_session_call`` parse the session bodies the same way.
- ``RenderCall`` (frozen) with ``to_json()``/``from_json()``; ``Input(name, url, sha256, bytes, ref=None)``;
  ``OutputSlot(id, url, kind)``. A call's input may name a render library file instead of a link, ``{name, ref}`` or
  ``{name, ref, sha256}`` (``ref`` a ``lib://`` address, ``sha256`` a pin); the engine resolves it at acceptance
  (``service.Engine.submit``), so an accepted call holds only links.
- ``inputs_sha256(call)``, ``derive_key(...)``, ``request_sha256(body_json)``: the hashes; the key is ``op + ":" +
  24 hex``, ``:a2``, ``:a3`` after a failed attempt. ``request_sha256`` covers the whole body except ``url`` fields;
  the engine hashes ``RenderCall.request_json()``, in which a call that named no ``limits.wall_s`` names the op's
  ceiling (what the engine gave such a call before default walls), so a repeat under the same key still matches a
  call accepted before them while it runs at its default.
- ``WorkerCall.build(...)`` (``render.worker_call.v2``), ``WorkerCall.from_json``; ``WorkerResult.parse``;
  ``WorkerSession`` (``render.worker_session.v1``, a session worker's one file).
- ``RenderResult`` (``render.result.v2``) and ``SessionRecord`` (``render.session.v1``), each with ``to_json``/``from_json``.
- The engine's identity on the wire: ``package_version()`` (the package version this code ships as: the installed
  ``render-box-engine`` distribution's, else the Studio tree's ``packaging/pyproject.toml``; None where neither says,
  as in a checkout of the public repository that is not installed, never a guess) and ``engine_facts(verbs_text, rows)``
  (``{version, contract, verbs_sha256, ops_sha256}``, which ``/health`` and ``ops_list`` carry as ``engine``, so a
  caller such as the SuperDirector MCP can tell whether a self-hosted engine runs the ops a route needs).
- Times: ``iso(unix)`` and ``unix_of(stamp)`` (an ISO 8601 stamp, with any fractional digits, or a finite number of
  unix seconds; None otherwise), the parser shared by the dispatcher, tiers and connectors.
- What an image carries (the open image flavour): ``image_carries(report, root)`` (``{gsap, encoders, openh264}`` from
  an IMAGE.json report or a MANIFEST.json row's ``carries``), ``default_video_codec`` (H.264 with libx264, else VP9),
  ``default_container``, ``video_encoder``, ``container_video``, ``CarriedCall`` and ``carried(call)`` (what a command
  builder reads), ``NOT_IN_IMAGE`` refusals (``missing_encoder_message``, ``GSAP_MISSING``) and ``op_notes`` (how an op
  ran, as ``WorkerResult.notes``).
- Uploads and outputs: ``upload_blob(tenant, scope, sha256)`` (``in/<tenant>/<scope>/<sha256>``), ``output_blob(tenant,
  scope, name)`` (``out/<tenant>/<scope>/<name>``: a call's slots, a world export), ``upload_scope``,
  ``own_staging(blob, tenant, scope)`` (what a staging signs again for a caller), ``UPLOAD_DEFAULT_SCOPE``.
- Shared rules: ``valid_path``, ``output_allowed``, ``installed(op_table)`` (the inputs a table's rows install),
  ``log_path(call_id)``, ``egress_triple(hosts)``,
  ``frame_items(spec, params)`` (the automatic frame-range split), ``split_items(spec, params)`` and
  ``joined(spec, items)`` (a long page capture split into parts the engine joins), ``call_pieces(spec, params,
  items)`` (the pieces a call runs as, each under the wall) and ``default_wall_s(spec, pieces)`` (the wall of a call
  that names none: every caller's one rule; a frame op's per-frame part is ``frames_wall_s`` and ``FRAME_WALL_S``), ``SESSION_FAMILIES``, ``Param``.

Protocol hashes use canonical JSON with sorted keys, compact separators and ASCII encoding.
"""
from __future__ import annotations

import base64
import functools
import hashlib
import json
import math
import os
import re
import ssl
import urllib.parse
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Optional, Sequence

CALL_SCHEMA = "render.call.v2"
RESULT_SCHEMA = "render.result.v2"
WORKER_CALL_SCHEMA = "render.worker_call.v2"
WORKER_RESULT_SCHEMA = "render.worker_result.v2"
SESSION_OPEN_SCHEMA = "render.session_open.v1"
SESSION_SCHEMA = "render.session.v1"
SESSION_CALL_SCHEMA = "render.session_call.v1"
WORKER_SESSION_SCHEMA = "render.worker_session.v1"
CONTRACT = 2
#: The distribution the open package is published as on PyPI (``packaging/pyproject.toml``).
DISTRIBUTION = "render-box-engine"
#: The Studio tree's copy of the package's own ``pyproject.toml`` (an installed package answers from its metadata).
_PYPROJECT = Path(__file__).resolve().parent / "packaging" / "pyproject.toml"
_VERSION_LINE = re.compile(r'^version = "([^"]+)"', re.M)


@functools.lru_cache(maxsize=1)
def package_version() -> str | None:
    """The package version this engine ships as, or None where nothing says it."""
    import importlib.metadata  # noqa: PLC0415 - read once, only by the callers that report the version

    try:
        return importlib.metadata.version(DISTRIBUTION)
    except importlib.metadata.PackageNotFoundError:
        pass
    try:
        text = _PYPROJECT.read_text(encoding="utf-8")
    except OSError:
        return None
    found = _VERSION_LINE.search(text)
    return found.group(1) if found and DISTRIBUTION in text else None


def engine_facts(verbs_text: str, rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """``{version, contract, verbs_sha256, ops_sha256}``: ``verbs_sha256`` is the sha256 of the manifest text
    (``verbs.manifest_text``, the bytes of ``VERBS.json``); ``ops_sha256`` the sha256 of the canonical JSON of the
    sorted ``name@version`` of every row ``rows`` lists available, then the sorted names of the rest, so it changes
    when an op is added, takes a new version, or this host cannot run it."""
    rows = list(rows)
    available = sorted(f"{row['name']}@{row['version']}" for row in rows if row.get("available"))
    unavailable = sorted(str(row["name"]) for row in rows if not row.get("available"))
    listed = json.dumps({"available": available, "unavailable": unavailable}, sort_keys=True,
                        separators=(",", ":"), ensure_ascii=True)
    return {"version": package_version(), "contract": CONTRACT,
            "verbs_sha256": hashlib.sha256(verbs_text.encode("utf-8")).hexdigest(),
            "ops_sha256": hashlib.sha256(listed.encode("ascii")).hexdigest()}

STATES = ("queued", "running", "succeeded", "failed", "cancelled")
TERMINAL_STATES = frozenset({"succeeded", "failed", "cancelled"})
SESSION_STATES = ("starting", "ready", "closed", "failed")
#: The codes a failed call names in ``error.code``.
ERROR_CODES = frozenset({
    "INPUT_UNREADABLE", "INPUT_HASH_MISMATCH", "INPUT_COPY_FAILED", "OUTPUT_NOT_ALLOWED", "OUTPUT_SLOTS_EXCEEDED",
    "OUTPUT_TOO_LARGE", "OUTPUT_SLOT_UNWRITABLE", "OP_NOT_ALLOWED", "WORKER_CREATE_FAILED", "EGRESS_POLICY_UNVERIFIED",
    "WORKER_LOST", "WALL_EXCEEDED", "UNKNOWN_OUTCOME", "OP_FAILED", "GPU_PREEMPTED", "CODE_BUNDLE_MISMATCH",
    "BAD_REQUEST", "ITEMS_FAILED", "SESSION_CLOSED", "SESSION_LOST", "SESSION_LOAD_FAILED",
    "OP_OUT_OF_MEMORY", "OP_DISK_FULL",
    # A call whose op exited 0 having filed none of the concrete files it declared (``WorkerResult.parse``):
    # the work the caller paid for did not happen, so it is not reported as succeeded with empty outputs.
    "OUTPUT_MISSING",
    # A session slot killed at its memory limit (``limits.memory_gib``): its session ends, its neighbours run on.
    "SLOT_OUT_OF_MEMORY",
    # The call needs something the image does not carry (``image_carries``): an H.264 encoder on an image without
    # libx264 or the person's OpenH264, or GSAP for a page that calls gsap.* on an image without it. Never swapped.
    "NOT_IN_IMAGE",
    # A call that waited the engine's whole line (``LINE_MAX_S``) and never had a machine: nothing ran.
    "RENDER_CAPACITY_FULL",
    # A call that named ``limits.deadline_s`` and was still in the line when it passed: nothing ran.
    "RENDER_DEADLINE_PASSED",
    # A call another gateway accepted its key for, for another request (several gateways, ``lease.Leases.reserve``):
    # this gateway accepted it before it could know, so it settles failed by name and nothing ran.
    "IDEMPOTENCY_CONFLICT",
    # A physics world that overflowed its contact or constraint buffer (``worker/physics.py``): the dropped contacts make
    # the result wrong and not reproducible, so the call returns none.
    "PHYSICS_OVERFLOW",
    # A camera solve that ran but failed a blocker of its own report (``worker/camera_solve.py``): too few frames
    # solved, points that do not land where they were seen, or too few points. Its outputs say which; none is a camera
    # to lay CG on.
    "CAMERA_SOLVE_UNRELIABLE",
    # A picture ``image.pixel_clean`` was asked to recover whose pixel grid its frames do not agree on (or that has none):
    # a guessed grid would smear every cell, so the call returns nothing and names ``mode: convert``.
    "PIXEL_GRID_UNRELIABLE",
    # Splats ``splat.train`` trained that do not reproduce the views held out from training (``worker/splat_train.py``):
    # their PSNR or SSIM is under the call's bar. Its outputs say by how much; none is a scene to render.
    "SPLAT_TRAIN_UNRELIABLE",
    # A reference world ``real2sim.reconstruct`` built but cannot stand behind (``worker/real2sim.py``): no picture's
    # metric depth meets enough of the solve's points to scale it, or the scaled world fails a blocker of its own report
    # (the pictures disagree on the scale, or the aligned depth misses the solve's points). Its outputs say which.
    "REAL2SIM_UNRELIABLE",
    # ``measure.xray`` given renders no reference frame shares a camera and lens with: there is nothing to compare.
    "XRAY_UNPAIRED",
    # A molecule ``blender.render`` imported (``params.molecules``) whose scene object does not match its own file
    # (``worker/molecule_check.py``: atoms, elements, positions, declared bonds, backbone): no frame rendered, and
    # ``out/molecules.json`` names the file and the check.
    "MOLECULE_MISMATCH",
    "MOCAP_NO_SUBJECT", "MOCAP_CLIP_TOO_SHORT", "MOCAP_NO_PERSON",
    "MOCAP_REPROJECTION_HIGH", "MOCAP_FOOT_SLIDE_HIGH", "MOCAP_JOINT_LIMITS",
    # Library refusals when accepting a call or retrying one whose input was removed.
    "LIBRARY_ADDRESS_INVALID", "LIBRARY_QUERY_INVALID", "LIBRARY_QUERY_TOO_DEEP", "LIBRARY_NOT_FOUND",
    "LIBRARY_REF_CHANGED", "LIBRARY_TAKEN_DOWN", "LIBRARY_RATE_LIMITED", "LIBRARY_LOADING",
    # A call sent to a world (``world_call``) whose writing session was gone or detached at its turn, or whose
    # ``if_version`` found the scene changed since: nothing ran.
    "WORLD_NOT_OPEN", "WORLD_MOVED"})
#: ``GPU_UNAVAILABLE:<reason>`` carries its reason after the colon; ``resize_error`` adds Batch's own code.
GPU_UNAVAILABLE_REASONS = frozenset({"allocation_timeout", "start_task_failed", "node_unusable", "resize_error"})
#: Admission priorities, highest first. ``training`` (map part 5 decision 5, 12 Dec 2026) is the preemptible batch for
#: training, behind every other priority: only a key whose ``priorities`` list it may use it, it is never a key's
#: default (``Tenant.lowest``), and the dispatcher runs it on Spot only under its own ceiling (dispatcher, Training).
TRAINING = "training"
PRIORITIES = ("high", "normal", "low", TRAINING)
#: The longest an accepted call waits in the engine's line for a machine (``dispatcher`` module docstring, Admission):
#: a call still waiting then fails with ``RENDER_CAPACITY_FULL``. Read links and write slots must outlive this
#: wait plus the call's wall time.
LINE_MAX_S = 3600
MEDIA = ("gemini", "minimax")
OUTPUT_RULES = ("tree", "declared")
SLOT_KINDS = ("azure_append", "put")
#: Whether a link is one the engine's own staging issued: a local engine's staging serves links on the engine's own
#: address, which no https check accepts. The hosted engine has none.
Issued = Optional[Callable[[str], bool]]
PROVISIONING_MODES = ("spot", "auto")
MAX_GPUS = ("l4", "g4")
COMPUTES = ("cpu", "gpu")

IDEMPOTENCY_RE = re.compile(r"[A-Za-z0-9_.:-]{8,128}")
#: A tag, scope or actor: 1-63 of ``[A-Za-z0-9_.-]``, never ``.`` or ``..`` (a scope is a storage path segment).
TAG_RE = re.compile(r"(?!\.{1,2}\Z)[A-Za-z0-9_.-]{1,63}")
TENANT_RE = re.compile(r"[a-z0-9][a-z0-9-]{0,30}")
SHA256_RE = re.compile(r"[0-9a-f]{64}")
SEGMENT_RE = re.compile(r"[A-Za-z0-9._-]+")
ID_RE = re.compile(r"[A-Za-z0-9_-]{1,64}")
SLOT_ID_RE = re.compile(r"[A-Za-z0-9_.:-]{1,64}")
IMAGE_ID_RE = re.compile(r"[A-Za-z0-9-]{8,64}")
HOST_RE = re.compile(r"[a-z0-9.-]{1,253}")
#: Names that are never a public host (P3): an input link is fetched by Azure Storage on the engine's behalf.
INTERNAL_HOST_SUFFIXES = (".internal", ".local", ".localhost")
#: A Blender data-block name in a session patch: printable, no control characters, at most 63 characters.
NAME_RE = re.compile(r"[^\x00-\x1f\x7f]{1,63}")

#: A render library address's scheme and longest form (``lib://`` + a 48-character collection + ``/`` + a 400-character
#: path); the library's own parser checks the grammar when it resolves the ref.
LIBRARY_SCHEME = "lib://"
LIBRARY_REF_MAX = 460
#: An input's bound: Put Blob From URL's 5000 MiB, so a copy-in always fits one request.
INPUT_MAX_BYTES = 5000 * 1024 * 1024
#: An output's bound on an engine staging slot (the worker's disk is the real limit at 80 GiB).
OUTPUT_MAX_BYTES = 4 * 1024 * 1024 * 1024
RESULT_MAX_BYTES = 4 * 1024 * 1024
#: How long an upload link the engine's staging issues stays good, and how many files one upload request may list.
UPLOAD_TTL_S = 3600
MAX_UPLOADS = 256
#: The bytes one call may have copied into staging, all its copied inputs together (one input's own bound is
#: ``INPUT_MAX_BYTES``). Inputs on the tenant's registered hosts are not copied.
COPY_MAX_BYTES = INPUT_MAX_BYTES
MEMBERS_MAX_BYTES = 1024 * 1024
PATCH_MAX_BYTES = 64 * 1024
MAX_INPUTS = 20000
#: A world version lists at most this many files (``world.MAX_FILES``), and a call or a session that loads one takes at
#: most this many inputs in all, its world's files and its own.
WORLD_MAX_FILES = 2048
MAX_ITEMS = 64
MAX_ARGV = 256
#: ``image.sheet``: at most this many pictures and columns, and pixels a side of the sheet. A label is refused when it
#: cannot fit its two lines at the cell's size (``worker.ops_tools.refuse_sheet_labels``).
SHEET_PICTURES_MAX = 64
#: ``image.pixel_clean``'s frames a call: one grid and one palette are found across all of them together.
PIXEL_FRAMES_MAX = 120
SHEET_COLUMNS_MAX = 16
SHEET_SIDE_MAX = 4096
#: ``limits.hold_s``: a one-use worker kept stopped after settle for the caller to read, then auto-deleted.
HOLD_MAX_S = 900
#: ``limits.keep_warm_s``: how long the warm state a call of a warm row (``ops.OpSpec.warm``) runs on is kept for the
#: same tenant and scope's next call after this call settles; 0 makes and keeps no state for the call. A state is kept
#: until the latest moment any of its calls asked for. The default is 15 s (60 s until 21 Dec 2026: 166 of 178 reuses
#: came within 15 s of the state's previous piece) and the maximum is 900 s.
KEEP_WARM_S = 15
KEEP_WARM_MAX_S = 900
#: ``limits.deadline_s``: the most seconds a call will wait in the engine's line for its machine, 1 to ``LINE_MAX_S``.
#: A call whose measured expected wait is longer is refused at once (``RENDER_DEADLINE_UNREACHABLE``, with
#: ``expected_wait_s``); one still waiting when it passes fails ``RENDER_DEADLINE_PASSED``.
#: Frames per item when a frame range is split automatically.
FRAME_CHUNK = 24
#: A page capture (an op with a ``join`` row, ``web.capture``) whose ``seconds`` at its ``fps`` come to more than
#: ``SPLIT_ABOVE_FRAMES`` frames is split into parts of about ``SPLIT_PART_FRAMES`` frames, each on its own worker, and
#: joined. Bench 11-12 on 3XL: a part of 200 frames rendered in 7.4 to 9 s after a 2.9 to 5.2 s plan, where one worker
#: takes 1.2 s an output second, so below 900 frames (30 s at 30 fps) the extra creates and plans cost more wall than
#: the parallel capture saves.
SPLIT_PART_FRAMES = 300
SPLIT_ABOVE_FRAMES = 900
#: The frame rates HyperFrames' distributed renderer takes (its ``DISTRIBUTED_FPS``); a capture at another rate runs
#: whole.
SPLIT_FPS = (24, 25, 30, 60)

_CALL_KEYS = frozenset({"schema", "op", "op_version", "idempotency_key", "inputs", "params", "members", "outputs",
                        "limits", "priority", "image_id", "tag", "items", "scope", "world"})
_SESSION_OPEN_KEYS = frozenset({"schema", "op_family", "compute", "idempotency_key", "inputs", "limits", "priority",
                                "image_id", "tag", "scope", "world", "actor"})
_SESSION_CALL_KEYS = frozenset({"schema", "op", "op_version", "idempotency_key", "inputs", "params", "outputs",
                                "limits", "items", "actor"})


class RenderRefusal(Exception):
    """A named refusal: ``validate_call`` returns one; the builders and parsers raise one. ``details`` are further
    keys of its document, beside ``code`` and ``message`` (a ``WORLD_MOVED`` carries ``head`` and ``paths``)."""

    def __init__(self, code: str, message: str, http: int = 400, *, details: Mapping[str, Any] | None = None) -> None:
        super().__init__(code)
        self.code, self.message, self.http, self.details = code, message, http, dict(details or {})

    def doc(self) -> dict[str, Any]:
        return {"code": self.code, "message": self.message, **self.details}

    def __repr__(self) -> str:
        return f"RenderRefusal({self.code!r}, {self.message!r})"


@functools.lru_cache(maxsize=1)
def tls_roots() -> ssl.SSLContext:
    """The public roots every outside HTTPS connection of the engine verifies against, from certifi where it is
    installed. The gateway's base image (Azure Linux) trusts only Microsoft's roots: its own store refused a Google
    host's certificate (the first IAM signBlob on Cloud Run, 4 Dec 2026) and a caller's Hugging Face link
    (``INPUT_COPY_FAILED ... SSLCertVerificationError``, 10 Dec 2026). certifi's roots also verify Azure's hosts. A
    machine without certifi verifies against its own store."""
    try:
        import certifi  # noqa: PLC0415
    except ImportError:
        return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


def is_error_code(code: Any) -> bool:
    """A failed call's ``error.code``: one of ``ERROR_CODES`` or ``GPU_UNAVAILABLE:<reason>``."""
    if not isinstance(code, str):
        return False
    if code.startswith("GPU_UNAVAILABLE:"):
        reason = code.split(":")[1]
        return reason in GPU_UNAVAILABLE_REASONS and (reason != "resize_error") == (code.count(":") == 1)
    return code in ERROR_CODES


def canonical_sha256(value: Any) -> str:
    """Canonical SHA-256 hash for values that can already be encoded as JSON."""
    body = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(body.encode()).hexdigest()


def key_sha256(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def _bad(message: str) -> RenderRefusal:
    return RenderRefusal("BAD_REQUEST", message)


def _whole(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _seconds(value: Any) -> float | None:
    """A non-negative finite number of seconds as a float, else None (a worker that did not measure it)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        return None
    return float(value)


# -- what an image carries (the open image flavour) ------------------------------------------------------

#: The image row field (MANIFEST.json, written by the bake from the image's own IMAGE.json) and the IMAGE.json field
#: that say what an image carries: ``{"gsap": bool, "encoders": [FFmpeg encoder names]}``.
CARRIES_FIELD = "carries"
#: What ``render_cpu.sh``'s gates require of the distribution FFmpeg (the recipe fails without one), plus FFmpeg's
#: native AAC: an image report from that recipe (it records ``ffmpeg-apt`` among its binaries) carries these.
RENDER_CPU_ENCODERS = ("aac", "dxv", "gif", "hap", "libmp3lame", "libopus", "libsvtav1", "libvorbis", "libvpx-vp9",
                       "libx264", "libx265", "prores_ks")
#: Per video codec of the media ops, the FFmpeg encoder that makes it. H.264 is libx264, or Cisco's OpenH264 where the
#: person turned it on (``OPENH264_LIBRARY``); nothing else ever stands in for a codec the call named.
VIDEO_ENCODERS = {"h264": "libx264", "hevc": "libx265", "vp9": "libvpx-vp9", "av1": "libsvtav1",
                  "prores": "prores_ks", "gif": "gif", "hap": "hap", "hap_alpha": "hap", "hap_q": "hap", "dxv": "dxv"}
#: The open image's opt-in H.264 (``codecs.sh enable-openh264``): Cisco's own library in the data volume (the same
#: place as Blender), under the worker's root, checked against Cisco's checksum for either architecture, as the
#: image's ``ffmpeg-select`` checks it before it runs the OpenH264 build. Present and matching, ``-c:v libopenh264``
#: works; otherwise the image has no H.264 encoder.
OPENH264_LIBRARY = "data/.engine/codecs/libopenh264.so.8"
#: The same file inside the engine's data folder (``RENDER_DATA``): where ``enable-openh264`` puts it, and where a
#: machine under ``<data>/machines/<name>/`` finds it, since its own root is not the image's.
OPENH264_IN_DATA = OPENH264_LIBRARY.removeprefix("data/")
#: Cisco's own checksums of libopenh264 2.6.0 (soname .8): linux64, then linux-arm64.
OPENH264_MD5S = ("1859c0aaf825429cbf36f1f496c5e08c", "9394e36085a540e34fc6e5d16929f151")
#: Where the render recipe (``images/render_cpu.sh``, both flavours, and the GPU tools tarball) lays each program and
#: folder out, by the name the command builders ask for (``worker/call_inputs.tool``): the ``tools`` of every image
#: record, which names none of its own. A native host's record (``toolchain``, ``render setup``) names each tool's
#: paths under its ``tools`` field, and ``image_carries`` reads those instead; a tool it lacks has no path.
IMAGE_TOOLS = {
    "python": "/usr/local/bin/python3", "python.gfx": "/opt/tools/gfx/bin/python",
    "python.manim": "/opt/tools/manim/bin/python", "python.ml": "/opt/tools/ml/bin/python",
    "python.cad": "/opt/tools/cad/bin/python", "python.chem": "/opt/tools/chem/bin/python",
    "python.filmlut": "/opt/tools/filmlut/bin/python",
    "gmsh": "/opt/tools/gmsh/bin/gmsh", "ccx": "/usr/bin/ccx", "pynite": "/opt/tools/gfx/bin/python",
    "python.matchering": "/opt/tools/matchering/bin/python", "marp": "/opt/tools/marp/node_modules/.bin/marp",
    "vhs": "/opt/tools/bin/vhs", "ttyd": "/usr/bin/ttyd",
    "tony-lut": "/opt/tools/luts/tony_mc_mapface.dds", "mypaint-strokes": "/opt/tools/bin/mypaint-strokes",
    "ffmpeg": "/usr/bin/ffmpeg", "ffprobe": "/usr/bin/ffprobe", "ffmpeg.lgpl": "/opt/render/bin/ffmpeg",
    "blender": "/opt/render/blender/blender", "node": "/opt/tools/node/bin/node", "bash": "/bin/bash",
    "mmdc": "/opt/tools/mermaid/node_modules/.bin/mmdc", "mmdc.config": "/opt/tools/mermaid/puppeteer.json",
    "dot": "/usr/bin/dot", "d2": "/opt/tools/bin/d2", "typst": "/opt/tools/bin/typst", "resvg": "/opt/tools/bin/resvg",
    "rsvg-convert": "/usr/bin/rsvg-convert", "fonts": "/opt/tools/fonts",
    "gifsicle": "/usr/bin/gifsicle",
    "vips": "/usr/bin/vips", "vipsthumbnail": "/usr/bin/vipsthumbnail", "glslang": "/usr/bin/glslangValidator",
    "whisper": "/opt/tools/bin/whisper-cli", "whisper-server": "/opt/tools/bin/whisper-server",
    "hyperframes": "/opt/tools/hf/node_modules/hyperframes", "vendor": "/opt/tools/vendor", "models": "/opt/tools/models",
    "caption-font": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "python.vision": "/opt/tools/venv/bin/python", "face-landmarker": "/opt/tools/models/face_landmarker.task",
    "deep-filter": "/opt/tools/bin/deep-filter", "openvoice": "/opt/tools/models/openvoice-v2-converter",
    "mpfb": "/opt/tools/mpfb", "molnodes": "/opt/tools/molnodes",
    "fluidsynth": "/usr/bin/fluidsynth", "soundfont.gm": "/usr/share/sounds/sf3/MuseScore_General_Full.sf3",
    "sfizz_render": "/opt/tools/bin/sfizz_render", "pd": "/usr/bin/puredata", "instruments": "/opt/tools/instruments",
    "motion": "/opt/tools/motion", "inkjs": "/opt/tools/inkjs", "godot": "/opt/tools/bin/godot",
    "alicevision": "/opt/tools/alicevision",
    "surgepy": "/opt/tools/surge", "hrtf": "/opt/tools/hrtf",
    "xprite": "/opt/tools/xprite/node_modules/@xprite/pixelate",
    "style-dictionary": "/opt/tools/style-dictionary/node_modules/style-dictionary/bin/style-dictionary.js",
    "msdfgen": "/opt/tools/bin/msdfgen",
}


#: What the ML set adds to ``IMAGE_TOOLS`` (``images/render_ml.sh``: the interpreter of ``worker/ml_media.py``, PyTorch
#: with CUDA, SeedVR2's code, Depth Anything 3's and Video Depth Anything's, LivePortrait's human parts and MoCapAnything's), and the GPU image's simulation interpreter (``python.gpusim``: Warp, MuJoCo Warp and
#: MJX, ``images/render_gpu.sh``, through the ``python-gpu`` launcher that puts the venv's own CUDA 13 libraries first
#: on the library path) that ``physics.batch`` and ``particles.batch`` run in, and ``chem.batch``'s two: OpenMM's
#: (``python.openmm``) and MACE's (``python.mace``: PyTorch, TorchSim, MACE and cuEquivariance's Apache-2.0 layer), and
#: Brush's release binary (``brush``, ``images/render_gpu.sh``) that ``splat.train`` runs on Vulkan. Only the hosted image (a record named ``HOSTED_IMAGE``) carries them.
HOSTED_IMAGE = "render-cpu-film"
ML_TOOLS = {"python.mlg": "/opt/tools/mlg/bin/python", "seedvr2": "/opt/tools/seedvr2", "da3": "/opt/tools/da3",
            "liveportrait": "/opt/tools/liveportrait", "mocap": "/opt/tools/mocap", "latentsync": "/opt/tools/latentsync",
            "python.gpusim": "/opt/tools/gpusim/bin/python-gpu", "python.openmm": "/opt/tools/openmm/bin/python-gpu",
            "python.mace": "/opt/tools/mace/bin/python-gpu", "brush": "/opt/tools/brush/brush_app"}
#: What an engine whose image has no ML set says of its operations.
ML_SET_ABSENT = ("this engine's image does not carry the ML set, and no image but the hosted Render Box's does yet "
                 "(docs/ml-models.md says what the set is)")


def image_carries(report: Any, root: Any = None, data: Any = None) -> dict[str, Any]:
    """What an image carries, from its own record: an IMAGE.json report, or its MANIFEST.json row. ``{"gsap": bool,
    "encoders": sorted FFmpeg encoder names, "openh264": bool, "tools": {name: path}}``, read in this order:

    1. the record's ``carries`` (what a bake writes into the image row);
    2. the open image's report: ``versions.ffmpeg_encoders`` (its FFmpeg's own ``-encoders``) and GSAP when a binary
       named ``gsap`` is recorded (the open image records none);
    3. a ``render_cpu.sh`` report (``ffmpeg-apt`` among its binaries): ``RENDER_CPU_ENCODERS``, which its gates
       require, and GSAP from its ``gsap`` binary;
    4. anything else carries no GSAP and no encoder.

    ``openh264`` is the person's opt-in: Cisco's library with Cisco's checksum, read from the engine's data folder
    ``data`` when that is given (``OPENH264_IN_DATA``), else from ``root`` (``OPENH264_LIBRARY``). ``tools`` is ``record_tools`` of the record. The defaults it decides
    are ``default_video_codec`` and ``default_container``."""
    report = report if isinstance(report, Mapping) else {}
    binaries = {b.get("name") for b in report.get("binaries") or () if isinstance(b, Mapping)}
    explicit = report.get(CARRIES_FIELD)
    listed = (report.get("versions") or {}).get("ffmpeg_encoders") if isinstance(report.get("versions"), Mapping) else None
    if isinstance(explicit, Mapping):
        gsap, encoders = explicit.get("gsap") is True, explicit.get("encoders") or ()
    elif isinstance(listed, list):
        gsap, encoders = "gsap" in binaries, listed
    elif "ffmpeg-apt" in binaries:
        gsap, encoders = "gsap" in binaries, RENDER_CPU_ENCODERS
    else:
        gsap, encoders = False, ()
    return {"gsap": gsap, "encoders": sorted({str(e) for e in encoders}), "openh264": openh264_enabled(root, data),
            "tools": record_tools(report)}


def record_tools(report: Mapping[str, Any]) -> dict[str, str]:
    """Each program's path by its name: a native record's ``tools`` (each tool's ``paths``), else ``IMAGE_TOOLS``, with
    ``ML_TOOLS`` for the hosted image's record."""
    tools = report.get("tools")
    if not isinstance(tools, Mapping):
        return {**IMAGE_TOOLS, **(ML_TOOLS if report.get("name") == HOSTED_IMAGE else {})}
    return {str(key): str(path) for entry in tools.values() if isinstance(entry, Mapping)
            for key, path in (entry.get("paths") or {}).items() if path}


def openh264_enabled(root: Any, data: Any = None) -> bool:
    """Whether the person turned on Cisco's OpenH264: the library present with Cisco's checksum, in the engine's data
    folder ``data`` when it is given, else under ``root``."""
    if data is not None:
        library = Path(data) / OPENH264_IN_DATA
    elif root is not None:
        library = Path(root) / OPENH264_LIBRARY
    else:
        return False
    try:
        bytes_ = library.read_bytes()
    except OSError:
        return False
    return hashlib.md5(bytes_, usedforsecurity=False).hexdigest() in OPENH264_MD5S


def default_video_codec(carries: Mapping[str, Any]) -> str:
    """The video an op encodes when the call names none: H.264 on an image with libx264, else VP9. VP9 rather than
    AV1 because it is the one codec every encoder of such an image writes (HyperFrames' and Manim's own WebM is VP9,
    and FFmpeg has libvpx), and it plays where AV1 needs a hardware decoder (Safari before AV1 hardware); SVT-AV1
    stays an explicit choice. The person's OpenH264 makes an explicit h264 possible, never the default."""
    return "h264" if "libx264" in carries.get("encoders", ()) else "vp9"


def default_container(carries: Mapping[str, Any]) -> str:
    """The container an op writes when the call names none: MP4 for H.264, WebM (VP9 with Opus) otherwise."""
    return "mp4" if default_video_codec(carries) == "h264" else "webm"


def video_encoder(codec: str, carries: Mapping[str, Any]) -> str | None:
    """The FFmpeg encoder that makes ``codec`` on this image, or None when the image carries none: H.264 is libx264,
    else Cisco's OpenH264 when the person turned it on."""
    encoders = carries.get("encoders", ())
    if codec == "h264" and "libx264" not in encoders:
        return "libopenh264" if carries.get("openh264") else None
    wanted = VIDEO_ENCODERS.get(codec)
    return wanted if wanted in encoders else None


def container_video(holds: Iterable[str], carries: Mapping[str, Any]) -> str | None:
    """The video a container whose codecs are ``holds`` gets when the call names none: the image's default when it
    holds it, else AV1 in a container that holds AV1 (an MP4 on an image without libx264), else None (the call must
    name one)."""
    holds = set(holds)
    default = default_video_codec(carries)
    if default in holds:
        return default
    return "av1" if "av1" in holds and video_encoder("av1", carries) else None


def missing_encoder_message(codec: str, carries: Mapping[str, Any]) -> str:
    """The refusal of a codec this image cannot make, by name (``NOT_IN_IMAGE``)."""
    if codec == "h264":
        return ("this image carries no H.264 encoder (no libx264, and OpenH264 is not turned on): ask for video vp9 "
                "or av1 (webm), or turn on Cisco's OpenH264 by running enable-openh264 where the engine runs")
    return f"this image carries no {VIDEO_ENCODERS.get(codec, codec)} encoder for video {codec}"


#: What ``image_carries`` reads from a ``render_cpu.sh`` report: the image's installed tool capabilities.
HOSTED_CARRIES = {"gsap": True, "encoders": sorted(RENDER_CPU_ENCODERS), "openh264": False, "tools": {**IMAGE_TOOLS, **ML_TOOLS}}


class CarriedCall:
    """A worker call as a command builder reads it, with ``carries``, what the image it runs on carries
    (``image_carries``); every other attribute is the call's own. The worker builds every argv through one, from its
    own ``IMAGE.json``; the dispatcher's check before dispatch, from the image row."""

    def __init__(self, call: Any, carries: Mapping[str, Any]) -> None:
        self._call = call
        self.carries = carries

    def __getattr__(self, name: str) -> Any:
        return getattr(self._call, name)


def carried(call: Any) -> Mapping[str, Any]:
    """What the image of ``call`` carries: its ``carries`` when it is a ``CarriedCall``; ``HOSTED_CARRIES`` for a call
    that names none (a builder called directly, as the contract tests build every hosted argv)."""
    carries = getattr(call, "carries", None)
    return carries if isinstance(carries, Mapping) else HOSTED_CARRIES


#: The refusal of a page or scene that calls GSAP on an image without it (``NOT_IN_IMAGE``).
GSAP_MISSING = ("this scene uses GSAP, which this image does not carry; add it yourself or use the plain timeline")


# -- paths and hosts ---------------------------------------------------------------------------------------

def valid_path(path: Any) -> bool:
    """The tree's path rule: relative POSIX, segments ``[A-Za-z0-9._-]+`` but never ``.`` or ``..``, at most 16
    segments and 255 bytes."""
    if not isinstance(path, str) or not path or path.startswith("/") or len(path.encode()) > 255:
        return False
    segments = path.split("/")
    return len(segments) <= 16 and all(SEGMENT_RE.fullmatch(s) and s not in (".", "..") for s in segments)


def log_path(call_id: str) -> str:
    """Every call's full log, always its last slot."""
    return f"run/calls/{call_id}.log"


#: The folder whose files a script calls finished: what a call past its wall, or one whose script failed, still
#: hands back beside its log (``render_worker.keep_finished``). Everything else it wrote stays out.
KEEP_DIR = "out/keep/"


def finished_file(out: Any) -> bool:
    """Whether an output row is a file its script had finished (``KEEP_DIR``)."""
    return isinstance(out, Mapping) and str(out.get("path")).startswith(KEEP_DIR)


def output_allowed(rule: str, declared: Sequence[str], path: str) -> bool:
    """``tree``: any file of the tree. ``declared``: only a declared path, or a file under a declared folder (a
    declared entry ending in ``/``)."""
    if not valid_path(path):
        return False
    if rule == "tree":
        return True
    return any(path == d or (d.endswith("/") and path.startswith(d)) for d in declared)


def installed(op_table: Mapping[str, Any]) -> set[str]:
    """The inputs the rows of ``op_table`` install before they run (``OpSpec.installs``). A call names one only for
    the row that installs it, and a session names none: such an input reaches the worker as ``code``, apart from the
    files, and is never one of the files an op reads."""
    return {spec.installs for spec in op_table.values() if spec.installs is not None}


def checked_uploads(files: Any) -> list[Mapping[str, Any]]:
    """The files of a ``POST /render/uploads`` body, 1-``MAX_UPLOADS`` of ``{name, sha256, bytes}``, or a
    ``BAD_REQUEST`` refusal: one check for every staging that signs uploads."""
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_UPLOADS:
        raise RenderRefusal("BAD_REQUEST", f"an upload request lists 1-{MAX_UPLOADS} files")
    for f in files:
        if (not isinstance(f, dict) or set(f) != {"name", "sha256", "bytes"} or not isinstance(f["name"], str)
                or not isinstance(f["sha256"], str) or not SHA256_RE.fullmatch(f["sha256"])
                or not isinstance(f["bytes"], int) or isinstance(f["bytes"], bool)
                or not 0 <= f["bytes"] <= INPUT_MAX_BYTES):
            raise RenderRefusal("BAD_REQUEST", f"an upload is {{name, sha256, bytes up to {INPUT_MAX_BYTES}}}")
    return files


#: The scope an upload, a call or a session names when it names none (as ``world.DEFAULT_SCOPE`` for worlds).
UPLOAD_DEFAULT_SCOPE = "default"


def upload_scope(raw: Any) -> str:
    """The scope uploads are kept under: the caller's ``scope`` (``TAG_RE``), else ``UPLOAD_DEFAULT_SCOPE``."""
    if raw is None:
        return UPLOAD_DEFAULT_SCOPE
    if not isinstance(raw, str) or not TAG_RE.fullmatch(raw):
        raise RenderRefusal("BAD_REQUEST", "scope is 1-63 of [A-Za-z0-9_.-], not . or ..")
    return raw


def upload_blob(tenant: str, scope: Any, sha256: str) -> str:
    """An upload's staging name, ``in/<tenant>/<scope>/<sha256>``: content-addressed within one tenant's scope.
    A caller can only resolve an upload's hash within its own scope."""
    return f"in/{tenant}/{upload_scope(scope)}/{sha256}"


def output_blob(tenant: str, scope: Any, name: str) -> str:
    """An output's staging name, ``out/<tenant>/<scope>/<name>``: a call's slot (``<call_id>/a<n>/<k>``, the call's
    or its session's ``scope``) or a world export (``export/<bundle>.rwb``, the export's ``scope``), so a caller in
    one scope can never name another scope's output by its call id or bundle."""
    return f"out/{tenant}/{upload_scope(scope)}/{name}"


def own_staging(blob: str, tenant: str, scope: Any) -> bool:
    """Whether a staging name is this tenant's own to sign again for a caller in ``scope``: one of its uploads in that
    scope (``upload_blob``) or one of its outputs in that scope (``output_blob``). Every staging's ``blob_of`` asks
    this."""
    parts = blob.split("/")
    if len(parts) < 4 or parts[1] != tenant or parts[2] != upload_scope(scope):
        return False
    if parts[0] == "out":
        return len(parts) >= 5 and all(parts)
    return parts[0] == "in" and len(parts) == 4 and SHA256_RE.fullmatch(parts[3]) is not None


def https_host(url: Any) -> str | None:
    """The lower-case host of an https link to a public name, or None for anything else."""
    if not isinstance(url, str) or len(url) > 8192:
        return None
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        return None
    host = (parts.hostname or "").lower()
    if parts.scheme != "https" or not HOST_RE.fullmatch(host) or parts.username or not _public_name(host):
        return None
    return host


def _public_name(host: str) -> bool:
    """A dotted name whose last label is not a number: an IP literal in any spelling (``10.0.0.4``, ``2130706433``,
    ``0x7f.1``), a one-label name (``localhost``) and an internal suffix are refused (P3)."""
    last = host.rstrip(".").rsplit(".", 1)[-1]
    if "." not in host.strip(".") or not last or last.isdigit() or re.fullmatch(r"0x[0-9a-f]*", last):
        return False
    return not host.rstrip(".").endswith(INTERNAL_HOST_SUFFIXES)


def egress_triple(hosts: Iterable[str] | None) -> list | None:
    """The egress triple an ACA worker must read back before it starts: Deny, the sorted hosts, no transforms. A
    Batch VM has no policy (None). The dispatcher mints it into the worker call and the tier checks its box against
    it, both through this one function."""
    return None if hosts is None else ["Deny", sorted(set(hosts)), []]


# -- times -------------------------------------------------------------------------------------------------

_STAMP_RE = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?(Z|[+-]\d\d:\d\d)?$")


def iso(unix: float | None) -> str | None:
    if unix is None:
        return None
    return datetime.fromtimestamp(unix, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def unix_of(stamp: Any) -> float | None:
    """Unix seconds from a finite number, or from an ISO 8601 stamp with any number of fractional digits (Batch
    writes seven) and a zone (none means UTC); None for anything else."""
    if isinstance(stamp, bool):
        return None
    if isinstance(stamp, (int, float)):
        return float(stamp) if math.isfinite(stamp) else None
    if not isinstance(stamp, str):
        return None
    match = _STAMP_RE.match(stamp.strip())
    if not match:
        return None
    base, fraction, zone = match.groups()
    try:
        moment = datetime.fromisoformat(base + ("+00:00" if zone in (None, "Z") else zone))
    except ValueError:
        return None
    return moment.timestamp() + (float("0." + fraction) if fraction else 0.0)


# -- tenants -----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Tenant:
    """One key's entry. ``ops`` None is every op; ``priorities`` is ordered highest first; ``max_running`` caps the
    tenant's open calls and sessions (``RENDER_TENANT_BUSY``); ``blob_hosts`` are storage hosts its workers may reach
    besides the engine's staging host."""
    name: str
    ops: frozenset[str] | None
    priorities: tuple[str, ...]
    max_running: int | None
    blob_hosts: tuple[str, ...]
    max_group_in_flight: int | None = None

    def allows(self, op: str) -> bool:
        return self.ops is None or op in self.ops

    @property
    def lowest(self) -> str | None:
        """The priority a call or session that names none takes: the key's lowest but ``training``, which is never a
        default; None for a key that may use only ``training``, whose calls must name it."""
        usual = [p for p in self.priorities if p != TRAINING]
        return usual[-1] if usual else None


def parse_tenants(raw: str, open_ops: Sequence[str]) -> dict[str, Tenant]:
    """``RENDER_TENANTS``: ``{key: {tenant, ops?, priorities?, max_running?, blob_hosts?}}`` -> ``{sha256(key):
    Tenant}``. A key is at least 32 characters. An entry that names no ``ops`` gets ``open_ops``, the host's open
    catalogue (the gateway's: ``ops.open_ops`` of its table, every offered op that installs nothing). ValueError
    names the first entry that is not one."""
    doc = json.loads(raw or "{}")
    if not isinstance(doc, dict):
        raise ValueError("RENDER_TENANTS is a JSON object of key to entry")
    tenants: dict[str, Tenant] = {}
    for key, entry in doc.items():
        if not isinstance(key, str) or len(key) < 32 or not isinstance(entry, dict):
            raise ValueError("a RENDER_TENANTS key is at least 32 characters and maps to an object")
        name = entry.get("tenant")
        if not isinstance(name, str) or not TENANT_RE.fullmatch(name):
            raise ValueError("a tenant name is [a-z0-9-], at most 31 characters")
        ops = entry.get("ops", list(open_ops))
        if ops == "*":
            ops_set = None
        elif isinstance(ops, list) and ops and all(isinstance(o, str) for o in ops):
            ops_set = frozenset(ops)
        else:
            raise ValueError(f"{name}: ops is \"*\" or a list of op names")
        priorities = entry.get("priorities", ["low"])
        if (not isinstance(priorities, list) or not priorities or len(set(priorities)) != len(priorities)
                or not set(priorities) <= set(PRIORITIES)):
            raise ValueError(f"{name}: priorities is a subset of {', '.join(PRIORITIES)}")
        cap = entry.get("max_running")
        if cap is not None and (not _whole(cap) or cap < 1):
            raise ValueError(f"{name}: max_running is a whole number from 1")
        hosts = entry.get("blob_hosts", [])
        if not isinstance(hosts, list) or not all(isinstance(h, str) and HOST_RE.fullmatch(h) for h in hosts):
            raise ValueError(f"{name}: blob_hosts lists storage host names")
        group_cap = entry.get("max_group_in_flight")
        if group_cap is not None and (not _whole(group_cap) or group_cap < 1):
            raise ValueError(f"{name}: max_group_in_flight is a whole number from 1")
        tenants[key_sha256(key)] = Tenant(name=name, ops=ops_set,
                                          priorities=tuple(p for p in PRIORITIES if p in priorities),
                                          max_running=cap, blob_hosts=tuple(sorted(set(hosts))),
                                          max_group_in_flight=group_cap)
    return tenants


# -- the op table's parameter rule -------------------------------------------------------------------------

@dataclass(frozen=True)
class Param:
    """One ``params`` key an op accepts. ``kind``: ``int``, ``float``, ``bool``, ``enum`` (one of ``choices``),
    ``id`` (``[A-Za-z0-9_-]{1,64}``), ``input`` (the name of one of the call's inputs), ``argv`` (a list of at most
    256 strings, which the op's own command builder checks further), and three lists of 1 to ``max_items`` members
    whose numbers lie in ``[minimum, maximum]``: ``numbers`` (seconds, say), ``windows`` (``[from, to]`` pairs with
    ``from < to``) and ``clips`` (``{input, in_s?, out_s?, caption?, cta?}``: one of the call's inputs, the seconds it
    starts and ends at, ``in_s < out_s``, and at most ``CLIP_TEXT_MAX`` characters of text to draw on it).
    ``withheld``: (name, sentence) pairs, the names an ``argv`` may not hold though an image may carry them; the
    sentence is the refusal, before a quote or a machine, and says what to use instead."""
    kind: str
    required: bool = False
    choices: tuple = ()
    minimum: float | None = None
    maximum: float | None = None
    max_items: int | None = None
    withheld: tuple[tuple[str, str], ...] = ()


#: The list kinds and the longest text a clip may carry.
LIST_KINDS = ("numbers", "windows", "clips")
CLIP_KEYS = frozenset({"input", "in_s", "out_s", "caption", "cta"})
CLIP_TEXT_MAX = 500


def _in_bounds(rule: Param, value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            and (rule.minimum is None or value >= rule.minimum) and (rule.maximum is None or value <= rule.maximum))


def _clip_ok(rule: Param, clip: Any, input_names: set[str]) -> bool:
    if not isinstance(clip, dict) or set(clip) - CLIP_KEYS or clip.get("input") not in input_names:
        return False
    if not all(_in_bounds(rule, clip[k]) for k in ("in_s", "out_s") if k in clip):
        return False
    if "out_s" in clip and clip["out_s"] <= clip.get("in_s", 0):
        return False
    return all(isinstance(clip[k], str) and len(clip[k]) <= CLIP_TEXT_MAX for k in ("caption", "cta") if k in clip)


def _list_ok(rule: Param, value: Any, input_names: set[str]) -> bool:
    if not isinstance(value, list) or not 1 <= len(value) <= (rule.max_items or MAX_ARGV):
        return False
    if rule.kind == "numbers":
        return all(_in_bounds(rule, v) for v in value)
    if rule.kind == "windows":
        return all(isinstance(w, list) and len(w) == 2 and all(_in_bounds(rule, v) for v in w) and w[0] < w[1]
                   for w in value)
    return all(_clip_ok(rule, clip, input_names) for clip in value)


def _param_error(name: str, rule: Param, value: Any, input_names: set[str]) -> str | None:
    if rule.kind == "bool":
        ok = isinstance(value, bool)
    elif rule.kind in ("int", "float"):
        ok = (_whole(value) if rule.kind == "int" else isinstance(value, (int, float)) and not isinstance(value, bool)) \
            and math.isfinite(value) \
            and (rule.minimum is None or value >= rule.minimum) and (rule.maximum is None or value <= rule.maximum)
    elif rule.kind == "enum":
        ok = value in rule.choices
    elif rule.kind == "id":
        ok = isinstance(value, str) and bool(ID_RE.fullmatch(value))
    elif rule.kind == "input":
        ok = isinstance(value, str) and value in input_names
    elif rule.kind == "argv":
        ok = isinstance(value, list) and len(value) <= MAX_ARGV and all(isinstance(v, str) for v in value)
        if ok and (why := next((why for word, why in rule.withheld if word in value), None)):
            return why
    elif rule.kind in LIST_KINDS:
        ok = _list_ok(rule, value, input_names)
    else:
        raise ValueError(f"unknown parameter kind {rule.kind}")
    return None if ok else f"params.{name} is not a valid {rule.kind}"


def check_params(spec: Any, params: Mapping[str, Any], input_names: set[str], *, required: bool = True,
                 extra: Iterable[str] = ()) -> None:
    """Every key one of the op's params (``media`` is open to every op), every value its rule's; with ``required``
    every required key present."""
    allowed = set(spec.params) | {"media"} | set(extra)
    if unknown := sorted(set(params) - allowed):
        raise _bad(f"{spec.name} takes no params " + ", ".join(unknown))
    if "media" in params and params["media"] not in MEDIA:
        raise _bad("params.media is one of " + ", ".join(MEDIA))
    for name, rule in spec.params.items():
        if name not in params:
            if required and rule.required:
                raise _bad(f"{spec.name} requires params.{name}")
            continue
        if error := _param_error(name, rule, params[name], input_names):
            raise _bad(error)


def frame_items(spec: Any, params: Mapping[str, Any], chunk: int = FRAME_CHUNK) -> list[dict[str, int]]:
    """The automatic split of a frame-range op (``spec.frames`` names its first and last frame params): one item per
    ``chunk`` frames when the range is longer than ``chunk``, else none (the call runs whole)."""
    if not spec.frames or not set(spec.frames) <= set(params):
        return []
    first, last = spec.frames
    start, end = params[first], params[last]
    if end - start + 1 <= chunk:
        return []
    return [{first: s, last: min(end, s + chunk - 1)} for s in range(start, end + 1, chunk)]


def split_items(spec: Any, params: Mapping[str, Any]) -> list[dict[str, int]]:
    """The automatic split of a page capture (an op whose row names a ``join``): when ``seconds`` at ``fps`` (default
    30, one of ``SPLIT_FPS``) is more than ``SPLIT_ABOVE_FRAMES`` frames, one item a part, ``{"part": k, "parts": n}``
    with n = frames / ``SPLIT_PART_FRAMES`` rounded up (at most ``MAX_ITEMS``); else none (the call runs whole). Each
    part renders the k-th of the n frame ranges HyperFrames' own planner draws from the page, so the page's true length
    decides the ranges and ``seconds`` only how many."""
    seconds, fps = params.get("seconds"), params.get("fps", 30)
    if not getattr(spec, "join", None) or isinstance(seconds, bool) or not isinstance(seconds, (int, float)) \
            or fps not in SPLIT_FPS:
        return []
    frames = math.ceil(seconds * fps)
    if frames <= SPLIT_ABOVE_FRAMES:
        return []
    parts = min(MAX_ITEMS, math.ceil(frames / SPLIT_PART_FRAMES))
    return [{"part": k, "parts": parts} for k in range(parts)]


def call_pieces(spec: Any, params: Mapping[str, Any], items: Sequence[Mapping[str, Any]] = ()) -> list[dict[str, Any]]:
    """The pieces the engine runs a call as, each on a machine of its own under the call's wall: the call's items over
    its params, else the automatic split (``frame_items``, ``split_items``), else the call whole. Its length is the
    ``parts`` a quote names, so a caller reserves the wall once a piece."""
    overlays = list(items or ()) or frame_items(spec, params) or split_items(spec, params)
    return [{**params, **overlay} for overlay in overlays] or [dict(params)]


#: The measured seconds one further frame of a piece adds to a frame op's default wall, by op (render-engine.md,
#: Default walls): None until a measurement on real renders lands. The design estimates (7 s a preview frame, 60 s a
#: final frame) are not enough to cut a range off at: a range stopped at its limit is worse than one that reserves
#: too much, so while a row's entry is None a piece of more than one frame reserves the op's ceiling.
FRAME_WALL_S: dict[str, float | None] = {"blender.preview": None, "blender.render": None}


def frames_wall_s(spec: Any, frames: int) -> float | None:
    """The default wall of one piece of ``frames`` frames of a frame op, before rounding: the row's one-frame
    ``default_wall_s`` for one frame; for more, that plus twice the row's measured ``FRAME_WALL_S`` for each further
    frame, or None (the ceiling) while the row has no measurement."""
    if frames <= 1:
        return float(spec.default_wall_s)
    per_frame = FRAME_WALL_S.get(str(spec.name))
    return None if per_frame is None else float(spec.default_wall_s) + 2 * per_frame * (frames - 1)


def default_wall_s(spec: Any, pieces: Sequence[Mapping[str, Any]]) -> int:
    """The wall a call gets when it names none (render-engine.md, Default walls): the row's ``default_wall_s`` (its
    ceiling when the row names none), rounded up to a whole minute and never above the ceiling ``wall_s_max``. A
    frame op (``spec.frames``) reads its longest piece's frame count through ``frames_wall_s``: one frame gets the
    default, more frames the ceiling until ``FRAME_WALL_S`` holds a measurement. ``spec`` is an op row or anything
    with its ``name``, ``wall_s_max``, ``default_wall_s`` and ``frames``."""
    ceiling = int(spec.wall_s_max)
    if spec.default_wall_s is None:
        return ceiling
    wall: float | None = float(spec.default_wall_s)
    if spec.frames:
        first, last = spec.frames
        frames = max((p[last] - p[first] + 1 for p in pieces
                      if isinstance(p.get(first), int) and isinstance(p.get(last), int)), default=1)
        wall = frames_wall_s(spec, frames)
    return ceiling if wall is None else min(ceiling, 60 * math.ceil(wall / 60))


def joined(spec: Any, items: Sequence[Mapping[str, Any]]) -> bool:
    """Whether these items are a split capture's parts, which the op's ``join`` row joins into the call's one output.
    Only the engine writes ``part`` (no op takes it as a param), so a caller's own items are never joined."""
    return bool(getattr(spec, "join", None)) and bool(items) and all("part" in item for item in items)


# -- render.call.v2 ----------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Input:
    name: str
    url: str
    sha256: str
    bytes: int
    #: A render library address the engine resolves at acceptance. Until then ``url`` is empty, ``bytes`` 0 and
    #: ``sha256`` the caller's pin or empty; an accepted call holds only resolved inputs.
    ref: str | None = None

    def to_json(self) -> dict[str, Any]:
        if self.ref is not None:
            return {"name": self.name, "ref": self.ref, **({"sha256": self.sha256} if self.sha256 else {})}
        return {"name": self.name, "url": self.url, "sha256": self.sha256, "bytes": self.bytes}

    @classmethod
    def from_json(cls, doc: Mapping[str, Any]) -> "Input":
        if "ref" in doc:
            return cls(doc["name"], "", doc.get("sha256") or "", 0, ref=doc["ref"])
        return cls(doc["name"], doc["url"], doc["sha256"], doc["bytes"])


@dataclass(frozen=True)
class OutputSlot:
    id: str
    url: str
    kind: str

    def to_json(self) -> dict[str, Any]:
        return {"id": self.id, "url": self.url, "kind": self.kind}


@dataclass(frozen=True)
class WorldLoad:
    """A world version a call or a session loads as its inputs. ``sent`` is the ``world`` the caller sent
    (``sent_world``): ``{id, version}``, ``version`` null for the head at acceptance, and a session's ``scene``.
    ``version`` is the version read at acceptance, ``paths`` the inputs that are its files, ``scene`` a session's live
    scene (None on a call). The engine signs those inputs itself, by their hashes, when it stages them."""
    sent: Mapping[str, Any]
    version: int
    paths: tuple[str, ...]
    scene: str | None = None

    @property
    def id(self) -> str:
        return self.sent["id"]

    def record(self) -> dict[str, Any]:
        """What a result or a session record says it loaded."""
        return {"id": self.id, "version": self.version, **({"scene": self.scene} if self.scene is not None else {})}

    def request_json(self, inputs: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
        """The request hash's ``world`` and ``inputs``: the world as sent, and the inputs without its files."""
        return {"world": dict(self.sent), "inputs": [i for i in inputs if i["name"] not in self.paths]}

    def to_json(self) -> dict[str, Any]:
        return {"sent": dict(self.sent), "version": self.version, "paths": list(self.paths), "scene": self.scene}

    @classmethod
    def from_json(cls, doc: Mapping[str, Any]) -> "WorldLoad":
        return cls(dict(doc["sent"]), int(doc["version"]), tuple(doc["paths"]), doc.get("scene"))


def sent_world(raw: Any, *, session: bool) -> dict[str, Any]:
    """The ``world`` of a call or a session open as sent: ``{id, version}`` with ``version`` null when it asks for the
    head, and for a session ``scene``, null when the version's one ``.blend`` is the scene."""
    keys = {"id", "version", "scene"} if session else {"id", "version"}
    version, scene = (raw.get("version"), raw.get("scene")) if isinstance(raw, dict) else (None, None)
    if (not isinstance(raw, dict) or set(raw) - keys or not isinstance(raw.get("id"), str)
            or not (version is None or (_whole(version) and version >= 0))
            or not (scene is None or (valid_path(scene) and scene.endswith(".blend")))):
        raise _bad("world is {id, version?" + (", scene?: the .blend path of the live scene" if session else "") + "}")
    return {"id": raw["id"], "version": version, **({"scene": scene} if session else {})}


def _with_world(body: Mapping[str, Any], world: WorldLoad | None, world_inputs: Sequence[Input],
                own: tuple[Input, ...]) -> tuple[Input, ...]:
    """A body's inputs with the files of the world it loads first, none named twice and at most
    ``WORLD_MAX_FILES`` in all; the body's own inputs alone when it loads none."""
    if world is None:
        if "world" in body:
            raise _bad("world is loaded by the engine, which reads the version (service.Engine)")
        return own
    if clash := sorted({i.name for i in own} & set(world.paths)):
        raise _bad(f"an input has the path of a file of world {world.id} version {world.version}: "
                   + ", ".join(clash)[:300])
    if len(world_inputs) + len(own) > WORLD_MAX_FILES:
        raise _bad(f"world {world.id} version {world.version} holds {len(world_inputs)} files and the body names "
                   f"{len(own)} inputs: at most {WORLD_MAX_FILES} in all")
    return (*world_inputs, *own)


@dataclass(frozen=True)
class RenderCall:
    """A validated call. ``items`` holds each item's params overlay (empty for a whole call); ``slots`` the caller's
    write slots (None for staging outputs), ``len(items or [None]) * spec.slot_count`` of them in order, or
    ``spec.slot_count`` for a split capture (``joined``), whose parts write to staging and whose join writes the call's
    one output to them."""
    op: str
    op_version: int
    idempotency_key: str
    inputs: tuple[Input, ...]
    params: Mapping[str, Any]
    members: Mapping[str, Any]
    wall_s: int
    priority: str
    slots: tuple[OutputSlot, ...] | None = None
    hold_s: int = 0
    image_id: str | None = None
    tag: str | None = None
    items: tuple[Mapping[str, Any], ...] = ()
    session_id: str | None = None
    #: The caller's isolation line for warm states (``tag``'s form): a warm state is reused only by a call of the same
    #: tenant and the same scope, the call's ``tag`` when it names no scope.
    scope: str | None = None
    #: ``limits.keep_warm_s`` (``KEEP_WARM_S`` unless the caller set it): how long the warm state the call runs on is
    #: kept after it; 0 for no state. Written into the body only when it differs from the default, so the request hash
    #: of a call that does not set it is what it was before the setting existed.
    keep_warm_s: int = KEEP_WARM_S
    #: ``limits.deadline_s``: the most seconds the call waits in the engine's line, or None for the line's own hour
    #: (``LINE_MAX_S``). Written into the body only when set, so no other request hashes anew.
    deadline_s: int | None = None
    #: ``limits.provisioning`` (``"spot"`` | ``"auto"``, default None): optional provisioning policy for dispatch margin
    #: guardrails. Omitted from ``to_json`` / ``request_json`` when None so existing call hashes never change.
    provisioning: str | None = None
    #: ``limits.max_gpu`` (``"l4"`` | ``"g4"``, default None): optional GPU tier ceiling for dispatch margin guardrails.
    #: Omitted from ``to_json`` / ``request_json`` when None so existing call hashes never change.
    max_gpu: str | None = None
    #: The world version the call loads as inputs (``WorldLoad``), whose files are among ``inputs`` under their paths;
    #: None for a call that names none, whose body then carries no ``world`` at all.
    world: WorldLoad | None = None
    #: A session call's ``actor``: the caller's label (``tag``'s form), stored on the version its save makes, never
    #: sent to a worker and never an identity; written into the body only when sent, so no other request hashes anew.
    actor: str | None = None
    #: The wall the request hash names when it is not ``wall_s``: the op's ceiling for a call that named no wall and
    #: runs at its default (``request_json``). Not part of the accepted call (``to_json``).
    request_wall_s: int | None = field(default=None, compare=False)

    def request_json(self) -> dict[str, Any]:
        """The body ``request_sha256`` hashes: ``to_json`` with the wall the caller named, or the op's ceiling when it
        named none. Before default walls the engine filled in the ceiling, so a repeat that names no wall matches a call
        accepted then; naming the ceiling and naming none are the same request. A call that loads a world names it as
        sent and leaves out its files, so a repeat matches after the world's head moved."""
        body = self.to_json()
        if self.request_wall_s is not None:
            body["limits"] = {**body["limits"], "wall_s": self.request_wall_s}
        if self.world is not None:
            body.update(self.world.request_json(body["inputs"]))
        return body

    def to_json(self) -> dict[str, Any]:
        limits: dict[str, Any] = {"wall_s": self.wall_s, "hold_s": self.hold_s}
        if self.keep_warm_s != KEEP_WARM_S:
            limits["keep_warm_s"] = self.keep_warm_s
        if self.deadline_s is not None:
            limits["deadline_s"] = self.deadline_s
        if self.provisioning is not None:
            limits["provisioning"] = self.provisioning
        if self.max_gpu is not None:
            limits["max_gpu"] = self.max_gpu
        body: dict[str, Any] = {
            "schema": CALL_SCHEMA, "op": self.op, "op_version": self.op_version, "idempotency_key": self.idempotency_key,
            "inputs": [i.to_json() for i in self.inputs], "params": dict(self.params), "members": dict(self.members),
            "limits": limits, "priority": self.priority, "image_id": self.image_id, "tag": self.tag}
        if self.slots is not None:
            body["outputs"] = {"slots": [s.to_json() for s in self.slots]}
        if self.items:
            body["items"] = [dict(i) for i in self.items]
        if self.session_id is not None:
            body["session_id"] = self.session_id
        if self.scope is not None:
            body["scope"] = self.scope
        if self.world is not None:
            body["world"] = self.world.to_json()
        if self.actor is not None:
            body["actor"] = self.actor
        return body

    @classmethod
    def from_json(cls, doc: Mapping[str, Any]) -> "RenderCall":
        """The inverse of ``to_json`` (a ledger row's ``request``): an accepted call read back, never validated
        again."""
        limits = doc["limits"]
        slots = doc.get("outputs")
        return cls(op=doc["op"], op_version=doc["op_version"], idempotency_key=doc["idempotency_key"],
                   inputs=tuple(Input.from_json(i) for i in doc["inputs"]), params=dict(doc.get("params") or {}),
                   members=dict(doc.get("members") or {}), wall_s=int(limits["wall_s"]), priority=doc["priority"],
                   slots=None if slots is None else tuple(OutputSlot(**s) for s in slots["slots"]),
                   hold_s=int(limits.get("hold_s") or 0), image_id=doc.get("image_id"), tag=doc.get("tag"),
                   items=tuple(doc.get("items") or ()), session_id=doc.get("session_id"), scope=doc.get("scope"),
                   keep_warm_s=int(limits.get("keep_warm_s", KEEP_WARM_S)),
                   deadline_s=None if limits.get("deadline_s") is None else int(limits["deadline_s"]),
                   provisioning=limits.get("provisioning"),
                   max_gpu=limits.get("max_gpu"),
                   world=WorldLoad.from_json(doc["world"]) if "world" in doc else None, actor=doc.get("actor"))

    def item_params(self, index: int) -> dict[str, Any]:
        return {**self.params, **(self.items[index] if self.items else {})}

    @property
    def item_count(self) -> int:
        return len(self.items) or 1


def _inputs(raw: Any, *, required: bool, refs: bool = False, issued: Issued = None) -> tuple[Input, ...]:
    """The inputs of a body; with ``refs`` (a call's, not a session's) an item may also be a library file,
    ``{name, ref}`` or ``{name, ref, sha256}``, whose address grammar the library checks when it resolves it. A link
    is an https link, or one the engine's own staging ``issued``."""
    if not isinstance(raw, list) or (required and not raw) or len(raw) > MAX_INPUTS:
        raise _bad(f"inputs lists {'1' if required else '0'}-{MAX_INPUTS} entries")
    inputs: list[Input] = []
    shapes = "{name, url, sha256, bytes}" + (" or {name, ref[, sha256]}" if refs else "")
    for item in raw:
        if refs and isinstance(item, dict) and set(item) in ({"name", "ref"}, {"name", "ref", "sha256"}):
            if not valid_path(item["name"]):
                raise _bad(f"an input name is a relative path: {str(item['name'])[:200]}")
            ref, pin = item["ref"], item.get("sha256")
            if not isinstance(ref, str) or not ref.startswith(LIBRARY_SCHEME) or len(ref) > LIBRARY_REF_MAX:
                raise RenderRefusal("LIBRARY_ADDRESS_INVALID", f"{item['name']}: ref is a lib:// address: {str(ref)[:200]}")
            if pin is not None and not (isinstance(pin, str) and SHA256_RE.fullmatch(pin)):
                raise _bad(f"{item['name']}: sha256 is 64 lower-case hex")
            inputs.append(Input(item["name"], "", pin or "", 0, ref=ref))
            continue
        if not isinstance(item, dict) or set(item) != {"name", "url", "sha256", "bytes"}:
            raise _bad(f"an input is {shapes}: {str(item)[:200]}")
        if not valid_path(item["name"]):
            raise _bad(f"an input name is a relative path: {str(item['name'])[:200]}")
        if https_host(item["url"]) is None and not (issued is not None and issued(item["url"])):
            raise _bad(f"{item['name']}: url is an https link")
        if not isinstance(item["sha256"], str) or not SHA256_RE.fullmatch(item["sha256"]):
            raise _bad(f"{item['name']}: sha256 is 64 lower-case hex")
        if not _whole(item["bytes"]) or not 0 <= item["bytes"] <= INPUT_MAX_BYTES:
            raise _bad(f"{item['name']}: bytes is a whole number up to {INPUT_MAX_BYTES}")
        inputs.append(Input(item["name"], item["url"], item["sha256"], item["bytes"]))
    if len({i.name for i in inputs}) != len(inputs):
        raise _bad("an input name is listed twice")
    return tuple(inputs)


def _slots(raw: Any, count: int, allowed_hosts: set[str], issued: Issued = None) -> tuple[OutputSlot, ...] | None:
    if raw is None:
        return None
    if not isinstance(raw, dict) or set(raw) != {"slots"} or not isinstance(raw["slots"], list):
        raise _bad("outputs is {slots: [{id, url, kind}]}")
    slots = []
    for item in raw["slots"]:
        if (not isinstance(item, dict) or set(item) != {"id", "url", "kind"}
                or not isinstance(item["id"], str) or not SLOT_ID_RE.fullmatch(item["id"])
                or item["kind"] not in SLOT_KINDS):
            raise _bad(f"an output slot is {{id, url, kind: {' | '.join(SLOT_KINDS)}}}: {str(item)[:200]}")
        host = https_host(item["url"])
        if host is None and issued is not None and issued(item["url"]):
            slots.append(OutputSlot(item["id"], item["url"], item["kind"]))
            continue
        if host is None:
            raise _bad(f"slot {item['id']}: url is an https link")
        if host not in allowed_hosts:
            raise RenderRefusal("OUTPUT_HOST_NOT_ALLOWED", f"slot {item['id']} is on {host}, which this key's workers "
                                "may not reach", 403)
        slots.append(OutputSlot(item["id"], item["url"], item["kind"]))
    if len({s.id for s in slots}) != len(slots):
        raise _bad("a slot id is listed twice")
    if len(slots) != count:
        raise RenderRefusal("OUTPUT_SLOTS_SHORT", f"this call writes {count} slots (its items times the op's "
                            f"max_output_files plus the log); it brought {len(slots)}", 400)
    return tuple(slots)


def _limits(raw: Any, spec: Any, pieces: Sequence[Mapping[str, Any]] | None, *, hold: bool) -> tuple[int, int]:
    """``(wall_s, hold_s)``. A one-shot call that names no wall gets ``default_wall_s`` for its ``pieces``; a session
    call (``pieces`` None) gets the ceiling: its params need not tell how long it runs (an ``exec``, a ``save``, a
    render patch over the file's own range), and a session bills the seconds it is held, never its calls' walls."""
    raw = {} if raw is None else raw
    allowed = {"wall_s", "hold_s", "keep_warm_s", "deadline_s", "provisioning", "max_gpu"} if hold else {"wall_s"}
    if not isinstance(raw, dict) or set(raw) - allowed:
        raise _bad("limits holds wall_s" + (", hold_s, keep_warm_s, deadline_s, provisioning and max_gpu" if hold else ""))
    wall_s = raw["wall_s"] if "wall_s" in raw else spec.wall_s_max if pieces is None else default_wall_s(spec, pieces)
    if not _whole(wall_s) or wall_s < 1:
        raise _bad("limits.wall_s is a positive whole number of seconds")
    if wall_s > spec.wall_s_max:
        raise _bad(f"limits.wall_s may lower {spec.name}'s ceiling of {spec.wall_s_max} s, never raise it")
    hold_s = raw.get("hold_s", 0)
    if not _whole(hold_s) or not 0 <= hold_s <= HOLD_MAX_S:
        raise _bad(f"limits.hold_s is 0 to {HOLD_MAX_S} seconds")
    if hold_s and (spec.output_rule != "declared" or spec.tier != "aca"):
        raise _bad("limits.hold_s keeps a one-use CPU worker; this op's worker is not one")
    return wall_s, hold_s


def _deadline(raw: Any) -> int | None:
    """``limits.deadline_s``: 1 to ``LINE_MAX_S`` whole seconds, or None when it is not set."""
    raw = {} if raw is None else raw
    if raw.get("deadline_s") is None:
        return None
    deadline = raw["deadline_s"]
    if not _whole(deadline) or not 1 <= deadline <= LINE_MAX_S:
        raise _bad(f"limits.deadline_s is 1 to {LINE_MAX_S} seconds of waiting in the engine's line")
    return int(deadline)


def _provisioning(raw: Any) -> str | None:
    """``limits.provisioning``: ``spot`` or ``auto``, or None when omitted."""
    raw = {} if raw is None else raw
    value = raw.get("provisioning")
    if value is None:
        return None
    if not isinstance(value, str) or value not in PROVISIONING_MODES:
        raise _bad(f"limits.provisioning is one of {', '.join(PROVISIONING_MODES)}")
    return value


def _max_gpu(raw: Any) -> str | None:
    """``limits.max_gpu``: ``l4`` or ``g4``, or None when omitted."""
    raw = {} if raw is None else raw
    value = raw.get("max_gpu")
    if value is None:
        return None
    if not isinstance(value, str) or value not in MAX_GPUS:
        raise _bad(f"limits.max_gpu is one of {', '.join(MAX_GPUS)}")
    return value


def _keep_warm(raw: Any, spec: Any, hold_s: int) -> int:
    """``limits.keep_warm_s``: 0 to ``KEEP_WARM_MAX_S`` whole seconds, on a row that keeps a warm state, never beside a
    hold (a held worker is a one-use worker kept for its caller, never a state); ``KEEP_WARM_S`` when it is not set."""
    raw = {} if raw is None else raw
    if "keep_warm_s" not in raw:
        return KEEP_WARM_S
    keep = raw["keep_warm_s"]
    if not _whole(keep) or not 0 <= keep <= KEEP_WARM_MAX_S:
        raise _bad(f"limits.keep_warm_s is 0 (keep no warm state) to {KEEP_WARM_MAX_S} seconds")
    if getattr(spec, "warm", None) is None:
        raise _bad(f"limits.keep_warm_s keeps a warm state; {spec.name} keeps none")
    if keep and hold_s:
        raise _bad("limits.hold_s keeps a one-use worker, which holds no warm state: drop keep_warm_s or set it to 0")
    return int(keep)


def _priority(raw: Any, tenant: Tenant) -> str:
    if raw is None:
        if tenant.lowest is None:
            raise _bad(f"priority is required: this key may use only {TRAINING}, which is never a default")
        return tenant.lowest
    if raw not in PRIORITIES:
        raise _bad("priority is one of " + ", ".join(PRIORITIES))
    if raw not in tenant.priorities:
        raise RenderRefusal("OP_NOT_ALLOWED", f"this key may use priority {', '.join(tenant.priorities)}, not {raw}", 403)
    return raw


def _image(raw: Any, spec: Any, images: Mapping[str, Sequence[str]]) -> str | None:
    """None asks for the op's current image; a pinned id must be one the gateway holds for the op's image."""
    if raw is None:
        return None
    if not isinstance(raw, str) or not IMAGE_ID_RE.fullmatch(raw):
        raise _bad("image_id is a baked image id")
    if raw not in (images.get(spec.image) or ()):
        raise RenderRefusal("IMAGE_NOT_AVAILABLE", f"{raw} is not a baked {spec.image} image this gateway holds", 409)
    return raw


def _tag(raw: Any, field_name: str = "tag") -> str | None:
    if raw is None:
        return None
    if not isinstance(raw, str) or not TAG_RE.fullmatch(raw):
        raise _bad(f"{field_name} is 1-63 of [A-Za-z0-9_.-]")
    return raw


def _items(raw: Any, spec: Any, params: Mapping[str, Any], input_names: set[str]) -> tuple[Mapping[str, Any], ...]:
    """Each item is a params overlay checked against the op; with none, an op's long frame range splits itself, and
    a long page capture into parts (``split_items``)."""
    if raw is None:
        auto = frame_items(spec, params) or split_items(spec, params)
        if len(auto) > MAX_ITEMS:
            raise _bad(f"{spec.name}'s frame range splits into {len(auto)} chunks of {FRAME_CHUNK} frames, and a call "
                       f"holds at most {MAX_ITEMS} items: name a shorter range, or send the items yourself")
        return tuple(auto)
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_ITEMS:
        raise _bad(f"items lists 1-{MAX_ITEMS} params overlays")
    items = []
    for overlay in raw:
        if not isinstance(overlay, dict) or not overlay:
            raise _bad("an item is a non-empty object of params")
        merged = {**params, **overlay}
        check_params(spec, merged, input_names)
        items.append(dict(overlay))
    return tuple(items)


def _common(body: Any, keys: frozenset[str], schema: str) -> None:
    if not isinstance(body, dict):
        raise _bad("the body is a JSON object")
    if unknown := sorted(set(body) - keys):
        raise _bad("unknown fields: " + ", ".join(unknown))
    if body.get("schema") != schema:
        raise _bad(f"schema must be {schema}")
    key = body.get("idempotency_key")
    if not isinstance(key, str) or not IDEMPOTENCY_RE.fullmatch(key):
        raise _bad("idempotency_key is required: 8-128 of [A-Za-z0-9_.:-]")


def _spec(op: Any, version: Any, op_table: Mapping[str, Any], tenant: Tenant) -> Any:
    spec = op_table.get(op) if isinstance(op, str) else None
    if spec is None:
        raise RenderRefusal("OP_NOT_ALLOWED", f"{op!r} is not a render op", 404)
    if version != spec.version or isinstance(version, bool):
        raise RenderRefusal("OP_NOT_ALLOWED", f"{op} is at version {spec.version}", 409)
    if not tenant.allows(op):
        raise RenderRefusal("OP_NOT_ALLOWED", f"this key may not call {op}", 403)
    return spec


def _members(raw: Any, spec: Any) -> dict[str, Any]:
    members = {} if raw is None else raw
    if not isinstance(members, dict):
        raise _bad("members is an object")
    if missing := sorted(set(spec.members) - set(members)):
        raise _bad(f"{spec.name} requires members " + ", ".join(missing))
    if len(json.dumps(members, separators=(",", ":"))) > MEMBERS_MAX_BYTES:
        raise _bad("members exceed 1 MiB")
    return dict(members)


def _normalize_op_params(spec: Any, params: Mapping[str, Any]) -> dict[str, Any]:
    out = dict(params)
    if spec.name == "physics.control" and out.get("frames") is False:
        out.pop("frames", None)
    return out


def validate_call(body: Any, op_table: Mapping[str, Any], tenant: Tenant, *, staging_host: str,
                  images: Mapping[str, Sequence[str]], world: WorldLoad | None = None,
                  world_inputs: Sequence[Input] = (), issued: Issued = None) -> RenderCall | RenderRefusal:
    """Parse a ``render.call.v2`` body for this tenant, or name why not. Nothing here mints or buys anything.
    ``images`` is ``{image name: [ids this gateway holds]}``; ``staging_host`` the engine's own storage host;
    ``issued`` says whether a link is one the engine's own staging issued (a local engine's; the hosted engine passes
    none, its staging links being https links on ``staging_host``). A body that names ``world`` comes with the version the engine read (``world``) and its files as inputs
    (``world_inputs``), which join the body's own before the op's params are checked against the input names."""
    try:
        return _validate(body, op_table, tenant, staging_host, images, world, world_inputs, issued)
    except RenderRefusal as refusal:
        op = body.get("op") if isinstance(body, dict) else None
        if isinstance(op, str) and op in op_table and "ask" not in refusal.details:
            # The question to ask the index about this refusal: its answer holds the operation's limits and choices.
            question = f"{op}: {refusal.message.split(';')[0][:120]}".replace('"', "'")
            refusal.details["ask"] = f'docs_list {{q: "{question}"}}'
        return refusal


def _validate(body: Any, op_table: Mapping[str, Any], tenant: Tenant, staging_host: str,
              images: Mapping[str, Sequence[str]], world: WorldLoad | None,
              world_inputs: Sequence[Input], issued: Issued) -> RenderCall:
    _common(body, _CALL_KEYS, CALL_SCHEMA)
    spec = _spec(body.get("op"), body.get("op_version"), op_table, tenant)
    own = _inputs(body.get("inputs", [] if "world" in body else None), required=False, refs=True, issued=issued)
    inputs = _with_world(body, world, world_inputs, own)
    names = {i.name for i in inputs}
    if spec.installs is not None and spec.installs not in names:
        raise _bad(f"{spec.name} installs {spec.installs} before it runs: name it as an input")
    stray = sorted((installed(op_table) - {spec.installs}) & names)
    if stray:
        raise _bad(f"{spec.name} installs {spec.installs or 'nothing'}; {stray[0]} is not one of its inputs")
    params = body.get("params", {})
    if not isinstance(params, dict):
        raise _bad("params is an object")
    raw_items = body.get("items")
    check_params(spec, params, names, required=raw_items is None)
    items = _items(raw_items, spec, params, names)
    if items and spec.output_rule == "tree":
        raise _bad(f"{spec.name} changes one working tree; it takes no items")
    members = _members(body.get("members"), spec)
    wall_s, hold_s = _limits(body.get("limits"), spec, call_pieces(spec, params, items), hold=True)
    keep_warm_s = _keep_warm(body.get("limits"), spec, hold_s)
    if hold_s and items:
        raise _bad("limits.hold_s keeps one worker; a call with items has several")
    count = spec.slot_count if joined(spec, items) else (len(items) or 1) * spec.slot_count
    slots = _slots(body.get("outputs"), count, {staging_host, *tenant.blob_hosts}, issued)
    return RenderCall(op=spec.name, op_version=spec.version, idempotency_key=body["idempotency_key"], inputs=inputs,
                      params=_normalize_op_params(spec, params), members=members, wall_s=wall_s, priority=_priority(body.get("priority"), tenant),
                      slots=slots, hold_s=hold_s, image_id=_image(body.get("image_id"), spec, images),
                      tag=_tag(body.get("tag")), items=items, scope=_tag(body.get("scope"), "scope"),
                      keep_warm_s=keep_warm_s, deadline_s=_deadline(body.get("limits")),
                      provisioning=_provisioning(body.get("limits")), max_gpu=_max_gpu(body.get("limits")), world=world,
                      request_wall_s=None if "wall_s" in (body.get("limits") or {}) else int(spec.wall_s_max))


def inputs_sha256(call: RenderCall) -> str:
    """The hash of what the op reads: the inputs as sorted ``[name, sha256]`` pairs, and the members."""
    return canonical_sha256({"inputs": sorted([i.name, i.sha256] for i in call.inputs), "members": dict(call.members)})


def derive_key(op: str, op_version: int, inputs_sha256: str, params: Mapping[str, Any],
               members: Mapping[str, Any], attempt: int = 1) -> str:
    """``op:<24 hex>``; an identical repeat is free and any change is a new call; attempt n > 1 adds ``:an``."""
    digest = canonical_sha256({"op_version": op_version, "inputs_sha256": inputs_sha256,
                               "params": dict(params), "members": dict(members)})[:24]
    return f"{op}:{digest}" + (f":a{attempt}" if attempt > 1 else "")


def _without_urls(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _without_urls(v) for k, v in value.items() if k != "url"}
    if isinstance(value, list):
        return [_without_urls(v) for v in value]
    return value


def request_sha256(body: Mapping[str, Any]) -> str:
    """What a repeat under the same key must equal (``IDEMPOTENCY_CONFLICT`` otherwise): the whole validated body but
    its links, which a caller re-signs on every send. Priority, image, tag, limits and items are inside it."""
    return canonical_sha256(_without_urls(dict(body)))


# -- sessions ----------------------------------------------------------------------------------------------

#: A session family: the op each compute runs and the idle timeout. A session is a lease on one worker that keeps
#: what is expensive to load. The caller's files stay the source of truth. Two kinds:
#:
#: - ``scene`` (Blender): the session opens on the family's input (a ``.blend``), and each call renders the loaded
#:   scene with a patch of the ``patch`` keys, naming no inputs. ``blender`` holds ``blender.preview``'s scene (16
#:   samples at most); ``blender.render`` holds the final renderer's, whose patch adds ``denoise`` and ``format``, and
#:   names the kept, unoffered ``blender.render.gpu`` as its GPU row;
#: - ``model`` (the ML ops, ``audio.transcribe`` and ``audio.speaker_match``): the session opens on no inputs and loads its op's models once
#:   (BiRefNet, Grounding DINO, SAM 2.1, or whisper.cpp's small model held by one ``whisper-server``); each call names
#:   its own inputs and the op's own params, as a one-shot call would, and runs on the models already in memory. The
#:   family is the op's own name.
_SCENE_PATCH = ("frame_start", "frame_end", "camera", "resolution_x", "resolution_y", "resolution_percentage", "samples",
                "engine", "transforms", "materials", "visibility")
SESSION_FAMILIES: dict[str, dict[str, Any]] = {
    "blender": {"kind": "scene", "ops": {"cpu": "blender.preview"}, "idle_s": {"cpu": 300}, "input": "blend",
                "patch": _SCENE_PATCH},
    "blender.render": {"kind": "scene", "ops": {"cpu": "blender.render", "gpu": "blender.render.gpu"},
                       "idle_s": {"cpu": 300, "gpu": 180}, "input": "blend",
                       "patch": (*_SCENE_PATCH, "denoise", "noise_limit", "format")},
    "work": {"kind": "world", "ops": {"cpu": "sandbox.run"}, "idle_s": {"cpu": 300}, "max_s": 1800},
    **{op: {"kind": "model", "ops": {"cpu": op}, "idle_s": {"cpu": 300}}
       for op in ("image.remove_background", "image.detect", "image.segment", "video.segment", "audio.transcribe",
                  "audio.speaker_match", "physics.control")},
}
SESSION_MAX_S = 3600
#: A Blender session call's two scene actions, each alone in ``params``: ``exec`` runs its Python text against the live
#: scene, whose changes stay for the calls after it (its output is ``out/stdout.txt``); ``save: true`` writes the live
#: scene as ``out/scene.blend``. Every other call is a patch, undone after it.
SCENE_ACTIONS = frozenset({"exec", "save"})
#: A caller sets ``limits.idle_s`` from 60 to 600 s (design v4 addendum 3.4); the default is the family's (300 s on CPU,
#: 180 s on GPU, where the node is the dear part).
SESSION_MIN_IDLE_S = 60
SESSION_MAX_IDLE_S = 600
#: A session may declare the memory it needs (``limits.memory_gib``), a whole number of GiB from this; the dispatcher
#: refuses one above its host's budget. A session that declares one may share a host (design note 24).
SESSION_MIN_MEMORY_GIB = 4
SESSION_MAX_MEMORY_GIB = 64
#: The slot a ``blender`` session that declares no memory reserves (design note 24, slice 6c): measured 11-19, a
#: 600,000-vertex scene peaks under 1 GiB and four 6 GiB slots ran on one 3XL host with no memory kill, so up to four
#: such sessions of one scope share a host. Another family that declares none still takes its host's whole budget.
BLENDER_SESSION_DEFAULT_MEMORY_GIB = 6


def _finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _vector(value: Any, n: int) -> bool:
    return isinstance(value, list) and len(value) == n and all(_finite(v) for v in value)


def check_patch(spec: Any, family: Mapping[str, Any], params: Mapping[str, Any]) -> None:
    """A Blender session call's params: the op's own rules for the keys it has (frames, samples, engine), and the
    patch rules for the rest: ``camera`` (an object name), ``resolution_x``/``resolution_y`` (16-16384),
    ``resolution_percentage`` (1-100), ``transforms`` ``{object: {location?, rotation_euler?, scale?: [3 numbers]}}``,
    ``materials`` ``{material: {"<node>/<input>": number | [4 numbers]}}``, ``visibility`` ``{object: bool}``,
    ``denoise`` (true or false) and ``format`` (``PNG`` or ``OPEN_EXR``)."""
    if len(json.dumps(params, separators=(",", ":"))) > PATCH_MAX_BYTES:
        raise _bad("a session patch is at most 64 KiB")
    if SCENE_ACTIONS & set(params):
        if not (set(params) == {"exec"} and isinstance(params["exec"], str) and params["exec"].strip()
                or params == {"save": True}):
            raise _bad("a session call's exec (Python text) or save (true) comes alone, with no patch or items")
        return
    allowed = set(family["patch"]) | {"media"}
    if unknown := sorted(set(params) - allowed):
        raise _bad(f"a {spec.name} session call patches only " + ", ".join(sorted(family["patch"])) + "; not "
                   + ", ".join(unknown))
    own = {k: v for k, v in params.items() if k in spec.params}
    check_params(spec, own, set(), required=False)
    for key in ("resolution_x", "resolution_y"):
        if key in params and not (_whole(params[key]) and 16 <= params[key] <= 16384):
            raise _bad(f"params.{key} is 16 to 16384 pixels")
    if "resolution_percentage" in params and not (_whole(params["resolution_percentage"])
                                                  and 1 <= params["resolution_percentage"] <= 100):
        raise _bad("params.resolution_percentage is 1 to 100")
    if "camera" in params and not (isinstance(params["camera"], str) and NAME_RE.fullmatch(params["camera"])):
        raise _bad("params.camera is an object name")
    if "denoise" in params and not isinstance(params["denoise"], bool):
        raise _bad("params.denoise is true or false")
    if "noise_limit" in params and not (_finite(params["noise_limit"]) and 0.001 <= params["noise_limit"] <= 0.5):
        raise _bad("params.noise_limit is a number from 0.001 to 0.5")
    if "format" in params and params["format"] not in ("PNG", "OPEN_EXR"):
        raise _bad("params.format is PNG or OPEN_EXR")
    for name, change in (params.get("transforms") or {}).items():
        if (not NAME_RE.fullmatch(str(name)) or not isinstance(change, dict) or not change
                or set(change) - {"location", "rotation_euler", "scale"}
                or not all(_vector(v, 3) for v in change.values())):
            raise _bad(f"params.transforms.{str(name)[:63]} is {{location?, rotation_euler?, scale?: [3 numbers]}}")
    for name, values in (params.get("materials") or {}).items():
        if not NAME_RE.fullmatch(str(name)) or not isinstance(values, dict) or not values or not all(
                isinstance(k, str) and k.count("/") == 1 and all(NAME_RE.fullmatch(p) for p in k.split("/"))
                and (_finite(v) or _vector(v, 4)) for k, v in values.items()):
            raise _bad(f"params.materials.{str(name)[:63]} is {{\"<node>/<input>\": number or [4 numbers]}}")
    for name, shown in (params.get("visibility") or {}).items():
        if not NAME_RE.fullmatch(str(name)) or not isinstance(shown, bool):
            raise _bad("params.visibility is {object name: true | false}")
    for key in ("transforms", "materials", "visibility"):
        if key in params and not isinstance(params[key], dict):
            raise _bad(f"params.{key} is an object")
    if {"frame_start", "frame_end"} <= set(params):
        frames = params["frame_end"] - params["frame_start"] + 1
        if not 1 <= frames <= spec.max_output_files:
            raise _bad(f"a session call renders 1 to {spec.max_output_files} frames, not {frames}")


@dataclass(frozen=True)
class SessionOpen:
    op_family: str
    compute: str
    op: str
    idempotency_key: str
    inputs: tuple[Input, ...]
    idle_s: int
    max_s: int
    priority: str
    image_id: str | None
    tag: str | None
    #: The caller's partition the world is read in (``world.scope_of``); written into the body only when sent.
    scope: str | None = None
    #: The world version the session loads (``WorldLoad``): its files lead ``inputs``, the live scene first. None for
    #: a session that names none, whose body then carries no ``world``.
    world: WorldLoad | None = None
    #: The memory the caller declared (``limits.memory_gib``); written into the body only when sent.
    memory_gib: int | None = None
    #: The opener's ``actor`` label (``RenderCall.actor``); written into the body only when sent.
    actor: str | None = None

    def to_json(self) -> dict[str, Any]:
        limits: dict[str, int] = {"idle_s": self.idle_s, "max_s": self.max_s}
        if self.memory_gib is not None:
            limits["memory_gib"] = self.memory_gib
        body = {"schema": SESSION_OPEN_SCHEMA, "op_family": self.op_family, "compute": self.compute,
                "idempotency_key": self.idempotency_key, "inputs": [i.to_json() for i in self.inputs],
                "limits": limits, "priority": self.priority, "image_id": self.image_id, "tag": self.tag}
        if self.scope is not None:
            body["scope"] = self.scope
        if self.world is not None:
            body["world"] = self.world.to_json()
        if self.actor is not None:
            body["actor"] = self.actor
        return body

    def request_json(self) -> dict[str, Any]:
        """The body ``request_sha256`` hashes: ``to_json`` with the world as sent and without its files."""
        body = self.to_json()
        if self.world is not None:
            body.update(self.world.request_json(body["inputs"]))
        return body

    @classmethod
    def from_json(cls, doc: Mapping[str, Any], op: str) -> "SessionOpen":
        """The inverse of ``to_json``, which leaves out the op the family resolved to (the session record holds it)."""
        return cls(op_family=doc["op_family"], compute=doc["compute"], op=op, idempotency_key=doc["idempotency_key"],
                   inputs=tuple(Input(**i) for i in doc["inputs"]), idle_s=int(doc["limits"]["idle_s"]),
                   max_s=int(doc["limits"]["max_s"]), priority=doc["priority"], image_id=doc.get("image_id"),
                   tag=doc.get("tag"), scope=doc.get("scope"),
                   world=WorldLoad.from_json(doc["world"]) if "world" in doc else None,
                   memory_gib=doc["limits"].get("memory_gib"), actor=doc.get("actor"))


def validate_session_open(body: Any, op_table: Mapping[str, Any], tenant: Tenant, *,
                          images: Mapping[str, Sequence[str]], world: WorldLoad | None = None,
                          world_inputs: Sequence[Input] = (), issued: Issued = None) -> SessionOpen | RenderRefusal:
    """``render.session_open.v1``: ``{op_family, compute, idempotency_key, inputs, limits?: {idle_s, max_s, memory_gib},
    priority?, image_id?, tag?, scope?, world?}``. A ``scene`` family's input (``blend`` for Blender) must be among the
    inputs; a ``model`` family opens on none (``inputs`` absent or empty), since each of its calls names its own, and
    loads no world. A scene session that names ``world`` comes with the version the engine read and its files
    (``world_inputs``); ``inputs`` may then be empty or absent, and the live scene (``scene_first``) leads them."""
    try:
        _common(body, _SESSION_OPEN_KEYS, SESSION_OPEN_SCHEMA)
        family = SESSION_FAMILIES.get(body.get("op_family")) if isinstance(body.get("op_family"), str) else None
        if family is None:
            raise _bad("op_family is one of " + ", ".join(SESSION_FAMILIES))
        compute = body.get("compute")
        if compute not in family["ops"]:
            raise _bad(f"compute is one of {', '.join(family['ops'])}")
        spec = op_table.get(family["ops"][compute])
        if spec is None:
            raise RenderRefusal("OP_NOT_ALLOWED", f"{family['ops'][compute]} is not a render op here", 404)
        if not tenant.allows(spec.name):
            raise RenderRefusal("OP_NOT_ALLOWED", f"this key may not call {spec.name}", 403)
        if family["kind"] == "model":
            inputs = _inputs(body.get("inputs", []), required=False, issued=issued)
            if inputs or "world" in body:
                raise _bad(f"a {body['op_family']} session loads its models and no files; each call names its inputs")
        elif family["kind"] == "world":
            if world is None:
                raise _bad("a work session opens on a world: name world: {id, version?}")
            if world.sent.get("scene") is not None:
                raise _bad("a work session names no world.scene")
            inputs = _with_world(body, world, world_inputs, _inputs(body.get("inputs", []), required=False,
                                                                    issued=issued))
        elif world is not None:
            world, world_inputs = scene_first(world, world_inputs)
            inputs = _with_world(body, world, world_inputs, _inputs(body.get("inputs", []), required=False,
                                                                    issued=issued))
        else:
            inputs = _with_world(body, None, (), _inputs(body.get("inputs"), required=True, issued=issued))
        stray = sorted(installed(op_table) & {i.name for i in inputs})
        if stray:
            raise _bad(f"a {body['op_family']} session installs nothing; {stray[0]} is not one of its inputs")
        limits = body.get("limits") or {}
        if not isinstance(limits, dict) or set(limits) - {"idle_s", "max_s", "memory_gib"}:
            raise _bad("limits holds idle_s, max_s and memory_gib")
        memory_gib = limits.get("memory_gib")
        if memory_gib is not None and (not _whole(memory_gib)
                                       or not SESSION_MIN_MEMORY_GIB <= memory_gib <= SESSION_MAX_MEMORY_GIB):
            raise _bad(f"limits.memory_gib is a whole {SESSION_MIN_MEMORY_GIB} to {SESSION_MAX_MEMORY_GIB} GiB")
        idle_default, max_default = family["idle_s"][compute], family.get("max_s", SESSION_MAX_S)
        idle_s, max_s = limits.get("idle_s", idle_default), limits.get("max_s", max_default)
        if not _whole(idle_s) or not SESSION_MIN_IDLE_S <= idle_s <= SESSION_MAX_IDLE_S:
            raise _bad(f"limits.idle_s is {SESSION_MIN_IDLE_S} to {SESSION_MAX_IDLE_S} seconds (default {idle_default} "
                       f"on {compute})")
        if not _whole(max_s) or not 60 <= max_s <= SESSION_MAX_S:
            raise _bad(f"limits.max_s is 60 to {SESSION_MAX_S} seconds")
        return SessionOpen(op_family=body["op_family"], compute=compute, op=spec.name,
                           idempotency_key=body["idempotency_key"], inputs=inputs, idle_s=idle_s, max_s=max_s,
                           priority=_priority(body.get("priority"), tenant),
                           image_id=_image(body.get("image_id"), spec, images), tag=_tag(body.get("tag")),
                           scope=_tag(body.get("scope"), "scope"), world=world, memory_gib=memory_gib,
                           actor=_tag(body.get("actor"), "actor"))
    except RenderRefusal as refusal:
        return refusal


def scene_first(world: WorldLoad, files: Sequence[Input]) -> tuple[WorldLoad, tuple[Input, ...]]:
    """A scene session's world with its live scene named, and the version's files with the scene first (the worker
    loads the first ``.blend`` it lists): the ``.blend`` the caller named as ``world.scene``, else the version's only
    one. None, several unnamed, or a named one the version does not hold is ``BAD_REQUEST``."""
    blends = [f.name for f in files if f.name.endswith(".blend")]
    scene = world.sent.get("scene")
    where = f"world {world.id} version {world.version}"
    if scene is None and len(blends) != 1:
        raise _bad(f"{where} holds {len(blends)} .blend files: name the live scene as world.scene")
    if scene is not None and scene not in blends:
        raise _bad(f"{where} holds no {scene}")
    scene = scene or blends[0]
    return replace(world, scene=scene), tuple(sorted(files, key=lambda f: f.name != scene))


def validate_session_call(body: Any, op_table: Mapping[str, Any], tenant: Tenant, session: "SessionRecord", *,
                          staging_host: str, issued: Issued = None,
                          world_paths: Iterable[str] = ()) -> RenderCall | RenderRefusal:
    """``render.session_call.v1``: ``{op, op_version, idempotency_key, inputs?, params, outputs?, limits?: {wall_s},
    items?}`` against an open session, whose op it must be (or any CPU op on the session's image for a ``work``
    session). A ``scene`` session's call reads the loaded scene (it names no inputs) and its params are the family's
    patch, with ``items`` as patches; a ``model`` session's call names its inputs and the op's own params, as a
    one-shot call, and takes no items; a ``work`` session's call operates on the mounted world tree."""
    try:
        _common(body, _SESSION_CALL_KEYS, SESSION_CALL_SCHEMA)
        spec = _spec(body.get("op"), body.get("op_version"), op_table, tenant)
        family = SESSION_FAMILIES[session.op_family]
        if family["kind"] == "world":
            session_spec = op_table.get(session.op)
            if session_spec is None or spec.tier != session_spec.tier or spec.image != session_spec.image:
                raise _bad(f"session {session.session_id} runs {session.op_family} CPU ops, not {spec.name}")
        elif spec.name != session.op:
            raise _bad(f"session {session.session_id} runs {session.op}, not {spec.name}")
        params = body.get("params", {})
        if not isinstance(params, dict):
            raise _bad("params is an object")
        if family["kind"] == "world":
            if body.get("inputs"):
                raise _bad("a work session reads files from its world and names no per-call inputs")
            if spec.installs is not None:
                raise _bad(f"a work session does not install {spec.installs}")
            check_params(spec, params, set(world_paths), required=True)
            if body.get("items") is not None:
                raise _bad("a work session runs one call at a time; send each as its own call")
            wall_s, _ = _limits(body.get("limits"), spec, None, hold=False)
            slots = _slots(body.get("outputs"), spec.slot_count, {staging_host, *tenant.blob_hosts}, issued)
            return RenderCall(op=spec.name, op_version=spec.version, idempotency_key=body["idempotency_key"],
                              inputs=(), params=dict(params), members={}, wall_s=wall_s, priority=session.priority,
                              slots=slots, tag=session.tag, items=(), session_id=session.session_id,
                              actor=_tag(body.get("actor"), "actor"))
        if family["kind"] == "model":
            raw_inputs = body.get("inputs")
            if spec.name == "physics.control" and not raw_inputs:
                inputs = ()
                check_params(spec, params, set(), required=False)
            else:
                inputs = _inputs(raw_inputs, required=True, issued=issued)
                check_params(spec, params, {i.name for i in inputs}, required=True)
            if body.get("items") is not None:
                raise _bad(f"a {spec.name} session runs one call at a time on its models; send each as its own call")
            wall_s, _ = _limits(body.get("limits"), spec, None, hold=False)
            slots = _slots(body.get("outputs"), spec.slot_count, {staging_host, *tenant.blob_hosts}, issued)
            return RenderCall(op=spec.name, op_version=spec.version, idempotency_key=body["idempotency_key"],
                              inputs=inputs, params=_normalize_op_params(spec, params), members={}, wall_s=wall_s, priority=session.priority,
                              slots=slots, tag=session.tag, items=(), session_id=session.session_id,
                              actor=_tag(body.get("actor"), "actor"))
        if body.get("inputs"):
            raise _bad("a scene session call renders the loaded scene and names no inputs")
        check_patch(spec, family, params)
        raw = body.get("items")
        items: tuple[Mapping[str, Any], ...] = ()
        if raw is not None:
            if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_ITEMS:
                raise _bad(f"items lists 1-{MAX_ITEMS} patches")
            for overlay in raw:
                if not isinstance(overlay, dict) or not overlay:
                    raise _bad("an item is a non-empty patch")
                check_patch(spec, family, {**params, **overlay})
            items = tuple(dict(o) for o in raw)
        else:
            items = tuple(frame_items(spec, params))
        wall_s, _ = _limits(body.get("limits"), spec, None, hold=False)
        slots = _slots(body.get("outputs"), (len(items) or 1) * spec.slot_count, {staging_host, *tenant.blob_hosts},
                       issued)
        return RenderCall(op=spec.name, op_version=spec.version, idempotency_key=body["idempotency_key"], inputs=(),
                          params=dict(params), members={}, wall_s=wall_s, priority=session.priority, slots=slots,
                          tag=session.tag, items=items, session_id=session.session_id,
                          actor=_tag(body.get("actor"), "actor"))
    except RenderRefusal as refusal:
        return refusal


# -- render.worker_call.v2 ---------------------------------------------------------------------------------

def character_self_public_key() -> str | None:
    """The gateway's public verification key. Never read it from a caller's files or params."""
    key = os.environ.get("CHARACTER_SELF_PUBLIC_KEY", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", key):
        return None
    raw = base64.urlsafe_b64decode(key + "=")
    return key if any(raw) and base64.urlsafe_b64encode(raw).decode().rstrip("=") == key else None


@dataclass(frozen=True)
class WorkerCall:
    """The one file a worker receives. Every link is signed for this attempt; the worker holds no credential."""
    call_id: str
    attempt: int
    op: str
    op_version: int
    params: Mapping[str, Any]
    members: Mapping[str, Any]
    output_rule: str
    declared_outputs: tuple[str, ...]
    wall_s: int
    deadline_unix: int
    created_at: float
    inputs: tuple[Mapping[str, Any], ...]
    code: Mapping[str, Any] | None
    slots: tuple[Mapping[str, Any], ...]
    result_slot: Mapping[str, Any]
    egress_expected: list | None
    log_path: str
    session_id: str | None = None
    #: A world writer's ``exec`` only: the paths the worker deletes from the live session's project before it runs,
    #: beside its ``inputs``, the head's files the session does not hold yet (the world's R5 difference, S5). Left out
    #: of the file when empty, so every other call reads as before.
    removed: tuple[str, ...] = ()
    #: The weight sets the op needs that are in no image (``weightsets``): ``{set, path, sha256, bytes, url}`` for
    #: each file, the link signed for this attempt. The driver puts them on the machine's disk before the op starts
    #: (``worker/weights.py``). Left out of the file when empty.
    weights: tuple[Mapping[str, Any], ...] = ()
    #: Verification metadata minted by the gateway, outside the caller's render.call.v2.
    character_self_public_key: str | None = None

    @classmethod
    def build(cls, *, call_id: str, attempt: int, op: str, op_version: int, spec: Any, params: Mapping[str, Any],
              members: Mapping[str, Any], wall_s: int, inputs: Sequence[Mapping[str, Any]],
              slots: Sequence[Mapping[str, Any]], result_slot: Mapping[str, Any], egress: list | None, now: float,
              lead_s: int = 0, session_id: str | None = None, removed: Sequence[str] = (),
              weights: Sequence[Mapping[str, Any]] = ()) -> "WorkerCall":
        """Mint the worker's call at dispatch. ``inputs``: ``{name, sha256, bytes, url}`` read links, among them the
        one the op installs (``spec.installs``), which travels apart as ``code``, the field the worker installs from;
        ``slots``: ``spec.slot_count`` write slots ``{url, kind, max_bytes}``, the last for the log; ``result_slot``:
        an append slot for ``result.json``. ``lead_s`` is the time the tier may take before the worker starts (a Batch
        attempt's allocate and boot; 0 on ACA), so ``deadline_unix = now + lead_s + wall_s`` and a late-starting worker
        still has its whole wall."""
        if not isinstance(attempt, int) or attempt < 1:
            raise ValueError("attempt starts at 1")
        if type(lead_s) is not int or lead_s < 0:
            raise ValueError("lead_s is a whole number of seconds, 0 or more")
        if len(slots) != spec.slot_count:
            raise ValueError(f"{spec.name} takes {spec.slot_count} slots, got {len(slots)}")
        links = [{"name": i["name"], "sha256": i["sha256"], "bytes": int(i["bytes"]), "url": i["url"]} for i in inputs]
        code = next(({"name": i["name"], "sha256": i["sha256"], "url": i["url"]} for i in links
                     if spec.installs is not None and i["name"] == spec.installs), None)
        return cls(
            call_id=call_id, attempt=attempt, op=op, op_version=op_version, params=dict(params), members=dict(members),
            output_rule=spec.output_rule, declared_outputs=spec.declared(params), wall_s=wall_s,
            deadline_unix=int(now) + lead_s + wall_s, created_at=float(now),
            inputs=tuple(i for i in links if code is None or i["name"] != code["name"]), code=code,
            slots=tuple({"k": k, "url": s["url"], "kind": s["kind"], "max_bytes": int(s["max_bytes"])}
                        for k, s in enumerate(slots)),
            result_slot={"url": result_slot["url"], "kind": "azure_append", "max_bytes": RESULT_MAX_BYTES},
            egress_expected=egress, log_path=log_path(call_id), session_id=session_id, removed=tuple(removed),
            weights=tuple(dict(w) for w in weights),
            character_self_public_key=(character_self_public_key() if
                (op == "video.character_reference" and "recording" not in params)
                or (op == "audio.voice_convert" and params.get("method") == "chatterbox") else None))

    def to_json(self) -> dict[str, Any]:
        doc = asdict(self)
        doc["declared_outputs"] = list(self.declared_outputs)
        doc["inputs"], doc["slots"] = [dict(i) for i in self.inputs], [dict(s) for s in self.slots]
        if self.removed:
            doc["removed"] = list(self.removed)
        else:
            doc.pop("removed")
        if self.weights:
            doc["weights"] = [dict(w) for w in self.weights]
        else:
            doc.pop("weights")
        if not self.character_self_public_key:
            doc.pop("character_self_public_key")
        return {"schema": WORKER_CALL_SCHEMA, **doc}

    @classmethod
    def from_json(cls, doc: Any) -> "WorkerCall":
        if not isinstance(doc, dict) or doc.get("schema") != WORKER_CALL_SCHEMA:
            raise _bad(f"the worker call is not {WORKER_CALL_SCHEMA}")
        try:
            body = {k: v for k, v in doc.items() if k != "schema"}
            call = cls(**{**body, "declared_outputs": tuple(body["declared_outputs"]),
                          "inputs": tuple(body["inputs"]), "slots": tuple(body["slots"]),
                          "removed": tuple(body.get("removed") or ()),
                          "weights": tuple(body.get("weights") or ())})
        except (KeyError, TypeError) as error:
            raise _bad(f"the worker call is incomplete: {error}") from None
        if call.output_rule not in OUTPUT_RULES:
            raise _bad(f"output_rule is one of {OUTPUT_RULES}")
        if any(s.get("kind") not in SLOT_KINDS for s in call.slots):
            raise _bad("a slot kind is azure_append or put")
        return call


@dataclass(frozen=True)
class WorkerSession:
    """``render.worker_session.v1``: what a session worker loads once. ``worker/session_server.py`` reads it from
    ``/work/session.json``, materializes the inputs into ``/work/project`` (hash-checked), loads the family's scene
    and writes ``/work/session/state.json`` (``{state: ready | failed, error?, load_s, versions}``). Each session
    call then arrives as a ``render.worker_call.v2`` with ``session_id`` in ``/work/session/inbox/<call_id>.json``;
    the server runs it against the loaded scene, uploads like any worker (log in the last slot, ``result.json``
    last) and writes ``/work/run/<call_id>.exit``. It exits after ``idle_s`` with no call."""
    session_id: str
    op_family: str
    op: str
    compute: str
    inputs: tuple[Mapping[str, Any], ...]
    idle_s: int
    max_s: int
    deadline_unix: int
    created_at: float
    egress_expected: list | None

    def to_json(self) -> dict[str, Any]:
        doc = asdict(self)
        doc["inputs"] = [dict(i) for i in self.inputs]
        return {"schema": WORKER_SESSION_SCHEMA, **doc}

    @classmethod
    def from_json(cls, doc: Any) -> "WorkerSession":
        if not isinstance(doc, dict) or doc.get("schema") != WORKER_SESSION_SCHEMA:
            raise _bad(f"the session file is not {WORKER_SESSION_SCHEMA}")
        try:
            body = {k: v for k, v in doc.items() if k != "schema"}
            return cls(**{**body, "inputs": tuple(body["inputs"])})
        except (KeyError, TypeError) as error:
            raise _bad(f"the session file is incomplete: {error}") from None


# -- render.worker_result.v2 -------------------------------------------------------------------------------

@dataclass(frozen=True)
class WorkerResult:
    call_id: str
    attempt: int
    exit_code: int
    code_sha256: str | None
    outputs: tuple[Mapping[str, Any], ...]
    ignored: tuple[str, ...]
    nonce: str | None
    error: Mapping[str, Any] | None = None
    clock_skew_s: float | None = None
    inputs_verified: int | None = None
    transfer_in_bytes: int | None = None
    transfer_out_bytes: int | None = None
    started_at: Any = None
    finished_at: Any = None
    #: When the op itself started and ended on the worker's clock (``op.started``, ``op.exit``): with ``started_at``
    #: and ``finished_at`` they split a worker's time into start and fetch, the op, and filing its outputs.
    op_started_at: Any = None
    op_finished_at: Any = None
    lscpu: str | None = None
    image: Mapping[str, Any] | None = None
    #: The last bytes the op printed (its stdout and stderr as one stream), which the worker sends when the op failed.
    stderr_tail: str | None = None
    #: The CPU seconds the op's own processes used (user and system), from the driver's children rusage around the op.
    cpu_s: float | None = None
    #: Peak memory observed for the op in bytes (exact) and decimal GB (``peak_memory_bytes / 1e9``), from cgroup v2
    #: ``memory.peak`` when it rose during the op, else ``RUSAGE_CHILDREN.ru_maxrss`` when not masked by an earlier run.
    peak_memory_bytes: int | None = None
    peak_memory_gb: float | None = None
    #: How the op ran, as the op said (``op_notes``): which timeline drove a page (``timeline``), which encoder wrote a
    #: video (``video_encoder``). None when it said nothing. It never changes an output.
    notes: Mapping[str, Any] | None = None
    #: A session ``exec`` whose Python raised: the exception as ``Type: message`` (``exec_error_text``). The call still
    #: exits 0 and its traceback is in ``out/stdout.txt``. None when nothing raised, and from a worker baked before it
    #: sent the field.
    exec_error: str | None = None
    #: The call's run record as the worker copied it into ``result.json`` (``render/run_record.py``: ``{call, metrics,
    #: events}``, bounded to ``run_record.INLINE_MAX_BYTES``). None when absent, from a worker baked before it, or
    #: larger than ``RUN_RECORD_MAX_BYTES`` (``run_record_copy``).
    run_record: Mapping[str, Any] | None = None

    def nonce_echoed(self, call: WorkerCall) -> bool:
        expected = call.members.get("nonce")
        return expected is None or self.nonce == expected

    @classmethod
    def parse(cls, doc: Any, call: WorkerCall) -> "WorkerResult":
        """Read a worker's ``result.json`` against the call it answers: an unreadable or foreign result is
        ``UNKNOWN_OUTCOME``; an output outside the op's rule is ``OUTPUT_NOT_ALLOWED``."""
        def unknown(message: str) -> RenderRefusal:
            return RenderRefusal("UNKNOWN_OUTCOME", message, 502)

        if not isinstance(doc, dict) or doc.get("schema") != WORKER_RESULT_SCHEMA:
            raise unknown(f"the result is not {WORKER_RESULT_SCHEMA}")
        if doc.get("call_id") != call.call_id or doc.get("attempt") != call.attempt:
            raise unknown("the result answers another call or attempt")
        exit_code = doc.get("exit_code")
        if not _whole(exit_code):
            raise unknown("the result has no exit code")
        inputs = {i["name"]: i["sha256"] for i in call.inputs}
        if call.code is not None:
            inputs[call.code["name"]] = call.code["sha256"]
        outputs, paths, used = [], set(), set()
        for out in doc.get("outputs") or []:
            if (not isinstance(out, dict) or not valid_path(out.get("path"))
                    or not isinstance(out.get("sha256"), str) or not SHA256_RE.fullmatch(out["sha256"])
                    or not _whole(out.get("size_bytes")) or out["size_bytes"] < 0
                    or not isinstance(out.get("media_type"), str) or ("slot" in out) == ("ref" in out)):
                raise unknown(f"an output is malformed: {str(out)[:200]}")
            path = out["path"]
            if path in paths:
                raise unknown(f"{path} is reported twice")
            if path != call.log_path and not output_allowed(call.output_rule, call.declared_outputs, path):
                raise RenderRefusal("OUTPUT_NOT_ALLOWED", f"{call.op} may not write {path}", 403)
            if "ref" in out:
                if inputs.get(out["ref"]) != out["sha256"]:
                    raise unknown(f"{path} names {out['ref']} by reference at another hash")
            else:
                slot = out["slot"]
                if not _whole(slot) or not 0 <= slot < len(call.slots) or slot in used:
                    raise unknown(f"{path} names slot {slot!r}")
                if path == call.log_path and slot != len(call.slots) - 1:
                    raise unknown("the log goes in the last slot")
                used.add(slot)
            paths.add(path)
            outputs.append(dict(out))
        ignored = doc.get("ignored") or []
        if not isinstance(ignored, list) or not all(isinstance(p, str) for p in ignored):
            raise unknown("ignored lists paths")
        error = doc.get("error")
        if error is not None and (not isinstance(error, dict) or not isinstance(error.get("code"), str)):
            raise unknown("error is {code, message}")
        # A declared call names the files it returns. One that exits 0 without filing a file it declared did not do
        # the work it was paid for, and "succeeded" would tell the caller a render exists when none does. A folder
        # entry (``out/``) or a ``tree`` op may legitimately change nothing (a sandbox script that only prints, a
        # patch with no change), so neither is held to an output here. A folder never excuses a concrete path: a
        # call that declares ``clip.mp4`` and ``frames/`` and files only frames still failed to return clip.mp4.
        concrete = [declared for declared in call.declared_outputs if not declared.endswith("/")]
        filed = {out["path"] for out in outputs}
        missing = [declared for declared in concrete if declared not in filed]
        if (call.output_rule == "declared" and missing and error is None and exit_code == 0):
            raise RenderRefusal(
                "OUTPUT_MISSING",
                f"{call.op} exited 0 and did not file {', '.join(missing[:4])}"
                + (f" and {len(missing) - 4} more declared path{'s' if len(missing) > 5 else ''}"
                   if len(missing) > 4 else ""),
                502,
            )
        nonce = doc.get("nonce")
        raw_peak_bytes = doc.get("peak_memory_bytes")
        peak_memory_bytes = raw_peak_bytes if _whole(raw_peak_bytes) and raw_peak_bytes >= 0 else None
        return cls(call_id=call.call_id, attempt=call.attempt, exit_code=exit_code, code_sha256=doc.get("code_sha256"),
                   outputs=tuple(outputs), ignored=tuple(ignored), nonce=nonce if isinstance(nonce, str) else None,
                   error=error, clock_skew_s=doc.get("clock_skew_s"), inputs_verified=doc.get("inputs_verified"),
                   transfer_in_bytes=doc.get("transfer_in_bytes"), transfer_out_bytes=doc.get("transfer_out_bytes"),
                   started_at=doc.get("started_at"), finished_at=doc.get("finished_at"),
                   op_started_at=doc.get("op_started_at"), op_finished_at=doc.get("op_finished_at"), lscpu=doc.get("lscpu"),
                   image=doc.get("image"),
                   stderr_tail=doc["stderr_tail"] if isinstance(doc.get("stderr_tail"), str) else None,
                   cpu_s=_seconds(doc.get("cpu_s")), peak_memory_bytes=peak_memory_bytes,
                   peak_memory_gb=_seconds(doc.get("peak_memory_gb")), notes=op_notes(doc.get("notes")),
                   exec_error=exec_error_text(doc.get("exec_error")), run_record=run_record_copy(doc.get("run_record")))


#: The most bytes a result's ``run_record`` keeps, as compact JSON: the worker bounds its copy to 48 KB
#: (``run_record.INLINE_MAX_BYTES``); a larger one is not the worker's and is dropped, never cut.
RUN_RECORD_MAX_BYTES = 48 * 1024


def run_record_copy(raw: Any) -> dict[str, Any] | None:
    """A worker's ``run_record`` as a result keeps it: an object of ``call``, ``metrics`` and ``events`` within
    ``RUN_RECORD_MAX_BYTES``; anything else (absent, as from an older worker, malformed or too large) is None."""
    if not isinstance(raw, dict) or not {"call", "metrics", "events"} <= set(raw):
        return None
    try:
        size = len(json.dumps(raw, separators=(",", ":"), allow_nan=False).encode())
    except (TypeError, ValueError):
        return None
    return dict(raw) if size <= RUN_RECORD_MAX_BYTES else None


#: The most characters of a raised exec's exception a result keeps (``exec_error_text``).
EXEC_ERROR_MAX_CHARS = 500


def exec_error_text(raw: Any) -> str | None:
    """What a session ``exec`` raised, as a worker or a record keeps it: a non-empty string cut at
    ``EXEC_ERROR_MAX_CHARS``; anything else (absent, as from an older worker) is None."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    return raw.strip()[:EXEC_ERROR_MAX_CHARS]


#: The most keys and characters an op's notes keep (``op_notes``): what the op says is bounded, never trusted further.
NOTES_MAX_KEYS = 16
NOTES_MAX_CHARS = 300


def op_notes(raw: Any) -> dict[str, Any] | None:
    """An op's notes as the worker or a record keeps them: string keys (identifiers) to a string, number or boolean,
    at most ``NOTES_MAX_KEYS``, each string cut at ``NOTES_MAX_CHARS``; anything else is dropped. None when none
    is left."""
    if not isinstance(raw, Mapping):
        return None
    kept: dict[str, Any] = {}
    for key in sorted(k for k in raw if isinstance(k, str) and ID_RE.fullmatch(k))[:NOTES_MAX_KEYS]:
        value = raw[key]
        if isinstance(value, bool) or (isinstance(value, (int, float)) and math.isfinite(value)):
            kept[key] = value
        elif isinstance(value, str):
            kept[key] = value[:NOTES_MAX_CHARS]
    return kept or None


# -- render.result.v2 --------------------------------------------------------------------------------------

@dataclass(frozen=True)
class RenderResult:
    """The engine's per-call job record (ledger kind ``render_call``, last snapshot wins) and what a caller polls.
    ``outputs`` rows are ``{path, sha256, bytes, media_type}`` plus ``url`` and ``expires_at`` (staging outputs; the
    link is signed when the record is read, never stored, and ``expired: true`` replaces it once the blob is gone),
    ``slot`` (a caller's slot id) or ``ref`` (the input it equals, no bytes moved). ``items`` holds one row per item
    of a batched call ``{index, call_id, state, error, outputs, exit_code}``; such a call settles when every item
    has, ``failed`` with ``ITEMS_FAILED`` when any item failed; a split capture's items are its parts, and its
    ``outputs`` and ``error`` are those of its join, the record ``<call_id>-join``. ``error`` is ``{code, message}``
    on ``failed``."""
    call_id: str
    op: str
    op_version: int
    idempotency_key: str
    state: str
    request_sha256: str
    inputs_sha256: str
    priority: str
    tag: str | None = None
    session_id: str | None = None
    code_sha256: str | None = None
    error: Mapping[str, Any] | None = None
    outputs: tuple[Mapping[str, Any], ...] = ()
    ignored: tuple[str, ...] = ()
    items: tuple[Mapping[str, Any], ...] = ()
    exit_code: int | None = None
    log_path: str | None = None
    nonce_echoed: bool | None = None
    worker: Mapping[str, Any] = field(default_factory=dict)
    egress: Mapping[str, Any] = field(default_factory=dict)
    meters: Mapping[str, Any] = field(default_factory=dict)
    created_at: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    #: One row per input that is a render library file, frozen at acceptance: ``{name, ref, sha256, bytes,
    #: collection, spdx, verdict, attribution, source_url, flags, via}``, ``via`` ``ref`` (named by address) or ``hash`` (a link
    #: whose sha256 the catalogue holds). A batched call's items share the call's rows.
    library: tuple[Mapping[str, Any], ...] = ()
    #: A call of an op with a warm state (``ops.OpSpec.warm``): ``{key, reused, load_s, saved_s, expires_at,
    #: keep_warm_s, fallback?}``. ``reused`` says it ran on a state an earlier call (or an earlier item of this call) of
    #: the same tenant and scope loaded; ``saved_s`` is that state's measured load, which this call skipped; ``load_s``
    #: the load this call paid; ``expires_at`` when the state is dropped unless another call takes it (the latest keep
    #: any of its calls asked for; None when it was not kept); ``keep_warm_s`` the call's own setting (0: no state was
    #: made or kept, and ``key`` is None); ``fallback`` names why a state could not take the call and it ran on a fresh
    #: worker. A call with items on states says ``{key, keep_warm_s, items, loads, reused, load_s, saved_s,
    #: expires_at, fallback?}`` summed over its items (``key`` its first item's, ``expires_at`` the latest; each item's
    #: own record keeps its own ``warm``); with ``keep_warm_s`` 0 it says the same as a plain call. None for every
    #: other call.
    warm: Mapping[str, Any] | None = None
    #: An open call whose items (or whose one machine) are not all on a machine yet says why, computed on each read and
    #: never stored: ``{code, message, items, running, waiting, starting, since}``, with ``ahead`` (how many jobs stand
    #: before it) while the call waits in the engine's line for its first machine. ``code`` is ``WORKER_STARTING``
    #: while Azure is still starting ``starting`` machines for the call (the first asked for at ``since``), or
    #: ``RENDER_MACHINES_BUSY`` while items wait and no machine is coming: for a shared op (``ops.shares``) every seat
    #: of the call's machines is taken and each waiting item starts as one ends; for any other op the items wait for a
    #: unit of C, and a call in line waits for its first. ``running`` counts the items on a machine. None once every item is on one, and on a settled call.
    waiting: Mapping[str, Any] | None = None
    #: The world version the call loaded as inputs, ``{id, version}`` (the version read at acceptance); left out of the
    #: record of a call that loaded none. On an ``exec`` or ``save`` of a world's writing session it is the version that
    #: holds the scene once the engine's save committed (``dispatcher`` module docstring, Worlds in sessions), with
    #: ``detached`` (a code) when the session no longer saves and ``version`` its last commit.
    world: Mapping[str, Any] | None = None
    #: A call the engine made itself, never a caller's: ``world_save``, the save that follows an ``exec`` of a world's
    #: writing session (``<exec call id>-save``). Left out of every caller's own call.
    internal: str | None = None
    #: A session ``exec`` whose Python raised says what, ``Type: message`` (at most ``EXEC_ERROR_MAX_CHARS``): the call
    #: still ``succeeded`` (the scene may have changed, and a writing session saved it) and the traceback is in
    #: ``out/stdout.txt``. Left out when nothing raised, and while the worker image predates the field.
    exec_error: str | None = None
    #: The call's run record (``WorkerResult.run_record``): what ran, its step events' head and its ``metrics.json``,
    #: so ``render_job`` shows a call's score beside its outputs. Kept in memory only, never on the ledger
    #: (``Dispatcher._call_row``): a restarted engine reads the call without it, and its ``run/record/`` files on the
    #: machine are gone with the machine. Left out when absent.
    run_record: Mapping[str, Any] | None = None
    #: The call's attempts that ended without it, in order (``dispatcher`` module docstring, Takeover): ``{attempt,
    #: outcome, signal, worker, sandbox_id, provisioning, started_at, ended_at, charged}``, ``outcome`` ``reclaimed``
    #: (the provider took its machine back, by ``signal``: ``compute.instances.preempted`` or ``spot machine <status>``)
    #: or ``lost``; ``charged`` is always false, since a call's meters are its last attempt's. Left out when every
    #: attempt was the call's.
    attempts: tuple[Mapping[str, Any], ...] = ()
    #: Where the call stands on the route its project's recipe names: ``{id, plan?, steps: [{n, of, check?}]}``, one row
    #: for every route step the call may be (a route can use one op twice). Read from the world version when a caller
    #: reads the call (``service``), never stored; left out when the recipe names no route.
    route: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"state is one of {STATES}")
        if self.state == "failed" and not (isinstance(self.error, Mapping) and is_error_code(self.error.get("code"))):
            raise ValueError("a failed call names one of the render error codes")

    @property
    def terminal(self) -> bool:
        return self.state in TERMINAL_STATES

    def to_json(self) -> dict[str, Any]:
        doc = asdict(self)
        doc["outputs"], doc["ignored"] = [dict(o) for o in self.outputs], list(self.ignored)
        doc["items"] = [dict(i) for i in self.items]
        doc["library"] = [dict(r) for r in self.library]
        for key in ("world", "internal", "exec_error", "run_record", "route"):
            if doc[key] is None:
                del doc[key]
        if self.attempts:
            doc["attempts"] = [dict(a) for a in self.attempts]
        else:
            del doc["attempts"]
        return {"schema": RESULT_SCHEMA, **doc}

    @classmethod
    def from_json(cls, doc: Mapping[str, Any]) -> "RenderResult":
        if doc.get("schema") != RESULT_SCHEMA:
            raise ValueError(f"not {RESULT_SCHEMA}")
        body = {k: v for k, v in doc.items() if k != "schema"}
        return cls(**{**body, "outputs": tuple(body.get("outputs") or ()), "ignored": tuple(body.get("ignored") or ()),
                      "items": tuple(body.get("items") or ()), "library": tuple(body.get("library") or ()),
                      "attempts": tuple(body.get("attempts") or ())})


@dataclass(frozen=True)
class SessionRecord:
    """``render.session.v1``: one session's record. ``state`` is ``starting`` (the worker loads), ``ready``,
    ``closed`` (by the caller, the idle timeout or the hard maximum, named in ``closed_for``) or ``failed``.
    ``meters.held_s`` is the time the worker was held, which is what the session bills."""
    session_id: str
    op_family: str
    compute: str
    op: str
    idempotency_key: str
    request_sha256: str
    priority: str
    state: str
    idle_s: int
    max_s: int
    tag: str | None = None
    image_id: str | None = None
    error: Mapping[str, Any] | None = None
    closed_for: str | None = None
    calls: tuple[str, ...] = ()
    busy: str | None = None
    load: Mapping[str, Any] = field(default_factory=dict)
    worker: Mapping[str, Any] = field(default_factory=dict)
    egress: Mapping[str, Any] = field(default_factory=dict)
    meters: Mapping[str, Any] = field(default_factory=dict)
    created_at: str | None = None
    ready_at: str | None = None
    last_call_at: str | None = None
    expires_at: str | None = None
    closed_at: str | None = None
    #: The world version the session loaded, ``{id, version, scene, writer}``; left out of a session that loaded none.
    #: ``writer`` is true for a session opened on the head (no ``version``), the world's one writing session, whose
    #: ``version`` then follows each save it commits; ``detached`` (a code) appears once a save could not commit, after
    #: which the session saves nothing and holds the world no longer (``dispatcher`` module docstring, Worlds in
    #: sessions). ``actor`` is the opener's label, present only when it sent one.
    world: Mapping[str, Any] | None = None
    #: The calls sent to the world that wait for their turn behind ``busy``, in the order the engine accepted them
    #: (``dispatcher`` module docstring, Turns); left out when none waits.
    line: tuple[str, ...] = ()
    #: Why an open session has no machine yet, computed when it is read and never stored: ``{code, message, since,
    #: expected_wait_s}``, ``GROUP_ADMISSION`` while its group's ``admission`` holds it (with ``group`` and ``limit``)
    #: or ``RENDER_MACHINES_BUSY`` while its host waits in the line (with ``ahead``); left out otherwise.
    waiting: Mapping[str, Any] | None = None
    #: A ``work`` session's home snapshot, once its worker reported one taken: ``{blob, sha256, archive_bytes, bytes,
    #: image_id, taken_at, expires_at}``. A cache the next ``work`` session on the same tenant, scope, world and image
    #: is offered until ``expires_at`` (``dispatcher.SNAPSHOT_TTL_S``), never authority; left out when none was taken.
    snapshot: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.state not in SESSION_STATES:
            raise ValueError(f"a session state is one of {SESSION_STATES}")

    @property
    def open(self) -> bool:
        return self.state in ("starting", "ready")

    def to_json(self) -> dict[str, Any]:
        doc = asdict(self)
        doc["calls"] = list(self.calls)
        if self.world is None:
            del doc["world"]
        if self.line:
            doc["line"] = list(self.line)
        else:
            del doc["line"]
        if self.waiting is None:
            del doc["waiting"]
        if self.snapshot is None:
            del doc["snapshot"]
        return {"schema": SESSION_SCHEMA, **doc}

    @classmethod
    def from_json(cls, doc: Mapping[str, Any]) -> "SessionRecord":
        if doc.get("schema") != SESSION_SCHEMA:
            raise ValueError(f"not {SESSION_SCHEMA}")
        body = {k: v for k, v in doc.items() if k != "schema"}
        return cls(**{**body, "calls": tuple(body.get("calls") or ()), "line": tuple(body.get("line") or ())})
