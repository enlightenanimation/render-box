"""The run record every worker call writes beside its outputs: ``run.json``, ``events.jsonl`` and ``metrics.json``.

One shape for every op family (Render Box expansion map, part 1 and part 2b section 1), so a trajectory
(``render.trajectory.v1``) names each step by one record whatever engine ran it:

- ``run.json`` (``render.run.v1``): what ran, on what, from what. ``op`` and ``op_version``, the ``engine`` (the op's
  family and the image's own tool record), the ``image`` (its name, flavour and the sha256 of its ``IMAGE.json``), the
  ``machine`` (class, CPU model, architecture, the machine type when the host names one), the ``seed`` (the call's own
  ``params.seed``, None when it names none), ``params`` and ``params_sha256``, every ``inputs`` row ``{name, sha256,
  bytes}``, every ``outputs`` row ``{path, sha256, size_bytes}``, the ``times`` (driver start, op start and end, driver
  end, wall seconds), ``exit_code`` and ``error``.
- ``events.jsonl``: step events, one JSON object a line, ``{t_s, frame, kind, subject, data}``. ``t_s`` counts seconds
  from the driver's start (a frame-clock op may count its own clock instead, and says so in ``data``); ``frame`` is
  the frame it belongs to or None. The worker writes its own steps (``inputs.placed``, ``op.started``, ``op.exited``,
  ``outputs.filed``, ``call.failed``); an op adds its own (a contact, a cue onset, a lane measured) by writing
  ``events.jsonl`` into its ``op/`` folder (``RENDER_OP_RUN``), each line checked here, at most ``EVENTS_MAX``.
- ``metrics.json``: a ``studio.report.v1`` envelope (``studio/canon.py``: each check ``measured`` as pass or fail with
  its value and limit, ``not_applicable`` with a reason, or ``not_measured``, which is always a fail) plus ``op`` and
  ``score``, a number from 0 to 1 or None. A ``measure.*`` op writes it (``out/metrics.json`` and its ``op/`` copy);
  any other op that writes none gets the worker's own: one blocker, the op's exit, and no score.

The score is never typed: ``score_of`` computes it from the checks, 0 when a blocker failed, so a report cannot claim a
score its own checks deny, and ``metrics_problems`` recomputes it.

Where the record lives: the worker writes the three files into the call's own ``run/record/`` folder on the machine
and a bounded copy into ``result.json`` as ``run_record`` (``bounded``): the whole ``run.json``, the whole
``metrics.json`` and the first ``EVENTS_INLINE`` events with the count and the sha256 of the whole ``events.jsonl``.
A gateway that reads ``result.json`` keeps it; one that predates the key ignores it.

Standard library only: the worker, ``tool_run.py`` (by path) and the studio kit import it.
"""
from __future__ import annotations

import hashlib
import json
import math
import platform
from typing import Any, Iterable, Mapping, Sequence

RUN_SCHEMA = "render.run.v1"
REPORT_SCHEMA = "studio.report.v1"
#: The three files, in the order a reader wants them.
RECORD_FILES = ("run.json", "events.jsonl", "metrics.json")
#: The most events one call's ``events.jsonl`` keeps (an op's own lines past it are counted, not kept).
EVENTS_MAX = 10000
#: The events ``result.json`` carries inline; the rest stay in the machine's file, named by its sha256.
EVENTS_INLINE = 200
#: The longest event line, in characters, and the most bytes the inline copy may take in ``result.json``.
EVENT_LINE_MAX = 4000
INLINE_MAX_BYTES = 48 * 1024
#: The step events the worker itself writes.
WORKER_EVENTS = ("inputs.placed", "op.started", "op.exited", "outputs.filed", "call.failed")
CHECK_KINDS = ("blocker", "warning")
CHECK_STATUSES = ("pass", "fail", "not_applicable")
NOT_MEASURED = "not_measured"
_HEX = set("0123456789abcdef")


