"""One writer per thing, across gateways: a lease kept in the store (part 5 item 21, 8 Dec 2026).

Several gateways may serve one address. Each call, session or other unit of work they share has one writer at a time:
the gateway holding its lease. A lease lives in the engine's store as create-only objects, one per epoch:
``leases/<kind>/<id>/<epoch, 8 digits>.json`` = ``{kind, id, holder, epoch, until, at, released?}``. Only one writer
can create a given name (``WorldStore.write_once``), so the epoch is a fencing token:

- **claim**: read the highest epoch; if another holder's ``until`` (plus ``SKEW_S`` for the clocks of two gateways) is
  still ahead, the claim fails; otherwise write the next epoch. Two gateways racing for a lapsed lease both try the
  same next name and exactly one wins.
- **renew**: the holder writes the next epoch while the highest is still its own. If another gateway claimed in the
  meantime (the holder was late), the renewal finds a higher epoch or loses the write: the holder is fenced, stops
  acting for that unit, and its late writes carry an epoch the new holder's outrank.
- **give_up**: the holder writes the next epoch marked ``released`` with ``until`` now, so another may claim at once.
- **end**: the holder of a unit that settled writes the next epoch marked ``ended``: no gateway claims it again, so a
  copy of the same unit another gateway accepted (the same request under the same key gets the same id everywhere)
  takes that end instead of running it a second time. The ended epoch stays until the unit is forgotten.

Two more create-only objects ride beside a lease. ``reserve`` names the one unit an idempotency key belongs to across
gateways (``keys/<kind>/<hash of tenant, scope, key>.json``): a second request under the key that another gateway
accepted for another unit is refused by name. ``ask`` leaves the holder a request (``asks/<kind>/<id>.json``: cancel a
call, close a session) that a gateway which does not hold the unit cannot act on itself; the holder reads it at its
next renewal.

Old epochs are dropped as a lease renews (the current and the one before stay), and ``forget`` drops a settled unit's
lease. Nothing here decides who should act: the caller asks for the lease before it acts and stops when it loses it.
With one gateway every claim succeeds and every renewal holds, so this changes nothing until a second gateway runs.

Every operation blocks (a store read, list or write); callers on the event loop run them off it. A store that cannot
answer raises ``world.StoreError``.

The ledger's own writer (11 Dec 2026). A gateway's ledger directory has one writer: the process that last took the lease
``ledger/<gateway id>`` (``Fence``). During a Cloud Run rollout two processes of one gateway (one name, ``gw-1``) briefly
overlap; on 10 Dec 2026 they both wrote one ledger, and one's restart sweep deleted machines the other had just placed
calls on. ``take`` writes the next epoch whoever holds it, so the newest process wins at its start; it then waits
``FENCE_GRACE_S`` when another process held it, so every write the old one had begun is on disk before the new one reads
the ledger. Every write of the old one checks first (``Fence.check``, a store read at most every ``FENCE_CHECK_S``) and
is refused ``LEDGER_FENCED`` (``LedgerFenced``) once a higher epoch is written: its rows, its compaction and every act
that waits for its rows (``dispatcher.AfterLedger``: a machine made, reattached or deleted) stop by name. A check the
store cannot answer keeps the last verdict, so a store outage stops no gateway; the grace covers the checks' age.
The newest process is not always the newest deploy: a process of the old revision that the platform restarts during a
rollout starts last. So a take is refused ``LEDGER_FENCED`` while the holder is a process of the same service's higher
revision (``<service>--<number>``, the holder's middle part) that took the ledger under ``REVISION_HOLD_S`` ago; the
refused process ends and is started again. After that time it may take it, so a new revision that never serves cannot
keep the ledger from the old one. Holders whose names carry no such number are never refused.

Public API: ``Lease``; ``Leases(store, holder, clock=, ttl_s=)`` with ``current``, ``claim``, ``take``, ``renew``,
``give_up``, ``end``, ``holds``, ``forget``, ``reserve``, ``unreserve``, ``ask``, ``asked``; ``Fence(leases, unit,
check_s=, grace_s=, monotonic=, sleep=)`` with ``take``, ``check``, ``fenced``; ``LedgerFenced``; ``TTL_S``, ``SKEW_S``,
``FENCE_KIND``, ``FENCE_CHECK_S``, ``FENCE_GRACE_S``, ``REVISION_HOLD_S``.
"""
from __future__ import annotations

