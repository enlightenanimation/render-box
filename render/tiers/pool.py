"""Which big machine a job goes to when jobs share them: the rules alone, with no cloud call and no clock of their own.

The engine's big VMs are one pool, with several jobs on a machine at a time. A job gets a **berth**: a closed place of its own on a machine (``berths.py`` makes it), with the
cores and memory it is expected to need. From 21 to 26 Dec 2026 a machine had one job on it for 99.8 % of its busy
time, and 30 % of the paid core time did nothing. These rules are used by the engine (``berths.PooledVms``) and by the
replay of real jobs (``live/pool_replay.py``), so what was measured is what runs.

- **Fill first.** A job goes to the fullest machine that still has room, so machines empty one by one and end. One that is
  up comes before one that is starting. A new machine is started only when none has room.
- **Room** is three things: ``jobs`` (the most berths on 32 cores, fewer on a smaller machine), the cores its jobs declared
  (up to ``fill`` times the machine's own) and their memory less what the machine keeps (``RESERVE_GIB``). Cores are shared
  while jobs run: a job may use every core that stands still, and is only held to its part when others want theirs.
  Memory is not shared beyond what is declared, since a machine out of memory kills work.
- **Who may sit beside whom.** Only jobs of one workspace, or of workspaces named as each other's friends (our own). A job
  that names no workspace sits alone. An empty machine goes on to the next job under the same rule.
- **A job that must be alone** (``Need.alone``: it ran out of memory beside others) gets a machine with nobody on it, and
  nobody joins it.
- **No job starves.** A job that found no room while no machine could be started is remembered (``want``): the machine that
  could soonest hold it takes no newcomer, which would keep it full, until the job is seated or stops asking.
- **Size.** A new machine is medium when the job fits one and nothing else is waiting for room, else large.

``Pool`` holds no lock: its owner calls it under one.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

#: What a machine keeps for itself: the system, the agent and the workers' drivers.
RESERVE_GIB = 6.0
#: The cores ``Rules.jobs`` is said for.
LARGE_CORES = 32
#: How long a job that found no room is waited for: it asks again within its line's back-off (15, 30, then 60 s).
WANT_S = 90.0
#: What a create asks of the pool, on its labels: cores, GiB, "1" for a machine with nobody else on it, and whose job it is.
ASKS = ("berth_cores", "berth_gib", "berth_alone", "berth_scope")


def plain(labels: Mapping[str, str]) -> dict[str, str]:
    """Labels without what a berth asks: for a machine of its own, which has no use for them."""
    return {key: value for key, value in labels.items() if key not in ASKS}


def is_berth(box_id: str) -> bool:
    """Whether a box is one of several on its machine: the machine's id, a dot and the berth's own."""
    return "." in str(box_id)


def berth_of(box_id: str) -> tuple[str, str]:
    vm_id, _, berth = str(box_id).partition(".")
    return vm_id, berth


@dataclass(frozen=True)
class Need:
    """What a job is expected to use: ``cores`` busy on average, the most memory, and its seconds of work alone."""
    cores: float
    gib: float
    work_s: float = 0.0
    alone: bool = False

    def __post_init__(self) -> None:
        if not (self.cores > 0 and self.gib > 0 and math.isfinite(self.cores) and math.isfinite(self.gib)):
            raise ValueError(f"a need is cores > 0 and gib > 0: {self}")


@dataclass(frozen=True)
class Rules:
    """The pool's numbers. ``jobs`` 0 or 1 is the pool off: every job has a machine of its own, as before."""
    jobs: int = 0
    #: How far declared cores may pass the machine's own. A job seldom uses its average all the time.
    fill: float = 1.6
    #: An empty machine is kept this long for the next job (4 s keeps 64.7% of reuses on pooled F32 while cutting empty idle 57%, 27 Dec 2026).
    hold_s: float = 4.0
    #: Work shorter than this does not wait for a machine that is still starting while a sandbox can take it.
    patient_s: float = 60.0
    #: A job of this much work gets a new machine when none has room, though a sandbox is free: a sandbox does the same work for 2.5
    #: times the money.
    heavy_s: float = 30.0
    #: The memory said for a job nobody has measured.
    gib: float = 28.0
    #: Whether a new machine may be of the medium size, for a job that fits one while nobody waits.
    medium: bool = False
    #: The scopes that may share machines with each other; every other scope shares with itself only.
    friends: frozenset[str] = frozenset()
    #: Only these scopes use the pool; empty, or ``*`` among them, is every scope. An operator who turns it on must name them (``of``).
    only: frozenset[str] = frozenset()

    @property
    def on(self) -> bool:
        return self.jobs > 1

    @classmethod
    def of(cls, doc: Mapping[str, Any], base: Rules | None = None) -> Rules:
        """The rules in ``doc`` over ``base``; ``ValueError`` in plain words for a value that is not one."""
        now, given = base or cls(), dict(doc)
        jobs = given.pop("jobs", now.jobs)
        if isinstance(jobs, bool) or not isinstance(jobs, int) or not 0 <= jobs <= 16:
            raise ValueError("jobs is a whole number from 0 to 16")
        limits = {"fill": (0.5, 3.0), "hold_s": (0.0, 600.0), "patient_s": (0.0, 3600.0), "heavy_s": (0.0, 3600.0), "gib": (2.0, 122.0)}
        numbers = {}
        for name, (low, high) in limits.items():
            value = given.pop(name, getattr(now, name))
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
                raise ValueError(f"{name} is a number from {low:g} to {high:g}")
            numbers[name] = float(value)
        medium = given.pop("medium", now.medium)
        if not isinstance(medium, bool):
            raise ValueError("medium is true or false")
        lists = {}
        for name in ("friends", "only"):
            value = given.pop(name, getattr(now, name))
            scopes = list(value) if isinstance(value, Iterable) and not isinstance(value, str) else [None]
            if not all(isinstance(scope, str) and scope for scope in scopes):
                raise ValueError(f"{name} is a list of workspace scopes")
            lists[name] = frozenset(scopes)
        if given:
            raise ValueError(f"the pool has no {', '.join(sorted(given))}")
        if jobs > 1 and not lists["only"]:   # a list left out must not put every customer's jobs side by side
            raise ValueError('say whose jobs share: only is a list of workspace scopes, or ["*"] for every workspace')
        return cls(jobs=jobs, medium=medium, **numbers, **lists)

    def public(self) -> dict[str, Any]:
        return {"jobs": self.jobs, "on": self.on, "fill": self.fill, "hold_s": self.hold_s, "patient_s": self.patient_s,
                "heavy_s": self.heavy_s, "gib": self.gib, "medium": self.medium,
                "friends": sorted(self.friends), "only": sorted(self.only)}

    def group(self, scope: str | None, tenant: str = "") -> str | None:
        """Whom a scope of a tenant may sit beside: a name shared by those who may; None is nobody. A scope is a tenant's own word
        (two tenants may both say ``default``), so it counts with its tenant. The friends' name is made of their list: a machine
        from before the list changed takes nobody of the new one."""
        if not scope:
            return None
        if scope in self.friends:
            return "friends:" + hashlib.sha256("\n".join(sorted(self.friends)).encode()).hexdigest()[:16]
        return f"scope:{tenant}:{scope}"

    def serves(self, scope: str | None) -> bool:
        return self.on and bool(scope) and (not self.only or "*" in self.only or scope in self.only)


