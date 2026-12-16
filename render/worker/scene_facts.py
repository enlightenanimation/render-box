"""A Blender scene's facts, judged: what ``blender.check`` reports for a file and what every Blender session call
reports for its live scene.

``blender_facts.py`` runs inside Blender and collects the raw facts (``render.scene_facts.v1``); this module, with no
``bpy``, turns them into named checks in a ``studio.report.v1`` envelope (``run_record.metrics_doc``), so a model reads
one small document instead of the scene. The raw document::

    {"schema": "render.scene_facts.v1", "blender", "file", "scene", "frame", "frame_range": [s, e], "fps",
     "engine", "unit_scale", "camera": <active camera name or null>,
     "objects": {"count", "by_type": {TYPE: n}},
     "meshes": [{"name", "verts", "faces", "scale": [3], "det", "dims": [3], "slots", "empty_slots",
                 "checked", "closed", "volume"}],        # volume: signed, object space, from its own faces
     "materials": {"count", "unused": [names], "without": [mesh objects with no material]},
     "images": [{"name", "path", "packed", "exists"}], "libraries": [{"name", "path", "exists"}],
     "bounds": {"min": [3], "max": [3]} or null,         # world space, every renderable mesh; null: none;
                                                          # {"min": null, "max": null, "broken": true}: a NaN vertex
     "cameras": [{"name", "lens_mm", "sensor_mm", "location": [3], "clip": [near, far]}],
     "lights": [{"name", "type", "energy_w", "location": [3]}], "world_strength": number or null,
     "truncated": {"meshes", "images"}, "budget": {"verts_checked", "verts_skipped"}, "collect_s"}

Checks (ids are stable; a blocker fails the verdict, a warning does not):

- ``missing_textures`` (blocker): an image read from a file that is neither packed nor on disk renders pink.
- ``missing_libraries`` (blocker): a linked library whose file is gone leaves its objects empty.
- ``active_camera`` (blocker): a scene with no active camera cannot render.
- ``bounds`` (blocker): the renderable meshes' bounds are finite (a NaN or a 1e30 vertex breaks every frame).
- ``unapplied_scale`` (warning): a mesh object scaled other than 1 (modifiers, physics, bevels and exports read the
  unapplied scale); a negative scale is named as mirrored.
- ``flipped_normals`` (warning): a closed mesh whose own faces enclose a negative volume points its normals inward
  (inside out); a mesh too large for the budget, or not closed, is not judged. A mirrored object (negative scale) is
  not inside out, since Blender flips its normals back when it renders; ``unapplied_scale`` names it.
- ``no_material`` (warning): a mesh object with no material renders the default grey.
- ``lighting`` (warning): no light objects and a world that gives no light.

Nothing here opens a file; ``judge`` takes the dict and ``metrics`` wraps it. The compact ``facts`` copy a metrics
document carries keeps every count and at most ``LIST_MAX`` names a list, so the call's record stays small.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

SCHEMA = "render.scene_facts.v1"
#: A scale counts as applied within this of 1 on every axis.
SCALE_TOLERANCE = 1e-4
#: Bounds past this (metres, or scene units) are a broken vertex, not a scene.
BOUNDS_LIMIT = 1e7
#: The most names any list in the compact copy keeps.
LIST_MAX = 24
TOOL = "blender_facts"
THRESHOLDS = {"scale_tolerance": SCALE_TOLERANCE, "bounds_limit": BOUNDS_LIMIT}


class FactsError(ValueError):
    """The raw facts are not a ``render.scene_facts.v1`` document."""


def _rows(doc: Mapping[str, Any], key: str) -> list[Mapping[str, Any]]:
    rows = doc.get(key) or []
    if not isinstance(rows, list) or not all(isinstance(r, Mapping) for r in rows):
        raise FactsError(f"facts.{key} is a list of objects")
    return rows


def _check(id: str, kind: str, bad: Sequence[Mapping[str, Any]], *, value: Any = None, limit: Any = 0,
           reason: str | None = None) -> dict[str, Any]:
    return {"id": id, "kind": kind, "status": "fail" if bad else "pass",
            "value": len(bad) if value is None else value, "limit": limit,
            "where": [dict(b) for b in bad[:LIST_MAX]], "tool": TOOL,
            **({"reason": reason} if reason and bad else {})}


def _finite(values: Any) -> bool:
    return isinstance(values, list) and len(values) == 3 and all(
        isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and abs(v) <= BOUNDS_LIMIT
        for v in values)


def judge(doc: Any) -> list[dict[str, Any]]:
    """The named checks of one raw facts document, in the order the module docstring lists them."""
    if not isinstance(doc, Mapping) or doc.get("schema") != SCHEMA:
        raise FactsError(f"facts are a {SCHEMA} object")
    meshes, images, libraries = _rows(doc, "meshes"), _rows(doc, "images"), _rows(doc, "libraries")
    checks = []
    missing = [{"image": i.get("name"), "path": i.get("path")} for i in images
               if not i.get("packed") and i.get("exists") is False]
    checks.append(_check("missing_textures", "blocker", missing,
                         reason="an image read from a file that is not packed and not on disk renders pink"))
    gone = [{"library": lib.get("name"), "path": lib.get("path")} for lib in libraries if lib.get("exists") is False]
    checks.append(_check("missing_libraries", "blocker", gone, reason="a linked library's file is missing"))
    camera = doc.get("camera")
    checks.append(_check("active_camera", "blocker", [] if camera else [{"scene": doc.get("scene")}],
                         value=camera, limit="a camera", reason="the scene has no active camera"))
    bounds = doc.get("bounds")   # None: no renderable mesh, nothing to bound
    broken = isinstance(bounds, Mapping) and not (_finite(bounds.get("min")) and _finite(bounds.get("max")))
    checks.append(_check("bounds", "blocker", [{"bounds": bounds}] if broken else [],
                         value=bounds, limit=BOUNDS_LIMIT, reason="a mesh has a vertex that is not finite or is "
                         f"beyond {BOUNDS_LIMIT:g} units"))
    scaled = []
    for m in meshes:
        scale = m.get("scale")
        if isinstance(scale, list) and len(scale) == 3 and any(abs(abs(s) - 1) > SCALE_TOLERANCE or s < 0
                                                                for s in scale):
            scaled.append({"object": m.get("name"), "scale": scale, **({"mirrored": True} if (m.get("det") or 0) < 0
                                                                       else {})})
    checks.append(_check("unapplied_scale", "warning", scaled, limit=SCALE_TOLERANCE,
                         reason="apply the scale (Ctrl+A) before modifiers, physics or export read it"))
    inside_out = [{"object": m.get("name"), "volume": m.get("volume")} for m in meshes
                  if m.get("checked") and m.get("closed") and isinstance(m.get("volume"), (int, float))
                  and m["volume"] < 0]
    checks.append(_check("flipped_normals", "warning", inside_out,
                         reason="a closed mesh encloses a negative volume: its normals point inward"))
    bare = [{"object": name} for name in (doc.get("materials") or {}).get("without") or []]
    checks.append(_check("no_material", "warning", bare, reason="a mesh object with no material renders grey"))
    lights = _rows(doc, "lights")
    strength = doc.get("world_strength")
    dark = not lights and not (isinstance(strength, (int, float)) and strength > 0)
    checks.append(_check("lighting", "warning", [{"lights": 0, "world_strength": strength}] if dark else [],
                         value=len(lights), limit=1, reason="no light objects and a world that gives no light"))
    return checks


def _names(rows: Sequence[Any], key: str = "name") -> list[Any]:
    return [r.get(key) if isinstance(r, Mapping) else r for r in list(rows)[:LIST_MAX]]


def compact(doc: Mapping[str, Any]) -> dict[str, Any]:
    """The facts a model reads back in a call's record: every count, the scene's frame and units, the bounds, each
    camera and light, and at most ``LIST_MAX`` names a list."""
    meshes = list(doc.get("meshes") or [])
    materials = doc.get("materials") or {}
    return {"schema": SCHEMA, "scene": doc.get("scene"), "frame": doc.get("frame"), "frame_range": doc.get("frame_range"),
            "fps": doc.get("fps"), "engine": doc.get("engine"), "unit_scale": doc.get("unit_scale"),
            "camera": doc.get("camera"), "objects": doc.get("objects"),
            "meshes": {"count": len(meshes), "verts": sum(int(m.get("verts") or 0) for m in meshes),
                       "faces": sum(int(m.get("faces") or 0) for m in meshes), "names": _names(meshes)},
            "materials": {"count": materials.get("count"), "unused": _names(materials.get("unused") or [], ""),
                          "without": _names(materials.get("without") or [], "")},
            "images": {"count": len(doc.get("images") or []), "packed": sum(1 for i in doc.get("images") or []
                                                                             if i.get("packed"))},
            "bounds": doc.get("bounds"), "cameras": list(doc.get("cameras") or [])[:LIST_MAX],
            "lights": list(doc.get("lights") or [])[:LIST_MAX], "world_strength": doc.get("world_strength"),
            "truncated": doc.get("truncated"), "budget": doc.get("budget"), "collect_s": doc.get("collect_s")}


def metrics(op: str, doc: Mapping[str, Any], rr: Any, *, inputs: Mapping[str, str] | None = None,
            code_digest: str = "") -> dict[str, Any]:
    """The ``studio.report.v1`` document of one scene's facts (``rr`` is ``render/run_record.py``), carrying the
    compact facts as ``facts``."""
    checks = judge(doc)
    return rr.metrics_doc(op, inputs=dict(inputs or {}), thresholds=THRESHOLDS, checks=checks,
                          code_digest=code_digest or rr.digest(THRESHOLDS), kind="scene_facts",
                          extra={"facts": compact(doc)})
