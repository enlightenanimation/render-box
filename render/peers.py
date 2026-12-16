"""The other gateways' ledgers, read only (part 5 item 21, third step, 8 Dec 2026).

Each gateway writes its own ledger directory in the shared state folder: the first gateway (``FIRST``, ``gw-1``) the
folder itself, as one gateway always has, and every other one ``gateways/<its id>/``. A gateway never writes another's
directory. ``Peers`` reads the others' rows so a read by id can be answered by any gateway, and so the hygiene sweep
never deletes a machine another gateway's open call, session or kept worker names. Reading is a stream over the files as
they are, with nothing flushed, ended or rewritten (``LedgerFiles(reader=True)``); a row a peer is writing just then is
torn, skipped, and read at the next pass.

With one gateway there is no other directory, so ``fold`` reads nothing and nothing changes.

Public API: ``FIRST``; ``gateway_id(named, read=)``; ``ledger_dir(root, holder)``; ``Peers(root, holder, segment_bytes=)`` with ``directories``,
``fold``; ``Folded``.
"""
from __future__ import annotations

import hashlib
import re
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import dispatcher as render_dispatch
from .protocol import TERMINAL_STATES

#: The gateway whose ledger is the state folder itself.
FIRST = "gw-1"
GATEWAYS = "gateways"
_HOLDER = re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")


#: Where a Cloud Run instance reads its own instance id.
INSTANCE_ID_URL = "http://metadata.google.internal/computeMetadata/v1/instance/id"


def gateway_id(named: str | None, read: Any = None) -> str:
    """This gateway's name (``RENDER_GATEWAY_ID``): unset is ``FIRST``; ``instance`` names each Cloud Run instance by
    its own instance id (``gw-`` and 16 hex of its hash), read once from the metadata server at start, which is the
    setting for more than one instance, since every instance shares one environment. A start that cannot read it
    fails, never falling back to a name another instance may hold."""
    named = named or FIRST
    if named != "instance":
        return named
    if read is None:
        def read() -> str:
            request = urllib.request.Request(INSTANCE_ID_URL, headers={"Metadata-Flavor": "Google"})
            with urllib.request.urlopen(request, timeout=5) as answer:
                return answer.read().decode()
    instance = str(read()).strip()
    if not instance:
        raise RuntimeError("RENDER_GATEWAY_ID=instance: the metadata server named no instance")
    return "gw-" + hashlib.sha256(instance.encode()).hexdigest()[:16]


def ledger_dir(root: str | Path, holder: str) -> Path:
    """The directory ``holder`` writes its ledger to under the state folder ``root``."""
    if not _HOLDER.fullmatch(holder):
        raise ValueError("a gateway id is 1-128 of [A-Za-z0-9_.:-]")
    root = Path(root)
    return root if holder == FIRST else root / GATEWAYS / holder


@dataclass
class Folded:
    """The other gateways' records as one pass read them: each call and session row by its id, with the gateway that
    wrote it (where two gateways kept one, the settled or ended copy), and the machines they name (open calls' and sessions' workers and machines, and workers not deleted)."""
    calls: dict[str, tuple[str, dict[str, Any]]] = field(default_factory=dict)
    sessions: dict[str, tuple[str, dict[str, Any]]] = field(default_factory=dict)
    named: set[str] = field(default_factory=set)


class Peers:
    """The ledgers of every gateway but ``holder`` under the state folder ``root``."""

    def __init__(self, root: str | Path, holder: str, *, segment_bytes: int | None = None) -> None:
        self.root, self.holder, self.segment_bytes = Path(root), holder, segment_bytes
        self.own = ledger_dir(root, holder)

    def directories(self) -> dict[str, Path]:
        """Every other gateway's ledger directory, by its id."""
        found: dict[str, Path] = {}
        if self.holder != FIRST:
            found[FIRST] = self.root
        base = self.root / GATEWAYS
        if base.is_dir():
            for entry in sorted(base.iterdir()):
                if entry.is_dir() and _HOLDER.fullmatch(entry.name) and entry.name != self.holder:
                    found[entry.name] = entry
        return found

    def fold(self) -> Folded:
        """One read of every other gateway's ledger (blocking: run it off the event loop)."""
        out = Folded()
        for holder, directory in self.directories().items():
            files = render_dispatch.LedgerFiles(directory, self.segment_bytes, reader=True)
            folded = render_dispatch.Ledger(directory, files=files).load(shape=render_dispatch.finished_row)
            for call_id, row in folded["render_call"].items():
                result = row.get("result") or {}
                held = out.calls.get(call_id)
                if held is None or (held[1].get("result") or {}).get("state") not in TERMINAL_STATES:
                    out.calls[call_id] = (holder, row)   # a call two gateways kept: the settled copy wins
                if result.get("state") not in TERMINAL_STATES:
                    for name in ((row.get("handle") or {}).get("worker"), (row.get("machine") or {}).get("name")):
                        if name:
                            out.named.add(name)
            for session_id, row in folded["render_session"].items():
                held = out.sessions.get(session_id)
                if held is None or (held[1].get("record") or {}).get("state") in ("starting", "ready"):
                    out.sessions[session_id] = (holder, row)   # an ended copy wins
                if (row.get("record") or {}).get("state") in ("starting", "ready") and (row.get("handle") or {}).get("worker"):
                    out.named.add(row["handle"]["worker"])
            for name, row in folded["worker"].items():
                if row.get("deleted_at") is None:
                    out.named.add(name)
        return out
