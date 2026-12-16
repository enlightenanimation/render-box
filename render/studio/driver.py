"""The pipeline driver: decides which stages must run, runs them through their gates, and signs every gate.
Driver side only; it calls no model and no engine op itself.

A graph (``studio.graph.v1``) lists stages, each with the stages it needs, its input and code paths, its params and
a gate. ``plan`` says why each stage must run; a stage absent from the plan is reused. ``run`` runs every planned
stage whose needs have passed, at most ``max_parallel`` at once, through two callbacks the orchestrator supplies:

- ``run_stage(spec, ctx) -> {outputs, receipts, verdict, remaining_defects?}`` does the stage's work (``ctx``
  carries the key, the attempt, the fix notes and the targets) and says what it made of it: ``done``, ``partial``
  (it lists the defects left, and a passing gate then waits for a person), or ``needs_input``, ``refused`` or
  ``failed``, which escalate without a gate;
- ``run_gate(spec, record) -> {evidence, receipts, numbers, votes, verdict, fix, report_bytes, human?,
  voter_models?}`` judges one stage record: numbers first (``report_bytes`` are the bytes of ``numbers.report``,
  which the driver re-reads and re-derives), then the reduced votes.

A failed gate reruns only its stage, up to ``retries`` times with the gate's fix note. Then the work bounces to
``fix.earliest_stage``, which must be an ancestor: the note is appended to that stage's ``params.fix_notes``, so its
key changes and everything below it reruns. The bounced graph is kept at ``pipeline/graph.json``, and every later
``plan`` and ``run`` reads its notes back into the orchestrator's graph. Two bounces, two ``no_majority`` reductions in
a row, a fix that points nowhere upstream, a gate waiting for a person's approval, or an error raised while a stage
runs escalate that branch and stop it. Once that person approves, the next ``run`` judges the waiting record again
without redoing it.

Every stage names ``gate.targets``, its targets file, which must exist before the first attempt and is keyed as an
input (see ``records``). A passing check that covered too little of its subject escalates.

No repeat: each gate round's history row keeps the digest of its fix's CHANGE line, its cause, its criterion and the
vote score. A fix proposing a change already tried escalates at once; the same criterion failing again, or a vote
score that gained less than ``LOOP_RULES['min_gain']`` on the round before, bounces at once instead of spending the
retries left. Either way ``pipeline/diagnosis/<stage>.md`` records why. A ``crash`` fix counts apart.
"""
from __future__ import annotations

import copy
import json
import re
import statistics
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from typing import Any

from .canon import Problem, problem, sha256_bytes
from .records import (STAGE_VERDICTS, Keyring, encode_for_world, gate_passes, human_approval_missing, low_coverage,
                      make_gate_record, make_stage_record, record_digest, report_problems, sign, stage_key,
                      validate_gate, verify)
from .store import Conflict, LostRace, Store

GRAPH_SCHEMA = "studio.graph.v1"
GRAPH_PATH = "pipeline/graph.json"
GATE_KINDS = ("checks", "vote", "lock")
#: Why ``plan`` says a stage must run.
REASONS = ("new", "key_changed", "upstream_changed", "gate_missing", "gate_failed", "gate_unsigned", "forced")
_STAGE_ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
_WRITE_TRIES = 3
#: The loop's no-repeat limits: a fail whose vote score gained less than this on the round before stops retrying.
LOOP_RULES: dict[str, Any] = {"min_gain": 0.5}

