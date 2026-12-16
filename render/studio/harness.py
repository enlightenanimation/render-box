"""The harness records: ``render.env.v1`` (a task), ``render.trajectory.v1`` (one rollout of it), their validator and
the computed ``licence.trainable``.

Render Box expansion map, part 1 section 1. An env is one file ``envs/<id>/env.json`` in a world; each rollout is a
fork of that world holding one trajectory. A trajectory names its calls by id (the call record, ``render.result.v2``,
and the worker's run record, ``render.run.v1``, hold hashes, op versions, params and machine time), so cost and
evidence come from records, never typed figures.

Rules this module enforces, each as a ``Problem`` (``canon.problem``):

- an env id ends ``-v<N>``; its references are ``hidden: true`` (a program call never sees one); its verifiers are
  ``measure.*``, ``gate.*`` or ``rule.*`` rows with weights above 0, at least one a blocker;
- an env is admitted only when its gold scores above 0 with no blocker failed and a no-op scores exactly 0
  (``validated``: ``{gold_sha256, gold_score, noop_score}``; ``admit``);
- ``licence.trainable`` is computed (``trainable``): true only when every input, reference, weight and judge row
  allows training. A typed value that differs is a problem; so is a trajectory that claims more than its env allows;
- a trajectory ends ``terminated`` or ``truncated``, exactly one, with a reason; its ``scores.total`` is the
  weighted mean of its verifier scores, 0 when a blocker failed (``total_score``); a rollout with no call scores 0.

Standard library only; travels with the kit like ``canon.py``.
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from .canon import Problem, digest, file_ref_problems, is_sha256, problem

ENV_SCHEMA = "render.env.v1"
TRAJECTORY_SCHEMA = "render.trajectory.v1"
ENV_ID = re.compile(r"[a-z0-9][a-z0-9._-]{0,94}-v[1-9][0-9]{0,4}")
REFERENCE_KINDS = ("image", "frames", "mesh", "audio", "trace", "law", "trajectory", "solution")
DETERMINISM_MODES = ("exact", "tolerance")
#: A verifier is a measure op, a gate, or a rule: a pure function of the rollout's own program bytes that every reader
#: recomputes (inverse.compactness), so it is never typed. Nothing else may score a rollout.
VERIFIER_PREFIXES = ("measure.", "gate.", "rule.")
#: Licences whose terms allow training on the work (SPDX ids, compared without case). ``LicenseRef-own`` marks our own
#: seeded programs and references, ours by construction.
TRAINABLE_SPDX = frozenset(s.lower() for s in (
    "CC0-1.0", "MIT", "MIT-0", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "Zlib", "Unlicense", "0BSD",
    "CC-BY-4.0", "CC-BY-3.0", "MPL-2.0", "PSF-2.0", "OFL-1.1", "BSL-1.0", "LicenseRef-own", "LicenseRef-public-domain"))
#: Weight licence classes that keep a run out of training data whatever else allows (part 2b: NC and academic weights).
UNTRAINABLE_CLASSES = frozenset({"nc", "asl", "academic", "research"})
LICENCE_KINDS = ("input", "reference", "weight", "judge", "program", "output")


# -- licence.trainable -------------------------------------------------------------------------------------------------

def row_trainable(row: Mapping[str, Any]) -> tuple[bool, str]:
    """Whether one licence row allows training, and why not. A judge row, or any row naming
    ``terms_allow_training`` (a model provider's output), is read by those terms; any other row by its SPDX id, with
    a weight's ``class`` able to forbid it."""
    if not isinstance(row, Mapping):
        return False, "a licence row is an object"
    subject = row.get("subject") or "?"
    if str(row.get("class") or "").lower() in UNTRAINABLE_CLASSES:
        return False, f"{subject}: weight class {row['class']} is not trainable"
    if row.get("kind") == "judge" or "terms_allow_training" in row:   # a provider's row, read by its own terms
        return (row.get("terms_allow_training") is True,
                f"{subject}: the provider's terms do not say they allow training")
    spdx = row.get("spdx")
    if not isinstance(spdx, str) or not spdx:
        return False, f"{subject}: no declared licence"
    parts = [p.strip().lower() for p in re.split(r"\s+(?:AND|WITH)\s+", spdx.strip("() "), flags=re.I)]
    if any(" or " in p for p in parts):   # an OR expression is trainable when one branch is
        parts = [min((q.strip() for q in p.split(" or ")), key=lambda q: q not in TRAINABLE_SPDX) for p in parts]
    bad = [p for p in parts if p not in TRAINABLE_SPDX]
    return (not bad, f"{subject}: {spdx} does not allow training" if bad else "")


def trainable(rows: Iterable[Mapping[str, Any]]) -> tuple[bool, list[str]]:
    """``licence.trainable`` and the reasons it is false: true only when there is at least one row and every row
    allows training. No rows is false: an undeclared provenance is never trainable."""
    rows = list(rows)
    if not rows:
        return False, ["no licence rows: the provenance is undeclared"]
    reasons = [why for ok, why in (row_trainable(r) for r in rows) if not ok]
    return not reasons, reasons


# -- scores ------------------------------------------------------------------------------------------------------------

def total_score(verifiers: Sequence[Mapping[str, Any]], per_lane: Mapping[str, Any],
                blockers_failed: Sequence[str] = ()) -> float:
    """A rollout's total: 0 when any blocker failed or a blocker verifier has no score; otherwise the weighted mean of
    the verifier scores (a missing non-blocker counts 0). Rounded to 4 places."""
    if blockers_failed:
        return 0.0
    weight_sum, total = 0.0, 0.0
    for v in verifiers:
        weight = float(v.get("weight") or 0)
        score = per_lane.get(v.get("id"))
        ok = isinstance(score, (int, float)) and not isinstance(score, bool) and 0 <= score <= 1
        if v.get("blocker") and (not ok or score == 0):
            return 0.0
        weight_sum += weight
        total += weight * (float(score) if ok else 0.0)
    return round(total / weight_sum, 4) if weight_sum > 0 else 0.0


def admit(env: Mapping[str, Any], gold: Mapping[str, Any], noop: Mapping[str, Any]) -> dict[str, Any]:
    """The env's ``validated`` block from a gold rollout's and a no-op rollout's per-verifier scores
    (``{per_lane, blockers_failed}`` each), or ValueError naming why it is not admitted: gold must score above 0 with
    no blocker failed, and the no-op must score exactly 0."""
    verifiers = env.get("verifiers") or []
    gold_total = total_score(verifiers, gold.get("per_lane") or {}, gold.get("blockers_failed") or ())
    noop_total = total_score(verifiers, noop.get("per_lane") or {}, noop.get("blockers_failed") or ())
    if gold_total <= 0:
        raise ValueError(f"the gold rollout scores {gold_total}: an env whose gold does not pass is not admitted")
    if noop_total != 0:
        raise ValueError(f"a no-op scores {noop_total}: an env a no-op can score on is not admitted")
    return {"gold_sha256": digest(gold), "gold_score": gold_total, "noop_score": noop_total}


# -- render.env.v1 -----------------------------------------------------------------------------------------------------

def _whole(value: Any, least: int = 0) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= least


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def licence_problems(licence: Any, where: str) -> list[Problem]:
    if not isinstance(licence, Mapping):
        return [problem("licence", "licence is {spdx_in, provenance, trainable}", where)]
    found: list[Problem] = []
    rows = licence.get("spdx_in")
    if not isinstance(rows, list) or not all(isinstance(r, Mapping) for r in rows):
        found.append(problem("licence", "spdx_in lists {subject, kind, spdx | terms_allow_training, class?}",
                             f"{where}.spdx_in"))
        rows = []
    for i, row in enumerate(rows):
        if row.get("kind") not in LICENCE_KINDS:
            found.append(problem("licence", f"kind is one of {LICENCE_KINDS}", f"{where}.spdx_in[{i}].kind"))
    computed, reasons = trainable(rows)
    if licence.get("trainable") is not computed:
        found.append(problem("trainable_typed", f"trainable is computed as {computed}, never typed"
                             + (f" ({reasons[0]})" if reasons else ""), f"{where}.trainable"))
    return found


def env_problems(doc: Any) -> list[Problem]:
    """Problems of a ``render.env.v1`` document; empty when it may be admitted."""
    if not isinstance(doc, Mapping):
        return [problem("env", "an env is an object", "")]
    found: list[Problem] = []
    if doc.get("schema") != ENV_SCHEMA:
        found.append(problem("schema", f"schema is {ENV_SCHEMA}", "schema"))
    if not isinstance(doc.get("id"), str) or not ENV_ID.fullmatch(doc["id"]):
        found.append(problem("env_id", "id is lowercase and ends -v<N>", "id"))
    for key in ("family", "brief"):
        if not isinstance(doc.get(key), str) or not doc[key].strip():
            found.append(problem("env", f"{key} is a non-empty string", key))
    ops = doc.get("allowed_ops")
    if not isinstance(ops, list) or not ops or not all(
            isinstance(o, Mapping) and isinstance(o.get("op"), str) and _whole(o.get("op_version"), 1) for o in ops):
        found.append(problem("allowed_ops", "allowed_ops pins at least one {op, op_version}", "allowed_ops"))
    budget = doc.get("budget")
    if not isinstance(budget, Mapping) or not all(_whole(budget.get(k), 1) for k in ("calls",)) \
            or not all(_number(budget.get(k)) and budget[k] > 0 for k in ("machine_s",)) \
            or ("tokens" in budget and not _whole(budget["tokens"], 0)):
        found.append(problem("budget", "budget is {calls >= 1, machine_s > 0, tokens?}", "budget"))
    if not _whole(doc.get("seed"), 0):
        found.append(problem("seed", "seed is a whole number of at least 0", "seed"))
    det = doc.get("determinism")
    if not isinstance(det, Mapping) or det.get("mode") not in DETERMINISM_MODES:
        found.append(problem("determinism", f"determinism.mode is one of {DETERMINISM_MODES}", "determinism.mode"))
    elif det["mode"] == "tolerance" and not (_number(det.get("tolerance")) and det["tolerance"] > 0):
        found.append(problem("determinism", "a tolerance mode names its tolerance above 0", "determinism.tolerance"))
    ref = doc.get("reference")
    if ref is not None:
        if not isinstance(ref, Mapping) or ref.get("kind") not in REFERENCE_KINDS:
            found.append(problem("reference", f"reference.kind is one of {REFERENCE_KINDS}", "reference.kind"))
        else:
            if ref.get("hidden") is not True:
                found.append(problem("reference_hidden", "a reference is hidden: true, passed only to measure calls",
                                     "reference.hidden"))
            files = ref.get("files")
            if not isinstance(files, list) or not files:
                found.append(problem("reference", "reference.files lists file references", "reference.files"))
            else:
                for i, f in enumerate(files):
                    found.extend(file_ref_problems(f, f"reference.files[{i}]"))
    verifiers = doc.get("verifiers")
    if not isinstance(verifiers, list) or not verifiers:
        found.append(problem("verifiers", "an env declares at least one verifier", "verifiers"))
        verifiers = []
    ids = set()
    for i, v in enumerate(verifiers):
        where = f"verifiers[{i}]"
        if not isinstance(v, Mapping):
            found.append(problem("verifier", "a verifier is {id, op, lanes, weight, blocker, spec}", where))
            continue
        if not isinstance(v.get("id"), str) or not v["id"] or v["id"] in ids:
            found.append(problem("verifier", "id is a non-empty name used once", f"{where}.id"))
        ids.add(v.get("id"))
        if not isinstance(v.get("op"), str) or not v["op"].startswith(VERIFIER_PREFIXES):
            found.append(problem("verifier_op", "a verifier's op is a measure.*, gate.* or rule.* row", f"{where}.op"))
        if not isinstance(v.get("lanes"), list) or not all(isinstance(x, str) for x in v["lanes"]):
            found.append(problem("verifier", "lanes lists the lane ids it reads", f"{where}.lanes"))
        if not (_number(v.get("weight")) and v["weight"] > 0):
            found.append(problem("verifier", "weight is above 0", f"{where}.weight"))
        if not isinstance(v.get("blocker"), bool):
            found.append(problem("verifier", "blocker is true or false", f"{where}.blocker"))
        if "spec" in v and not isinstance(v["spec"], Mapping):
            found.append(problem("verifier", "spec is an object", f"{where}.spec"))
    if verifiers and not any(isinstance(v, Mapping) and v.get("blocker") is True for v in verifiers):
        found.append(problem("verifiers", "at least one verifier is a blocker", "verifiers"))
    found.extend(licence_problems(doc.get("licence"), "licence"))
    validated = doc.get("validated")
    if not isinstance(validated, Mapping):
        found.append(problem("validated", "an env is admitted with {gold_sha256, gold_score, noop_score}", "validated"))
    else:
        if not is_sha256(validated.get("gold_sha256")):
            found.append(problem("validated", "gold_sha256 is a sha256", "validated.gold_sha256"))
        if not (_number(validated.get("gold_score")) and 0 < validated["gold_score"] <= 1):
            found.append(problem("gold_fails", "the gold rollout scores above 0", "validated.gold_score"))
        if validated.get("noop_score") != 0:
            found.append(problem("noop_scores", "a no-op scores exactly 0", "validated.noop_score"))
    return found


# -- render.trajectory.v1 ----------------------------------------------------------------------------------------------

def trajectory_problems(doc: Any, env: Mapping[str, Any] | None = None) -> list[Problem]:
    """Problems of a ``render.trajectory.v1`` document. With its ``env``, its ``env_sha256`` must be the env's digest,
    its total is recomputed from the env's verifiers and its licence cannot claim more than the env's."""
    if not isinstance(doc, Mapping):
        return [problem("trajectory", "a trajectory is an object", "")]
    found: list[Problem] = []
    if doc.get("schema") != TRAJECTORY_SCHEMA:
        found.append(problem("schema", f"schema is {TRAJECTORY_SCHEMA}", "schema"))
    if not isinstance(doc.get("env_id"), str) or not ENV_ID.fullmatch(doc["env_id"]):
        found.append(problem("env_id", "env_id names an env ending -v<N>", "env_id"))
    if not is_sha256(doc.get("env_sha256")):
        found.append(problem("trajectory", "env_sha256 is a sha256", "env_sha256"))
    model = doc.get("model")
    if not isinstance(model, Mapping) or not all(isinstance(model.get(k), str) and model[k] for k in ("family", "id")):
        found.append(problem("model", "model is {family, id, sampling}", "model"))
    turns = doc.get("turns")
    calls = 0
    if not isinstance(turns, list):
        found.append(problem("turns", "turns is a list", "turns"))
        turns = []
    for i, turn in enumerate(turns):
        where = f"turns[{i}]"
        if not isinstance(turn, Mapping):
            found.append(problem("turn", "a turn is {program, calls, report_sha256, critique}", where))
            continue
        program = turn.get("program")
        if not isinstance(program, Mapping) or not isinstance(program.get("path"), str) \
                or not is_sha256(program.get("sha256")):
            found.append(problem("turn", "program is {path, sha256, world_version}", f"{where}.program"))
        ids = turn.get("calls")
        if not isinstance(ids, list) or not all(isinstance(c, str) and c for c in ids):
            found.append(problem("turn", "calls lists call ids", f"{where}.calls"))
        else:
            calls += len(ids)
        if turn.get("report_sha256") is not None and not is_sha256(turn["report_sha256"]):
            found.append(problem("turn", "report_sha256 is a sha256 or null", f"{where}.report_sha256"))
    scores = doc.get("scores")
    if not isinstance(scores, Mapping) or not isinstance(scores.get("per_lane"), Mapping) \
            or not (_number(scores.get("total")) and 0 <= scores["total"] <= 1) \
            or not isinstance(scores.get("blockers_failed"), list):
        found.append(problem("scores", "scores is {per_lane, total 0..1, blockers_failed, failure_codes}", "scores"))
        scores = None
    if scores is not None:
        if scores["blockers_failed"] and scores["total"] != 0:
            found.append(problem("score_claimed", "a failed blocker scores 0", "scores.total"))
        if calls == 0 and scores["total"] != 0:
            found.append(problem("noop_scored", "a rollout with no call scores 0", "scores.total"))
    ends = [k for k in ("terminated", "truncated") if doc.get(k) is True]
    if len(ends) != 1 or any(not isinstance(doc.get(k), bool) for k in ("terminated", "truncated")):
        found.append(problem("ending", "exactly one of terminated and truncated is true", "terminated"))
    if not isinstance(doc.get("reason"), str) or not doc["reason"]:
        found.append(problem("ending", "reason says why the rollout ended", "reason"))
    replay = doc.get("replay")
    if replay is not None and (not isinstance(replay, Mapping) or replay.get("mode") not in (*DETERMINISM_MODES, None)
                               or not isinstance(replay.get("match"), (bool, type(None)))):
        found.append(problem("replay", "replay is {mode, match, first_divergence}", "replay"))
    cost = doc.get("cost")
    if not isinstance(cost, Mapping) or not (_number(cost.get("machine_s")) and cost["machine_s"] >= 0) \
            or not isinstance(cost.get("quote_ids"), list):
        found.append(problem("cost", "cost is {machine_s from call records, quote_ids}", "cost"))
    licence = doc.get("licence")
    if not isinstance(licence, Mapping) or not isinstance(licence.get("trainable"), bool):
        found.append(problem("licence", "licence.trainable is true or false", "licence.trainable"))
    if env is not None:
        if doc.get("env_sha256") != digest(dict(env)):
            found.append(problem("env_sha256", "env_sha256 is the digest of the env it rolled out", "env_sha256"))
        if doc.get("env_id") != env.get("id"):
            found.append(problem("env_id", "env_id is the env's id", "env_id"))
        if scores is not None:
            want = total_score(env.get("verifiers") or [], scores["per_lane"], scores["blockers_failed"])
            if calls == 0:
                want = 0.0
            if abs(float(scores["total"]) - want) > 1e-4:
                found.append(problem("score_claimed", f"total is {want}, from the env's verifiers", "scores.total"))
        env_rows = list((env.get("licence") or {}).get("spdx_in") or [])
        if isinstance(licence, Mapping) and licence.get("trainable") is True and not trainable(env_rows)[0]:
            found.append(problem("trainable_typed", "a rollout is never more trainable than its env", "licence.trainable"))
    if isinstance(licence, Mapping) and isinstance(licence.get("spdx_in"), list):
        # The rollout's own rows (weights it used, judges that voted) join the env's: one forbids it for both.
        rows = [*(((env or {}).get("licence") or {}).get("spdx_in") or []), *licence["spdx_in"]]
        computed = trainable(rows)[0]
        if licence.get("trainable") is not computed:
            found.append(problem("trainable_typed", f"trainable is computed as {computed}, never typed",
                                 "licence.trainable"))
    return found
