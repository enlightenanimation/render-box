"""Model votes for a gate: plan the ballots, reduce the answers, and admit voters on a calibration pack. Driver side.

The kit calls no model. ``plan_ballots`` writes the ballots (``studio.ballots.v1``), the orchestrator sends each one
to its voter and hands the answers back (``studio.answers.v1``), and ``reduce`` turns them into a verdict. Numbers
come first: a gate whose report failed a blocker fails before any vote is read.

The rules that keep judging honest live here, not in prompts:

- Voters come from different model families, none from the generator's family, each admitted on a calibration pack.
- Criteria and score options are shuffled per voter and candidate, and pairwise comparisons run in both orders
  (``AB`` and ``BA``) behind neutral labels, so a voter that favours a position or the first option cannot decide.
- A score counts only with a cite (a timecode, frame or crop) for its criterion; anything else abstains.
- Lock gates ask each criterion in its own call, three orders each, and need every voter to agree.

Every limit starts in ``VOTE_RULES`` and is copied with its digest into each plan and reduction.
"""
from __future__ import annotations

import random
import statistics
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from .canon import Problem, digest, problem

BALLOTS_SCHEMA = "studio.ballots.v1"
ANSWERS_SCHEMA = "studio.answers.v1"
CALIBRATION_SCHEMA = "studio.calibration.v1"
MODES = ("rubric", "pairwise")
#: Neutral pairwise labels: no letter that reads as an order (A/B, 1/2) or a grade.
PAIR_LABELS = "KMPRTX"
SCORES = ("1", "2", "3", "4", "5")
ANCHORS = ("1", "3", "5")
TIE = "tie"
CITE_KEYS = ("timecode", "frame", "crop")
ITEM_KINDS = ("good", "bad", "planted_flaw", "shuffled", "reversed", "hard_negative", "slide_positive", "scene_good")
#: Calibration items that test the order of time; a voter that misses one is kept off temporal criteria only.
TEMPORAL_CONTROLS = ("shuffled", "reversed")
#: What a voter can make of one candidate, by mode: the vocabulary a calibration item's ``expect`` is written in.
OUTCOMES = {"rubric": ("pass", "fail"), "pairwise": ("win", "no_win")}
#: Every ``expect`` a calibration item may carry, across both modes.
EXPECTS = tuple(o for pair in OUTCOMES.values() for o in pair)

#: Every threshold of the vote rules, calibrated on the first 20 gates.
VOTE_RULES: dict[str, Any] = {
    "min_voters": 3,
    "pass_score": 4,          # a voter passes a candidate when every criterion's median is at least this
    "orders": 1,              # rubric orders per ballot outside lock
    "lock_orders": 3,         # rubric orders per criterion at lock
    "references": [2, 3],     # labelled reference strips an audio-sheet gate carries
    "admit_accuracy": 5 / 6,
    "first_position": [0.30, 0.70],
    "pack_minimum": {"good": 3, "bad": 3, "planted_flaw": 1},
}


class Refused(ValueError):
    """A ballot spec the vote rules refuse. ``problems`` names every rule it broke, not only the first."""

    def __init__(self, problems: Sequence[Problem]):
        super().__init__("; ".join(f"{p['where']}: {p['message']}" for p in problems))
        self.problems = list(problems)


def rules_block() -> dict[str, Any]:
    """``{thresholds, thresholds_sha256}``: the rules in force, copied into a plan or reduction so a reader can tell
    which limits decided it."""
    return {"thresholds": dict(VOTE_RULES), "thresholds_sha256": digest(VOTE_RULES)}


# -- refusing a ballot spec ------------------------------------------------------------------------------------------

