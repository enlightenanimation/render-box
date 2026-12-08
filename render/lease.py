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

Public API: ``Lease``; ``Leases(store, holder, clock=, ttl_s=)`` with ``current``, ``claim``, ``renew``, ``give_up``,
``end``, ``holds``, ``forget``, ``reserve``, ``unreserve``, ``ask``, ``asked``; ``TTL_S``, ``SKEW_S``.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass
from typing import Any, Callable

#: How long a claim or renewal holds, in seconds, unless a ``Leases`` names another. A holder renews well inside it.
TTL_S = 60
#: The clock difference two gateways are allowed: a claimer treats another's lease as held until ``until + SKEW_S``.
SKEW_S = 5
PREFIX = "leases/"
KEYS = "keys/"
ASKS = "asks/"
KIND = "render.lease.v1"
_PART = re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")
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

    def doc(self) -> dict[str, Any]:
        out = {"schema": KIND, "kind": self.kind, "id": self.id, "holder": self.holder, "epoch": self.epoch,
               "until": round(self.until, 3), "at": round(self.at, 3)}
        if self.released:
            out["released"] = True
        if self.ended:
            out["ended"] = True
        return out

    @classmethod
    def from_doc(cls, doc: Any) -> "Lease | None":
        if not isinstance(doc, dict) or doc.get("schema") != KIND:
            return None
        try:
            return cls(kind=str(doc["kind"]), id=str(doc["id"]), holder=str(doc["holder"]), epoch=int(doc["epoch"]),
                       until=float(doc["until"]), at=float(doc["at"]), released=bool(doc.get("released")),
                       ended=bool(doc.get("ended")))
        except (KeyError, TypeError, ValueError):
            return None


class Leases:
    """The leases of one gateway (``holder``, a name unique to its process) over ``store`` (a ``world.WorldStore``)."""

    def __init__(self, store: Any, holder: str, *, clock: Callable[[], float] = time.time, ttl_s: float = TTL_S) -> None:
        if not _PART.fullmatch(holder):
            raise ValueError("a lease holder is 1-128 of [A-Za-z0-9_.:-]")
        self.store, self.holder, self.clock, self.ttl_s = store, holder, clock, ttl_s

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

    def current(self, kind: str, unit: str) -> Lease | None:
        """The highest epoch written, or None for a unit no one has leased (or whose lease was forgotten)."""
        epochs = self._epochs(kind, unit)
        return self._read(kind, unit, epochs[-1]) if epochs else None

    def _write(self, kind: str, unit: str, epoch: int, *, released: bool = False,
               ended: bool = False) -> Lease | None:
        now = self.clock()
        lease = Lease(kind=kind, id=unit, holder=self.holder, epoch=epoch,
                      until=now if released or ended else now + self.ttl_s, at=now, released=released or ended,
                      ended=ended)
        body = json.dumps(lease.doc(), separators=(",", ":"), sort_keys=True).encode()
        if not self.store.write_once(f"{self._prefix(kind, unit)}{epoch:08d}.json", body):
            return None
        return lease

    def _tidy(self, kind: str, unit: str, below: int) -> None:
        """Drop the epochs below ``below`` (the current and the one before it stay)."""
        for epoch in self._epochs(kind, unit):
            if epoch < below:
                self.store.drop(f"{self._prefix(kind, unit)}{epoch:08d}.json")

    def claim(self, kind: str, unit: str) -> Lease | None:
        """The lease for this gateway, or None while another gateway holds it (or won the race for it). A gateway
        that already holds it renews it."""
        current = self.current(kind, unit)
        if current is not None and current.ended:
            return None   # settled: never run again
        if current is not None and current.holder == self.holder and not current.released:
            return self.renew(current)
        if (current is not None and not current.released
                and self.clock() < current.until + SKEW_S):
            return None
        lease = self._write(kind, unit, (current.epoch if current else 0) + 1)
        if lease is not None and lease.epoch > 2:
            self._tidy(kind, unit, lease.epoch - 1)
        return lease

    def renew(self, lease: Lease) -> Lease | None:
        """The next epoch of a lease this gateway holds, or None when it lost it: another gateway claimed it after it
        lapsed, or it was released. A None is final for that unit: stop acting for it."""
        current = self.current(lease.kind, lease.id)
        if current is None or current.epoch != lease.epoch or current.holder != self.holder or current.released:
            return None
        renewed = self._write(lease.kind, lease.id, lease.epoch + 1)
        if renewed is not None and renewed.epoch > 2:
            self._tidy(lease.kind, lease.id, renewed.epoch - 1)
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
        current = self.current(lease.kind, lease.id)
        if current is None or current.epoch != lease.epoch or current.holder != self.holder or current.released:
            return False
        ended = self._write(lease.kind, lease.id, lease.epoch + 1, ended=True)
        if ended is not None:
            self._tidy(lease.kind, lease.id, ended.epoch)
        return ended is not None

    def forget(self, kind: str, unit: str) -> None:
        """Drop every epoch of a unit's lease and any ask left for it (once the unit is forgotten everywhere it was
        kept: ``RETAIN_S`` after it settled)."""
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
