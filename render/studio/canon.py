"""Canonical JSON, digests, the problem shape and the report envelope every studio command shares.

This module runs on both sides: the driver imports it, and it travels to the sandbox as ``studio/canon.py``. It
imports the standard library only, so a measuring module can build its ``out/report.json`` with nothing else.

Every measuring command writes one envelope (``studio.report.v1``). Its ``blockers_failed`` and ``verdict`` are
derived from its ``checks`` here, never taken from the caller, so a report cannot claim a pass its own checks deny;
``validate_report`` recomputes both, which is how the driver re-reads a gate's numbers.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any, TypedDict

REPORT_SCHEMA = "studio.report.v1"
#: The modules that run only in the orchestrator. They are never sent to a sandbox and the CLI never runs them, so
#: the signing keyring cannot be reached from inside a job.
DRIVER_SIDE = frozenset({"records", "store", "driver", "votes", "kit", "sandbox_entry"})
#: The file name the sandbox entry is sent under (the bytes of ``sandbox_entry.py``).
ENTRY_NAME = "studio_main.py"
CHECK_KINDS = ("blocker", "warning")
CHECK_STATUSES = ("pass", "fail", "not_applicable")
#: The value of a check whose tool was missing or raised: always a fail, so a blocker cannot pass unmeasured.
NOT_MEASURED = "not_measured"
_SHA256 = re.compile(r"[0-9a-f]{64}")


class Problem(TypedDict):
    """One thing wrong with a record: a stable ``code``, a sentence for people and the field path it is at."""

    code: str
    message: str
    where: str


def problem(code: str, message: str, where: str = "") -> Problem:
    """A ``Problem``, so validators read as one line per rule."""
    return Problem(code=code, message=message, where=where)


# -- canonical bytes and digests -------------------------------------------------------------------------------------

def canonical(doc: Any) -> bytes:
    """The canonical JSON of ``doc``: sorted keys, no spaces, UTF-8. Equal documents give equal bytes."""
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(doc: Any) -> str:
    """sha256 hex of ``canonical(doc)``: the key every reuse and approval decision compares."""
    return hashlib.sha256(canonical(doc)).hexdigest()


def sha256_bytes(data: bytes) -> str:
    """sha256 hex of ``data``."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    """sha256 hex of a file, read in 1 MiB blocks so a long stem never sits in memory whole."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def is_sha256(value: Any) -> bool:
    """True for a lowercase 64-character hex string."""
    return isinstance(value, str) and _SHA256.fullmatch(value) is not None


def file_ref_problems(ref: Any, where: str) -> list[Problem]:
    """Problems of a ``FileRef`` ``{path, sha256, bytes?, url?}``: the one shape every record names a file by."""
    if not isinstance(ref, Mapping):
        return [problem("file_ref", "a file reference is an object {path, sha256, bytes?, url?}", where)]
    found: list[Problem] = []
    if not isinstance(ref.get("path"), str) or not ref["path"]:
        found.append(problem("file_ref", "path is a non-empty string", f"{where}.path"))
    if not is_sha256(ref.get("sha256")):
        found.append(problem("file_ref", "sha256 is 64 lowercase hex characters", f"{where}.sha256"))
    if "bytes" in ref and (not isinstance(ref["bytes"], int) or isinstance(ref["bytes"], bool) or ref["bytes"] < 0):
        found.append(problem("file_ref", "bytes is a whole number of at least 0", f"{where}.bytes"))
    if "url" in ref and not isinstance(ref["url"], str):
        found.append(problem("file_ref", "url is a string", f"{where}.url"))
    return found


# -- the code that is running ----------------------------------------------------------------------------------------

def code_digest(pairs: Iterable[tuple[str, str]]) -> str:
    """The digest of a kit: its sorted ``(name, sha256)`` pairs. The driver and the sandbox compute the same value."""
    return digest(sorted([name, sha] for name, sha in pairs))


