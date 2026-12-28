#!/usr/bin/env python3
"""The render session server: one Blender keeps a scene loaded between calls, or one ML process keeps an op's models
loaded (design v4 addendum, section 3).

**Model sessions** (``protocol.SESSION_FAMILIES`` kind ``model``: ``image.remove_background``, ``image.detect``,
``image.segment``, ``video.segment``, ``audio.transcribe``, ``audio.speaker_match``). The session opens on no inputs: ``load`` starts
``tool_run.py serve <verb>`` (``ops_tools.serve_command``) in its op's interpreter, which loads BiRefNet, Grounding DINO
or SAM 2.1 once, or starts one whisper-server holding the whisper model, and says hello with its load time, then
``{state: ready, load_s, versions: {verb, models, compute}}``. Each call names its own
inputs and the op's params, as a one-shot call: they are materialized into ``/work/scratch/<call_id>`` (hash-checked),
the op's own builder makes the verb's spec (a refusal is the call's ``OP_NOT_ALLOWED``), the resident process runs
it there on the models it holds, and the declared outputs go to their slots as a one-shot worker's would
(``render_worker.collect``). A verb's failure is that call's; the process dying or a call past its wall ends the
session lost. Everything below about serving, idling and ending applies to both kinds.

A session is a lease on one worker holding a cache, never state: the caller's files remain the source of truth, every
call renders the loaded file plus that call's own patch (``blender_scene.py``: each call's changes are undone after it),
and nothing about a session is needed to reproduce a result. What it saves is the start-up a stateless call pays every
time: Blender's start, the file and its textures, the BVH and the compiled Cycles kernels or EEVEE shaders.

**Work sessions' home snapshots** (``session_snapshot``, map part 5 #24). When the gateway writes
``/work/snapshot.json`` beside the session file, a ``work`` session unpacks the offered ``home`` archive (hash-checked,
every member checked before any is written; a refusal opens cold and the log says why) before its world is
materialized, and its ready state carries ``snapshot: {restored, bytes, restore_s}`` or ``{restored: false, reason}``.
Once quiet after a call it packs ``home`` on its own thread, uploads it to the offered slot within
``session_snapshot.UPLOAD_S`` and adds ``snapshot_taken: {sha256, bytes, archive_bytes, at}`` to the ready state; a
call arriving abandons the pack, and an end, a loss or a failed upload is no snapshot. The snapshot is a cache: the
world wins, and nothing waits for it.

**serve** (``session_server.py serve [--root /]``). On CPU ``worker_launch.sh --session --slot <id>`` starts it in
an ACA sandbox as the slot's uid with ``--root /work/slots/<id>``, after the gateway wrote that root's
``work/session.json``; on a GPU node ``gpu`` below runs it in-process, uid 1000. The paths below are under the root.
In order:

1. read ``/work/session.json`` (``protocol.WorkerSession``, ``render.worker_session.v1``) and write
   ``/work/session/state.json`` ``{state: loading}``;
2. materialize every session input into ``/work/project`` by its link, hash-checked (``render_worker.download``);
3. start Blender on the first ``.blend`` input in the order the caller listed them (``-b --factory-startup
   --disable-autoexec -noaudio <blend> --python session_blender.py``) and wait for its hello over a Unix socket,
   then write ``{state: ready, load_s, versions: {blender, file, engine, compute}}``. A failure writes ``{state:
   failed, error: {code: SESSION_LOAD_FAILED | INPUT_UNREADABLE | INPUT_HASH_MISMATCH, message}}`` and exits 1;
4. take each ``/work/session/inbox/<call_id>.json`` (a ``render.worker_call.v2`` with this ``session_id``), oldest
   first, one at a time: check it (the session's op, no inputs of its own, the patch by ``scene_rule``, or one of
   the scene actions ``exec`` and ``save``; a world writer's ``exec`` or render (never a ``save``) brings ``inputs``
   and ``removed``, the world's files the scene does not hold: all downloaded hash-checked, then written into the
   project and the removed deleted, never the loaded ``.blend``, and Blender reloads the images and libraries whose
   file it wrote before the Python runs or the frame is drawn (10 Dec 2026: a render never draws an older copy); a
   wrong hash fails that call and touches no file; a render's ``script`` brings that one ``.py``
   file, downloaded hash-checked into the project for the call and removed after it, and the server ends the state
   ``recycled`` once its script changed any project file or Blender's reset says to: ``session_blender.py``, Scripts), clear ``/work/scratch/<call_id>``, have Blender
   render (or run, or save)
   it into ``out/`` there (a call with a script: into ``out/`` in the project, Blender's working directory, where a
   one-shot render's script finds it, then moved there), write each file to its slot, then upload
   the log (the call's last slot) and ``result.json`` (``render_worker.finish``, the answer a one-shot worker gives,
   so the gateway reads a session call's result where it reads any call's) and write ``/work/run/<call_id>.exit``
   last. A call Blender refuses (a missing patch target, a frame range past the call's slots) is that call's
   failure; the session goes on;
5. end after ``idle_s`` with no call or at ``deadline_unix``, exit 0 with ``{state: ended, reason}``; end on any sign
   that the cache is no longer sound, exit 1 with ``{state: lost, error: {code: SESSION_LOST}}``: Blender died, a
   render ran past its call's wall (Blender is killed), or a GPU render ran on the wrong device.

Blender's own output is copied into the log of the call it renders (between calls, into ``/work/run/session.log``).
Blender runs as the server's own uid; nothing in the session holds a credential beyond the links in its files.

**gpu** (``session_server.py gpu --session <link> --calls <link> --events <append link>``, root, the Batch task
``tiers/batch.py`` adds). It fetches the session file by its link into ``/work/session.json``, hands ``/work`` to uid
1000 and becomes it, then serves as above, with one thread that reads the calls blob (``{session_id, calls: [worker
calls]}``) every second with a conditional GET and moves each new call into the inbox atomically, and every state
change and finished call appended to the events blob as one JSON line, ``{"event": "state", "state", ...}`` or
``{"event": "call", "call_id", "attempt", "exit_code"}``: what the ACA tier reads from ``state.json`` and
``<call_id>.exit``, the Batch tier reads there. The task's exit ends the job and its pool.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import queue
import re
import stat
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import render_worker as rw  # noqa: E402 - beside this file: /opt/render in the image, worker/ in the repository
from render import protocol  # noqa: E402
from render.protocol import RenderRefusal, WorkerCall, WorkerSession  # noqa: E402
from render.worker import gpu_gate as gpu_gate_mod, scene_facts, scene_rule, session_snapshot  # noqa: E402
from render.worker.ops_tools import MODEL_VERBS, SERVE_PYTHON, serve_command  # noqa: E402

#: The session script Blender runs (GPL-3.0-or-later, from render-box-blender, absent until ``render setup --only
#: blender`` places it), beside ``scene_rule.py``. Blender itself is the record's
#: (``SessionServer.tools``: the root's ``IMAGE.json``, as the one-shot worker reads it).
SESSION_BLENDER = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "session_blender.py")
#: Waiting for Blender's hello after it starts: the file, its textures and its first scene evaluation.
HELLO_S = 600
#: How often the inbox is looked at: a delivered call waits this long at most before it runs. A look is one listing of
#: a folder that holds at most the call being delivered, so it costs nothing next to a call; at 1 s it was half a
#: second of every session call on average (21 Nov block H: calls of 0.4 to 0.9 s of work).
INBOX_TICK_S = 0.05
#: How often a GPU session reads its calls blob: one conditional GET over the network, so not as often as the inbox.
CALLS_BLOB_TICK_S = 1.0
UID = 1000
WORKER_FAILED = 1
#: A call Blender refused or failed: Blender's own script exit code, as a one-shot render would have exited.
CALL_FAILED = scene_rule.EXIT_CODE
SLOTS_EXCEEDED = "OUTPUT_SLOTS_EXCEEDED"
STORAGE_VERSION = "2022-11-02"


class SessionLost(rw.WorkerFailure):
    """The call's failure that also ends the session: the cache is no longer sound."""


