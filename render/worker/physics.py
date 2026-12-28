"""Batched rigid-body physics: ``physics.py <verb> <spec>``, verbs ``batch`` (``physics.batch``), ``step``
(``physics.run``) and ``measure`` (``physics.measure``).

The builders in ``ops_tools.py`` start it as ``<python> -I physics.py <verb> <spec>`` with ``cwd`` = ``/work/scratch``,
where the call's inputs sit at their names and ``out/`` exists; ``spec`` is ``{params, inputs, room}``. This file
imports the standard library and NumPy at the top; MuJoCo and Warp are imported by the verb that needs them, so the
contract tests load it anywhere and drive it with a fake engine.

One call simulates N rows (each row a start state: ``qpos``, ``qvel`` and a held ``ctrl``) of one MJCF model for S steps
and samples every row's state every ``stride`` steps (sample 0 is the start). Two engines step it:

- ``physics.batch``: MuJoCo Warp (Apache-2.0) on the GPU, every row a world of one batch. Deterministic mode ``ALL`` is
  the default: on a G4 (measured 8 Dec 2026) it gave the same bits across two
  processes, after a restore at step 500 and on a repeated call, but only when no world overflowed its contact or
  constraint buffer; an overflow drops contacts in thread order and the run stops being reproducible or right. So the
  buffers (``nconmax`` contacts and ``njmax`` constraint rows a world) are sized from the model: a CPU probe steps up
  to ``PROBE_ROWS`` rows for up to ``PROBE_STEPS`` steps with MuJoCo C and the largest counts seen are multiplied by
  ``buffer_margin`` (default 2) plus a floor; a call may name either size itself. Every sample reads the worlds'
  overflow flags, and any world that overflowed fails the whole call ``PHYSICS_OVERFLOW`` naming the rows and sizes:
  never a result with dropped contacts.
- ``physics.run``: MuJoCo C on CPU, one ``MjData`` a row on a thread pool, the same rows and outputs. MuJoCo C grows
  its own arena, so its overflow is its ``mjWARN_CONTACTFULL`` / ``mjWARN_CNSTRFULL`` warnings, which fail the call
  the same way.

Warp compiles its kernels for the model's structure on first use (16 s for the humanoid, 87 s for cloth, measured on
the G4) and loads them in 0.2 s from its kernel cache. The cache is a blob the caller keeps: a call that compiled
anything writes ``out/kernel_cache.tar``, keyed (``KEY`` inside it, and ``report.json``'s ``cache.key``) by the
model's structure hash (``structure_hash``: every integer size and integer array of the model, so a change of mass or
any other float keeps the key and an added body or joint changes it), the GPU architecture (``sm_89`` on an L4,
``sm_120`` on a G4), the Warp and MuJoCo Warp versions and the determinism mode; the next call names it as its
``kernel_cache`` input and is restored before the model is put on the GPU. A cache with another key is not restored
(``cache.restored`` false, ``cache.reason`` says why). Warp names each module by its own content hash, so a cache
can only make a call faster, never change its result.

``physics.measure`` (and the measures a run asks for, computed the same way after it) replays each sampled state in
MuJoCo C (``mj_kinematics`` and ``mj_comPos``, plus ``mj_forward`` with energy enabled for ``energy``, ``penetration``
and ``contacts``) and reduces it per row (``MEASURES``):

- ``upright``: the tracked body's centre-of-mass height at the start, at the end and its lowest, its tilt from
  vertical at the end, ``fallen`` (the final height below ``fallen_below`` metres, or below half the start height when
  none is named) and ``upright`` (not fallen and tilted at most ``UPRIGHT_DEG``);
- ``displacement``: that body's centre of mass, end minus start, its horizontal distance and the path length over
  the samples;
- ``energy``: potential plus kinetic energy at each sample (MuJoCo's own ``energy``), its drift end minus start, as a
  share of the start's magnitude, and the largest deviation; actuators, damping and contacts move it on purpose;
- ``penetration``: the deepest contact (negative distance) over the samples and the time it was seen;
- ``contacts``: one event a contact pair begins at a sample: time, the two bodies and geoms (a cloth's own name for both, as it
  touches with no geom), the normal force (N) and
  its impulse over one step (force times the model's timestep, N s), and the point, at most ``EVENTS_PER_ROW`` a row.
  Events are at the sample resolution (``stride`` steps); a sound driven by them (Foley) wants ``stride`` 1;
- ``limits``: every limited hinge or slide joint's overshoot past its range (radians or metres) over the samples: the
  largest, its joint and time, and each joint past ``LIMIT_TOLERANCE`` (MuJoCo's limits are soft, so a joint pressed
  against its stop sits a little past it; a call may name ``limit_tolerance``), at most ``LIMITS_PER_ROW`` a row,
  largest first;
- ``speed``: the largest absolute generalized velocity (any one coordinate of ``qvel``: m/s or rad/s) and its time,
  and ``exploded``: a sample that is not finite, or that speed past ``explode_above`` (default ``EXPLODE_ABOVE``).

**The stability report.** ``report.json``'s ``stability`` reads every row against what the call measured: a row is
unstable when its state stopped being finite (``diverged``), when it ``exploded`` (``speed``), when a joint went past
its limit by more than ``limit_tolerance`` (``limits``), or when a contact sank deeper than ``penetration_tolerance``
(default ``PENETRATION_TOLERANCE``; ``penetration``), or when a cloth's edge stretched past its rest length by more than
``strain_tolerance`` (default ``STRAIN_TOLERANCE``, a share; ``strain``: a cloth that tears through a stretch looks
steady to every other measure); energy drift (``energy``) is reported, never judged, since actuators, damping and contacts move it
on purpose. It counts the stable rows and names up to ``UNSTABLE_LISTED`` unstable ones with their reasons. A
robotics scene check asks for ``penetration``, ``energy``, ``limits`` and ``speed`` together.

**Verification frames.** ``frames`` (a count) renders that many samples, evenly spaced from the first to the last, of
row ``frame_row`` (default 0) from each camera of ``cameras`` (the model's own cameras by name, default all of them,
at most ``FRAME_CAMERAS_MAX``; a model without one is seen from MuJoCo's free camera, named ``free``), at
``frame_size`` [width, height] (default ``FRAME_SIZE``). MuJoCo's own renderer draws each one offscreen through EGL
(Mesa's llvmpipe on a CPU machine, the GPU's driver on a GPU machine): an RGB picture and its depth, metres along the
camera's axis from its near plane's eye. ``frame_renderer`` ``filament`` draws the RGB with MuJoCo's Filament renderer
instead (physically based, on Vulkan through Mesa's lavapipe, its CPU driver, on every machine), while the depth stays
EGL's: Filament's depth read crashes its process on lavapipe (``PIXEL_FORMAT_DEPTH32F`` is unsupported there; a live
probe on the CPU image, 12 Dec 2026), so ``frames.json`` names each picture's renderer. They are written as
``out/frames/<camera>.png`` (each camera's frames side
by side, ``FRAME_SHEET_COLUMNS`` to a row, in time order), ``out/frames/frames.npz`` (``<camera>.rgb`` uint8
[frame, height, width, 3], ``<camera>.depth`` float32 [frame, height, width], ``sample`` and ``t``) and
``out/frames/frames.json`` (the row, the size, each camera's vertical field of view, its focal length in pixels and,
at every frame, its position and its rotation as a 3 x 3 matrix whose columns are the camera's x, y and z axes in
the world, MuJoCo's ``cam_xmat``: a camera looks down its -z), so a picture can be checked against the scene it shows.

A GPU row's sampled state is float32; its measures are MuJoCo C's reading of that state, so the solver's contact force
there is MuJoCo C's, not Warp's. ``fallen_rows``, ``diverged_rows`` (a non-finite state, or on CPU a row MuJoCo C reset
itself after a bad position, velocity or acceleration, whose later samples restart calm) and every measure are
results, not failures.

Outputs: ``out/rows.npz`` (``row_id``, ``t``, ``qpos`` and ``qvel`` as [row, sample, coordinate], ``final_qpos``,
``final_qvel``, ``diverged``), ``out/measures.json`` (``{measures, rows: [{id, ...}]}``), ``out/report.json`` (engine,
versions, device, model and structure hashes, buffer sizes and how they were chosen, determinism, cache; its timings
go to the call's log, never the file (``VOLATILE``),
``state_hash`` = sha256 of the final state's bytes and ``output_hash`` = sha256 over every array of ``rows.npz`` by
name, dtype, shape and bytes, then ``measures.json``'s bytes), and for a GPU call that compiled kernels
``out/kernel_cache.tar``. ``physics.measure`` writes ``measures.json`` and ``report.json`` from a ``rows.npz``. Both also write
``out/metrics.json`` (``stability_metrics``): the stability report as a ``studio.report.v1`` envelope of op
``physics.measure``, which ``world_compare`` ranks.

Cloth is a flex model (``flexcomp``) run by the same verbs. The ``strain`` measure reads every flex edge's length
against its rest length at each sample (``strain_max``, the largest stretch; ``strain_final_p95``). ``export_row``
names one row whose samples become caches previs and matte load (``sim_cache.py``): ``out/cache/<flex>.obj`` and
``.pc2`` for each flex (its rest mesh and every sample's vertices) and ``out/cache/tracks.json`` (``render.tracks.v1``)
for every body on a free joint.

A verb that cannot finish prints ``TOOL_FAILED <reason>`` on stderr and exits 1 (``OP_FAILED``); an overflow, and an
image without the engine (``NOT_IN_IMAGE``), are refusals by name through ``op/notes.json`` (``RENDER_OP_RUN``), as
``tool_run.py``'s are.
"""
from __future__ import annotations

import ctypes.util
import hashlib
import importlib.util
import io
import json
import math
import os
import re
import shutil
import sys
import tarfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np

try:
    from .. import run_record as rr
except ImportError:   # run by path (``-I``): the package's module beside the worker folder
    _rr = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_rr)
    sys.modules[_rr.name] = rr
    _rr.loader.exec_module(rr)

# MuJoCo's renderer picks its GL platform when it is first imported: EGL, the headless one (verification frames), where
# this machine has libEGL (every render image does: Mesa's llvmpipe on CPU, the NVIDIA driver's on a GPU). Without it,
# MuJoCo set to EGL fails at import (its EGL binding is None), so a machine with MuJoCo and no EGL (the build queue's)
# keeps MuJoCo's default and only a call that asks for frames fails, with the renderer's own reason.
if "MUJOCO_GL" not in os.environ and ctypes.util.find_library("EGL"):
    os.environ["MUJOCO_GL"] = "egl"