def running_code_digest() -> str:
    """The kit digest of the code running now, for a report's ``code_digest``.

    In a sandbox this folder holds only kit files and the entry is the script that started the process
    (``studio_main.py``); in the repository the entry is this folder's ``sandbox_entry.py``, which is sent under that
    name. Either way it equals ``kit.code_digest()`` for the same files."""
    folder = Path(__file__).parent
    pairs = [(f"studio/{p.name}", sha256_file(p)) for p in sorted(folder.glob("*.py")) if p.stem not in DRIVER_SIDE]
    started = Path(sys.argv[0]) if sys.argv and sys.argv[0] else None
    entry = started if started is not None and started.name == ENTRY_NAME else folder / "sandbox_entry.py"
    if entry.is_file():
        pairs.append((ENTRY_NAME, sha256_file(entry)))
    return code_digest(pairs)


# -- the report envelope ---------------------------------------------------------------------------------------------

def check(id: str, kind: str, status: str, value: Any, limit: Any, *, tool: str,
          where: Sequence[Mapping[str, Any]] = (), reason: str | None = None,
          coverage: float | None = None) -> dict[str, Any]:
    """One row of a report's ``checks``. ``where`` holds the spans it is about, each ``{t0, t1, cue?}`` in seconds.
    ``coverage`` (0 to 1) states how much of what the check is about it actually measured (frames, seconds, stems):
    a pass on little of the work escalates at the gate instead of passing."""
    row: dict[str, Any] = {"id": id, "kind": kind, "status": status, "value": value, "limit": limit,
                           "where": [dict(w) for w in where], "tool": tool}
    if reason is not None:
        row["reason"] = reason
    if coverage is not None:
        row["coverage"] = coverage
    return row


def not_measured(id: str, kind: str, limit: Any, *, tool: str, reason: str) -> dict[str, Any]:
    """The row for a check whose tool is missing or raised: a fail with value ``not_measured`` and the reason."""
    return check(id, kind, "fail", NOT_MEASURED, limit, tool=tool, reason=reason)


def blockers_failed(checks: Iterable[Mapping[str, Any]]) -> list[str]:
    """The ids of the blocker checks that failed, in check order: the only thing that decides a report's verdict."""
    return [c["id"] for c in checks if c.get("kind") == "blocker" and c.get("status") == "fail"]


def make_report(kind: str, *, inputs: Mapping[str, str], thresholds: Mapping[str, Any],
                checks: Sequence[Mapping[str, Any]], warnings_raised: Sequence[Mapping[str, Any]] = (),
                code_digest: str | None = None) -> dict[str, Any]:
    """A ``studio.report.v1`` envelope. ``inputs`` maps each input name to its sha256; the thresholds are copied
    with their digest so a later reader knows exactly which limits were applied."""
    failed = blockers_failed(checks)
    return {
        "schema": REPORT_SCHEMA, "kind": kind, "inputs": dict(inputs),
        "code_digest": code_digest if code_digest is not None else running_code_digest(),
        "thresholds": dict(thresholds), "thresholds_sha256": digest(dict(thresholds)),
        "checks": [dict(c) for c in checks], "blockers_failed": failed,
        "warnings_raised": [dict(w) for w in warnings_raised], "verdict": "fail" if failed else "pass",
    }


def _check_problems(row: Any, where: str) -> list[Problem]:
    """Problems of one report check row."""
    if not isinstance(row, Mapping):
        return [problem("check", "a check is an object", where)]
    found: list[Problem] = []
    if not isinstance(row.get("id"), str) or not row["id"]:
        found.append(problem("check", "id is a non-empty string", f"{where}.id"))
    if row.get("kind") not in CHECK_KINDS:
        found.append(problem("check", f"kind is one of {CHECK_KINDS}", f"{where}.kind"))
    if row.get("status") not in CHECK_STATUSES:
        found.append(problem("check", f"status is one of {CHECK_STATUSES}", f"{where}.status"))
    if not isinstance(row.get("tool"), str):
        found.append(problem("check", "tool is a string", f"{where}.tool"))
    if "value" not in row or "limit" not in row:
        found.append(problem("check", "a check carries value and limit", where))
    spans = row.get("where")
    if not isinstance(spans, list) or not all(isinstance(s, Mapping) and "t0" in s and "t1" in s for s in spans):
        found.append(problem("check", "where is a list of {t0, t1, cue?}", f"{where}.where"))
    has_reason = isinstance(row.get("reason"), str) and bool(row["reason"])
    if row.get("status") == "not_applicable" and not has_reason:
        found.append(problem("check_reason", "not_applicable needs a reason", f"{where}.reason"))
    cover = row.get("coverage")
    if "coverage" in row and not (isinstance(cover, (int, float)) and not isinstance(cover, bool) and 0 <= cover <= 1):
        found.append(problem("coverage", "coverage is a number from 0 to 1", f"{where}.coverage"))
    if row.get("value") == NOT_MEASURED and row.get("status") != "fail":
        found.append(problem("not_measured", "an unmeasured check is a fail", f"{where}.status"))
    return found