class SessionPaths:
    """The session's files under one root, beside the one-shot worker's (``render_worker.Paths``)."""

    def __init__(self, root: Path | str) -> None:
        self.root = Path(root)
        self.work = self.root / "work"
        self.session = self.work / "session.json"
        self.dir = self.work / "session"
        self.state = self.dir / "state.json"
        self.inbox = self.dir / "inbox"
        self.socket = self.dir / "blender.sock"
        self.project = self.work / "project"
        self.scratch = self.work / "scratch"
        self.run = self.work / "run"
        self.log = self.run / "session.log"
        #: The gateway's snapshot offer for a ``work`` session, beside ``session.json`` and apart from it (an image
        #: before snapshots never reads it): ``{restore: {url, sha256, bytes} | null, put: {url, kind, max_bytes} |
        #: null}`` (``session_snapshot``).
        self.snapshot_offer = self.work / "snapshot.json"
        #: Where the server packs and fetches a snapshot: its own folder, which no op's user writes.
        self.snapshot_pack = self.dir / "snapshot.tgz"

    def folders(self) -> tuple[Path, ...]:
        return (self.inbox, self.project, self.scratch, self.run, self.work / "home", self.work / "tmp")

    def exit(self, call_id: str) -> Path:
        return self.run / f"{call_id}.exit"

    def call(self, call_id: str) -> rw.Paths:
        """A one-shot worker's paths whose log is this call's own file."""
        paths = rw.Paths(self.root)
        paths.log = self.run / f"{call_id}.log"
        return paths


def _write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name("." + path.name + ".part")
    part.write_text(text)
    part.replace(path)


def blender_argv(blender: str, blend: Path, socket_path: Path, compute: str) -> list[str]:
    return [blender, "-b", "--factory-startup", "--disable-autoexec", "-noaudio", str(blend), "--python-exit-code",
            str(scene_rule.EXIT_CODE), "--python", SESSION_BLENDER, "--", "--socket", str(socket_path),
            "--compute", compute]


def spawn_blender(argv: list[str], *, cwd: Path, env: Mapping[str, str]) -> subprocess.Popen:
    return subprocess.Popen(argv, cwd=str(cwd), env=dict(env), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)


#: A resident prints this line with a call's seq on its output just before it answers (session_blender's ``send``,
#: tool_run's and session_mujoco's ``mark_answered``). The output and the answer travel apart, so the server waits for
#: the line before it closes a call's log. It may follow text that ended in no newline.
ANSWERED = b"render_session: answered "
ANSWERED_LINE = re.compile(re.escape(ANSWERED) + rb"([0-9]{1,18})\r?\n?\Z")
SETTLE_S = 2.0


class _Resident:
    """A long-lived process the session asks one request at a time: one JSON line out, the answer with the same
    ``seq`` back on ``answers`` (None when it went away). What it prints goes to whichever log is current."""

    proc: subprocess.Popen
    stream: Any

    def __init__(self) -> None:
        self.answers: queue.Queue = queue.Queue()
        self.seq = 0
        self.hello: dict = {}
        self._heard, self._closed, self._quiet = 0, False, threading.Condition()

    def _copy_output(self, stream: Any, sink: Callable[[bytes], None]) -> None:
        """Every line it prints to ``sink``, but the ``ANSWERED`` lines, which let ``settle`` go on."""
        try:
            for line in iter(stream.readline, b""):
                marker = ANSWERED_LINE.search(line)
                if marker is None:
                    sink(line)
                    continue
                if marker.start():
                    sink(line[:marker.start()] + b"\n")
                with self._quiet:
                    self._heard = int(marker.group(1))
                    self._quiet.notify_all()
        finally:
            with self._quiet:
                self._closed = True
                self._quiet.notify_all()

    def settle(self) -> bool:
        """Wait, ``SETTLE_S`` at most, until everything it printed before its last answer is in the log, or all it ever
        printed once it is gone. False when the time ran out."""
        with self._quiet:
            return self._quiet.wait_for(lambda: self._closed or self._heard >= self.seq, SETTLE_S)

    def _read_answers(self, lines: Any) -> None:
        try:
            for line in lines:
                self.answers.put(json.loads(line))
        except (OSError, ValueError):
            pass
        self.answers.put(None)

    def ask(self, doc: Mapping[str, Any], timeout_s: float) -> tuple[str, dict | None]:
        """Send one request and wait for its answer. The outcome is explicit: ``("answered", answer)``, ``("gone",
        None)`` when the process closed its stream or exited, or ``("timeout", None)`` when the time ran out with the
        process still running. A closed stream is "gone" even before the process is reaped, so a crash is never
        mistaken for an overrun."""
        self.seq += 1
        try:
            self.stream.write(json.dumps({**doc, "seq": self.seq}).encode() + b"\n")
            self.stream.flush()
        except (OSError, ValueError):
            return "gone", None
        deadline = time.monotonic() + max(0.0, timeout_s)
        while True:
            left = deadline - time.monotonic()
            if left <= 0:
                return "timeout", None
            try:
                answer = self.answers.get(timeout=min(5.0, left))
            except queue.Empty:
                if self.proc.poll() is not None:
                    return "gone", None
                continue
            if answer is None:
                return "gone", None
            if answer.get("seq") == self.seq:
                return "answered", answer

    def exit_code(self) -> int | None:
        """The exit code of a process whose stream closed, waiting briefly for it to be reaped."""
        try:
            return self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            return self.proc.wait()

    def alive(self) -> bool:
        return self.proc.poll() is None

    def _quit(self) -> None:
        if self.alive():
            try:
                self.stream.write(b'{"quit": true}\n')
                self.stream.flush()
            except (OSError, ValueError):
                pass
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()


class Blender(_Resident):
    """The long-lived Blender and its socket. Its output goes to whichever log is current."""

    def __init__(self, proc: subprocess.Popen, connection: socket.socket, sink: Callable[[bytes], None]) -> None:
        super().__init__()
        self.proc, self.connection = proc, connection
        self.stream = connection.makefile("rwb")
        if proc.stdout is not None:
            threading.Thread(target=self._copy_output, args=(proc.stdout, sink), daemon=True).start()

    def greet(self, timeout_s: float) -> bool:
        """Read the hello Blender sends once its file is loaded, then answer every later line on a thread."""
        self.connection.settimeout(timeout_s)
        try:
            line = self.stream.readline()
            hello = json.loads(line) if line else None
        except (OSError, ValueError):
            hello = None
        self.connection.settimeout(None)
        if not isinstance(hello, dict) or not hello.get("hello"):
            return False
        self.hello = hello
        threading.Thread(target=self._read_answers, args=(self.stream,), daemon=True).start()
        return True

    def stop(self) -> None:
        self._quit()
        try:
            self.connection.close()
        except OSError:
            pass


def spawn_models(argv: list[str], *, cwd: Path, env: Mapping[str, str]) -> subprocess.Popen:
    return subprocess.Popen(argv, cwd=str(cwd), env=dict(env), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)


class Models(_Resident):
    """A model session's resident ML process (``tool_run.py serve <verb>``): requests on its stdin, answers on its
    stdout, and whatever its verbs print (its stderr) copied into whichever log is current."""

    def __init__(self, proc: subprocess.Popen, sink: Callable[[bytes], None]) -> None:
        super().__init__()
        self.proc, self.stream = proc, proc.stdin
        threading.Thread(target=self._copy_output, args=(proc.stderr, sink), daemon=True).start()
        threading.Thread(target=self._read_answers, args=(proc.stdout,), daemon=True).start()

    def greet(self, timeout_s: float) -> bool:
        """The hello the process sends once its models are loaded."""
        try:
            hello = self.answers.get(timeout=timeout_s)
        except queue.Empty:
            return False
        if not isinstance(hello, dict) or not hello.get("hello"):
            if isinstance(hello, dict):
                self.hello = hello
            return False
        self.hello = hello
        return True

    def stop(self) -> None:
        self._quit()