import hashlib
import json
import re
import secrets
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable

#: How long a claim or renewal holds, in seconds, unless a ``Leases`` names another. A holder renews well inside it.
TTL_S = 60
#: The clock difference two gateways are allowed: a claimer treats another's lease as held until ``until + SKEW_S``.
SKEW_S = 5
#: The lease kind of a gateway's ledger directory (``Fence``), its id the gateway's name.
FENCE_KIND = "ledger"
#: How old a fence's last read may be when a write trusts it, and how long a new writer waits after taking the ledger
#: from another process: longer than a check's age and a write's time on a mounted bucket together.
FENCE_CHECK_S = 2.0
FENCE_GRACE_S = 8.0
#: How long after a newer revision took a ledger an older revision's process may not take it back: well past the minute
#: or so a rollout keeps both, and short enough that a rollout that fails gives the old revision its ledger again.
REVISION_HOLD_S = 600.0
PREFIX = "leases/"
KEYS = "keys/"
ASKS = "asks/"
KIND = "render.lease.v1"
_PART = re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")
_REVISION = re.compile(r"\.([A-Za-z0-9-]+)--(\d+)\.[^.]+$")
_EPOCH = re.compile(r"/(\d{8})\.json$")


@dataclass(frozen=True)
class Lease:
    """One epoch of a lease as written: who holds it, until when, and whether it was released."""
    kind: str
    id: str
    holder: str
    epoch: int
    until: float
    at: float
    released: bool = False
    ended: bool = False
    #: Names the one write that made it: during a rollout two processes of a gateway are one holder here.
    mark: str = ""

    def doc(self) -> dict[str, Any]:
        out = {"schema": KIND, "kind": self.kind, "id": self.id, "holder": self.holder, "epoch": self.epoch,
               "until": round(self.until, 3), "at": round(self.at, 3)}
        if self.released:
            out["released"] = True
        if self.ended:
            out["ended"] = True
        if self.mark:
            out["mark"] = self.mark
        return out

    @classmethod
    def from_doc(cls, doc: Any) -> "Lease | None":
        if not isinstance(doc, dict) or doc.get("schema") != KIND:
            return None
        try:
            return cls(kind=str(doc["kind"]), id=str(doc["id"]), holder=str(doc["holder"]), epoch=int(doc["epoch"]),
                       until=float(doc["until"]), at=float(doc["at"]), released=bool(doc.get("released")),
                       ended=bool(doc.get("ended")), mark=str(doc.get("mark") or ""))
        except (KeyError, TypeError, ValueError):
            return None


