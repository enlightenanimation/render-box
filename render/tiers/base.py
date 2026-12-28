"""The tier protocol: what the render dispatcher asks of a place that runs workers.

A tier runs one ``render.worker_call.v2`` on one worker, or holds one session worker, and reports how it ended. It
decides nothing about the call: the op table picks the tier, the dispatcher mints the links and slots, picks the
worker, reads the result and settles the record. Each tier implements this interface for its worker backend.

Public API:

- ``Tier``, what every tier answers and the dispatcher calls on any of them: ``name``, ``lead_s`` (the seconds an
  attempt may spend before its worker starts), ``egress_wall`` (whether the tier closes a worker's egress to the hosts
  its spec names; only then is the worker told the triple it must read back), ``size(cls)`` (``{"vcpu", "gib"}`` of one
  worker of that class, empty when the tier has none: the dispatcher's one source of a machine's cores),
  ``worker_spec(call, op_spec, call_id, *, tenant, name, image_id, hosts,
  hold_s, sandbox_id)`` and ``session_spec(op_spec, session_id, *, tenant, tag, image_id, hosts)`` (no I/O), then the
  awaitables ``submit(call, worker, call_json) -> TierHandle``, ``poll(handle) -> TierState``, ``cancel(handle)``
  (stop the work now and remove the worker or job; on a shared worker, ``handle.data["shared"]``, stop only this
  call's processes and leave the machine to the calls it still runs), ``meters(handle) -> Meters``, ``settle(handle)`` (apply the
  retention rule: delete, hold or keep warm), ``delete(handle)`` (remove a held or warm worker now), and the session
  calls ``open_session(worker, session_json, session_id)``, ``session_state(handle)``, ``submit_session_call(session,
  call_json)``, ``close_session(handle)``. ``submit`` raises ``protocol.RenderRefusal`` with ``WORKER_CREATE_FAILED``
  or ``EGRESS_POLICY_UNVERIFIED``, or ``CreateRefused`` when Azure has no room or rate for the create now. A handle's ``deleted_at`` is set exactly when its worker is gone, so a session
  call whose handle has one ended its session.
- ``CpuTier(Tier)``, the ACA sandbox tier's own (the dispatcher calls them only on the ``aca`` tier): ``prepare(op_spec,
  name, *, tenant, tag, image_id, hosts, stop=None)`` (a warm worker or a shared machine made ahead of its call; a
  create Azure refuses is asked again until ``stop()`` is true, then given up), ``list_workers(labels)`` and
  ``delete_sandbox(sandbox_id)`` (the engine's hygiene sweep), and ``on_refused``, a callable the dispatcher sets that
  the tier calls, from any thread, each time Azure refuses one of its creates. A create Azure refuses for room or rate
  is given up at once (``CreateRefused``), from ``submit`` and ``prepare`` alike.
- ``GpuTier(Tier)``, the Batch tier's own (called only on the ``batch`` tier): ``max_span_s``, ``capacity(cls) -> int``
  (no I/O: the units of this class the tier could start now; the one owner of GPU capacity, the dispatcher keeps no
  second count), ``submit_items(call, worker, call_jsons, *, nodes) -> TierHandle`` (a call's items as one unit of
  work on at most ``nodes`` nodes), ``item_states(handle)`` (each item's state in item order as the last poll left
  it), ``pool_gone(handle)`` (the attempt's nodes are released).
- ``WorkerSpec(name, image_id, cls, egress_hosts, auto_suspend_s, auto_delete_s, one_use, hold_s, labels,
  sandbox_id, shared, slot)``; the egress triple a worker must read back is ``protocol.egress_triple(egress_hosts)``.
- ``Slot(id, index, memory_gib, host)``: one session's place on a machine (design note 24). ``open_session`` starts
  the session in it; with ``host`` the machine is a host the dispatcher made (``prepare``) and ``sandbox_id`` names,
  and the session's ``close_session`` and its calls' ``cancel`` end the slot only, never the machine (the handle's
  ``data["host"]``); without, the slot is alone on a machine ``open_session`` makes (a warm state), which they delete.
  A session handle's ``data["fenced"]`` is true when the machine held the slot to its memory limit (a slot on a
  machine that cannot is never given neighbours); ``data["memory_peak_gib"]`` is its measured peak, once read. A tier
  that runs no slots (the local tier, a GPU node) answers neither and declares ``holds_slots = False``: the dispatcher
  then gives each host one session from the start, and ``/health``'s ``shared_hosts`` says so for that tier.
- ``TierHandle``: the tier's record of one attempt (or one session), JSON round-trippable so the ledger can fold it
  and ``resume`` can poll it again after a restart; ``worker_record()`` is the ledger's ``worker`` kind.
- ``TierState``: ``queued | running | exited(code) | preempted(n) | reclaimed(signal) | lost | failed(code)``.
  ``reclaimed``: the provider took the attempt's machine back (a Google Spot machine preempted), by the signal
  named in ``error``; the engine takes the call over on a new machine (``dispatcher``, Attempts).
- ``Meters``: the record's ``meters`` block, from the tier's own timestamps; an unknown value is ``None``, never 0.
- ``settle_action(handle) -> "delete" | "hold" | "keep"``: the one retention rule every tier applies.
- ``worker_spec(op_spec, call_id, *, tenant, tag, name, image_id, hosts, hold_s, sandbox_id=None, session=False)``:
  the worker of one CPU call or session with its lifetime rules (``WORKER_SUSPEND_S``, ``ONE_USE_DELETE_S``,
  ``WARM_DELETE_S``, ``SHARED_DELETE_S``, ``SESSION_DELETE_S``), which every CPU tier applies.
- ``batch_job_record(handle)``: the ledger's ``batch_job`` record of a GPU attempt, from its handle alone;
  ``node_total(placements)``, the node seconds of its placements (None while any is unknown).
- ``RecordSub``: ``record_sub(call_id, key, doc)``, the callback a tier writes a sub-record of a call through (a GPU
  attempt's placements) so it survives a restart inside the call's own record. A tier holds it as ``record_sub``;
  ``None`` writes nothing.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields, replace
from typing import Any, Callable, Mapping, Protocol, Sequence

from ..ops import OpSpec, shares
from ..protocol import RenderCall, RenderRefusal

TIER_STATES = ("queued", "running", "exited", "preempted", "reclaimed", "lost", "failed")
#: A CPU worker's lifetime rules (``worker_spec``): it suspends after this long idle, and is deleted this long after it
#: stops, by its kind.
WORKER_SUSPEND_S = 300
ONE_USE_DELETE_S = 300
WARM_DELETE_S = 1800
#: A shared machine is deleted by the dispatcher within 120 s of going idle; this auto-delete, counted from the
#: worker's own 300 s idle suspend, is only the backstop for an engine that restarted or scaled to zero.
SHARED_DELETE_S = 300
SESSION_DELETE_S = 300


class NotReadYet(str):
    """Why an op is unavailable while nobody knows yet whether its image holds it (the image's record did not answer):
    the one such reason a caller may ask again about, so the engine refuses it 503 and every other one for good."""


class CreateRefused(RenderRefusal):
    """A create Azure refused for room or rate (``sandbox.azure_full``: 429 ``QuotaExceeded``, ``TooManyRequests``):
    nothing was made and the job is not at fault, so the dispatcher puts it back in its line, never fails it (18 Nov
    2026 01:45Z: a customer's ``sandbox.run`` failed ``WORKER_CREATE_FAILED`` after 450 s of creates refused while an
    image bake's builder held the subscription's sandbox cores). Its code is the line's own capacity code, which is
    what the call settles with only after ``LINE_MAX_S`` in line."""

    def __init__(self, message: str) -> None:
        super().__init__("RENDER_CAPACITY_FULL", message, 503)

#: ``record_sub(call_id, key, doc)``: write ``doc`` under ``key`` inside the record of call ``call_id``.
RecordSub = Callable[[str, str, Mapping[str, Any]], None]


@dataclass(frozen=True)
class WorkerSpec:
    """The worker one call (or one session) runs on. ``sandbox_id`` names a warm worker to reuse; ``hold_s`` keeps a
    one-use worker stopped that long after settle (its auto-delete then ends it). ``egress_hosts`` are the only hosts
    its egress allows (None: a Batch VM, which has no policy)."""
    name: str
    image_id: str | None
    cls: str
    egress_hosts: tuple[str, ...] | None
    auto_suspend_s: int | None
    auto_delete_s: int | None
    one_use: bool
    hold_s: int
    labels: Mapping[str, str]
    sandbox_id: str | None = None
    #: A shared machine (``ops.shares``): several calls of one tenant and scope run on it, each in its own folder, so
    #: it is never one-use and a cancel stops only the cancelled call.
    shared: bool = False
    #: A plain one-seat call's reusable machine (``ops.reuses``, set by the dispatcher): the call is alone on it, and
    #: the machine's shared folders (input store, HOME, TMPDIR, ``/dev/shm``) are emptied before the call reports its
    #: end (``aca.launch_script``).
    alone: bool = False
    #: The session slot this worker is (``Slot``), for ``open_session``; None for a call's worker.
    slot: "Slot | None" = None


@dataclass(frozen=True)
class Slot:
    """One session's place on a machine: its id (the session's), its index (1 to the dispatcher's ``SLOTS_MAX``,
    which picks its user), its memory limit in GiB, and whether it sits on a host the dispatcher holds."""
    id: str
    index: int
    memory_gib: int
    host: bool = False


@dataclass(frozen=True)
class TierState:
    kind: str
    exit_code: int | None = None
    preemptions: int = 0
    error: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in TIER_STATES:
            raise ValueError(f"a tier state is one of {TIER_STATES}")

    @classmethod
    def queued(cls) -> "TierState":
        return cls("queued")

    @classmethod
    def running(cls) -> "TierState":
        return cls("running")

    @classmethod
    def exited(cls, code: int) -> "TierState":
        return cls("exited", exit_code=code)

    @classmethod
    def preempted(cls, n: int) -> "TierState":
        return cls("preempted", preemptions=n)

    @classmethod
    def reclaimed(cls, signal: str) -> "TierState":
        return cls("reclaimed", error=signal)

    @classmethod
    def lost(cls) -> "TierState":
        return cls("lost", error="WORKER_LOST")

    @classmethod
    def failed(cls, code: str) -> "TierState":
        return cls("failed", error=code)


@dataclass
class TierHandle:
    """One attempt on one worker, or one session's worker. Times are unix seconds by the gateway's clock. ``ref`` is
    the tier's id for the worker (an ACA sandbox id, a Batch job id); ``data`` holds the tier's own counters.
    ``tenant`` and ``tag`` are the caller's, carried as labels and never interpreted."""
    tier: str
    call_id: str
    attempt: int
    tenant: str
    tag: str | None
    op: str
    worker: str
    cls: str
    image_id: str | None
    one_use: bool
    hold_s: int = 0
    ref: str | None = None
    created: bool = False
    created_at: float | None = None
    dispatched_at: float | None = None
    started_at: float | None = None
    finished_at: float | None = None
    deleted_at: float | None = None
    held_until: float | None = None
    egress: dict = field(default_factory=dict)
    data: dict = field(default_factory=dict)

    def to_json(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_json(cls, doc: Mapping[str, Any]) -> "TierHandle":
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in doc.items() if k in names})

    def worker_record(self) -> dict[str, Any]:
        """The ledger's ``worker`` record (last record per name wins)."""
        return {"name": self.worker, "sandbox_id": self.ref, "tenant": self.tenant, "tag": self.tag, "op": self.op,
                "call": self.call_id, "class": self.cls, "image_id": self.image_id, "created_at": self.created_at,
                "deleted_at": self.deleted_at, "held_until": self.held_until}