def is_sha256(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 64 and set(value) <= _HEX


def canonical(doc: Any) -> bytes:
    """Sorted keys, no spaces, UTF-8: the bytes every digest here reads (``studio/canon.canonical``)."""
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(doc: Any) -> str:
    return hashlib.sha256(canonical(doc)).hexdigest()


# -- run.json ----------------------------------------------------------------------------------------------------------

def seed_of(params: Mapping[str, Any]) -> int | None:
    """The call's seed: its own ``params.seed`` when it is a whole number, else None (the op draws none, or draws
    from a fixed seed of its own that its version pins)."""
    seed = params.get("seed") if isinstance(params, Mapping) else None
    return seed if isinstance(seed, int) and not isinstance(seed, bool) else None


def image_of(image: Any) -> dict[str, Any] | None:
    """What ``run.json`` says of the image: its name, flavour and the digest of its whole ``IMAGE.json`` record."""
    if not isinstance(image, Mapping):
        return None
    return {"name": image.get("name") or image.get("image"), "flavour": image.get("flavour"),
            "built_at": image.get("built_at"), "record_sha256": digest(dict(image))}


def engine_of(op: str, family: str | None, image: Any) -> dict[str, Any]:
    """The engine: the op's family, and the image's own row for the tool of that name when its record carries one
    (``IMAGE.json`` ``tools``: ``{name: {version, ...}}`` or ``{name: path}``)."""
    name = family or op.split(".")[0]
    version = None
    tools = image.get("tools") if isinstance(image, Mapping) else None
    if isinstance(tools, Mapping):
        for key in (name, op.split(".")[0]):
            row = tools.get(key)
            if isinstance(row, Mapping) and isinstance(row.get("version"), str):
                version = row["version"]
                break
    return {"name": name, "version": version}


def machine_of(cls: str | None = None, cpu: str | None = None, machine_type: str | None = None) -> dict[str, Any]:
    return {"class": cls, "type": machine_type, "cpu": cpu, "arch": platform.machine() or None}


#: What a tier's placement says of the image beyond its name, copied into the run record's ``call.image``.
PLACED_IMAGE_FIELDS = ("recipe_sha256", "tools_sha256", "apt_sha256", "code_sha256")


def placed(copy: Mapping[str, Any] | None, place: Mapping[str, Any] | None) -> Mapping[str, Any] | None:
    """A result's run record copy with the machine the tier placed the call on: the kind as the machine's class, its
    type and the image it booted by name. A worker sees neither on a Google machine (its user reads no metadata, and
    the GPU image keeps the CPU recipe's ``IMAGE.json``), so the tier that made the machine says them; the worker's
    own facts (CPU, arch, the image record's digest) stay. A big Azure VM also names its image's recipe and tools and
    the code it ran (``PLACED_IMAGE_FIELDS``), so every run says which pair it ran. Unchanged without a placement."""
    if not isinstance(copy, Mapping) or not isinstance(copy.get("call"), Mapping) or not isinstance(place, Mapping):
        return copy
    call = dict(copy["call"])
    call["machine"] = {**dict(call.get("machine") or {}), "class": place.get("kind"), "type": place.get("type")}
    if place.get("image"):
        call["image"] = {**dict(call.get("image") or {}), "name": place["image"]}
    named = {key: place[key] for key in PLACED_IMAGE_FIELDS if place.get(key)}
    if named:   # a big Azure VM: its image's recipe and tools, and the sandbox image's code it fetched (tiers/azure_vm.py)
        call["image"] = {**dict(call.get("image") or {}), **named}
    return {**dict(copy), "call": call}


def run_doc(*, call_id: str, attempt: int | None, op: str, op_version: int | None, family: str | None,
            params: Mapping[str, Any], inputs: Iterable[Mapping[str, Any]], outputs: Iterable[Mapping[str, Any]],
            image: Any, machine: Mapping[str, Any], times: Mapping[str, Any], exit_code: int | None,
            error: Mapping[str, Any] | None = None, session_id: str | None = None,
            licence: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """A ``render.run.v1`` document. ``inputs`` rows carry ``{name, sha256, bytes?}`` (links are dropped: a record
    names bytes, never where they were), ``outputs`` rows ``{path, sha256, size_bytes}``."""
    params = dict(params or {})
    return {
        "schema": RUN_SCHEMA, "call_id": call_id, "attempt": attempt, "session_id": session_id,
        "op": op, "op_version": op_version, "engine": engine_of(op, family, image), "image": image_of(image),
        "machine": dict(machine), "seed": seed_of(params), "params": params, "params_sha256": digest(params),
        "inputs": sorted(({"name": i["name"], "sha256": i["sha256"],
                           **({"bytes": int(i["bytes"])} if isinstance(i.get("bytes"), int) else {})}
                          for i in inputs), key=lambda r: r["name"]),
        "outputs": sorted(({"path": o["path"], "sha256": o["sha256"], "size_bytes": o.get("size_bytes")}
                           for o in outputs), key=lambda r: r["path"]),
        "times": dict(times), "exit_code": exit_code, "error": dict(error) if error else None,
        "licence": dict(licence) if licence else None,
    }


def run_problems(doc: Any) -> list[str]:
    """What is wrong with a ``render.run.v1`` document, one sentence each; empty when it is whole."""
    if not isinstance(doc, Mapping):
        return ["run.json is an object"]
    found = []
    if doc.get("schema") != RUN_SCHEMA:
        found.append(f"schema is {RUN_SCHEMA}")
    for key in ("call_id", "op"):
        if not isinstance(doc.get(key), str) or not doc[key]:
            found.append(f"{key} is a non-empty string")
    if not isinstance(doc.get("params"), Mapping) or doc.get("params_sha256") != digest(dict(doc.get("params") or {})):
        found.append("params_sha256 is the digest of params")
    for key, name_key in (("inputs", "name"), ("outputs", "path")):
        rows = doc.get(key)
        if not isinstance(rows, list) or not all(isinstance(r, Mapping) and isinstance(r.get(name_key), str)
                                                 and is_sha256(r.get("sha256")) for r in rows):
            found.append(f"{key} lists {{{name_key}, sha256}} rows")
    if not isinstance(doc.get("times"), Mapping):
        found.append("times is an object")
    return found


# -- events.jsonl ------------------------------------------------------------------------------------------------------

def event(t_s: float, kind: str, subject: str | None = None, data: Mapping[str, Any] | None = None,
          frame: int | None = None) -> dict[str, Any]:
    return {"t_s": round(float(t_s), 3), "frame": frame, "kind": kind, "subject": subject, "data": dict(data or {})}


def event_problem(row: Any) -> str | None:
    """Why one event row is not ``{t_s, frame, kind, subject, data}``, or None."""
    if not isinstance(row, Mapping) or set(row) - {"t_s", "frame", "kind", "subject", "data"}:
        return "an event is {t_s, frame, kind, subject, data}"
    t = row.get("t_s")
    if not isinstance(t, (int, float)) or isinstance(t, bool) or not math.isfinite(t):
        return "t_s is a finite number"
    frame = row.get("frame")
    if frame is not None and (not isinstance(frame, int) or isinstance(frame, bool) or frame < 0):
        return "frame is a whole number of at least 0, or null"
    if not isinstance(row.get("kind"), str) or not row["kind"] or len(row["kind"]) > 64:
        return "kind is a name of 1 to 64 characters"
    if row.get("subject") is not None and not isinstance(row.get("subject"), str):
        return "subject is a string or null"
    if not isinstance(row.get("data", {}), Mapping):
        return "data is an object"
    return None


def read_events(text: str, limit: int = EVENTS_MAX) -> tuple[list[dict[str, Any]], list[str], int]:
    """An op's ``events.jsonl``: the valid rows kept (at most ``limit``), one problem per refused line, and how many
    valid rows were past the limit. A refused line is reported, never silently kept."""
    kept: list[dict[str, Any]] = []
    problems: list[str] = []
    over = 0
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        if len(line) > EVENT_LINE_MAX:
            problems.append(f"line {number}: longer than {EVENT_LINE_MAX} characters")
            continue
        try:
            row = json.loads(line)
        except ValueError:
            problems.append(f"line {number}: not JSON")
            continue
        why = event_problem(row)
        if why:
            problems.append(f"line {number}: {why}")
        elif len(kept) < limit:
            kept.append({"t_s": row["t_s"], "frame": row.get("frame"), "kind": row["kind"],
                         "subject": row.get("subject"), "data": dict(row.get("data") or {})})
        else:
            over += 1
    return kept, problems, over


def events_text(rows: Sequence[Mapping[str, Any]]) -> str:
    return "".join(json.dumps(dict(r), sort_keys=True, separators=(",", ":")) + "\n" for r in rows)


# -- metrics.json ------------------------------------------------------------------------------------------------------

def check(id: str, kind: str, status: str, value: Any, limit: Any, *, tool: str, where: Sequence[Mapping] = (),
          reason: str | None = None) -> dict[str, Any]:
    """One ``studio.report.v1`` check (``studio/canon.check``): ``where`` spans are ``{t0, t1, ...}``; a frame-indexed
    one adds ``frame``."""
    row = {"id": id, "kind": kind, "status": status, "value": value, "limit": limit,
           "where": [dict(w) for w in where], "tool": tool}
    if reason is not None:
        row["reason"] = reason
    return row


def not_measured(id: str, kind: str, limit: Any, *, tool: str, reason: str) -> dict[str, Any]:
    """A lane whose tool was missing or raised: a fail, so a blocker never passes unmeasured."""
    return check(id, kind, "fail", NOT_MEASURED, limit, tool=tool, reason=reason)


def blockers_failed(checks: Iterable[Mapping[str, Any]]) -> list[str]:
    return [c["id"] for c in checks if c.get("kind") == "blocker" and c.get("status") == "fail"]


def score_of(checks: Sequence[Mapping[str, Any]], quality: Mapping[str, float] | None = None) -> float | None:
    """The score: 0 when any blocker failed; otherwise the mean of each measured lane's ``quality`` (0 to 1, how far
    inside its limit it sits; a lane named in no ``quality`` counts 1), rounded to 4 places. None when nothing was
    measured (no check, or only ``not_applicable`` ones): an unmeasured call has no score, never a full one."""
    if blockers_failed(checks):
        return 0.0
    measured = [c for c in checks if c.get("status") in ("pass", "fail") and c.get("value") != NOT_MEASURED]
    if not measured:
        return None
    quality = quality or {}
    values = [min(1.0, max(0.0, float(quality.get(c["id"], 1.0)))) if c.get("status") == "pass" else 0.0
              for c in measured]
    return round(sum(values) / len(values), 4)


def metrics_doc(op: str, *, inputs: Mapping[str, str], thresholds: Mapping[str, Any],
                checks: Sequence[Mapping[str, Any]], code_digest: str, quality: Mapping[str, float] | None = None,
                kind: str | None = None, extra: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """``metrics.json``: a ``studio.report.v1`` envelope of ``kind`` (the op by default) with ``op``, ``score`` and
    ``quality`` (each lane's 0-to-1 margin the score averaged), plus any op-specific ``extra`` keys."""
    failed = blockers_failed(checks)
    doc = {"schema": REPORT_SCHEMA, "kind": kind or op, "op": op, "inputs": dict(inputs), "code_digest": code_digest,
           "thresholds": dict(thresholds), "thresholds_sha256": digest(dict(thresholds)),
           "checks": [dict(c) for c in checks], "blockers_failed": failed, "warnings_raised":
           [{"id": c["id"]} for c in checks if c.get("kind") == "warning" and c.get("status") == "fail"],
           "verdict": "fail" if failed else "pass", "quality": {k: round(float(v), 4) for k, v in (quality or {}).items()},
           "score": score_of(checks, quality)}
    for key, value in (extra or {}).items():
        doc.setdefault(key, value)
    return doc


def exit_metrics(op: str, exit_code: int | None, error: Mapping[str, Any] | None, inputs: Mapping[str, str],
                 code_digest: str) -> dict[str, Any]:
    """The worker's own ``metrics.json`` for an op that wrote none: one blocker, the op's exit, and no score (an exit
    is not a measure of the work)."""
    ok = exit_code == 0 and not error
    row = check("exit", "blocker", "pass" if ok else "fail", exit_code, 0, tool="render_worker",
                reason=None if ok else (error or {}).get("code") or "the op exited non-zero")
    doc = metrics_doc(op, inputs=inputs, thresholds={}, checks=[row], code_digest=code_digest, kind="exit")
    doc["score"] = None if ok else 0.0
    return doc


def metrics_problems(doc: Any) -> list[str]:
    """What is wrong with a ``metrics.json``: the envelope's rules (``studio/canon.validate_report``'s, repeated here so
    the worker needs no kit), and a ``score`` that its checks deny."""
    if not isinstance(doc, Mapping):
        return ["metrics.json is an object"]
    found = []
    if doc.get("schema") != REPORT_SCHEMA:
        found.append(f"schema is {REPORT_SCHEMA}")
    if not isinstance(doc.get("inputs"), Mapping) or not all(is_sha256(v) for v in doc["inputs"].values()):
        found.append("inputs maps each name to a sha256")
    if not isinstance(doc.get("thresholds"), Mapping) or doc.get("thresholds_sha256") != digest(dict(doc["thresholds"])):
        found.append("thresholds_sha256 is the digest of thresholds")
    checks = doc.get("checks")
    if not isinstance(checks, list) or not all(isinstance(c, Mapping) for c in checks):
        return [*found, "checks is a list of objects"]
    for i, c in enumerate(checks):
        if c.get("kind") not in CHECK_KINDS or c.get("status") not in CHECK_STATUSES or "value" not in c:
            found.append(f"checks[{i}] is {{id, kind, status, value, limit, where, tool}}")
        if c.get("status") == "not_applicable" and not c.get("reason"):
            found.append(f"checks[{i}] is not_applicable without a reason")
        if c.get("value") == NOT_MEASURED and c.get("status") != "fail":
            found.append(f"checks[{i}] is not measured, so it fails")
    failed = blockers_failed(checks)
    if doc.get("blockers_failed") != failed or doc.get("verdict") != ("fail" if failed else "pass"):
        found.append("blockers_failed and verdict follow from the checks")
    score = doc.get("score")
    if score is not None and (not isinstance(score, (int, float)) or isinstance(score, bool) or not 0 <= score <= 1):
        found.append("score is a number from 0 to 1, or null")
    elif failed and score not in (0, 0.0):
        found.append("a report with a failed blocker scores 0")
    return found


# -- the copy in result.json -------------------------------------------------------------------------------------------

def bounded(run: Mapping[str, Any], events: Sequence[Mapping[str, Any]], metrics: Mapping[str, Any]) -> dict[str, Any]:
    """``result.json``'s ``run_record``: the whole ``run.json`` (as ``call``) and metrics, and the head of the events with the count and
    sha256 of the whole file, cut until it fits ``INLINE_MAX_BYTES`` (then metrics' checks go, named by its digest)."""
    whole = events_text(events).encode()
    head = list(events[:EVENTS_INLINE])
    doc = {"call": dict(run), "metrics": dict(metrics),
           "events": {"count": len(events), "sha256": hashlib.sha256(whole).hexdigest(), "head": head}}
    while len(canonical(doc)) > INLINE_MAX_BYTES and doc["events"]["head"]:
        doc["events"]["head"] = doc["events"]["head"][: len(doc["events"]["head"]) // 2]
    if len(canonical(doc)) > INLINE_MAX_BYTES:
        doc["metrics"] = {k: v for k, v in metrics.items() if k != "checks"} | {"checks_sha256": digest(metrics.get("checks"))}
    if len(canonical(doc)) > INLINE_MAX_BYTES:
        doc["call"] = {k: v for k, v in run.items() if k not in ("params",)}
    return doc
