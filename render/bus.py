"""World wakes across gateways: an event bus by world prefix in the store (part 5 item 21, fourth step, 8 Dec 2026).

A world's waiters (``Worlds.wait``, the change feed's hold) are woken in their own process when a version lands, a tag
or a delete is written, or a writer opens, ends or detaches (``Worlds.wake``). With several gateways the write may land
on another one. The bus carries that wake: ``publish`` writes one small create-only note,
``bus/<tenant>/<scope>/<world>/<ms, 13 digits>-<holder>-<4 hex>.json``, and every gateway with a waiter on a world lists
that world's prefix every ``POLL_S`` and wakes its waiters there when it finds a note another gateway wrote since it
began watching. A note says only that something changed; each waiter reads the store again for what. Notes older than
``KEEP_S`` are dropped by whichever gateway lists them.

The bus runs only while another gateway exists (``others``, read at most every ``OTHERS_S``): with one gateway it writes
and lists nothing, and waiters wake as they always have. A store that cannot answer loses a wake, never a fact: each
waiter still reads the store again every ``world.WAIT_RECHECK_S``.

Public API: ``Bus(store, holder, others=, clock=)`` with ``publish``, ``run``; ``POLL_S``, ``KEEP_S``, ``OTHERS_S``.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import time
from typing import Any, Callable

PREFIX = "bus/"
#: How often a gateway with waiters lists each watched world's notes.
POLL_S = 1.0
#: How long a note is kept: far longer than a poll, so a gateway that lists late still sees it.
KEEP_S = 60.0
#: How often whether another gateway exists is read again.
OTHERS_S = 10.0
_NOTE = re.compile(r"/(\d{13})-([A-Za-z0-9_.:-]{1,128})-[0-9a-f]{4}\.json$")


class Bus:
    """The wakes of one gateway (``holder``) over ``store`` (a ``world.WorldStore``). ``others()`` says whether another
    gateway exists now (``peers.Peers.directories``); it blocks, and is read off the loop."""

    def __init__(self, store: Any, holder: str, *, others: Callable[[], bool], clock: Callable[[], float] = time.time,
                 pool: Any = None) -> None:
        self.store, self.holder, self.others, self.clock, self.pool = store, holder, others, clock, pool
        self._active = False
        self._others_at: float | None = None
        #: Since when each watched world has been listed (ms): a note at or before it was already answered.
        self._seen: dict[tuple[str, str, str], int] = {}

    @staticmethod
    def _prefix(tenant: str, scope: str, world: str) -> str:
        return f"{PREFIX}{tenant}/{scope}/{world}/"

    def active(self) -> bool:
        """Whether another gateway exists, read at most every ``OTHERS_S`` (blocking)."""
        now = self.clock()
        if self._others_at is None or now - self._others_at >= OTHERS_S:
            try:
                self._active = bool(self.others())
            except Exception:  # noqa: BLE001 - the last answer stands
                pass
            self._others_at = now
        return self._active

    def publish(self, tenant: str, scope: str, world: str) -> None:
        """Tell the other gateways this world changed (blocking; nothing while this gateway is the only one)."""
        if not self.active():
            return
        name = f"{self._prefix(tenant, scope, world)}{int(self.clock() * 1000):013d}-{self.holder}-{os.urandom(2).hex()}.json"
        body = json.dumps({"holder": self.holder, "at": round(self.clock(), 3)}, separators=(",", ":")).encode()
        self.store.write_once(name, body)

    def _changed(self, key: tuple[str, str, str]) -> bool:
        """Whether another gateway wrote a note for this world since the last listing (blocking); old notes dropped."""
        now_ms = int(self.clock() * 1000)
        since = self._seen.setdefault(key, now_ms)
        newest, hit = since, False
        for name in self.store.names(self._prefix(*key)):
            match = _NOTE.search(name)
            if match is None:
                continue
            at = int(match.group(1))
            if at < now_ms - KEEP_S * 1000:
                self.store.drop(name)
                continue
            if at > since and match.group(2) != self.holder:
                hit, newest = True, max(newest, at)
        self._seen[key] = newest
        return hit

    def poll(self, watched: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
        """The watched worlds another gateway changed since the last poll (blocking)."""
        for key in [k for k in self._seen if k not in watched]:
            del self._seen[key]
        if not watched or not self.active():
            return []
        changed = []
        for key in watched:
            try:
                if self._changed(key):
                    changed.append(key)
            except Exception:  # noqa: BLE001 - a lost wake; the waiter reads the store again by itself
                continue
        return changed

    async def run(self, watched: Callable[[], list[tuple[str, str, str]]],
                  wake: Callable[[str, str, str], None]) -> None:
        """Forever: every ``POLL_S``, wake (``wake``, on the loop) each watched world another gateway changed."""
        loop = asyncio.get_running_loop()
        while True:
            keys = watched()
            if keys or self._seen:
                for key in await loop.run_in_executor(self.pool, self.poll, keys):
                    wake(*key)
            await asyncio.sleep(POLL_S)