OUT = Path("out")
#: The measures a call may ask for, in the order ``measures.json`` lists them.
MEASURES = ("upright", "displacement", "energy", "penetration", "contacts", "strain", "limits", "speed")
#: The measures a call gets when it names none: the cheap ones (kinematics only).
DEFAULT_MEASURES = ("upright", "displacement")
#: Measures that need ``mj_forward`` (collision and the constraint solver) at every sample.
FORWARD_MEASURES = frozenset({"energy", "penetration", "contacts"})
OVERFLOW = "PHYSICS_OVERFLOW"
NOT_IN_IMAGE = "NOT_IN_IMAGE"
#: The buffer probe: how many rows (spread over the batch) and how many steps of each MuJoCo C steps on CPU.
PROBE_ROWS = 8
PROBE_STEPS = 500
#: The floor added to the probe's largest counts, so a model that touched nothing in the probe still has room.
NCON_FLOOR, NEFC_FLOOR = 8, 32
UPRIGHT_DEG = 45.0
EVENTS_PER_ROW = 64
#: The stability report's default bounds (module docstring), each a call's to change: a joint this far past its range
#: (radians or metres, ``limit_tolerance``), a contact this deep (metres, ``penetration_tolerance``: a dropped body's
#: first impact sinks about 1.5 cm into MuJoCo's soft contact), a coordinate's velocity past this (m/s or rad/s,
#: ``explode_above``), a flex edge stretched past its rest length by this share (``strain_tolerance``).
LIMIT_TOLERANCE = 0.02    # the stock humanoid presses a knee 0.017 rad past its stop as it falls
PENETRATION_TOLERANCE = 0.02
#: What to change when a contact sank past it. MuJoCo's own contact gives way over 0.02 s, so a thing landing at v sinks
#: about v x 0.02 / e: 37 mm at 5 m/s, and past the tolerance from 2.7 m/s, a drop of 0.4 m.
STIFFER = ('contacts are too soft for that speed: add <default><geom solref="0.004 1"/></default> and a timestep of 0.002 or '
           "less, and check that nothing starts inside something else")
EXPLODE_ABOVE = 100.0
STRAIN_TOLERANCE = 0.1    # woven cloth stretches a few per cent; 10 % past rest reads as rubber
LIMITS_PER_ROW = 16
UNSTABLE_LISTED = 16
#: Verification frames: the default size, the bounds, and how many frames sit side by side in a camera's sheet.
FRAME_SIZE = (320, 240)
FRAME_SIZE_MAX = (1280, 1024)
FRAMES_MAX = 16
FRAME_CAMERAS_MAX = 4
FRAME_SHEET_COLUMNS = 4
#: The verification frames' RGB renderers (``frame_renderer``, default the first): MuJoCo's own OpenGL renderer on EGL,
#: or its Filament renderer on Vulkan (lavapipe, software), whose depth the EGL renderer still draws.
FRAME_RENDERERS = ("egl", "filament")
#: The largest sampled trace a call may hold (rows x samples x (nq + nv) x bytes): raise ``stride`` for more.
TRACE_MAX_BYTES = 1 << 30
#: The bounds a call's rows and steps keep (the builders refuse past them before any machine starts).
BATCH_ROWS_MAX, RUN_ROWS_MAX = 65_536, 256
STEPS_MAX = 100_000
#: rows x steps: about 30 s of a humanoid in deterministic mode on a G4 (1.37 M steps/s at 8,192 worlds, 8 Dec 2026),
#: and about 20 s of the humanoid in MuJoCo C on 16 cores.
BATCH_WORK_MAX, RUN_WORK_MAX = 40_000_000, 20_000_000
CACHE_KEY_FILE = "KEY"
#: The GPU image's environment file and its baked kernel caches (``images/render_gpu.sh``), and the variables that name
#: cache folders, which a call points at its own copies.
GPU_ENV = Path("/etc/render/gpu.env")
BAKED_CACHE = Path("/opt/render/cache")
CACHE_VARS = frozenset({"WARP_CACHE_PATH", "CUDA_CACHE_PATH", "JAX_COMPILATION_CACHE_DIR", "TRITON_CACHE_DIR"})
DETERMINISM = ("ALL", "NONE")
#: ``mjtJoint``: free, ball, slide, hinge. Only slide and hinge coordinates take ``qpos_noise``.
JNT_FREE, JNT_BALL, JNT_SLIDE, JNT_HINGE = 0, 1, 2, 3
NOTES: dict[str, Any] = {}


class PhysicsFailure(Exception):
    """The call cannot finish: ``OP_FAILED`` with the reason, or, with a ``code``, a refusal by that name."""

    def __init__(self, reason: str, code: str | None = None) -> None:
        super().__init__(reason)
        self.code = code


def fail(reason: str, code: str | None = None) -> None:
    raise PhysicsFailure(reason, code)


# -- rows ------------------------------------------------------------------------------------------------------

def _vector(value: Any, size: int, what: str) -> np.ndarray:
    arr = np.asarray(value, dtype=np.float64)
    if arr.shape != (size,) or not np.isfinite(arr).all():
        fail(f"{what} is a list of {size} finite numbers")
    return arr


def make_rows(params: Mapping[str, Any], facts: Mapping[str, Any], base: Mapping[str, np.ndarray],
              doc: Mapping[str, Any] | None) -> dict[str, Any]:
    """The call's rows as arrays: ``ids`` (strings), ``qpos`` (N, nq), ``qvel`` (N, nv), ``ctrl`` (N, nu), float64.

    ``doc`` is the ``rows`` input, ``{"rows": [{"id"?, "qpos"?, "qvel"?, "ctrl"?}]}``: a missing field takes the base
    state (the model's keyframe ``params.keyframe`` when named, else its default). Without it, ``params.count`` rows
    (default 1) are the base state with seeded noise: ``qpos_noise`` (normal, on slide and hinge coordinates only, so
    a free joint's quaternion stays a unit) and ``qvel_noise`` (normal, on every velocity), from ``params.seed``
    (default 0). Row 0 of generated rows always carries no noise."""
    nq, nv, nu = int(facts["nq"]), int(facts["nv"]), int(facts["nu"])
    if doc is not None:
        listed = doc.get("rows") if isinstance(doc, Mapping) else None
        if not isinstance(listed, list) or not listed:
            fail("the rows input is {\"rows\": [{\"id\", \"qpos\", \"qvel\", \"ctrl\"}, ...]} with at least one row")
        n = len(listed)
        ids, qpos, qvel, ctrl = [], np.empty((n, nq)), np.empty((n, nv)), np.empty((n, nu))
        for i, row in enumerate(listed):
            if not isinstance(row, Mapping) or set(row) - {"id", "qpos", "qvel", "ctrl"}:
                fail(f"rows[{i}] is an object of id, qpos, qvel and ctrl")
            rid = row.get("id", f"r{i}")
            if not isinstance(rid, str) or not 1 <= len(rid) <= 64:
                fail(f"rows[{i}].id is a string of 1 to 64 characters")
            ids.append(rid)
            qpos[i] = _vector(row["qpos"], nq, f"rows[{i}].qpos") if "qpos" in row else base["qpos"]
            qvel[i] = _vector(row["qvel"], nv, f"rows[{i}].qvel") if "qvel" in row else base["qvel"]
            ctrl[i] = _vector(row["ctrl"], nu, f"rows[{i}].ctrl") if "ctrl" in row else base["ctrl"]
        if len(set(ids)) != n:
            fail("every row's id is different")
        return {"ids": ids, "qpos": qpos, "qvel": qvel, "ctrl": ctrl}
    n = int(params.get("count", 1))
    rng = np.random.default_rng(int(params.get("seed", 0)))
    qpos = np.tile(np.asarray(base["qpos"], dtype=np.float64), (n, 1))
    qvel = np.tile(np.asarray(base["qvel"], dtype=np.float64), (n, 1))
    ctrl = np.tile(np.asarray(base["ctrl"], dtype=np.float64), (n, 1))
    noisy = np.asarray(facts.get("noisy_qpos", ()), dtype=np.int64)
    qpos_noise, qvel_noise = float(params.get("qpos_noise", 0.0)), float(params.get("qvel_noise", 0.0))
    if qpos_noise and noisy.size:
        qpos[:, noisy] += rng.normal(0.0, qpos_noise, (n, noisy.size))
    if qvel_noise and nv:
        qvel += rng.normal(0.0, qvel_noise, (n, nv))
    qpos[0], qvel[0] = base["qpos"], base["qvel"]
    return {"ids": [f"r{i}" for i in range(n)], "qpos": qpos, "qvel": qvel, "ctrl": ctrl}


def probe_rows(n: int, count: int = PROBE_ROWS) -> list[int]:
    """Up to ``count`` row indices spread evenly over ``n`` rows, first and last included."""
    if n <= count:
        return list(range(n))
    return sorted({round(i * (n - 1) / (count - 1)) for i in range(count)})


def size_buffers(probed_ncon: int, probed_nefc: int, margin: float, *, model_nconmax: int = 0,
                 model_njmax: int = 0, asked_nconmax: int | None = None,
                 asked_njmax: int | None = None) -> dict[str, Any]:
    """``nconmax`` and ``njmax`` a world: the call's own when it names them, else the probe's largest count times
    ``margin`` plus the floor, never under the model's own ``<size>``. ``how`` says which, for the report."""
    nconmax = asked_nconmax if asked_nconmax else max(int(math.ceil(probed_ncon * margin)) + NCON_FLOOR, model_nconmax)
    njmax = asked_njmax if asked_njmax else max(int(math.ceil(probed_nefc * margin)) + NEFC_FLOOR, model_njmax)
    return {"nconmax": int(nconmax), "njmax": int(njmax), "probe_ncon_max": int(probed_ncon),
            "probe_nefc_max": int(probed_nefc), "margin": margin,
            "how": {"nconmax": "named" if asked_nconmax else "probe", "njmax": "named" if asked_njmax else "probe"}}


def overflowed_rows(flags: Any, n: int) -> np.ndarray:
    """Which of ``n`` worlds an overflow flag array marks: per world when its first axis is the worlds, every world
    when it is one flag for the batch (or any other shape, which cannot say which)."""
    arr = np.asarray(flags)
    if arr.ndim >= 1 and arr.shape[0] == n:
        return arr.reshape(n, -1).astype(bool).any(axis=1)
    return np.full(n, bool(np.asarray(arr).astype(bool).any()))


def overflow_failure(ids: Sequence[str], rows: np.ndarray, sizes: Mapping[str, Any]) -> PhysicsFailure:
    named = [ids[i] for i in np.flatnonzero(rows)[:10]]
    return PhysicsFailure(
        f"{int(rows.sum())} of {len(ids)} rows overflowed their contact or constraint buffer (nconmax "
        f"{sizes['nconmax']}, njmax {sizes['njmax']} a world; rows {', '.join(named)}"
        f"{' and more' if rows.sum() > len(named) else ''}): dropped contacts make the result wrong and not "
        "reproducible, so none is returned. Raise buffer_margin, or name nconmax and njmax.", OVERFLOW)


# -- the kernel cache --------------------------------------------------------------------------------------------

def structure_hash(model: Any) -> str:
    """sha256 over the model's integer sizes and integer arrays, by attribute name, and its option's integers: what
    decides which kernels Warp compiles. Floats (masses, sizes, gains, the timestep) stay out, so changing one keeps
    the hash, and an added body, joint or geom changes it."""
    digest = hashlib.sha256()
    for owner, prefix in ((model, ""), (getattr(model, "opt", None), "opt.")):
        if owner is None:
            continue
        for name in sorted(n for n in dir(owner) if not n.startswith("_")):
            try:
                value = getattr(owner, name)
            except Exception:   # noqa: BLE001 - a property MuJoCo will not read here is not structure
                continue
            if callable(value) or isinstance(value, bool):
                continue
            if isinstance(value, (int, np.integer)):
                digest.update(f"{prefix}{name}={int(value)};".encode())
            elif isinstance(value, np.ndarray) and np.issubdtype(value.dtype, np.integer):
                digest.update(f"{prefix}{name}:{value.shape}:".encode())
                digest.update(np.ascontiguousarray(value, dtype=np.int64).tobytes())
    return digest.hexdigest()