def _criterion_problems(criteria: Any) -> list[Problem]:
    """Problems of ``criteria``: each ``{id, question, anchors:{"1","3","5"}, temporal?}`` with a unique id."""
    if not isinstance(criteria, list) or not criteria:
        return [problem("criteria", "criteria is a non-empty list", "criteria")]
    found: list[Problem] = []
    for i, c in enumerate(criteria):
        where = f"criteria[{i}]"
        if not isinstance(c, Mapping) or not isinstance(c.get("id"), str) or not isinstance(c.get("question"), str):
            found.append(problem("criteria", "a criterion has an id and a question", where))
        elif not isinstance(c.get("anchors"), Mapping) or sorted(c["anchors"]) != list(ANCHORS):
            found.append(problem("criteria", "anchors describe scores 1, 3 and 5", f"{where}.anchors"))
    ids = [c.get("id") for c in criteria if isinstance(c, Mapping)]
    if len(set(ids)) != len(ids):
        found.append(problem("criteria", "criterion ids are unique", "criteria"))
    return found


def _is_subject(doc: Any) -> bool:
    """True for something a voter judges: ``{id, evidence:[...]}``."""
    return isinstance(doc, Mapping) and isinstance(doc.get("id"), str) and isinstance(doc.get("evidence"), list)


def _candidate_problems(spec: Mapping[str, Any]) -> list[Problem]:
    """Problems of the candidates and, for pairwise, the baseline each one is compared with."""
    candidates = spec.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        return [problem("candidates", "candidates is a non-empty list of {id, evidence}", "candidates")]
    found = [problem("candidates", "a candidate is {id, evidence:[...]}", f"candidates[{i}]")
             for i, c in enumerate(candidates)
             if not _is_subject(c)]
    ids = [c.get("id") for c in candidates if isinstance(c, Mapping)]
    if len(set(ids)) != len(ids):
        found.append(problem("candidates", "candidate ids are unique", "candidates"))
    if spec.get("mode") == "pairwise":
        base = spec.get("baseline")
        if not _is_subject(base):
            found.append(problem("baseline", "pairwise compares each candidate with a baseline {id, evidence}",
                                 "baseline"))
        elif base["id"] in ids:
            found.append(problem("baseline", "the baseline is not also a candidate", "baseline"))
    return found


def _voter_problems(spec: Mapping[str, Any]) -> list[Problem]:
    """The voter rules: enough voters, one per family, none from the generator's family, each admitted (except in
    the calibration vote that admits them), and a paid voter only after the one approval for paid voting."""
    voters = spec.get("voters")
    if not isinstance(voters, list):
        return [problem("voters", "voters is a list of {id, family, model, paid, admitted}", "voters")]
    found: list[Problem] = []
    if len(voters) < VOTE_RULES["min_voters"]:
        found.append(problem("too_few_voters", f"a gate needs at least {VOTE_RULES['min_voters']} voters", "voters"))
    families: dict[str, str] = {}
    for i, v in enumerate(voters):
        where = f"voters[{i}]"
        if not (isinstance(v, Mapping) and all(isinstance(v.get(k), str) for k in ("id", "family", "model"))):
            found.append(problem("voters", "a voter is {id, family, model, paid, admitted}", where))
            continue
        if v["family"] in families:
            found.append(problem("same_family", f"{v['id']} and {families[v['family']]} are both {v['family']}",
                                 where))
        families.setdefault(v["family"], v["id"])
        if spec.get("generator_family") is not None and v["family"] == spec["generator_family"]:
            found.append(problem("generator_family", f"{v['id']} is the generator's family", where))
        if v.get("admitted") is not True and spec.get("calibration") is not True:
            found.append(problem("not_admitted", f"{v['id']} has not passed calibration", where))
        if v.get("paid") is True and spec.get("paid_approved") is not True:
            found.append(problem("paid_unapproved", f"{v['id']} is paid and paid voting is not approved", where))
    ids = [v.get("id") for v in voters if isinstance(v, Mapping)]
    if len(set(ids)) != len(ids):
        found.append(problem("voters", "voter ids are unique", "voters"))
    return found


