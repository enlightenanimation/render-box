"""The local CPU tier: render workers as folders and child processes on the engine's own host (design rule 5).

A local engine has no sandbox service. A worker ("machine") is the folder ``<data>/machines/<name>/``, laid out as a
worker's root (``work/``, and ``opt/render/IMAGE.json``, a copy of the host's record ``report``), and a call on it is
a child process of the engine: ``render_worker.py code`` then ``render_worker.py call`` with ``--root <machine> --dir
calls/<call_id>``, or for a session ``session_server.py serve --root <machine>``, each run from ``worker_dir``
(``/opt/render`` in the image, the package's ``worker/`` folder on a native host) with ``python_path`` as
``PYTHONPATH`` (where ``render`` imports from). The steps run under ``steps.py`` (the stdlib step runner beside this
file), the same on Linux, macOS and Windows. The engine never constructs this tier when hosted.

It sits where ``aca.AcaTier`` sits (the dispatcher's key ``aca``) and keeps its lifecycle and file conventions: the
dispatcher's worker names and ``base.worker_spec`` lifetimes, reattach by sandbox id (here the machine's name), the
call file at ``work/calls/<call_id>/call.json``, the start marker ``run/<call_id>.started`` (a call is started once),
the process id in ``run/<call_id>.pid`` and the exit code written atomically to ``run/<call_id>.exit`` by the child's
step runner (``steps.py``), so a call outlives an engine restart and a resumed engine reads how it ended. ``run/`` is
the machine's control folder, beside ``work/`` and the engine's alone (0700): nothing a call or session runs can write
a process id the engine would stop, or an exit it would believe. A session keeps ``work/session.json``,
``work/session/state.json``, ``work/session/inbox/`` and each of its calls' exits at ``work/run/<call_id>.exit``
(the session server's own), and its server's end at ``run/session.exit``.

Where the engine can drop to an unprivileged user (``session_wrapper`` and ``op_uid``, which ``serve`` passes from the
worker's ``wrapper_for(isolation)`` and ``OP_UID`` when ``isolation`` is ``pidns`` or ``user``), a session runs as
that user exactly as a one-shot op does: its machine's ``work/`` is handed to ``op_uid`` and the server starts under
the same ``setpriv`` (no capabilities, ``no_new_privs``), so Blender and a scene's ``exec`` run as that user and reach
neither ``<data>/secret`` nor ``tenants.json``. The engine then writes into a session's ``work/`` (``session.json``,
inbox calls) and reads from it (``state.json``, call exits) without following any link (``_under``), and refuses a
read of a file with a second name. Every child's environment is the engine's without its keys (``child_env``).

It names itself ``local``: a handle's ``tier`` and ``cls`` say ``local`` whatever the row's class, and ``size(cls)`` is
the host's share for any class (its cores and memory divided by ``machines``), so a record's meters and its public
``class`` say ``local`` with real cores. ``egress_wall`` is False: a local worker reaches what the engine's user
reaches, and runs as that user (the worker isolates an op only when it is root, as ``isolation`` says: the engine's
start probe, passed to each child as ``RENDER_OP_ISOLATION``).

Poll waits up to ``LONG_POLL_S`` for the exit file, looking every ``LONG_POLL_STEP_S``; a call whose process is gone
with no exit file is ``lost``. ``cancel`` deletes the machine, or on a shared machine stops only the call's process
group (``processes.kill_tree``: SIGTERM, and the driver kills its op's group; ``taskkill /T`` on Windows). ``delete``
stops every process on the machine (soft, then hard after ``STOP_GRACE_S``) and removes its folder. Settle applies ``base.settle_action``: a held machine stays as it is
until the engine's sweep (``list_workers``, ``delete_sandbox``) removes it.

Public API: ``LocalTier(data, worker_dir, python_path, machines, *, report, clock=time.time, isolation=None, session_wrapper=(),
op_uid=None)`` (the ``base.CpuTier`` protocol; ``report`` is the host's ``IMAGE.json`` record each machine gets a copy
of); ``machine_root(data, name)``; ``child_env(environ)``; ``LONG_POLL_S``, ``STOP_GRACE_S``.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from .. import processes
from ..ops import OpSpec, gpu_bound
from ..protocol import ID_RE, RenderCall, RenderRefusal
from .base import Meters, TierHandle, TierState, WorkerSpec, made_ahead, settle_action, worker_spec

NAME = "local"
LONG_POLL_S = 25
LONG_POLL_STEP_S = 0.2
STOP_GRACE_S = 5
MACHINE_RE = re.compile(r"[A-Za-z0-9_.-]{1,128}")
MACHINE_FILE = "machine.json"
#: The largest file the engine reads from a session's own folder (``state.json``, a call's exit).
SESSION_READ_MAX_BYTES = 65536
#: What a child's environment never carries from the engine's (``child_env``): the keys and any other credential.
SECRET_ENV = re.compile(r"RENDER_TENANTS|KEY|SECRET|TOKEN|PASSWORD|CREDENTIAL|CONNECTION_STRING|SAS", re.IGNORECASE)
#: The step runner every call and session runs under, started by its path with the engine's own Python.
STEPS = Path(__file__).resolve().with_name("steps.py")



def _control(root: Path) -> Path:
    """The machine's control folder (module docstring): start markers, process ids, launch logs and the step runner's
    exits."""
    return root / "run"

def machine_root(data: str | os.PathLike[str], name: str) -> Path:
    if not MACHINE_RE.fullmatch(name) or name in (".", ".."):
        raise ValueError(f"a machine name is 1-128 of [A-Za-z0-9_.-]: {name!r}")
    return Path(data) / "machines" / name


def _write_atomic(path: Path, text: str, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f".{path.name}.{secrets.token_hex(4)}.part")
    fd = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(fd, "w") as out:
        out.write(text)
    os.replace(part, path)


def child_env(environ: Mapping[str, str]) -> dict[str, str]:
    """The environment a call's driver or a session's server starts with: the engine's, less every variable that
    names a key or credential (``SECRET_ENV``), ``RENDER_TENANTS`` first among them."""
    return {k: v for k, v in environ.items() if not SECRET_ENV.search(k)}


def _under(base: Path, rel: str, *, make: bool = False) -> tuple[int, str]:
    """``(folder fd, leaf name)`` for ``base/rel``, every folder below ``base`` opened without following a link
    (made first when ``make``): the engine's way into a folder a session's user owns, which a link planted there can
    never lead elsewhere. ``base`` is a folder that user cannot replace (its parent is the engine's)."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(base, flags)
    try:
        *folders, leaf = rel.split("/")
        for folder in folders:
            if make:
                try:
                    os.mkdir(folder, 0o755, dir_fd=fd)
                except FileExistsError:
                    pass
            inner = os.open(folder, flags, dir_fd=fd)
            os.close(fd)
            fd = inner
        return fd, leaf
    except BaseException:
        os.close(fd)
        raise


def _read_under(base: Path, rel: str) -> str:
    """A small file under a session's folder, read without following a link; a file with a second name (a hard
    link to one of the engine's) or past ``SESSION_READ_MAX_BYTES`` is refused (OSError)."""
    folder, leaf = _under(base, rel)
    try:
        fd = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    finally:
        os.close(folder)
    with os.fdopen(fd, "rb") as source:
        found = os.fstat(source.fileno())
        if not stat.S_ISREG(found.st_mode) or found.st_nlink != 1 or found.st_size > SESSION_READ_MAX_BYTES:
            raise OSError(f"{rel} is not a plain file of the session's")
        return source.read(SESSION_READ_MAX_BYTES).decode("utf-8", "replace")


def _write_under(base: Path, rel: str, text: str, owner: int) -> None:
    """``text`` written atomically at ``base/rel`` (folders made), owned by ``owner`` and 0600, never through a
    link."""
    folder, leaf = _under(base, rel, make=True)
    try:
        part = f".{leaf}.{secrets.token_hex(4)}.part"
        fd = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=folder)
        with os.fdopen(fd, "w") as out:
            out.write(text)
            os.fchown(out.fileno(), owner, owner)
        os.replace(part, leaf, src_dir_fd=folder, dst_dir_fd=folder)
    finally:
        os.close(folder)