def cache_key(structure: str, arch: str, warp_version: str, mjw_version: str, determinism: str) -> str:
    return hashlib.sha256(json.dumps([structure, arch, warp_version, mjw_version, determinism]).encode()).hexdigest()


def restore_cache(archive: Path | None, cache_dir: Path, key: str) -> dict[str, Any]:
    """Unpacks ``archive`` into ``cache_dir`` when its ``KEY`` is ``key``; only plain files and folders under it."""
    if archive is None:
        return {"restored": False, "reason": "no kernel_cache input"}
    try:
        with tarfile.open(archive) as tar:
            member = tar.getmember(CACHE_KEY_FILE)
            stream = tar.extractfile(member)
            found = stream.read().decode().strip() if stream else ""
            if found != key:
                return {"restored": False, "reason": "the cache was made for another model structure, GPU, Warp "
                        "version or determinism mode", "found_key": found[:64]}
            members = [m for m in tar.getmembers() if m.isfile() or m.isdir()]
            for m in members:
                target = (cache_dir / m.name).resolve()
                if m.name.startswith("/") or ".." in Path(m.name).parts or not target.is_relative_to(cache_dir.resolve()):
                    return {"restored": False, "reason": f"the cache names a path outside itself: {m.name[:80]}"}
            for m in members:   # a seeded file is a hard link to the image's: replace it, never write through it
                target = cache_dir / m.name
                if m.isfile() and (target.is_file() or target.is_symlink()):
                    target.unlink()
            tar.extractall(cache_dir, members=members, filter="data")
    except (OSError, KeyError, tarfile.TarError, UnicodeDecodeError) as e:
        return {"restored": False, "reason": f"the cache is not a readable tar with a KEY: {type(e).__name__}"}
    return {"restored": True, "files": sum(1 for p in cache_dir.rglob("*") if p.is_file())}


def cache_files(kernel_dir: Path) -> set[str]:
    """The files in a kernel cache, relative to it, the ``KEY`` aside."""
    if not kernel_dir.is_dir():
        return set()
    return {p.relative_to(kernel_dir).as_posix() for p in kernel_dir.rglob("*")
            if p.is_file() and not p.is_symlink() and p.name != CACHE_KEY_FILE}


def save_cache(kernel_dir: Path, out: Path, key: str, files: Iterable[str]) -> int:
    """``files`` of ``kernel_dir`` (what this call compiled) and a ``KEY`` as an uncompressed tar at ``out``, entries
    sorted and stamped 0; its bytes. The image's baked kernels and a restored cache stay out: the next call has them."""
    with tarfile.open(out, "w", format=tarfile.PAX_FORMAT) as tar:
        def add(name: str, data: bytes) -> None:
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(data), 0o644
            tar.addfile(info, io.BytesIO(data))
        add(CACHE_KEY_FILE, (key + "\n").encode())
        for name in sorted(files):
            add(name, (kernel_dir / name).read_bytes())
    return out.stat().st_size


def read_env_file(path: Path) -> dict[str, str]:
    """``KEY=VALUE`` lines of an env file (``export`` and quotes allowed, ``#`` comments); {} when it is absent."""
    found: dict[str, str] = {}
    try:
        lines = path.read_text().splitlines()
    except OSError:
        return found
    for line in lines:
        line = line.strip().removeprefix("export ").strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        found[key.strip()] = value.strip().strip("'\"")
    return found


def _link_tree(source: Path, target: Path) -> int:
    """``source``'s files hard-linked (copied across file systems) under ``target``; how many."""
    target.mkdir(parents=True, exist_ok=True)
    if not source.is_dir():
        return 0
    count = 0
    for path in source.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        dest = target / path.relative_to(source)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            try:
                os.link(path, dest)
            except OSError:
                shutil.copy2(path, dest)
            count += 1
    return count


def kernel_dirs(env: dict[str, str], scratch: Path, gpu_env: Path = GPU_ENV, baked: Path = BAKED_CACHE
                ) -> tuple[Path, Path, dict[str, Any]]:
    """The Warp and CUDA cache folders of a GPU call, set in ``env`` before Warp starts. Under the pool supervisor
    ``WARP_CACHE_PATH`` already names the tenant's own hard-linked copy of the image's baked caches, and it is used as
    it is. Otherwise the image's ``gpu.env`` is read (its other variables join ``env`` where unset) and the baked
    caches (its ``WARP_CACHE_PATH`` and ``CUDA_CACHE_PATH``, else ``/opt/render/cache/{warp,cuda}``, kernels for
    sm_89 and sm_120) are hard-linked into the call's own folders, so a call writes nothing into the image's."""
    if env.get("WARP_CACHE_PATH"):
        warp = Path(env["WARP_CACHE_PATH"])
        cuda = Path(env.get("CUDA_CACHE_PATH") or scratch / "cuda")
        env["CUDA_CACHE_PATH"] = str(cuda)
        warp.mkdir(parents=True, exist_ok=True)
        cuda.mkdir(parents=True, exist_ok=True)
        return warp, cuda, {"seed": "tenant", "path": str(warp)}
    image = read_env_file(gpu_env)
    for key, value in image.items():
        if key not in CACHE_VARS:
            env.setdefault(key, value)
    warp, cuda = scratch / "warp", scratch / "cuda"
    linked = _link_tree(Path(image.get("WARP_CACHE_PATH") or baked / "warp"), warp)
    _link_tree(Path(image.get("CUDA_CACHE_PATH") or baked / "cuda"), cuda)
    env["WARP_CACHE_PATH"], env["CUDA_CACHE_PATH"] = str(warp), str(cuda)
    return warp, cuda, {"seed": "image" if linked else "none", "baked_files": linked}


# -- measures ----------------------------------------------------------------------------------------------------

def limit_overshoot(qpos: np.ndarray, joints: Sequence[tuple[str, int, float, float]]) -> np.ndarray:
    """How far past its range each limited joint is at every sample, [row, sample, joint] (0 inside it, NaN where the
    state is not finite). ``joints``: (name, qpos address, lower, upper). Pure NumPy."""
    if not joints:
        return np.zeros(qpos.shape[:2] + (0,))
    adr = np.asarray([j[1] for j in joints], dtype=np.int64)
    lo, hi = np.asarray([j[2] for j in joints]), np.asarray([j[3] for j in joints])
    q = qpos[:, :, adr]
    with np.errstate(invalid="ignore"):
        return np.maximum(np.maximum(lo - q, q - hi), 0.0)


def reduce_measures(names: Sequence[str], t: np.ndarray, facts: Mapping[str, np.ndarray], *,
                    fallen_below: float | None, events: Sequence[Sequence[Mapping[str, Any]]] | None = None,
                    limit_names: Sequence[str] = (), explode_above: float = EXPLODE_ABOVE,
                    limit_tolerance: float = LIMIT_TOLERANCE) -> list[dict[str, Any]]:
    """Per row, the asked measures from per-sample facts (each [row, sample]): ``height``, ``tilt_deg``, ``com``
    (x, y, z), ``energy``, ``min_dist`` (the most negative contact distance, 0 for none), ``limit_over`` ([row,
    sample, joint], ``limit_overshoot``, its joints named by ``limit_names``) and ``qvel`` ([row, sample, coordinate]).
    Pure NumPy."""
    n = next(iter(facts.values())).shape[0] if facts else len(events or ())
    rows: list[dict[str, Any]] = [{} for _ in range(n)]
    for i, row in enumerate(rows):
        if "upright" in names:
            h, tilt = facts["height"][i], facts["tilt_deg"][i]
            line = fallen_below if fallen_below is not None else 0.5 * float(h[0])
            fallen = bool(h[-1] < line) if np.isfinite(h[-1]) else True
            row.update(height_start=_f(h[0]), height_final=_f(h[-1]), height_min=_f(np.nanmin(h)),
                       tilt_final_deg=_f(tilt[-1]), fallen_below=_f(line), fallen=fallen,
                       upright=bool(not fallen and np.isfinite(tilt[-1]) and tilt[-1] <= UPRIGHT_DEG))
        if "displacement" in names:
            com = facts["com"][i]
            moved = com[-1] - com[0]
            row.update(displacement=[_f(v) for v in moved], horizontal_m=_f(np.hypot(moved[0], moved[1])),
                       path_m=_f(np.linalg.norm(np.diff(com, axis=0), axis=1).sum()))
        if "energy" in names:
            e = facts["energy"][i]
            scale = max(abs(float(e[0])), 1e-9)
            row.update(energy_start=_f(e[0]), energy_final=_f(e[-1]), energy_drift=_f((e[-1] - e[0]) / scale),
                       energy_max_deviation=_f(np.nanmax(np.abs(e - e[0])) / scale))
        if "penetration" in names:
            depth = np.maximum(0.0, -facts["min_dist"][i])
            k = int(np.nanargmax(depth)) if depth.size and np.isfinite(depth).any() else 0
            row.update(penetration_max_m=_f(depth[k] if depth.size else 0.0), penetration_t=_f(t[k] if depth.size else 0.0))
        if "strain" in names:
            peak = facts["strain_max"][i]
            row.update(strain_max=_f(np.nanmax(peak)) if peak.size else None,
                       strain_final_p95=_f(facts["strain_p95"][i][-1]) if peak.size else None)
        if "limits" in names:
            over = facts["limit_over"][i]
            worst = np.nan_to_num(over, nan=0.0)
            peak = worst.max(axis=0) if worst.size else np.zeros(0)
            if peak.size and peak.max() > 0:
                j = int(peak.argmax())
                k = int(worst[:, j].argmax())
                row.update(limit_violation_max=_f(peak[j]), limit_joint=limit_names[j], limit_t=_f(t[k]))
            else:
                row.update(limit_violation_max=0.0, limit_joint=None, limit_t=None)
            past = [j for j in np.argsort(-peak, kind="stable") if peak[j] > limit_tolerance]
            row.update(limits_checked=len(limit_names), limit_violations=[
                {"joint": limit_names[j], "past_m_or_rad": _f(peak[j]), "t": _f(t[int(worst[:, j].argmax())])}
                for j in past[:LIMITS_PER_ROW]], limit_violations_dropped=max(0, len(past) - LIMITS_PER_ROW))
        if "speed" in names:
            v = np.abs(facts["qvel"][i])
            finite = bool(np.isfinite(v).all())
            per = np.nanmax(v, axis=1) if v.shape[1] else np.zeros(len(t))
            k = int(np.nanargmax(per)) if np.isfinite(per).any() else 0
            top = float(per[k]) if per.size else 0.0
            row.update(qvel_max=_f(top), qvel_max_t=_f(t[k]) if per.size else None,
                       exploded=bool(not finite or top > explode_above), explode_above=_f(explode_above))
        if "contacts" in names and events is not None:
            kept = list(events[i])[:EVENTS_PER_ROW]
            row.update(contact_events=kept, contact_events_dropped=max(0, len(events[i]) - len(kept)))
    return rows


