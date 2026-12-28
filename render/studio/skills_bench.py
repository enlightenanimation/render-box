"""``skills.bench``: whether a skill edit helps, hurts or does nothing (Render Box expansion map, part 3: every skill
change is measured with and without the skill).

A skill's ``evals.json`` (``render.skill_evals.v1``) freezes its briefs: ``task`` briefs the skill is for, ``negative``
briefs it must not hurt, and ``heldout`` briefs never shown while the skill was written (each split at least one).
Each brief names the ``measure.*`` verifiers that score it, and the set its ``repeats`` (at least 3).

``plan`` lays out every run: each brief, each repeat and each arm (``without`` the skill, ``with`` its new text and,
when there is one, ``previous``, the last release's text). The arms get the same help: the same brief, model, budget
and seed for a repeat; only the skill text differs. Runs are interleaved by brief and repeat, so drift falls on every
arm alike. ``bench`` calls the caller's ``run(spec) -> {reports: {verifier id: metrics.json}, failed?}`` for each
(the model and the engine are the caller's: this module makes no model call and spends nothing) and scores it:

- a run's score is the weighted total of its verifiers (``harness.total_score``), each read from its report's own
  computed score; a report that breaks its rules or whose score its checks deny counts 0, and so does a failed or
  missing run: failures are zeros, never dropped;
- each split's effect is the mean over its briefs of the paired difference (``with`` minus ``without``), and its
  noise band twice the standard error of that mean from the repeats' spread (never below ``MIN_BAND``);
- the verdict: ``helps`` when task and held-out effects are both above their bands and negatives are not hurt;
  ``hurts`` when any split's effect is below minus its band; else ``no_effect``. Against ``previous``, a task or
  held-out effect below minus its band is ``regressed``: the edit fails below the last release.

The result (``render.skill_bench.v1``) keeps every run's score and report hashes, the skill texts' sha256s and the
evals' digest, so it can be recomputed. Standard library only; travels with the kit.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from . import harness
from .canon import Problem, digest, problem, report_score, sha256_bytes, validate_report

EVALS_SCHEMA = "render.skill_evals.v1"
BENCH_SCHEMA = "render.skill_bench.v1"
SPLITS = ("task", "negative", "heldout")
ARMS = ("without", "with", "previous")
MIN_REPEATS = 3
#: The smallest noise band: an effect inside two points is never read as one.
MIN_BAND = 0.02

Run = Callable[[Mapping[str, Any]], Mapping[str, Any]]


def evals_problems(doc: Any) -> list[Problem]:
    """Problems of a ``render.skill_evals.v1``; empty when it can be benched."""
    if not isinstance(doc, Mapping):
        return [problem("evals", "an evals file is an object", "")]
    found: list[Problem] = []
    if doc.get("schema") != EVALS_SCHEMA:
        found.append(problem("schema", f"schema is {EVALS_SCHEMA}", "schema"))
    if not isinstance(doc.get("skill"), str) or not doc["skill"]:
        found.append(problem("evals", "skill names the skill", "skill"))
    if not (isinstance(doc.get("repeats"), int) and not isinstance(doc["repeats"], bool)
            and doc["repeats"] >= MIN_REPEATS):
        found.append(problem("repeats", f"repeats is at least {MIN_REPEATS}: one run per arm is an anecdote",
                             "repeats"))
    briefs = doc.get("briefs")
    if not isinstance(briefs, list) or not briefs:
        return [*found, problem("briefs", "briefs lists the frozen briefs", "briefs")]
    ids = set()
    for i, b in enumerate(briefs):
        where = f"briefs[{i}]"
        if not isinstance(b, Mapping):
            found.append(problem("brief", "a brief is {id, split, brief, verifiers}", where))
            continue
        if not isinstance(b.get("id"), str) or not b["id"] or b["id"] in ids:
            found.append(problem("brief", "id is a name used once", f"{where}.id"))
        ids.add(b.get("id"))
        if b.get("split") not in SPLITS:
            found.append(problem("brief", f"split is one of {SPLITS}", f"{where}.split"))
        if not isinstance(b.get("brief"), str) or not b["brief"].strip():
            found.append(problem("brief", "brief is the task in words", f"{where}.brief"))
        verifiers = b.get("verifiers")
        if not isinstance(verifiers, list) or not verifiers or not all(
                isinstance(v, Mapping) and isinstance(v.get("id"), str) and str(v.get("op", "")).startswith("measure.")
                and isinstance(v.get("weight"), (int, float)) and v["weight"] > 0 and isinstance(v.get("blocker"), bool)
                for v in verifiers):
            found.append(problem("verifiers", "verifiers are measure.* rows {id, op, weight > 0, blocker}",
                                 f"{where}.verifiers"))
    have = {b.get("split") for b in briefs if isinstance(b, Mapping)}
    for split in SPLITS:
        if split not in have:
            found.append(problem("briefs", f"at least one {split} brief", "briefs"))
    return found


def plan(evals: Mapping[str, Any], texts: Mapping[str, str | None]) -> list[dict[str, Any]]:
    """Every run, interleaved: for each brief and repeat, one run an arm. ``texts`` is ``{with, previous?}``; the
    ``without`` arm has no skill text. A repeat's seed is the same in every arm."""
    arms = ["without", "with", *(["previous"] if texts.get("previous") else [])]
    runs = []
    for b in evals["briefs"]:
        for k in range(evals["repeats"]):
            for arm in arms:
                text = None if arm == "without" else texts[arm]
                runs.append({"arm": arm, "brief_id": b["id"], "split": b["split"], "brief": b["brief"],
                             "repeat": k, "seed": k, "skill": evals["skill"], "skill_text": text,
                             "skill_sha256": sha256_bytes(text.encode()) if text is not None else None,
                             "inputs": b.get("inputs") or []})
    return runs


