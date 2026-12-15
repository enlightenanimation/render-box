"""RoboVerse native bundle: three files a task (``model.xml``, ``init.npz``, ``goal.json``) that RoboVerse replays
on its MuJoCo backend. The bundle has no place for a goal that is not a list of named predicates, for start rows
that edit the model, or for a scene in several files, so each of those is refused by name."""
from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import doc, dump, frozen_starts, name_of, named_refusals, npz_of


def _goal(node: Any) -> list[list[Any]]:
    if isinstance(node, Mapping) and isinstance(node.get("and"), list):
        return [pair for child in node["and"] for pair in _goal(child)]
    if not isinstance(node, Mapping) or "atom" not in node:
        raise RenderRefusal("ROBOVERSE_GOAL", "the bundle's goal is a plain list of predicates: it cannot say or, not or a count")
    atom = node["atom"]
    if atom in ("on", "in"):
        return [[atom.capitalize(), [name_of(node.get("a"))[1], str(node.get("region"))]]]
    if atom == "joint":
        lo, hi = node.get("lo", node.get("gt")), node.get("hi")  # gt is the open-ended band above
        if isinstance(lo, (int, float)) and lo > 0:
            return [["Open", [str(node.get("joint"))]]]
        if isinstance(hi, (int, float)) and isinstance(lo, (int, float)) and lo <= 0:
            return [["Close", [str(node.get("joint"))]]]
    raise RenderRefusal("ROBOVERSE_GOAL", f"the bundle's goal has no predicate for the atom {atom!r}: export a task class instead")


@named_refusals("RoboVerse")
def export(files: Mapping[str, bytes]) -> dict[str, bytes]:
    """``{path: bytes}`` of ``<id>/model.xml``, ``init.npz``, ``goal.json`` and ``notes.json``."""
    env = doc(files, "env/env.json")
    success = doc(files, "hidden/success.json")
    scene = files.get("env/scene.xml")
    if scene is None:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "the bundle needs env/scene.xml")
    held, rows, shapes = frozen_starts(files)
    if b"<include" in scene:
        raise RenderRefusal("ROBOVERSE_SCENE_IN_PARTS", "the scene includes other files: flatten it to one model first, which needs the simulator")
    edits = sorted(name for name in shapes if name != "states")
    if edits:
        raise RenderRefusal("ROBOVERSE_MODEL_EDITS", f"start rows that edit the model ({', '.join(edits)}) have no place in the bundle")
    goal = _goal(success.get("success"))
    root = str(env.get("id"))
    out = {f"{root}/model.xml": scene, f"{root}/init.npz": files[held] if held.endswith(".npz") else npz_of(json.loads(files[held])), f"{root}/goal.json": dump(goal)}
    for path, data in files.items():  # meshes and textures the scene names stay beside it
        if path.startswith("env/assets/"):
            out[f"{root}/{path[4:]}"] = data
    out[f"{root}/notes.json"] = dump({
        "starts": rows, "starts_from": held, "state_width": shapes["states"][1], "predicates": [pair[0] for pair in goal],
        "assumed": ["a joint goal with a positive lower bound is Open, one reaching zero or below is Close",
                    "a joint's own name stands for the region RoboVerse names"],
        "unverified": ["the array name inside init.npz", "no RoboVerse loader has read this bundle"]})
    return out