#: The GPUs of a Google machine type that carries any, by the type's name: the G2 family (one NVIDIA L4 or more) and the
#: G4 family (one RTX PRO 6000 Blackwell or more).
GOOGLE_MACHINE_GPUS = {"g2-standard-4": 1, "g2-standard-8": 1, "g2-standard-12": 1, "g2-standard-16": 1,
                       "g2-standard-32": 1, "g2-standard-24": 2, "g2-standard-48": 4, "g2-standard-96": 8,
                       "g4-standard-48": 1, "g4-standard-96": 2, "g4-standard-192": 4, "g4-standard-384": 8}


def machine_gpus(sku: str) -> int:
    """How many GPUs the machine a call's meters name has: ``g2-standard-16 spot`` has 1, a CPU machine or a
    sandbox class 0."""
    return GOOGLE_MACHINE_GPUS.get(sku.partition(" ")[0], 0)


@dataclass(frozen=True)
class Meters:
    tier: str
    sku: str
    wall_s: float | None
    running_s: float | None
    vcpu_s: float | None = None
    gib_s: float | None = None
    gpu_s: float | None = 0
    node_s: float | None = 0
    transfer_in_bytes: int | None = None
    transfer_out_bytes: int | None = None
    #: The CPU seconds the call's own processes used (user and system, from the worker's children rusage); with
    #: ``running_s`` and the class's cores it says how busy the cores were. ``vcpu_s`` is the cores reserved.
    cpu_s: float | None = None

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