def report_score(doc: Mapping[str, Any]) -> float | None:
    """The score a ``metrics.json`` (``studio.report.v1`` with ``score``) must carry, recomputed from its checks and
    ``quality``: 0 when a blocker failed; else the mean of each measured check's quality (0 to 1, a pass with no
    quality counts 1, a fail 0); None when nothing was measured. The same rule as the engine's
    ``run_record.score_of``, kept here so the kit needs no engine module; a test holds the two equal."""
    checks = [c for c in doc.get("checks") or [] if isinstance(c, Mapping)]
    if blockers_failed(checks):
        return 0.0
    measured = [c for c in checks if c.get("status") in ("pass", "fail") and c.get("value") != NOT_MEASURED]
    if not measured:
        return None
    quality = doc.get("quality") or {}
    values = [min(1.0, max(0.0, float(quality.get(c["id"], 1.0)))) if c.get("status") == "pass" else 0.0
              for c in measured]
    return round(sum(values) / len(values), 4)


def validate_report(doc: Any) -> list[Problem]:
    """Problems of a ``studio.report.v1`` envelope, recomputing ``blockers_failed`` and ``verdict`` from its checks."""
    if not isinstance(doc, Mapping):
        return [problem("report", "a report is an object", "")]
    found: list[Problem] = []
    if doc.get("schema") != REPORT_SCHEMA:
        found.append(problem("schema", f"schema is {REPORT_SCHEMA}", "schema"))
    if not isinstance(doc.get("kind"), str) or not doc["kind"]:
        found.append(problem("report", "kind is a non-empty string", "kind"))
    inputs = doc.get("inputs")
    if not isinstance(inputs, Mapping) or not all(is_sha256(v) for v in inputs.values()):
        found.append(problem("report", "inputs maps each name to a sha256", "inputs"))
    if not is_sha256(doc.get("code_digest")):
        found.append(problem("report", "code_digest is a sha256", "code_digest"))
    thresholds = doc.get("thresholds")
    if not isinstance(thresholds, Mapping) or doc.get("thresholds_sha256") != digest(dict(thresholds)):
        found.append(problem("thresholds", "thresholds_sha256 is the digest of thresholds", "thresholds_sha256"))
    checks = doc.get("checks")
    if not isinstance(checks, list):
        return [*found, problem("report", "checks is a list", "checks")]
    for i, row in enumerate(checks):
        found.extend(_check_problems(row, f"checks[{i}]"))
    failed = blockers_failed(c for c in checks if isinstance(c, Mapping))
    if doc.get("blockers_failed") != failed:
        found.append(problem("blockers_failed", f"blockers_failed is {failed}, from the checks", "blockers_failed"))
    raised = doc.get("warnings_raised")
    if not isinstance(raised, list) or not all(isinstance(w, Mapping) and isinstance(w.get("id"), str) for w in raised):
        found.append(problem("report", "warnings_raised is a list of {id, cue?, exempted_by?}", "warnings_raised"))
    if doc.get("verdict") != ("fail" if failed else "pass"):
        found.append(problem("verdict", "verdict is fail exactly when a blocker failed", "verdict"))
    return found
