"""Stage and gate records, their keys and digests, and the keyring that signs gates. Driver side only.

A stage record (``pipeline/stages/<id>.json``, ``studio.stage.v1``) says what one stage made from what. Its ``key``
digests what decides a rerun: the inputs, the params, the code and the approved record of each upstream stage. A gate
record (``pipeline/gates/<id>.json``, ``studio.gate.v1``) approves one stage record by its ``record_digest``, which
includes the outputs, so a retry that makes new outputs under the same key still reruns everything downstream.

A stage record also names its targets (``pipeline/targets/<id>.json``, ``studio.targets.v1``): the thresholds and the
metrics its gate will hold it to, written before any candidate exists. The targets file is one of the stage's inputs,
so moving a target after seeing the output reruns the stage, and a report measured against other thresholds, or
missing a declared metric, fails the gate. The stage states its own outcome (``verdict``: done, partial, needs_input,
refused or failed) with the defects it knows remain.

Gates are signed with HMAC-SHA256 by the driver. The keyring lives only in the orchestrator: never in a world, an
input or a sandbox. A world's ``actor`` is a label anyone can write, so the signature is what makes a gate the
driver's. Every verification is logged.
"""
from __future__ import annotations

import hmac
import json
import logging
import os
import secrets
import stat
import tempfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .canon import (Problem, canonical, digest, file_ref_problems, is_sha256, problem, validate_report)

#: Mirrored from the engine's world rules (``world.py``), not imported: the driver never imports the engine.
WORLD_MAX_FILES = 2048
INLINE_MAX_BYTES = 262144
STAGE_SCHEMA = "studio.stage.v1"
GATE_SCHEMA = "studio.gate.v1"
KEYRING_SCHEMA = "studio.keyring.v1"
KEYRING_ENV = "STUDIO_KEYRING"
TARGETS_SCHEMA = "studio.targets.v1"
GATE_VERDICTS = ("pass", "fail", "escalate")
#: What a stage says of its own attempt. Only ``done`` and ``partial`` go to the gate; a partial pass escalates.
STAGE_VERDICTS = ("done", "partial", "needs_input", "refused", "failed")
#: Why a fix's change is expected to work. ``crash`` repairs count apart from the no-repeat rule.
FIX_CAUSES = ("contradiction", "backend_ignored", "stale_reference", "missing_tool", "crash")
#: Gate limits the records apply: a passing check that measured less than this share of its subject escalates.
GATE_RULES: dict[str, Any] = {"min_coverage": 0.8}
_RECEIPT_FIELDS = ("op", "op_version", "call_id")

log = logging.getLogger(__name__)


class RecordError(ValueError):
    """A record that cannot be written as asked: too large for a world, or a keyring the rules refuse."""


def now() -> str:
    """The current UTC time as ISO 8601 with seconds, the form every ``made_at`` and ``signed_at`` uses."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# -- keys and digests ------------------------------------------------------------------------------------------------

def _named(refs: Iterable[Mapping[str, Any]]) -> list[dict[str, str]]:
    """``{path, sha256}`` of each file, sorted by path: a link or a size never changes what a file is."""
    return sorted(({"path": r["path"], "sha256": r["sha256"]} for r in refs), key=lambda r: r["path"])


def stage_parts(inputs: Sequence[Mapping[str, Any]], params: Mapping[str, Any], code: Sequence[Mapping[str, Any]],
                upstream: Mapping[str, str]) -> dict[str, Any]:
    """A stage record's ``parts``: everything its key reads. ``upstream`` maps each need to its approved record
    digest; ``params`` enters by its digest so a record stays small however large the params are."""
    return {"inputs": [dict(r) for r in inputs], "params_sha256": digest(dict(params)),
            "code": [dict(r) for r in code], "upstream": dict(upstream)}


def key_of_parts(stage: str, parts: Mapping[str, Any]) -> str:
    """The key of a stage from its record's ``parts``, so a reader can check a stored key without the params."""
    return digest({"stage": stage, "inputs": _named(parts["inputs"]), "params_sha256": parts["params_sha256"],
                   "code": _named(parts["code"]), "upstream": dict(parts["upstream"])})


