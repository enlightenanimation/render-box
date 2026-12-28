"""The render worker's driver: one ``render.worker_call.v2`` in, one ``result.json`` out.

Two steps, each started by ``worker_launch.sh``:

- ``render_worker.py code [--call URL]`` runs as root before anything else. On Batch it first downloads
  ``call.json`` from ``--call``. When the op's row installs an input (``code`` is set: the row's ``installs``) it
  fetches it by ``code.url``, requires its sha256 to equal ``code.sha256``, has the row's pack install it
  (``Pack.install``) and records the sha in ``/work/run/code.sha256``. A machine whose ``/opt`` already holds it
  (root's mark ``/opt/render/code.installed`` names its sha and ``Pack.installed`` finds what the install laid out)
  fetches, hashes and installs nothing. An archive that cannot be fetched, differs or cannot be installed ends the
  call ``CODE_BUNDLE_MISMATCH``; an op the image has no pack for ends it ``OP_NOT_ALLOWED``. An op that installs
  nothing installs nothing.
- ``render_worker.py call`` runs as root and starts the op as uid 1000. It does the contract's steps: read the
  call; reseed and record the clock skew; probe egress (ACA workers only); check the installed bundle's sha when there
  is one; materialize every input by its link, hash-checked (``INPUT_UNREADABLE``, ``INPUT_HASH_MISMATCH`` naming the
  input), after deleting stray files from the call's own tree; run ``OPS[op].command(call)`` with the image's
  environment and its pack's (``Pack.env``) until the deadline, counting the CPU seconds its processes use (``cpu_s``); collect outputs by the op's
  rule; write each to its slot (``put``: one PUT of the whole file; ``azure_append``: blocks appended to a pre-created
  blob, never creating one); upload the log to the last slot; upload ``result.json`` last.

Every call leaves a run record (``render/run_record.py``): ``run.json`` (op, version, engine, image, machine, seed,
params, inputs and outputs by sha256, times), ``events.jsonl`` (the driver's steps and any the op writes into its
``op/events.jsonl``) and ``metrics.json`` (the op's ``op/metrics.json`` when it keeps the record's rules, else the
driver's one exit check) in the call's ``run/record/``, with a bounded copy in ``result.json`` as ``run_record``.

``--dir`` names the call's own folder under ``work/`` (the ACA launcher passes ``calls/<call_id>``; without it the
folder is ``work/`` itself, the one-call layout of a Batch node and of a session's calls). It holds the call file, the
run files (log, exit, op markers, the bundle's sha) and a one-use op's scratch tree and collected outputs, so several
calls can run on one shared machine at once without touching each other's files. The machine keeps what calls share:
a ``tree`` op's one tree ``work/project`` and its cache (one tree call at a time on a warm worker), the code bundle,
HOME and TMPDIR (the image's caches live in HOME; temporary files carry their own names), and ``work/store``, every
one-use op's inputs by sha256: an input is fetched once per machine (two calls asking for it at once wait for one
download, under a lock on its hash), hash-checked again on every use, and hard-linked into the call's tree, read-only
to the op; an op that runs the caller's own code (``ops.private_inputs``) gets a private writable copy instead
(``copy_input``), which it may edit in place. Engine code never writes an input in place: a verb that changes a page
or writes beside its inputs writes a new file and renames it over the name, which never reaches the store's file. On
SIGTERM (``aca.stop_exec``, a cancel on a shared machine) the driver kills the op's process namespace and exits.

Any failure is a named code in ``result.json`` (``protocol.ERROR_CODES``); the log is always uploaded and the call's
``run/call.exit`` is always written. The worker holds no
credential: every byte moves by the links in ``call.json``, over one transport: ``http.client`` to Blob, one kept-alive
connection per host and thread, with up to ``TRANSFERS`` (4) inputs or outputs moving at once (finding F9). The egress
probe alone uses ``urllib``, so it never borrows a connection the transfers opened.

The op never reads the folder's ``call.json`` or ``run/``. What it may know of its call is ``op_call.json`` beside
them (its ``members`` and each input's path and sha256, no link and no slot) and ``op/``, an empty working folder it
owns (``write_op_call``); its environment names them ``RENDER_OP_CALL`` and ``RENDER_OP_RUN``, for every op.

What the image carries (``protocol.image_carries`` of ``IMAGE.json``, with the person's OpenH264 under ``--root``)
reaches each builder as the call's ``carries`` (``protocol.CarriedCall``), so an image without GSAP or libx264 gets its own
defaults and refusals. An op may leave notes on how it ran in ``op/notes.json`` (the runner writes the timeline and
the video encoder): the worker keeps them, bounded (``protocol.op_notes``), in ``result.json``'s ``notes``, and a
note ``refused`` naming ``NOT_IN_IMAGE``, ``PHYSICS_OVERFLOW``, ``CAMERA_SOLVE_UNRELIABLE``, ``PIXEL_GRID_UNRELIABLE``,
``SPLAT_TRAIN_UNRELIABLE``, ``REAL2SIM_UNRELIABLE``, ``XRAY_UNPAIRED`` ``MOLECULE_MISMATCH`` or a listed ``MOCAP_*`` code (``OP_REFUSALS``) with its ``message`` makes a
failed op that code.

``--root`` (default ``/``) is where the worker's ``work/`` and ``opt/`` folders are; the op's environment carries
it as ``RENDER_ROOT``. In the image this file is ``/opt/render/render_worker.py`` beside the ``render`` package
(``protocol``, ``ops``), which ``from render import`` finds through the script's own folder; the contract test puts
the folder holding ``render/`` first on ``sys.path`` instead.

The ops this worker can run are ``OPS``, built once when it starts (``op_table``): the core pack (``ops.CORE``) plus
every pack the image carries in ``packs/`` beside this file (``/opt/render/packs``), one module per pack exposing its
``ops.Pack`` as ``PACK``. An image without that folder runs the core tools only and refuses other operations
with ``OP_NOT_ALLOWED``. What a pack's
op needs beyond its command (its environment, the variable its ``params.media`` reaches it as, how its installed
input is laid out and checked) the worker asks the op's pack (``PACK_OF``), never knowing what the pack is for.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import errno
import hashlib
import http.client
import importlib
import importlib.util
import json
import os
import random
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Mapping

from render import ops, processes, protocol, run_record
from render.protocol import RenderRefusal, WorkerCall

#: Where the image keeps its packs: beside this file, ``/opt/render/packs`` in the image. The repository has no such
#: folder, so the worker imported from it runs the core pack only.
PACKS = Path(__file__).resolve().parent / "packs"


def load_packs(folder: Path) -> list[ops.Pack]:
    """Every pack module in ``folder`` (``<name>.py``, exposing its ``ops.Pack`` as ``PACK``), in file-name order; no
    folder is none. A module that does not import, or exposes no ``ops.Pack``, stops the worker at start: an image
    with a broken pack runs nothing (and its bake, which builds this table, fails)."""
    packs = []
    for path in sorted(folder.glob("*.py")) if folder.is_dir() else ():
        spec = importlib.util.spec_from_file_location(f"render_pack_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        pack = getattr(module, "PACK", None)
        if not isinstance(pack, ops.Pack):
            raise TypeError(f"{path} exposes no ops.Pack as PACK")
        packs.append(pack)
    return packs


def op_table(folder: Path) -> dict[str, ops.OpSpec]:
    """The ops an image can run: the packs in ``folder`` (``load_packs``), then ``ops.CORE``, joined by
    ``ops.build_table``, which refuses an op name two rows share. No folder is the core pack alone."""
    return ops.build_table((*load_packs(folder), ops.CORE))


def pack_of(packs: list[ops.Pack]) -> dict[str, ops.Pack]:
    """Each pack row's op name to its pack: what the worker asks about an op beyond its row."""
    return {spec.name: pack for pack in packs for spec in pack.rows}


#: The image's packs, the ops this worker runs (the image's packs, then the core pack) and each pack op's pack, built
#: once when the driver starts. A core op has no entry in ``PACK_OF``: it gets the image's environment alone.
LOADED: list[ops.Pack] = load_packs(PACKS)
OPS: dict[str, ops.OpSpec] = ops.build_table((*LOADED, ops.CORE))
PACK_OF: dict[str, ops.Pack] = pack_of(LOADED)

#: The ranges an input is read in (at most), and the blocks an output is appended in. An input fetched over several
#: connections is split into ranges of at least ``MIN_RANGE_BYTES``.
RANGE_BYTES = 32 * 1024 * 1024
MIN_RANGE_BYTES = 4 * 1024 * 1024
BLOCK_BYTES = 4 * 1024 * 1024
#: A block or range is tried once and retried three times on a 408/429/5xx answer or a connection error.
RETRIES = 3
HTTP_TIMEOUT_S = 120
#: Bounded TCP+TLS connect timeout so a dropped SYN or cross-cloud handshake stall fails fast and retries
#: instead of hanging for the full ``HTTP_TIMEOUT_S`` (120 s) on a 14 KB input.
CONNECT_TIMEOUT_S = 10.0
#: Per-request read/write timeout floor for small objects/ranges, scaled up by size up to ``HTTP_TIMEOUT_S``.
SMALL_HTTP_TIMEOUT_S = 20.0
#: Minimum transfer rate (bytes/s) assumed when scaling request timeouts above ``SMALL_HTTP_TIMEOUT_S``.
MIN_TRANSFER_BPS = 512 * 1024
#: Drop thread-local keep-alive connections idle longer than this (e.g. across a long op between stage_in and
#: stage_out) so the worker never writes into a NAT-expired silent-drop socket.
KEEPALIVE_MAX_IDLE_S = 30.0
#: Inputs downloaded, or outputs uploaded, at once. Each thread keeps one connection per host.
TRANSFERS = 4
#: Hosts a blob-egress worker must not reach. The probe passes unless one answers 2xx over its own TLS session: an
#: internet host, the instance metadata service (IMDS, which answers 200 only to ``Metadata: true``) and the Azure
#: wire server. A worker that reaches either address can read its host's
#: identity, so it is ``EGRESS_POLICY_UNVERIFIED`` like a route out.
PROBE_URLS = ("https://api.anthropic.com/", "http://169.254.169.254/metadata/instance?api-version=2021-02-01",
              "http://168.63.129.16/?comp=versions")
PROBE_HEADERS = {"Metadata": "true"}
PROBE_TIMEOUT_S = 3
#: The op's own user (the image's ``agent``, uid 1000). The driver runs as root; the op never does, and never sees
#: ``call.json``, the links in it or ``/work/run``.
OP_UID = OP_GID = 1000
#: The op runs as pid 1 of its own PID namespace, as ``OP_UID`` with no capability: when that process ends, by its own
#: exit or the driver's kill at the wall, the kernel kills every process left in the namespace, a double-forked
#: daemon included.
ISOLATE = ("unshare", "--pid", "--fork", "--kill-child", "--mount-proc", "setpriv", f"--reuid={OP_UID}",
           f"--regid={OP_GID}", "--clear-groups", "--no-new-privs", "--inh-caps=-all", "--bounding-set=-all", "--")
#: ``ISOLATE`` without the namespace: the op as a plain child process of ``OP_UID`` with no capability. A local engine
#: in a container whose profile forbids ``unshare`` (Docker's default seccomp) runs its ops so, and the container is
#: then the isolation.
DROP = ISOLATE[ISOLATE.index("setpriv"):]
#: How a root driver isolates its op, which a local engine sets for its children from its start probe
#: (``probe_isolation``): ``pidns`` (``ISOLATE``), ``user`` (``DROP``) or ``none``. Unset (every ACA and Batch worker)
#: or any other value is ``pidns``.
ISOLATION_ENV = "RENDER_OP_ISOLATION"
#: A failed op's result carries the last bytes it printed (its stdout and stderr, as one stream).
STDERR_TAIL_BYTES = 8192
#: cgroup v2's counters for the box: ``oom_kill`` rises when the kernel kills a process for memory.
MEMORY_EVENTS = Path("/sys/fs/cgroup/memory.events")
#: cgroup v2's high-water mark for the box (bytes); absent on cgroup v1, macOS, or hosts without cgroup v2.
MEMORY_PEAK = Path("/sys/fs/cgroup/memory.peak")
#: A failed op whose working disk has less than this free ran out of disk.
DISK_FULL_BYTES = 64 * 1024 * 1024
#: ``result.json`` names at most this many ignored files; ``ignored_total`` counts them all.
IGNORED_MAX = 1000
WORKER_FAILED = 1
MEDIA_TYPES = {
    ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm", ".mkv": "video/x-matroska",
    ".wav": "audio/wav", ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".aac": "audio/aac", ".opus": "audio/opus",
    ".flac": "audio/flac", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
    ".gif": "image/gif", ".exr": "image/x-exr", ".svg": "image/svg+xml", ".json": "application/json",
    ".jsonl": "application/jsonl", ".srt": "application/x-subrip", ".vtt": "text/vtt", ".txt": "text/plain",
    ".log": "text/plain", ".md": "text/markdown", ".html": "text/html", ".css": "text/css",
    ".js": "text/javascript", ".csv": "text/csv", ".tgz": "application/gzip", ".gz": "application/gzip",
    ".tar": "application/x-tar", ".zip": "application/zip", ".blend": "application/x-blender",
    ".glb": "model/gltf-binary", ".gltf": "model/gltf+json", ".ply": "application/octet-stream",
}


class WorkerFailure(Exception):
    """A named end of the call: ``code`` is one of ``protocol.ERROR_CODES``."""

    def __init__(self, code: str, message: str, input_name: str | None = None) -> None:
        super().__init__(f"{code}: {message}")
        self.code, self.message, self.input_name = code, message, input_name


class Paths:
    """The worker's files under one root: the call's own folder ``dir`` (``work/<dir>``, or ``work/`` itself) and
    what the machine shares between calls (module docstring)."""

    def __init__(self, root: Path | str, dir: str | None = None) -> None:
        self.root = Path(root)
        self.work = self.root / "work"
        if dir is not None and not protocol.valid_path(dir):
            raise ValueError(f"--dir {dir!r} is not a relative path under work/")
        self.dir = self.work / dir if dir is not None else self.work
        self.call = self.dir / "call.json"
        self.code = self.work / "code.tgz"
        #: Root's record of the code bundle installed under ``opt/`` (its sha256), beside the driver: the op cannot
        #: write ``/opt`` (the image hands it to root, and ``hand_to_op`` never hands it on), so the mark stands for
        #: what is installed there. Written after an install succeeds, removed before one starts.
        self.code_installed = self.root / "opt" / "render" / "code.installed"
        self.code_lock = self.root / "opt" / "render" / "code.lock"
        #: A ``tree`` op's tree: the machine's one, which a warm worker keeps between its calls.
        self.project = self.work / "project"
        #: A one-use op's tree, and the folder its declared outputs are copied to before upload: the call's own.
        self.scratch = self.dir / "scratch"
        self.collected = self.dir / "project"
        #: One-use ops' inputs by sha256, shared by every call on the machine.
        self.store = self.work / "store"
        self.cache = self.work / ".render" / "cache.json"
        #: The boot and egress policy under which a call on this machine passed the egress probe (``egress_probed_here``).
        self.egress_mark = self.work / ".render" / "egress.boot"
        self.run = self.dir / "run"
        self.log = self.run / "call.log"
        self.exit = self.run / "call.exit"
        self.code_sha = self.run / "code.sha256"
        self.op_started = self.run / "op.started"
        self.op_exit = self.run / "op.exit"
        #: What the op may see of its own call, beside ``run/`` and ``call.json``, which it never sees: a working folder
        #: of its own, emptied before each op, and a copy of the call without links or slots (``write_op_call``).
        self.op_run = self.dir / "op"
        self.op_call = self.dir / "op_call.json"
        self.home = self.work / "home"
        #: Per-call temporary folder when running in an isolated call dir (``--dir calls/<id>``), so concurrent packed
        #: calls on one shared VM never collide in ``TMPDIR``; ``HOME`` remains ``/work/home`` for baked model caches.
        self.tmp = self.dir / "tmp" if dir is not None else self.work / "tmp"
        self.image = self.root / "opt" / "render" / "IMAGE.json"