#: An entry of a ``work/`` a session's user may have written: opened through no link, never blocking on a FIFO.
_ENTRY_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_CLOEXEC", 0)


def _hand_work(work: Path, owner: int) -> None:
    """A session machine's ``work/`` given to ``owner``, by descriptor as ``render_worker._hand_tree`` hands an op's
    folders: ``os.fwalk`` never enters a folder swapped for a link, each entry is opened O_NOFOLLOW from its folder's
    descriptor and ``fchown``ed, so no ``chown`` lands outside ``work/`` whatever a process of ``owner`` changes
    meanwhile. A link, a socket or an entry gone is passed over, and so is a file not ``owner``'s with a second name
    (a link to a file it may not write)."""
    def give(name: str | Path, dir_fd: int | None) -> None:
        try:
            fd = os.open(name, _ENTRY_FLAGS, dir_fd=dir_fd)
        except OSError:
            return
        try:
            found = os.fstat(fd)
            if stat.S_ISREG(found.st_mode) and found.st_nlink > 1 and found.st_uid != owner:
                return
            if (found.st_uid, found.st_gid) != (owner, owner):
                os.fchown(fd, owner, owner)
        finally:
            os.close(fd)

    give(work, None)
    for _base, dirs, names, dir_fd in os.fwalk(work, follow_symlinks=False):
        for name in dirs + names:
            give(name, dir_fd)