class SessionServer:
    def __init__(self, root: Path | str = "/", *, spawn: Callable[..., subprocess.Popen] = spawn_blender,
                 spawn_models: Callable[..., subprocess.Popen] = spawn_models,
                 report: Callable[[dict], None] | None = None, clock: Callable[[], float] = time.time,
                 tick_s: float = INBOX_TICK_S, hello_s: float = HELLO_S,
                 gpu_gate: gpu_gate_mod.GpuGate | None = None) -> None:
        self.paths = SessionPaths(root)
        #: The program paths of the root's record (``protocol.image_carries``): Blender and the model interpreters.
        self.tools = rw.image_carries(rw.Paths(root))["tools"]
        self.spawn, self.report, self.clock, self.tick_s, self.hello_s = spawn, report, clock, tick_s, hello_s
        self.spawn_models = spawn_models
        self.gpu_gate: gpu_gate_mod.GpuGate | None = gpu_gate
        self.call_meters: dict[str, dict[str, Any]] = {}
        self._call_gpu_wait_s: float | None = None
        self.session: WorkerSession | None = None
        self.blender: Blender | None = None
        self.blend: Path | None = None   # the loaded scene's file, which a pushed file never replaces
        self.models: Models | None = None
        self.session_log: rw.Log | None = None
        self.current: rw.Log | None = None
        self.done: set[str] = set()
        #: Why this state ends after its current call (a scripted call's reset; ``session_blender.py``, Scripts).
        self.retire: str | None = None
        #: A ``work`` session's snapshot (``session_snapshot``): the gateway's offer, the ready state written last
        #: (a taken snapshot is added to it), whether a call ran since the last pack, the pack under way and its stop.
        self.offer: dict[str, Any] | None = None
        self.ready: dict[str, Any] | None = None
        self.changed = False
        self.packing: threading.Thread | None = None
        self.pack_stop = threading.Event()
        self.state_lock = threading.RLock()
        self.serving = False

    # -- reporting ---------------------------------------------------------------------------------------------

    def _state(self, doc: dict) -> None:
        with self.state_lock:
            if doc.get("state") != "ready":
                self.serving = False   # ended, lost or failed: a pack that finishes later reports nothing
            _write_atomic(self.paths.state, json.dumps(doc, sort_keys=True))
        if self.report is not None:
            self.report({"event": "state", **doc, "at": round(self.clock(), 3)})

    def _sink(self, data: bytes) -> None:
        log = self.current or self.session_log
        if log is not None:
            try:
                log.write(data)
            except (OSError, ValueError):
                pass

    def _line(self, text: str) -> None:
        self._sink(f"session_server: {text}\n".encode())

    @staticmethod
    def _settle(resident: _Resident, log: rw.Log) -> None:
        """The call's log waits for the last lines its process printed, and says so when they did not come."""
        if not resident.settle():
            log.line(f"the last lines this call printed did not arrive in {SETTLE_S:g} s: some may be missing here")

    def _need(self, name: str) -> str:
        """The path of a program of this host's record; a host without it fails the session ``NOT_IN_IMAGE``."""
        path = self.tools.get(name)
        if not path:
            raise rw.WorkerFailure("NOT_IN_IMAGE", f'this engine has no {name}: run "render setup" where it runs to '
                                   "find or fetch it")
        return path

    # -- load --------------------------------------------------------------------------------------------------

    def load(self) -> bool:
        started = time.monotonic()
        for folder in self.paths.folders():
            folder.mkdir(parents=True, exist_ok=True)
        self.session_log = rw.Log(self.paths.log, "ab")
        try:
            self.session = WorkerSession.from_json(json.loads(self.paths.session.read_text()))
        except (OSError, ValueError, RenderRefusal) as error:
            message = getattr(error, "message", None) or str(error)
            self._state({"state": "failed", "error": {"code": "SESSION_LOAD_FAILED",
                                                      "message": f"the session file: {message}"[:500]}})
            return False
        self._state({"state": "loading"})
        try:
            if self._model_kind():
                self.models = self._start_models(self.session)
            elif self._world_kind():
                restored = self._restore()
                self._materialize_world(self.session)
            else:
                blend = self.blend = self._materialize(self.session)
                self.blender = self._start(blend, self.session.compute)
        except rw.WorkerFailure as failure:
            error = {"code": failure.code, "message": failure.message[:500]}
            if failure.input_name:
                error["input"] = failure.input_name
            self._line(f"{failure.code}: {failure.message}")
            self._state({"state": "failed", "error": error})
            return False
        if self._world_kind():
            ready = {"state": "ready", "load_s": round(time.monotonic() - started, 3),
                     "versions": {"family": self.session.op_family, "files": len(self.session.inputs),
                                  "compute": self.session.compute}}
            if restored is not None:
                ready["snapshot"] = restored
            self.ready, self.serving = ready, True
            self._state(ready)
            return True
        if self.models is not None:
            hello = self.models.hello
            self._state({"state": "ready", "load_s": round(time.monotonic() - started, 3),
                         "versions": {"verb": hello.get("verb"), "models": hello.get("models"),
                                      "models_load_s": hello.get("load_s"), "compute": self.session.compute}})
            return True
        hello = self.blender.hello
        self._state({"state": "ready", "load_s": round(time.monotonic() - started, 3),
                     "versions": {"blender": hello.get("blender"), "engine": hello.get("engine"),
                                  "file": blend.relative_to(self.paths.project).as_posix(),
                                  "compute": self.session.compute, "scripts": True}})   # a render may bring its script
        return True

    def _model_kind(self) -> bool:
        return (protocol.SESSION_FAMILIES.get(self.session.op_family) or {}).get("kind") == "model"

    def _world_kind(self) -> bool:
        return (protocol.SESSION_FAMILIES.get(self.session.op_family) or {}).get("kind") == "world"

    def _gpu_active(self) -> bool:
        """Whether this session runs on a GPU (declared compute or active GPU device in hello)."""
        if self.session is not None and self.session.compute == "gpu":
            return True
        if self.blender is not None:
            gpu_val = self.blender.hello.get("gpu")
            if gpu_val and str(gpu_val).strip().lower() not in ("none", "cpu", "false", "0"):
                return True
        if self.models is not None:
            dev = self.models.hello.get("device") or self.models.hello.get("compute")
            if dev and str(dev).strip().lower().startswith(("cuda", "gpu")):
                return True
        return False

    def _resolve_gpu_gate(self) -> gpu_gate_mod.GpuGate:
        if self.gpu_gate is None:
            self.gpu_gate = gpu_gate_mod.GpuGate.from_env()
        return self.gpu_gate

    @contextlib.contextmanager
    def _gpu_slot(self, call: WorkerCall, meter: rw.Meter, log: rw.Log) -> Iterator[None]:
        """Acquire a GPU semaphore slot for GPU-backed calls and record ``gpu_wait_s``."""
        if not self._gpu_active():
            yield
            return
        gate = self._resolve_gpu_gate()
        timeout = max(0.0, min(float(call.deadline_unix), self.clock() + call.wall_s) - self.clock())
        try:
            with gate.acquire(timeout_s=timeout) as wait_s:
                rounded = round(wait_s, 4)
                meter.gpu_wait_s = rounded
                self._call_gpu_wait_s = rounded
                log.line(f"gpu_gate: waited {rounded} s")
                yield
        except TimeoutError:
            raise rw.WorkerFailure(
                "WALL_EXCEEDED",
                f"timed out waiting for a GPU slot within the call's {call.wall_s} s wall",
            ) from None

    def _materialize_world(self, session: WorkerSession) -> None:
        """Download every file of a ``work`` session's world into ``project`` as private writable copies."""
        meter = rw.Meter()
        for item in session.inputs:
            name = item.get("name")
            if not protocol.valid_path(name):
                raise rw.WorkerFailure("SESSION_LOAD_FAILED", f"input {str(name)[:80]!r} is not a tree path")
        if session.inputs:
            rw._parallel(lambda item: rw.download(item, self.paths.project / item["name"], meter), session.inputs)
        if rw.isolated():
            rw._hand_tree(self.paths.project)
        self._line(f"work world: {len(session.inputs)} inputs, {meter.bytes_in} bytes")

    # -- a work session's home as a cache (session_snapshot) -------------------------------------------------------

    def _restore(self) -> dict[str, Any] | None:
        """The gateway's snapshot unpacked into ``home`` before the world is materialized; the ready state's
        ``snapshot`` fact: ``{restored: true, bytes, restore_s}``, or ``{restored: false, reason}`` (none offered, its
        bytes not the declared ones, or an archive refused: the session opens cold and the log says why). None when
        the gateway made no offer (no ``snapshot.json``)."""
        try:
            offer = json.loads(self.paths.snapshot_offer.read_text())
        except FileNotFoundError:
            return None
        except (OSError, ValueError) as error:
            self._line(f"snapshot offer unreadable ({type(error).__name__}): opening cold, taking none")
            return {"restored": False, "reason": "the snapshot offer is unreadable"}
        self.offer = offer if isinstance(offer, dict) else {}
        item = self.offer.get("restore")
        if not isinstance(item, dict):
            return {"restored": False, "reason": "no snapshot"}
        started, archive = time.monotonic(), self.paths.snapshot_pack
        try:
            rw.download({"name": "snapshot.tgz", "url": item.get("url"), "sha256": item.get("sha256"),
                         "bytes": int(item.get("bytes") or 0)}, archive, rw.Meter())
            held = session_snapshot.unpack(archive, self.paths.work)
        except rw.WorkerFailure as failure:
            reason = f"{failure.code}: {failure.message}"[:300]
        except (session_snapshot.Refused, OSError, ValueError, TypeError) as error:
            reason = f"refused: {error}"[:300]
        else:
            if rw.isolated():
                rw._hand_tree(self.paths.work / session_snapshot.TOP)
            seconds = round(time.monotonic() - started, 3)
            self._line(f"snapshot restored: {held} bytes of home in {seconds} s")
            return {"restored": True, "bytes": held, "restore_s": seconds}
        finally:
            archive.unlink(missing_ok=True)
        shutil.rmtree(self.paths.work / ".snapshot-restore", ignore_errors=True)
        self._line(f"snapshot not restored ({reason}): opening cold")
        return {"restored": False, "reason": reason}

    def _maybe_pack(self, quiet_for: float) -> None:
        """Pack ``home`` on its own thread once the session has been quiet after a call for ``quiet_s``: never while a
        call runs, never twice for the same calls, never after the session ended."""
        put = (self.offer or {}).get("put")
        if (not self.changed or self.packing is not None or not isinstance(put, dict)
                or quiet_for < session_snapshot.quiet_s(self.session.idle_s)):
            return
        self.changed = False
        self.pack_stop = stop = threading.Event()
        self.packing = threading.Thread(target=self._pack, args=(put, stop), name="snapshot-pack", daemon=True)
        self.packing.start()

    def _pack(self, put: Mapping[str, Any], stop: threading.Event) -> None:
        """One snapshot: packed, hashed, uploaded within ``UPLOAD_S``, then added to the ready state as
        ``snapshot_taken`` (``{sha256, bytes, archive_bytes, at}``) for the gateway to record. A call that arrives
        while packing abandons it; a home past ``MAX_BYTES``, a failed or slow upload, or a session that ended
        meanwhile is no snapshot, and the log says why. The session's close and its meters wait for none of it."""
        archive = self.paths.snapshot_pack
        try:
            held = session_snapshot.pack(self.paths.work, archive, stop)
            if held is None:
                self._line("snapshot abandoned: a call arrived while home was packed")
                return
            digest, size = hashlib.sha256(), 0
            with archive.open("rb") as stream:
                for block in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(block)
                    size += len(block)
            if stop.is_set():
                self._line("snapshot abandoned: the session moved on before it was sent")
                return
            failed = session_snapshot.bounded(lambda: rw.write_slot(put, archive, rw.Meter()),
                                              session_snapshot.UPLOAD_S)
            if failed is not None:
                self._line(f"no snapshot: the upload did not finish ({failed})")
                return
            taken = {"sha256": digest.hexdigest(), "bytes": held, "archive_bytes": size, "at": round(self.clock(), 3)}
            with self.state_lock:
                if not self.serving or self.ready is None:
                    self._line("no snapshot: the session ended before it was sent")
                    return
                self.ready = {**self.ready, "snapshot_taken": taken}
                self._state(self.ready)   # under the lock: an end written meanwhile is never overwritten
            self._line(f"snapshot taken: {held} bytes of home, {size} bytes packed")
        except (session_snapshot.Refused, OSError, ValueError, EOFError) as error:
            self._line(f"no snapshot: {type(error).__name__}: {error}"[:300])
        except Exception as error:  # noqa: BLE001 - a cache never fails the session
            self._line(f"no snapshot: {type(error).__name__}: {error}"[:300])
        finally:
            archive.unlink(missing_ok=True)
            self.packing = None

    def _resident(self) -> Blender | Models:
        return self.models if self.models is not None else self.blender

    def _start_models(self, session: WorkerSession) -> Models:
        """The op's resident ML process, its models loaded; it reads no input of the session's (there is none)."""
        if session.inputs or session.op not in MODEL_VERBS or session.op != session.op_family:
            raise rw.WorkerFailure("SESSION_LOAD_FAILED", f"a {session.op_family} model session opens on its op's "
                                   "models and no inputs")
        env = {**os.environ, "HOME": str(self.paths.work / "home"), "TMPDIR": str(self.paths.work / "tmp")}
        self._need(SERVE_PYTHON.get(session.op, "python.ml"))
        proc = self.spawn_models(serve_command(session.op, self.tools), cwd=self.paths.work, env=env)
        models = Models(proc, self._sink)
        if not models.greet(self.hello_s):
            reason = models.hello.get("error") or f"exit {proc.poll()}"
            models.stop()
            raise rw.WorkerFailure("SESSION_LOAD_FAILED", f"the {MODEL_VERBS[session.op]} models did not load: "
                                   f"{reason}"[:500])
        self._line(f"{MODEL_VERBS[session.op]} holds {', '.join(models.hello.get('models') or [])} "
                   f"(loaded in {models.hello.get('load_s')} s)")
        return models

    def _materialize(self, session: WorkerSession) -> Path:
        """Every session input downloaded, hash-checked, into ``project`` as the session's own file. A scene session
        runs the caller's code (``ops.SESSIONS_RUN_CALLER_CODE``: its ``exec``), so, as ``ops.private_inputs`` gives a
        one-shot op of that kind, each input is a private writable copy and never a link to a store: an ``exec`` that
        edits one in place edits the session's copy. A pushed file (``_push``) is renamed over its name the same way.
        A model session runs the engine's verbs only, so its calls' inputs are the store's read-only links
        (``render_worker.materialize``)."""
        meter, blends = rw.Meter(), []
        if (protocol.SESSION_FAMILIES.get(session.op_family) or {}).get("kind") != "scene":
            raise rw.WorkerFailure("SESSION_LOAD_FAILED", f"this server holds Blender scenes, not {session.op_family}")
        for item in session.inputs:
            name = item.get("name")
            if not protocol.valid_path(name):
                raise rw.WorkerFailure("SESSION_LOAD_FAILED", f"input {str(name)[:80]!r} is not a tree path")
            rw.download(item, self.paths.project / name, meter)
            if name.endswith(".blend"):
                blends.append(name)
        self._line(f"{len(session.inputs)} inputs, {meter.bytes_in} bytes")
        if not blends:
            raise rw.WorkerFailure("SESSION_LOAD_FAILED", "a Blender session loads a .blend input; there is none")
        return self.paths.project / blends[0]

    def _start(self, blend: Path, compute: str) -> Blender:
        if not hasattr(socket, "AF_UNIX"):
            raise rw.WorkerFailure("SESSION_LOAD_FAILED", "a Blender session talks over a Unix socket, which this "
                                   "host's Python has none of (Windows): render one-shot calls instead")
        path = self.paths.socket
        path.unlink(missing_ok=True)
        listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        listener.bind(str(path))
        listener.listen(1)
        listener.settimeout(self.hello_s)
        env = {**os.environ, "HOME": str(self.paths.work / "home"), "TMPDIR": str(self.paths.work / "tmp")}
        proc = self.spawn(blender_argv(self._need("blender"), blend, path, compute), cwd=self.paths.project, env=env)
        try:
            connection, _ = listener.accept()
        except OSError:
            proc.kill()
            raise rw.WorkerFailure("SESSION_LOAD_FAILED", f"Blender did not open {blend.name} in {self.hello_s:.0f} s "
                                   f"(exit {proc.poll()})") from None
        finally:
            listener.close()
        blender = Blender(proc, connection, self._sink)
        if not blender.greet(self.hello_s):
            blender.stop()
            raise rw.WorkerFailure("SESSION_LOAD_FAILED", f"Blender ended before it loaded {blend.name}")
        self._line(f"Blender {blender.hello.get('blender')} holds {blend.name}, engine {blender.hello.get('engine')}, "
                   f"persistent data {'on' if blender.hello.get('persistent_data') else 'off'}")
        return blender

    # -- serve -------------------------------------------------------------------------------------------------

    def serve(self) -> int:
        try:
            if not self.load():
                return WORKER_FAILED
            session, last = self.session, self.clock()
            while True:
                now = self.clock()
                if now >= session.deadline_unix:
                    return self._end("max_s")
                if now - last >= session.idle_s:
                    return self._end("idle")
                if not self._world_kind():
                    resident = self._resident()
                    if not resident.alive():
                        what = "the models' process" if resident is self.models else "Blender"
                        return self._lost(f"{what} exited {resident.proc.poll()} between calls")
                taken = self._next_call()
                if taken is None:
                    if self._world_kind():
                        self._maybe_pack(now - last)
                    time.sleep(self.tick_s)
                    continue
                self.pack_stop.set()   # a pack under way stops: the call may change home while it is read
                lost = self.run_call(*taken)
                last = self.clock()
                self.changed = True
                if lost:
                    return self._lost(lost)
                if self.retire:
                    return self._end(f"recycled: {self.retire}")
        finally:
            self.pack_stop.set()   # ended or lost: a pack under way stops, and nothing waits for it
            for resident in (self.blender, self.models):
                if resident is not None:
                    resident.stop()
            self.paths.socket.unlink(missing_ok=True)

    def _end(self, reason: str) -> int:
        self._line(f"session ends: {reason}")
        self._state({"state": "ended", "reason": reason})
        return 0

    def _lost(self, message: str) -> int:
        self._line(f"session lost: {message}")
        self._state({"state": "lost", "error": {"code": "SESSION_LOST", "message": message[:500]}})
        return WORKER_FAILED

    def _next_call(self) -> tuple[str, Any] | None:
        try:
            files = [p for p in self.paths.inbox.iterdir() if p.suffix == ".json" and not p.name.startswith(".")]
        except OSError:
            return None
        for path in sorted(files, key=lambda p: (p.stat().st_mtime_ns, p.name)):
            call_id = path.stem
            try:
                raw = json.loads(path.read_text())
            except (OSError, ValueError):
                raw = None
            path.unlink(missing_ok=True)
            if call_id in self.done or self.paths.exit(call_id).exists():
                continue   # a call delivered twice is answered once
            return call_id, raw
        return None

    def run_call(self, call_id: str, raw: Any) -> str | None:
        """One session call, answered like any worker call. The reason the session is lost, or None."""
        session, started, meter = self.session, rw.now_iso(), rw.Meter()
        paths = self.paths.call(call_id)
        log = rw.Log(paths.log, "wb")
        self.current = log
        self.facts_metrics = None
        self._call_gpu_wait_s = None
        exit_code, outputs, ignored, failure, lost, verified, raised = WORKER_FAILED, [], [], None, None, 0, None
        op_run: rw.OpRun | None = None   # a work call's op run: its exit and the tail of what it printed
        doc = raw if isinstance(raw, dict) else {}
        try:
            try:
                call = WorkerCall.from_json(raw)
            except RenderRefusal as refusal:
                raise rw.WorkerFailure(refusal.code, refusal.message) from None
            doc = call.to_json()
            log.line(f"{call.call_id} attempt {call.attempt}: {call.op} in session {session.session_id}")
            if call.call_id != call_id:
                raise rw.WorkerFailure("BAD_REQUEST", f"the inbox file {call_id} holds call {call.call_id}")
            if call.session_id != session.session_id or (not self._world_kind() and call.op != session.op):
                raise rw.WorkerFailure("BAD_REQUEST", f"session {session.session_id} runs {session.op}; this call is "
                                       f"{call.op} for session {call.session_id}")
            if call.code is not None:
                raise rw.WorkerFailure("BAD_REQUEST", "a session call installs no code bundle")
            if self._world_kind():
                if call.inputs or call.removed:
                    self._push(call.call_id, list(call.inputs), call.removed, meter, log)
                    verified = len(call.inputs)
                op_run = rw.OpRun()
                outputs, ignored, exit_code = self._work_call(call, paths, meter, log, op_run)
            elif self.models is not None:
                outputs, exit_code, lost = self._model_call(call, paths, meter, log)
                verified = len(call.inputs)
            else:
                is_exec = set(call.params) == {"exec"} and isinstance(call.params["exec"], str)
                script = None if is_exec else call.params.get("script")
                script_item = self._script_input(call, script)
                if script is not None and script_item is None:
                    raise rw.WorkerFailure("BAD_REQUEST", "a render's script is one .py file among its inputs, at a tree "
                                           "path that is no project file")
                world_items = [i for i in call.inputs if i is not script_item]
                if (world_items or call.removed) and call.params == {"save": True}:
                    raise rw.WorkerFailure("BAD_REQUEST", "a save writes the live scene and brings no files")
                reload = None
                if world_items or call.removed:   # a world writer's exec or render: the world's changed files first
                    reload = self._push(call.call_id, world_items, call.removed, meter, log)
                    verified = len(world_items)
                if is_exec:
                    message = {"exec": call.params["exec"]}
                elif call.params == {"save": True}:
                    message = {"save": True}
                else:
                    # The session op's own bound on samples (16 on blender.preview), which Blender holds too.
                    max_samples = rw.OPS[session.op].params["samples"].maximum
                    patch = {k: v for k, v in call.params.items() if k != "script"}
                    try:
                        message = {"patch": scene_rule.validate_patch(patch, compute=session.compute,
                                                                         max_samples=max_samples),
                                   "max_samples": max_samples}
                    except scene_rule.PatchError as error:
                        raise rw.WorkerFailure("OP_NOT_ALLOWED", str(error)) from None
                    # EEVEE draws only on a machine with an NVIDIA GPU: refused here, before Blender is asked
                    refusal = ("engine" in message["patch"]
                               and scene_rule.machine_refusal(session.compute, message["patch"]["engine"]))
                    if refusal:
                        raise rw.WorkerFailure("OP_NOT_ALLOWED", refusal + ". This session's machine cannot change: "
                                               "a one-shot blender.render or blender.preview call with engine "
                                               "BLENDER_EEVEE waits for a GPU machine")
                if reload is not None:
                    message["reload"] = reload
                if script_item is not None:
                    message["script"] = str(self._place_script(script_item, meter, log))
                    verified, marks = verified + 1, self._marks()
                    try:
                        outputs, exit_code, lost, raised = self._render(call, message, meter, log)
                    finally:
                        if self._marks() != marks and not self.retire:   # a later call would meet another project
                            self.retire = "the script changed the project's files"
                        Path(message["script"]).unlink(missing_ok=True)
                else:
                    outputs, exit_code, lost, raised = self._render(call, message, meter, log)
        except SessionLost as error:
            failure, lost = error, error.message
            log.line(f"{error.code}: {error.message}")
        except rw.WorkerFailure as error:
            failure = error
            log.line(f"{error.code}: {error.message}")
        self.current = None
        rw.finish(doc, paths, meter, log, exit_code=exit_code, started_at=started, outputs=outputs, ignored=ignored,
                  error=failure, inputs_verified=verified, exec_error=raised, metrics=self.facts_metrics,
                  op_run=op_run)
        _write_atomic(self.paths.exit(call_id), f"{exit_code}\n")
        self.done.add(call_id)
        call_meters: dict[str, Any] = {}
        if self._call_gpu_wait_s is not None:
            call_meters["gpu_wait_s"] = self._call_gpu_wait_s
        self.call_meters[call_id] = call_meters
        if self.report is not None:
            event: dict[str, Any] = {"event": "call", "call_id": call_id, "attempt": doc.get("attempt"),
                                     "exit_code": exit_code, "at": round(self.clock(), 3)}
            if call_meters:
                event["meters"] = dict(call_meters)
                event["gpu_wait_s"] = call_meters["gpu_wait_s"]
            self.report(event)
        return lost

    def _script_input(self, call: WorkerCall, script: Any) -> dict | None:
        """A render's ``script`` input: a ``.py`` file at a tree path among the call's inputs, never a project file;
        None when the call names no script, or names one that is not such an input."""
        if not (isinstance(script, str) and script.endswith(".py") and protocol.valid_path(script)
                and not (self.paths.project / script).exists()):
            return None
        return next((i for i in call.inputs if i.get("name") == script), None)

    def _place_script(self, item: dict, meter: rw.Meter, log: rw.Log) -> Path:
        """The script downloaded hash-checked into the project, where a one-shot render has it beside the scene."""
        self._remove_links(self.paths.project)
        target = self.paths.project / item["name"]
        try:
            rw.download(item, target, meter)
        except BaseException:
            target.unlink(missing_ok=True)
            raise
        log.line(f"script {item['name']}, {target.stat().st_size} bytes")
        return target

    def _marks(self) -> dict[str, tuple[int, int]]:
        """Every entry in the project with its size and modification time (-1, 0 for a folder or a link): what a
        script must leave as it found it."""
        marks = {}
        for folder, dirs, names in os.walk(self.paths.project, followlinks=False):
            for name in names + dirs:
                path = Path(folder) / name
                try:
                    found = os.lstat(path)
                except FileNotFoundError:
                    continue
                regular = stat.S_ISREG(found.st_mode)
                marks[str(path.relative_to(self.paths.project))] = (found.st_size if regular else -1,
                                                                     found.st_mtime_ns if regular else 0)
        return marks

    @staticmethod
    def _remove_links(tree: Path) -> int:
        """Delete every non-regular, non-directory entry (symlinks, FIFOs, etc.) under ``tree`` by descriptor,
        never following symlinks, before root writes or deletes paths in a kept work tree."""
        if not tree.exists():
            return 0
        removed = 0
        if rw.BY_FD:
            for _folder, dirs, names, dir_fd in os.fwalk(tree, topdown=False, follow_symlinks=False):
                for name in names + dirs:
                    try:
                        found = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
                    except FileNotFoundError:
                        continue
                    if not stat.S_ISDIR(found.st_mode) and not stat.S_ISREG(found.st_mode):
                        os.unlink(name, dir_fd=dir_fd)
                        removed += 1
            return removed
        for folder, dirs, names in os.walk(tree, topdown=False, followlinks=False):
            base = Path(folder)
            for name in names + dirs:
                path = base / name
                try:
                    found = os.lstat(path)
                except FileNotFoundError:
                    continue
                if not stat.S_ISDIR(found.st_mode) and not stat.S_ISREG(found.st_mode):
                    path.unlink(missing_ok=True)
                    removed += 1
        return removed

    def _push(self, call_id: str, items: list[dict], removed: Any, meter: rw.Meter, log: rw.Log) -> list[str]:
        """A world writer's exec or render brings the world's files the live scene does not hold (S5): every input downloaded
        hash-checked beside the project first, then each moved into ``project`` at its path and each ``removed`` path
        deleted there, so a wrong hash fails this call and changes no file. Never the loaded ``.blend``: the scene
        itself is the session's (a change to it detaches the writer). The paths Blender reloads (a replaced or added
        file, absolute)."""
        project, blend = self.paths.project, self.blend
        self._remove_links(project)
        names = [i.get("name") for i in items] + list(removed)
        for name in names:
            if not isinstance(name, str) or not protocol.valid_path(name):
                raise rw.WorkerFailure("BAD_REQUEST", f"{str(name)[:80]!r} is not a tree path")
            if blend is not None and project / name == blend:
                raise rw.WorkerFailure("BAD_REQUEST", f"{name} is the loaded scene; a session never replaces it")
        incoming = self.paths.work / "incoming" / call_id
        shutil.rmtree(incoming, ignore_errors=True)
        try:
            for item in items:
                rw.download(item, incoming / item["name"], meter)
            pushed = []
            for item in items:
                target = project / item["name"]
                try:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(incoming / item["name"], target)
                except OSError as error:
                    raise rw.WorkerFailure("BAD_REQUEST", f"project path collision on {item['name']}: {error}") from None
                pushed.append(str(target))
            for name in removed:
                try:
                    (project / name).unlink(missing_ok=True)
                except OSError as error:
                    raise rw.WorkerFailure("BAD_REQUEST", f"project path collision removing {name}: {error}") from None
        finally:
            shutil.rmtree(incoming, ignore_errors=True)
        log.line(f"{len(items)} files written into the project, {len(removed)} removed")
        return pushed

    def _work_call(self, call: WorkerCall, paths: rw.Paths, meter: rw.Meter,
                   log: rw.Log, op_run: rw.OpRun) -> tuple[list[dict], list[str], int]:
        """One call in a ``work`` session, directly on the mounted world tree ``self.paths.project``. ``op_run``
        keeps the op's exit and output tail, so a failed call's result carries ``stderr_tail`` as a one-shot's does."""
        self._remove_links(self.paths.project)
        paths.project = self.paths.project
        paths.scratch = self.paths.project
        # ``rw.collect`` clears ``paths.collected`` for ``declared`` ops; keep it separate from ``self.paths.project``.
        paths.collected = self.paths.work / "collected" / call.call_id
        prev_state: dict[str, dict[str, Any]] = getattr(self, "_work_state", {})
        before: dict[str, dict[str, Any]] = {}
        for rel, stream, found in rw.tree_files(self.paths.project, frozenset()):
            with stream:
                prior = prev_state.get(rel)
                if prior is not None and (found.st_size, found.st_mtime_ns) == (prior["size"], prior["mtime_ns"]):
                    before[rel] = dict(prior)
                else:
                    before[rel] = {"sha256": rw._stream_sha(stream, found.st_size), "size": found.st_size,
                                   "mtime_ns": found.st_mtime_ns}
        mounted_inputs = tuple(
            {"name": rel, "sha256": before[rel]["sha256"], "bytes": before[rel]["size"]}
            for rel in sorted(before)
        )
        mounted = WorkerCall(
            call_id=call.call_id, attempt=call.attempt, op=call.op, op_version=call.op_version,
            params=call.params, members=call.members, output_rule=call.output_rule,
            declared_outputs=call.declared_outputs, wall_s=call.wall_s, deadline_unix=call.deadline_unix,
            created_at=call.created_at, inputs=mounted_inputs,
            code=call.code, slots=call.slots, result_slot=call.result_slot,
            egress_expected=call.egress_expected, log_path=call.log_path, session_id=call.session_id,
        )
        if call.op not in rw.ops.RUNS_CALLER_CODE and call.op not in rw.ops.INPUTS_NEVER_TO_FFMPEG:
            checked = WorkerCall(
                call_id=call.call_id, attempt=call.attempt, op=call.op, op_version=call.op_version,
                params=call.params, members=call.members, output_rule="tree",
                declared_outputs=call.declared_outputs, wall_s=call.wall_s, deadline_unix=call.deadline_unix,
                created_at=call.created_at, inputs=mounted_inputs,
                code=call.code, slots=call.slots, result_slot=call.result_slot,
                egress_expected=call.egress_expected, log_path=call.log_path, session_id=call.session_id,
            )
            rw.refuse_lists(checked, self.paths.project, paths)
        if call.output_rule == "declared":
            try:
                rw.prepare_declared(self.paths.project, call.declared_outputs)
            except OSError as error:
                raise rw.WorkerFailure("BAD_REQUEST", f"project path collision preparing outputs: {error}") from None
        if rw.isolated():
            rw._hand_tree(self.paths.project)
        env = rw.op_environment(mounted, paths)
        with self._gpu_slot(call, meter, log):
            deadline = min(float(call.deadline_unix), self.clock() + call.wall_s)
            op_code = rw.run_op(mounted, self.paths.project, env, deadline, log, paths, op_run)
        outputs, ignored = rw.collect(call, paths, before)
        after_state = dict(before)
        for row in outputs:
            out_path = self.paths.project / row["path"]
            try:
                st = os.lstat(out_path)
            except OSError:
                continue
            if stat.S_ISREG(st.st_mode):
                after_state[row["path"]] = {"sha256": row["sha256"], "size": st.st_size, "mtime_ns": st.st_mtime_ns}
        self._work_state = after_state
        try:
            rw._parallel(lambda row: rw.write_slot(call.slots[row["slot"]], row["file"], meter),
                         [row for row in outputs if "slot" in row])
        finally:
            rw.close_files(outputs)
            shutil.rmtree(paths.collected, ignore_errors=True)
        return outputs, ignored, op_code

    def _model_call(self, call: WorkerCall, paths: rw.Paths, meter: rw.Meter,
                    log: rw.Log) -> tuple[list[dict], int, str | None]:
        """One call on the loaded models, in its own scratch folder: its inputs materialized and hash-checked, the
        op's builder's verb and spec run by the resident process, the declared outputs to their slots. The outputs,
        the exit code, and the reason the session is lost when the process died or overran the call's wall."""
        try:
            argv = rw.OPS[call.op].command(call)
        except (RenderRefusal, ValueError) as error:
            raise rw.WorkerFailure("OP_NOT_ALLOWED", getattr(error, "message", None) or str(error)) from None
        verb, spec = argv[3], json.loads(argv[4])
        if verb != MODEL_VERBS.get(self.session.op):
            raise rw.WorkerFailure("BAD_REQUEST", f"this session runs {MODEL_VERBS.get(self.session.op)}, not {verb}")
        # the last call's files go first: its outputs are in their slots, and a session's disk holds one call at a time
        for folder in (self.paths.scratch, self.paths.work / "collected"):
            shutil.rmtree(folder, ignore_errors=True)
        paths.scratch = self.paths.scratch / call.call_id
        paths.project = self.paths.work / "collected" / call.call_id
        paths.scratch.mkdir(parents=True)
        before = rw.materialize(call, paths.scratch, paths, meter, log)
        rw.prepare_declared(paths.scratch, call.declared_outputs)
        with self._gpu_slot(call, meter, log):
            timeout = min(float(call.deadline_unix), self.clock() + call.wall_s) - self.clock()
            outcome, answer = self.models.ask({"verb": verb, "spec": spec, "cwd": str(paths.scratch)}, timeout)
        if outcome == "timeout":
            self.models.proc.kill()
        self._settle(self.models, log)
        if outcome == "timeout":
            raise SessionLost("WALL_EXCEEDED", f"the call ran past its {call.wall_s} s wall; the models' process "
                              "was stopped")
        if outcome == "gone":
            raise SessionLost("WORKER_LOST", f"the models' process exited {self.models.exit_code()} during the call")
        code = answer.get("exit_code")
        if code != 0:
            log.line(f"{verb} failed: {answer.get('error')}")
            said = answer.get("notes") if isinstance(answer.get("notes"), dict) else {}
            if said.get("refused") in rw.OP_REFUSALS:   # a refusal by name, as a one-shot op's (OpRun.failure)
                raise rw.WorkerFailure(said["refused"], str(said.get("message") or f"{verb} refused {said['refused']}"))
            return [], code if isinstance(code, int) and code > 0 else WORKER_FAILED, None
        outputs, ignored = rw.collect(call, paths, before)
        try:
            for row in outputs:
                if "slot" in row:
                    rw.write_slot(call.slots[row["slot"]], row["file"], meter)
        finally:
            rw.close_files(outputs)   # collect hands each upload as an open stream
        notes = answer.get("notes") if isinstance(answer.get("notes"), dict) else {}
        # how the verb ran (audio.transcribe: the program that heard it, and why a held server did not), in the log
        said = "".join(f", {k} {str(v)[:300]}" for k, v in sorted(notes.items()))
        log.line(f"{len(outputs)} outputs on the loaded models, {len(ignored)} ignored{said}")
        return outputs, 0, None

    def _render(self, call: WorkerCall, message: dict, meter: rw.Meter,
                log: rw.Log) -> tuple[list[dict], int, str | None, str | None]:
        """Blender answers the call (``message``: a checked ``patch`` to render, ``exec`` Python to run on the live
        scene or ``save``) and each file it wrote goes to its slot: the outputs, the exit code, the reason the
        session is lost when Blender's answer means its cache is unsound, and what an ``exec``'s Python raised (the
        result's ``exec_error``; None when nothing did).

        With a ``script`` the frames are written to ``out/`` in the project, Blender's working directory, which is
        where a one-shot render's script finds them: it may read them, join them and add files of its own under a
        relative ``out/``. The folder is the call's alone, moved to the call's scratch once Blender answers. A project
        that brings an ``out/`` of its own keeps it, and its script sees no frame there."""
        scratch = self.paths.scratch / call.call_id
        shutil.rmtree(scratch, ignore_errors=True)
        out = scratch / "out"
        out.mkdir(parents=True)
        beside = self.paths.project / "out" if message.get("script") else None
        if beside is not None and os.path.lexists(beside):
            log.line("the project has an out/ of its own: the script's relative out/ is that one, and is not returned")
            beside = None
        if beside is not None:
            beside.mkdir()
        room, outcome = len(call.slots) - 1, None
        try:
            with self._gpu_slot(call, meter, log):
                timeout = min(float(call.deadline_unix), self.clock() + call.wall_s) - self.clock()
                outcome, answer = self.blender.ask({**message, "out": str(beside or out), "max_frames": room}, timeout)
        finally:
            if beside is not None:
                try:
                    if beside.is_symlink() or not beside.is_dir():   # the script put something else there: not outputs
                        beside.unlink(missing_ok=True)
                    else:
                        shutil.rmtree(out)   # empty, unless the script wrote there by its absolute path: not outputs
                        shutil.move(beside, out)
                except OSError as failure:   # never in place of what happened to the render
                    log.line(f"the script's out/ could not be taken from the project: {failure}")
                    if outcome == "answered" and answer.get("ok"):
                        raise
        if outcome == "timeout":
            self.blender.proc.kill()
        self._settle(self.blender, log)
        if outcome == "timeout":
            raise SessionLost("WALL_EXCEEDED", f"the render ran past the call's {call.wall_s} s wall; Blender "
                              "was stopped")
        if outcome == "gone":
            raise SessionLost("WORKER_LOST", f"Blender exited {self.blender.exit_code()} during the render")
        if answer.get("retire"):
            self.retire = str(answer["retire"])[:300]
            log.line(f"the state retires after this call: {self.retire}")
        if not answer.get("ok"):
            error = str(answer.get("error") or "Blender refused the call")
            log.line(error)
            if answer.get("fatal"):
                return [], CALL_FAILED, error, None
            if error.startswith(SLOTS_EXCEEDED):
                raise rw.WorkerFailure(SLOTS_EXCEEDED, error)
            return [], CALL_FAILED, None, None
        files = []
        for file in sorted(p for p in out.rglob("*") if p.is_file() and not p.is_symlink()):
            if protocol.output_allowed("declared", ("out/",), f"out/{file.relative_to(out).as_posix()}"):
                files.append(file)
            else:   # a name no tree path may have: ignored, as a one-shot render ignores it
                log.line(f"ignored {file.name!r}: its name is not a tree path")
        if len(files) > room:
            raise rw.WorkerFailure(SLOTS_EXCEEDED, f"Blender wrote {len(files)} files; the call has {room} slots")
        outputs = []
        for k, file in enumerate(files):
            rel = f"out/{file.relative_to(out).as_posix()}"
            row = {"path": rel, "sha256": rw.file_sha256(file), "size_bytes": file.stat().st_size,
                   "media_type": rw.media_type(rel), "slot": k, "file": file}
            if row["size_bytes"] > int(call.slots[k]["max_bytes"]):
                raise rw.WorkerFailure("OUTPUT_TOO_LARGE", f"{rel} is {row['size_bytes']} bytes")
            rw.write_slot(call.slots[k], file, meter)
            outputs.append(row)
        if answer.get("reloaded"):
            log.line(f"Blender reloaded {', '.join(str(n) for n in answer['reloaded'])[:500]}")
        self.facts_metrics = self._facts_metrics(call.op, answer.get("facts"), log)
        raised = str(answer["exec_error"])[:500] if answer.get("exec_error") else None
        if raised:
            log.line(f"the exec raised {raised}; its traceback is in out/stdout.txt")
        log.line(f"{len(outputs)} files in {answer.get('render_s')} s, engine {answer.get('engine')}, "
                 f"gpu {answer.get('gpu')}")
        return outputs, 0, None, raised

    @staticmethod
    def _facts_metrics(op: str, facts: Any, log: rw.Log) -> dict[str, Any] | None:
        """The call's ``metrics.json`` from the scene's facts Blender sent (``scene_facts.metrics``): what is wrong
        with the scene, named, beside the call's outputs. None when Blender sent none or they do not read (the record
        then holds the exit's metrics, as before); never raises."""
        if not isinstance(facts, dict):
            return None
        if facts.get("error"):
            log.line(f"the scene's facts were not collected: {str(facts['error'])[:300]}")
            return None
        try:
            doc = scene_facts.metrics(op, facts, rw.run_record)
        except scene_facts.FactsError as error:
            log.line(f"the scene's facts were refused: {error}")
            return None
        failed = ", ".join(doc["blockers_failed"] + [w["id"] for w in doc["warnings_raised"]])
        log.line(f"scene facts: {doc['verdict']}{' (' + failed + ')' if failed else ''}")
        return doc


