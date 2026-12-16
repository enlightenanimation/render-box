"""Habitat rearrangement episodes: one ``RearrangeEpisode`` for each start of a package, as the gzipped JSON
Habitat's dataset reads. Habitat is y-up and takes each pose as a 4 by 4 row-major transform, so poses given
z-up as position and quaternion (w first) are turned here.

The poses are an input: ``starts`` is one mapping for each episode, a body or site name to its seven numbers.
Reading them out of the frozen simulator states needs the simulator, so that step happens where it runs. The
scene's own geometry does not convert: the caller names the Habitat scene the episodes play in."""
from __future__ import annotations

import gzip
import json
from collections.abc import Mapping, Sequence
from typing import Any

from ..protocol import RenderRefusal
from . import doc, dump, name_of


def transform(pose: Sequence[float]) -> list[list[float]]:
    """A z-up pose (x, y, z, then quaternion w, x, y, z when given) as Habitat's y-up 4 by 4 transform."""
    if len(pose) not in (3, 7) or not all(isinstance(n, (int, float)) and not isinstance(n, bool) for n in pose):
        raise RenderRefusal("HABITAT_POSE", "a pose is three numbers, or seven with its quaternion w first")
    x, y, z = (float(n) for n in pose[:3])
    w, i, j, k = (float(n) for n in pose[3:]) if len(pose) == 7 else (1.0, 0.0, 0.0, 0.0)
    norm = (w * w + i * i + j * j + k * k) ** 0.5
    if norm < 1e-9:
        raise RenderRefusal("HABITAT_POSE", "a quaternion of length zero turns nothing")
    w, i, j, k = w / norm, i / norm, j / norm, k / norm
    r = [[1 - 2 * (j * j + k * k), 2 * (i * j - k * w), 2 * (i * k + j * w)],
         [2 * (i * j + k * w), 1 - 2 * (i * i + k * k), 2 * (j * k - i * w)],
         [2 * (i * k - j * w), 2 * (j * k + i * w), 1 - 2 * (i * i + j * j)]]
    c = [[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]]  # ours to Habitat's: (x, y, z) is (x, z, -y)
    cr = [[sum(c[a][m] * r[m][b] for m in range(3)) for b in range(3)] for a in range(3)]
    turned = [[sum(cr[a][m] * c[b][m] for m in range(3)) for b in range(3)] for a in range(3)]
    moved = [x, z, -y]
    return [[round(turned[a][b], 9) + 0.0 for b in range(3)] + [round(moved[a], 9) + 0.0] for a in range(3)] + [[0.0, 0.0, 0.0, 1.0]]


def _goals(node: Any) -> list[tuple[str, str]]:
    """``(object, place)`` for each placing atom of a goal; anything else is listed in the notes."""
    if isinstance(node, Mapping) and isinstance(node.get("and"), list):
        return [pair for child in node["and"] for pair in _goals(child)]
    if isinstance(node, Mapping) and node.get("atom") in ("on", "in"):
        return [(name_of(node.get("a"))[1], str(node.get("region")))]
    if isinstance(node, Mapping) and node.get("atom") == "distance":
        return [(name_of(node.get("a"))[1], name_of(node.get("b"))[1])]
    return []


def export(files: Mapping[str, bytes], starts: Sequence[Mapping[str, Sequence[float]]], *, scene_id: str,
           scene_dataset_config: str = "default") -> dict[str, bytes]:
    """``{path: bytes}`` of ``<id>/episodes.json.gz`` and ``<id>/notes.json``."""
    env = doc(files, "env/env.json")
    objects = [item for item in doc(files, "env/objects.json").get("objects", []) if item.get("role") == "object"]
    success = doc(files, "hidden/success.json", required=False) or {}
    if not objects or not starts:
        raise RenderRefusal("HABITAT_NOTHING_TO_PLACE", "a rearrangement episode needs a movable object and a start")
    goals = _goals(success.get("success"))
    episodes = []
    for number, start in enumerate(starts):
        rigid, labels, targets, seen = [], {}, {}, {}
        for item in objects:
            name, template = str(item.get("name")), str(item.get("category") or item.get("name"))
            if name not in start:
                raise RenderRefusal("HABITAT_POSE", f"start {number} has no pose for {name}")
            rigid.append([f"{template}.object_config.json", transform(start[name])])
            labels[f"{template}_:{seen.get(template, 0):04d}"] = name  # Habitat numbers each template's instances from 0
            seen[template] = seen.get(template, 0) + 1
        handles = {name: handle for handle, name in labels.items()}
        for moved, place in goals:
            if moved in handles and place in start:
                targets[handles[moved]] = transform(start[place])
        episodes.append({"episode_id": str(number), "scene_id": scene_id, "scene_dataset_config": scene_dataset_config,
                         "additional_obj_config_paths": [], "start_position": [0.0, 0.0, 0.0],
                         "start_rotation": [0.0, 0.0, 0.0, 1.0], "ao_states": {}, "rigid_objs": rigid, "targets": targets,
                         "markers": [], "target_receptacles": [], "goal_receptacles": [], "name_to_receptacle": {},
                         "info": {"object_labels": labels}})
    root = str(env.get("id"))
    body = json.dumps({"config": None, "episodes": episodes}, sort_keys=True).encode()
    placed = sorted({moved for moved, _ in goals})
    return {f"{root}/episodes.json.gz": gzip.compress(body, mtime=0),
            f"{root}/notes.json": dump({
                "episodes": len(episodes), "scene_id": scene_id, "goal_objects": placed,
                "not_exported": ["the scene's geometry and its navigation mesh", "the robot's start: Habitat places it",
                                 "articulated fixture states", "goal atoms that place nothing"],
                "unverified": ["object config names are <category>.object_config.json", "no Habitat dataset has read this file"]})}
