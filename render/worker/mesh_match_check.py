"""A ``measure.mesh_match`` call's facts judged: the ``studio.report.v1`` document a model or a training run reads.

``mesh_match.py`` measures the candidate against the reference inside the graphics interpreter and writes
``render.mesh_match_facts.v1``; this module (standard library only, so the contract tests and the stdlib runner load
it anywhere) turns the facts into named checks against the call's params: ``min_iou`` (default ``MIN_IOU``) and
``max_chamfer`` (default ``MAX_CHAMFER``, a share of the reference's box diagonal).

Checks (ids are stable):

- ``silhouette`` (blocker): the six views' mean silhouette IoU is at least ``min_iou``. Its quality is that mean.
- ``worst_view`` (warning): every view's IoU is at least ``min_iou``; the views below it are named.
- ``chamfer`` (blocker): the symmetric Chamfer distance is at most ``max_chamfer`` of the reference's diagonal. Its
  quality is how far inside: 1 at no distance, 0 at the limit.

The score is ``run_record.score_of``'s: 0 when a blocker fails, else the mean of the lanes' qualities. A training run
that wants a graded reward on a failed match reads ``facts`` (``iou_mean``, ``chamfer.mean_rel``) beside it.
"""
from __future__ import annotations

import math
from typing import Any, Mapping

SCHEMA = "render.mesh_match_facts.v1"
TOOL = "mesh_match"
MIN_IOU = 0.9
MAX_CHAMFER = 0.01


class MeshMatchFactsError(ValueError):
    """The facts are not a ``render.mesh_match_facts.v1`` document."""


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _check(id: str, kind: str, ok: bool, value: Any, limit: Any, reason: str,
           where: list | None = None) -> dict[str, Any]:
    return {"id": id, "kind": kind, "status": "pass" if ok else "fail", "value": value, "limit": limit,
            "where": [] if ok else list(where or []), "tool": TOOL, **({} if ok else {"reason": reason})}


def spec_of(params: Mapping[str, Any]) -> dict[str, Any]:
    """The thresholds a ``measure.mesh_match`` call's params declare, with the defaults filled in."""
    return {"min_iou": float(params.get("min_iou", MIN_IOU)), "max_chamfer": float(params.get("max_chamfer", MAX_CHAMFER)),
            "align": str(params.get("align", "none"))}


def iou_mean(facts: Mapping[str, Any]) -> float | None:
    """The mean of the views' IoUs (a view where neither mesh shows counts as agreement, 1), or None without views."""
    views = facts.get("views") or []
    values = [1.0 if v.get("iou") is None else v.get("iou") for v in views]
    if not values or not all(_number(v) for v in values):
        return None
    return sum(values) / len(values)


def judge(facts: Any, spec: Mapping[str, Any]) -> tuple[list[dict[str, Any]], dict[str, float]]:
    """The named checks of one call's facts against ``spec`` (``spec_of``) and each passing lane's quality."""
    if not isinstance(facts, Mapping) or facts.get("schema") != SCHEMA or "refused" in facts:
        raise MeshMatchFactsError(f"facts are a {SCHEMA} object of two meshes that were read")
    least = spec["min_iou"]
    mean = iou_mean(facts)
    views = facts.get("views") or []
    checks = [_check("silhouette", "blocker", mean is not None and mean >= least,
                     None if mean is None else round(mean, 4), least,
                     f"the six views' mean silhouette IoU is {mean if mean is not None else 'unknown'}, under {least}: "
                     "read out/views.png (red is reference the candidate misses, blue is candidate the reference "
                     "lacks)", [{"view": v.get("name"), "iou": v.get("iou")} for v in views])]
    low = [{"view": v.get("name"), "iou": v.get("iou"), "file": v.get("file")} for v in views
           if v.get("iou") is not None and not (_number(v.get("iou")) and v["iou"] >= least)]
    checks.append(_check("worst_view", "warning", bool(views) and not low,
                         min((v.get("iou") for v in views if _number(v.get("iou"))), default=None), least,
                         f"{len(low)} view(s) under {least}" if views else "no views were measured", low))
    cham = facts.get("chamfer") or {}
    rel = cham.get("mean_rel")
    most = spec["max_chamfer"]
    checks.append(_check("chamfer", "blocker", _number(rel) and rel <= most,
                         round(rel, 6) if _number(rel) else None, most,
                         f"the mean surface distance is {rel if _number(rel) else 'unknown'} of the reference's "
                         f"diagonal, over {most}", [{k: cham.get(k) for k in ("mean", "p95_rel", "fscore")}]))
    quality = {}
    if mean is not None:
        quality["silhouette"] = mean
    if _number(rel) and most > 0:
        quality["chamfer"] = max(0.0, 1.0 - rel / most)
    return checks, quality


def metrics(op: str, facts: Mapping[str, Any], params: Mapping[str, Any], rr: Any, *,
            inputs: Mapping[str, str] | None = None, code_digest: str = "") -> dict[str, Any]:
    """The ``studio.report.v1`` document of one call (``rr`` is ``render/run_record.py``), carrying the facts and the
    mean IoU."""
    spec = spec_of(params)
    checks, quality = judge(facts, spec)
    return rr.metrics_doc(op, inputs=dict(inputs or {}), thresholds=spec, checks=checks, quality=quality,
                          code_digest=code_digest or rr.digest(spec), kind="mesh_match_facts",
                          extra={"facts": dict(facts), "iou_mean": iou_mean(facts)})
