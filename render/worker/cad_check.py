"""A ``cad.build`` part's facts judged against the call's spec: the ``studio.report.v1`` document a model reads back.

``cad_build.py`` measures the part inside the CAD interpreter and writes ``render.cad_facts.v1``; this module (standard
library only, so the contract tests and the stdlib runner load it anywhere) turns the facts into named checks. The spec
is the call's own params: ``volume`` with ``volume_tolerance`` (a fraction, default ``VOLUME_TOLERANCE``), ``size``
(the bounding box's X, Y and Z extents) with ``size_tolerance`` (model units, default ``SIZE_TOLERANCE``) and ``solids``
(how many). Units are the script's: build123d works in millimetres.

Checks (ids are stable; every one is a blocker, so the verdict fails on any):

- ``valid``: OCCT's ``BRepCheck_Analyzer`` finds the B-rep valid (no self-crossing or broken face or edge).
- ``solid``: the part holds at least one solid, and exactly ``solids`` when the spec names a count.
- ``watertight``: every shell is closed in the B-rep, and the exported ``model.stl`` is a closed surface (every edge
  used by exactly two triangles, none degenerate in a way that opens it).
- ``volume``: the enclosed volume is positive, and within ``volume_tolerance`` of the spec's.
- ``bounds``: the bounds are finite, and each extent within ``size_tolerance`` of the spec's.
- ``preview``: F3D drew ``preview.png``.
"""
from __future__ import annotations

import math
from typing import Any, Mapping

SCHEMA = "render.cad_facts.v1"
TOOL = "cad_build"
VOLUME_TOLERANCE = 0.01
SIZE_TOLERANCE = 0.1
AXES = ("x", "y", "z")


class CadFactsError(ValueError):
    """The facts are not a ``render.cad_facts.v1`` document."""


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _check(id: str, ok: bool, value: Any, limit: Any, reason: str, where: list | None = None) -> dict[str, Any]:
    return {"id": id, "kind": "blocker", "status": "pass" if ok else "fail", "value": value, "limit": limit,
            "where": [] if ok else list(where or []), "tool": TOOL, **({} if ok else {"reason": reason})}


def spec_of(params: Mapping[str, Any]) -> dict[str, Any]:
    """The spec a ``cad.build`` call's params declare, with the defaults filled in (the thresholds of its report)."""
    spec: dict[str, Any] = {"volume_tolerance": float(params.get("volume_tolerance", VOLUME_TOLERANCE)),
                            "size_tolerance": float(params.get("size_tolerance", SIZE_TOLERANCE))}
    for key in ("volume", "size", "solids"):
        if params.get(key) is not None:
            spec[key] = params[key]
    return spec


def judge(facts: Any, spec: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The named checks of one part's facts against ``spec`` (``spec_of``), in the module docstring's order."""
    if not isinstance(facts, Mapping) or facts.get("schema") != SCHEMA:
        raise CadFactsError(f"facts are a {SCHEMA} object")
    checks = [_check("valid", facts.get("valid") is True, facts.get("valid"), True,
                     "OCCT finds the B-rep invalid (a self-crossing, a broken face or edge)")]
    solids = facts.get("solids") or 0
    want = spec.get("solids")
    checks.append(_check("solid", solids >= 1 and (want is None or solids == want), solids,
                         want if want is not None else ">= 1",
                         "the part holds no solid (a face or shell alone is not a part)" if solids < 1
                         else f"the part holds {solids} solids, the spec {want}"))
    mesh = facts.get("mesh") or {}
    open_shells = facts.get("open_shells") or 0
    tight = open_shells == 0 and mesh.get("closed") is True
    checks.append(_check("watertight", tight, {"open_shells": open_shells, "boundary_edges": mesh.get("boundary_edges"),
                                               "nonmanifold_edges": mesh.get("nonmanifold_edges")}, 0,
                         "the part is not closed: an open shell, or an STL edge not shared by exactly two triangles",
                         [{"open_shells": open_shells, "boundary_edges": mesh.get("boundary_edges"),
                           "nonmanifold_edges": mesh.get("nonmanifold_edges")}]))
    volume = facts.get("volume")
    target = spec.get("volume")
    tolerance = spec["volume_tolerance"]
    if not _number(volume) or volume <= 0:
        checks.append(_check("volume", False, volume, "> 0", "the part encloses no positive volume"))
    elif target is None:
        checks.append(_check("volume", True, volume, "> 0", ""))
    else:
        error = abs(volume - target) / target
        checks.append(_check("volume", error <= tolerance, volume, {"spec": target, "tolerance": tolerance},
                             f"the volume is {volume:g}, {error:.2%} from the spec's {target:g}",
                             [{"volume": volume, "spec": target, "error": round(error, 6)}]))
    bounds = facts.get("bounds")
    size = (bounds or {}).get("size") if isinstance(bounds, Mapping) else None
    finite = isinstance(size, list) and len(size) == 3 and all(_number(v) for v in size)
    want_size = spec.get("size")
    if not finite:
        checks.append(_check("bounds", False, bounds, "finite", "the part has no finite bounds"))
    elif want_size is None:
        checks.append(_check("bounds", True, size, "finite", ""))
    else:
        off = [{"axis": AXES[i], "size": size[i], "spec": want_size[i]} for i in range(min(3, len(want_size)))
               if abs(size[i] - want_size[i]) > spec["size_tolerance"]]
        checks.append(_check("bounds", not off, size, {"spec": list(want_size), "tolerance": spec["size_tolerance"]},
                             "an extent is off the spec: " + ", ".join(f"{o['axis']} {o['size']:g} not {o['spec']:g}"
                                                                      for o in off), off))
    shown = facts.get("preview") or {}
    checks.append(_check("preview", bool(shown.get("file")), shown.get("file") or shown.get("error"), "preview.png",
                         f"F3D drew no preview: {shown.get('error')}"))
    return checks


def metrics(op: str, facts: Mapping[str, Any], params: Mapping[str, Any], rr: Any, *,
            inputs: Mapping[str, str] | None = None, code_digest: str = "") -> dict[str, Any]:
    """The ``studio.report.v1`` document of one part (``rr`` is ``render/run_record.py``), carrying the facts."""
    spec = spec_of(params)
    return rr.metrics_doc(op, inputs=dict(inputs or {}), thresholds=spec, checks=judge(facts, spec),
                          code_digest=code_digest or rr.digest(spec), kind="cad_facts", extra={"facts": dict(facts)})