class Switch:
    """The rules in force, kept in one file so that a restart starts with them. The operator sets them while the engine runs
    (``POST /admin/pool``); with no file, or one that does not read, sharing is off."""

    def __init__(self, path: Path) -> None:
        self.path = path
        try:
            self._rules = Rules.of(json.loads(path.read_text()))
        except (OSError, ValueError, AttributeError, TypeError):
            self._rules = Rules()

    def rules(self) -> Rules:
        return self._rules

    def set(self, doc: Mapping[str, Any]) -> Rules:
        """The rules with ``doc`` over them, written first and then in force. ``ValueError`` for a value that is not one."""
        rules = Rules.of(doc, self._rules)
        part = self.path.with_name(f"{self.path.name}.{os.getpid()}.part")
        part.write_text(json.dumps({key: value for key, value in rules.public().items() if key != "on"}))
        os.replace(part, self.path)
        self._rules = rules
        return rules


#: The most units the engine's ceiling grows to while machines are shared: its pools of threads were sized for 30 machines of
#: eight small calls each, which this many whole-machine jobs stay well inside. Raised from 60 to 96 once gateway idle RAM
#: dropped to ~1.45-1.49 GiB of 4 GiB (37%) so multi-berth packing never hits artificial unit throttling.
UNITS_MAX = 96


