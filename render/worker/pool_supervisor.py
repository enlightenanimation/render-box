#!/usr/bin/env python3
"""The machine half of the render pool: one supervisor runs many sessions' items at once on one machine.

Render Box's sessions are logical branches of a world that never hold a machine (render-engine.md, Pooled machines;
the map's part 5, changes 11, 17 and 19). A machine is a pool of slots that serves every session's steps: the gateway
places a step on a machine (affinity first, then cache, then the least loaded), and this supervisor, on that machine,
admits it against what is free, runs it in a cgroup of its own and keeps the engines that are costly to start resident
between steps. It runs as root from the image (``python3 /opt/render/render/worker/pool_supervisor.py serve``), uses
the standard library only, and holds no credential: inputs and outputs still move by the signed links the worker uses.

**Declared resources.** Every item says what it needs (``Need``): CPU cores, RAM, GPU memory and a GPU share. Admission
(``Pool.admit``) packs both axes against the machine (``Capacity``), less a reserve for the system and the resident
engines; an item that does not fit is refused at once with ``NO_ROOM`` and the free amounts, never queued here: the
gateway's line is the one line. An item bigger than the whole machine is ``NEVER_FITS``. A draining machine admits
nothing (``DRAINING``).

**Isolation per item.** Each item runs in ``<cgroup root>/item-<id>`` (cgroup v2): ``cpu.max`` its cores, ``memory.max``
its RAM with no swap, ``pids.max``; it runs as its own uid in its own folder (as one-shot workers do today), and a kill
is ``cgroup.kill``. A tenant's items never share a process with another tenant's: resident engines are keyed by tenant.

**GPU packing.** On a GPU machine the MPS daemon runs (``render-mps.service``, images/render_gpu.sh): eight small
OpenMM runs gave 3.8 times the throughput under MPS and none without it (G4 measurement, 8 Dec 2026). An item's GPU
share becomes ``CUDA_MPS_ACTIVE_THREAD_PERCENTAGE`` and its GPU memory ``CUDA_MPS_PINNED_DEVICE_MEM_LIMIT``, so a small
job takes a slice and a ``physics.batch`` takes the whole card (share 1.0).

**Kernel caches.** The image bakes Warp, JAX, Triton and CUDA caches read-only under ``/opt/render/cache`` (gpu_warm.py).
Each tenant gets its own writable copy, hard links of the baked files (``TenantCaches``): a cold compile disappears for
what the image warmed, and nothing one tenant compiles is loaded by another.

**Resident engines.** ``Residency`` keeps warm processes by ``(family, tenant, key)``: a Blender holding a scene
(worker/session_blender.py, which already restores the scene after every call, so a lease is reset by construction),
a model server holding weights, a browser. An engine is recycled after ``max_uses`` leases or when its memory passes
``max_rss_mib`` (Blender grows from 1.5 to 4+ GB over 100 renders), and the least recently used is evicted when the
pool needs the room. The warm Blender that accepts scripts (the pool-fixes change) is one of these: the supervisor
only leases, counts and recycles it, and never changes its protocol.

**Shared model servers.** ``Batcher`` is dynamic batching for a model held once per machine: requests from every
session wait at most ``max_delay_s`` (20-50 ms) or until ``max_batch`` have come, then run as one batch. Audio2Face-3D
ran eight voices in 1.01 s against 0.185 s for one, so a batch of eight serves eight sessions in about the time of five.

**The gateway's interface** (``serve``: newline-delimited JSON on a Unix socket, root only; one request, one answer):

- ``{"op": "health"}`` -> ``{ok, kind, capacity, free, items, draining, mps, cgroup, caches}``: ``ok`` is false when
  the cgroup tree, the GPU env or MPS (on a GPU machine) is missing;
- ``{"op": "residency"}`` -> ``{engines: [{family, tenant, key, uses, rss_mib, idle_s, busy}]}``: what affinity
  places on;
- ``{"op": "admit", "item": {id, tenant, session, family, argv, cwd, uid, wall_s, need: {cpus, ram_mib, gpu_mem_mib,
  gpu_share}, env}}`` -> ``{admitted: true, item}`` or ``{admitted: false, code, free}``;
- ``{"op": "wait", "id", "timeout_s"}`` -> ``{id, state: running | exited | killed, exit_code, wall_s}``;
- ``{"op": "cancel", "id"}`` -> ``{id, state}``: the item's cgroup is killed;
- ``{"op": "drain"}`` -> ``{draining: true, items}``: no new item is admitted, the running ones finish, the resident
  engines are ended once idle; the machine is then free to delete.

``python3 pool_supervisor.py health`` prints the health answer as one JSON line and exits 0 when ``ok`` (the image's
verify step reads it: build_gce_image.sh).
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import Future
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Mapping, Sequence

#: The cgroup v2 subtree the supervisor owns.
CGROUP_ROOT = "/sys/fs/cgroup/render"
#: The image's GPU environment (images/render_gpu.sh) and its baked caches.
GPU_ENV = "/etc/render/gpu.env"
BAKED_CACHE = "/opt/render/cache"
TENANT_CACHE = "/var/cache/render/tenants"
SOCKET = "/run/render-pool.sock"
#: What is kept back from the pool for the system, the agent and the supervisor itself.
RESERVE_CPUS = 1.0
RESERVE_RAM_MIB = 4096
RESERVE_GPU_MEM_MIB = 2048
#: The environment names a tenant's cache copy is pointed at, by the folder under the cache.
CACHE_DIRS = {"WARP_CACHE_PATH": "warp", "JAX_COMPILATION_CACHE_DIR": "jax", "TRITON_CACHE_DIR": "triton",
              "CUDA_CACHE_PATH": "cuda"}
#: When a resident engine is recycled.
MAX_USES = 100
MAX_RSS_MIB = 4096
PIDS_MAX = 4096


# -- what an item needs and what the machine has -------------------------------------------------------------------

@dataclass(frozen=True)
class Need:
    """One item's declared resources. ``gpu_share`` is the fraction of the GPU's SMs (0 for a CPU item, 1.0 for the
    whole card); ``gpu_mem_mib`` its GPU memory."""
    cpus: float
    ram_mib: int
    gpu_mem_mib: int = 0
    gpu_share: float = 0.0

    def __post_init__(self) -> None:
        if not (self.cpus > 0 and self.ram_mib > 0 and self.gpu_mem_mib >= 0 and 0.0 <= self.gpu_share <= 1.0):
            raise ValueError(f"a need is cpus > 0, ram_mib > 0, gpu_mem_mib >= 0 and gpu_share 0 to 1: {self}")
        if (self.gpu_share > 0) != (self.gpu_mem_mib > 0):
            raise ValueError("a GPU item names both its share and its memory")

    @classmethod
    def of(cls, doc: Mapping[str, Any]) -> "Need":
        return cls(float(doc["cpus"]), int(doc["ram_mib"]), int(doc.get("gpu_mem_mib", 0)),
                   float(doc.get("gpu_share", 0.0)))


@dataclass(frozen=True)
class Capacity:
    """What a machine offers the pool: its cores, RAM and GPU, less the reserve."""
    cpus: float
    ram_mib: int
    gpu_mem_mib: int = 0
    gpus: int = 0

    @classmethod
    def read(cls, run: Callable[..., Any] = subprocess.run) -> "Capacity":
        """This machine's, from ``/proc`` and ``nvidia-smi`` (no GPU when it is absent or finds none)."""
        cpus = float(os.cpu_count() or 1)
        ram = 0
        for line in pathlib.Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                ram = int(line.split()[1]) // 1024
        gpu_mem, gpus = 0, 0
        if shutil.which("nvidia-smi"):
            out = run(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
                      capture_output=True, text=True)
            sizes = [int(x) for x in (out.stdout or "").split() if x.strip().isdigit()]
            gpus, gpu_mem = len(sizes), sum(sizes)
        return cls(max(0.0, cpus - RESERVE_CPUS), max(0, ram - RESERVE_RAM_MIB),
                   max(0, gpu_mem - RESERVE_GPU_MEM_MIB) if gpus else 0, gpus)