def stability(names: Sequence[str], ids: Sequence[str], rows: Sequence[Mapping[str, Any]], diverged: np.ndarray,
              params: Mapping[str, Any]) -> dict[str, Any]:
    """``report.json``'s ``stability`` (module docstring): each row read against the measures the call asked for."""
    tolerance = float(params.get("penetration_tolerance", PENETRATION_TOLERANCE))
    strain_tolerance = float(params.get("strain_tolerance", STRAIN_TOLERANCE))
    unstable, worst = [], {}
    for i, (rid, row) in enumerate(zip(ids, rows)):
        why = []
        if bool(diverged[i]):
            why.append("diverged")
        if "speed" in names and row.get("exploded"):
            why.append(f"exploded: qvel {row.get('qvel_max')}")
        if "limits" in names and row.get("limit_violations"):
            why.append(f"joint {row['limit_violations'][0]['joint']} past its limit by "
                       f"{row['limit_violations'][0]['past_m_or_rad']}")
        if "penetration" in names and (row.get("penetration_max_m") or 0.0) > tolerance:
            why.append(f"penetration {row['penetration_max_m']} m; {STIFFER}")
        if "strain" in names and (row.get("strain_max") or 0.0) > strain_tolerance:
            why.append(f"stretched: strain {row['strain_max']} past {strain_tolerance}")
        if why:
            unstable.append({"id": rid, "why": why})
        for key in ("penetration_max_m", "limit_violation_max", "qvel_max", "strain_max"):
            if isinstance(row.get(key), float):
                worst[key] = max(worst.get(key, 0.0), row[key])
        if isinstance(row.get("energy_drift"), float):
            worst["energy_drift_abs"] = max(worst.get("energy_drift_abs", 0.0), abs(row["energy_drift"]))
    return {"judged": [m for m in ("limits", "speed", "penetration", "strain") if m in names] + ["diverged"],
            "rows": len(ids), "stable_rows": len(ids) - len(unstable), "unstable": unstable[:UNSTABLE_LISTED],
            "unstable_dropped": max(0, len(unstable) - UNSTABLE_LISTED), "worst": worst,
            "tolerances": {"limit": float(params.get("limit_tolerance", LIMIT_TOLERANCE)), "penetration_m": tolerance,
                           "explode_above": float(params.get("explode_above", EXPLODE_ABOVE)), "strain": strain_tolerance}}


#: The op a run's own ``metrics.json`` names: the stability judgement ``physics.measure`` makes, so a rubric row
#: ``{op: "physics.measure"}`` ranks a ``physics.run`` take and a later ``physics.measure`` alike.
JUDGE_OP = "physics.measure"


def stability_metrics(names: Sequence[str], rows: Sequence[Mapping[str, Any]], stab: Mapping[str, Any],
                      inputs: Mapping[str, str]) -> dict[str, Any]:
    """``out/metrics.json``: the stability report as a ``studio.report.v1`` envelope, so ``world_compare`` ranks
    physics takes. ``P01`` (blocker): every row stable. Its quality is how far inside its tolerances the worst row sat
    (penetration, speed, limits, strain, each as 1 minus worst over tolerance, the mean of those judged), so of two stable
    takes the steadier ranks first. ``P02`` (warning, only when ``upright`` was measured): no row fell; its quality is
    the share of rows still upright. ``P03`` (blocker, only when ``strain`` was measured): the worst flex edge stretched
at most ``strain_tolerance`` past rest, its value the stretch, so of two stretched cloths the tighter is nearer. Energy drift stays reported, never judged (module docstring). Pure."""
    n, stable, worst, tol = stab["rows"], stab["stable_rows"], stab["worst"], stab["tolerances"]
    margins, over = [], []
    for measure, key, limit in (("penetration", "penetration_max_m", tol["penetration_m"]),
                                ("speed", "qvel_max", tol["explode_above"]),
                                ("limits", "limit_violation_max", tol["limit"]),
                                ("strain", "strain_max", tol.get("strain", STRAIN_TOLERANCE))):
        if measure in names and limit > 0:
            value = float(worst.get(key, 0.0))
            margins.append(min(1.0, max(0.0, 1.0 - value / limit)))
            if value > limit:   # which measure broke, so the next take knows what to change
                over.append(f"{measure} {value:.4g} over {limit:.4g}")
    why = f"{n - stable} of {n} rows unstable" + (f": worst {', '.join(over)}" if over else "")
    if any(o.startswith("penetration") for o in over):
        why += f"; {STIFFER}"
    checks = [rr.check("P01", "blocker", "pass" if stable == n else "fail", stable, n, tool="mujoco",
                       reason=None if stable == n else why)]
    quality = {"P01": round(sum(margins) / len(margins), 4) if margins else 1.0}
    if "upright" in names:
        fallen = int(sum(bool(r.get("fallen")) for r in rows))
        checks.append(rr.check("P02", "warning", "pass" if not fallen else "fail", n - fallen, n, tool="mujoco"))
        quality["P02"] = round((n - fallen) / n, 4) if n else 0.0
    if "strain" in names:   # the worst stretch as its own blocker, so compare sees a cloth stretched less as nearer
        limit, most = tol.get("strain", STRAIN_TOLERANCE), float(worst.get("strain_max", 0.0))
        checks.append(rr.check("P03", "blocker", "pass" if most <= limit else "fail", round(most, 6), limit, tool="mujoco",
                               reason=None if most <= limit else f"a flex edge stretched {most:.3g} past its rest length"))
        quality["P03"] = round(min(1.0, max(0.0, 1.0 - most / limit)), 4) if limit > 0 else 1.0
    return rr.metrics_doc(JUDGE_OP, inputs=inputs, thresholds=dict(tol), checks=checks,
                          code_digest=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), quality=quality,
                          extra={"stable_rows": stable, "rows": n})


def contact_side(names: Mapping[str, Sequence[str]], geom_body: Sequence[int], geom: Any, flex: Any) -> tuple[str, str]:
    """(body, geom) names of one side of a contact. A cloth or soft body touches with no geom: MuJoCo gives geom -1 and the
    flex's id, and the flex's own name stands for both. Pure."""
    if int(geom) < 0:
        return (names["flex"][int(flex)],) * 2
    return names["body"][int(geom_body[int(geom)])], names["geom"][int(geom)]


def contact_onsets(t: np.ndarray, samples: Sequence[Mapping[tuple[str, str, str, str], Mapping[str, Any]]],
                   timestep: float) -> list[dict[str, Any]]:
    """One row's contact events: a pair (body1, body2, geom1, geom2) in contact at a sample and not at the one before.
    ``samples[k]`` maps each touching pair to ``{force_n, pos}``. Pure."""
    events, before = [], set()
    for k, now in enumerate(samples):
        for pair in sorted(set(now) - before):
            seen = now[pair]
            force = float(seen.get("force_n", 0.0))
            events.append({"t": _f(t[k]), "body1": pair[0], "body2": pair[1], "geom1": pair[2], "geom2": pair[3],
                           "force_n": _f(force), "impulse_ns": _f(force * timestep),
                           "pos": [_f(v) for v in seen.get("pos", (0.0, 0.0, 0.0))]})
        before = set(now)
    return events


def _f(value: Any) -> float | None:
    """A JSON number, rounded to 7 significant digits; None for a non-finite one."""
    v = float(value)
    return float(f"{v:.7g}") if math.isfinite(v) else None


# -- outputs -----------------------------------------------------------------------------------------------------

def arrays_hash(arrays: Mapping[str, np.ndarray]) -> hashlib._Hash:
    digest = hashlib.sha256()
    for name in sorted(arrays):
        arr = np.ascontiguousarray(arrays[name])
        digest.update(f"{name}|{arr.dtype.str}|{arr.shape}|".encode())
        digest.update(arr.tobytes())
    return digest


def state_hash(final_qpos: np.ndarray, final_qvel: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(final_qpos).tobytes() + np.ascontiguousarray(final_qvel).tobytes()).hexdigest()


def measures_bytes(names: Sequence[str], ids: Sequence[str], rows: Sequence[Mapping[str, Any]]) -> bytes:
    doc = {"measures": list(names), "rows": [{"id": rid, **row} for rid, row in zip(ids, rows)]}
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def write_trace(arrays: Mapping[str, np.ndarray], out: Path) -> None:
    buffer = io.BytesIO()
    np.savez(buffer, **arrays)
    out.write_bytes(buffer.getvalue())


def read_trace(path: Path) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=False) as z:
        found = {name: z[name] for name in z.files}
    need = {"row_id", "t", "qpos", "qvel"}
    if not need <= set(found):
        fail(f"the trace is a physics.batch or physics.run rows.npz with {', '.join(sorted(need))}")
    return found


# -- the engines -------------------------------------------------------------------------------------------------

#: Keys of the report that change between two runs of the same state: the verb returns them (the call's log) and
#: leaves them out of ``out/report.json``, so the same version rendered twice files the same bytes.
VOLATILE = ("timings",)


def flex_edges(model: Any) -> tuple[np.ndarray, np.ndarray]:
    """Every flex edge as global vertex pairs [edge, 2] (``flexvert_xpos`` rows) and its rest length."""
    pairs = [np.asarray(model.flex_edge[int(model.flex_edgeadr[f]):int(model.flex_edgeadr[f]) + int(model.flex_edgenum[f])])
             + int(model.flex_vertadr[f]) for f in range(int(model.nflex))]
    edges = np.concatenate(pairs).astype(np.int64) if pairs else np.zeros((0, 2), dtype=np.int64)
    rest = np.maximum(np.asarray(model.flexedge_length0, dtype=np.float64)[: len(edges)], 1e-12)
    return edges, rest


def _sim_cache() -> Any:
    try:
        from . import sim_cache  # noqa: PLC0415 - the package's module in tests and the engine
    except ImportError:          # run by path (``-I``): the sibling file
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sim_cache  # noqa: PLC0415
    return sim_cache