def _lane(verifier: Mapping[str, Any], report: Any) -> tuple[float, str | None]:
    """One verifier's score of one run's report, and why it counts 0 when it does."""
    if not isinstance(report, Mapping):
        return 0.0, "no report"
    if report.get("op") != verifier["op"]:
        return 0.0, f"the report is {report.get('op')!r}, not {verifier['op']!r}"
    problems = validate_report(report)
    if problems:
        return 0.0, f"the report breaks its rules: {problems[0]['message']}"
    want = report_score(report)
    if report.get("score") != want:
        return 0.0, f"the report's score {report.get('score')} is not its checks' {want}"
    return float(want or 0.0), None


def score_run(brief: Mapping[str, Any], result: Mapping[str, Any] | None) -> dict[str, Any]:
    """One run's score: the weighted total of its verifiers, 0 for a failed or missing run."""
    if not isinstance(result, Mapping) or result.get("failed"):
        why = (result or {}).get("failed") if isinstance(result, Mapping) else "no result"
        return {"score": 0.0, "failed": str(why or "no result"), "per_lane": {}, "zeros": {}, "reports": {}}
    reports = result.get("reports") or {}
    per_lane, zeros = {}, {}
    for v in brief["verifiers"]:
        per_lane[v["id"]], why = _lane(v, reports.get(v["id"]))
        if why:
            zeros[v["id"]] = why
    failed = [v["id"] for v in brief["verifiers"] if v["blocker"] and not per_lane[v["id"]]]
    return {"score": harness.total_score(brief["verifiers"], per_lane, failed), "failed": None,
            "per_lane": per_lane, "zeros": zeros,
            "reports": {k: digest(r) for k, r in reports.items() if isinstance(r, Mapping)}}


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _var(xs: Sequence[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = _mean(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def effect(scores: Mapping[tuple[str, str], Sequence[float]], briefs: Sequence[str], arm: str, base: str
           ) -> dict[str, float]:
    """The paired effect of ``arm`` over ``base`` on ``briefs``: mean difference of per-brief means, and its band
    (twice the standard error from the repeats' spread, at least ``MIN_BAND``)."""
    diffs, err = [], 0.0
    for b in briefs:
        a, z = scores[(arm, b)], scores[(base, b)]
        diffs.append(_mean(a) - _mean(z))
        err += _var(a) / max(1, len(a)) + _var(z) / max(1, len(z))
    n = max(1, len(briefs))
    band = max(MIN_BAND, 2 * math.sqrt(err) / n)
    return {"effect": round(_mean(diffs), 4), "band": round(band, 4), "briefs": len(briefs)}


def verdict(effects: Mapping[str, Mapping[str, float]]) -> str:
    """``helps``, ``hurts`` or ``no_effect`` from each split's effect of ``with`` over ``without``."""
    below = [s for s, e in effects.items() if e["effect"] < -e["band"]]
    if below:
        return "hurts"
    if all(effects[s]["effect"] > effects[s]["band"] for s in ("task", "heldout")):
        return "helps"
    return "no_effect"


def bench(evals: Mapping[str, Any], texts: Mapping[str, str | None], run: Run, *,
          model: Mapping[str, Any]) -> dict[str, Any]:
    """Runs every planned run through ``run`` and returns ``render.skill_bench.v1``. ``model`` is ``{family, id}``,
    the same for every arm."""
    problems = evals_problems(evals)
    if problems:
        raise ValueError(f"the evals cannot be benched: {problems[0]['message']} ({problems[0]['where']})")
    if not texts.get("with"):
        raise ValueError("texts names the skill's new text as with")
    briefs = {b["id"]: b for b in evals["briefs"]}
    rows = []
    for spec in plan(evals, texts):
        try:
            result = run({**spec, "model": dict(model)})
        except Exception as error:  # noqa: BLE001 - a run that raised is a failed run, and a failed run is a zero
            result = {"failed": f"{type(error).__name__}: {error}"}
        scored = score_run(briefs[spec["brief_id"]], result)
        rows.append({k: spec[k] for k in ("arm", "brief_id", "split", "repeat", "seed", "skill_sha256")} | scored)
    return summarise(evals, texts, rows, model=model)


def summarise(evals: Mapping[str, Any], texts: Mapping[str, str | None], rows: Sequence[Mapping[str, Any]], *,
              model: Mapping[str, Any]) -> dict[str, Any]:
    """The bench result from scored runs (also a re-read of a saved result's runs)."""
    scores: dict[tuple[str, str], list[float]] = {}
    for r in rows:
        scores.setdefault((r["arm"], r["brief_id"]), []).append(float(r["score"]))
    by_split = {s: [b["id"] for b in evals["briefs"] if b["split"] == s] for s in SPLITS}
    effects = {s: effect(scores, ids, "with", "without") for s, ids in by_split.items()}
    result = verdict(effects)
    vs_previous = None
    if texts.get("previous"):
        vs_previous = {s: effect(scores, by_split[s], "with", "previous") for s in ("task", "heldout")}
        if any(e["effect"] < -e["band"] for e in vs_previous.values()):
            result = "regressed" if result != "hurts" else result
    arms = sorted({r["arm"] for r in rows})
    return {
        "schema": BENCH_SCHEMA, "skill": evals["skill"], "evals_sha256": digest(dict(evals)), "model": dict(model),
        "texts": {arm: (sha256_bytes(t.encode()) if t else None) for arm, t in
                  (("with", texts.get("with")), ("previous", texts.get("previous")))},
        "repeats": evals["repeats"], "runs": len(rows),
        "failed_runs": sum(1 for r in rows if r.get("failed")),
        "arms": {arm: {s: round(_mean([x for b in by_split[s] for x in scores.get((arm, b), [])]), 4)
                       for s in SPLITS} for arm in arms},
        "effects": effects, "vs_previous": vs_previous, "verdict": result,
        "passes": result not in ("hurts", "regressed"), "min_band": MIN_BAND,
        "rows": [dict(r) for r in rows],
    }


def runs_needed(evals: Mapping[str, Any], *, previous: bool) -> int:
    """How many runs a bench makes: what to put before a person when a bench spends model calls."""
    return len(evals["briefs"]) * evals["repeats"] * (3 if previous else 2)