# -- one item's cgroup --------------------------------------------------------------------------------------------

class Cgroups:
    """The supervisor's cgroup v2 subtree: one folder per item with its limits (a test passes a plain folder)."""

    def __init__(self, root: str = CGROUP_ROOT) -> None:
        self.root = pathlib.Path(root)

    def ready(self) -> bool:
        return self.root.is_dir()

    def setup(self) -> None:
        """Make the subtree and hand its children the cpu, memory and pids controllers."""
        self.root.mkdir(parents=True, exist_ok=True)
        control = self.root / "cgroup.subtree_control"
        if control.exists():
            try:
                control.write_text("+cpu +memory +pids")
            except OSError:
                pass   # a controller the kernel does not offer; the limits below say which took

    def make(self, item_id: str, need: Need) -> pathlib.Path:
        path = self.root / f"item-{item_id}"
        path.mkdir(exist_ok=False)
        self._write(path, "cpu.max", f"{int(need.cpus * 100_000)} 100000")
        self._write(path, "memory.max", str(need.ram_mib * 2**20))
        self._write(path, "memory.swap.max", "0")
        self._write(path, "pids.max", str(PIDS_MAX))
        return path

    @staticmethod
    def _write(path: pathlib.Path, name: str, value: str) -> None:
        (path / name).write_text(value)

    @staticmethod
    def enter(path: pathlib.Path) -> None:
        """Called in the child before exec: the item's process and everything it starts are in its cgroup."""
        (path / "cgroup.procs").write_text(str(os.getpid()))

    def kill(self, path: pathlib.Path) -> None:
        kill = path / "cgroup.kill"
        if kill.exists() or not self.root.is_relative_to("/sys/fs/cgroup"):
            kill.write_text("1")

    def remove(self, path: pathlib.Path) -> None:
        if str(path).startswith("/sys/fs/cgroup"):
            try:
                path.rmdir()
            except OSError:
                pass
        else:
            shutil.rmtree(path, ignore_errors=True)


