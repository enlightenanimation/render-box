"""A ``mesh.collision`` call's facts judged: the ``studio.report.v1`` document a model reads back.

``mesh_collision.py`` repairs, decomposes and measures the mesh inside the graphics interpreter and writes
``render.collision_facts.v1``; this module (standard library only, so the contract tests and the stdlib runner load it
anywhere) turns the facts into named checks against the call's params: ``max_hulls``, ``coverage_tolerance`` (default
``COVERAGE_TOLERANCE``) and ``excess_tolerance`` (default ``EXCESS_TOLERANCE``). Lengths are the mesh's own units after
``scale``; MuJoCo reads them as metres.

Checks (ids are stable):

- ``watertight`` (blocker): the repaired solid is a closed surface with positive volume.
- ``convex`` (blocker): there is at least one hull, no more than ``max_hulls``, and every hull is convex, closed and
  encloses positive volume.
- ``coverage`` (blocker): at most ``coverage_tolerance`` of the solid's sample points lie outside every hull (a hole
  in the collision shape an object could fall into).
- ``excess`` (warning): the hull volume outside the solid is at most ``excess_tolerance`` of the solid's (the shape
  touches things a little before the visible mesh does; lower ``threshold`` to tighten it).
- ``contact`` (blocker): MuJoCo compiles ``collision.xml``, the drop's state stays finite, the part does not fall
  through the floor, and no hull sinks into it deeper than ``PENETRATION_SHARE`` of the part's size.
- ``settled`` (warning): the part's speed after the drop is at most ``SETTLE_SHARE`` of its size per second.
"""
from __future__ import annotations

import math
from typing import Any, Mapping

SCHEMA = "render.collision_facts.v1"
TOOL = "mesh_collision"
COVERAGE_TOLERANCE = 0.01
EXCESS_TOLERANCE = 0.1
PENETRATION_SHARE = 0.1
SETTLE_SHARE = 0.05


class CollisionFactsError(ValueError):
    """The facts are not a ``render.collision_facts.v1`` document."""


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _check(id: str, kind: str, ok: bool, value: Any, limit: Any, reason: str,
           where: list | None = None) -> dict[str, Any]:
    return {"id": id, "kind": kind, "status": "pass" if ok else "fail", "value": value, "limit": limit,
            "where": [] if ok else list(where or []), "tool": TOOL, **({} if ok else {"reason": reason})}


def spec_of(params: Mapping[str, Any]) -> dict[str, Any]:
    """The thresholds a ``mesh.collision`` call's params declare, with the defaults filled in."""
    spec: dict[str, Any] = {"coverage_tolerance": float(params.get("coverage_tolerance", COVERAGE_TOLERANCE)),
                            "excess_tolerance": float(params.get("excess_tolerance", EXCESS_TOLERANCE)),
                            "penetration_share": PENETRATION_SHARE, "settle_share": SETTLE_SHARE}
    if params.get("max_hulls") is not None:
        spec["max_hulls"] = int(params["max_hulls"])
    return spec


def judge(facts: Any, spec: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The named checks of one call's facts against ``spec`` (``spec_of``), in the module docstring's order."""
    if not isinstance(facts, Mapping) or facts.get("schema") != SCHEMA or "refused" in facts:
        raise CollisionFactsError(f"facts are a {SCHEMA} object of a mesh that was read")
    solid = facts.get("repaired") or {}
    volume = solid.get("volume")
    checks = [_check("watertight", "blocker", solid.get("watertight") is True and _number(volume) and volume > 0,
                     {"watertight": solid.get("watertight"), "volume": volume}, "closed, volume > 0",
                     "the repaired solid is not a closed surface with positive volume")]
    hulls = facts.get("hulls") or []
    cap = spec.get("max_hulls")
    bad = [{"file": h.get("file"), "convex": h.get("convex"), "watertight": h.get("watertight"),
            "volume": h.get("volume")} for h in hulls
           if not (h.get("convex") is True and h.get("watertight") is True and _number(h.get("volume"))
                   and h["volume"] > 0)]
    count_ok = bool(hulls) and (cap is None or len(hulls) <= cap)
    checks.append(_check("convex", "blocker", count_ok and not bad, len(hulls),
                         {"max_hulls": cap} if cap is not None else ">= 1",
                         "no hulls" if not hulls else f"{len(hulls)} hulls, more than max_hulls {cap}" if not count_ok
                         else f"{len(bad)} hull(s) not convex, open or empty", bad))
    cover = facts.get("coverage") or {}
    uncovered = cover.get("uncovered")
    tolerance = spec["coverage_tolerance"]
    checks.append(_check("coverage", "blocker", _number(uncovered) and uncovered <= tolerance, uncovered, tolerance,
                         f"{uncovered if _number(uncovered) else 'unknown'} of the solid lies outside every hull "
                         "(lower threshold, or raise max_hulls)", [{"uncovered": uncovered}]))
    excess = cover.get("excess")
    checks.append(_check("excess", "warning", _number(excess) and excess <= spec["excess_tolerance"], excess,
                         spec["excess_tolerance"],
                         f"the hulls reach {excess if _number(excess) else 'an unknown share'} of the solid's volume "
                         "beyond it (lower threshold to tighten them)", [{"excess": excess}]))
    contact = facts.get("contact") or {}
    size = contact.get("size")
    sink = contact.get("penetration")
    deep = PENETRATION_SHARE * size if _number(size) else None
    contact_ok = (contact.get("compiled") is True and contact.get("finite") is True and contact.get("fell") is False
                  and _number(sink) and deep is not None and sink <= deep)
    reason = (f"MuJoCo did not load the hulls: {contact.get('error')}" if contact.get("compiled") is not True
              else "the drop's state went to NaN or infinity" if contact.get("finite") is not True
              else "the part fell through the floor" if contact.get("fell") is not False
              else f"a hull sank {sink} into the floor, more than {deep}")
    checks.append(_check("contact", "blocker", contact_ok, {"penetration": sink, "fell": contact.get("fell"),
                                                             "finite": contact.get("finite")},
                         {"penetration": deep}, reason, [dict(contact)]))
    speed = contact.get("final_speed")
    still = SETTLE_SHARE * size if _number(size) else None
    checks.append(_check("settled", "warning", _number(speed) and still is not None and speed <= still, speed, still,
                         f"the part still moves at {speed} after {contact.get('seconds')} s (it rolls or rocks)"))
    return checks


def metrics(op: str, facts: Mapping[str, Any], params: Mapping[str, Any], rr: Any, *,
            inputs: Mapping[str, str] | None = None, code_digest: str = "") -> dict[str, Any]:
    """The ``studio.report.v1`` document of one call (``rr`` is ``render/run_record.py``), carrying the facts."""
    spec = spec_of(params)
    return rr.metrics_doc(op, inputs=dict(inputs or {}), thresholds=spec, checks=judge(facts, spec),
                          code_digest=code_digest or rr.digest(spec), kind="collision_facts",
                          extra={"facts": dict(facts)})