def stage_key(stage: str, inputs: Sequence[Mapping[str, Any]], params: Mapping[str, Any],
              code: Sequence[Mapping[str, Any]], upstream: Mapping[str, str]) -> str:
    """The key deciding a rerun: a stage reruns exactly when this changes or its gate does not pass."""
    return key_of_parts(stage, stage_parts(inputs, params, code, upstream))


def record_digest(record: Mapping[str, Any]) -> str:
    """The digest a gate approves: the whole stage record, outputs and attempt included, without ``made_at``."""
    return digest({k: v for k, v in record.items() if k != "made_at"})


# -- stage records ---------------------------------------------------------------------------------------------------

def make_stage_record(stage: str, *, inputs: Sequence[Mapping[str, Any]], params: Mapping[str, Any],
                      code: Sequence[Mapping[str, Any]], upstream: Mapping[str, str],
                      outputs: Sequence[Mapping[str, Any]], receipts: Sequence[Mapping[str, Any]],
                      targets: Mapping[str, Any], verdict: str = "done", remaining_defects: Sequence[str] = (),
                      attempt: int = 0, made_at: str | None = None) -> dict[str, Any]:
    """A ``studio.stage.v1`` record of one attempt of ``stage``. ``targets`` is the ``FileRef`` of its targets file,
    which must also be one of ``inputs`` so that it enters the key."""
    parts = stage_parts(inputs, params, code, upstream)
    return {"schema": STAGE_SCHEMA, "stage": stage, "key": key_of_parts(stage, parts), "parts": parts,
            "targets": {"path": targets["path"], "sha256": targets["sha256"]},
            "outputs": [dict(r) for r in outputs], "receipts": [dict(r) for r in receipts],
            "verdict": verdict, "remaining_defects": [str(d) for d in remaining_defects], "attempt": attempt,
            "made_at": made_at or now()}


def targets_problems(doc: Any, stage: str | None = None) -> list[Problem]:
    """Problems of a ``studio.targets.v1`` file: ``{schema, stage, thresholds:{...}, metrics:[check ids],
    expected?:{...}}``, with at least one threshold and one metric."""
    if not isinstance(doc, Mapping) or doc.get("schema") != TARGETS_SCHEMA:
        return [problem("targets", f"targets are a {TARGETS_SCHEMA} object", "targets")]
    found: list[Problem] = []
    if not isinstance(doc.get("stage"), str) or (stage is not None and doc["stage"] != stage):
        found.append(problem("targets", f"targets name their stage{f' ({stage})' if stage else ''}", "targets.stage"))
    if not isinstance(doc.get("thresholds"), Mapping) or not doc["thresholds"]:
        found.append(problem("targets", "thresholds is a non-empty object", "targets.thresholds"))
    metrics = doc.get("metrics")
    if not isinstance(metrics, list) or not metrics or not all(isinstance(m, str) and m for m in metrics):
        found.append(problem("targets", "metrics is a non-empty list of check ids", "targets.metrics"))
    if "expected" in doc and not isinstance(doc["expected"], Mapping):
        found.append(problem("targets", "expected is an object", "targets.expected"))
    return found


def _refs_problems(refs: Any, where: str) -> list[Problem]:
    """Problems of a list of ``FileRef``."""
    if not isinstance(refs, list):
        return [problem("file_ref", "a list of file references", where)]
    return [p for i, r in enumerate(refs) for p in file_ref_problems(r, f"{where}[{i}]")]


def _receipts_problems(receipts: Any, where: str) -> list[Problem]:
    """Problems of a receipts list: each names the op, its version and the call that ran it."""
    if not isinstance(receipts, list):
        return [problem("receipt", "receipts is a list", where)]
    found: list[Problem] = []
    for i, r in enumerate(receipts):
        if not isinstance(r, Mapping) or not all(isinstance(r.get(k), str) and r[k] for k in _RECEIPT_FIELDS):
            found.append(problem("receipt", "a receipt names op, op_version and call_id", f"{where}[{i}]"))
        elif "outputs" in r:
            found.extend(_refs_problems(r["outputs"], f"{where}[{i}].outputs"))
    return found