# -- kernel caches, one copy a tenant -------------------------------------------------------------------------------

class TenantCaches:
    """Each tenant's writable copy of the baked kernel caches: hard links, so the copy costs no bytes and is fast."""

    def __init__(self, baked: str = BAKED_CACHE, root: str = TENANT_CACHE) -> None:
        self.baked, self.root = pathlib.Path(baked), pathlib.Path(root)
        self._lock = threading.Lock()

    def env(self, tenant: str) -> dict[str, str]:
        """The cache names pointed at ``tenant``'s copy, made on first use."""
        if not tenant or "/" in tenant or tenant.startswith("."):
            raise ValueError(f"not a tenant name: {tenant!r}")
        home = self.root / tenant
        with self._lock:
            if not home.exists():
                home.mkdir(parents=True)
                for folder in CACHE_DIRS.values():
                    source = self.baked / folder
                    if source.is_dir():
                        shutil.copytree(source, home / folder, copy_function=os.link)
                    else:
                        (home / folder).mkdir()
        return {name: str(home / folder) for name, folder in CACHE_DIRS.items()}


# -- resident engines -----------------------------------------------------------------------------------------------

@dataclass
class Engine:
    """One resident process: what it holds (``key``: a scene's hash, a model's name), whose it is, and how it was used."""
    family: str
    tenant: str
    key: str
    handle: Any = None
    uses: int = 0
    rss_mib: int = 0
    last_used: float = 0.0
    busy: bool = False