class LocalTier:
    name = NAME
    lead_s = 0
    #: A local worker reaches what the engine's user reaches: no wall, and the worker proves none.
    egress_wall = False
    #: Local machines are folders and processes with no memory fence: every session has its own host.
    holds_slots = False
    #: The dispatcher's hook for a refused create; a local machine is never refused, so it is never called.
    on_refused: Callable[[], None] | None = None

    def __init__(self, data: str | os.PathLike[str], worker_dir: str | os.PathLike[str],
                 python_path: str | os.PathLike[str], machines: int, *, report: Mapping[str, Any],
                 clock: Callable[[], float] = time.time, isolation: str | None = None,
                 session_wrapper: Sequence[str] = (), op_uid: int | None = None) -> None:
        if machines < 1:
            raise ValueError("a local engine has at least one machine")
        if bool(session_wrapper) != (op_uid is not None):
            raise ValueError("session_wrapper and op_uid come together: a session drops to op_uid by the wrapper")
        self.data, self.worker_dir, self.python_path = Path(data), Path(worker_dir), str(python_path)
        self.machines, self.clock = machines, clock
        #: The host's record, written into each new machine as ``opt/render/IMAGE.json`` (a copy, not a link: Windows
        #: makes no link without Developer Mode, and the record is fixed for the engine's life).
        self.record = json.dumps(report, sort_keys=True)
        #: The start probe's answer (``render_worker.probe_isolation``), handed to every child as
        #: ``RENDER_OP_ISOLATION``; None leaves the worker's own default (``pidns`` when it is root).
        self.isolation = isolation
        #: What a session's server runs under (``render_worker.wrapper_for``) and the user its ``work/`` is handed to;
        #: empty and None where the engine cannot drop (module docstring).
        self.session_wrapper, self.op_uid = tuple(session_wrapper), op_uid
        #: Passable, never listable: an op reaches its own machine by name and no other machine by a listing.
        (self.data / "machines").mkdir(parents=True, exist_ok=True)
        os.chmod(self.data / "machines", 0o711)
        self.cores = max(1, (os.cpu_count() or 1) // machines)
        self.gib = max(1, processes.host_gib() // machines)
        #: The children this engine started, by process id, so their ends are reaped (``Popen.poll``).
        self._children: dict[int, subprocess.Popen] = {}

    # -- machines ------------------------------------------------------------------------------------------------

    def _root(self, name: str) -> Path:
        return machine_root(self.data, name)

    def _open(self, worker: WorkerSpec, handle: TierHandle) -> Path:
        """The machine's folder, made when no machine carries the name; a named sandbox id must still be there."""
        name = worker.sandbox_id or worker.name
        root = self._root(name)
        meta = root / MACHINE_FILE
        if meta.is_file():
            handle.created, handle.created_at = False, json.loads(meta.read_text()).get("created_at")
        elif worker.sandbox_id is not None:
            raise RenderRefusal("WORKER_CREATE_FAILED", f"{name}: the machine is no longer there", 502)
        else:
            for folder in (_control(root), root / "work", root / "opt" / "render"):
                folder.mkdir(parents=True, exist_ok=True)
            os.chmod(_control(root), 0o700)
            _write_atomic(root / "opt" / "render" / "IMAGE.json", self.record, 0o644)
            handle.created, handle.created_at = True, self.clock()
            _write_atomic(meta, json.dumps({"name": name, "labels": dict(worker.labels),
                                            "created_at": handle.created_at}))
        handle.ref = name
        handle.egress = {}
        return root

    def _handle(self, call_id: str, attempt: int, worker: WorkerSpec, dispatched_at: float) -> TierHandle:
        return TierHandle(tier=self.name, call_id=call_id, attempt=attempt, tenant=worker.labels["tenant"],
                          tag=worker.labels.get("tag"), op=worker.labels["op"], worker=worker.name, cls=NAME,
                          image_id=worker.image_id, one_use=worker.one_use, hold_s=worker.hold_s,
                          dispatched_at=dispatched_at, data={"shared": True} if worker.shared else {})

    def _start(self, root: Path, key: str, steps: list[list[str]], cleanup: Path | None = None) -> bool:
        """Run ``steps`` once per machine and ``key`` (its marker ``run/<key>.started``) under the step runner,
        detached from the engine so it outlives a restart: each step while they succeed, the last exit code written
        atomically to ``run/<key>.exit``, then ``cleanup`` removed. False when it was started already."""
        run = _control(root)
        run.mkdir(parents=True, exist_ok=True)
        try:
            os.close(os.open(run / f"{key}.started", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
        except FileExistsError:
            return False
        env = {**child_env(os.environ), "PYTHONPATH": self.python_path, "RENDER_DATA": str(self.data),
               **({"RENDER_OP_ISOLATION": self.isolation} if self.isolation else {})}
        argv = [sys.executable, str(STEPS), "--exit", str(run / f"{key}.exit"), "--steps", json.dumps(steps),
                *(["--cleanup", str(cleanup)] if cleanup is not None else [])]
        with open(run / f"{key}.launch.log", "ab") as log:
            child = subprocess.Popen(argv, cwd=root / "work", env=env, stdin=subprocess.DEVNULL, stdout=log,
                                     stderr=subprocess.STDOUT, **processes.detached())
        self._children[child.pid] = child
        (run / f"{key}.pid").write_text(f"{child.pid}\n")
        return True

    def _pid(self, root: Path, key: str) -> int | None:
        try:
            return int((_control(root) / f"{key}.pid").read_text().strip())
        except (OSError, ValueError):
            return None

    def _running(self, pid: int | None) -> bool:
        if pid is None:
            return False
        child = self._children.get(pid)
        if child is not None:
            if child.poll() is None:
                return True
            del self._children[pid]
            return False
        return processes.alive(pid)

    def _signal(self, pid: int | None, *, hard: bool) -> None:
        if pid is not None:
            processes.kill_tree(pid, hard=hard)

    async def _stop_all(self, root: Path) -> None:
        """Every process group started on the machine: ended softly, then hard what is left after the grace."""
        pids = [self._pid(root, p.name[:-len(".pid")]) for p in (_control(root)).glob("*.pid")]
        live = [pid for pid in pids if self._running(pid)]
        for pid in live:
            self._signal(pid, hard=False)
        end = time.monotonic() + STOP_GRACE_S
        while live and time.monotonic() < end:
            await asyncio.sleep(LONG_POLL_STEP_S)
            live = [pid for pid in live if self._running(pid)]
        for pid in live:
            self._signal(pid, hard=True)

    async def _delete(self, handle: TierHandle) -> None:
        if handle.deleted_at is not None or handle.ref is None:
            return
        root = self._root(handle.ref)
        await self._stop_all(root)
        await asyncio.to_thread(shutil.rmtree, root, True)
        handle.deleted_at, handle.held_until = self.clock(), None

    # -- the Tier protocol ---------------------------------------------------------------------------------------

    def size(self, cls: str) -> Mapping[str, int]:
        """The host's share for any class: its cores and memory divided by its machines."""
        return {"vcpu": self.cores, "gib": self.gib}

    def worker_spec(self, call: RenderCall, op_spec: OpSpec, call_id: str, *, tenant: str, name: str,
                    image_id: str | None, hosts: tuple[str, ...], hold_s: int,
                    sandbox_id: str | None = None) -> WorkerSpec:
        return worker_spec(op_spec, call_id, tenant=tenant, tag=call.tag, name=name, image_id=image_id, hosts=hosts,
                           hold_s=hold_s, sandbox_id=sandbox_id, gpu_bound=gpu_bound(op_spec, call.params))

    def session_spec(self, op_spec: OpSpec, session_id: str, *, tenant: str, tag: str | None, image_id: str | None,
                     hosts: tuple[str, ...]) -> WorkerSpec:
        return worker_spec(op_spec, session_id, tenant=tenant, tag=tag, name=f"session-{session_id}",
                           image_id=image_id, hosts=hosts, hold_s=0, session=True)

    async def prepare(self, op_spec: OpSpec, name: str, *, tenant: str, tag: str | None, image_id: str | None,
                      hosts: tuple[str, ...], stop: Callable[[], bool] | None = None, shared: bool = False,
                      labels: Mapping[str, str] | None = None) -> TierHandle:
        """A warm worker or a shared machine made before the call that will run on it."""
        worker = made_ahead(worker_spec(op_spec, name, tenant=tenant, tag=tag, name=name, image_id=image_id, hosts=hosts,
                                        hold_s=0), shared, labels)
        handle = self._handle(name, 1, worker, self.clock())
        self._open(worker, handle)
        return handle

    async def submit(self, call: RenderCall, worker: WorkerSpec, call_json: dict) -> TierHandle:
        call_id, attempt = call_json["call_id"], call_json["attempt"]
        if not ID_RE.fullmatch(call_id):
            raise ValueError(f"call id {call_id!r} is not [A-Za-z0-9_-]{{1,64}}")
        handle = self._handle(call_id, attempt, worker, self.clock())
        root = self._open(worker, handle)
        folder = f"calls/{call_id}"
        try:
            _write_atomic(root / "work" / folder / "call.json", json.dumps(call_json, separators=(",", ":")))
            handle.started_at = self.clock()
            driver = str(self.worker_dir / "render_worker.py")
            common = ["--root", str(root), "--dir", folder]
            started = self._start(root, call_id, [[sys.executable, driver, "code", *common],
                                                  [sys.executable, driver, "call", *common]], root / "work" / folder)
        except OSError as error:
            if handle.created or worker.one_use:
                await self._delete(handle)
            raise RenderRefusal("WORKER_CREATE_FAILED", f"{worker.name}: the call did not start: {error}", 502) from None
        handle.data["replayed_start"] = not started
        return handle

    async def poll(self, handle: TierHandle) -> TierState:
        if "exit_code" in handle.data:
            return TierState.exited(handle.data["exit_code"])
        root = self._root(handle.ref)
        session = bool(handle.data.get("session"))   # a session call runs in its server, which writes its exit
        exit_file = (root / "work" / "run" if session else _control(root)) / f"{handle.call_id}.exit"
        owner = "session" if session else handle.call_id
        end = time.monotonic() + LONG_POLL_S
        while True:
            if handle.deleted_at is not None:
                return TierState.lost()
            try:
                text = (self._session_read(root, f"run/{handle.call_id}.exit") if session
                        else exit_file.read_text()).strip()
            except OSError:
                text = ""
            if text:
                try:
                    code = int(text.splitlines()[-1])
                except ValueError:
                    code = None
                if code is not None:
                    handle.finished_at, handle.data["exit_code"] = self.clock(), code
                    return TierState.exited(code)
            if not self._running(self._pid(root, owner)) and not exit_file.exists():
                handle.finished_at = handle.finished_at or self.clock()
                return TierState.lost()
            if time.monotonic() >= end:
                return TierState.running()
            await asyncio.sleep(LONG_POLL_STEP_S)

    async def cancel(self, handle: TierHandle) -> None:
        """Stop the call now: its machine deleted, or on a shared machine only its own process group stopped."""
        handle.finished_at = handle.finished_at or self.clock()
        if not handle.data.get("shared"):
            await self._delete(handle)
            return
        if handle.deleted_at is None and handle.ref is not None:
            self._signal(self._pid(self._root(handle.ref), handle.call_id), hard=False)

    async def meters(self, handle: TierHandle) -> Meters:
        end = handle.finished_at
        wall = None if end is None or handle.dispatched_at is None else max(0.0, end - handle.dispatched_at)
        running = None if end is None or handle.started_at is None else max(0.0, end - handle.started_at)
        return Meters(tier=self.name, sku=NAME, wall_s=wall, running_s=running,
                      vcpu_s=None if running is None else running * self.cores,
                      gib_s=None if running is None else running * self.gib)

    async def settle(self, handle: TierHandle) -> None:
        action = settle_action(handle)
        if action == "delete":
            await self._delete(handle)
        elif action == "hold" and handle.deleted_at is None:
            handle.held_until = self.clock() + handle.hold_s

    async def delete(self, handle: TierHandle) -> None:
        await self._delete(handle)

    async def list_workers(self, labels: Mapping[str, str]) -> list[dict[str, Any]]:
        """The machines carrying these labels: ``{sandbox_id, name, labels, created_at, state}``."""
        found = []
        for meta in sorted((self.data / "machines").glob(f"*/{MACHINE_FILE}")):
            try:
                doc = json.loads(meta.read_text())
            except (OSError, ValueError):
                continue
            if all(doc.get("labels", {}).get(k) == v for k, v in labels.items()):
                found.append({"sandbox_id": doc["name"], "name": doc["name"], "labels": doc.get("labels", {}),
                              "created_at": doc.get("created_at"), "state": "Running"})
        return found

    async def delete_sandbox(self, sandbox_id: str) -> None:
        handle = TierHandle(tier=self.name, call_id=sandbox_id, attempt=1, tenant="", tag=None, op="",
                            worker=sandbox_id, cls=NAME, image_id=None, one_use=False, ref=sandbox_id)
        await self._delete(handle)

    # -- sessions ------------------------------------------------------------------------------------------------

    # -- a session's own folder ---------------------------------------------------------------------------------

    def _session_read(self, root: Path, rel: str) -> str:
        """``work/<rel>`` of a session machine: never through a link where the session runs as another user."""
        if self.op_uid is None:
            return (root / "work" / rel).read_text()
        return _read_under(root / "work", rel)

    def _session_write(self, root: Path, rel: str, text: str) -> None:
        """``work/<rel>`` of a session machine written atomically: as the session's user's and never through a link
        where it runs as one, else as the engine's own file."""
        if self.op_uid is None:
            _write_atomic(root / "work" / rel, text)
        else:
            _write_under(root / "work", rel, text, self.op_uid)

    async def open_session(self, worker: WorkerSpec, session_json: dict, session_id: str) -> TierHandle:
        """The session's machine, its ``session.json`` and inbox, and its server started: under ``session_wrapper``
        as ``op_uid`` with a new machine's ``work/`` handed to that user where the engine can drop, else as the
        engine's own user."""
        handle = self._handle(session_id, 1, worker, self.clock())
        root = self._open(worker, handle)
        session_json = dict(session_json)
        offer = session_json.pop("snapshot", None)   # written apart: an image without snapshots refuses an unknown field
        try:
            self._session_write(root, "session.json", json.dumps(session_json, separators=(",", ":")))
            if offer is not None:
                self._session_write(root, "snapshot.json", json.dumps(offer, separators=(",", ":")))
            if self.op_uid is None:
                (root / "work" / "session" / "inbox").mkdir(parents=True, exist_ok=True)
            else:
                os.close(_under(root / "work", "session/inbox/.", make=True)[0])
                _hand_work(root / "work", self.op_uid)   # a slot host's work/ was made by prepare, so every open hands it
            handle.started_at = self.clock()
            server = str(self.worker_dir / "session_server.py")
            started = self._start(root, "session", [[*self.session_wrapper, sys.executable, server, "serve", "--root",
                                                     str(root)]])
        except OSError as error:
            await self._delete(handle)
            raise RenderRefusal("WORKER_CREATE_FAILED", f"{worker.name}: the session did not start: {error}", 502) from None
        handle.data["replayed_start"] = not started
        return handle

    async def session_state(self, handle: TierHandle) -> dict[str, Any] | None:
        """The session server's ``state.json`` (``ready``, ``failed``), ``{state: ended}`` once it exited, ``{state:
        lost}`` when its process is gone with no exit, None while it loads."""
        if handle.deleted_at is not None:
            return {"state": "ended", "error": {"code": "SESSION_LOST", "message": "the session worker is gone"}}
        root = self._root(handle.ref)
        exit_file = _control(root) / "session.exit"
        try:
            ended = exit_file.read_text().strip()
        except OSError:
            ended = ""
        if ended:
            return {"state": "ended", "exit_code": ended}
        try:
            doc = json.loads(self._session_read(root, "session/state.json"))
        except (OSError, ValueError):
            doc = None
        if not self._running(self._pid(root, "session")) and not exit_file.exists():
            return {"state": "lost"}
        return doc if isinstance(doc, dict) else None

    async def submit_session_call(self, session: TierHandle, call_json: dict) -> TierHandle:
        call_id, attempt = call_json["call_id"], call_json["attempt"]
        if not ID_RE.fullmatch(call_id):
            raise ValueError(f"call id {call_id!r} is not [A-Za-z0-9_-]{{1,64}}")
        handle = TierHandle(tier=self.name, call_id=call_id, attempt=attempt, tenant=session.tenant, tag=session.tag,
                            op=session.op, worker=session.worker, cls=NAME, image_id=session.image_id,
                            one_use=False, ref=session.ref, created_at=session.created_at,
                            dispatched_at=self.clock(), egress=dict(session.egress), data={"session": session.call_id})
        if session.deleted_at is not None or session.ref is None:
            raise RenderRefusal("WORKER_LOST", f"{session.worker} took no call: the session worker is gone", 502)
        try:
            self._session_write(self._root(session.ref), f"session/inbox/{call_id}.json",
                                json.dumps(call_json, separators=(",", ":")))
        except OSError as error:
            raise RenderRefusal("WORKER_LOST", f"{session.worker} took no call: {type(error).__name__}", 502) from None
        handle.started_at = self.clock()
        return handle

    async def close_session(self, handle: TierHandle) -> None:
        await self._delete(handle)