class Leases:
    """The leases of one gateway (``holder``, a name unique to its process) over ``store`` (a ``world.WorldStore``)."""

    def __init__(self, store: Any, holder: str, *, clock: Callable[[], float] = time.time, ttl_s: float = TTL_S) -> None:
        if not _PART.fullmatch(holder):
            raise ValueError("a lease holder is 1-128 of [A-Za-z0-9_.:-]")
        self.store, self.holder, self.clock, self.ttl_s = store, holder, clock, ttl_s
        #: Each unit's writes that no answer came for, any of which may have landed (``renew``); an answered one drops them.
        self._unanswered: dict[tuple[str, str], list[Lease]] = {}

    @staticmethod
    def _prefix(kind: str, unit: str) -> str:
        if not (_PART.fullmatch(kind) and _PART.fullmatch(unit)):
            raise ValueError("a lease kind and id are 1-128 of [A-Za-z0-9_.:-]")
        return f"{PREFIX}{kind}/{unit}/"

    def _epochs(self, kind: str, unit: str) -> list[int]:
        found = (_EPOCH.search(name) for name in self.store.names(self._prefix(kind, unit)))
        return sorted(int(m.group(1)) for m in found if m)

    def _read(self, kind: str, unit: str, epoch: int) -> Lease | None:
        body = self.store.read(f"{self._prefix(kind, unit)}{epoch:08d}.json")
        try:
            return Lease.from_doc(json.loads(body)) if body is not None else None
        except ValueError:
            return None

    def _current_with_epochs(self, kind: str, unit: str) -> tuple[Lease | None, list[int]]:
        """The highest epoch written and the epoch list already read, so callers can tidy without a second list."""
        epochs = self._epochs(kind, unit)
        return (self._read(kind, unit, epochs[-1]) if epochs else None), epochs

    def current(self, kind: str, unit: str) -> Lease | None:
        """The highest epoch written, or None for a unit no one has leased (or whose lease was forgotten)."""
        return self._current_with_epochs(kind, unit)[0]

    def _write(self, kind: str, unit: str, epoch: int, *, released: bool = False,
               ended: bool = False) -> Lease | None:
        now = self.clock()
        lease = Lease(kind=kind, id=unit, holder=self.holder, epoch=epoch,
                      until=round(now if released or ended else now + self.ttl_s, 3), at=round(now, 3),
                      released=released or ended, ended=ended, mark=secrets.token_hex(8))
        body = json.dumps(lease.doc(), separators=(",", ":"), sort_keys=True).encode()
        name, tried = f"{self._prefix(kind, unit)}{epoch:08d}.json", self._unanswered.setdefault((kind, unit), [])
        tried.append(lease)   # a store that raises may still have written it (``renew``)
        if not self.store.write_once(name, body):
            # A write whose answer was lost is sent again by the store's own transport, and then finds itself there; or one
            # given up unanswered before it landed only now.
            found = self._read(kind, unit, epoch)
            if found is None or (found in tried and not found.released and self.clock() >= found.until):
                # Ours, but answered so late that it lapsed: another may claim it. Asked again, it is renewed if none did.
                raise RuntimeError(f"{name}: written, and not known in time")
            lease = found if found in tried and found.released == lease.released else None
        self._unanswered.pop((kind, unit), None)
        return lease

    def _tidy(self, kind: str, unit: str, below: int, *, epochs: list[int] | None = None) -> None:
        """Drop the epochs below ``below`` (the current and the one before it stay)."""
        for epoch in (epochs if epochs is not None else self._epochs(kind, unit)):
            if epoch < below:
                self.store.drop(f"{self._prefix(kind, unit)}{epoch:08d}.json")

    def claim(self, kind: str, unit: str) -> Lease | None:
        """The lease for this gateway, or None while another gateway holds it (or won the race for it). A gateway
        that already holds it renews it."""
        current, epochs = self._current_with_epochs(kind, unit)
        if current is not None and current.ended:
            return None   # settled: never run again
        if current is not None and current.holder == self.holder and not current.released:
            return self.renew(current)
        if (current is not None and not current.released
                and self.clock() < current.until + SKEW_S):
            return None
        lease = self._write(kind, unit, (current.epoch if current else 0) + 1)
        if lease is not None and lease.epoch > 2:
            self._tidy(kind, unit, lease.epoch - 1, epochs=epochs)
        return lease

    def take(self, kind: str, unit: str, *, allowed: Callable[[Lease], None] | None = None) -> Lease:
        """The next epoch for this holder whoever holds the lease now (``Fence``: the newest process of a gateway takes
        its ledger at its start). A writer that loses the race for an epoch takes the next. ``allowed`` is called with the
        lease each try would follow, and raises to refuse it."""
        for _ in range(16):
            current, epochs = self._current_with_epochs(kind, unit)
            if current is not None and allowed is not None:
                allowed(current)
            lease = self._write(kind, unit, (current.epoch if current else 0) + 1)
            if lease is not None:
                if lease.epoch > 2:
                    self._tidy(kind, unit, lease.epoch - 1, epochs=epochs)
                return lease
        raise RuntimeError(f"{kind}/{unit}: no epoch could be written in 16 tries")

    def renew(self, lease: Lease) -> Lease | None:
        """The next epoch of a lease this gateway holds, or None when it lost it: another gateway claimed it after it
        lapsed, or it was released. A None is final for that unit: stop acting for it."""
        current, epochs = self._current_with_epochs(lease.kind, lease.id)
        if current is not None and current.epoch > lease.epoch and current in self._unanswered.get((lease.kind, lease.id), ()):
            lease = current   # this holder's own write, which landed though the store raised: nobody took the unit
        if current is None or current.epoch != lease.epoch or current.holder != self.holder or current.released:
            return None
        renewed = self._write(lease.kind, lease.id, lease.epoch + 1)
        if renewed is not None and renewed.epoch > 2:
            try:
                self._tidy(lease.kind, lease.id, renewed.epoch - 1, epochs=epochs)
            except Exception:  # noqa: BLE001, S110 - it is renewed: raised here, its holder would never learn so and lose it
                pass   # the next tidy drops what this one left
        return renewed

    def holds(self, lease: Lease) -> bool:
        """Whether ``lease`` is still the highest epoch, this gateway's, unreleased and not lapsed."""
        current = self.current(lease.kind, lease.id)
        return (current is not None and current.epoch == lease.epoch and current.holder == self.holder
                and not current.released and self.clock() < current.until)

    def give_up(self, lease: Lease) -> bool:
        """Give the lease up now, so another gateway may claim it at once; False when it was no longer held."""
        current = self.current(lease.kind, lease.id)
        if current is None or current.epoch != lease.epoch or current.holder != self.holder or current.released:
            return False
        return self._write(lease.kind, lease.id, lease.epoch + 1, released=True) is not None

    def end(self, lease: Lease) -> bool:
        """Mark the unit settled (its holder): no gateway claims it again. The epochs before stay only until the next
        tidy; False when the lease was no longer held."""
        current, epochs = self._current_with_epochs(lease.kind, lease.id)
        if current is None or current.epoch != lease.epoch or current.holder != self.holder or current.released:
            return False
        ended = self._write(lease.kind, lease.id, lease.epoch + 1, ended=True)
        if ended is not None:
            self._tidy(lease.kind, lease.id, ended.epoch, epochs=epochs)
        return ended is not None

    def forget(self, kind: str, unit: str) -> None:
        """Drop every epoch of a unit's lease and any ask left for it (once the unit is forgotten everywhere it was
        kept: ``RETAIN_S`` after it settled)."""
        self._unanswered.pop((kind, unit), None)
        self._tidy(kind, unit, 1 << 30)
        self.store.drop(f"{ASKS}{kind}/{unit}.json")

    # -- keys and asks -----------------------------------------------------------------------------------------------

    @staticmethod
    def _key_name(kind: str, tenant: str, scope: str, key: str) -> str:
        if not _PART.fullmatch(kind):
            raise ValueError("a lease kind is 1-128 of [A-Za-z0-9_.:-]")
        digest = hashlib.sha256(json.dumps([tenant, scope, key]).encode()).hexdigest()[:40]
        return f"{KEYS}{kind}/{digest}.json"

    def reserve(self, kind: str, tenant: str, scope: str, key: str, unit: str) -> str:
        """The unit this idempotency key names across gateways: ``unit`` when this is the first to name it (or it
        already named it), else the one another gateway's request under the key was accepted as."""
        name = self._key_name(kind, tenant, scope, key)
        body = json.dumps({"id": unit, "holder": self.holder, "at": round(self.clock(), 3)},
                          separators=(",", ":"), sort_keys=True).encode()
        if self.store.write_once(name, body):
            return unit
        raw = self.store.read(name)
        try:
            named = json.loads(raw).get("id") if raw is not None else None
        except ValueError:
            named = None
        return named if isinstance(named, str) else unit

    def unreserve(self, kind: str, tenant: str, scope: str, key: str) -> None:
        """Drop a key's reservation (its unit is forgotten)."""
        self.store.drop(self._key_name(kind, tenant, scope, key))

    def ask(self, kind: str, unit: str, what: str) -> None:
        """Leave the unit's holder a request (``cancel`` or ``close``); a repeat is the same request."""
        self._prefix(kind, unit)
        body = json.dumps({"ask": what, "by": self.holder, "at": round(self.clock(), 3)},
                          separators=(",", ":"), sort_keys=True).encode()
        self.store.write_once(f"{ASKS}{kind}/{unit}.json", body)

    def asked(self, kind: str, unit: str) -> str | None:
        """The request another gateway left for this unit, or None."""
        self._prefix(kind, unit)
        raw = self.store.read(f"{ASKS}{kind}/{unit}.json")
        try:
            what = json.loads(raw).get("ask") if raw is not None else None
        except ValueError:
            return None
        return what if isinstance(what, str) else None