class Residency:
    """The machine's resident engines by ``(family, tenant, key)``. ``lease`` answers a warm engine (affinity) or None
    (cold: the caller starts one and ``adopt``s it); ``put_back`` counts the use and recycles an engine past its limits;
    ``evict`` ends the least recently used idle engines until ``need_mib`` of memory is free of them."""

    def __init__(self, end: Callable[[Engine], None], *, max_uses: int = MAX_USES, max_rss_mib: int = MAX_RSS_MIB,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.end, self.max_uses, self.max_rss_mib, self.clock = end, max_uses, max_rss_mib, clock
        self._engines: dict[tuple[str, str, str], Engine] = {}
        self._lock = threading.Lock()

    def lease(self, family: str, tenant: str, key: str) -> Engine | None:
        with self._lock:
            engine = self._engines.get((family, tenant, key))
            if engine is None or engine.busy:
                return None
            engine.busy = True
            return engine

    def adopt(self, engine: Engine) -> Engine:
        with self._lock:
            old = self._engines.get((engine.family, engine.tenant, engine.key))
            if old is not None and old is not engine:
                raise ValueError(f"an engine already holds {engine.family}/{engine.tenant}/{engine.key}")
            engine.busy, engine.last_used = True, self.clock()
            self._engines[(engine.family, engine.tenant, engine.key)] = engine
            return engine

    def put_back(self, engine: Engine, rss_mib: int | None = None) -> bool:
        """Count one use; True when the engine stays resident, False when it was recycled (ended)."""
        with self._lock:
            engine.uses += 1
            engine.busy, engine.last_used = False, self.clock()
            if rss_mib is not None:
                engine.rss_mib = rss_mib
            recycle = engine.uses >= self.max_uses or engine.rss_mib > self.max_rss_mib
            if recycle:
                self._engines.pop((engine.family, engine.tenant, engine.key), None)
        if recycle:
            self.end(engine)
        return not recycle

    def evict(self, need_mib: int) -> int:
        """End idle engines, least recently used first, until their memory adds up to ``need_mib``; the MiB freed."""
        freed, ended = 0, []
        with self._lock:
            for key, engine in sorted(self._engines.items(), key=lambda kv: kv[1].last_used):
                if freed >= need_mib:
                    break
                if not engine.busy:
                    ended.append(self._engines.pop(key))
                    freed += engine.rss_mib
        for engine in ended:
            self.end(engine)
        return freed

    def end_idle(self) -> int:
        with self._lock:
            idle = [k for k, e in self._engines.items() if not e.busy]
            ended = [self._engines.pop(k) for k in idle]
        for engine in ended:
            self.end(engine)
        return len(ended)

    def held_mib(self) -> int:
        with self._lock:
            return sum(e.rss_mib for e in self._engines.values())

    def report(self) -> list[dict[str, Any]]:
        now = self.clock()
        with self._lock:
            return [{"family": e.family, "tenant": e.tenant, "key": e.key, "uses": e.uses, "rss_mib": e.rss_mib,
                     "idle_s": round(now - e.last_used, 1), "busy": e.busy} for e in self._engines.values()]


# -- dynamic batching for a shared model server ---------------------------------------------------------------------

class Batcher:
    """One model held once, many sessions' requests: each ``submit`` waits at most ``max_delay_s`` for others, then
    ``run_batch`` takes them together (at most ``max_batch``) and answers each in order. A batch that raises fails
    each of its requests with that error; the server goes on."""

    def __init__(self, run_batch: Callable[[list[Any]], Sequence[Any]], *, max_batch: int = 8,
                 max_delay_s: float = 0.03) -> None:
        if max_batch < 1 or max_delay_s < 0:
            raise ValueError("max_batch >= 1 and max_delay_s >= 0")
        self.run_batch, self.max_batch, self.max_delay_s = run_batch, max_batch, max_delay_s
        self._waiting: list[tuple[Any, Future]] = []
        self._cond = threading.Condition()
        self._closed = False
        self.batches: list[int] = []   # each batch's size, for the meters
        self._thread = threading.Thread(target=self._loop, name="batcher", daemon=True)
        self._thread.start()

    def submit(self, request: Any) -> Future:
        future: Future = Future()
        with self._cond:
            if self._closed:
                raise RuntimeError("the model server is closed")
            self._waiting.append((request, future))
            self._cond.notify()
        return future

    def close(self) -> None:
        with self._cond:
            self._closed = True
            self._cond.notify()
        self._thread.join(timeout=5)

    def _loop(self) -> None:
        while True:
            with self._cond:
                while not self._waiting and not self._closed:
                    self._cond.wait()
                if not self._waiting and self._closed:
                    return
                deadline = time.monotonic() + self.max_delay_s
                while len(self._waiting) < self.max_batch and not self._closed:
                    left = deadline - time.monotonic()
                    if left <= 0:
                        break
                    self._cond.wait(left)
                batch, self._waiting = self._waiting[:self.max_batch], self._waiting[self.max_batch:]
            self.batches.append(len(batch))
            try:
                answers = list(self.run_batch([request for request, _ in batch]))
                if len(answers) != len(batch):
                    raise RuntimeError(f"the batch answered {len(answers)} of {len(batch)} requests")
            except Exception as error:  # noqa: BLE001 - each request is told
                for _, future in batch:
                    future.set_exception(error)
                continue
            for (_, future), answer in zip(batch, answers):
                future.set_result(answer)


# -- the pool ----------------------------------------------------------------------------------------------------------

@dataclass
class Item:
    id: str
    tenant: str
    session: str
    family: str
    argv: list[str]
    need: Need
    cwd: str = "/tmp"
    uid: int | None = None
    wall_s: float = 3600.0
    env: dict[str, str] = field(default_factory=dict)
    state: str = "running"
    exit_code: int | None = None
    started: float = 0.0
    ended: float | None = None


class Pool:
    """Admission, launch and the machine's record of what runs (module docstring)."""

    def __init__(self, capacity: Capacity, *, cgroups: Cgroups | None = None, caches: TenantCaches | None = None,
                 gpu_env: Mapping[str, str] | None = None, mps: bool = False,
                 popen: Callable[..., Any] = subprocess.Popen, clock: Callable[[], float] = time.monotonic) -> None:
        self.capacity, self.cgroups, self.caches = capacity, cgroups or Cgroups(), caches or TenantCaches()
        self.gpu_env, self.mps, self.popen, self.clock = dict(gpu_env or {}), mps, popen, clock
        self.residency = Residency(self._end_engine, clock=clock)
        self.items: dict[str, Item] = {}
        self._procs: dict[str, Any] = {}
        self._paths: dict[str, pathlib.Path] = {}
        self._lock = threading.Lock()
        self.draining = False

    # what is used and free
    def used(self) -> Need | None:
        running = [i.need for i in self.items.values() if i.state == "running"]
        if not running:
            return None
        return Need(sum(n.cpus for n in running), sum(n.ram_mib for n in running),
                    sum(n.gpu_mem_mib for n in running), min(1.0, sum(n.gpu_share for n in running)))

    def free(self) -> dict[str, float]:
        used = self.used()
        held = self.residency.held_mib()
        return {"cpus": round(self.capacity.cpus - (used.cpus if used else 0), 2),
                "ram_mib": self.capacity.ram_mib - (used.ram_mib if used else 0) - held,
                "gpu_mem_mib": self.capacity.gpu_mem_mib - (used.gpu_mem_mib if used else 0),
                "gpu_share": round(1.0 - (sum(i.need.gpu_share for i in self.items.values() if i.state == "running")), 3)
                if self.capacity.gpus else 0.0}

    def fits(self, need: Need) -> str | None:
        """None when ``need`` fits now; else ``NEVER_FITS`` (bigger than the machine) or ``NO_ROOM``."""
        c = self.capacity
        if (need.cpus > c.cpus or need.ram_mib > c.ram_mib or need.gpu_mem_mib > c.gpu_mem_mib
                or (need.gpu_share > 0 and not c.gpus)):
            return "NEVER_FITS"
        free = self.free()
        if need.ram_mib > free["ram_mib"]:
            self.residency.evict(need.ram_mib - int(free["ram_mib"]))
            free = self.free()
        if (need.cpus > free["cpus"] + 1e-9 or need.ram_mib > free["ram_mib"] or need.gpu_mem_mib > free["gpu_mem_mib"]
                or need.gpu_share > free["gpu_share"] + 1e-9):
            return "NO_ROOM"
        return None

    def admit(self, item: Item) -> dict[str, Any]:
        with self._lock:
            if self.draining:
                return {"admitted": False, "code": "DRAINING", "free": self.free()}
            if item.id in self.items:
                return {"admitted": False, "code": "DUPLICATE_ITEM", "free": self.free()}
            refused = self.fits(item.need)
            if refused:
                return {"admitted": False, "code": refused, "free": self.free()}
            path = self.cgroups.make(item.id, item.need)
            env = self.item_env(item)
            item.started, item.state = self.clock(), "running"
            self.items[item.id] = item
            self._paths[item.id] = path
            try:
                self._procs[item.id] = self.popen(item.argv, cwd=item.cwd, env=env, preexec_fn=self._preexec(path, item.uid),
                                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception as error:  # noqa: BLE001 - the item failed to start; nothing is held for it
                item.state, item.exit_code, item.ended = "exited", 127, self.clock()
                self.cgroups.remove(path)
                return {"admitted": False, "code": "START_FAILED", "why": f"{type(error).__name__}: {error}"[:300],
                        "free": self.free()}
            return {"admitted": True, "item": item.id, "free": self.free()}

    def item_env(self, item: Item) -> dict[str, str]:
        """The item's environment: its own, the GPU env and its tenant's cache copy, and its MPS share and memory."""
        env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": item.cwd, "LANG": "C.UTF-8", **item.env}
        if self.capacity.gpus:
            env.update({k: v for k, v in self.gpu_env.items() if k not in CACHE_DIRS})
            env.update(self.caches.env(item.tenant))
            if item.need.gpu_share > 0:
                if self.mps:
                    env["CUDA_MPS_ACTIVE_THREAD_PERCENTAGE"] = str(max(1, round(item.need.gpu_share * 100)))
                    env["CUDA_MPS_PINNED_DEVICE_MEM_LIMIT"] = f"0={item.need.gpu_mem_mib}M"
            else:
                env["CUDA_VISIBLE_DEVICES"] = ""   # a CPU item on a GPU machine does not touch the card
        return env

    def _preexec(self, path: pathlib.Path, uid: int | None) -> Callable[[], None]:
        def enter() -> None:
            os.setsid()
            Cgroups.enter(path)
            if uid is not None and os.getuid() == 0:
                os.setgid(uid)
                os.setuid(uid)
        return enter

    def poll(self) -> None:
        """Settle every item whose process ended or whose wall ran out, and free its cgroup."""
        now = self.clock()
        with self._lock:
            for item_id, proc in list(self._procs.items()):
                item = self.items[item_id]
                code = proc.poll()
                if code is None and now - item.started > item.wall_s:
                    self.cgroups.kill(self._paths[item_id])
                    proc.kill()
                    code, item.state = proc.wait(), "killed"
                if code is None:
                    continue
                if item.state == "running":
                    item.state = "exited"
                item.exit_code, item.ended = code, now
                self._procs.pop(item_id)
                self.cgroups.remove(self._paths.pop(item_id))

    def wait(self, item_id: str, timeout_s: float = 0.0, sleep: Callable[[float], None] = time.sleep) -> dict[str, Any]:
        deadline = self.clock() + timeout_s
        while True:
            self.poll()
            item = self.items.get(item_id)
            if item is None:
                return {"id": item_id, "state": "unknown"}
            if item.state != "running" or self.clock() >= deadline:
                return {"id": item_id, "state": item.state, "exit_code": item.exit_code,
                        "wall_s": round((item.ended or self.clock()) - item.started, 2)}
            sleep(0.05)

    def cancel(self, item_id: str) -> dict[str, Any]:
        with self._lock:
            proc, item = self._procs.get(item_id), self.items.get(item_id)
            if proc is not None and item is not None:
                self.cgroups.kill(self._paths[item_id])
                proc.kill()
                item.state = "killed"
        return self.wait(item_id)

    def drain(self) -> dict[str, Any]:
        self.draining = True
        self.poll()
        self.residency.end_idle()
        running = [i.id for i in self.items.values() if i.state == "running"]
        return {"draining": True, "items": running}

    def _end_engine(self, engine: Engine) -> None:
        handle = engine.handle
        if handle is not None and hasattr(handle, "terminate"):
            try:
                handle.terminate()
            except Exception:  # noqa: BLE001 - already gone
                pass

    def health(self) -> dict[str, Any]:
        self.poll()
        gpu = bool(self.capacity.gpus)
        ok = self.cgroups.ready() and (not gpu or (bool(self.gpu_env) and self.mps))
        return {"ok": ok, "kind": "gpu" if gpu else "cpu", "capacity": asdict(self.capacity), "free": self.free(),
                "items": sum(1 for i in self.items.values() if i.state == "running"), "draining": self.draining,
                "mps": self.mps, "cgroup": str(self.cgroups.root) if self.cgroups.ready() else None,
                "caches": sorted(CACHE_DIRS) if gpu and self.caches.baked.is_dir() else []}


# -- the machine's own pool, and the socket ----------------------------------------------------------------------------

def read_env(path: str = GPU_ENV) -> dict[str, str]:
    env: dict[str, str] = {}
    try:
        lines = pathlib.Path(path).read_text().splitlines()
    except OSError:
        return env
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            env[key.strip()] = value.strip()
    return env


def mps_running(run: Callable[..., Any] = subprocess.run) -> bool:
    done = run(["systemctl", "is-active", "--quiet", "render-mps.service"], capture_output=True)
    return done.returncode == 0


def machine_pool() -> Pool:
    capacity = Capacity.read()
    cgroups = Cgroups()
    if os.getuid() == 0 and pathlib.Path("/sys/fs/cgroup/cgroup.controllers").exists():
        cgroups.setup()
    gpu_env = read_env() if capacity.gpus else {}
    return Pool(capacity, cgroups=cgroups, gpu_env=gpu_env, mps=bool(capacity.gpus) and mps_running())


def answer(pool: Pool, request: Mapping[str, Any]) -> dict[str, Any]:
    """One request of the gateway's interface (module docstring)."""
    op = request.get("op")
    try:
        if op == "health":
            return pool.health()
        if op == "residency":
            return {"engines": pool.residency.report()}
        if op == "admit":
            doc = request["item"]
            item = Item(id=str(doc["id"]), tenant=str(doc["tenant"]), session=str(doc.get("session", "")),
                        family=str(doc.get("family", "")), argv=[str(a) for a in doc["argv"]], need=Need.of(doc["need"]),
                        cwd=str(doc.get("cwd", "/tmp")), uid=doc.get("uid"), wall_s=float(doc.get("wall_s", 3600)),
                        env={str(k): str(v) for k, v in (doc.get("env") or {}).items()})
            return pool.admit(item)
        if op == "wait":
            return pool.wait(str(request["id"]), float(request.get("timeout_s", 0)))
        if op == "cancel":
            return pool.cancel(str(request["id"]))
        if op == "drain":
            return pool.drain()
    except (KeyError, TypeError, ValueError) as error:
        return {"error": "BAD_REQUEST", "why": f"{type(error).__name__}: {error}"[:300]}
    return {"error": "UNKNOWN_OP", "op": op}


def serve(pool: Pool, path: str = SOCKET) -> None:
    if os.path.exists(path):
        os.unlink(path)
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(path)
    os.chmod(path, 0o600)
    server.listen(64)

    def one(conn: socket.socket) -> None:
        with conn, conn.makefile("rwb") as stream:
            for line in stream:
                try:
                    reply = answer(pool, json.loads(line))
                except ValueError:
                    reply = {"error": "BAD_REQUEST", "why": "not JSON"}
                stream.write((json.dumps(reply) + "\n").encode())
                stream.flush()

    signal.signal(signal.SIGTERM, lambda *_: (pool.drain(), sys.exit(0)))
    while True:
        conn, _ = server.accept()
        threading.Thread(target=one, args=(conn,), daemon=True).start()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("command", choices=("health", "serve"))
    parser.add_argument("--socket", default=SOCKET)
    args = parser.parse_args(argv)
    pool = machine_pool()
    if args.command == "health":
        report = pool.health()
        print(json.dumps(report))
        return 0 if report["ok"] else 1
    serve(pool, args.socket)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