def units(machines: int, vms: int, rules: Rules) -> int:
    """The engine's ceiling C: ``machines`` in all, ``vms`` of them big, and one more for each further job a big one may carry."""
    return machines if not rules.on else max(machines, min(UNITS_MAX, machines + vms * (rules.jobs - 1)))


@dataclass
class Machine:
    """One machine of the pool. ``key`` is what else must be equal for a job to run there: the image's code, the wall."""
    id: str
    cores: int
    gib: float
    key: Any = None
    group: str | None = None
    up: bool = False
    #: Takes no more berths. ``ending``: its end is under way.
    closed: bool = False
    ending: bool = False
    asked_at: float = 0.0
    empty_since: float | None = None
    #: The seconds it has stood empty, and how often it did not answer that it closes.
    idle_s: float = 0.0
    close_tries: int = 0
    berths: dict[str, Need] = field(default_factory=dict)
    #: Its berths that were to end and did not say so, and when they were last asked.
    owed: set[str] = field(default_factory=set)
    owed_at: float = 0.0

    @property
    def cores_declared(self) -> float:
        return sum(need.cores for need in self.berths.values())

    @property
    def gib_declared(self) -> float:
        return sum(need.gib for need in self.berths.values())

    @property
    def room_gib(self) -> float:
        return self.gib - RESERVE_GIB


