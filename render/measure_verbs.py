"""Two world verbs that measure: ``world_render_diff`` (one ``measure.visual`` call between two versions' renders) and
``world_compare`` (candidates ranked by their ``measure.*`` reports against a declared rubric).

Render Box expansion map, part 5 section 9, items 13 and 16. Both read worlds only through ``world.Worlds``' public
methods; ``service.Engine`` owns the routes and hands these functions what it read.

- ``render_diff_request(world_id, body, reference, candidate)``: the ``measure.visual`` call body, the world it
  loads and its files as inputs. The two versions' renders are already files of their versions (render each the
  same way first: the same op, camera, seed and machine class); the reference's files go in under ``ref/`` and the
  candidate's under ``cand/``, each signed by its hash in the caller's scope, so neither side passes a link. The
  version read for each side is frozen at acceptance, as a call that loads a world freezes its version.
- ``compare(verifiers, candidates)``: ``render.compare.v1``. Blockers first, then the weighted total, then lower
  spend, then the earlier candidate; ``pairs`` are preference pairs decided lane by lane, never by the sum. A report
  counts only when it is its verifier's op and keeps its own rules (``run_record.metrics_problems``), so a typed
  score never ranks.

Standard library only.
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from typing import Any

from . import run_record as rr
from .ops import OPS
from .protocol import CALL_SCHEMA, WORLD_MAX_FILES, Input, RenderRefusal, WorldLoad, valid_path
from .studio.harness import VERIFIER_PREFIXES, total_score

VISUAL_OP = "measure.visual"
REFERENCE, CANDIDATE = "ref/", "cand/"
#: ``world_render_diff``'s body keys besides the measure's own params.
DIFF_KEYS = frozenset({"scope", "version", "to_world", "to_version", "frames", "to_frames", "noise", "ids",
                       "idempotency_key", "priority", "tag"})
#: The ``measure.visual`` params a body may set, passed through as they are.
DIFF_PARAMS = frozenset({"edited", "lanes", "expect", "width", "height", "fps", "pixel_threshold", "noise_margin",
                         "max_changed", "min_changed", "max_unexplained_px", "min_ssim", "min_psnr", "max_l2",
                         "max_delta_e", "max_flip"})
COMPARE_SCHEMA = "render.compare.v1"
COMPARE_MAX = 64


def _paths(body: Mapping[str, Any], key: str, *, required: bool) -> list[str]:
    value = body.get(key)
    if value is None and not required:
        return []
    if (not isinstance(value, list) or not 1 <= len(value) <= WORLD_MAX_FILES // 4
            or not all(isinstance(p, str) and valid_path(p) for p in value) or len(set(value)) != len(value)):
        raise RenderRefusal("BAD_REQUEST", f"{key} lists the paths of files in the version, in frame order: one video "
                            "or its pictures")
    return value


def _held(record: Mapping[str, Any], paths: Sequence[str], world: str) -> dict[str, Mapping[str, Any]]:
    files = {f["path"]: f for f in record.get("files") or ()}
    for path in paths:
        if path not in files:
            raise RenderRefusal("WORLD_PATH_MISSING", f"world {world} version {record.get('version')} holds no "
                                f"{path[:255]}", 404)
    return {p: files[p] for p in paths}


def diff_sides(world_id: str, body: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    """The two sides a body names, as a call that loads a world sends its world: ``({id, version}, {id,
    version})``, the reference (``version`` of this world) and the candidate (``to_world`` and ``to_version``, this
    world and its head when absent). A version is a number or None for the head."""
    if not isinstance(body, dict) or not set(body) <= DIFF_KEYS | DIFF_PARAMS:
        raise RenderRefusal("BAD_REQUEST", "the body is {scope?, version?, to_world?, to_version?, frames, to_frames?, "
                            "noise?, ids?, idempotency_key, priority?, tag?} and measure.visual's params")

    def version(raw: Any) -> int | None:
        if raw is None or raw == "head":
            return None
        if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0:
            return raw
        raise RenderRefusal("BAD_REQUEST", "a version is a number from 0, or head")
    other = body.get("to_world", world_id)
    if not isinstance(other, str) or not other:
        raise RenderRefusal("BAD_REQUEST", "to_world is a world id")
    return {"id": world_id, "version": version(body.get("version"))}, {"id": other, "version": version(body.get("to_version"))}


def render_diff_request(world_id: str, body: Mapping[str, Any], reference: Mapping[str, Any],
                        candidate: Mapping[str, Any]) -> tuple[dict[str, Any], WorldLoad, tuple[Input, ...]]:
    """``(call body, world load, files)`` for ``Engine.submit(body, loaded=(world, files))``: ``reference`` and
    ``candidate`` are the two versions' records (``Worlds.record``). ``frames`` are the reference's render files, and
    the candidate's under the same paths unless ``to_frames`` names others; ``noise`` (a second render of the
    reference version) and ``ids`` (its object-ID pass) are reference files too."""
    sent_a, sent_b = diff_sides(world_id, body)
    frames = _paths(body, "frames", required=True)
    to_frames = _paths(body, "to_frames", required=False) or frames
    noise, ids = _paths(body, "noise", required=False), _paths(body, "ids", required=False)
    if body.get("edited") and not ids:
        raise RenderRefusal("BAD_REQUEST", "edited names objects of an ID pass: give ids")
    ref_files = _held(reference, [*frames, *noise, *ids], sent_a["id"])
    cand_files = _held(candidate, to_frames, sent_b["id"])
    files = tuple(Input(REFERENCE + p, "", f["sha256"], int(f["bytes"])) for p, f in ref_files.items()) + \
        tuple(Input(CANDIDATE + p, "", f["sha256"], int(f["bytes"])) for p, f in cand_files.items())
    params = {k: body[k] for k in DIFF_PARAMS if k in body}
    params.update(reference=[REFERENCE + p for p in frames], candidate=[CANDIDATE + p for p in to_frames])
    if noise:
        params["noise"] = [REFERENCE + p for p in noise]
    if ids:
        params["ids"] = [REFERENCE + p for p in ids]
    call = {"schema": CALL_SCHEMA, "op": VISUAL_OP, "op_version": OPS[VISUAL_OP].version,
            "idempotency_key": body.get("idempotency_key"), "inputs": [], "params": params,
            **{k: body[k] for k in ("scope", "priority", "tag") if k in body}}
    # both sides as sent, so a resend under the key with either side moved is a new request, never the old answer
    sent = {**sent_a, "to": sent_b}
    load = WorldLoad(sent, int(reference["version"]), tuple(i.name for i in files))
    return call, load, files


# -- world_compare ----------------------------------------------------------------------------------------------------

def rubric_problems(verifiers: Any) -> list[str]:
    """Why a declared rubric (``render.env.v1``'s ``verifiers``) cannot rank, one sentence each."""
    if not isinstance(verifiers, list) or not 1 <= len(verifiers) <= 32:
        return ["verifiers is a list of 1 to 32 rows {id, op, weight, blocker}"]
    found, ids = [], set()
    for v in verifiers:
        if not isinstance(v, Mapping) or not isinstance(v.get("id"), str) or not v["id"] or v["id"] in ids:
            found.append("each verifier has a distinct id")
            continue
        ids.add(v["id"])
        if not isinstance(v.get("op"), str) or not v["op"].startswith(VERIFIER_PREFIXES):
            found.append(f"verifier {v['id']} names a measure.* or gate.* op")
        weight = v.get("weight")
        if not isinstance(weight, (int, float)) or isinstance(weight, bool) or not 0 < weight <= 1000:
            found.append(f"verifier {v['id']} has a weight above 0")
        if not isinstance(v.get("blocker", False), bool):
            found.append(f"verifier {v['id']}'s blocker is true or false")
    return found


def lane_reading(verifier: Mapping[str, Any], report: Any) -> tuple[float | None, str | None]:
    """One verifier's reading of one candidate, ``(score, why it is unmeasured)``. A report counts only when it is the
    verifier's op and keeps its own rules (a score its checks deny is refused); a report that measured nothing has no
    score."""
    if not isinstance(report, Mapping):
        return None, "no report"
    if report.get("op") != verifier.get("op"):
        return None, f"the report is {str(report.get('op'))[:64]!r}, not {verifier.get('op')!r}"
    problems = rr.metrics_problems(report)
    if problems:
        return None, f"the report breaks its rules: {problems[0]}"
    if report.get("score") is None:
        return None, "the report measured nothing"
    return float(report["score"]), None


def compare(verifiers: Sequence[Mapping[str, Any]], candidates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """``render.compare.v1``: candidates ``[{name, reports: {verifier id: studio.report.v1}, spend_s?, ...}]`` ranked
    by the declared verifiers. A candidate with a blocker verifier unmeasured or at 0 ranks below every candidate
    without one, with a total of 0. Then the weighted total (``harness.total_score``), then lower spend, then the
    earlier candidate. The total orders the list; every row keeps each verifier's score and why one is unmeasured.
    ``pairs`` are ``[better, worse]``: the better passes its blockers and the worse does not, or both pass and the
    better is at least as good on every verifier and better on one."""
    rows = []
    for k, cand in enumerate(candidates):
        reports = cand.get("reports") or {}
        per_lane: dict[str, float | None] = {}
        unmeasured: dict[str, str] = {}
        failed: list[str] = []
        for v in verifiers:
            score, why = lane_reading(v, reports.get(v["id"]))
            per_lane[v["id"]] = score
            if why is not None:
                unmeasured[v["id"]] = why
            if v.get("blocker") and (score is None or score == 0):
                failed.append(v["id"])
        spend = cand.get("spend_s")
        spend = float(spend) if isinstance(spend, (int, float)) and not isinstance(spend, bool) and spend >= 0 else None
        rows.append({**{key: cand[key] for key in ("name", "world", "version") if key in cand}, "_order": k,
                     "per_lane": per_lane, "unmeasured": unmeasured, "blockers_failed": failed,
                     "total": total_score(verifiers, per_lane, failed), "spend_s": spend})
    ranked = sorted(rows, key=lambda r: (bool(r["blockers_failed"]), -r["total"],
                                         math.inf if r["spend_s"] is None else r["spend_s"], r["_order"]))

    def better(a: Mapping[str, Any], b: Mapping[str, Any]) -> bool:
        if a["blockers_failed"] or b["blockers_failed"]:
            return not a["blockers_failed"]
        sa = [a["per_lane"][v["id"]] or 0.0 for v in verifiers]
        sb = [b["per_lane"][v["id"]] or 0.0 for v in verifiers]
        return all(x >= y for x, y in zip(sa, sb)) and any(x > y for x, y in zip(sa, sb))
    pairs = [[a["name"], b["name"]] for a in ranked for b in ranked if a is not b and better(a, b)]
    for rank, row in enumerate(ranked, 1):
        row["rank"] = rank
        del row["_order"]
    return {"schema": COMPARE_SCHEMA, "verifiers": [dict(v) for v in verifiers], "ranking": ranked, "pairs": pairs}


def json_of(raw: bytes, path: str, *, quiet: bool = False) -> Any:
    """A file's JSON; one that is not JSON is ``BAD_REQUEST`` naming it, or None when ``quiet`` (a report that does not
    parse counts as no report)."""
    try:
        return json.loads(raw)
    except (UnicodeDecodeError, ValueError):
        if quiet:
            return None
        raise RenderRefusal("BAD_REQUEST", f"{path[:255]} is not JSON") from None


def compare_request(body: Any) -> tuple[list[dict[str, Any]] | None, Mapping[str, Any] | None, list[dict[str, Any]]]:
    """``world_compare``'s body read: ``(verifiers or None, env {version?, path} or None, candidates)``. Exactly one
    of ``verifiers`` (the rubric inline) and ``env`` (a ``render.env.v1`` file of this world, whose verifiers rank).
    Each candidate is ``{name, world?, version?, reports: {verifier id: path}, spend_s?}``, at most ``COMPARE_MAX``."""
    if not isinstance(body, dict) or not set(body) <= {"scope", "verifiers", "env", "candidates"}:
        raise RenderRefusal("BAD_REQUEST", "the body is {scope?, verifiers | env: {version?, path}, candidates: [{name, "
                            "world?, version?, reports: {verifier id: path}, spend_s?}]}")
    if ("verifiers" in body) == ("env" in body):
        raise RenderRefusal("BAD_REQUEST", "name the rubric once: verifiers, or env (a render.env.v1 file of this world)")
    verifiers = body.get("verifiers")
    if verifiers is not None and (problems := rubric_problems(verifiers)):
        raise RenderRefusal("BAD_REQUEST", "; ".join(problems)[:500])
    env = body.get("env")
    if env is not None and (not isinstance(env, dict) or not set(env) <= {"version", "path"}
                            or not isinstance(env.get("path"), str) or not valid_path(env["path"])):
        raise RenderRefusal("BAD_REQUEST", "env is {version?, path} of a render.env.v1 file of this world")
    cands = body.get("candidates")
    if not isinstance(cands, list) or not 1 <= len(cands) <= COMPARE_MAX:
        raise RenderRefusal("BAD_REQUEST", f"candidates lists 1 to {COMPARE_MAX} versions to rank")
    names = set()
    for c in cands:
        if (not isinstance(c, dict) or not set(c) <= {"name", "world", "version", "reports", "spend_s"}
                or not isinstance(c.get("name"), str) or not 1 <= len(c["name"]) <= 63 or c["name"] in names
                or not isinstance(c.get("reports"), dict) or len(c["reports"]) > 32
                or not all(isinstance(p, str) and valid_path(p) for p in c["reports"].values())):
            raise RenderRefusal("BAD_REQUEST", "each candidate is {name (distinct), world?, version?, reports: "
                                "{verifier id: path of its metrics.json}, spend_s?}")
        names.add(c["name"])
    return verifiers, env, cands