def _whole(value: Any) -> bool:
    """True for an int that is not a bool and is at least 0."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def validate_stage(doc: Any) -> list[Problem]:
    """Problems of a ``studio.stage.v1`` record, including a stored key that its own parts do not give."""
    if not isinstance(doc, Mapping):
        return [problem("stage", "a stage record is an object", "")]
    found: list[Problem] = []
    if doc.get("schema") != STAGE_SCHEMA:
        found.append(problem("schema", f"schema is {STAGE_SCHEMA}", "schema"))
    if not isinstance(doc.get("stage"), str) or not doc["stage"]:
        found.append(problem("stage", "stage is a non-empty string", "stage"))
    parts = doc.get("parts")
    if not isinstance(parts, Mapping):
        return [*found, problem("parts", "parts is an object", "parts")]
    found += _refs_problems(parts.get("inputs"), "parts.inputs") + _refs_problems(parts.get("code"), "parts.code")
    if not is_sha256(parts.get("params_sha256")):
        found.append(problem("parts", "params_sha256 is a sha256", "parts.params_sha256"))
    upstream = parts.get("upstream")
    if not isinstance(upstream, Mapping) or not all(is_sha256(v) for v in upstream.values()):
        found.append(problem("parts", "upstream maps each need to its record digest", "parts.upstream"))
    found += _refs_problems(doc.get("outputs"), "outputs") + _receipts_problems(doc.get("receipts"), "receipts")
    targets = doc.get("targets")
    found += file_ref_problems(targets, "targets")
    if isinstance(targets, Mapping) and isinstance(parts.get("inputs"), list) and not any(
            isinstance(r, Mapping) and r.get("path") == targets.get("path") and r.get("sha256") == targets.get("sha256")
            for r in parts["inputs"]):
        found.append(problem("targets", "the targets file is one of the stage's inputs, so it enters the key",
                             "targets"))
    verdict, defects = doc.get("verdict"), doc.get("remaining_defects")
    if verdict not in STAGE_VERDICTS:
        found.append(problem("stage_verdict", f"verdict is one of {STAGE_VERDICTS}", "verdict"))
    if not isinstance(defects, list) or not all(isinstance(d, str) and d.strip() for d in defects):
        found.append(problem("stage_verdict", "remaining_defects is a list of descriptions", "remaining_defects"))
    elif (verdict == "done") == bool(defects):
        found.append(problem("stage_verdict", "done lists no remaining defects; any other verdict lists them",
                             "remaining_defects"))
    if not _whole(doc.get("attempt")):
        found.append(problem("stage", "attempt is a whole number", "attempt"))
    if not isinstance(doc.get("made_at"), str):
        found.append(problem("stage", "made_at is a time string", "made_at"))
    if not found and doc.get("key") != key_of_parts(doc["stage"], parts):
        found.append(problem("key", "key is not the digest of the record's own parts", "key"))
    return found


# -- gate records ----------------------------------------------------------------------------------------------------

def make_gate_record(stage: str, *, approves: str, round: int, evidence: Sequence[Mapping[str, Any]],
                     receipts: Sequence[Mapping[str, Any]], numbers: Mapping[str, Any],
                     votes: Mapping[str, Any] | None, verdict: str, fix: Mapping[str, Any] | None = None,
                     human: Mapping[str, Any] | None = None, history: Sequence[Mapping[str, Any]] = (),
                     voter_models: Sequence[Mapping[str, Any]] = ()) -> dict[str, Any]:
    """An unsigned ``studio.gate.v1`` record; ``sign`` adds ``kid``, ``signed_at`` and ``signature``."""
    gate: dict[str, Any] = {
        "schema": GATE_SCHEMA, "stage": stage, "approves": approves, "round": round,
        "evidence": [dict(r) for r in evidence], "evidence_digest": digest(_named(evidence)),
        "receipts": [dict(r) for r in receipts], "numbers": dict(numbers),
        "votes": dict(votes) if votes is not None else None, "verdict": verdict,
        "history": [dict(h) for h in history], "voter_models": [dict(v) for v in voter_models],
    }
    if fix is not None:
        gate["fix"] = dict(fix)
    if human is not None:
        gate["human"] = dict(human)
    return gate


def _numbers_problems(numbers: Any, verdict: Any) -> list[Problem]:
    """Problems of a gate's ``numbers``: a pass with a failed blocker or an unjustified warning is refused."""
    if not isinstance(numbers, Mapping):
        return [problem("numbers", "numbers is {report, blockers_failed, warnings}", "numbers")]
    found = file_ref_problems(numbers.get("report"), "numbers.report")
    failed, warnings = numbers.get("blockers_failed"), numbers.get("warnings")
    if not isinstance(failed, list) or not all(isinstance(b, str) for b in failed):
        found.append(problem("numbers", "blockers_failed is a list of check ids", "numbers.blockers_failed"))
    elif failed and verdict == "pass":
        found.append(problem("blocker_failed", f"a pass with failed blockers {failed}", "numbers.blockers_failed"))
    if not isinstance(warnings, list) or not all(isinstance(w, Mapping) and isinstance(w.get("id"), str)
                                                 for w in warnings):
        found.append(problem("numbers", "warnings is a list of {id, justification}", "numbers.warnings"))
    elif verdict == "pass":
        for i, w in enumerate(warnings):
            if not isinstance(w.get("justification"), str) or not w["justification"].strip():
                found.append(problem("unjustified_warning", f"warning {w['id']} has no justification",
                                     f"numbers.warnings[{i}]"))
    return found