class Pool:
    def __init__(self, rules: Callable[[], Rules]) -> None:
        self.rules = rules
        self.machines: dict[str, Machine] = {}
        self._wants: dict[str, tuple[Need, str | None, Any, float]] = {}

    # -- room ----------------------------------------------------------------------------------------------------------

    def most(self, machine: Machine) -> int:
        """The most berths on this machine: ``jobs`` on 32 cores, in proportion elsewhere, never under one."""
        return max(1, int(self.rules().jobs * machine.cores / LARGE_CORES))

    def fitted(self, need: Need, machine: Machine) -> Need:
        """The need as this machine can meet it: a job that would use more than the machine has gets all of it."""
        return replace(need, cores=min(need.cores, float(machine.cores)), gib=min(need.gib, machine.room_gib))

    def has_room(self, machine: Machine, need: Need, group: str | None, key: Any) -> bool:
        if machine.closed or machine.ending or machine.key != key:
            return False
        if machine.group != group or group is None:
            return False
        if not machine.berths:
            return need.gib <= machine.room_gib and need.cores <= machine.cores * self.rules().fill
        if need.alone or any(b.alone for b in machine.berths.values()) or len(machine.berths) >= self.most(machine):
            return False
        need = self.fitted(need, machine)
        return (machine.cores_declared + need.cores <= machine.cores * self.rules().fill + 1e-9
                and machine.gib_declared + need.gib <= machine.room_gib + 1e-9)

    def place(self, need: Need, group: str | None, key: Any, now: float, *, asker: str = "", starting: bool = True,
              but: Iterable[str] = ()) -> Machine | None:
        """The machine this job should take, or None. ``asker`` names the job, so that room kept for it (``want``) is its
        own to take. ``starting`` False looks at machines that are up only; ``but`` are passed over."""
        kept = self._kept_for_others(asker, now) | set(but)
        found = [m for m in self.machines.values()
                 if (m.up or starting) and m.id not in kept and self.has_room(m, need, group, key)]
        if not found:
            return None
        return min(found, key=lambda m: (not m.up, -m.cores_declared / m.cores, m.asked_at, m.id))

    def seat(self, machine: Machine, berth: str, need: Need, asker: str = "", now: float | None = None) -> Need:
        need = self.fitted(need, machine)
        machine.berths[berth] = need
        if machine.empty_since is not None and now is not None:
            machine.idle_s += max(0.0, now - machine.empty_since)
        machine.empty_since = None
        self._wants.pop(asker, None)
        return need

    def leave(self, machine: Machine, berth: str, now: float) -> bool:
        """The berth is gone; True when that left the machine empty."""
        if machine.berths.pop(berth, None) is None or machine.berths:
            return False
        machine.empty_since = now
        return True

    # -- no job starves ------------------------------------------------------------------------------------------------

    def want(self, asker: str, need: Need, group: str | None, key: Any, now: float) -> None:
        """This job found no room and no machine could be started for it."""
        if asker:   # asking again keeps its place: the dict's order is who has waited longest
            self._wants[asker] = (need, group, key, now)

    def unwant(self, asker: str) -> None:
        self._wants.pop(asker, None)

    def waiting(self, now: float) -> int:
        self._wants = {k: v for k, v in self._wants.items() if now - v[3] < WANT_S}
        return len(self._wants)

    def _kept_for_others(self, asker: str, now: float) -> set[str]:
        """The one machine kept for the job that has waited longest: of those that could hold it once enough of their jobs
        end, the one with the least still to go."""
        self.waiting(now)
        for name, (need, group, key, _) in self._wants.items():
            if name == asker:
                return set()
            could = [m for m in self.machines.values() if not m.closed and m.key == key and m.group == group and m.up
                     and need.gib <= m.room_gib and not self.has_room(m, need, group, key)]
            if could:
                return {min(could, key=lambda m: (len(m.berths) if need.alone else m.cores_declared / m.cores, m.asked_at)).id}
        return set()

    # -- a new machine -------------------------------------------------------------------------------------------------

    def size(self, need: Need, sizes: Mapping[str, tuple[int, float]], now: float, others: int = 0) -> str:
        """Which of ``sizes`` (name: cores, GiB) a new machine for this job should be. ``others`` jobs look for room at this
        moment. A smaller size is picked only when two jobs of this memory fit beside each other, so an unseen heavy job
        never strands a solo medium VM."""
        ordered = sorted(sizes, key=lambda name: sizes[name][0])
        large = ordered[-1]
        if others or self.waiting(now) or need.alone:
            return large
        for name in ordered[:-1]:
            cores, gib = sizes[name]
            if need.cores <= cores and need.gib <= (gib - RESERVE_GIB) / 2:
                return name
        return large

    def add(self, machine: Machine) -> Machine:
        self.machines[machine.id] = machine
        return machine

    def rename(self, machine: Machine, machine_id: str) -> None:
        """A machine asked for has its name now."""
        self.machines.pop(machine.id, None)
        machine.id = machine_id
        self.machines[machine_id] = machine

    def drop(self, machine_id: str) -> None:
        self.machines.pop(machine_id, None)

    def ripe(self, now: float) -> list[Machine]:
        """The machines that have stood empty for their hold, and the empty ones that take nobody: they end now."""
        hold = self.rules().hold_s
        return [m for m in self.machines.values() if m.up and not m.berths and not m.ending and m.empty_since is not None
                and (now - m.empty_since >= hold or m.closed)]