def spec_problems(spec: Mapping[str, Any]) -> list[Problem]:
    """Every rule a ballot spec breaks, short of the call budget (which needs the ballots counted)."""
    found: list[Problem] = []
    if not isinstance(spec.get("gate"), str) or not spec["gate"]:
        found.append(problem("gate", "gate is the stage id this vote judges", "gate"))
    if spec.get("mode") not in MODES:
        found.append(problem("mode", f"mode is one of {MODES}", "mode"))
    max_calls = spec.get("max_calls")
    if not isinstance(max_calls, int) or isinstance(max_calls, bool) or max_calls < 1:
        found.append(problem("max_calls", "max_calls is a whole number of at least 1", "max_calls"))
    orders = spec.get("orders")
    if orders is not None and (not isinstance(orders, int) or isinstance(orders, bool) or orders < 1):
        found.append(problem("orders", "orders is a whole number of at least 1", "orders"))
    refs = spec.get("references")
    low, high = VOTE_RULES["references"]
    if refs is not None and not (isinstance(refs, list) and low <= len(refs) <= high
                                 and all(isinstance(r, Mapping) and isinstance(r.get("label"), str) and r["label"]
                                     for r in refs)):
        found.append(problem("references", f"references are {low} to {high} labelled strips", "references"))
    return [*found, *_criterion_problems(spec.get("criteria")), *_candidate_problems(spec), *_voter_problems(spec)]


# -- planning the ballots --------------------------------------------------------------------------------------------

def _rng(*parts: Any) -> random.Random:
    """A generator seeded from ``parts``: the same seed and ballot always give the same shuffle, on any machine."""
    return random.Random(digest([str(p) for p in parts]))


def _shuffled(rng: random.Random, items: Sequence[Any]) -> list[Any]:
    """A shuffled copy of ``items``."""
    out = list(items)
    rng.shuffle(out)
    return out


def _asked(criteria: Sequence[Mapping[str, Any]], voter: Mapping[str, Any]) -> list[str]:
    """The criterion ids a voter is asked: all of them, less the temporal ones if calibration kept it off those."""
    return [c["id"] for c in criteria if voter.get("temporal", True) or not c.get("temporal")]


def _rubric_ballots(spec: Mapping[str, Any], seed: Any, orders: int) -> list[dict[str, Any]]:
    """One ballot per voter, candidate and order; at lock, one per criterion as well."""
    ballots = []
    for voter in spec["voters"]:
        asked = _asked(spec["criteria"], voter)
        groups = [[c] for c in asked] if spec.get("lock") else [asked] if asked else []
        for cand in spec["candidates"]:
            for group in groups:
                for order in range(orders):
                    rng = _rng(seed, spec["gate"], voter["id"], cand["id"], order, *group)
                    ballots.append({
                        "ballot_id": digest([seed, spec["gate"], voter["id"], cand["id"], order, group])[:16],
                        "voter": voter["id"], "candidate": cand["id"], "order": order,
                        "labels": [{"label": rng.choice(PAIR_LABELS), "candidate": cand["id"],
                                    "evidence": list(cand["evidence"])}],
                        "criteria_order": _shuffled(rng, group), "options_order": _shuffled(rng, SCORES),
                        "references": list(spec.get("references") or [])})
    return ballots


def _pairwise_ballots(spec: Mapping[str, Any], seed: Any) -> list[dict[str, Any]]:
    """Two ballots per voter and candidate, the candidate shown first (``AB``) and then the baseline first (``BA``),
    each under two fresh labels."""
    base = spec["baseline"]
    ballots = []
    for voter in spec["voters"]:
        asked = _asked(spec["criteria"], voter)
        for cand in spec["candidates"]:
            for order in ("AB", "BA"):
                rng = _rng(seed, spec["gate"], voter["id"], cand["id"], order)
                shown = [cand, base] if order == "AB" else [base, cand]
                labels = rng.sample(PAIR_LABELS, 2)
                ballots.append({
                    "ballot_id": digest([seed, spec["gate"], voter["id"], cand["id"], order])[:16],
                    "voter": voter["id"], "pair": [cand["id"], base["id"]], "order": order,
                    "labels": [{"label": lab, "candidate": c["id"], "evidence": list(c["evidence"])}
                               for lab, c in zip(labels, shown)],
                    "criteria_order": _shuffled(rng, asked), "options_order": _shuffled(rng, [*labels, TIE]),
                    "references": list(spec.get("references") or [])})
    return ballots