def human_approval_missing(gate: Mapping[str, Any]) -> bool:
    """True when the gate needs a person's approval and carries none. The orchestrator adds ``approved_by`` after
    that person's yes; the driver never does."""
    human = gate.get("human")
    return isinstance(human, Mapping) and bool(human.get("required")) and not human.get("approved_by")


def validate_gate(doc: Any) -> list[Problem]:
    """Problems of a ``studio.gate.v1`` record. Signature fields are checked for shape only; ``verify`` checks them."""
    if not isinstance(doc, Mapping):
        return [problem("gate", "a gate record is an object", "")]
    found: list[Problem] = []
    if doc.get("schema") != GATE_SCHEMA:
        found.append(problem("schema", f"schema is {GATE_SCHEMA}", "schema"))
    if not isinstance(doc.get("stage"), str) or not doc["stage"]:
        found.append(problem("gate", "stage is a non-empty string", "stage"))
    if not is_sha256(doc.get("approves")):
        found.append(problem("gate", "approves is a stage record digest", "approves"))
    if not _whole(doc.get("round")):
        found.append(problem("gate", "round is a whole number", "round"))
    verdict = doc.get("verdict")
    if verdict not in GATE_VERDICTS:
        found.append(problem("verdict", f"verdict is one of {GATE_VERDICTS}", "verdict"))
    found += _refs_problems(doc.get("evidence"), "evidence") + _receipts_problems(doc.get("receipts"), "receipts")
    if isinstance(doc.get("evidence"), list) and doc.get("evidence_digest") != digest(_named(doc["evidence"])):
        found.append(problem("gate", "evidence_digest is not the digest of the evidence", "evidence_digest"))
    found += _numbers_problems(doc.get("numbers"), verdict)
    votes = doc.get("votes")
    if votes is not None and not (isinstance(votes, Mapping) and "plan_sha256" in votes and "reduced" in votes):
        found.append(problem("votes", "votes is null or {plan_sha256, answers, reduced}", "votes"))
    if verdict == "pass" and human_approval_missing(doc):
        found.append(problem("human_approval", "this gate needs a person's approval (human.approved_by)", "human"))
    fix = doc.get("fix")
    if fix is not None and not (isinstance(fix, Mapping) and isinstance(fix.get("earliest_stage"), str)
                                and isinstance(fix.get("note"), str)):
        found.append(problem("fix", "fix names earliest_stage and a note", "fix"))
    elif isinstance(fix, Mapping) and fix.get("cause") is not None and fix["cause"] not in FIX_CAUSES:
        found.append(problem("fix", f"a fix's cause is one of {FIX_CAUSES}", "fix.cause"))
    if not isinstance(doc.get("history"), list) or not isinstance(doc.get("voter_models"), list):
        found.append(problem("gate", "history and voter_models are lists", "history"))
    return found