def settle_action(handle: TierHandle) -> str:
    """After the call is settled: a one-use worker with a hold is stopped and kept until its auto-delete; any other
    one-use worker is deleted; a ``tree`` op's worker is kept warm, an input cache the next call may reuse, and a
    shared machine is kept for the dispatcher, which decides when it goes."""
    if not handle.one_use:
        return "keep"
    return "hold" if handle.hold_s > 0 else "delete"


#: A worker's label that binds it to a GPU machine (``worker_spec``'s ``gpu_bound``); absent for every other worker.
MACHINE_LABEL = "machine"


def worker_spec(op_spec: OpSpec, call_id: str, *, tenant: str, tag: str | None, name: str, image_id: str | None,
                hosts: tuple[str, ...], hold_s: int, sandbox_id: str | None = None,
                session: bool = False, gpu_bound: bool = False) -> WorkerSpec:
    """The worker one call (or one session) of a CPU op runs on, with its lifetime: deleted ``SESSION_DELETE_S`` after
    it stops for a session, ``WARM_DELETE_S`` for a warm worker, ``SHARED_DELETE_S`` for a shared machine, and the
    call's ``hold_s`` (or ``ONE_USE_DELETE_S``) for a one-use worker. Every CPU tier applies it. ``gpu_bound`` (the
    call's ``ops.gpu_bound``) labels the worker ``machine: gpu``: a tier that makes machines of several kinds
    makes a GPU one for it or none (``gce.GceGroup``)."""
    if op_spec.tier != "aca":
        raise ValueError(f"{op_spec.name} runs on the {op_spec.tier} tier")
    shared = not session and shares(op_spec, hold_s)
    if session:
        auto_delete_s = SESSION_DELETE_S
    elif not op_spec.one_use:
        auto_delete_s = WARM_DELETE_S
    elif shared:
        auto_delete_s = SHARED_DELETE_S
    else:
        auto_delete_s = hold_s or ONE_USE_DELETE_S
    labels = {"purpose": "render", "tenant": tenant, "op": op_spec.name, "call": call_id}
    if tag:
        labels["tag"] = tag
    if gpu_bound:
        labels[MACHINE_LABEL] = "gpu"
    return WorkerSpec(name=name, image_id=image_id, cls=op_spec.cls,
                      egress_hosts=tuple(sorted(set(hosts))), auto_suspend_s=WORKER_SUSPEND_S,
                      auto_delete_s=auto_delete_s, one_use=op_spec.one_use and not session and not shared,
                      hold_s=hold_s, labels=labels, sandbox_id=sandbox_id, shared=shared)