def estimate(ballots: Sequence[Mapping[str, Any]], voters: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    """``{calls, images, paid_calls}`` for the budget's model line: one call per ballot, every evidence file and
    reference strip it shows, and the calls that go to a paid voter."""
    paid = {v["id"] for v in voters if v.get("paid") is True}
    images = sum(len(lab["evidence"]) for b in ballots for lab in b["labels"]) + sum(len(b["references"])
                                                                                     for b in ballots)
    return {"calls": len(ballots), "images": images, "paid_calls": sum(b["voter"] in paid for b in ballots)}


def plan_ballots(spec: Mapping[str, Any], seed: int | str) -> dict[str, Any]:
    """The ``studio.ballots.v1`` plan for one gate's vote, or ``Refused`` naming every broken rule.

    The same spec and seed always give the same plan. ``orders`` (rubric only) defaults to 1, and 3 at lock; a
    pairwise vote always runs each candidate against the baseline in both orders."""
    found = spec_problems(spec)
    if found:
        raise Refused(found)
    lock = spec.get("lock") is True
    orders = spec.get("orders") or VOTE_RULES["lock_orders" if lock else "orders"]
    ballots = (_pairwise_ballots(spec, seed) if spec["mode"] == "pairwise"
               else _rubric_ballots({**spec, "lock": lock}, seed, orders))
    cost = estimate(ballots, spec["voters"])
    if cost["calls"] > spec["max_calls"]:
        raise Refused([problem("max_calls", f"{cost['calls']} calls is over max_calls {spec['max_calls']}",
                               "max_calls")])
    voters = [{"id": v["id"], "family": v["family"], "model": v["model"], "paid": v.get("paid") is True,
               "temporal": v.get("temporal", True) is not False} for v in spec["voters"]]
    return {"schema": BALLOTS_SCHEMA, "gate": spec["gate"], "mode": spec["mode"], "lock": lock, "seed": seed,
            "calibration": spec.get("calibration") is True,
            "spec_sha256": digest(spec), "orders": orders if spec["mode"] == "rubric" else 2,
            "criteria": [dict(c) for c in spec["criteria"]],
            "candidates": [c["id"] for c in spec["candidates"]],
            "baseline": spec["baseline"]["id"] if spec["mode"] == "pairwise" else None,
            "voters": voters, "ballots": ballots, "estimate": cost, **rules_block()}


def voter_models(plan: Mapping[str, Any]) -> list[dict[str, str]]:
    """The gate record's ``voter_models``: who voted, from which family, on which model."""
    return [{"voter": v["id"], "family": v["family"], "model": v["model"]} for v in plan["voters"]]


# -- reading answers -------------------------------------------------------------------------------------------------

def _cited(cites: Any) -> set[str]:
    """The criteria an answer cites with a timecode, frame or crop."""
    if not isinstance(cites, list):
        return set()
    return {c["criterion"] for c in cites if isinstance(c, Mapping) and isinstance(c.get("criterion"), str)
            and any(c.get(k) is not None for k in CITE_KEYS)}


def _is_score(value: Any) -> bool:
    """True for a whole-number score 1 to 5, given as a number or as the option string the ballot showed (``"5"``).
    Anything else, a bool, ``"five"`` or ``6``, is unparsable."""
    if isinstance(value, str):
        return value in SCORES
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 5


def answer_index(plan: Mapping[str, Any], answers: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    """Answers by ballot id, keeping only ballots of this plan answered exactly once (a doubled answer abstains).

    Answers made for another plan are refused outright, since every score would then belong to the wrong ballot."""
    if answers.get("schema") != ANSWERS_SCHEMA or not isinstance(answers.get("answers"), list):
        raise ValueError(f"answers are a {ANSWERS_SCHEMA} document {{schema, plan_sha256?, answers:[...]}}")
    if answers.get("plan_sha256") not in (None, digest(plan)):
        raise ValueError("these answers were made for another ballot plan")
    known = {b["ballot_id"] for b in plan["ballots"]}
    seen: dict[str, list[Mapping[str, Any]]] = {}
    for a in answers["answers"]:
        if isinstance(a, Mapping) and a.get("ballot_id") in known:
            seen.setdefault(a["ballot_id"], []).append(a)
    return {bid: rows[0] for bid, rows in seen.items() if len(rows) == 1}


def ballot_scores(ballot: Mapping[str, Any], answer: Mapping[str, Any] | None) -> dict[str, int]:
    """The cited, parsable scores a rubric answer gives the ballot's criteria. A criterion left out abstains."""
    if answer is None or not isinstance(answer.get("scores"), Mapping):
        return {}
    cited = _cited(answer.get("cites"))
    return {c: int(answer["scores"][c]) for c in ballot["criteria_order"]
            if c in cited and _is_score(answer["scores"].get(c))}


def ballot_choice(ballot: Mapping[str, Any], answer: Mapping[str, Any] | None) -> str | None:
    """The candidate id a pairwise answer chose, ``"tie"``, or None when it abstains (no valid label or no cite)."""
    if answer is None or not _cited(answer.get("cites")):
        return None
    by_label = {lab["label"]: lab["candidate"] for lab in ballot["labels"]}
    choice = answer.get("choice")
    return TIE if choice == TIE else by_label.get(choice) if isinstance(choice, str) else None


# -- reducing ---------------------------------------------------------------------------------------------------------

def needed(plan: Mapping[str, Any]) -> tuple[int, int]:
    """``(to pass, to fail)``: a majority to pass (every voter at lock) and a majority to fail. With 3 voters that is
    2 of 3 to pass (3 of 3 at lock) and 2 of 3 to fail."""
    n = len(plan["voters"])
    majority = n // 2 + 1
    return (n if plan["lock"] else majority), majority


def _tally(passes: int, fails: int, plan: Mapping[str, Any]) -> str:
    """A candidate's verdict from its voters: ``pass``, ``fail`` or ``no_majority``. Abstains count for neither."""
    to_pass, to_fail = needed(plan)
    return "pass" if passes >= to_pass else "fail" if fails >= to_fail else "no_majority"


def _overall(per_candidate: Mapping[str, str]) -> str:
    """The gate's verdict: pass when a candidate passes, else no_majority when one is undecided, else fail."""
    verdicts = set(per_candidate.values())
    return "pass" if "pass" in verdicts else "no_majority" if "no_majority" in verdicts else "fail"


def _medians(plan: Mapping[str, Any], index: Mapping[str, Mapping[str, Any]]) -> dict[tuple[str, str, str], float]:
    """The median over orders of each (voter, candidate, criterion) that has at least one cited score."""
    scores: dict[tuple[str, str, str], list[int]] = {}
    for b in plan["ballots"]:
        for crit, score in ballot_scores(b, index.get(b["ballot_id"])).items():
            scores.setdefault((b["voter"], b["candidate"], crit), []).append(score)
    return {k: float(statistics.median(v)) for k, v in scores.items()}


def rubric_voter(plan: Mapping[str, Any], medians: Mapping[tuple[str, str, str], float], voter: Mapping[str, Any],
                 candidate: str, criteria: Iterable[str] | None = None) -> str:
    """One voter on one candidate: ``fail`` when any asked criterion's median is under the pass score, ``pass`` when
    every one meets it, else ``abstain``."""
    asked = _asked(plan["criteria"], voter) if criteria is None else list(criteria)
    got = [medians.get((voter["id"], candidate, c)) for c in asked]
    if any(m is not None and m < VOTE_RULES["pass_score"] for m in got):
        return "fail"
    return "pass" if got and all(m is not None for m in got) else "abstain"


def _reduce_rubric(plan: Mapping[str, Any], index: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """Rubric reduction: per-criterion medians, each voter's call per candidate, then each candidate's verdict."""
    medians = _medians(plan, index)
    per_voter = {v["id"]: {c: rubric_voter(plan, medians, v, c) for c in plan["candidates"]} for v in plan["voters"]}
    per_criterion = {crit["id"]: {c: {v["id"]: medians.get((v["id"], c, crit["id"])) for v in plan["voters"]}
                                  for c in plan["candidates"]} for crit in plan["criteria"]}
    per_candidate = {c: _tally(sum(per_voter[v][c] == "pass" for v in per_voter),
                               sum(per_voter[v][c] == "fail" for v in per_voter), plan) for c in plan["candidates"]}

    def mean_score(c: str) -> float:
        got = [m for (_, cand, _), m in medians.items() if cand == c]
        return sum(got) / len(got) if got else 0.0

    passed = [c for c in plan["candidates"] if per_candidate[c] == "pass"]
    chosen = max(passed, key=mean_score) if passed else None
    return {"per_voter": per_voter, "per_criterion": per_criterion, "per_candidate": per_candidate, "chosen": chosen}


def pairwise_voter(plan: Mapping[str, Any], index: Mapping[str, Mapping[str, Any]], voter: Mapping[str, Any],
                   candidate: str) -> str:
    """One voter on one candidate against the baseline: ``win`` only when both orders chose the candidate,
    ``abstain`` when an order abstained, else ``no_win`` (a tie, a loss, or orders that disagree)."""
    choices = [ballot_choice(b, index.get(b["ballot_id"])) for b in plan["ballots"]
               if b["voter"] == voter["id"] and b["pair"][0] == candidate]
    if not choices or None in choices:
        return "abstain"
    return "win" if all(c == candidate for c in choices) else "no_win"


def _reduce_pairwise(plan: Mapping[str, Any], index: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """Pairwise reduction: a candidate wins with a majority of agreeing voters (all of them at lock). A tie is no
    win, which is the edit round's stop rule."""
    to_pass, _ = needed(plan)
    per_voter = {v["id"]: {c: pairwise_voter(plan, index, v, c) for c in plan["candidates"]}
                 for v in plan["voters"]}
    pairwise, per_candidate = {}, {}
    for c in plan["candidates"]:
        counts = {k: sum(per_voter[v][c] == k for v in per_voter) for k in ("win", "no_win", "abstain")}
        pairwise[c] = {"against": plan["baseline"], **counts}
        if counts["win"] >= to_pass:
            per_candidate[c] = "pass"
        else:
            per_candidate[c] = "no_majority" if counts["win"] + counts["abstain"] >= to_pass else "fail"
    winners = sorted((c for c in plan["candidates"] if per_candidate[c] == "pass"), key=lambda c: -pairwise[c]["win"])
    return {"per_voter": per_voter, "per_criterion": {}, "per_candidate": per_candidate, "pairwise": pairwise,
            "chosen": winners[0] if winners else None}


def _reason(verdict: str, part: Mapping[str, Any]) -> str:
    """One sentence saying why, for the gate record and the person an escalation reaches."""
    if verdict == "pass":
        return f"{part['chosen']} passed the vote"
    undecided = [c for c, v in part["per_candidate"].items() if v == "no_majority"]
    if verdict == "no_majority":
        return f"no majority for {', '.join(undecided)}: abstains or split votes"
    return "no candidate won the vote"


def reduce(plan: Mapping[str, Any], answers: Mapping[str, Any], numbers: Mapping[str, Any]) -> dict[str, Any]:
    """The vote's verdict: ``{verdict: pass|fail|no_majority, per_voter, per_criterion, per_candidate, pairwise?,
    chosen, reason, thresholds, thresholds_sha256}``.

    ``numbers`` is the gate's numbers (or the report): a failed blocker returns ``fail`` before any answer is read,
    so no number of votes can outvote a measurement."""
    if plan.get("schema") != BALLOTS_SCHEMA:
        raise ValueError(f"plan is a {BALLOTS_SCHEMA} document")
    if plan.get("calibration"):
        raise ValueError("a calibration plan admits voters with reliability(); it never decides a gate")
    blockers = list(numbers.get("blockers_failed") or [])
    if blockers:
        return {"verdict": "fail", "per_voter": {}, "per_criterion": {}, "per_candidate": {}, "chosen": None,
                "reason": f"blockers failed before the vote: {', '.join(blockers)}", **rules_block()}
    index = answer_index(plan, answers)
    part = _reduce_pairwise(plan, index) if plan["mode"] == "pairwise" else _reduce_rubric(plan, index)
    verdict = _overall(part["per_candidate"])
    return {"verdict": verdict, **part, "reason": _reason(verdict, part), **rules_block()}


# -- calibration -----------------------------------------------------------------------------------------------------

def pack_problems(pack: Mapping[str, Any], temporal: bool = False) -> list[Problem]:
    """Problems of a ``studio.calibration.v1`` pack: known kinds with an ``expect`` a plan can judge, at least 3
    good, 3 bad and 1 planted flaw, plus shuffled and reversed controls when the gate has temporal criteria."""
    if pack.get("schema") != CALIBRATION_SCHEMA or not isinstance(pack.get("items"), list):
        return [problem("schema", f"a pack is {CALIBRATION_SCHEMA} {{schema, gate, items:[...]}}", "schema")]
    found = [problem("item", f"an item has an id, a kind from {ITEM_KINDS} and an expect from {EXPECTS}",
                     f"items[{i}]")
             for i, it in enumerate(pack["items"])
             if not (isinstance(it, Mapping) and isinstance(it.get("id"), str) and it.get("kind") in ITEM_KINDS
                     and it.get("expect") in EXPECTS)]
    kinds = [it.get("kind") for it in pack["items"] if isinstance(it, Mapping)]
    for kind, least in VOTE_RULES["pack_minimum"].items():
        if kinds.count(kind) < least:
            found.append(problem("pack_minimum", f"a pack has at least {least} {kind} items", "items"))
    for kind in TEMPORAL_CONTROLS if temporal else ():
        if kind not in kinds:
            found.append(problem("pack_minimum", f"temporal criteria need a {kind} control", "items"))
    return found


def _item_outcome(plan: Mapping[str, Any], index: Mapping[str, Mapping[str, Any]],
                  medians: Mapping[tuple[str, str, str], float], voter: Mapping[str, Any], item: Mapping[str, Any],
                  temporal_only: bool) -> str | None:
    """What a voter made of one pack item, in the item's ``expect`` vocabulary (``pass``/``fail`` in a rubric plan,
    ``win``/``no_win`` in a pairwise one), or None when the plan does not judge that item."""
    if item["id"] not in plan["candidates"] or item["expect"] not in OUTCOMES[plan["mode"]]:
        return None
    if plan["mode"] == "pairwise":
        return pairwise_voter(plan, index, voter, item["id"])
    crits = [c["id"] for c in plan["criteria"] if c.get("temporal")] if temporal_only else None
    if crits == []:  # a time control on a gate with no temporal criterion tests nothing here
        return None
    return rubric_voter(plan, medians, voter, item["id"], crits)


def _plan_set_problems(pack: Mapping[str, Any], plans: Sequence[Mapping[str, Any]]) -> list[Problem]:
    """Why these calibration plans cannot score this pack: a plan for another gate, a live gate plan, plans with
    different voters, or a pack item no plan judges (a voter could then be admitted without being tested on it)."""
    found = [problem("gate", f"plan {i} is for gate {p.get('gate')}, the pack for {pack.get('gate')}", "plans")
             for i, p in enumerate(plans) if p.get("gate") != pack.get("gate")]
    found += [problem("calibration", f"plan {i} is not a calibration plan", "plans")
              for i, p in enumerate(plans) if p.get("calibration") is not True]
    voters = {v["id"] for v in plans[0]["voters"]}
    found += [problem("voters", f"plan {i} has other voters than plan 0", "plans")
              for i, p in enumerate(plans) if {v["id"] for v in p["voters"]} != voters]
    judged = {it["id"] for it in pack["items"]
              if any(it["id"] in p["candidates"] and it["expect"] in OUTCOMES[p["mode"]] for p in plans)}
    unjudged = [it["id"] for it in pack["items"] if it["id"] not in judged]
    if unjudged:
        found.append(problem("unjudged", f"no plan judges {', '.join(unjudged)}", "items"))
    return found


def _first_position(plans: Sequence[Mapping[str, Any]], index: Mapping[str, Mapping[str, Any]],
                    voter: str) -> float | None:
    """The share of a voter's decided pairwise choices that went to the option shown first. Near 0.5 is fair;
    near 0 or 1 means the position, not the picture, chose."""
    hits = []
    for plan in plans:
        for b in plan["ballots"]:
            if plan["mode"] == "pairwise" and b["voter"] == voter:
                choice = ballot_choice(b, index.get(b["ballot_id"]))
                if choice not in (None, TIE):
                    hits.append(choice == b["labels"][0]["candidate"])
    return sum(hits) / len(hits) if hits else None


def reliability(pack: Mapping[str, Any], plan: Mapping[str, Any] | Sequence[Mapping[str, Any]],
                answers: Mapping[str, Any] | Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Which voters a pack admits, and on which criteria: ``{gate, voters:{id:{admitted, temporal, accuracy,
    first_position_rate, missed_planted_flaws, reasons}}, thresholds, thresholds_sha256}``.

    The pack's items are the candidates of one or more plans (a rubric plan for accuracy, a pairwise plan to measure
    position bias), each with the matching answers. A voter is admitted with accuracy of at least 5/6 on the
    non-temporal items, every planted flaw caught and a first-position rate within 0.30-0.70; one that misses a
    shuffled or reversed control is still admitted but kept off temporal criteria (``temporal: false``).

    ``Refused`` when the pack is malformed, a plan is not a calibration plan for the pack's gate, the plans differ in
    voters, or some pack item is judged by no plan."""
    plans = [plan] if isinstance(plan, Mapping) else list(plan)
    answer_docs = [answers] if isinstance(answers, Mapping) else list(answers)
    if not plans or len(plans) != len(answer_docs):
        raise Refused([problem("answers", "one answers document per plan, and at least one plan", "answers")])
    found = pack_problems(pack, any(c.get("temporal") for p in plans for c in p["criteria"]))
    found = found or _plan_set_problems(pack, plans)
    if found:
        raise Refused(found)
    indexes = [answer_index(p, a) for p, a in zip(plans, answer_docs)]
    merged = {bid: a for idx in indexes for bid, a in idx.items()}
    medians = [_medians(p, idx) if p["mode"] == "rubric" else {} for p, idx in zip(plans, indexes)]
    low, high = VOTE_RULES["first_position"]
    out: dict[str, Any] = {}
    for voter in plans[0]["voters"]:
        judged, missed_flaws, temporal_ok = [], [], True
        for item in pack["items"]:
            control = item["kind"] in TEMPORAL_CONTROLS
            for p, idx, med in zip(plans, indexes, medians):
                got = _item_outcome(p, idx, med, voter, item, control)
                if got is None:
                    continue
                if control:
                    temporal_ok = temporal_ok and got == item["expect"]
                    continue
                judged.append(got == item["expect"])
                if item["kind"] == "planted_flaw" and got != item["expect"] and item["id"] not in missed_flaws:
                    missed_flaws.append(item["id"])
        accuracy = sum(judged) / len(judged) if judged else 0.0
        rate = _first_position(plans, merged, voter["id"])
        reasons = []
        if accuracy < VOTE_RULES["admit_accuracy"]:
            reasons.append(f"accuracy {accuracy:.2f} is under {VOTE_RULES['admit_accuracy']:.2f}")
        if missed_flaws:
            reasons.append(f"missed planted flaws: {', '.join(missed_flaws)}")
        if rate is None or not low <= rate <= high:
            reasons.append(f"first-position rate {rate if rate is None else round(rate, 2)} is outside {low}-{high}")
        out[voter["id"]] = {"admitted": not reasons, "temporal": temporal_ok, "accuracy": accuracy,
                            "first_position_rate": rate, "missed_planted_flaws": missed_flaws, "reasons": reasons}
    return {"gate": pack.get("gate"), "voters": out, **rules_block()}