class MujocoC:
    """MuJoCo C through its Python bindings: loading, the probe, ``physics.run``'s stepping and every measure."""

    name = "mujoco"

    def __init__(self) -> None:
        try:
            import mujoco  # noqa: PLC0415 - only a physics call imports it
        except ImportError:
            fail("this image has no MuJoCo (the mujoco Python package)", NOT_IN_IMAGE)
        self.mj = mujoco

    def versions(self) -> dict[str, Any]:
        return {"mujoco": self.mj.__version__, "numpy": np.__version__}

    def load(self, path: str) -> tuple[Any, dict[str, Any]]:
        try:
            model = self.mj.MjModel.from_xml_path(path)
        except Exception as e:   # noqa: BLE001 - the compiler's own message is the reason
            fail(f"the model did not compile: {str(e)[:300]}")
        noisy = [int(model.jnt_qposadr[j]) for j in range(model.njnt) if int(model.jnt_type[j]) in (JNT_SLIDE, JNT_HINGE)]
        return model, {"nq": model.nq, "nv": model.nv, "nu": model.nu, "nbody": model.nbody, "timestep": float(model.opt.timestep),
                       "nkey": model.nkey, "noisy_qpos": noisy, "model_nconmax": max(0, int(getattr(model, "nconmax", 0) or 0)),
                       "model_njmax": max(0, int(getattr(model, "njmax", 0) or 0))}

    def base(self, model: Any, keyframe: int | None) -> dict[str, np.ndarray]:
        data = self.mj.MjData(model)
        if keyframe is not None:
            if not 0 <= keyframe < model.nkey:
                fail(f"params.keyframe {keyframe}: the model has {model.nkey} keyframes")
            self.mj.mj_resetDataKeyframe(model, data, keyframe)
        return {"qpos": data.qpos.copy(), "qvel": data.qvel.copy(), "ctrl": data.ctrl.copy()}

    def _data(self, model: Any, rows: Mapping[str, Any], i: int) -> Any:
        data = self.mj.MjData(model)
        data.qpos[:], data.qvel[:], data.ctrl[:] = rows["qpos"][i], rows["qvel"][i], rows["ctrl"][i]
        return data

    def _full(self, data: Any) -> bool:
        warn = self.mj.mjtWarning
        return any(data.warning[w].number > 0 for w in (warn.mjWARN_CONTACTFULL, warn.mjWARN_CNSTRFULL))

    def _reset(self, data: Any) -> bool:
        """MuJoCo C reset the row itself: its position, velocity or acceleration stopped being finite or bounded
        (``mjWARN_BADQPOS``, ``BADQVEL``, ``BADQACC``), so its later samples restart from the model's initial state
        and look calm. Such a row is ``diverged``."""
        warn = self.mj.mjtWarning
        return any(data.warning[w].number > 0 for w in (warn.mjWARN_BADQPOS, warn.mjWARN_BADQVEL, warn.mjWARN_BADQACC))

    def probe(self, model: Any, rows: Mapping[str, Any], steps: int) -> tuple[int, int]:
        """The largest contact and constraint-row counts the probe rows reach in ``steps`` steps."""
        ncon = nefc = 0
        for i in probe_rows(len(rows["ids"])):
            data = self._data(model, rows, i)
            for _ in range(min(steps, PROBE_STEPS)):
                self.mj.mj_step(model, data)
                ncon, nefc = max(ncon, int(data.ncon)), max(nefc, int(data.nefc))
                if not np.isfinite(data.qpos).all():
                    break
        return ncon, nefc

    def step_rows(self, model: Any, rows: Mapping[str, Any], steps: int, stride: int, *, policy: Any = None,
                  act_every: int = 1, **_: Any) -> dict[str, Any]:
        n, nsample = len(rows["ids"]), steps // stride + 1
        qpos = np.zeros((n, nsample, model.nq))
        qvel = np.zeros((n, nsample, model.nv))
        full, reset = np.zeros(n, dtype=bool), np.zeros(n, dtype=bool)

        def one(i: int) -> None:
            data = self._data(model, rows, i)
            qpos[i, 0], qvel[i, 0] = data.qpos, data.qvel
            for step in range(1, steps + 1):
                if policy is not None and (step - 1) % act_every == 0:
                    data.ctrl[:] = policy(data.qpos[None], data.qvel[None])[0]
                self.mj.mj_step(model, data)
                if step % stride == 0:
                    qpos[i, step // stride], qvel[i, step // stride] = data.qpos, data.qvel
            full[i], reset[i] = self._full(data), self._reset(data)

        with ThreadPoolExecutor(max_workers=min(n, os.cpu_count() or 1)) as pool:
            list(pool.map(one, range(n)))
        return {"qpos": qpos, "qvel": qvel, "final_qpos": qpos[:, -1].copy(), "final_qvel": qvel[:, -1].copy(),
                "overflow": full, "reset": reset, "device": {"cpu_threads": os.cpu_count()}}

    def body_id(self, model: Any, name: str | None) -> int:
        if name:
            found = self.mj.mj_name2id(model, self.mj.mjtObj.mjOBJ_BODY, name)
            if found < 0:
                fail(f"params.body {name}: the model has no body of that name")
            return int(found)
        free = [int(model.jnt_bodyid[j]) for j in range(model.njnt) if int(model.jnt_type[j]) == JNT_FREE]
        return free[0] if free else min(1, model.nbody - 1)

    def facts(self, model: Any, qpos: np.ndarray, qvel: np.ndarray, names: Sequence[str], body: int
              ) -> tuple[dict[str, np.ndarray], list[list[dict]]]:
        """Per-sample facts of every row ([row, sample]) and each row's per-sample contact pairs, by replaying each
        sampled state; threads over rows, one ``MjData`` each."""
        n, nsample = qpos.shape[:2]
        forward = bool(FORWARD_MEASURES & set(names))
        if "energy" in names:
            model.opt.enableflags |= int(self.mj.mjtEnableBit.mjENBL_ENERGY)
        out = {"height": np.zeros((n, nsample)), "tilt_deg": np.zeros((n, nsample)), "com": np.zeros((n, nsample, 3)),
               "energy": np.zeros((n, nsample)), "min_dist": np.zeros((n, nsample)),
               "strain_max": np.zeros((n, nsample)), "strain_p95": np.zeros((n, nsample))}
        pairs: list[list[dict]] = [[] for _ in range(n)]
        names_of = self._names(model)
        edges, rest = flex_edges(model) if "strain" in names else (None, None)

        def one(i: int) -> None:
            data = self.mj.MjData(model)
            for k in range(nsample):
                data.qpos[:], data.qvel[:] = qpos[i, k], qvel[i, k]
                if not np.isfinite(data.qpos).all() or not np.isfinite(data.qvel).all():
                    for key in out:
                        out[key][i, k] = np.nan
                    pairs[i].append({})
                    continue
                if forward:
                    self.mj.mj_forward(model, data)
                else:
                    self.mj.mj_kinematics(model, data)
                    self.mj.mj_comPos(model, data)
                com = data.subtree_com[body]
                out["com"][i, k], out["height"][i, k] = com, com[2]
                out["tilt_deg"][i, k] = math.degrees(math.acos(max(-1.0, min(1.0, float(data.xmat[body][8])))))
                out["energy"][i, k] = float(data.energy[0] + data.energy[1]) if "energy" in names else 0.0
                if edges is not None and len(edges):
                    if not forward:
                        self.mj.mj_flex(model, data)
                    xyz = data.flexvert_xpos
                    stretch = np.linalg.norm(xyz[edges[:, 0]] - xyz[edges[:, 1]], axis=1) / rest - 1.0
                    out["strain_max"][i, k] = float(stretch.max())
                    out["strain_p95"][i, k] = float(np.percentile(np.abs(stretch), 95))
                touching: dict[tuple[str, str, str, str], dict[str, Any]] = {}
                deepest = 0.0
                if forward:
                    force = np.zeros(6)
                    for c in range(int(data.ncon)):
                        contact = data.contact[c]
                        deepest = min(deepest, float(contact.dist))
                        if "contacts" in names and contact.dist <= 0:
                            self.mj.mj_contactForce(model, data, c, force)
                            sides = [contact_side(names_of, model.geom_bodyid, contact.geom[s], contact.flex[s]) for s in (0, 1)]
                            key = (sides[0][0], sides[1][0], sides[0][1], sides[1][1])
                            touching[key] = {"force_n": float(force[0]), "pos": [float(v) for v in contact.pos]}
                out["min_dist"][i, k] = deepest
                pairs[i].append(touching)

        with ThreadPoolExecutor(max_workers=min(n, os.cpu_count() or 1)) as pool:
            list(pool.map(one, range(n)))
        return out, pairs

    def export(self, model: Any, t: np.ndarray, qpos: np.ndarray, folder: Path) -> list[dict[str, Any]]:
        """One row's caches (``qpos`` [sample, nq]): each flex's rest mesh and point cache and the free bodies'
        tracks, by replaying each sample's kinematics."""
        SC = _sim_cache()
        folder.mkdir(parents=True, exist_ok=True)
        data = self.mj.MjData(model)
        nsample = qpos.shape[0]
        fps = 1.0 / float(t[1] - t[0]) if len(t) > 1 and t[1] > t[0] else 1.0 / float(model.opt.timestep)
        verts = np.zeros((nsample, int(model.nflexvert), 3))
        free = [int(model.jnt_bodyid[j]) for j in range(model.njnt) if int(model.jnt_type[j]) == JNT_FREE]
        pos, quat = np.zeros((nsample, len(free), 3)), np.zeros((nsample, len(free), 4))
        for k in range(nsample):
            if not np.isfinite(qpos[k]).all():
                fail(f"export_row's sample {k} is not finite: export a row that did not diverge")
            data.qpos[:] = qpos[k]
            self.mj.mj_kinematics(model, data)
            if model.nflex:
                self.mj.mj_flex(model, data)
                verts[k] = data.flexvert_xpos
            pos[k], quat[k] = data.xpos[free], data.xquat[free]
        written = []
        names = self._names(model)
        obj = self.mj.mjtObj
        for f in range(int(model.nflex)):
            name = self.mj.mj_id2name(model, obj.mjOBJ_FLEX, f) or f"flex{f}"
            adr, num, dim = int(model.flex_vertadr[f]), int(model.flex_vertnum[f]), int(model.flex_dim[f])
            elems = np.asarray(model.flex_elem[int(model.flex_elemdataadr[f]):
                                               int(model.flex_elemdataadr[f]) + int(model.flex_elemnum[f]) * (dim + 1)])
            elems = elems.reshape(-1, dim + 1)
            SC.write_obj(folder / f"{name}.obj", verts[0, adr:adr + num], name=name,
                         faces=elems.tolist() if dim == 2 else (), lines=elems.tolist() if dim == 1 else ())
            SC.write_pc2(folder / f"{name}.pc2", verts[:, adr:adr + num], step=1.0)
            written += [f"{name}.obj", f"{name}.pc2"]
        if free:
            doc = SC.tracks_doc(fps, {names["body"][b]: {"pos": pos[:, i], "quat": quat[:, i]} for i, b in enumerate(free)})
            SC.write_tracks(folder / "tracks.json", doc)
            written.append("tracks.json")
        return [{"path": f"out/cache/{n}", "sha256": _sha(folder / n)} for n in written]

    def limited_joints(self, model: Any) -> list[tuple[str, int, float, float]]:
        """Every hinge and slide joint with a range: (name, qpos address, lower, upper)."""
        obj = self.mj.mjtObj
        return [(self.mj.mj_id2name(model, obj.mjOBJ_JOINT, j) or f"joint{j}", int(model.jnt_qposadr[j]),
                 float(model.jnt_range[j][0]), float(model.jnt_range[j][1]))
                for j in range(model.njnt)
                if int(model.jnt_type[j]) in (JNT_SLIDE, JNT_HINGE) and bool(model.jnt_limited[j])]

    def frames(self, model: Any, qpos: np.ndarray, qvel: np.ndarray, samples: Sequence[int], cameras: Sequence[str],
               size: tuple[int, int], renderer_name: str = FRAME_RENDERERS[0]) -> dict[str, Any]:
        """RGB and depth of each sample (``qpos``/``qvel`` [sample, coordinate]) from each camera through MuJoCo's
        offscreen renderer (the RGB through Filament when ``renderer_name`` is ``filament``), and each camera's pose at
        each: ``{names, fovy, rgb [camera, frame, h, w, 3], depth [camera, frame, h, w], poses [camera][frame] = (pos,
        xmat)}``."""
        mj, obj = self.mj, self.mj.mjtObj
        width, height = size
        if cameras:
            ids = []
            for name in cameras:
                found = mj.mj_name2id(model, obj.mjOBJ_CAMERA, name)
                if found < 0:
                    fail(f"params.cameras names {name}: the model has no camera of that name")
                ids.append(int(found))
        else:
            ids = list(range(min(int(model.ncam), FRAME_CAMERAS_MAX))) or [-1]
        names = []
        for cid in ids:
            own = mj.mj_id2name(model, obj.mjOBJ_CAMERA, cid) if cid >= 0 else "free"
            name = own if own and FRAME_NAME.fullmatch(own) and own not in names else f"camera{cid}"
            names.append(name)
        glob = model.vis.global_
        renderer = self._renderer(model, width, height)
        filament = self._filament(model, width, height) if renderer_name == "filament" else None
        rgb = np.zeros((len(ids), len(samples), height, width, 3), dtype=np.uint8)
        depth = np.zeros((len(ids), len(samples), height, width), dtype=np.float32)
        poses: list[list[tuple[list[float], list[list[float]]]]] = [[] for _ in ids]
        data = mj.MjData(model)
        try:
            for k, sample in enumerate(samples):
                if not (np.isfinite(qpos[sample]).all() and np.isfinite(qvel[sample]).all()):
                    fail(f"sample {sample} of the frames' row is not finite: render a row that did not diverge")
                data.qpos[:], data.qvel[:] = qpos[sample], qvel[sample]
                mj.mj_forward(model, data)
                if filament is not None:
                    filament.update(data)
                for c, cid in enumerate(ids):
                    renderer.update_scene(data, camera=cid)
                    rgb[c, k] = renderer.render() if filament is None else filament.render(data, cid)
                    renderer.enable_depth_rendering()
                    renderer.update_scene(data, camera=cid)
                    depth[c, k] = renderer.render()
                    renderer.disable_depth_rendering()
                    if cid >= 0:
                        pos, xmat = np.asarray(data.cam_xpos[cid]), np.asarray(data.cam_xmat[cid]).reshape(3, 3)
                    else:   # the free camera: the scene's two eyes' middle, its axes from forward and up
                        eyes = renderer.scene.camera
                        pos = (np.asarray(eyes[0].pos) + np.asarray(eyes[1].pos)) / 2
                        z, y = -np.asarray(eyes[0].forward, dtype=np.float64), np.asarray(eyes[0].up, dtype=np.float64)
                        xmat = np.stack([np.cross(y, z), y, z], axis=1)
                    poses[c].append(([_f(v) for v in pos], [[_f(v) for v in r] for r in xmat]))
        finally:
            renderer.disable_depth_rendering()
        fovy = [float(model.cam_fovy[cid]) if cid >= 0 else float(glob.fovy) for cid in ids]
        return {"names": names, "fovy": fovy, "rgb": rgb, "depth": depth, "poses": poses}

    def _renderer(self, model: Any, width: int, height: int) -> Any:
        """The offscreen renderer of ``model`` at this size, kept for the next frames of the same model and size (a
        ``physics.control`` session renders a frame a call; making the EGL context is most of a frame's 0.3 s)."""
        held = getattr(self, "_held_renderer", None)
        if held is not None and held[0] is model and held[1:3] == (width, height):
            return held[3]
        if held is not None:
            held[3].close()
            self._held_renderer = None
        glob = model.vis.global_
        glob.offwidth, glob.offheight = max(int(glob.offwidth), width), max(int(glob.offheight), height)
        try:
            renderer = self.mj.Renderer(model, height, width)
        except Exception as e:  # noqa: BLE001 - no GL platform here; the renderer's own message is the reason
            fail(f"this machine has no offscreen renderer for the frames (MUJOCO_GL={os.environ.get('MUJOCO_GL')}): "
                 f"{str(e)[:300]}")
        self._held_renderer = (model, width, height, renderer)
        return renderer

    def _filament(self, model: Any, width: int, height: int) -> "FilamentFrames":
        """The Filament renderer of ``model`` at this size, kept for the next frames of the same model and size (its
        first frame compiles the shaders, about 1 s on a CPU machine; later ones take milliseconds)."""
        held = getattr(self, "_held_filament", None)
        if held is not None and held.model is model and held.size == (width, height):
            return held
        self._held_filament = FilamentFrames(self.mj, model, width, height)
        return self._held_filament

    def _names(self, model: Any) -> dict[str, list[str]]:
        obj = self.mj.mjtObj
        return {"body": [self.mj.mj_id2name(model, obj.mjOBJ_BODY, i) or f"body{i}" for i in range(model.nbody)],
                "geom": [self.mj.mj_id2name(model, obj.mjOBJ_GEOM, i) or f"geom{i}" for i in range(model.ngeom)],
                "flex": [self.mj.mj_id2name(model, obj.mjOBJ_FLEX, i) or f"flex{i}" for i in range(model.nflex)]}


class FilamentFrames:
    """MuJoCo's Filament renderer (``mujoco.mjrf``, MuJoCo 4.1's physically based renderer) on Vulkan in software, so
    the same pictures come from Mesa's lavapipe on a CPU or a GPU machine. One context, one model scene and one RGB
    target, drawn from a camera's ``MjvGLCamera`` as ``mjv_updateScene`` places it. A Filament render reads one target
    (a second read in the same render stops the process), its rows come top first, as MuJoCo's own renderer gives them
    (a live probe, 12 Dec 2026: upright correlation 0.81 with EGL's picture of the same scene, flipped -0.35), and its
    C++ side prints to stdout, so the native stdout is pointed at stderr for the process before the first context."""

    def __init__(self, mj: Any, model: Any, width: int, height: int) -> None:
        try:
            from mujoco import mjrf  # noqa: PLC0415
            from mujoco.rendering.filament.model_scene import ModelScene  # noqa: PLC0415
            from mujoco.rendering.filament.renderer import Renderer, View  # noqa: PLC0415
        except ImportError as e:
            fail(f"this image's MuJoCo has no Filament renderer (mujoco.mjrf): {e}", NOT_IN_IMAGE)
        sys.stdout.flush()
        os.dup2(2, 1)
        try:
            self.ctx = mjrf.Context(mjrf.ContextConfig(graphics_api=mjrf.GraphicsApi.GRAPHICS_API_VULKAN,
                                                       software_rendering=True))
            self.scene = ModelScene(self.ctx, model)
        except Exception as e:  # noqa: BLE001 - no Vulkan device here; Filament's own message is the reason
            fail(f"MuJoCo's Filament renderer could not start on Vulkan (lavapipe): {str(e)[:300]}")
        self.mj, self.model, self.size, self.View = mj, model, (width, height), View
        self.renderer = Renderer(self.ctx)
        self.renderer._scenes["scene"] = self.scene.scene   # the model scene, by the name a View names
        self.rgb = np.zeros((height, width, 3), dtype=np.uint8)
        self.renderer.target("rgb", self.rgb)
        self.vscene = mj.MjvScene(model, 1000)
        self.option = mj.MjvOption()

    def update(self, data: Any) -> None:
        """The scene's bodies and lights at ``data``'s state."""
        self.scene.update(data)

    def render(self, data: Any, cid: int) -> np.ndarray:
        """One RGB picture of the updated scene from camera ``cid`` (-1: MuJoCo's default free camera)."""
        mj = self.mj
        cam = mj.MjvCamera()
        if cid >= 0:
            cam.type, cam.fixedcamid = mj.mjtCamera.mjCAMERA_FIXED, cid
        else:
            mj.mjv_defaultFreeCamera(self.model, cam)
        mj.mjv_updateScene(self.model, data, self.option, None, cam, mj.mjtCatBit.mjCAT_ALL, self.vscene)
        self.renderer.render([self.View(scene="scene", target="rgb", camera=self.vscene.camera[0])])
        return self.rgb.copy()


class MujocoWarp(MujocoC):
    """MuJoCo Warp on the GPU for ``physics.batch``: MuJoCo C still loads the model, probes and measures."""

    name = "mujoco_warp"

    def __init__(self) -> None:
        super().__init__()
        # Warp reads its kernel cache folder (WARP_CACHE_PATH), and the CUDA driver its own, when they start: so
        # ``kernel_dirs`` has set them in os.environ before this import
        os.environ.setdefault("CUDA_CACHE_MAXSIZE", str(4 << 30))
        try:
            import mujoco_warp  # noqa: PLC0415
            import warp  # noqa: PLC0415
        except ImportError:
            fail("this image has no MuJoCo Warp (warp-lang and mujoco-warp in the GPU interpreter)", NOT_IN_IMAGE)
        warp.config.quiet = True
        warp.init()
        if not warp.get_device().is_cuda:
            fail("physics.batch runs on a GPU machine, and this one has no CUDA device", NOT_IN_IMAGE)
        self.wp, self.mjw = warp, mujoco_warp

    def versions(self) -> dict[str, Any]:
        from importlib.metadata import version  # noqa: PLC0415
        return {**super().versions(), "warp": self.wp.config.version, "mujoco_warp": version("mujoco-warp")}

    def arch(self) -> str:
        return f"sm_{self.wp.get_device().arch}"

    def step_rows(self, model: Any, rows: Mapping[str, Any], steps: int, stride: int, *, sizes: Mapping[str, Any] = {},
            determinism: str = "ALL", policy: Any = None, act_every: int = 1) -> dict[str, Any]:
        wp, mjw = self.wp, self.mjw
        n, nsample = len(rows["ids"]), steps // stride + 1
        t0 = time.perf_counter()
        m = mjw.put_model(model)
        m.opt.deterministic = mjw.DeterminismType[determinism]
        d = mjw.put_data(model, self.mj.MjData(model), nworld=n, nconmax=int(sizes["nconmax"]), njmax=int(sizes["njmax"]))
        d.qpos.assign(rows["qpos"].astype(np.float32))
        d.qvel.assign(rows["qvel"].astype(np.float32))
        if model.nu:
            d.ctrl.assign(rows["ctrl"].astype(np.float32))
        wp.synchronize()
        s_put = time.perf_counter() - t0
        t0 = time.perf_counter()
        with wp.ScopedCapture() as capture:   # records one step; launching it advances every world
            mjw.step(m, d)
        graph = capture.graph
        s_kernels = time.perf_counter() - t0
        qpos = np.zeros((n, nsample, model.nq), dtype=np.float32)
        qvel = np.zeros((n, nsample, model.nv), dtype=np.float32)
        qpos[:, 0], qvel[:, 0] = d.qpos.numpy(), d.qvel.numpy()
        over = np.zeros(n, dtype=bool)
        t0 = time.perf_counter()
        for step in range(1, steps + 1):
            if policy is not None and (step - 1) % act_every == 0:
                # the policy reads every row's state and sets every row's controls between two launches
                d.ctrl.assign(policy(d.qpos.numpy(), d.qvel.numpy()).astype(np.float32))
            wp.capture_launch(graph)
            if step % stride == 0:
                k = step // stride
                qpos[:, k], qvel[:, k] = d.qpos.numpy(), d.qvel.numpy()   # .numpy() waits for the step
                over |= overflowed_rows(d.overflow.numpy(), n)
        wp.synchronize()
        over |= overflowed_rows(d.overflow.numpy(), n)
        s_run = time.perf_counter() - t0
        dev = wp.get_device()
        return {"qpos": qpos, "qvel": qvel, "final_qpos": d.qpos.numpy().copy(), "final_qvel": d.qvel.numpy().copy(),
                "overflow": over, "timings": {"s_put": s_put, "s_kernel_load": s_kernels, "s_run": s_run,
                                               "steps_per_s": round(n * steps / max(s_run, 1e-9))},
                "device": {"gpu": dev.name, "arch": self.arch(), "cuda_driver": wp.get_cuda_driver_version()}}


# -- verification frames -----------------------------------------------------------------------------------------

#: A camera's name as a file name; any other name is written as ``camera<id>``.
FRAME_NAME = re.compile(r"[A-Za-z0-9_.-]{1,64}")


def png_bytes(rgb: np.ndarray) -> bytes:
    """An RGB picture ([height, width, 3] uint8) as PNG bytes: the standard library's zlib, no imaging library."""
    height, width = rgb.shape[:2]
    raw = b"".join(b"\x00" + np.ascontiguousarray(rgb[y]).tobytes() for y in range(height))

    def chunk(tag: bytes, body: bytes) -> bytes:
        return len(body).to_bytes(4, "big") + tag + body + zlib.crc32(tag + body).to_bytes(4, "big")

    head = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes((8, 2, 0, 0, 0))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")


def sheet(frames: np.ndarray, columns: int = FRAME_SHEET_COLUMNS) -> np.ndarray:
    """A camera's frames ([frame, h, w, 3]) side by side, ``columns`` to a row in time order, black where none."""
    count, height, width = frames.shape[:3]
    cols = min(columns, count)
    rows = -(-count // cols)
    out = np.zeros((rows * height, cols * width, 3), dtype=np.uint8)
    for k in range(count):
        r, c = divmod(k, cols)
        out[r * height:(r + 1) * height, c * width:(c + 1) * width] = frames[k]
    return out


def frame_samples(count: int, nsample: int) -> list[int]:
    """``count`` sample indices evenly spaced from the first to the last."""
    if not 1 <= count <= min(FRAMES_MAX, nsample):
        fail(f"params.frames is 1 to {min(FRAMES_MAX, nsample)} (the samples, at most {FRAMES_MAX})")
    return [int(round(v)) for v in np.linspace(0, nsample - 1, count)] if count > 1 else [nsample - 1]


def render_frames(engine: Any, model: Any, params: Mapping[str, Any], ids: Sequence[str], t: np.ndarray,
                  qpos: np.ndarray, qvel: np.ndarray) -> dict[str, Any] | None:
    """``params.frames``' verification frames in ``out/frames/`` (module docstring), or None when the call asks none."""
    count = params.get("frames")
    if count is None:
        return None
    row = params.get("frame_row", 0)
    if not isinstance(row, int) or isinstance(row, bool) or not 0 <= row < len(ids):
        fail(f"params.frame_row is a row index from 0 to {len(ids) - 1}")
    cameras = list(params.get("cameras") or ())
    if len(cameras) > FRAME_CAMERAS_MAX or len(set(cameras)) != len(cameras):
        fail(f"params.cameras names at most {FRAME_CAMERAS_MAX} different cameras")
    size = tuple(int(v) for v in params.get("frame_size") or FRAME_SIZE)
    if len(size) != 2 or not all(16 <= v <= m for v, m in zip(size, FRAME_SIZE_MAX)):
        fail(f"params.frame_size is [width, height], 16 to {FRAME_SIZE_MAX[0]} by 16 to {FRAME_SIZE_MAX[1]}")
    renderer = params.get("frame_renderer", FRAME_RENDERERS[0])
    if renderer not in FRAME_RENDERERS:
        fail(f"params.frame_renderer is one of {', '.join(FRAME_RENDERERS)}")
    samples = frame_samples(int(count), int(qpos.shape[1]))
    t0 = time.perf_counter()
    got = engine.frames(model, np.asarray(qpos[row], dtype=np.float64), np.asarray(qvel[row], dtype=np.float64),
                        samples, cameras, size, renderer)
    folder = OUT / "frames"
    folder.mkdir(parents=True, exist_ok=True)
    arrays: dict[str, np.ndarray] = {"sample": np.asarray(samples, dtype=np.int64), "t": t[samples]}
    doc: dict[str, Any] = {"schema": "render.physics_frames.v1", "row": row, "id": str(ids[row]),
                           "size": list(size), "samples": samples, "t": [_f(t[s]) for s in samples],
                           "depth": "metres along the camera's axis", "renderer": {"rgb": renderer, "depth": "egl"},
                           "cameras": []}
    files = []
    for c, name in enumerate(got["names"]):
        (folder / f"{name}.png").write_bytes(png_bytes(sheet(got["rgb"][c])))
        files.append(f"frames/{name}.png")
        arrays[f"{name}.rgb"], arrays[f"{name}.depth"] = got["rgb"][c], got["depth"][c]
        fovy = got["fovy"][c]
        doc["cameras"].append({"name": name, "fovy_deg": _f(fovy), "sheet": f"out/frames/{name}.png",
                               "focal_px": _f(size[1] / 2 / math.tan(math.radians(fovy) / 2)),
                               "poses": [{"pos": pos, "xmat": xmat} for pos, xmat in got["poses"][c]]})
    write_trace(arrays, folder / "frames.npz")
    (folder / "frames.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    files += ["frames/frames.npz", "frames/frames.json"]
    return {"row": row, "cameras": got["names"], "samples": samples, "size": list(size), "renderer": renderer,
            "files": [{"path": f"out/{n}", "sha256": _sha(OUT / n)} for n in files],
            "s_render": round(time.perf_counter() - t0, 4)}


# -- the verbs ---------------------------------------------------------------------------------------------------

def _measure_names(params: Mapping[str, Any]) -> list[str]:
    asked = params.get("measures") or list(DEFAULT_MEASURES)
    unknown = sorted(set(asked) - set(MEASURES))
    if unknown:
        fail(f"params.measures names {', '.join(unknown)}; the measures are {', '.join(MEASURES)}")
    return [m for m in MEASURES if m in asked]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(engine: Any, model: Any, t: np.ndarray, qpos: np.ndarray, qvel: np.ndarray, names: Sequence[str],
            params: Mapping[str, Any], timestep: float) -> list[dict[str, Any]]:
    body = engine.body_id(model, params.get("body"))
    qpos, qvel = np.asarray(qpos, dtype=np.float64), np.asarray(qvel, dtype=np.float64)
    facts, pairs = engine.facts(model, qpos, qvel, names, body)
    events = [contact_onsets(t, row, timestep) for row in pairs] if "contacts" in names else None
    joints = engine.limited_joints(model) if "limits" in names else []
    facts = {**facts, "limit_over": limit_overshoot(qpos, joints), "qvel": qvel}
    fallen = params.get("fallen_below")
    return reduce_measures(names, t, facts, fallen_below=float(fallen) if fallen is not None else None, events=events,
                           limit_names=[j[0] for j in joints],
                           explode_above=float(params.get("explode_above", EXPLODE_ABOVE)),
                           limit_tolerance=float(params.get("limit_tolerance", LIMIT_TOLERANCE)))


def export_row(engine: Any, model: Any, params: Mapping[str, Any], ids: Sequence[str], t: np.ndarray,
               qpos: np.ndarray) -> dict[str, Any] | None:
    """``params.export_row``'s caches in ``out/cache/``, or None when the call names no row."""
    row = params.get("export_row")
    if row is None:
        return None
    if not isinstance(row, int) or isinstance(row, bool) or not 0 <= row < len(ids):
        fail(f"params.export_row is a row index from 0 to {len(ids) - 1}")
    files = engine.export(model, t, np.asarray(qpos[row], dtype=np.float64), OUT / "cache")
    return {"row": row, "id": str(ids[row]), "files": files}


def batch_policy(policy: Path, weights: Path, nq: int, nv: int, nu: int) -> Any:
    """A policy.json of the policy contract (kind mlp or linear, tanh, obs ["qpos", "qvel"] in any order, optional
    obs_norm and act_scale) with its weights.npz, as one function over every row at once: [rows, obs] -> [rows, nu].
    The same arithmetic as env.rollout's policy, batched, so physics.run and physics.batch step it in the loop."""
    try:
        doc = json.loads(policy.read_text())
    except (OSError, ValueError) as error:
        fail(f"params.policy .json did not read: {error}")
    widths = {"qpos": nq, "qvel": nv}
    names = doc.get("obs") if isinstance(doc, dict) else None
    if doc.get("kind") not in ("mlp", "linear") or doc.get("act_dim") != nu or doc.get("activation", "tanh") != "tanh":
        fail(f"params.policy is a policy.json of kind mlp or linear, tanh, act_dim {nu} (the model's actuators)")
    if not isinstance(names, list) or not names or any(name not in widths for name in names):
        fail("params.policy obs names qpos and qvel, in the order the policy reads them")
    hidden = [int(h) for h in doc.get("hidden") or []]
    if doc["kind"] == "linear" and hidden:
        fail("params.policy: a linear policy has no hidden layer")
    sizes = [sum(widths[name] for name in names), *hidden, nu]
    layers = []
    with np.load(weights) as cols:
        for k in range(len(sizes) - 1):
            if f"W{k}" not in cols.files or f"b{k}" not in cols.files:
                fail(f"params.weights holds no W{k} and b{k}: {len(sizes) - 1} layers are W0, b0, W1, b1, ...")
            w, b = np.asarray(cols[f"W{k}"], float), np.asarray(cols[f"b{k}"], float).ravel()
            if w.shape == (sizes[k + 1], sizes[k]) and sizes[k] != sizes[k + 1]:
                w = w.T                                   # [out, in] as well as the contract's [in, out]
            if w.shape != (sizes[k], sizes[k + 1]) or b.shape != (sizes[k + 1],):
                fail(f"params.weights W{k} is [{sizes[k]}, {sizes[k + 1]}] (in, out) and b{k} [{sizes[k + 1]}]")
            layers.append((w, b))
    norm = doc.get("obs_norm") or {"mean": [0.0] * sizes[0], "std": [1.0] * sizes[0]}
    mean, std = np.asarray(norm["mean"], float), np.asarray(norm["std"], float)
    scale = np.asarray(doc.get("act_scale", [1.0] * nu), float)
    raw_offset = doc.get("act_offset")
    offset = np.asarray(raw_offset, float) if raw_offset is not None else np.zeros(nu, float)
    if (mean.shape != (sizes[0],) or std.shape != (sizes[0],) or not np.all(std > 0)
            or scale.shape != (nu,) or not np.isfinite(scale).all()
            or offset.shape != (nu,) or not np.isfinite(offset).all()):
        fail(f"params.policy obs_norm mean and std hold {sizes[0]} numbers (std above 0), act_scale {nu}, and optional act_offset {nu}")

    def act(qpos: np.ndarray, qvel: np.ndarray) -> np.ndarray:
        parts = {"qpos": np.asarray(qpos, float).reshape(len(qpos), -1), "qvel": np.asarray(qvel, float).reshape(len(qvel), -1)}
        x = (np.concatenate([parts[name] for name in names], axis=1) - mean) / std
        for w, b in layers[:-1]:
            x = np.tanh(x @ w + b)
        return np.tanh(x @ layers[-1][0] + layers[-1][1]) * scale + offset
    return act


def simulate(spec: Mapping[str, Any], engine: Any, *, gpu: bool, kernel_dir: Path | None = None,
             seed: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """One ``physics.batch`` (``gpu``) or ``physics.run`` call with ``engine``; writes the outputs, returns the report."""
    started = time.perf_counter()
    params = spec["params"]
    steps = int(params["steps"])
    stride = int(params.get("stride", max(1, steps // 100)))
    if not 1 <= stride <= steps:
        fail("params.stride is 1 to params.steps")
    names = _measure_names(params)
    model_path = Path(params["model"])
    model, facts = engine.load(str(model_path))
    keyframe = params.get("keyframe")
    base = engine.base(model, int(keyframe) if keyframe is not None else (0 if facts["nkey"] else None))
    doc = json.loads(Path(params["rows"]).read_text()) if params.get("rows") else None
    rows = make_rows(params, facts, base, doc)
    n, nsample = len(rows["ids"]), steps // stride + 1
    limit = BATCH_ROWS_MAX if gpu else RUN_ROWS_MAX
    if n > limit:
        fail(f"{n} rows: this op takes at most {limit}")
    trace_bytes = n * nsample * (facts["nq"] + facts["nv"]) * (4 if gpu else 8)
    if trace_bytes > TRACE_MAX_BYTES:
        fail(f"the sampled states would take {trace_bytes} bytes, past {TRACE_MAX_BYTES}: raise params.stride")
    t0 = time.perf_counter()
    ncon, nefc = engine.probe(model, rows, steps)
    sizes = size_buffers(ncon, nefc, float(params.get("buffer_margin", 2.0)), model_nconmax=facts["model_nconmax"],
                         model_njmax=facts["model_njmax"], asked_nconmax=params.get("nconmax"),
                         asked_njmax=params.get("njmax"))
    s_probe = time.perf_counter() - t0
    determinism = params.get("determinism", "ALL") if gpu else "SERIAL"
    cache: dict[str, Any] = {}
    if gpu:
        versions = engine.versions()
        cache["key"] = cache_key(structure_hash(model), engine.arch(), versions["warp"], versions["mujoco_warp"], determinism)
        cache.update(seed or {})
        cache.update(restore_cache(Path(params["kernel_cache"]) if params.get("kernel_cache") else None,
                                   kernel_dir, cache["key"]))
        before = cache_files(kernel_dir)
    policy = None
    if params.get("policy"):
        if not params.get("weights") or not model.nu:
            fail("params.policy needs params.weights (its weights.npz) and a model with actuators")
        policy = batch_policy(Path(params["policy"]), Path(params["weights"]), model.nq, model.nv, model.nu)
    act_every = int(params.get("act_every", 1))
    if not 1 <= act_every <= steps:
        fail("params.act_every is 1 to params.steps")
    looped = {"policy": policy, "act_every": act_every} if policy is not None else {}
    ran = engine.step_rows(model, rows, steps, stride, sizes=sizes, determinism=determinism, **looped)
    over = np.asarray(ran["overflow"], dtype=bool)
    if over.any():
        raise overflow_failure(rows["ids"], over, sizes)
    t = np.arange(nsample, dtype=np.float64) * stride * facts["timestep"]
    t0 = time.perf_counter()
    measured_rows = measure(engine, model, t, ran["qpos"], ran["qvel"], names, params, facts["timestep"])
    s_measure = time.perf_counter() - t0
    OUT.mkdir(exist_ok=True)
    exported = export_row(engine, model, params, rows["ids"], t, ran["qpos"])
    framed = render_frames(engine, model, params, rows["ids"], t, ran["qpos"], ran["qvel"])
    diverged = ~(np.isfinite(ran["final_qpos"]).all(axis=1) & np.isfinite(ran["final_qvel"]).all(axis=1))
    diverged |= np.asarray(ran.get("reset", np.zeros(len(diverged), dtype=bool)), dtype=bool)   # MuJoCo C reset it
    arrays = {"row_id": np.asarray(rows["ids"]), "t": t, "qpos": ran["qpos"], "qvel": ran["qvel"],
              "final_qpos": ran["final_qpos"], "final_qvel": ran["final_qvel"], "diverged": diverged}
    measures_doc = measures_bytes(names, rows["ids"], measured_rows)
    OUT.mkdir(exist_ok=True)
    write_trace(arrays, OUT / "rows.npz")
    (OUT / "measures.json").write_bytes(measures_doc)
    output = arrays_hash(arrays)
    output.update(measures_doc)
    if gpu:
        compiled = cache_files(kernel_dir) - before
        cache["compiled_files"], cache["saved"] = len(compiled), bool(compiled)
        if compiled:
            cache["bytes"] = save_cache(kernel_dir, OUT / "kernel_cache.tar", cache["key"], compiled)
    report = {
        "op": "physics.batch" if gpu else "physics.run", "engine": engine.name, "versions": engine.versions(),
        "device": ran.get("device", {}), "model": {"path": str(model_path), "sha256": _sha(model_path),
                                                    "structure_hash": structure_hash(model), **{k: facts[k] for k in ("nq", "nv", "nu", "nbody", "timestep")}},
        "rows": n, "steps": steps, "stride": stride, "samples": nsample, "determinism": determinism,
        "buffers": sizes, "measures": names, "fallen_rows": int(sum(r.get("fallen", False) for r in measured_rows)),
        "diverged_rows": int(diverged.sum()), "cache": cache, "export": exported, "frames": framed,
        "stability": stability(names, rows["ids"], measured_rows, diverged, params),
        "flex": {"count": int(getattr(model, "nflex", 0)), "vertices": int(getattr(model, "nflexvert", 0))},
        "timings": {**{k: round(v, 4) if isinstance(v, float) else v for k, v in (ran.get("timings") or {}).items()},
                    "s_probe": round(s_probe, 4), "s_measure": round(s_measure, 4),
                    "s_call": round(time.perf_counter() - started, 4)},
        "state_hash": state_hash(ran["final_qpos"], ran["final_qvel"]), "output_hash": output.hexdigest()}
    (OUT / "report.json").write_text(json.dumps({k: v for k, v in report.items() if k not in VOLATILE},
                                                sort_keys=True, indent=1, default=str))
    (OUT / "metrics.json").write_text(json.dumps(stability_metrics(
        names, measured_rows, report["stability"], {"model": report["model"]["sha256"]}), sort_keys=True, indent=1))
    return report


def verb_batch(spec: Mapping[str, Any]) -> dict[str, Any]:
    env = dict(os.environ)
    warp, _cuda, seed = kernel_dirs(env, Path("kcache").resolve())
    os.environ.update(env)
    return simulate(spec, MujocoWarp(), gpu=True, kernel_dir=warp, seed=seed)


def verb_step(spec: Mapping[str, Any]) -> dict[str, Any]:
    return simulate(spec, MujocoC(), gpu=False)


def verb_measure(spec: Mapping[str, Any], engine: Any = None) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    engine = engine or MujocoC()
    names = _measure_names(params)
    model_path, trace_path = Path(params["model"]), Path(params["trace"])
    model, facts = engine.load(str(model_path))
    trace = read_trace(trace_path)
    qpos, qvel = trace["qpos"], trace["qvel"]
    if qpos.ndim != 3 or qpos.shape[2] != facts["nq"] or qvel.shape[:2] != qpos.shape[:2] or qvel.shape[2] != facts["nv"]:
        fail(f"the trace's states ({qpos.shape}, {qvel.shape}) are not this model's (nq {facts['nq']}, nv {facts['nv']})")
    ids = [str(v) for v in trace["row_id"]]
    rows = measure(engine, model, trace["t"], qpos, qvel, names, params, facts["timestep"])
    doc = measures_bytes(names, ids, rows)
    OUT.mkdir(exist_ok=True)
    (OUT / "measures.json").write_bytes(doc)
    exported = export_row(engine, model, params, ids, trace["t"], qpos)
    framed = render_frames(engine, model, params, ids, trace["t"], qpos, qvel)
    diverged = ~(np.isfinite(qpos).all(axis=(1, 2)) & np.isfinite(qvel).all(axis=(1, 2)))
    report = {"op": "physics.measure", "engine": engine.name, "versions": engine.versions(), "measures": names,
              "frames": framed, "stability": stability(names, ids, rows, diverged, params),
              "model": {"path": str(model_path), "sha256": _sha(model_path), "structure_hash": structure_hash(model)},
              "trace": {"path": str(trace_path), "sha256": _sha(trace_path)}, "rows": len(ids), "samples": int(qpos.shape[1]),
              "fallen_rows": int(sum(r.get("fallen", False) for r in rows)), "export": exported,
              "output_hash": hashlib.sha256(doc).hexdigest(), "s_call": round(time.perf_counter() - started, 4)}
    (OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    (OUT / "metrics.json").write_text(json.dumps(stability_metrics(
        names, rows, report["stability"], {"model": report["model"]["sha256"], "trace": report["trace"]["sha256"]}),
        sort_keys=True, indent=1))
    return report


VERBS = {"batch": verb_batch, "step": verb_step, "measure": verb_measure}


def write_notes() -> None:
    folder = os.environ.get("RENDER_OP_RUN")
    if NOTES and folder and Path(folder).is_dir():
        (Path(folder) / "notes.json").write_text(json.dumps(NOTES, sort_keys=True))


def run_verb(verb: Callable[[], Mapping[str, Any]]) -> int:
    """Runs one verb of a runner (this file's, ``chem.py``'s, ``particles.py``'s or ``real2sim.py``'s): 0 with its report's engine and
    hashes in the op's notes, or 1 after ``TOOL_FAILED <reason>`` and, for a refusal by name, its code in the notes."""
    try:
        try:
            report = verb()
        except Exception as e:
            if type(e).__name__ != "FatalError":
                raise
            # MuJoCo C stops a step whose arena is full (mj_stackAlloc: out of memory) with FatalError: the same
            # overflow as a full contact buffer; any other FatalError is the engine's own reason
            full = "out of memory" in str(e)
            raise PhysicsFailure(("MuJoCo's arena is full, so a step could not finish: raise the model's "
                                  "<size memory=\"...\"/>. " if full else "MuJoCo stopped: ") + str(e)[:300],
                                 OVERFLOW if full else None) from e
        NOTES.update({k: report[k] for k in ("engine", "state_hash", "output_hash") if isinstance(report.get(k), str)})
    except PhysicsFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        if failure.code:
            NOTES.update(refused=failure.code, message=str(failure)[:300])
        return 1
    finally:
        write_notes()
    return 0


def main(argv: Sequence[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print(f"usage: physics.py <{'|'.join(VERBS)}> <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