def report_problems(gate: Mapping[str, Any], report: Any, record: Mapping[str, Any],
                    targets: Any) -> list[Problem]:
    """Problems of a gate's numbers against the report it names, re-read by the driver: the report must come from
    one of the gate's own receipts, be a valid envelope, have measured an output of ``record`` (the stage record the
    gate approves, so an old passing report cannot be replayed for new work), and its recomputed
    ``blockers_failed`` must match.

    ``targets`` is the stage's targets file, frozen before the record was made: the report must apply exactly its
    thresholds (``targets_moved``) and measure every metric it declares (``metric_missing``; a ``not_applicable`` row
    never ran)."""
    numbers = gate["numbers"]
    ref = numbers["report"]
    made = [o for r in gate["receipts"] for o in r.get("outputs") or []]
    if not any(o.get("sha256") == ref["sha256"] for o in made):
        return [problem("report_source", "numbers.report is not an output of the gate's receipts", "numbers.report")]
    found = validate_report(report)
    if found:
        return found
    measured = set(report["inputs"].values())
    if not any(o.get("sha256") in measured for o in record.get("outputs") or []):
        return [problem("report_stale", "numbers.report measured none of this record's outputs", "numbers.report")]
    found += targets_problems(targets, record.get("stage"))
    if found:
        return found
    if report["thresholds_sha256"] != digest(dict(targets["thresholds"])):
        found.append(problem("targets_moved", "the report's thresholds are not the stage's frozen targets",
                             "numbers.report"))
    ran = {c["id"] for c in report["checks"] if c.get("status") in ("pass", "fail")}
    missing = [m for m in targets["metrics"] if m not in ran]
    if missing:
        found.append(problem("metric_missing", f"declared metrics never measured: {', '.join(missing)}",
                             "numbers.report"))
    if report["blockers_failed"] != numbers["blockers_failed"]:
        found.append(problem("blockers_failed", f"the report's failed blockers are {report['blockers_failed']}",
                             "numbers.blockers_failed"))
    if gate.get("verdict") == "pass":
        justified = {w["id"] for w in numbers["warnings"] if str(w.get("justification") or "").strip()}
        for w in report["warnings_raised"]:
            if not w.get("exempted_by") and w["id"] not in justified:
                found.append(problem("unjustified_warning", f"warning {w['id']} is neither exempted nor justified",
                                     "numbers.warnings"))
    return found


def low_coverage(report: Mapping[str, Any]) -> list[str]:
    """The checks that passed while measuring less than ``GATE_RULES['min_coverage']`` of their subject."""
    least = GATE_RULES["min_coverage"]
    return [c["id"] for c in report.get("checks") or [] if isinstance(c, Mapping) and c.get("status") == "pass"
            and isinstance(c.get("coverage"), (int, float)) and c["coverage"] < least]


# -- the keyring and signatures --------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Keyring:
    """The driver's signing keys: ``current`` signs, every listed kid still verifies."""

    current: str
    keys: Mapping[str, bytes]


def keyring_path(arg: str | None, *, refused: Iterable[str | Path] = ()) -> Path:
    """The keyring's path, only from ``--keyring`` (``arg``) or ``STUDIO_KEYRING``. A path inside any ``refused``
    folder (the world mirror) or inside a folder named ``scratch`` is refused: keys never travel with work."""
    raw = arg or os.environ.get(KEYRING_ENV)
    if not raw:
        raise RecordError(f"name the keyring with --keyring or {KEYRING_ENV}")
    path = Path(raw).resolve()
    if "scratch" in path.parent.parts:
        raise RecordError("the keyring may not sit in a scratch folder")
    for root in refused:
        if path.is_relative_to(Path(root).resolve()):
            raise RecordError("the keyring may not sit inside the world mirror")
    return path