RunStage = Callable[[Mapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]
RunGate = Callable[[Mapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]


class PlanError(ValueError):
    """The graph cannot be planned: the message names every problem."""


class MissingInput(LookupError):
    """An input or code path the stage names is not in the store (and, for code, not in the given digests)."""


@dataclass
class RunReport:
    """What one ``run`` did. ``escalated`` rows carry the last vote table for the person deciding."""

    ran: list[str] = field(default_factory=list)
    reused: list[str] = field(default_factory=list)
    blocked: list[str] = field(default_factory=list)
    escalated: list[dict[str, Any]] = field(default_factory=list)
    verifications: list[dict[str, Any]] = field(default_factory=list)
    attempts: dict[str, int] = field(default_factory=dict)
    bounces: list[dict[str, Any]] = field(default_factory=list)


def stage_path(stage: str) -> str:
    """Where a stage's record lives in the store."""
    return f"pipeline/stages/{stage}.json"


def gate_path(stage: str) -> str:
    """Where a stage's gate record lives in the store."""
    return f"pipeline/gates/{stage}.json"


def diagnosis_path(stage: str) -> str:
    """Where the driver writes why it stopped retrying a stage."""
    return f"pipeline/diagnosis/{stage}.md"


def _input_paths(spec: Mapping[str, Any]) -> list[str]:
    """The paths a stage's key reads as inputs: its own, then its targets file."""
    return [*spec.get("inputs", []), spec["gate"]["targets"]]


# -- the graph -------------------------------------------------------------------------------------------------------

def _stage_problems(spec: Any, where: str) -> list[Problem]:
    """Problems of one stage of a graph, its needs aside. Input and code paths stay inside the store."""
    if not isinstance(spec, Mapping):
        return [problem("stage", "a stage is an object", where)]
    found: list[Problem] = []
    if not isinstance(spec.get("id"), str) or not _STAGE_ID.fullmatch(spec["id"]):
        found.append(problem("stage_id", "id is 1-64 of [a-z0-9_-], starting with a letter or digit", f"{where}.id"))
    for name in ("needs", "inputs", "code"):
        if not isinstance(spec.get(name, []), list) or not all(isinstance(v, str) for v in spec.get(name, [])):
            found.append(problem("stage", f"{name} is a list of strings", f"{where}.{name}"))
        elif name != "needs" and any(_leaves_store(v) for v in spec.get(name, [])):
            found.append(problem("path", f"{name} paths are relative, with no '..' segment", f"{where}.{name}"))
    if not isinstance(spec.get("params", {}), Mapping):
        found.append(problem("stage", "params is an object", f"{where}.params"))
    gate = spec.get("gate")
    if not isinstance(gate, Mapping) or gate.get("kind") not in GATE_KINDS:
        found.append(problem("gate", f"gate.kind is one of {GATE_KINDS}", f"{where}.gate"))
    elif not isinstance(gate.get("targets"), str) or not gate["targets"] or _leaves_store(gate["targets"]):
        found.append(problem("targets", "gate.targets is the relative path of the stage's targets file",
                             f"{where}.gate.targets"))
    retries = spec.get("retries", 0)
    if not isinstance(retries, int) or isinstance(retries, bool) or retries < 0:
        found.append(problem("stage", "retries is a whole number", f"{where}.retries"))
    return found


def _leaves_store(path: str) -> bool:
    """True for a path that is absolute or climbs out with ``..``, which no store will read."""
    return path.startswith("/") or ".." in path.split("/")


def validate_graph(graph: Any) -> list[Problem]:
    """Problems of a ``studio.graph.v1``: shapes, unique ids, needs that exist, and no cycle."""
    if not isinstance(graph, Mapping) or graph.get("schema") != GRAPH_SCHEMA:
        return [problem("schema", f"a graph is a {GRAPH_SCHEMA} object", "schema")]
    stages = graph.get("stages")
    if not isinstance(stages, list) or not stages:
        return [problem("graph", "stages is a non-empty list", "stages")]
    found = [p for i, s in enumerate(stages) for p in _stage_problems(s, f"stages[{i}]")]
    if found:
        return found
    ids = [s["id"] for s in stages]
    found += [problem("stage_id", f"stage {i} is listed twice", "stages") for i in sorted({i for i in ids
                                                                                          if ids.count(i) > 1})]
    for s in stages:
        found += [problem("needs", f"{s['id']} needs unknown stage {n}", s["id"]) for n in s.get("needs", [])
                  if n not in ids]
    if not found and len(order(graph)) != len(ids):
        found.append(problem("cycle", "the needs form a cycle", "stages"))
    return found


def _stages(graph: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    return {s["id"]: s for s in graph["stages"]}


def _with_fix_notes(graph: Mapping[str, Any], stored: Mapping[str, Any] | None) -> dict[str, Any]:
    """A copy of ``graph`` whose stages carry the ``fix_notes`` an earlier bounce stored in ``stored`` (the graph at
    ``GRAPH_PATH``). Without this the orchestrator's own graph would forget each note, and the bounced stages would
    rerun without it."""
    merged = copy.deepcopy(dict(graph))
    kept = {s.get("id"): s.get("params") for s in (stored or {}).get("stages") or [] if isinstance(s, Mapping)}
    for spec in merged["stages"]:
        params = kept.get(spec["id"])
        if isinstance(params, Mapping) and params.get("fix_notes"):
            spec.setdefault("params", {})["fix_notes"] = list(params["fix_notes"])
    return merged


def _current(graph: Mapping[str, Any], store: Store) -> dict[str, Any]:
    """The graph checked and with its stored fix notes: what ``plan`` and ``run`` work from."""
    problems = validate_graph(graph)
    if problems:
        raise PlanError("; ".join(f"{p['where']}: {p['message']}" for p in problems))
    return _with_fix_notes(graph, _read_json(store, GRAPH_PATH))


def order(graph: Mapping[str, Any]) -> list[str]:
    """The stage ids with every need before the stages needing it, otherwise in listed order. A cycle's stages are
    left out, which is how ``validate_graph`` finds one."""
    stages, placed = _stages(graph), []
    while True:
        ready = [i for i, s in stages.items() if i not in placed and all(n in placed for n in s.get("needs", []))]
        if not ready:
            return placed
        placed.append(ready[0])


def ancestors(graph: Mapping[str, Any], stage: str) -> set[str]:
    """Every stage ``stage`` needs, directly or through others."""
    stages, found, todo = _stages(graph), set(), list(_stages(graph)[stage].get("needs", []))
    while todo:
        need = todo.pop()
        if need not in found:
            found.add(need)
            todo.extend(stages[need].get("needs", []))
    return found


def descendants(graph: Mapping[str, Any], stage: str) -> set[str]:
    """Every stage that needs ``stage``, directly or through others."""
    return {s for s in _stages(graph) if stage in ancestors(graph, s)}


# -- reading the store -----------------------------------------------------------------------------------------------

def _read_json(store: Store, path: str) -> dict[str, Any] | None:
    data = store.read(path)
    return json.loads(data) if data is not None else None


def _refs(store: Store, paths: Iterable[str], known: Mapping[str, str]) -> list[dict[str, Any]]:
    """A ``FileRef`` for each path: its sha256 from ``known`` when listed there, else as the store states it (a world
    answers the sha256 it holds, so no input is downloaded just to hash it)."""
    refs = []
    for path in paths:
        if path in known:
            refs.append({"path": path, "sha256": known[path]})
            continue
        ref = store.file_ref(path)
        if ref is None:
            raise MissingInput(path)
        refs.append(dict(ref))
    return refs


def _upstream(spec: Mapping[str, Any], store: Store) -> dict[str, str] | None:
    """Each need's stored record digest, or None when a need has no record yet."""
    found = {}
    for need in spec.get("needs", []):
        record = _read_json(store, stage_path(need))
        if record is None:
            return None
        found[need] = record_digest(record)
    return found


def _key_now(spec: Mapping[str, Any], store: Store, code: Mapping[str, str], upstream: Mapping[str, str]) -> str:
    """The stage's key from what the store holds now."""
    return stage_key(spec["id"], _refs(store, _input_paths(spec), {}), spec.get("params", {}),
                     _refs(store, spec.get("code", []), code), upstream)


def stage_keys(graph: Mapping[str, Any], store: Store, code: Mapping[str, str] | None = None) -> dict[str, str | None]:
    """Every stage's key as the store stands, None where a need has no record or a path is missing: what
    ``assert_ran`` compares before and after a run."""
    graph = _with_fix_notes(graph, _read_json(store, GRAPH_PATH))
    keys: dict[str, str | None] = {}
    for sid in order(graph):
        spec = _stages(graph)[sid]
        upstream = _upstream(spec, store)
        try:
            keys[sid] = _key_now(spec, store, code or {}, upstream) if upstream is not None else None
        except MissingInput:
            keys[sid] = None
    return keys


# -- planning --------------------------------------------------------------------------------------------------------

def _reason(spec: Mapping[str, Any], store: Store, keyring: Keyring, code: Mapping[str, str],
            verifications: list[dict[str, Any]]) -> str | None:
    """Why one stage must run, its needs all being reusable, or None when it is reused."""
    record = _read_json(store, stage_path(spec["id"]))
    if record is None:
        return "new"
    try:
        key = _key_now(spec, store, code, _upstream(spec, store) or {})
    except MissingInput:
        return "key_changed"
    if key != record.get("key"):
        return "key_changed"
    gate = _read_json(store, gate_path(spec["id"]))
    if gate is None:
        return "gate_missing"
    ok, why = gate_passes(gate, record, keyring)
    verifications.append({"gate": spec["id"], "kid": gate.get("kid"), "ok": why != "unsigned"})
    if ok:
        return None
    return "gate_unsigned" if why == "unsigned" else "gate_failed"


def _plan(graph: Mapping[str, Any], store: Store, keyring: Keyring, code: Mapping[str, str],
          force: Iterable[str], verifications: list[dict[str, Any]]) -> dict[str, str]:
    """``plan`` for a graph ``_current`` gave."""
    stages, forced, reasons = _stages(graph), set(force), {}
    for sid in order(graph):
        spec = stages[sid]
        if sid in forced:
            reasons[sid] = "forced"
        elif _read_json(store, stage_path(sid)) is not None and any(n in reasons for n in spec.get("needs", [])):
            reasons[sid] = "upstream_changed"
        else:
            why = _reason(spec, store, keyring, code, verifications)
            if why is not None:
                reasons[sid] = why
    return reasons


def plan(graph: Mapping[str, Any], store: Store, keyring: Keyring, code: Mapping[str, str] | None = None, *,
         force: Iterable[str] = ()) -> dict[str, str]:
    """``{stage: reason}`` for every stage that must run (one of ``REASONS``); a stage left out is reused. ``code``
    maps code paths kept outside the store (the kit's ``studio/<f>`` names) to their sha256."""
    return _plan(_current(graph, store), store, keyring, code or {}, force, [])


# -- running one stage -----------------------------------------------------------------------------------------------

@dataclass
class _Outcome:
    """What one stage's run ended in: ``passed``, ``escalate`` (with a reason) or ``bounce`` (to a stage)."""

    stage: str
    kind: str
    attempts: int
    reason: str = ""
    target: str = ""
    note: str = ""
    votes: Any = None


def _numbers_fault(gate: Mapping[str, Any], result: Mapping[str, Any], record: Mapping[str, Any],
                   targets: Any) -> tuple[str | None, dict[str, Any] | None]:
    """Why the gate's numbers cannot be trusted (None when they can) and the report: the driver re-reads the report
    from the bytes the gate's own receipts made, checks it measured this record's outputs against the frozen
    targets, and re-derives its failed blockers rather than taking the agent's word for them."""
    data = result.get("report_bytes")
    if not isinstance(data, bytes) or sha256_bytes(data) != gate["numbers"]["report"]["sha256"]:
        return "the report bytes are not numbers.report", None
    try:
        report = json.loads(data)
    except ValueError:
        return "numbers.report is not JSON", None
    problems = report_problems(gate, report, record, targets)
    return ("; ".join(p["message"] for p in problems) if problems else None), report


def _judged_gate(spec: Mapping[str, Any], record: Mapping[str, Any], result: Mapping[str, Any], round: int,
                 history: Sequence[Mapping[str, Any]], targets: Any) -> tuple[dict[str, Any], str]:
    """The unsigned gate record for one round and why it did not pass (empty when it did). The verdict is the gate's
    own, except that numbers the driver cannot confirm, or a failed blocker, make it a fail; a pass on a partial
    stage or on a check that covered too little escalates."""
    partial = record.get("verdict") == "partial"
    human = ({**dict(result.get("human") or {}), "required": True} if spec["gate"].get("human") or partial
             else None)
    gate = make_gate_record(spec["id"], approves=record_digest(record), round=round,
                            evidence=result.get("evidence") or [], receipts=result.get("receipts") or [],
                            numbers=result["numbers"], votes=result.get("votes"), verdict=result["verdict"],
                            fix=result.get("fix"), human=human, history=history,
                            voter_models=result.get("voter_models") or [])
    shape = [p for p in validate_gate({**gate, "verdict": "fail"}) if p["code"] != "human_approval"]
    fault, report = ("; ".join(p["message"] for p in shape), None) if shape else _numbers_fault(gate, result, record,
                                                                                             targets)
    if fault:
        gate["verdict"] = "fail"
        return gate, f"numbers_rejected: {fault}"
    if gate["numbers"]["blockers_failed"]:
        gate["verdict"] = "fail"
    if gate["verdict"] != "pass":
        return gate, str(gate["verdict"])
    thin = low_coverage(report or {})
    if thin:
        gate["verdict"] = "escalate"
        return gate, f"low_coverage: {', '.join(thin)}"
    if human_approval_missing(gate):
        gate["verdict"] = "escalate"  # it waits for a person's yes, which only the orchestrator records
        if partial:
            return gate, f"partial: {'; '.join(record.get('remaining_defects') or [])}"
        return gate, "human_approval_missing"
    late = validate_gate(gate)
    if late:
        gate["verdict"] = "fail"
        return gate, "gate_rejected: " + "; ".join(p["message"] for p in late)
    return gate, ""


def change_digest(note: str) -> str:
    """The digest of a fix note's CHANGE line (the whole note when it has none), case and spacing ignored: two
    notes proposing the same change give the same digest whatever their WHERE and PROBLEM lines say."""
    lines = [line for line in note.splitlines() if line.strip().upper().startswith("CHANGE:")]
    text = lines[0].split(":", 1)[1] if lines else note
    return sha256_bytes(" ".join(text.lower().split()).encode())


def _vote_score(gate: Mapping[str, Any]) -> float | None:
    """The median of every cited per-criterion score in the gate's reduced vote, or None without one."""
    reduced = ((gate.get("votes") or {}).get("reduced") or {}) if isinstance(gate.get("votes"), Mapping) else {}
    found = [m for by_cand in (reduced.get("per_criterion") or {}).values() if isinstance(by_cand, Mapping)
             for by_voter in by_cand.values() if isinstance(by_voter, Mapping)
             for m in by_voter.values() if isinstance(m, (int, float)) and not isinstance(m, bool)]
    return float(statistics.median(found)) if found else None


def history_row(gate: Mapping[str, Any]) -> dict[str, Any]:
    """A gate round as its stage's history keeps it: round, verdict, what it approved and its vote score, and for a
    failed round with a fix the digest of its change, its cause and its criterion."""
    row = {"round": gate.get("round"), "verdict": gate.get("verdict"), "approves": gate.get("approves"),
           "score": _vote_score(gate)}
    fix = gate.get("fix")
    if gate.get("verdict") != "pass" and isinstance(fix, Mapping) and isinstance(fix.get("note"), str):
        row.update(change_sha256=change_digest(fix["note"]), cause=fix.get("cause"), criterion=fix.get("criterion"))
    return row


def stalled(row: Mapping[str, Any], earlier: Sequence[Mapping[str, Any]]) -> str | None:
    """Why this failed round must stop retrying, or None: ``repeated_change`` (its fix proposes a change already
    tried), ``same_criterion`` (its criterion failed before) or ``no_gain`` (its vote score gained less than
    ``LOOP_RULES['min_gain']`` on the last scored round). Crash repairs neither count nor are counted."""
    if "change_sha256" not in row or row.get("cause") == "crash":
        return None
    counted = [h for h in earlier if h.get("change_sha256") and h.get("cause") != "crash"]
    if any(h["change_sha256"] == row["change_sha256"] for h in counted):
        return "repeated_change"
    if row.get("criterion") and any(h.get("criterion") == row["criterion"] for h in counted):
        return "same_criterion"
    scored = [h for h in earlier if isinstance(h.get("score"), (int, float))]
    if scored and row.get("score") is not None and row["score"] - scored[-1]["score"] < LOOP_RULES["min_gain"]:
        return "no_gain"
    return None


def diagnosis(stage: str, reason: str, rows: Sequence[Mapping[str, Any]]) -> str:
    """The markdown the driver writes to ``pipeline/diagnosis/<stage>.md`` when it stops retrying a stage."""
    lines = [f"# Diagnosis: {stage}", "", f"Stopped retrying: {reason}.", "",
             "| round | verdict | cause | criterion | score | change |", "|---|---|---|---|---|---|"]
    for h in rows:
        change = str(h.get("change_sha256") or "")[:12]
        lines.append(f"| {h.get('round')} | {h.get('verdict')} | {h.get('cause') or ''} | "
                     f"{h.get('criterion') or ''} | {'' if h.get('score') is None else h['score']} | {change} |")
    return "\n".join(lines) + "\n"


def _no_majority(gate: Mapping[str, Any]) -> bool:
    votes = gate.get("votes") or {}
    return isinstance(votes, Mapping) and (votes.get("reduced") or {}).get("verdict") == "no_majority"


def _write(store: Store, changes: dict[str, bytes], base: int) -> int:
    """Land ``changes`` guarded on the version this stage last read or wrote; a lost race is sent again."""
    for _ in range(_WRITE_TRIES):
        try:
            return store.write(changes, if_version=base)
        except LostRace:
            base = store.version()
    return store.write(changes, if_version=base)


class _StageRun:
    """One stage taken from its first attempt to a pass, an escalation or a bounce. ``resume`` lets it judge a
    record still waiting on its gate (a person's approval) again instead of redoing the work."""

    def __init__(self, spec: Mapping[str, Any], store: Store, keyring: Keyring, code: Mapping[str, str],
                 run_stage: RunStage, run_gate: RunGate, retries: int, resume: bool = True) -> None:
        self.spec, self.store, self.keyring, self.code = spec, store, keyring, code
        self.run_stage, self.run_gate, self.retries, self.resume = run_stage, run_gate, retries, resume
        self.ran = 0

    def _record(self, attempt: int, retry_note: str | None) -> dict[str, Any]:
        """Run the stage's work once and make its record."""
        spec, store = self.spec, self.store
        upstream = _upstream(spec, store) or {}
        inputs = _refs(store, _input_paths(spec), {})
        targets = inputs[-1]
        code = _refs(store, spec.get("code", []), self.code)
        params = spec.get("params", {})
        ctx = {"stage": spec["id"], "key": stage_key(spec["id"], inputs, params, code, upstream),
               "attempt": attempt, "params": params, "inputs": inputs, "code": code, "upstream": upstream,
               "targets": targets, "fix_notes": list(params.get("fix_notes", [])), "retry_note": retry_note}
        done = self.run_stage(spec, ctx)
        verdict = done.get("verdict")
        if verdict not in STAGE_VERDICTS:
            raise ValueError(f"run_stage returned verdict {verdict!r}, not one of {STAGE_VERDICTS}")
        return make_stage_record(spec["id"], inputs=inputs, params=params, code=code, upstream=upstream,
                                 outputs=done.get("outputs") or [], receipts=done.get("receipts") or [],
                                 targets=targets, verdict=verdict,
                                 remaining_defects=done.get("remaining_defects") or [], attempt=attempt)

    def _waiting(self, previous: Mapping[str, Any] | None) -> dict[str, Any] | None:
        """The stored record when its signed gate escalated it under the current key (it waits on a person, who saw
        exactly these outputs), else None."""
        if not self.resume or previous is None or previous.get("verdict") != "escalate":
            return None
        stored = _read_json(self.store, stage_path(self.spec["id"]))
        if stored is None or previous.get("approves") != record_digest(stored) or not verify(previous, self.keyring):
            return None
        try:
            key = _key_now(self.spec, self.store, self.code, _upstream(self.spec, self.store) or {})
        except MissingInput:
            return None
        return stored if stored.get("key") == key else None

    def __call__(self) -> _Outcome:
        """Run the stage. An error it raises escalates this stage alone, so the other branches and the report go on."""
        try:
            return self._through_gate()
        except Exception as error:  # noqa: BLE001 - an orchestrator callback may raise anything
            return _Outcome(self.spec["id"], "escalate", self.ran, reason=f"error: {type(error).__name__}: {error}")

    def _through_gate(self) -> _Outcome:
        """Make records and judge them, round by round, until one passes, escalates or bounces."""
        sid, store = self.spec["id"], self.store
        base = store.version()
        previous = _read_json(store, gate_path(sid))
        history = list(previous.get("history") or []) if previous else []
        if previous:
            history.append(history_row(previous))
        record = self._waiting(previous)
        attempt, streak, note = (record or {}).get("attempt", 0), 0, None
        while True:
            if record is None:
                try:
                    record = self._record(attempt, note)
                except MissingInput as missing:
                    return _Outcome(sid, "escalate", self.ran, reason=f"input_missing: {missing}")
                self.ran += 1
                if record["verdict"] not in ("done", "partial"):  # the stage itself says there is nothing to judge
                    try:
                        _write(store, {stage_path(sid): encode_for_world(record)}, base)
                    except Conflict as conflict:
                        return _Outcome(sid, "escalate", self.ran, reason=f"conflict: {', '.join(conflict.paths)}")
                    defects = "; ".join(record["remaining_defects"])
                    return _Outcome(sid, "escalate", self.ran, reason=f"stage_{record['verdict']}: {defects}")
            targets = _read_json(store, record["targets"]["path"])
            gate, why = _judged_gate(self.spec, record, self.run_gate(self.spec, record), len(history) + 1, history,
                                     targets)
            gate = sign(gate, self.keyring)
            try:
                base = _write(store, {stage_path(sid): encode_for_world(record),
                                      gate_path(sid): encode_for_world(gate)}, base)
            except Conflict as conflict:
                return _Outcome(sid, "escalate", self.ran, reason=f"conflict: {', '.join(conflict.paths)}")
            row = history_row(gate)
            earlier, history = history, [*history, row]
            if not why:
                return _Outcome(sid, "passed", self.ran)
            if gate["verdict"] == "escalate":
                return _Outcome(sid, "escalate", self.ran, reason=why, votes=gate.get("votes"))
            streak = streak + 1 if _no_majority(gate) else 0
            if streak >= 2:
                return _Outcome(sid, "escalate", self.ran, reason="no_majority twice", votes=gate.get("votes"))
            if streak == 1:
                continue  # an undecided vote asks the voters again on the same record
            fix = gate.get("fix") or {}
            stop = stalled(row, earlier)
            if stop:
                try:
                    base = _write(store, {diagnosis_path(sid): diagnosis(sid, f"{stop} after {why}", history).encode()},
                                  base)
                except Conflict as conflict:
                    return _Outcome(sid, "escalate", self.ran, reason=f"conflict: {', '.join(conflict.paths)}")
                if stop == "repeated_change" or not fix.get("earliest_stage"):
                    return _Outcome(sid, "escalate", self.ran, reason=f"{stop}: {why}", votes=gate.get("votes"))
                return _Outcome(sid, "bounce", self.ran, target=fix["earliest_stage"],
                                note=str(fix.get("note") or why), votes=gate.get("votes"))
            if attempt < self.retries:
                attempt, note, record = attempt + 1, fix.get("note") or why, None
                continue
            if not fix.get("earliest_stage"):
                return _Outcome(sid, "escalate", self.ran, reason=f"retries exhausted: {why}", votes=gate.get("votes"))
            return _Outcome(sid, "bounce", self.ran, target=fix["earliest_stage"], note=str(fix.get("note") or why),
                            votes=gate.get("votes"))


# -- running the graph -----------------------------------------------------------------------------------------------

def run(graph: Mapping[str, Any], store: Store, keyring: Keyring, *, run_stage: RunStage, run_gate: RunGate,
        code: Mapping[str, str] | None = None, force: Iterable[str] = (), max_retries: int = 2,
        max_bounces: int = 2, max_parallel: int = 8) -> RunReport:
    """Run every stage ``plan`` names, each once its needs have passed, at most ``max_parallel`` at once (the jobs a
    workspace keeps in flight). Records and the signed gate are written together after every gate round."""
    graph = _current(graph, store)
    report, code = RunReport(), dict(code or {})
    reasons = _plan(graph, store, keyring, code, force, report.verifications)
    stages, ids = _stages(graph), order(graph)
    passed = {s for s in ids if s not in reasons}
    report.reused = [s for s in ids if s in passed]
    waiting, stopped = {s for s in ids if s in reasons}, set()
    generation = dict.fromkeys(ids, 0)
    bounces = dict.fromkeys(ids, 0)
    running: dict[Future[_Outcome], tuple[str, int]] = {}

    def escalate(outcome: _Outcome, reason: str) -> None:
        waiting.discard(outcome.stage)
        stopped.add(outcome.stage)
        report.escalated.append({"stage": outcome.stage, "reason": reason, "votes": outcome.votes})

    def bounce(outcome: _Outcome) -> None:
        sid, target = outcome.stage, outcome.target
        if target not in ancestors(graph, sid):
            return escalate(outcome, f"fix points at {target}, not a stage upstream of {sid}")
        if bounces[sid] >= max_bounces:
            return escalate(outcome, f"{max_bounces} bounces did not pass it")
        bounces[sid] += 1
        params = stages[target].setdefault("params", {})
        params["fix_notes"] = [*params.get("fix_notes", []), outcome.note]
        store.write({GRAPH_PATH: encode_for_world(graph)}, if_version=None)
        report.bounces.append({"from": sid, "to": target, "note": outcome.note})
        for s in {target} | descendants(graph, target):
            passed.discard(s)
            waiting.add(s)
            generation[s] += 1

    with ThreadPoolExecutor(max_workers=max_parallel) as pool:
        while True:
            busy = {sid for sid, _ in running.values()}
            for sid in ids:
                if len(running) >= max_parallel:
                    break
                if sid in waiting and sid not in busy and all(n in passed for n in stages[sid].get("needs", [])):
                    retries = int(stages[sid].get("retries", max_retries))
                    task = _StageRun(copy.deepcopy(stages[sid]), store, keyring, code, run_stage, run_gate, retries,
                                     resume=reasons.get(sid) != "forced")
                    running[pool.submit(task)] = (sid, generation[sid])
                    busy.add(sid)
            if not running:
                break
            done, _ = wait(running, return_when=FIRST_COMPLETED)
            for future in done:
                sid, made_in = running.pop(future)
                outcome = future.result()
                report.attempts[sid] = report.attempts.get(sid, 0) + outcome.attempts
                if made_in != generation[sid]:
                    continue  # an upstream bounce made this result stale; the stage is queued again
                if sid not in report.ran:
                    report.ran.append(sid)
                if outcome.kind == "passed":
                    waiting.discard(sid)
                    passed.add(sid)
                elif outcome.kind == "bounce":
                    bounce(outcome)
                else:
                    escalate(outcome, outcome.reason)
    report.blocked = [s for s in ids if s in waiting and s not in stopped]
    return report


def assert_ran(report: RunReport, expected: Iterable[str], keys_before: Mapping[str, str | None],
               keys_after: Mapping[str, str | None]) -> None:
    """Raise ``AssertionError`` naming the stages that ran but were not expected, those expected that did not run,
    and any reused stage whose key changed (it should have rerun)."""
    ran, want = set(report.ran), set(expected)
    faults = []
    if ran - want:
        faults.append(f"ran but not expected: {sorted(ran - want)}")
    if want - ran:
        faults.append(f"expected but did not run: {sorted(want - ran)}")
    changed = sorted(s for s in report.reused if keys_before.get(s) != keys_after.get(s))
    if changed:
        faults.append(f"reused although their keys changed: {changed}")
    if faults:
        raise AssertionError("; ".join(faults))