class LedgerFenced(RuntimeError):
    """A write of a gateway process whose ledger lease another process of the same gateway took since (``Fence``)."""

    code = "LEDGER_FENCED"

    def __init__(self, message: str) -> None:
        super().__init__(f"LEDGER_FENCED: {message}")


def _older_revision(mine: str, theirs: str) -> bool:
    """Whether holder ``mine`` is a process of a lower revision of the service that holder ``theirs`` runs."""
    a, b = _REVISION.search(mine), _REVISION.search(theirs)
    return a is not None and b is not None and a.group(1) == b.group(1) and int(a.group(2)) < int(b.group(2))


class Fence:
    """The one writer of one gateway's ledger (module docstring, The ledger's own writer): ``take`` at the start, then
    ``check`` before every write. Safe from any thread."""

    def __init__(self, leases: Leases, unit: str, *, check_s: float = FENCE_CHECK_S, grace_s: float = FENCE_GRACE_S,
                 monotonic: Callable[[], float] = time.monotonic, sleep: Callable[[float], None] = time.sleep) -> None:
        self.leases, self.unit = leases, unit
        self.check_s, self.grace_s, self.monotonic, self.sleep = check_s, grace_s, monotonic, sleep
        self.lease: Lease | None = None
        #: Why this process may write no more (sticky), or None while it holds the newest epoch.
        self.fenced: str | None = None
        self._checked = float("-inf")
        self._lock = threading.Lock()

    def take(self) -> Lease:
        """The ledger taken for this process: the next epoch written whoever held it; when another process held it,
        a wait of ``grace_s`` before the caller reads or writes the ledger. ``LedgerFenced``, with nothing written, while
        a newer revision's process took it under ``REVISION_HOLD_S`` ago."""
        before = self.leases.current(FENCE_KIND, self.unit)
        lease = self.leases.take(FENCE_KIND, self.unit, allowed=self._not_a_newer_revisions)
        with self._lock:
            self.lease, self.fenced, self._checked = lease, None, self.monotonic()
        if before is not None and before.holder != self.leases.holder:
            self.sleep(self.grace_s)
        return lease

    def _not_a_newer_revisions(self, held: Lease) -> None:
        if _older_revision(self.leases.holder, held.holder) and self.leases.clock() - held.at < REVISION_HOLD_S:
            raise LedgerFenced(f"{self.unit}'s ledger was taken by {held.holder} (epoch {held.epoch}), a newer revision "
                               f"than this process ({self.leases.holder}): it does not take it back")

    def check(self) -> None:
        """Nothing while this process holds the newest epoch (read at most every ``check_s``); ``LedgerFenced`` once
        another process took the ledger, and from then on. A fence never taken checks nothing."""
        with self._lock:
            if self.fenced is not None:
                raise LedgerFenced(self.fenced)
            if self.lease is None or self.monotonic() - self._checked < self.check_s:
                return
            mine = self.lease
            try:
                # Direct epoch probe avoids a ListBlobs every FENCE_CHECK_S: nobody can reach epoch+2 without
                # first writing epoch+1 and tidying our epoch away, so absent epoch+1 plus intact own epoch
                # proves we still hold the newest epoch. Fall back to full listing if our own epoch vanished.
                nxt = self.leases._read(FENCE_KIND, self.unit, mine.epoch + 1)
                if nxt is not None:
                    current = self.leases.current(FENCE_KIND, self.unit)
                else:
                    own = self.leases._read(FENCE_KIND, self.unit, mine.epoch)
                    current = own if own is not None else self.leases.current(FENCE_KIND, self.unit)
            except Exception:  # noqa: BLE001 - an unread store keeps the last verdict (module docstring)
                return
            self._checked = self.monotonic()
            if current is None or (current.epoch == mine.epoch and current.holder == mine.holder):
                return
            self.fenced = (f"{self.unit}'s ledger was taken by {current.holder} (epoch {current.epoch}) after this "
                           f"process ({mine.holder}, epoch {mine.epoch}): it writes no more")
            # once, when this process is first fenced: the log shows the refusal by name (every later refusal is
            # this same verdict, raised to its writer)
            print(f"ledger: LEDGER_FENCED: {self.fenced}", flush=True)
            raise LedgerFenced(self.fenced)