def made_ahead(worker: WorkerSpec, shared: bool, labels: Mapping[str, str] | None) -> WorkerSpec:
    """The worker ``prepare`` makes: with ``shared`` a machine any item of its call may run on, though its row has one
    seat, and with the policy ``labels`` its create is placed by (``work_s``)."""
    if shared and not worker.shared:
        worker = replace(worker, shared=True, one_use=False, auto_delete_s=SHARED_DELETE_S)
    return replace(worker, labels={**worker.labels, **labels}) if labels else worker


def node_total(placements: Sequence[Mapping[str, Any]]) -> float | None:
    parts = [p.get("node_s") for p in placements]
    return None if any(p is None for p in parts) else round(sum(parts), 3)


def batch_job_record(handle: TierHandle) -> dict[str, Any]:
    """The gateway ledger's ``batch_job`` record: the attempt's jobs, where each ran, and the node time."""
    return {"job_id": handle.worker, "call_id": handle.call_id, "attempt": handle.attempt, "kind": handle.data.get("kind"),
            "items": len(handle.data.get("items") or []),
            "jobs": [{k: p.get(k) for k in ("job_id", "region", "priority", "pool_id", "nodes", "node_s", "reason")}
                     for p in handle.data.get("placements") or []],
            "node_s": node_total(handle.data.get("placements") or []), "ended_at": handle.finished_at}