def load_keyring(path: str | Path) -> Keyring:
    """The keyring at ``path``, refused when anyone but its owner may read or write it."""
    mode = os.stat(path).st_mode
    if stat.S_IMODE(mode) & 0o077:
        raise RecordError("the keyring is readable by others: chmod 600 it")
    doc = json.loads(Path(path).read_text())
    if doc.get("schema") != KEYRING_SCHEMA or doc.get("current") not in (doc.get("keys") or {}):
        raise RecordError(f"the keyring is not a {KEYRING_SCHEMA} with its current kid listed")
    return Keyring(current=doc["current"], keys={kid: bytes.fromhex(k) for kid, k in doc["keys"].items()})


def rotate(path: str | Path) -> str:
    """Add a fresh 32-byte key to the keyring at ``path`` (made if absent) and make it current; returns its kid.
    Run once per pipeline run: older kids stay so earlier gates still verify. Written owner-only, then renamed."""
    path = Path(path)
    doc = {"schema": KEYRING_SCHEMA, "current": "", "keys": {}}
    if path.exists():
        held = load_keyring(path)
        doc["keys"] = {kid: key.hex() for kid, key in held.keys.items()}
    kid = "k" + secrets.token_hex(6)
    doc["keys"][kid] = secrets.token_bytes(32).hex()
    doc["current"] = kid
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".keyring-")
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(doc, f)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return kid


def _mac(gate: Mapping[str, Any], key: bytes) -> str:
    """HMAC-SHA256 hex over the canonical gate without its signature."""
    return hmac.new(key, canonical({k: v for k, v in gate.items() if k != "signature"}), "sha256").hexdigest()


def sign(gate: Mapping[str, Any], keyring: Keyring) -> dict[str, Any]:
    """A copy of ``gate`` signed with the current key: ``kid`` and ``signed_at`` are set first and are signed too."""
    signed = {k: v for k, v in gate.items() if k != "signature"}
    signed["kid"], signed["signed_at"] = keyring.current, now()
    signed["signature"] = _mac(signed, keyring.keys[keyring.current])
    return signed


def verify(gate: Mapping[str, Any], keyring: Keyring) -> bool:
    """True when ``gate`` carries a signature its kid's key makes. An unknown kid is False. Every call is logged."""
    kid, signature = gate.get("kid"), gate.get("signature")
    key = keyring.keys.get(kid) if isinstance(kid, str) else None
    ok = key is not None and isinstance(signature, str) and hmac.compare_digest(_mac(gate, key), signature)
    log.info("verify gate=%s kid=%s ok=%s", gate.get("stage"), kid, ok)
    return ok


def gate_passes(gate: Mapping[str, Any] | None, record: Mapping[str, Any] | None,
                keyring: Keyring) -> tuple[bool, str]:
    """Whether ``gate`` approves ``record`` now, and why not: ``missing``, ``unsigned`` (no signature, an unknown kid
    or a tampered record), ``wrong_stage``, ``stale`` (it approves another record), its verdict when not ``pass``,
    ``human_approval_missing`` or ``invalid``."""
    if gate is None or record is None:
        return False, "missing"
    if not verify(gate, keyring):
        return False, "unsigned"
    if gate.get("stage") != record.get("stage"):
        return False, "wrong_stage"
    if gate.get("approves") != record_digest(record):
        return False, "stale"
    if gate.get("verdict") != "pass":
        return False, str(gate.get("verdict"))
    if human_approval_missing(gate):
        return False, "human_approval_missing"
    if validate_gate(gate):
        return False, "invalid"
    return True, "pass"


# -- writing to a world ----------------------------------------------------------------------------------------------

def encode_for_world(doc: Any) -> bytes:
    """The bytes a record is written to a world as. Over ``INLINE_MAX_BYTES`` is refused: large evidence goes into
    a record as a ``FileRef`` ``{path, sha256, bytes, url}``, never inline."""
    data = canonical(doc)
    if len(data) > INLINE_MAX_BYTES:
        raise RecordError(f"a record of {len(data)} bytes is over the world's inline limit of {INLINE_MAX_BYTES}; "
                          "name large evidence by {url, sha256, bytes}")
    return data