# -- the GPU node ------------------------------------------------------------------------------------------

class EventLog:
    """Appends one JSON line per event to the session's events blob (an append link, ``sp=a``). Each block is placed
    by ``x-ms-blob-condition-appendpos``; a 412 on a retry means the earlier try landed."""

    def __init__(self, url: str, *, opener: Callable[..., Any] = urllib.request.urlopen) -> None:
        self.url, self.opener = url, opener
        self.position = 0
        self.lock = threading.Lock()

    def append(self, event: Mapping[str, Any]) -> bool:
        data = (json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n").encode()
        with self.lock:
            for attempt in range(3):
                request = urllib.request.Request(
                    self.url + "&comp=appendblock", data=data, method="PUT",
                    headers={"Content-Length": str(len(data)), "x-ms-version": STORAGE_VERSION,
                             "x-ms-blob-condition-appendpos": str(self.position)})
                try:
                    with self.opener(request, timeout=30):
                        pass
                except urllib.error.HTTPError as error:
                    if error.code == 412 and attempt > 0:
                        break   # the earlier try landed before its answer was lost
                    if error.code < 500:
                        return False
                    continue
                except (urllib.error.URLError, OSError):
                    continue
                break
            else:
                return False
            self.position += len(data)
            return True


class CallsMirror:
    """Reads the session's calls blob each tick and moves each new call into the inbox, atomically."""

    def __init__(self, url: str, inbox: Path, session_id: str, *,
                 opener: Callable[..., Any] = urllib.request.urlopen) -> None:
        self.url, self.inbox, self.session_id, self.opener = url, inbox, session_id, opener
        self.etag: str | None = None
        self.delivered: set[str] = set()

    def once(self) -> int:
        """The calls moved into the inbox, or -1 when the blob could not be read."""
        headers = {"x-ms-version": STORAGE_VERSION}
        if self.etag:
            headers["If-None-Match"] = self.etag
        try:
            with self.opener(urllib.request.Request(self.url, headers=headers), timeout=30) as answer:
                body, etag = answer.read(), answer.headers.get("ETag")
        except urllib.error.HTTPError as error:
            return 0 if error.code == 304 else -1
        except (urllib.error.URLError, OSError):
            return -1
        try:
            doc = json.loads(body)
        except ValueError:
            return -1
        if not isinstance(doc, dict) or doc.get("session_id") != self.session_id:
            return -1
        self.etag = etag or None
        moved = 0
        for call in doc.get("calls") or []:
            call_id = call.get("call_id") if isinstance(call, dict) else None
            if not isinstance(call_id, str) or not protocol.ID_RE.fullmatch(call_id) or call_id in self.delivered:
                continue
            _write_atomic(self.inbox / f"{call_id}.json", json.dumps(call, separators=(",", ":")))
            self.delivered.add(call_id)
            moved += 1
        return moved

    def run(self, stop: threading.Event, tick_s: float) -> None:
        while not stop.wait(tick_s):
            self.once()


def drop_to(uid: int, root: Path) -> None:
    """Hand ``/work`` to ``uid`` and become it, for every thread of this process."""
    work = root / "work"
    for path in [work, *work.rglob("*")]:
        os.lchown(path, uid, uid)
    os.setgroups([])
    os.setgid(uid)
    os.setuid(uid)


def gpu(session_url: str, calls_url: str, events_url: str, *, root: Path | str = "/",
        spawn: Callable[..., subprocess.Popen] = spawn_blender, become: Callable[[int, Path], None] = drop_to,
        opener: Callable[..., Any] = urllib.request.urlopen, tick_s: float = CALLS_BLOB_TICK_S) -> int:
    paths = SessionPaths(root)
    for folder in paths.folders():
        folder.mkdir(parents=True, exist_ok=True)
    events = EventLog(events_url, opener=opener)
    try:
        rw.fetch_whole(session_url, paths.session, rw.Meter())
        session_id = json.loads(paths.session.read_text())["session_id"]
    except (urllib.error.URLError, OSError, ValueError, KeyError, TypeError) as error:
        events.append({"event": "state", "state": "failed", "at": round(time.time(), 3),
                       "error": {"code": "SESSION_LOAD_FAILED", "message": f"the session file: {error}"[:500]}})
        return WORKER_FAILED
    become(UID, paths.root)
    stop = threading.Event()
    mirror = CallsMirror(calls_url, paths.inbox, session_id, opener=opener)
    threading.Thread(target=mirror.run, args=(stop, tick_s), daemon=True).start()
    try:
        return SessionServer(paths.root, spawn=spawn, report=events.append).serve()
    finally:
        stop.set()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="session_server.py")
    sub = parser.add_subparsers(dest="step", required=True)
    serve = sub.add_parser("serve")
    serve.add_argument("--root", default="/")
    node = sub.add_parser("gpu")
    node.add_argument("--session", required=True)
    node.add_argument("--calls", required=True)
    node.add_argument("--events", required=True)
    args = parser.parse_args(argv)
    if args.step == "serve":
        return SessionServer(args.root).serve()
    return gpu(args.session, args.calls, args.events)


if __name__ == "__main__":
    sys.exit(main())