class Tier(Protocol):
    name: str
    lead_s: int
    #: True when the tier closes a worker's egress to the hosts its spec names, so the worker is told the triple it
    #: must read back before it starts; False when the tier has no such wall and the worker proves nothing.
    egress_wall: bool
    #: True when the tier can hold a session's slot to its memory limit, so sessions of one key share a host (up to
    #: the dispatcher's ``SLOTS_MAX``) and one over its limit ends ``SLOT_OUT_OF_MEMORY`` alone; False when every
    #: session has a host of its own and no memory limit. The one place a tier states that promise.
    holds_slots: bool

    def size(self, cls: str) -> Mapping[str, int]:
        """``{"vcpu", "gib"}`` of one worker of this class; empty when the tier has no such class."""
        ...

    def worker_spec(self, call: RenderCall, op_spec: OpSpec, call_id: str, *, tenant: str, name: str,
                    image_id: str | None, hosts: tuple[str, ...], hold_s: int,
                    sandbox_id: str | None = None) -> WorkerSpec: ...

    def session_spec(self, op_spec: OpSpec, session_id: str, *, tenant: str, tag: str | None, image_id: str | None,
                     hosts: tuple[str, ...]) -> WorkerSpec: ...

    async def submit(self, call: RenderCall, worker: WorkerSpec, call_json: dict) -> TierHandle: ...

    async def poll(self, handle: TierHandle) -> TierState: ...

    async def cancel(self, handle: TierHandle) -> None: ...

    async def meters(self, handle: TierHandle) -> Meters: ...

    async def settle(self, handle: TierHandle) -> None: ...

    async def delete(self, handle: TierHandle) -> None: ...

    async def open_session(self, worker: WorkerSpec, session_json: dict, session_id: str) -> TierHandle: ...

    async def session_state(self, handle: TierHandle) -> dict[str, Any] | None: ...

    async def submit_session_call(self, session: TierHandle, call_json: dict) -> TierHandle: ...

    async def close_session(self, handle: TierHandle) -> None: ...


class CpuTier(Tier, Protocol):
    on_refused: Callable[[], None] | None

    async def prepare(self, op_spec: OpSpec, name: str, *, tenant: str, tag: str | None, image_id: str | None,
                      hosts: tuple[str, ...], stop: Callable[[], bool] | None = None, shared: bool = False,
                      labels: Mapping[str, str] | None = None) -> TierHandle: ...

    async def list_workers(self, labels: Mapping[str, str]) -> list[dict[str, Any]]: ...

    async def delete_sandbox(self, sandbox_id: str) -> None: ...


class GpuTier(Tier, Protocol):
    max_span_s: int
    record_sub: RecordSub | None

    def capacity(self, cls: str) -> int: ...

    async def submit_items(self, call: RenderCall, worker: WorkerSpec, call_jsons: Sequence[dict], *,
                           nodes: int) -> TierHandle: ...

    def item_states(self, handle: TierHandle) -> list[TierState]: ...

    async def pool_gone(self, handle: TierHandle) -> bool: ...