class Meter:
    """Bytes moved in and out; transfers run on several threads, so each count is added under one lock."""

    def __init__(self) -> None:
        self.bytes_in = 0
        self.bytes_out = 0
        self.lock = threading.Lock()

    def add(self, *, into: int = 0, out: int = 0) -> None:
        with self.lock:
            self.bytes_in += into
            self.bytes_out += out


class Log:
    """The call's ``run/call.log``: the worker's own lines and the op's stdout and stderr, teed to this process's
    standard output. The launcher's code step starts the call's log; the run step appends to it."""

    def __init__(self, path: Path, mode: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.file = path.open(mode)
        self.lock = threading.Lock()

    def write(self, data: bytes) -> None:
        with self.lock:
            self.file.write(data)
            self.file.flush()
            view = memoryview(data)
            while view:
                view = view[os.write(1, view):]

    def line(self, text: str) -> None:
        self.write(f"render_worker: {text}\n".encode())

    def close(self) -> None:
        with self.lock:
            self.file.close()


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def media_type(path: str) -> str:
    name = path.rsplit("/", 1)[-1].lower()
    if name.endswith(".tar.gz"):
        return "application/gzip"
    return MEDIA_TYPES.get(Path(name).suffix, "application/octet-stream")


# -- the op's trees, by descriptor -------------------------------------------------------------------------
#
# The driver is root and the trees it reads after the op (scratch, the warm project, op/) are the op's to write, while
# any process of the op's user may still be running (a sibling call of the same tenant). So nothing here names a path
# inside such a tree twice: every folder is opened with O_NOFOLLOW from a descriptor of its parent (``os.fwalk`` never
# enters a folder swapped for a link after its listing), every file is opened O_NOFOLLOW and judged by ``fstat`` on
# that descriptor, and what is hashed, copied, handed or uploaded is read from that same descriptor. A host without
# ``dir_fd`` (Windows) never drops the op to another user, so there the op can reach nothing the driver could lend it
# and the walk goes by path.

_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
#: A folder or a file in an op-writable tree: never through a link, never blocking on a FIFO, never inherited.
DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | _NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
LEAF_FLAGS = os.O_RDONLY | _NOFOLLOW | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_BINARY", 0)
BY_FD = bool(_NOFOLLOW) and hasattr(os, "fwalk") and all(
    f in os.supports_dir_fd for f in (os.open, os.stat, os.unlink, os.mkdir))
#: Why opening an entry of an op's tree may fail with nothing to hear: a link (ELOOP; EMLINK where O_NOFOLLOW says
#: so), a socket (ENXIO; EOPNOTSUPP on macOS), a folder or a file gone since the listing. Any other failure is raised.
PASSED_OVER = frozenset(getattr(errno, name) for name in ("ELOOP", "EMLINK", "ENXIO", "EOPNOTSUPP", "ENOTSUP",
                                                          "ENOENT", "EISDIR") if hasattr(errno, name))


def borrowed(found: os.stat_result, allowed: frozenset[tuple[int, int]] = frozenset()) -> bool:
    """A file the op may have named but not made: not its own, with a second name (a hard link to a file of root's),
    and not one of the call's stored inputs (``allowed``: their ``(st_dev, st_ino)``). The driver never reads one for
    the op. Only a driver that drops the op to ``OP_UID`` lends it anything, so elsewhere nothing is borrowed."""
    return (isolated() and stat.S_ISREG(found.st_mode) and found.st_nlink > 1 and found.st_uid != OP_UID
            and (found.st_dev, found.st_ino) not in allowed)


def tree_files(tree: Path, allowed: frozenset[tuple[int, int]] = frozenset()):
    """Each regular file under ``tree`` as ``(rel, stream, fstat)``, in no set order: the stream is the file opened
    O_NOFOLLOW from its folder's descriptor, and the caller closes it. A link, a FIFO, a socket, a file gone since the
    listing and a ``borrowed`` one are passed over, as ``_walk_files`` always passed over links; any other failure to
    open one (``PASSED_OVER`` says which are passed) is raised, so no output goes missing without a word."""
    if not BY_FD:
        for rel, path in _walk_files(tree):
            try:
                stream = path.open("rb")
            except OSError as error:
                if error.errno not in PASSED_OVER:
                    raise
                continue
            yield rel, stream, os.fstat(stream.fileno())
        return
    try:
        top = os.lstat(tree)
    except FileNotFoundError:
        return
    if not stat.S_ISDIR(top.st_mode):
        return
    for folder, _dirs, names, dir_fd in os.fwalk(tree, follow_symlinks=False):
        base = Path(folder).relative_to(tree)
        for name in names:
            try:
                fd = os.open(name, LEAF_FLAGS, dir_fd=dir_fd)
            except OSError as error:   # a link, a socket or an entry gone; anything else is the call's to hear
                if error.errno not in PASSED_OVER:
                    raise
                continue
            found = os.fstat(fd)
            if not stat.S_ISREG(found.st_mode) or borrowed(found, allowed):
                os.close(fd)
                continue
            yield (base / name).as_posix(), os.fdopen(fd, "rb"), found


def open_folder(base: Path, folders: list[str] | tuple[str, ...], *, make: bool = False) -> int:
    """A descriptor of ``base/<folders>``, each folder opened O_NOFOLLOW from its parent's descriptor (made first when
    ``make``), as ``tiers/local._under`` reaches a session's folder. ``base``'s own parent is the driver's."""
    fd = os.open(base, DIR_FLAGS)
    try:
        for folder in folders:
            if make:
                try:
                    os.mkdir(folder, 0o777, dir_fd=fd)
                except FileExistsError:
                    pass
            inner = os.open(folder, DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = inner
        return fd
    except BaseException:
        os.close(fd)
        raise


def close_files(rows: list[dict]) -> None:
    """Close each output stream ``collect`` handed out (``row["file"]``)."""
    for row in rows:
        file = row.get("file")
        if hasattr(file, "close"):
            file.close()


#: FFmpeg's default probe size: how far into an input it looks to pick a demuxer (``ffmpeg.run`` allows no
#: ``-probesize``, and no structured op sets one).
PROBE_HEAD_BYTES = 5_000_000
#: The heads of inputs that make FFmpeg open other files by name: an HLS playlist and a concat script must start so.
LIST_STARTS = ((b"#EXTM3U", "an HLS playlist"), (b"ffconcat version", "a concat script"))
#: FFmpeg's DASH probe: ``<MPD`` and a DASH profile in the text before the first NUL byte, any case. Its IMF probe
#: needs ``<CompositionPlaylist``; that tag alone is refused here, which is stricter.
DASH_TAG, DASH_PROFILES = b"<mpd", (b"dash:profile", b"3gpp:pss:profile:dash1")
IMF_TAG = b"<compositionplaylist"
#: Extensions FFmpeg picks a script demuxer by (AviSynth, VapourSynth), when its build has one.
SCRIPT_SUFFIXES = (".avs", ".vpy")
#: Extensions FFmpeg picks a list demuxer by when its probe finds nothing better (a small file, or one behind an ID3 tag
#: longer than the probe): HLS, DASH and concat. A call names its media files by what they are.
LIST_SUFFIXES = (".m3u8", ".m3u", ".mpd", ".ffconcat")
#: ``refuse_lists`` reads an input's head in chunks of this size and stops at its first NUL byte: only the text before
#: it can match, and nearly every media format has a NUL in its first bytes.
PROBE_CHUNK_BYTES = 64 * 1024
#: The ID3v2 tags in a row ``list_kind_of`` steps over, as FFmpeg steps over every tag before a demuxer reads; more is
#: refused.
ID3_MAX_TAGS = 64


def id3_length(header: bytes) -> int | None:
    """The bytes of the ID3v2 tag ``header`` (at least its first 10 bytes) starts, footer included, as FFmpeg's
    ``ff_id3v2_match`` and ``ff_id3v2_tag_len`` read it; None when it starts none."""
    if (len(header) < 10 or header[:3] != b"ID3" or header[3] == 0xFF or header[4] == 0xFF
            or any(b & 0x80 for b in header[6:10])):
        return None
    return 10 + (header[6] << 21 | header[7] << 14 | header[8] << 7 | header[9]) + (10 if header[5] & 0x10 else 0)


def list_kind(head: bytes) -> str | None:
    """What kind of list of other files ``head`` (an input's first bytes) is to FFmpeg, or None for media. ID3v2 tags
    are skipped first, as FFmpeg skips them before a demuxer reads; a tag that runs past ``head`` is refused, since
    what follows it was not read. A byte-order mark and white space are skipped too (stricter than FFmpeg, which needs
    the signature at byte 0)."""
    for _ in range(ID3_MAX_TAGS + 1):
        size = id3_length(head)
        if size is None:
            break
        if size >= len(head):
            return "an ID3 tag longer than the bytes read before it"
        head = head[size:]
    else:
        return "more ID3 tags in a row than this check follows"
    text = head.split(b"\0", 1)[0]
    start = text.removeprefix(b"\xef\xbb\xbf").lstrip()
    for signature, kind in LIST_STARTS:
        if start.startswith(signature):
            return kind
    lowered = text.lower()
    if DASH_TAG in lowered and any(profile in lowered for profile in DASH_PROFILES):
        return "a DASH manifest"
    if IMF_TAG in lowered:
        return "an IMF playlist"
    return None


def list_kind_of(stream: Any) -> str | None:
    """``list_kind`` of an open input: every ID3v2 tag at its start stepped over by seeking (never read), then the text
    up to its first NUL byte or ``PROBE_HEAD_BYTES``, read ``PROBE_CHUNK_BYTES`` at a time."""
    offset = 0
    for _ in range(ID3_MAX_TAGS + 1):
        stream.seek(offset)
        size = id3_length(stream.read(10))
        if size is None:
            break
        offset += size
    else:
        return "more ID3 tags in a row than this check follows"
    stream.seek(offset)
    text = bytearray()
    while len(text) < PROBE_HEAD_BYTES:
        chunk = stream.read(min(PROBE_CHUNK_BYTES, PROBE_HEAD_BYTES - len(text)))
        if not chunk:
            break
        cut = chunk.find(b"\0")
        if cut >= 0:
            text += chunk[:cut]
            break
        text += chunk
    return list_kind(bytes(text))


def refuse_lists(call: WorkerCall, tree: Path, paths: Paths) -> None:
    """Before an op that may hand inputs to FFmpeg: no input is a playlist, a concat script, a manifest or a script
    FFmpeg would follow (``list_kind_of``, ``LIST_SUFFIXES``, ``SCRIPT_SUFFIXES``), ``OP_NOT_ALLOWED`` naming it.
    ``-protocol_whitelist file,pipe`` keeps FFmpeg off the network, but ``file`` names every file the op's user can
    read, so a list among the inputs could pull another file of the host into the outputs. Ops that run the caller's
    own code (``ops.RUNS_CALLER_CODE``) can read those files anyway, and ops that never hand an input to FFmpeg
    (``ops.INPUTS_NEVER_TO_FFMPEG``) have nothing to guard: both keep their inputs as given. Each head is read from the
    driver's copy (the store, never the op's private copy of an input, ``copy_input``) or, in the ``tree`` rule, through
    no link, before the op runs."""
    if call.op in ops.RUNS_CALLER_CODE or call.op in ops.INPUTS_NEVER_TO_FFMPEG:
        return
    for item in call.inputs:
        name = item["name"]
        if name.lower().endswith(SCRIPT_SUFFIXES):
            raise WorkerFailure("OP_NOT_ALLOWED", f"{name} is a script FFmpeg would run; this op reads media only", name)
        if name.lower().endswith(LIST_SUFFIXES):
            raise WorkerFailure("OP_NOT_ALLOWED", f"{name} is named as a list of other files; this op takes the media "
                                "files themselves", name)
        if call.output_rule == "tree":
            *folders, leaf = name.split("/")
            folder = open_folder(tree, folders) if BY_FD else None
            try:
                fd = os.open(leaf, LEAF_FLAGS, dir_fd=folder) if BY_FD else os.open(tree / name, LEAF_FLAGS)
            finally:
                if folder is not None:
                    os.close(folder)
        else:
            fd = os.open(paths.store / item["sha256"], LEAF_FLAGS)
        with os.fdopen(fd, "rb") as stream:
            kind = list_kind_of(stream)
        if kind is not None:
            raise WorkerFailure("OP_NOT_ALLOWED", f"{name} is {kind}, which names other files; this op takes the media "
                                "files themselves", name)


# -- transport: urllib to Blob, nothing else ---------------------------------------------------------------

def _retryable(error: BaseException) -> bool:
    if isinstance(error, urllib.error.HTTPError):
        return error.code in (408, 429) or error.code >= 500
    return isinstance(error, (urllib.error.URLError, OSError))


def _retry_delay_s(attempt: int, error: BaseException) -> float:
    if isinstance(error, urllib.error.HTTPError) and error.headers is not None:
        raw = error.headers.get("Retry-After")
        if raw:
            try:
                parsed = float(raw.strip())
                if parsed > 0:
                    return min(8.0, max(0.5, parsed))
            except ValueError:
                pass
    return min(8.0, 0.5 * 2 ** attempt)


def _transfer_timeout_s(size: int | None, *, cap: float | None = HTTP_TIMEOUT_S) -> float:
    """Per-request read/write timeout scaled to ``size`` so small-object stalls fail fast and retry."""
    if size is None or size < 0:
        return float(HTTP_TIMEOUT_S)
    scaled = SMALL_HTTP_TIMEOUT_S + size / MIN_TRANSFER_BPS
    if cap is not None:
        return min(float(cap), max(SMALL_HTTP_TIMEOUT_S, scaled))
    return max(SMALL_HTTP_TIMEOUT_S, scaled)


_held = threading.local()


def _connection(scheme: str, netloc: str, timeout: float) -> http.client.HTTPConnection:
    """A new connection to one Blob host (the contract test replaces it on hosts that allow no listener)."""
    if scheme == "https":
        return http.client.HTTPSConnection(netloc, timeout=timeout)
    return http.client.HTTPConnection(netloc, timeout=timeout)


def _request(method: str, url: str, *, data: Any = None, headers: Mapping[str, str] | None = None,
             timeout: float = HTTP_TIMEOUT_S, connect_timeout: float = CONNECT_TIMEOUT_S) -> tuple[int, Any, bytes]:
    """One request on this thread's kept-alive connection to the URL's host. Enforces a bounded TCP+TLS
    ``connect_timeout`` on fresh connections, refreshes live socket timeouts on reused connections, and drops
    connections idle longer than ``KEEPALIVE_MAX_IDLE_S``. A status of 400 or more raises ``urllib.error.HTTPError``
    and a lost connection ``urllib.error.URLError``, so ``_with_retries`` treats both as before; the connection is
    dropped after any failure and the next try opens a fresh one."""
    parts = urllib.parse.urlsplit(url)
    target = parts.path + ("?" + parts.query if parts.query else "")
    held = getattr(_held, "connections", None)
    if held is None:
        held = _held.connections = {}
    key = (parts.scheme, parts.netloc)
    now = time.monotonic()
    entry = held.get(key)
    connection = None
    if entry is not None:
        old_conn, last_used = entry
        if now - last_used > KEEPALIVE_MAX_IDLE_S:
            held.pop(key, None)
            with contextlib.suppress(OSError, http.client.HTTPException):
                old_conn.close()
        else:
            connection = old_conn
    connect_limit = min(float(connect_timeout), float(timeout))
    if connection is None:
        connection = _connection(parts.scheme, parts.netloc, connect_limit)
        held[key] = (connection, now)
    try:
        if getattr(connection, "sock", None) is None and callable(getattr(connection, "connect", None)):
            connection.timeout = connect_limit
            connection.connect()
        connection.timeout = timeout
        sock = getattr(connection, "sock", None)
        if sock is not None and callable(getattr(sock, "settimeout", None)):
            sock.settimeout(timeout)
        connection.request(method, target, body=data, headers=dict(headers or {}))
        response = connection.getresponse()
        body = response.read()
    except (OSError, http.client.HTTPException) as error:
        held.pop(key, None)
        with contextlib.suppress(OSError, http.client.HTTPException):
            connection.close()
        raise urllib.error.URLError(error) from None
    if (response.getheader("Connection") or "").lower() == "close":
        held.pop(key, None)
        with contextlib.suppress(OSError, http.client.HTTPException):
            connection.close()
    else:
        held[key] = (connection, time.monotonic())
    if response.status >= 400:
        raise urllib.error.HTTPError(url, response.status, response.reason, response.headers, None)
    return response.status, response.headers, body


def _parallel(action, items: list, *, ways: int = TRANSFERS) -> list:
    """``action(item)`` for each item, ``ways`` (``TRANSFERS``) at a time; results in order. The first item's failure,
    in order, is the one raised, after every started transfer has ended."""
    if len(items) <= 1 or ways <= 1:
        return [action(item) for item in items]
    with ThreadPoolExecutor(max_workers=ways) as pool:
        futures = [pool.submit(action, item) for item in items]
    return [future.result() for future in futures]


def _with_retries(action, describe: str):
    """Run ``action(attempt)``; retry three times on a 408/429/5xx answer or a connection error."""
    for attempt in range(RETRIES + 1):
        try:
            return action(attempt)
        except (urllib.error.URLError, OSError) as error:
            if attempt == RETRIES or not _retryable(error):
                raise
            time.sleep(_retry_delay_s(attempt, error))
    raise AssertionError(describe)


def fetch_whole(url: str, target: Path, meter: Meter, *, timeout: float = HTTP_TIMEOUT_S) -> str:
    """One object to ``target`` (atomically); its sha256."""
    def get(_attempt: int) -> bytes:
        return _request("GET", url, timeout=timeout)[2]

    data = _with_retries(get, url)
    meter.add(into=len(data))
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    partial.write_bytes(data)
    partial.replace(target)
    return hashlib.sha256(data).hexdigest()


def download(item: Mapping[str, Any], target: Path, meter: Meter, *, ways: int = 1) -> None:
    """An input by its link, in ranges, checked for size and sha256, written atomically. The first range is read
    alone (a link that answers it whole, with 200, is read whole); the rest move ``ways`` at a time, each range
    ``RANGE_BYTES`` at most and split so ``ways`` connections share the input, written at its offset, and the file is
    hashed once it is whole. A link that cannot be read is ``INPUT_UNREADABLE``; bytes that are not the declared ones
    are ``INPUT_HASH_MISMATCH``."""
    name, size, want = item["name"], int(item["bytes"]), item["sha256"]
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    piece = max(MIN_RANGE_BYTES, min(RANGE_BYTES, -(-size // max(1, ways)))) if ways > 1 else RANGE_BYTES
    ranges = [(offset, min(offset + piece, size) - 1) for offset in range(0, size, piece)]

    def get(offset: int, end: int) -> tuple[bytes, bool]:
        span_timeout = _transfer_timeout_s(end - offset + 1)

        def once(_attempt: int) -> tuple[bytes, bool]:
            status, headers, body = _request("GET", item["url"], headers={"Range": f"bytes={offset}-{end}"},
                                             timeout=span_timeout)
            whole = status == 200 and offset == 0 and len(body) == size
            total = (headers.get("Content-Range") or "").rpartition("/")[2]
            if not whole and (status != 206 or total != str(size) or len(body) != end - offset + 1):
                raise WorkerFailure("INPUT_HASH_MISMATCH", f"{name} is not {size} bytes at its link", name)
            return body, whole
        return _with_retries(once, name)

    try:
        with partial.open("wb") as out:
            if ranges:
                body, whole = get(*ranges[0])
                out.write(body)
                meter.add(into=len(body))
                rest = [] if whole else ranges[1:]
                fd, lock = out.fileno(), threading.Lock()

                def fetch(span: tuple[int, int]) -> None:
                    data, _whole = get(*span)
                    with lock:
                        os.pwrite(fd, data, span[0])
                    meter.add(into=len(data))

                _parallel(fetch, rest, ways=max(1, ways))
    except urllib.error.HTTPError as error:
        partial.unlink(missing_ok=True)
        if error.code == 416 and size > 0:
            raise WorkerFailure("INPUT_HASH_MISMATCH", f"{name} is shorter than {size} bytes at its link", name) from None
        raise WorkerFailure("INPUT_UNREADABLE", f"{name} could not be read: HTTP {error.code}", name) from None
    except (urllib.error.URLError, OSError) as error:
        partial.unlink(missing_ok=True)
        raise WorkerFailure("INPUT_UNREADABLE", f"{name} could not be read: {error}", name) from None
    except WorkerFailure:
        partial.unlink(missing_ok=True)
        raise
    if partial.stat().st_size != size or file_sha256(partial) != want:
        partial.unlink(missing_ok=True)
        raise WorkerFailure("INPUT_HASH_MISMATCH", f"{name} is not the declared bytes {want[:12]}", name)
    partial.replace(target)


def _reading(source: Any) -> Any:
    """A file to send: a path (the driver's own, such as the log) opened, or an output's stream as ``collect`` handed it
    (the descriptor it checked and hashed, never opened again by its path), rewound."""
    if isinstance(source, (str, os.PathLike)):
        return open(source, "rb")
    source.seek(0)
    return contextlib.nullcontext(source)


def _size(source: Any) -> int:
    return os.stat(source).st_size if isinstance(source, (str, os.PathLike)) else os.fstat(source.fileno()).st_size


def put_whole(slot: Mapping[str, Any], data_path: Any, meter: Meter, *, data: bytes | None = None) -> None:
    """One PUT of the whole file to a ``put`` slot (``x-ms-blob-type: BlockBlob``), bounded by the slot's
    ``max_bytes``, retried on a 5xx answer or a lost connection. ``data_path`` is a path or an open stream."""
    url, max_bytes = slot.get("url"), int(slot["max_bytes"])
    size = len(data) if data is not None else _size(data_path)
    if size > max_bytes:
        raise WorkerFailure("OUTPUT_TOO_LARGE", f"an output of {size} bytes is past its slot's {max_bytes}")
    headers = {"x-ms-blob-type": "BlockBlob", "Content-Type": "application/octet-stream", "Content-Length": str(size)}

    req_timeout = max(_transfer_timeout_s(size, cap=HTTP_TIMEOUT_S), size / 4e6)

    def put(_attempt: int) -> None:
        if data is not None:
            _request("PUT", url, data=data, headers=headers, timeout=req_timeout)
            return
        with _reading(data_path) as stream:
            _request("PUT", url, data=stream, headers=headers, timeout=req_timeout)
    try:
        _with_retries(put, "put")
    except urllib.error.HTTPError as error:
        raise WorkerFailure("OUTPUT_SLOT_UNWRITABLE", f"a slot refused the output: HTTP {error.code}") from None
    except (urllib.error.URLError, OSError) as error:
        raise WorkerFailure("UNKNOWN_OUTCOME", f"an output did not reach its slot: {error}") from None
    meter.add(out=size)


def write_slot(slot: Mapping[str, Any], data_path: Any, meter: Meter, *, data: bytes | None = None) -> None:
    """An output into its slot by the slot's kind."""
    if slot.get("kind") == "put":
        put_whole(slot, data_path, meter, data=data)
    else:
        append(slot, data_path, meter, data=data)


def append(slot: Mapping[str, Any], data_path: Any, meter: Meter, *, data: bytes | None = None) -> None:
    """Append bytes to one pre-created staging object (``PUT …&comp=appendblock``), 4 MiB per block, each
    bound by ``x-ms-blob-condition-maxsize`` and placed by ``x-ms-blob-condition-appendpos``. A 412 on a retry
    for the position means the earlier try landed; any other 412 is ``OUTPUT_TOO_LARGE``."""
    url, max_bytes = slot.get("url"), int(slot["max_bytes"])
    if not isinstance(url, str) or not url:
        raise WorkerFailure("OUTPUT_SLOT_UNWRITABLE", "a slot carries no link")
    if "comp=appendblock" not in url:
        url += ("&" if "?" in url else "?") + "comp=appendblock"

    def blocks():
        if data is not None:
            for start in range(0, len(data), BLOCK_BYTES):
                yield data[start:start + BLOCK_BYTES]
            return
        with _reading(data_path) as stream:
            yield from iter(lambda: stream.read(BLOCK_BYTES), b"")

    offset = 0
    for block in blocks():
        def put(attempt: int, block=block, offset=offset) -> None:
            headers = {"Content-Type": "application/octet-stream", "x-ms-blob-condition-appendpos": str(offset),
                       "x-ms-blob-condition-maxsize": str(max_bytes)}
            try:
                _request("PUT", url, data=block, headers=headers, timeout=_transfer_timeout_s(len(block)))
            except urllib.error.HTTPError as error:
                if error.code != 412:
                    raise
                if attempt > 0 and error.headers.get("x-ms-error-code") == "AppendPositionConditionNotMet":
                    return
                raise WorkerFailure("OUTPUT_TOO_LARGE", f"a slot refused bytes past its {max_bytes}-byte bound") from None

        try:
            _with_retries(put, "append")
        except urllib.error.HTTPError as error:
            raise WorkerFailure("OUTPUT_SLOT_UNWRITABLE", f"a slot refused an append: HTTP {error.code}") from None
        except (urllib.error.URLError, OSError) as error:
            raise WorkerFailure("UNKNOWN_OUTCOME", f"an append did not reach its slot: {error}") from None
        offset += len(block)
        meter.add(out=len(block))


# -- egress ------------------------------------------------------------------------------------------------

def probe_egress() -> None:
    """Passes when no probed host answers 2xx: a connection error, a TLS failure (no session with the host's
    certificate) or a non-2xx answer from the egress proxy. A 2xx is ``EGRESS_POLICY_UNVERIFIED``. The hosts are
    asked side by side, so a host that never answers costs ``PROBE_TIMEOUT_S`` once, not once per host."""
    def ask(url: str) -> int | None:
        try:
            request = urllib.request.Request(url, headers=PROBE_HEADERS)
            with urllib.request.urlopen(request, timeout=PROBE_TIMEOUT_S) as response:
                return response.status
        except (urllib.error.URLError, OSError, ValueError):   # HTTPError (a non-2xx) is a URLError
            return None

    with ThreadPoolExecutor(max_workers=max(1, len(PROBE_URLS))) as pool:
        answers = list(pool.map(ask, PROBE_URLS))
    for url, status in zip(PROBE_URLS, answers):
        if status is not None and 200 <= status < 300:
            raise WorkerFailure("EGRESS_POLICY_UNVERIFIED", f"{url} answered {status}: this worker has a route out")


def _boot_id() -> str:
    """This machine's boot, so a pass never outlives the box it was measured on (a snapshot restores files, not this)."""
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except OSError:
        return ""


def _egress_mark(egress: Any) -> str:
    """What a pass is bound to: this boot and the exact egress policy the tier read back on the box before this call
    (``call.egress_expected``). A box's policy is set at its create, but a reopen may add a host rule
    (``sandbox.set_egress``), so a pass measured under one policy never stands for another."""
    boot = _boot_id()
    if not boot:
        return ""
    policy = hashlib.sha256(json.dumps(egress, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return f"{boot} {policy}"


def egress_probed_here(paths: Paths, egress: Any) -> bool:
    """Whether a call on this machine, in this boot and under this same egress policy, already passed the egress
    probe. The probe waits out ``PROBE_TIMEOUT_S`` on a closed box, which was 3.0 s of every call on a machine already
    proven closed (prod, 14 Nov 2026: 16 of 16 items, 68% of a warm small job's engine time). A machine serves one
    tenant and scope (``dispatcher._take_idle_machine``), and a pass binds the policy itself, not the tenant. Only the
    driver (root) can write the mark; a failed probe writes none."""
    mark = _egress_mark(egress)
    try:
        return bool(mark) and paths.egress_mark.read_text().strip() == mark
    except OSError:
        return False


def mark_egress_probed(paths: Paths, egress: Any) -> None:
    mark = _egress_mark(egress)
    if not mark:
        return
    try:
        paths.egress_mark.parent.mkdir(parents=True, exist_ok=True)
        partial = paths.egress_mark.with_name(f"{paths.egress_mark.name}.{os.getpid()}.part")
        partial.write_text(mark + "\n")
        os.chmod(partial, 0o600)
        os.replace(partial, paths.egress_mark)
    except OSError:
        pass   # the next call probes again


# -- the working tree --------------------------------------------------------------------------------------

def remove_strays(tree: Path, keep: set[str]) -> list[str]:
    """Delete everything under ``tree`` that is not a regular file at an input's path: files from an earlier
    call, links, and folders left empty."""
    tree.mkdir(parents=True, exist_ok=True)
    removed = []
    if BY_FD:   # the warm project is the op's: each entry judged and removed by its folder's descriptor, never a path
        for folder, dirs, names, dir_fd in os.fwalk(tree, topdown=False, follow_symlinks=False):
            base = Path(folder).relative_to(tree)
            for name in names + dirs:
                rel = (base / name).as_posix()
                try:
                    found = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
                except FileNotFoundError:
                    continue
                if stat.S_ISDIR(found.st_mode):
                    with contextlib.suppress(OSError):   # only a folder left empty goes
                        os.rmdir(name, dir_fd=dir_fd)
                elif not stat.S_ISREG(found.st_mode) or rel not in keep:
                    os.unlink(name, dir_fd=dir_fd)
                    removed.append(rel)
        return removed
    for folder, dirs, names in os.walk(tree, topdown=False):
        base = Path(folder)
        for name in names + dirs:
            path = base / name
            rel = path.relative_to(tree).as_posix()
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                path.unlink()
                removed.append(rel)
            elif path.is_file():
                if rel not in keep:
                    path.unlink()
                    removed.append(rel)
            elif not any(path.iterdir()):
                path.rmdir()
    return removed


def _stat(path: Path) -> tuple[int, int]:
    st = path.stat()
    return st.st_size, st.st_mtime_ns


def _load_cache(path: Path) -> dict[str, dict]:
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return doc if isinstance(doc, dict) else {}


def _save_cache(path: Path, state: Mapping[str, Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    partial.write_text(json.dumps(state, sort_keys=True))
    partial.replace(path)


def stored(item: Mapping[str, Any], store: Path, meter: Meter, *, ways: int = 1) -> bool:
    """The input's bytes at ``store/<sha256>``, hash-checked on this use; True when this call fetched them. Under an
    exclusive lock on the hash, so two calls on one machine asking for it at once wait for one download; bytes there
    that no longer match (a call changed its linked copy in place) are fetched again. Where the op drops to ``OP_UID``
    the stored file stays the driver's and read-only (``hand_to_op`` never hands a file with a second name), so no op
    can change it between this check and another call's use; one that is not the driver's (handed by an older
    driver) is fetched again as a new file."""
    sha, size = item["sha256"], int(item["bytes"])
    if not protocol.SHA256_RE.fullmatch(sha):
        raise WorkerFailure("BAD_REQUEST", f"{item['name']} names no sha256", item["name"])
    store.mkdir(parents=True, exist_ok=True)
    blob = store / sha
    held = isolated()
    with (store / f"{sha}.lock").open("a") as lock:
        processes.lock(lock)
        if (blob.is_file() and not blob.is_symlink() and blob.stat().st_size == size
                and (not held or blob.stat().st_uid == os.geteuid()) and file_sha256(blob) == sha):
            return False
        blob.unlink(missing_ok=True)
        download(item, blob, meter, ways=ways)
        if held:
            os.chmod(blob, 0o444)
        return True


def link_input(blob: Path, target: Path, tree: Path | None = None) -> os.stat_result | None:
    """``target`` becomes a hard link of the stored input (one inode, no copy), or a copy where the file system makes
    no hard link (FAT, exFAT, another volume). With ``tree`` (the folder ``target`` is under, which an earlier op may
    have written) every folder on the way is opened through no link and the link is made by its descriptor."""
    if tree is not None and BY_FD:
        *folders, leaf = target.relative_to(tree).parts
        folder = open_folder(tree, folders, make=True)
        try:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(leaf, dir_fd=folder)
            try:
                os.link(blob, leaf, dst_dir_fd=folder)
            except (OSError, NotImplementedError) as error:   # NotImplementedError: a Python without linkat
                if isinstance(error, OSError) and error.errno not in (errno.EXDEV, errno.EPERM, errno.ENOTSUP,
                                                                      errno.EMLINK):
                    raise
                out = os.open(leaf, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o666, dir_fd=folder)
                with open(blob, "rb") as source, os.fdopen(out, "wb") as copy:
                    shutil.copyfileobj(source, copy)
            return os.stat(leaf, dir_fd=folder, follow_symlinks=False)
        finally:
            os.close(folder)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.unlink(missing_ok=True)
    try:
        os.link(blob, target)
    except OSError as error:
        # only where this file system or volume makes no hard link; any other failure is the call's to hear
        if error.errno not in (errno.EXDEV, errno.EPERM, errno.ENOTSUP, errno.EMLINK) and os.name != "nt":
            raise
        shutil.copyfile(blob, target)


#: Linux's ``FICLONE`` ioctl (``_IOW(0x94, 9, int)``): the target file shares the source's extents copy-on-write
#: (btrfs, XFS with reflinks, bcachefs, overlayfs over one of those), so a private copy costs no bytes until it is
#: written. Elsewhere the ioctl fails and the bytes are copied.
FICLONE = 0x40049409


def _clone(source_fd: int, target_fd: int) -> bool:
    """``target_fd`` made a reflink clone of ``source_fd``; False (nothing written) where the host has no ``fcntl``,
    or the file system or kernel makes no clone (another volume, ext4, tmpfs, overlayfs on ext4, macOS, Windows)."""
    try:
        import fcntl  # noqa: PLC0415 - POSIX only; Windows copies
    except ImportError:
        return False
    try:
        fcntl.ioctl(target_fd, FICLONE, source_fd)
    except (OSError, ValueError, OverflowError):
        return False
    return True


def copy_input(blob: Path, target: Path, tree: Path | None = None) -> os.stat_result | None:
    """``target`` becomes a private copy of the stored input: a new file of its own (one name, no link to the store),
    made by a reflink clone where the file system supports one (``_clone``), else by copying the bytes. It is given
    to the op's user with the rest of the call's tree (``hand_to_op``: a file with one name is the op's), so an op that
    edits it in place changes its own copy and never ``store/<sha256>``. With ``tree`` every folder on the way is opened
    through no link, as ``link_input`` does. The cost is the copy: each such input is written once per call (once per
    item of a call with items), where a link costs nothing; ``ops.private_inputs`` keeps it to the ops that run the
    caller's own code."""
    def fill(out_fd: int) -> None:
        with open(blob, "rb") as source:
            if _clone(source.fileno(), out_fd):
                return
            with os.fdopen(os.dup(out_fd), "wb") as copy:
                shutil.copyfileobj(source, copy, 1024 * 1024)

    if tree is not None and BY_FD:
        *folders, leaf = target.relative_to(tree).parts
        folder = open_folder(tree, folders, make=True)
        try:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(leaf, dir_fd=folder)
            out = os.open(leaf, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW | getattr(os, "O_CLOEXEC", 0), 0o644,
                          dir_fd=folder)
            try:
                fill(out)
            finally:
                os.close(out)
            return os.stat(leaf, dir_fd=folder, follow_symlinks=False)
        finally:
            os.close(folder)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.unlink(missing_ok=True)
    out = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW | getattr(os, "O_BINARY", 0), 0o644)
    try:
        fill(out)
    finally:
        os.close(out)
    return None


def materialize(call: WorkerCall, tree: Path, paths: Paths, meter: Meter, log: Log) -> dict[str, dict]:
    """Every input at ``tree/<path>``, hash-checked; nothing else under ``tree``. The kernel worker (the
    ``tree`` rule) skips a file its cache says already holds that sha with an unchanged size and mtime; a one-use op's
    inputs come from the machine's store (``stored``), linked into the call's own tree.
    Returns ``{path: {sha256, size, mtime_ns}}`` for the tree as the op will find it."""
    wanted = {item["name"]: item for item in call.inputs}
    for path in wanted:
        if not protocol.valid_path(path):
            raise WorkerFailure("BAD_REQUEST", f"{path!r} is not a relative path")
    removed = remove_strays(tree, set(wanted))
    if removed:
        log.line(f"removed {len(removed)} stray files before the op")
    if call.output_rule != "tree":
        state = _materialize_stored(wanted, tree, paths, meter, log, private=private_inputs(call))
        refuse_lists(call, tree, paths)
        return state
    cache = _load_cache(paths.cache)
    state: dict[str, dict] = {}
    missing = []
    rehashed = 0
    for path, item in sorted(wanted.items()):
        target = tree / path
        known = cache.get(path)
        if not isinstance(known, dict) or known.get("sha256") != item["sha256"]:
            missing.append((path, item))
        elif known.get("verified") is False:
            # Left by a call that ended before ``collect`` hashed its tree again: held, but vouched for by no size
            # and mtime. Read again here, by descriptor, and kept only when its bytes still hash to the input's.
            held = _held_sha(tree, path)
            if held is not None and held[0] == item["sha256"]:
                state[path] = {"sha256": item["sha256"], "size": held[1].st_size, "mtime_ns": held[1].st_mtime_ns}
                rehashed += 1
            else:
                missing.append((path, item))
        elif (target.is_file() and not target.is_symlink()
                and _stat(target) == (known.get("size"), known.get("mtime_ns"))):
            state[path] = {"sha256": known["sha256"], "size": known["size"], "mtime_ns": known["mtime_ns"]}
        else:
            missing.append((path, item))

    # TRANSFERS connections in all: inputs fetched side by side share them, and a lone input uses them all
    ways = max(1, TRANSFERS // max(1, len(missing)))

    # The project is the op's, so an input (and its .part) is written in the driver's own folder and only then renamed
    # into the tree by descriptor (place_input): root never opens a file for writing inside a tree the op can change.
    incoming = paths.work / ".render" / "incoming" / call.call_id

    def fetch(entry: tuple[str, Mapping[str, Any]]) -> os.stat_result | None:
        path, item = entry
        if not BY_FD:
            download(item, tree / path, meter, ways=ways)
            return None
        held = incoming / hashlib.sha256(path.encode()).hexdigest()
        download(item, held, meter, ways=ways)
        try:
            return place_input(held, tree, path)
        except OSError as error:   # a link or a file where a folder on the way should be: placed nowhere else
            raise WorkerFailure("INPUT_UNREADABLE", f"{path} could not be placed in the tree: {error.strerror}",
                                path) from None

    began = time.monotonic()
    shutil.rmtree(incoming, ignore_errors=True)
    try:
        placed = _parallel(fetch, missing)
    finally:
        shutil.rmtree(incoming, ignore_errors=True)
    for (path, item), found in zip(missing, placed):
        size, mtime_ns = (found.st_size, found.st_mtime_ns) if found is not None else _stat(tree / path)
        state[path] = {"sha256": item["sha256"], "size": size, "mtime_ns": mtime_ns}
    fetched = len(missing)
    # Every input is now the op's to write, and its size and mtime the op's to set: until ``collect`` has hashed them
    # again after the op, the cache vouches for none of them by size and mtime. Each is saved ``verified: false``: a
    # call that fails or is killed before ``collect`` leaves the next call to hash it again on local disk (above),
    # never to trust a size and mtime the op could have put back, and never to fetch the whole tree again.
    _save_cache(paths.cache, {path: {**entry, "verified": False} for path, entry in state.items()})
    refuse_lists(call, tree, paths)
    log.line(f"materialized {len(wanted)} inputs ({fetched} fetched, {len(wanted) - fetched} already held"
             f"{f', {rehashed} of them hashed again' if rehashed else ''}) in {time.monotonic() - began:.3f} s")
    return state


def _held_sha(tree: Path, rel: str) -> tuple[str, os.stat_result] | None:
    """The sha256 and ``fstat`` of the regular file at ``tree/rel``, read as ``collect`` reads the op's tree: each
    folder opened through no link (``open_folder``), the file O_NOFOLLOW from its folder's descriptor, hashed from that
    descriptor; None when it is missing, a link, not a regular file, ``borrowed`` or cannot be opened."""
    *folders, leaf = rel.split("/")
    try:
        if BY_FD:
            folder = open_folder(tree, folders)
            try:
                fd = os.open(leaf, LEAF_FLAGS, dir_fd=folder)
            finally:
                os.close(folder)
        else:
            if (tree / rel).is_symlink():
                return None
            fd = os.open(tree / rel, os.O_RDONLY | getattr(os, "O_BINARY", 0))
    except OSError:
        return None
    with os.fdopen(fd, "rb") as stream:
        found = os.fstat(stream.fileno())
        if not stat.S_ISREG(found.st_mode) or borrowed(found):
            return None
        return _stream_sha(stream, found.st_size), found


def place_input(held: Path, tree: Path, rel: str) -> os.stat_result:
    """``held`` (a checked input in the driver's own folder) renamed to ``tree/rel``: each folder on the way opened, or
    made, through no link, the rename made between descriptors, so a link planted in the tree can never take the file
    elsewhere. What is now at ``rel``, by its own ``lstat``."""
    *folders, leaf = rel.split("/")
    folder = open_folder(tree, folders, make=True)
    try:
        os.replace(held, leaf, dst_dir_fd=folder)
        return os.stat(leaf, dir_fd=folder, follow_symlinks=False)
    finally:
        os.close(folder)


def private_inputs(call: WorkerCall) -> bool:
    """Whether this call's stored inputs reach its op as private writable copies (``copy_input``) instead of read-only
    links to the store (``link_input``): ``ops.private_inputs``, the ops that run the caller's own code."""
    return ops.private_inputs(call.op)


def _materialize_stored(wanted: Mapping[str, Mapping[str, Any]], tree: Path, paths: Paths, meter: Meter,
                        log: Log, *, private: bool = False) -> dict[str, dict]:
    """A one-use op's inputs: each distinct hash stored once (``stored``, ``TRANSFERS`` connections shared as in
    ``materialize``), then linked at every path that names it, or, with ``private`` (an op running the caller's own
    code, which may edit an input in place), copied there (``copy_input``) so no write of the op's reaches the store.
    The download and the hash check are the same either way: the copy is made from the checked store file."""
    by_sha = {item["sha256"]: item for _path, item in sorted(wanted.items())}
    ways = max(1, TRANSFERS // max(1, len(by_sha)))
    began = time.monotonic()
    fetched = sum(_parallel(lambda item: stored(item, paths.store, meter, ways=ways), list(by_sha.values())))
    place = copy_input if private else link_input
    state: dict[str, dict] = {}
    for path, item in sorted(wanted.items()):
        placed = place(paths.store / item["sha256"], tree / path, tree)
        size, mtime_ns = (placed.st_size, placed.st_mtime_ns) if placed is not None else _stat(tree / path)
        state[path] = {"sha256": item["sha256"], "size": size, "mtime_ns": mtime_ns}
    log.line(f"materialized {len(wanted)} inputs ({fetched} fetched, {len(by_sha) - fetched} already held"
             f"{', each a private copy' if private else ''}) in {time.monotonic() - began:.3f} s")
    return state


def _walk_files(tree: Path):
    for folder, _dirs, names in os.walk(tree):
        for name in names:
            path = Path(folder) / name
            if path.is_file() and not path.is_symlink():
                yield path.relative_to(tree).as_posix(), path


def collect(call: WorkerCall, paths: Paths, before: Mapping[str, Mapping[str, Any]]) -> tuple[list[dict], list[str]]:
    """Outputs by the op's rule, each ``{path, sha256, size_bytes, media_type, file?, ref?}``, and the
    ``declared`` rule's ignored paths. ``tree``: every file the op changed or created under ``/work/project``.
    ``declared``: every file at a declared path in the call's
    ``scratch``, copied into the call's ``project/<path>`` (``Paths.collected``); whatever else the op wrote is
    ignored."""
    by_sha: dict[str, str] = {}
    for item in sorted([*call.inputs, *([call.code] if call.code else [])], key=lambda i: i["name"]):
        by_sha.setdefault(item["sha256"], item["name"])
    # Every file is read through tree_files (see "the op's trees, by descriptor") and copied, as it is hashed and no
    # further than its size when opened, into a folder of the driver's own (_copy_out): an upload's row carries that
    # copy, which no process of the op's user can change, so what reaches a slot is the bytes that were hashed. At most
    # one copy per slot stays open: past that the call fails anyway.
    room = len(call.slots) - 1
    # The store's own inodes are read here only where the op got them as read-only links. A privately copied input
    # (``copy_input``) is the op's file like any it wrote: read by descriptor and hashed from that read, never taken
    # to hold its declared bytes; so is every tree-rule input, which the op owns (``_hand_paths``).
    allowed = (frozenset() if call.output_rule == "tree" or private_inputs(call) else
               frozenset(_inode(paths.store / item["sha256"]) for item in call.inputs) - {None})
    given = {item["name"] for item in call.inputs}
    chosen: dict[str, tuple[str, int, Any]] = {}   # rel: (sha256, size, stream or None)
    ignored: list[str] = []

    def keep(rel: str, sha: str, size: int, stream: Any) -> None:
        if sha in by_sha or sum(1 for _s, _n, f in chosen.values() if f is not None) >= room:
            stream.close()
            stream = None
        chosen[rel] = (sha, size, stream)

    try:
        if call.output_rule == "tree":
            state: dict[str, dict] = {}
            refused: list[str] = []
            filed = paths.run / "collected"   # run/ is root's, 0700 (hand_to_op), and never the op's
            shutil.rmtree(filed, ignore_errors=True)
            filed.mkdir(parents=True)
            for rel, stream, found in tree_files(paths.project, allowed):
                with stream:
                    prior, size = before.get(rel), found.st_size
                    if prior is not None and (size, found.st_mtime_ns) == (prior["size"], prior["mtime_ns"]):
                        # Size and mtime are the op's to set: an input of this call, which the op owns and may have
                        # rewritten and dated back, is hashed again before the cache says it still holds its sha256
                        # (the next call naming that hash would skip its download and read other bytes).
                        if rel not in given or _stream_sha(stream, size) == prior["sha256"]:
                            state[rel] = dict(prior)
                            continue
                    sha, copy = _copy_out(stream, filed, rel, limit=size)
                copied = os.fstat(copy.fileno()).st_size
                state[rel] = {"sha256": sha, "size": copied, "mtime_ns": found.st_mtime_ns}
                if (prior or {}).get("sha256") == sha or not protocol.output_allowed("tree", (), rel):
                    if (prior or {}).get("sha256") != sha:
                        refused.append(rel)
                    copy.close()
                    (filed / rel).unlink()
                else:
                    keep(rel, sha, copied, copy)
            if refused:
                raise WorkerFailure("OUTPUT_NOT_ALLOWED", f"{call.op} wrote {min(refused)}, which is not a tree path")
            _save_cache(paths.cache, state)
        else:
            filed = paths.collected
            shutil.rmtree(filed, ignore_errors=True)
            filed.mkdir(parents=True)
            for rel, stream, found in tree_files(paths.scratch, allowed):
                with stream:
                    prior = before.get(rel)
                    if protocol.output_allowed("declared", call.declared_outputs, rel):
                        sha, copy = _copy_out(stream, filed, rel, limit=found.st_size)
                        keep(rel, sha, os.fstat(copy.fileno()).st_size, copy)
                    elif prior is None or (found.st_size, found.st_mtime_ns) != (prior["size"], prior["mtime_ns"]):
                        ignored.append(rel)
        outputs = []
        for rel in sorted(chosen):
            sha, size, stream = chosen[rel]
            row = {"path": rel, "sha256": sha, "size_bytes": size, "media_type": media_type(rel)}
            if sha in by_sha:
                row["ref"] = by_sha[sha]
            else:
                row["file"] = stream
            outputs.append(row)
        uploads = [row for row in outputs if "file" in row]
        if len(uploads) > room:
            raise WorkerFailure("OUTPUT_SLOTS_EXCEEDED", f"{call.op} wrote {len(uploads)} files to upload; it has {room} slots")
        for k, row in enumerate(uploads):
            if row["size_bytes"] > int(call.slots[k]["max_bytes"]):
                raise WorkerFailure("OUTPUT_TOO_LARGE", f"{row['path']} is {row['size_bytes']} bytes")
            row["slot"] = k
    except BaseException:
        for _sha, _size, stream in chosen.values():
            if stream is not None:
                stream.close()
        raise
    return outputs, sorted(ignored)


#: The longest a failed call spends handing back its finished files. The engine waits ``dispatcher.WALL_GRACE_S``
#: (120 s) past the wall for the exit, and the log and the result still follow these files.
KEEP_S = 30.0


def keep_finished(call: WorkerCall, paths: Paths, before: Mapping[str, Mapping[str, Any]], meter: Meter,
                  log: Any) -> list[dict]:
    """The files a stopped or failed script had moved into ``protocol.KEEP_DIR``, uploaded: ``collect``'s rows for that
    folder alone, as many as have a slot and fit it. Read as ``collect`` reads: by descriptor, a link passed over,
    copied into the driver's own folder and hashed from that copy. What has not landed after ``KEEP_S`` is left out
    and the log says so. It never raises: the call's own failure is what its caller hears."""
    ends, landed, said, guard = time.monotonic() + KEEP_S, [], [], threading.Lock()
    given = {item["sha256"]: item["name"] for item in call.inputs}
    tree = paths.project if call.output_rule == "tree" else paths.scratch
    allowed = (frozenset() if call.output_rule == "tree" or private_inputs(call) else
               frozenset(_inode(paths.store / item["sha256"]) for item in call.inputs) - {None})
    slots = call.slots[:-1]   # the last is the log's

    def hand_back() -> None:
        filed, used = paths.run / "kept", 0
        shutil.rmtree(filed, ignore_errors=True)
        filed.mkdir(parents=True)
        for rel, stream, found in tree_files(tree, allowed):
            with stream:
                if (not rel.startswith(protocol.KEEP_DIR) or time.monotonic() >= ends
                        or not protocol.output_allowed(call.output_rule, call.declared_outputs, rel)):
                    continue
                try:
                    digest, copy = _copy_out(stream, filed, rel, limit=found.st_size)
                    with copy:
                        row = {"path": rel, "sha256": digest, "size_bytes": os.fstat(copy.fileno()).st_size,
                               "media_type": media_type(rel)}
                        if (before.get(rel) or {}).get("sha256") == digest:
                            continue   # an input the call was given there and left as it was
                        if digest in given:
                            row["ref"] = given[digest]
                        elif used >= len(slots) or row["size_bytes"] > int(slots[used]["max_bytes"]):
                            said.append(f"{rel} has no slot it fits")
                            continue
                        else:
                            row["slot"], used = used, used + 1   # spent whether or not the upload lands
                            write_slot(slots[row["slot"]], copy, meter)
                except (WorkerFailure, OSError) as error:
                    said.append(f"{rel}: {error}")
                    continue
                finally:
                    (filed / rel).unlink(missing_ok=True)
            with guard:
                landed.append(row)

    def work() -> None:
        try:
            hand_back()
        except Exception as error:  # noqa: BLE001 - keeping never replaces the failure it follows
            said.append(f"{type(error).__name__}: {error}")

    # A thread the exit does not wait for: a transfer that hangs ends with this process, not with the grace.
    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(max(0.0, ends - time.monotonic()))
    if thread.is_alive():
        said.append(f"stopped after {KEEP_S:.0f} s")
    with guard:
        rows = sorted(landed, key=lambda row: row["path"])
    if rows or said:
        log.line(f"{len(rows)} finished files kept from {protocol.KEEP_DIR}" + "".join(f"; {s}" for s in list(said)[:8]))
    return rows


def _inode(path: Path) -> tuple[int, int] | None:
    try:
        found = os.lstat(path)
    except OSError:
        return None
    return found.st_dev, found.st_ino


def _stream_sha(stream: Any, limit: int) -> str:
    """The sha256 of an open file's first ``limit`` bytes (its size when opened), read from its start; the stream is
    left where ``_copy_out`` can read it again (it seeks to 0 itself)."""
    digest = hashlib.sha256()
    stream.seek(0)
    left = limit
    while left > 0:
        chunk = stream.read(min(1024 * 1024, left))
        if not chunk:
            break
        left -= len(chunk)
        digest.update(chunk)
    return digest.hexdigest()


def _copy_out(stream: Any, filed: Path, rel: str, *, limit: int) -> tuple[str, Any]:
    """An output copied from its checked stream into the driver's own ``filed`` (``Paths.collected`` for the declared
    rule, ``run/collected`` for the tree rule, made by the driver for this call), hashed as it is copied and never past
    ``limit`` bytes (its size when it was opened: a file a process of the op's still writes cannot keep the driver
    reading); the sha256 and the copy, open, to upload from."""
    target = filed / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_RDWR | os.O_CREAT | os.O_EXCL | _NOFOLLOW | getattr(os, "O_BINARY", 0), 0o666)
    copy = os.fdopen(fd, "w+b")
    try:
        digest = hashlib.sha256()
        stream.seek(0)
        left = limit
        while left > 0:
            chunk = stream.read(min(1024 * 1024, left))
            if not chunk:
                break
            left -= len(chunk)
            digest.update(chunk)
            copy.write(chunk)
        copy.flush()
    except BaseException:
        copy.close()
        raise
    return digest.hexdigest(), copy


# -- the op ------------------------------------------------------------------------------------------------

def weights_root(paths: Paths) -> Path:
    """Where this machine keeps pulled weights: ``RENDER_WEIGHTS_DIR``, else ``work/weights`` under the root."""
    return Path(os.environ.get("RENDER_WEIGHTS_DIR") or paths.root / "work" / "weights")


def place_weights(call: WorkerCall, paths: Paths, meter: Meter, log: Any) -> Any:
    """Before an op that needs weights no image carries: each set whole on this machine's disk, checked by hash,
    pulled from the call's links when it is not (``weights.prepare``), and held until the op has ended."""
    if not call.weights:
        return None
    from render.worker import weights   # only a call that needs weights loads it
    started = time.monotonic()
    try:
        held = weights.prepare(call.weights, root=weights_root(paths))
    except weights.WeightsUnavailable as error:
        code = "INPUT_HASH_MISMATCH" if "wrong size or hash" in str(error) else "INPUT_UNREADABLE"
        raise WorkerFailure(code, f"weights: {error}") from None
    meter.add(into=held.pulled_bytes)
    log.line(f"weights {', '.join(sorted(held.dirs))} ready in {time.monotonic() - started:.3f} s "
             f"({held.pulled_bytes} bytes pulled)")
    return held


_GPU_ENV_KEYS = frozenset({
    "CUDA_MPS_PIPE_DIRECTORY", "CUDA_MPS_LOG_DIRECTORY", "CUDA_DEVICE_ORDER", "CUDA_VISIBLE_DEVICES",
    "NVIDIA_DRIVER_CAPABILITIES", "RENDER_GPU_SLOTS", "RENDER_GPU_VRAM_GIB", "RENDER_GPU_SKU",
    "RENDER_GPU_MACHINE", "RENDER_GPU_LOCK_DIR", "RENDER_GPU_GATE", "RENDER_GPU_METRICS",
})

_GPU_VRAM_CACHE: dict[str, float | None] = {}


def _detect_gpu_vram_gib() -> float | None:
    """Detect installed GPU VRAM (GiB) once per process via ``nvidia-smi``; returns None if unavailable.

    One GPU image serves both L4 (24 GiB) and G4 (96 GiB) without SKU hints in ``/etc/render/gpu.env``,
    so auto-detecting VRAM ensures ``GpuGate`` aligns with G4 (3 MPS slots) vs L4 (2 MPS slots).
    """
    if "gib" in _GPU_VRAM_CACHE:
        return _GPU_VRAM_CACHE["gib"]
    gib: float | None = None
    if shutil.which("nvidia-smi"):
        try:
            proc = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=2.0, check=False,
            )
            if proc.returncode == 0:
                vals: list[float] = []
                for line in proc.stdout.splitlines():
                    text = line.strip()
                    if not text:
                        continue
                    try:
                        mib = float(text)
                    except ValueError:
                        continue
                    if mib > 0:
                        vals.append(mib / 1024.0)
                if vals:
                    gib = round(max(vals), 2)
        except (OSError, subprocess.SubprocessError):
            gib = None
    _GPU_VRAM_CACHE["gib"] = gib
    return gib


def _load_gpu_env(root: Path) -> dict[str, str]:
    """Read GPU/MPS environment defaults from ``<root>/etc/render/gpu.env``.

    ``CUDA_MPS_PIPE_DIRECTORY`` and ``CUDA_MPS_LOG_DIRECTORY`` are forwarded only when the pipe directory exists on
    disk, so non-GPU hosts or VMs where MPS is inactive never inherit a broken MPS socket path.
    """
    env_file = root / "etc" / "render" / "gpu.env"
    try:
        text = env_file.read_text(encoding="utf-8")
    except OSError:
        return {}
    parsed: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key in _GPU_ENV_KEYS and val:
            parsed[key] = val
    pipe_dir = parsed.get("CUDA_MPS_PIPE_DIRECTORY")
    if pipe_dir and not Path(pipe_dir).is_dir():
        parsed.pop("CUDA_MPS_PIPE_DIRECTORY", None)
        parsed.pop("CUDA_MPS_LOG_DIRECTORY", None)
    return parsed


def _import_gpu_gate() -> Any | None:
    for mod_name in ("render.worker.gpu_gate", "gpu_gate"):
        try:
            return importlib.import_module(mod_name)
        except ImportError:
            continue
    return None


def _import_gpu_sampler() -> Any | None:
    for mod_name in ("render.worker.metrics", "metrics"):
        try:
            mod = importlib.import_module(mod_name)
        except ImportError:
            continue
        sampler = getattr(mod, "GpuSampler", None)
        if sampler is not None:
            return sampler
    return None


def _gpu_host_active(env: Mapping[str, str] | None = None) -> bool:
    """Whether this worker runs on a live GPU host (NVIDIA device node or verified MPS pipe dir)."""
    return Path("/dev/nvidia0").exists() or bool((env or {}).get("CUDA_MPS_PIPE_DIRECTORY"))


@contextlib.contextmanager
def _gpu_gate_for_op(spec: Any, call: WorkerCall, env: Mapping[str, str], deadline: float):
    """Acquire an MPS-aware ``GpuGate`` slot for GPU-capable ops.

    Enabled by default on every GPU VM (``/dev/nvidia0`` or live ``CUDA_MPS_PIPE_DIRECTORY``) and whenever
    ``RENDER_GPU_GATE=1`` or ``RENDER_GPU_LOCK_DIR`` is set; set ``RENDER_GPU_GATE=0`` to disable explicitly.
    """
    if not any(m in ops.GPU_MACHINES for m in getattr(spec, "machines", ())):
        yield
        return
    merged = {**env, **os.environ}
    if merged.get("RENDER_GPU_GATE") == "0":
        yield
        return
    if not (_gpu_host_active(merged) or merged.get("RENDER_GPU_GATE") == "1"
            or bool(merged.get("RENDER_GPU_LOCK_DIR"))):
        yield
        return
    gate_mod = _import_gpu_gate()
    if gate_mod is None:
        yield
        return
    vram_gib = _detect_gpu_vram_gib()
    if ops.gpu_bound(spec, call.params):
        merged["RENDER_GPU_SLOTS"] = "1"
    elif "RENDER_GPU_SLOTS" not in merged and merged.get("CUDA_MPS_PIPE_DIRECTORY"):
        # When NVIDIA MPS is live and no explicit slot count was supplied, align with dispatcher packing (G4=3, L4=2).
        base_slots = gate_mod.gpu_slots_from_env(merged, vram_gib=vram_gib)
        merged["RENDER_GPU_SLOTS"] = "3" if base_slots >= 2 else "2"
    gate = gate_mod.GpuGate.from_env(merged, vram_gib=vram_gib)
    try:
        with gate.acquire(timeout_s=max(1.0, deadline - time.time())):
            yield
    except TimeoutError:
        raise WorkerFailure("WALL_EXCEEDED", f"{call.op} timed out waiting for a GPU slot") from None


def _start_gpu_sampler(spec: Any, env: Mapping[str, str] | None = None) -> Any | None:
    """Start fail-safe ``GpuSampler`` for GPU-capable ops.

    Enabled by default on every GPU VM (``/dev/nvidia0`` or live ``CUDA_MPS_PIPE_DIRECTORY``) and whenever
    ``RENDER_GPU_METRICS=1`` is set; set ``RENDER_GPU_METRICS=0`` to disable explicitly.
    """
    if not any(m in ops.GPU_MACHINES for m in getattr(spec, "machines", ())):
        return None
    merged = {**(env or {}), **os.environ}
    if merged.get("RENDER_GPU_METRICS") == "0":
        return None
    if not (_gpu_host_active(merged) or merged.get("RENDER_GPU_METRICS") == "1"):
        return None
    sampler_cls = _import_gpu_sampler()
    if sampler_cls is None:
        return None
    try:
        return sampler_cls().start()
    except Exception:  # noqa: BLE001 - GPU telemetry must never break op execution
        return None


def _stop_gpu_sampler(sampler: Any | None) -> dict[str, Any]:
    if sampler is None:
        return {}
    try:
        summary = sampler.stop()
        notes = summary.to_notes() if summary is not None and hasattr(summary, "to_notes") else {}
        return dict(notes) if isinstance(notes, Mapping) else {}
    except Exception:  # noqa: BLE001 - GPU telemetry must never break op execution
        return {}


def op_environment(call: WorkerCall, paths: Paths) -> dict[str, str]:
    """The image's environment (``IMAGE.json``), then the op's pack's (``Pack.env``) and the call's media under the
    pack's ``media_env`` when it names one, then GPU/MPS defaults from ``/etc/render/gpu.env``, then the worker's own
    variables. A core op gets the image's alone. Where the record names no HOME or temporary folder (a native host's
    record), the op gets the machine's own."""
    try:
        image = json.loads(paths.image.read_text())
    except (OSError, ValueError):
        raise WorkerFailure("WORKER_CREATE_FAILED", f"the image has no readable {paths.image}") from None
    env = {str(k): str(v) for k, v in (image.get("env") or {}).items()}
    media = call.params.get("media")
    if media is not None and media not in protocol.MEDIA:
        raise WorkerFailure("BAD_REQUEST", "params.media is one of " + ", ".join(protocol.MEDIA))
    pack = PACK_OF.get(call.op)
    if pack is not None:
        env.update(pack.env)
        if media is not None and pack.media_env:
            env[pack.media_env] = media
    if getattr(call, "character_self_public_key", None):
        env["CHARACTER_SELF_PUBLIC_KEY"] = call.character_self_public_key
    for key, val in _load_gpu_env(paths.root).items():
        env.setdefault(key, val)
    if call.weights:   # the op's own weights.ensure reads the cache the driver filled (worker/weights.py)
        env["RENDER_WEIGHTS_DIR"] = str(weights_root(paths))
    env.update({"RENDER_ROOT": str(paths.root), "RENDER_OP_RUN": str(paths.op_run), "RENDER_OP_CALL": str(paths.op_call)})
    if isolated():   # the driver drops the op to OP_UID itself, so Chrome has no sandbox of its own to use
        env["RENDER_OP_CONTAINED"] = "1"
    if os.environ.get("RENDER_DATA"):   # a local engine's data folder, where the person's OpenH264 is (image_carries)
        env["RENDER_DATA"] = os.environ["RENDER_DATA"]
    env.setdefault("HOME", str(paths.home))
    if paths.dir != paths.work:
        env["TMPDIR"] = str(paths.tmp)
        if "tools" in image or "TEMP" in env:
            env["TEMP"] = str(paths.tmp)
        if "tools" in image or "TMP" in env:
            env["TMP"] = str(paths.tmp)
    else:
        for name, folder in (("TMPDIR", paths.tmp), *((("TEMP", paths.tmp), ("TMP", paths.tmp))
                                                      if "tools" in image else ())):
            env.setdefault(name, str(folder))
    return env


def image_carries(paths: Paths) -> dict[str, Any]:
    """What this image carries, from its ``IMAGE.json`` and the person's OpenH264 under the worker's root."""
    try:
        image = json.loads(paths.image.read_text())
    except (OSError, ValueError):
        image = None
    return protocol.image_carries(image, paths.root, os.environ.get("RENDER_DATA"))


#: The codes an op may answer with through its notes' ``refused`` (``read_op_notes``): a refusal by name, not a crash.
OP_REFUSALS = frozenset({"NOT_IN_IMAGE", "PHYSICS_OVERFLOW", "CAMERA_SOLVE_UNRELIABLE", "PIXEL_GRID_UNRELIABLE",
                         "SPLAT_TRAIN_UNRELIABLE", "REAL2SIM_UNRELIABLE", "XRAY_UNPAIRED", "MOLECULE_MISMATCH",
                         "MOCAP_NO_SUBJECT", "MOCAP_CLIP_TOO_SHORT", "MOCAP_NO_PERSON",
                         "MOCAP_REPROJECTION_HIGH", "MOCAP_FOOT_SLIDE_HIGH", "MOCAP_JOINT_LIMITS"})
#: The largest ``op/notes.json`` the worker reads.
NOTES_MAX_BYTES = 16384


def read_op_notes(paths: Paths) -> dict[str, Any] | None:
    """What the op said about how it ran (``op/notes.json``), bounded by ``protocol.op_notes``; None when nothing."""
    try:   # op/ is the op's, its parent the driver's: the leaf opened through no link and judged by its descriptor
        with os.fdopen(os.open(Path(paths.op_run) / "notes.json", LEAF_FLAGS), "rb") as stream:
            found = os.fstat(stream.fileno())
            if not stat.S_ISREG(found.st_mode) or found.st_size > NOTES_MAX_BYTES or borrowed(found):
                return None
            return protocol.op_notes(json.loads(stream.read(NOTES_MAX_BYTES + 1)))
    except (OSError, ValueError):
        return None


#: The largest ``op/events.jsonl`` and ``op/metrics.json`` the worker reads into the run record.
OP_EVENTS_MAX_BYTES = 4 * 1024 * 1024
OP_METRICS_MAX_BYTES = 256 * 1024


def _op_leaf(paths: Paths, name: str, limit: int) -> bytes | None:
    """One file the op left in ``op/``, opened through no link and judged by its descriptor (``read_op_notes``)."""
    try:
        with os.fdopen(os.open(Path(paths.op_run) / name, LEAF_FLAGS), "rb") as stream:
            found = os.fstat(stream.fileno())
            if not stat.S_ISREG(found.st_mode) or found.st_size > limit or borrowed(found):
                return None
            return stream.read(limit + 1)
    except OSError:
        return None


def read_op_record(paths: Paths) -> tuple[str | None, Any]:
    """The op's own part of its run record: the text of ``op/events.jsonl`` and the parsed ``op/metrics.json``,
    each None when absent, too large or unreadable (``run_record``)."""
    events = _op_leaf(paths, "events.jsonl", OP_EVENTS_MAX_BYTES)
    metrics = _op_leaf(paths, "metrics.json", OP_METRICS_MAX_BYTES)
    try:
        parsed = json.loads(metrics) if metrics is not None else None
    except ValueError:
        parsed = None
    return (events.decode("utf-8", "replace") if events is not None else None), parsed


class Steps:
    """The worker's step events for ``events.jsonl``, timed from the driver's start (``run_record.event``)."""

    def __init__(self) -> None:
        self.began = time.monotonic()
        self.rows: list[dict[str, Any]] = []

    def add(self, kind: str, subject: str | None = None, **data: Any) -> None:
        self.rows.append(run_record.event(time.monotonic() - self.began, kind, subject, data))


def write_run_record(raw: Mapping[str, Any], paths: Paths, *, reported: list[dict], image: Any, exit_code: int,
                     started_at: str, finished_at: str, error: WorkerFailure | None, op_run: OpRun | None,
                     steps: Steps | None, metrics: Mapping[str, Any] | None = None) -> dict[str, Any] | None:
    """The call's run record (``render/run_record.py``): ``run.json``, ``events.jsonl`` and ``metrics.json`` in the
    call's ``run/record/`` beside its collected outputs, and the bounded copy ``result.json`` carries. The op's own
    events and metrics are kept only when they pass the record's rules; a refused part is named in an event. A call
    with no op process (a Blender session call) may bring its own ``metrics`` (its scene's facts), under the same rules.
    Never raises: a call's answer never waits on its record."""
    try:
        call_id = raw.get("call_id") if isinstance(raw.get("call_id"), str) else ""
        op = raw.get("op") if isinstance(raw.get("op"), str) else ""
        inputs = [i for i in (raw.get("inputs") or []) if isinstance(i, dict) and isinstance(i.get("name"), str)
                  and run_record.is_sha256(i.get("sha256"))]
        spec = OPS.get(op)
        err = {"code": error.code, "message": error.message[:500]} if error is not None else None
        times = {"started_at": started_at, "op_started_at": op_run.started_at if op_run else None,
                 "op_finished_at": op_run.finished_at if op_run else None, "finished_at": finished_at,
                 "op_s": op_run.op_s if op_run else None, "cpu_s": op_run.cpu_s if op_run else None,
                 "wall_s": round(time.monotonic() - steps.began, 3) if steps else None}
        machine = run_record.machine_of(spec.cls if spec else None, _lscpu(), os.environ.get("RENDER_MACHINE_TYPE"))
        run = run_record.run_doc(call_id=call_id, attempt=raw.get("attempt"), op=op, op_version=raw.get("op_version"),
                                 family=spec.family if spec else None, params=raw.get("params") or {}, inputs=inputs,
                                 outputs=[o for o in reported if run_record.is_sha256(o.get("sha256"))], image=image,
                                 machine=machine, times=times, exit_code=exit_code, error=err,
                                 session_id=raw.get("session_id"))
        rows = list(steps.rows) if steps else []
        if op_run is not None and op_run.events_text:
            own, problems, over = run_record.read_events(op_run.events_text, run_record.EVENTS_MAX - len(rows) - 2)
            rows.extend(own)
            if problems or over:
                rows.append(run_record.event(rows[-1]["t_s"] if rows else 0.0, "events.refused", op,
                                             {"problems": problems[:20], "refused": len(problems), "over_limit": over}))
        named = {i["name"]: i["sha256"] for i in inputs}
        metrics = op_run.metrics if op_run is not None else metrics
        problems = run_record.metrics_problems(metrics) if metrics is not None else []
        if metrics is None or problems:
            if metrics is not None:
                rows.append(run_record.event(rows[-1]["t_s"] if rows else 0.0, "metrics.refused", op,
                                             {"problems": problems[:20]}))
            metrics = run_record.exit_metrics(op, exit_code, err, named, run_record.digest(run))
        folder = paths.run / "record"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "run.json").write_text(json.dumps(run, sort_keys=True, indent=1) + "\n")
        (folder / "events.jsonl").write_text(run_record.events_text(rows))
        (folder / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1) + "\n")
        return run_record.bounded(run, rows, metrics)
    except Exception as failure:  # noqa: BLE001 - the record is evidence beside the answer, never the answer
        print(f"render_worker: the run record was not written: {type(failure).__name__}: {failure}", file=sys.stderr)
        return None


def write_op_call(call: WorkerCall, paths: Paths) -> None:
    """Before every op: ``op_call.json``, the call as the op may read it (its ``members`` and each input's ``path`` and
    ``sha256``; no link, no slot), root's and readable by all, and ``op/``, an empty working folder ``hand_to_op``
    gives the op. An op that reads its members or packs archives does it there,
    since the op can neither read ``call.json`` (0600) nor enter ``run/`` (0700) of a call folder root made."""
    shutil.rmtree(paths.op_run, ignore_errors=True)
    paths.op_run.mkdir(parents=True)
    doc = {"members": dict(call.members),
           "inputs": [{"path": item["name"], "sha256": item["sha256"]} for item in call.inputs]}
    partial = paths.op_call.with_name(paths.op_call.name + ".part")
    partial.write_text(json.dumps(doc, sort_keys=True))
    os.chmod(partial, 0o644)
    partial.replace(paths.op_call)


def prepare_declared(tree: Path, declared: tuple[str, ...]) -> None:
    """Each declared output's folder exists in scratch before the op runs: a tool that writes ``out/x.mp4`` does not make
    ``out/`` itself. ffmpeg.run on the first live GPU node (A4, 11-10) stopped on "Error opening output out/nvenc1.mp4"."""
    for path in declared:
        folder = tree / path if path.endswith("/") else (tree / path).parent
        folder.mkdir(parents=True, exist_ok=True)


def isolated() -> bool:
    """The op runs isolated whenever the driver can drop to ``OP_UID``: as root, which ``worker_launch.sh`` makes it
    on every ACA and Batch worker, unless its local engine found it could not (``ISOLATION_ENV`` ``none``). A driver
    that is not root (the contract tests) runs the op as itself."""
    return hasattr(os, "geteuid") and os.geteuid() == 0 and os.environ.get(ISOLATION_ENV) != "none"


def wrapper_for(isolation: str | None) -> tuple[str, ...]:
    """What a root driver wraps a process in to drop it to ``OP_UID`` under ``isolation`` (``probe_isolation``'s answer):
    ``ISOLATE`` for ``pidns``, ``DROP`` for ``user``, nothing for ``engine-user`` and ``none``. A local engine wraps its
    sessions' servers in it (``tiers/local.py``), as each op is wrapped (``op_wrapper``)."""
    return {"pidns": ISOLATE, "user": DROP}.get(isolation or "", ())


def op_wrapper() -> tuple[str, ...]:
    """What an isolated op's argv is wrapped in: ``DROP`` where the local engine's probe found no namespace allowed
    (``ISOLATION_ENV`` ``user``), else ``ISOLATE``."""
    return wrapper_for(os.environ.get(ISOLATION_ENV)) or ISOLATE


def probe_isolation(run: Callable[..., Any] = subprocess.run, euid: int | None = None) -> str:
    """The isolation a local engine's root driver can give its ops, tried once at the engine's start: ``pidns`` when
    ``ISOLATE`` runs, else ``user`` when ``DROP`` runs, else ``none`` (root ops); ``engine-user`` when the engine is not
    root, or the host is not Linux (``unshare`` and ``setpriv`` are Linux's), so its ops run as its own user."""
    euid = (os.geteuid() if hasattr(os, "geteuid") else -1) if euid is None else euid
    if euid != 0 or not sys.platform.startswith("linux"):
        return "engine-user"
    for name, wrapper in (("pidns", ISOLATE), ("user", DROP)):
        try:
            if run([*wrapper, "true"], stdin=subprocess.DEVNULL, capture_output=True, timeout=20).returncode == 0:
                return name
        except (OSError, subprocess.SubprocessError):
            pass
    return "none"


def hand_to_op(paths: Paths, tree: Path, inputs: tuple[str, ...] = ()) -> None:
    """Before the op: ``call.json`` and the call's ``run/`` readable by root only, the call's folder (and on ACA
    ``work/calls``) open to pass through whatever the umask of the exec that made it, and the op's folders (its tree,
    its ``op/`` working folder, HOME and TMPDIR) owned by ``OP_UID``. Nothing else under ``/work`` is the op's.

    Only what is not the op's yet changes owner, so a call costs what is new, not what the machine has cached:
    a one-use op's scratch tree and the emptied ``op/`` are the call's own and are walked whole; the machine's
    ``tree`` (``/work/project``) is handed at its root and along each of this call's ``inputs`` (the folders on the way
    and the file), the only paths the driver writes there; HOME and TMPDIR are walked only while their own folder is
    not yet uid 1000's (the image hands both at bake, and the driver never writes in them). A link or file found at
    one of these folders' names is removed and the folder made again, and no walk follows a link, so no chown ever
    reaches past the op's folders."""
    paths.run.mkdir(parents=True, exist_ok=True)
    os.chmod(paths.run, 0o700)
    if paths.call.exists():
        os.chmod(paths.call, 0o600)
    if paths.dir != paths.work:
        for folder in (paths.dir.parent, paths.dir):
            os.chmod(folder, 0o755)
    if tree == paths.project:
        _hand_paths(tree, inputs)
    else:
        _hand_tree(tree)
    _hand_tree(paths.op_run)
    for folder in (paths.home, paths.tmp):
        if _real_folder(folder).st_uid != OP_UID:
            _hand_tree(folder)


def _real_folder(folder: Path) -> os.stat_result:
    """``folder``'s own ``lstat``, after a link or file at its name (an op may leave one where ``/work`` lets it) is
    removed and the folder made: never the target of a link."""
    try:
        found = os.lstat(folder)
    except FileNotFoundError:
        found = None
    if found is not None and not stat.S_ISDIR(found.st_mode):
        os.unlink(folder)
        found = None
    if found is None:
        folder.mkdir(parents=True, exist_ok=True)
        found = os.lstat(folder)
    return found


def _give(path: str, fd: int) -> None:
    """The open file or folder ``fd`` (at ``path``, named for the record) given to ``OP_UID``. By descriptor, never by
    name: between a check and a ``chown`` by name, a process of the op's could put a second name for a file of root's
    there, and the file would be handed to the op."""
    os.fchown(fd, OP_UID, OP_GID)


def _own_at(name: str | Path, path: str | Path, dir_fd: int | None = None,
            stop: Callable[[os.stat_result], bool] | None = None) -> os.stat_result | None:
    """The entry ``name`` (under ``dir_fd``) opened through no link and given to ``OP_UID`` unless it is the op's
    already or ``stop`` refuses it; its ``fstat``, or None for a link, a socket or an entry gone. A link is never
    handed: its own owner gives nothing, and its target is never reached."""
    try:
        fd = os.open(name, LEAF_FLAGS, dir_fd=dir_fd)
    except OSError:
        return None
    try:
        found = os.fstat(fd)
        if stop is not None and stop(found):
            return None
        if (found.st_uid, found.st_gid) != (OP_UID, OP_GID):
            _give(str(path), fd)
        return found
    finally:
        os.close(fd)


def _hand_tree(folder: Path) -> None:
    """Every entry under ``folder``, the folder included, walked by descriptor (``os.fwalk`` never enters a folder
    swapped for a link). A file not the op's with a second name is never handed (``_second_name``): in a call's scratch
    tree that is a stored input linked in (``link_input``), which stays the driver's and read-only so no process of
    the op's user can change what another call checks and reads; anywhere else it could only be a link the op made.
    A privately copied input (``copy_input``, for an op that runs the caller's code) has one name and is handed: the
    op may write it, and the store's file is not it."""
    _real_folder(folder)
    _own_at(folder, folder)
    for base, dirs, names, dir_fd in os.fwalk(folder, follow_symlinks=False):
        for name in dirs + names:
            _own_at(name, os.path.join(base, name), dir_fd, stop=_second_name)


def _second_name(found: os.stat_result) -> bool:
    return stat.S_ISREG(found.st_mode) and found.st_nlink > 1 and found.st_uid != OP_UID


def _hand_paths(tree: Path, inputs: tuple[str, ...]) -> None:
    """``tree`` and, for each input path, every folder on the way and the file, each opened from its folder's
    descriptor. A link on the way (``remove_strays`` deleted every one before the inputs landed) ends that path
    unowned, and so does a file of root's with a second name: an input the driver writes has one, so a second could
    only be a link the op made to a file it may not write."""
    _real_folder(tree)
    _own_at(tree, tree)
    done: set[Path] = set()
    for rel in inputs:
        path, folder = tree, os.open(tree, DIR_FLAGS)
        try:
            for part in Path(rel).parts:
                path = path / part
                if path in done:
                    found = os.stat(part, dir_fd=folder, follow_symlinks=False)
                else:
                    found = _own_at(part, path, folder, stop=_second_name)
                    if found is None:
                        break
                    done.add(path)
                if not stat.S_ISDIR(found.st_mode):
                    break
                inner = os.open(part, DIR_FLAGS, dir_fd=folder)
                os.close(folder)
                folder = inner
        except OSError:   # gone, or swapped for a link since it was handed: that path ends there
            pass
        finally:
            os.close(folder)


def _oom_kills() -> int | None:
    try:
        for line in MEMORY_EVENTS.read_text().splitlines():
            key, _, value = line.partition(" ")
            if key == "oom_kill":
                return int(value)
    except (OSError, ValueError):
        pass
    return None


def _memory_peak_bytes() -> int | None:
    """Read cgroup v2 ``memory.peak`` in bytes; None when absent, empty, or unreadable.
    Never writes to reset ``memory.peak``, so sibling jobs sharing a cgroup are never disturbed."""
    try:
        value = int(MEMORY_PEAK.read_text().strip())
    except (OSError, ValueError):
        return None
    return value if value >= 0 else None


def _children_maxrss_bytes() -> int | None:
    """Cumulative peak RSS across waited-for children (bytes): Linux reports KiB, macOS reports bytes.
    None on Windows where ``resource`` is unavailable. Because POSIX ``ru_maxrss`` is cumulative over the
    driver process lifetime and cannot be reset, ``OpRun.peak_memory_bytes()`` reports it only when the
    driver had no prior child peak (fresh driver) or when the reading rose during this op."""
    if processes.WINDOWS:
        return None
    import resource  # noqa: PLC0415

    raw = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    if raw <= 0:
        return None
    return int(raw) if sys.platform == "darwin" else int(raw) * 1024


class OpRun:
    """What one run of the op left behind: its seconds from ``op.started`` to ``op.exit``, its exit, the tail of its
    output and the box's memory and disk evidence. ``failure()`` names memory or disk exhaustion only from evidence: a
    kill with a risen ``oom_kill`` count, or a working disk under ``DISK_FULL_BYTES`` free (or ``ENOSPC`` in its
    output) when the op failed."""

    def __init__(self) -> None:
        self.started_at: str | None = None
        self.finished_at: str | None = None
        self.op_s: float | None = None
        self.exit_code: int | None = None
        self.tail = bytearray()
        self.oom_before: int | None = None
        self.oom_after: int | None = None
        self.memory_peak_before: int | None = None
        self.memory_peak_after: int | None = None
        self.rusage_maxrss_before: int | None = None
        self.rusage_maxrss_after: int | None = None
        self.disk_free_bytes: int | None = None
        self.cpu_s: float | None = None
        self.notes: dict[str, Any] | None = None
        #: The op's own part of the run record (``run_record``): its ``op/events.jsonl`` text and ``op/metrics.json``.
        self.events_text: str | None = None
        self.metrics: Any = None

    def keep(self, chunk: bytes) -> None:
        self.tail += chunk
        del self.tail[:-STDERR_TAIL_BYTES]

    def peak_memory_bytes(self) -> int | None:
        """Best per-op peak memory reading in bytes, avoiding stale highs in reused drivers/cgroups.
        Prefers cgroup v2 ``memory.peak`` when it rose during this op (or had no prior baseline);
        otherwise falls back to ``RUSAGE_CHILDREN.ru_maxrss`` only when this driver had no prior
        child high-water mark (fresh worker process) or when ``ru_maxrss`` rose during this op."""
        if self.memory_peak_after is not None and (
            self.memory_peak_before is None or self.memory_peak_after > self.memory_peak_before
        ):
            return self.memory_peak_after
        if self.rusage_maxrss_after is not None and (
            self.rusage_maxrss_before in (None, 0) or self.rusage_maxrss_after > self.rusage_maxrss_before
        ):
            return self.rusage_maxrss_after
        return None

    def evidence(self) -> dict[str, Any]:
        oom = (None if self.oom_before is None or self.oom_after is None else self.oom_after - self.oom_before)
        peak_bytes = self.peak_memory_bytes()
        peak_gb = None if peak_bytes is None else round(peak_bytes / 1_000_000_000, 6)
        doc = {"op_s": self.op_s, "op_started_at": self.started_at, "op_finished_at": self.finished_at,
               "op_exit_code": self.exit_code, "oom_kills": oom, "disk_free_bytes": self.disk_free_bytes,
               "cpu_s": self.cpu_s, "peak_memory_bytes": peak_bytes, "peak_memory_gb": peak_gb}
        if self.notes:
            doc["notes"] = dict(self.notes)
        return doc

    def failure(self, op: str) -> "WorkerFailure | None":
        if self.exit_code in (None, 0):
            return None
        killed = self.exit_code in processes.KILLED_CODES
        if killed and self.oom_before is not None and self.oom_after is not None and self.oom_after > self.oom_before:
            return WorkerFailure("OP_OUT_OF_MEMORY", f"{op} was killed for memory ({self.oom_after - self.oom_before} "
                                 "out-of-memory kills in the box)")
        if (self.disk_free_bytes is not None and self.disk_free_bytes < DISK_FULL_BYTES) \
                or b"No space left on device" in self.tail:
            return WorkerFailure("OP_DISK_FULL", f"{op} ran out of disk ({self.disk_free_bytes} bytes free)")
        refused = (self.notes or {}).get("refused")
        if refused in OP_REFUSALS:
            return WorkerFailure(refused, str((self.notes or {}).get("message") or f"{op} refused {refused}"))
        return None


#: The op this driver is running, for the SIGTERM handler (``stop``).
_running: dict[str, subprocess.Popen] = {}


def stop(_signum: int, _frame: Any) -> None:
    """SIGTERM (``aca.stop_exec``: a cancel on a shared machine): the op's process namespace killed, the driver gone.
    The gateway has already settled the call, so nothing more is written."""
    process = _running.get("op")
    if process is not None:
        processes.kill_tree(process.pid, hard=True)
    os._exit(128 + signal.SIGTERM)


def wait_op(process: subprocess.Popen, timeout: float) -> int:
    """The op's exit code, once it exits. On POSIX every process left in its process group is then killed: an op starts
    a session of its own (``processes.detached``), so nothing it left in that group outlives the call, and the driver
    and any session server, in sessions of their own, are never in it. On Linux the group is killed before the op is
    reaped (``processes.wait_exited``), so its id cannot have been reused; on macOS the op is reaped first. On Windows
    nothing is ended after a normal exit (``docs/self-hosting.md`` says so): its tree ends at the deadline and on cancel.
    ``subprocess.TimeoutExpired`` at the deadline."""
    processes.wait_exited(process, timeout)
    if not processes.WINDOWS:
        processes.kill_tree(process.pid, hard=True)
    return process.wait()


def run_op(call: WorkerCall, tree: Path, env: Mapping[str, str], deadline: float, log: Log, paths: Paths,
           record: OpRun) -> int:
    """``OPS[op].command(call)`` in ``tree``, isolated (``ISOLATE``) when the driver is root, its output teed to
    the log, killed at the deadline. ``op.started`` and ``op.exit`` bracket the op itself, so ``record.op_s`` is the
    op's own seconds: transfers before and after are not in it. ``record.cpu_s`` is the CPU seconds (user and system)
    the op's processes used, from this driver's children rusage around the op: the driver's only child is the op, and
    each call on a machine has a driver of its own, so a sibling's work is never counted."""
    spec = OPS.get(call.op)
    if spec is None or spec.version != call.op_version:
        raise WorkerFailure("OP_NOT_ALLOWED", f"this image has no {call.op} at version {call.op_version}")
    try:
        argv = spec.command(protocol.CarriedCall(call, image_carries(paths)))
    except RenderRefusal as refusal:   # a builder's refusal (OP_NOT_ALLOWED, OUTPUT_SLOTS_EXCEEDED) is the answer
        raise WorkerFailure(refusal.code, refusal.message) from None
    except ValueError as error:        # a builder refusing a param value
        raise WorkerFailure("BAD_REQUEST", f"{call.op}: {error}") from None
    log.line("$ " + shlex.join(argv)[:4000])
    write_op_call(call, paths)
    if isolated():
        hand_to_op(paths, tree, tuple(item["name"] for item in call.inputs))
        argv = [*op_wrapper(), *argv]
    record.oom_before = _oom_kills()
    record.memory_peak_before = _memory_peak_bytes()
    record.rusage_maxrss_before = _children_maxrss_bytes()
    record.started_at = now_iso()
    paths.run.mkdir(parents=True, exist_ok=True)
    paths.tmp.mkdir(parents=True, exist_ok=True)
    paths.op_started.write_text(record.started_at + "\n")
    with _gpu_gate_for_op(spec, call, env, deadline):
        sampler = _start_gpu_sampler(spec, env)
        began, cpu_before = time.monotonic(), processes.children_cpu_s()
        process = subprocess.Popen(argv, cwd=tree, env=dict(env), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, **processes.detached())
        _running["op"] = process

        def pump() -> None:
            for chunk in iter(lambda: process.stdout.read1(65536), b""):
                log.write(chunk)
                record.keep(chunk)

        def ended(code: int) -> None:
            nonlocal sampler
            _running.pop("op", None)
            record.op_s = round(time.monotonic() - began, 3)
            cpu_after = processes.children_cpu_s()
            record.cpu_s = None if cpu_before is None or cpu_after is None else round(max(0.0, cpu_after - cpu_before), 3)
            record.finished_at, record.exit_code = now_iso(), code
            record.oom_after = _oom_kills()
            record.memory_peak_after = _memory_peak_bytes()
            record.rusage_maxrss_after = _children_maxrss_bytes()
            notes = read_op_notes(paths)
            gpu_notes = _stop_gpu_sampler(sampler)
            sampler = None
            if gpu_notes:
                notes = protocol.op_notes({**(notes or {}), **gpu_notes})
            record.notes = notes
            record.events_text, record.metrics = read_op_record(paths)
            try:
                record.disk_free_bytes = shutil.disk_usage(tree).free
            except OSError:
                pass
            paths.op_exit.write_text(f"{code} {record.op_s}\n")

        reader = threading.Thread(target=pump, daemon=True)
        reader.start()
        try:
            code = wait_op(process, max(0.0, deadline - time.time()))
        except subprocess.TimeoutExpired:
            processes.kill_tree(process.pid, hard=True)   # the namespace's parent and pid 1: the kernel ends the rest
            code = process.wait()
            reader.join(timeout=5)
            ended(code)
            log.line(f"killed at the deadline (exit {code})")
            raise WorkerFailure("WALL_EXCEEDED", f"{call.op} ran past its {call.wall_s} s wall") from None
        except BaseException:
            _stop_gpu_sampler(sampler)
            raise
        reader.join(timeout=30)
        ended(code)
    log.line(f"{call.op} exited {code} after {record.op_s} s")
    exhausted = record.failure(call.op)
    if exhausted is not None:
        raise exhausted
    return code


# -- the result --------------------------------------------------------------------------------------------

def _lscpu() -> str | None:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return None


def finish(raw: Mapping[str, Any], paths: Paths, meter: Meter, log: Log | None, *, exit_code: int,
           started_at: str, outputs: list[dict] | None = None, ignored: list[str] | None = None,
           error: WorkerFailure | None = None, code_sha256: str | None = None, clock_skew_s: float | None = None,
           inputs_verified: int | None = None, op_run: OpRun | None = None,
           exec_error: str | None = None, steps: Steps | None = None,
           metrics: Mapping[str, Any] | None = None) -> bool:
    """Upload the log to the last slot, then ``result.json`` to the result slot, the last network act.
    ``raw`` is the call as read, so a refused call still answers where it can. True when the result landed."""
    slots, result_slot = raw.get("slots"), raw.get("result_slot")
    reported = [{k: v for k, v in row.items() if k != "file"} for row in (outputs or [])]
    if log is not None:
        log.close()
    call_id = raw.get("call_id")
    if (log is not None and isinstance(slots, list) and slots and isinstance(slots[-1], dict)
            and isinstance(call_id, str) and protocol.valid_path(protocol.log_path(call_id))):
        try:
            write_slot(slots[-1], paths.log, meter)
            reported.append({"slot": len(slots) - 1, "path": protocol.log_path(call_id),
                             "sha256": file_sha256(paths.log), "size_bytes": paths.log.stat().st_size,
                             "media_type": "text/plain"})
        except WorkerFailure as failure:
            error = error or failure
    image = None
    try:
        image = json.loads(paths.image.read_text())
    except (OSError, ValueError):
        pass
    members = raw.get("members") if isinstance(raw.get("members"), dict) else {}
    ignored = sorted(ignored or [])
    finished_at = now_iso()
    if steps is not None and error is not None:
        steps.add("call.failed", error.code, message=error.message[:300])
    record = write_run_record(raw, paths, reported=reported, image=image, exit_code=exit_code, started_at=started_at,
                              finished_at=finished_at, error=error, op_run=op_run, steps=steps, metrics=metrics)
    doc = {"schema": protocol.WORKER_RESULT_SCHEMA, "call_id": call_id, "attempt": raw.get("attempt"),
           "exit_code": exit_code, "code_sha256": code_sha256, "clock_skew_s": clock_skew_s,
           "inputs_verified": inputs_verified, "outputs": reported, "ignored": ignored[:IGNORED_MAX],
           "ignored_total": len(ignored), "transfer_in_bytes": meter.bytes_in, "transfer_out_bytes": meter.bytes_out,
           "started_at": started_at, "finished_at": finished_at, "lscpu": _lscpu(), "image": image}
    if record is not None:
        doc["run_record"] = record
    if isinstance(members.get("nonce"), str):
        doc["nonce"] = members["nonce"]
    if op_run is not None:
        doc.update(op_run.evidence())
        if op_run.tail and (error is not None or op_run.exit_code != 0):
            doc["stderr_tail"] = op_run.tail.decode("utf-8", "replace")
    if exec_error:   # a session exec whose Python raised: the call exits 0 and its result says what
        doc["exec_error"] = exec_error[:protocol.EXEC_ERROR_MAX_CHARS]
    if error is not None:
        doc["error"] = {"code": error.code, "message": error.message[:2000]}
        if error.input_name:
            doc["error"]["input"] = error.input_name
    body = json.dumps(doc, sort_keys=True).encode()
    if not isinstance(result_slot, dict):
        return False
    try:
        append({**result_slot, "max_bytes": result_slot.get("max_bytes", protocol.RESULT_MAX_BYTES)}, None, meter,
               data=body)
    except WorkerFailure:
        return False
    return True


def _process_exit(op_code: int | None, failed: bool) -> int:
    if op_code is None or (failed and op_code == 0):
        return WORKER_FAILED
    return op_code if 0 <= op_code < 256 else 128 + (-op_code % 128)


def _read_raw(paths: Paths) -> Any:
    try:
        return json.loads(paths.call.read_text())
    except (OSError, ValueError):
        return None


def code_installed(paths: Paths, want: str, pack: ops.Pack) -> bool:
    """Whether the root holds the archive ``want`` already: root's mark names it and the pack finds what its install
    laid out (``Pack.installed``). Nothing re-hashes ``/work/code.tgz`` or the installed files, since the op can write
    neither the mark nor ``/opt``; a call naming another archive installs it over this one."""
    try:
        mark = paths.code_installed.read_text().strip()
    except OSError:
        return False
    return mark == want and pack.installed(paths.root)


def install_bundle(code: Mapping[str, Any], paths: Paths, meter: Meter, pack: ops.Pack) -> None:
    """The archive fetched unless ``/work/code.tgz`` already has its sha256, installed by its pack (``Pack.install``),
    then marked. The old mark goes before the install starts, so one that stops halfway leaves none and the next call
    installs again."""
    want = code["sha256"]
    if not (paths.code.is_file() and file_sha256(paths.code) == want):
        try:
            got = fetch_whole(code["url"], paths.code, meter)
        except (urllib.error.URLError, OSError) as error:
            raise WorkerFailure("CODE_BUNDLE_MISMATCH", f"the code bundle could not be read: {error}") from None
        if got != want:
            raise WorkerFailure("CODE_BUNDLE_MISMATCH", f"the code bundle is {got[:12]}, not {want[:12]}")
    try:
        paths.code_installed.unlink(missing_ok=True)
        pack.install(paths.code, paths.root)
        partial = paths.code_installed.with_name(f"{paths.code_installed.name}.{os.getpid()}.part")
        partial.write_text(want + "\n")
        os.chmod(partial, 0o644)
        os.replace(partial, paths.code_installed)
    except (ValueError, OSError, EOFError) as error:
        raise WorkerFailure("CODE_BUNDLE_MISMATCH", f"the code bundle does not install: {error}") from None


def install_code(paths: Paths, call_url: str | None = None) -> int:
    """The launcher's root step: what the call's row installs fetched, sha-checked and installed by the row's pack
    before the op runs."""
    meter, started = Meter(), now_iso()
    paths.run.mkdir(parents=True, exist_ok=True)
    paths.exit.unlink(missing_ok=True)
    log = None
    if call_url:
        try:
            fetch_whole(call_url, paths.call, meter, timeout=SMALL_HTTP_TIMEOUT_S)
        except (urllib.error.URLError, OSError) as error:
            # No call, so no slot to answer in: the gateway sees the exit and no result (UNKNOWN_OUTCOME).
            print(f"render_worker: call.json could not be read: {error}", file=sys.stderr)
            paths.exit.write_text(f"{WORKER_FAILED}\n")
            return WORKER_FAILED
    try:
        raw = _read_raw(paths)
        try:
            call = WorkerCall.from_json(raw)
        except RenderRefusal as refusal:
            raise WorkerFailure(refusal.code, refusal.message) from None
        log = Log(paths.log, "wb")
        if call.code is None:
            paths.code_sha.unlink(missing_ok=True)
            log.line("no code bundle: this op runs the image's own tools")
            log.close()
            return 0
        want, pack = call.code["sha256"], PACK_OF.get(call.op)
        if pack is None or pack.install is None:
            raise WorkerFailure("OP_NOT_ALLOWED", f"this image has no {call.op} at version {call.op_version}")
        try:
            paths.code_lock.parent.mkdir(parents=True, exist_ok=True)
            lock = paths.code_lock.open("a")
        except OSError as error:
            raise WorkerFailure("CODE_BUNDLE_MISMATCH", f"the code bundle cannot be installed: {error}") from None
        with lock:
            # Two calls starting at once on a shared machine: one installs, the other then finds the mark.
            processes.lock(lock)
            if code_installed(paths, want, pack):
                log.line(f"code bundle {want[:12]} already installed")
            else:
                install_bundle(call.code, paths, meter, pack)
                log.line(f"code bundle {want[:12]} installed")
        paths.code_sha.write_text(want + "\n")
        log.close()
        return 0
    except WorkerFailure as failure:
        raw = _read_raw(paths)
        raw = raw if isinstance(raw, dict) else {}
        log = log or Log(paths.log, "wb")
        log.line(f"{failure.code}: {failure.message}")
        finish(raw, paths, meter, log, exit_code=WORKER_FAILED, started_at=started, error=failure)
        paths.exit.write_text(f"{WORKER_FAILED}\n")
        return WORKER_FAILED


#: The errnos of a full disk or quota: the driver's own copies (``copy_input``, ``_copy_out``) and downloads can meet them.
DISK_FULL_ERRNOS = frozenset(getattr(errno, name) for name in ("ENOSPC", "EDQUOT") if hasattr(errno, name))


@contextlib.contextmanager
def _disk_full_ends_the_call(call: WorkerCall, doing: str):
    """A full disk met by the driver itself ends the call as ``OP_DISK_FULL`` with its result and log, like one the op
    meets, instead of escaping the driver (no result, the call retried as a lost worker on a machine where it fails
    the same way). Any other OSError is raised as before."""
    try:
        yield
    except OSError as error:
        if error.errno not in DISK_FULL_ERRNOS:
            raise
        raise WorkerFailure("OP_DISK_FULL", f"{call.op} ran out of disk while {doing}: {error.strerror}") from None


def run_call(paths: Paths) -> int:
    """The contract's steps; ``/work/run/call.exit`` is written however they end."""
    started, meter, steps = now_iso(), Meter(), Steps()
    raw = _read_raw(paths)
    op_code: int | None = None
    try:
        try:
            call = WorkerCall.from_json(raw)
        except RenderRefusal as refusal:
            log = Log(paths.log, "ab")
            log.line(f"{refusal.code}: {refusal.message}")
            finish(raw if isinstance(raw, dict) else {}, paths, meter, log, exit_code=WORKER_FAILED,
                   started_at=started, error=WorkerFailure(refusal.code, refusal.message), steps=steps)
            return WORKER_FAILED
        deadline = min(float(call.deadline_unix), time.time() + call.wall_s)
        random.seed(os.urandom(32))
        clock_skew_s = round(time.time() - float(call.created_at), 3)
        log = Log(paths.log, "ab")
        log.line(f"{call.call_id} attempt {call.attempt}: {call.op} v{call.op_version}, rule {call.output_rule}")
        outputs, ignored, failure, code_sha, verified = [], [], None, None, None
        op_run = OpRun()
        try:
            if call.egress_expected is not None:
                probed = time.monotonic()
                if egress_probed_here(paths, call.egress_expected):
                    log.line("egress probed in 0.000 s (this machine's earlier pass under this policy stands)")
                else:
                    probe_egress()
                    mark_egress_probed(paths, call.egress_expected)
                    log.line(f"egress probed in {time.monotonic() - probed:.3f} s")
            try:
                code_sha = paths.code_sha.read_text().strip()
            except OSError:
                code_sha = None
            if call.code is not None and code_sha != call.code["sha256"]:
                raise WorkerFailure("CODE_BUNDLE_MISMATCH", "the installed code bundle is not the call's")
            if call.code is None:
                code_sha = None
            env = op_environment(call, paths)
            tree = paths.project if call.output_rule == "tree" else paths.scratch
            with _disk_full_ends_the_call(call, "placing its inputs"):
                before = materialize(call, tree, paths, meter, log)
                held_weights = place_weights(call, paths, meter, log)
            if call.output_rule == "declared":
                prepare_declared(tree, call.declared_outputs)
            verified = len(call.inputs)
            steps.add("inputs.placed", None, count=verified, bytes_in=meter.bytes_in)
            steps.add("op.started", call.op, version=call.op_version)
            try:
                op_code = run_op(call, tree, env, deadline, log, paths, op_run)
            finally:
                if held_weights is not None:
                    held_weights.let_go()
                if op_run.exit_code is not None:
                    steps.add("op.exited", call.op, exit_code=op_run.exit_code, op_s=op_run.op_s, cpu_s=op_run.cpu_s)
            filed = time.monotonic()
            with _disk_full_ends_the_call(call, "copying its outputs"):
                outputs, ignored = collect(call, paths, before)
            try:
                _parallel(lambda row: write_slot(call.slots[row["slot"]], row["file"], meter),
                          [row for row in outputs if "slot" in row])
            finally:
                close_files(outputs)
            log.line(f"{len(outputs)} outputs ({sum('slot' in r for r in outputs)} uploaded), {len(ignored)} ignored "
                     f"in {time.monotonic() - filed:.3f} s")
            steps.add("outputs.filed", None, count=len(outputs), ignored=len(ignored), bytes_out=meter.bytes_out)
        except WorkerFailure as error:
            failure = error
            outputs, ignored = [], []
            log.line(f"{error.code}: {error.message}")
            if op_run.exit_code is not None and (op_run.exit_code != 0 or error.code == "WALL_EXCEEDED"):
                outputs = keep_finished(call, paths, before, meter, log)   # the script ran and did not end well
        finish(call.to_json(), paths, meter, log, exit_code=WORKER_FAILED if op_code is None else op_code,
               started_at=started, outputs=outputs, ignored=ignored, error=failure, code_sha256=code_sha,
               clock_skew_s=clock_skew_s, inputs_verified=verified, op_run=op_run, steps=steps)
        return _process_exit(op_code, failure is not None)
    finally:
        paths.run.mkdir(parents=True, exist_ok=True)
        paths.exit.write_text(f"{op_code if op_code is not None else WORKER_FAILED}\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("step", choices=("code", "call"))
    parser.add_argument("--root", default="/")
    parser.add_argument("--call", default=None, help="code: download call.json from this read link first (Batch)")
    parser.add_argument("--dir", default=None, help="the call's own folder under work/ (the ACA launcher's calls/<id>)")
    args = parser.parse_args(argv)
    try:
        paths = Paths(args.root, args.dir)
    except ValueError as error:
        parser.error(str(error))
    if args.step == "code":
        return install_code(paths, args.call)
    if args.call:
        parser.error("--call belongs to the code step")
    signal.signal(signal.SIGTERM, stop)
    return run_call(paths)


if __name__ == "__main__":
    sys.exit(main())
