"""MolmoSpaces episodes for a home package: the house model as it is and one episode file for each start, in the
benchmark's task forms (pick, pick and place, open or close). MolmoSpaces runs the same simulator and the same
z-up poses, so nothing is turned. The poses are an input, as for Habitat: ``starts`` is one mapping for each
episode, a body name to its seven numbers, with the robot's base under ``robot_base``; ``robot_qpos`` (joint
positions by move group) and ``joints`` (a joint name to its position) are read when a start carries them.

The episode is MolmoSpaces' ``EpisodeSpec`` (``molmo_spaces/evaluation/benchmark_schema.py``): its runner loads the
house by scene dataset and house index from its own store, so the caller names the dataset the house belongs to."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ..protocol import RenderRefusal
from . import doc, dump, module_name, name_of

TASKS = "molmo_spaces.tasks"


def _task(node: Any, objects: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The nearest task form of a goal: one placing atom, or one joint atom."""
    atoms = node.get("and") if isinstance(node, Mapping) and isinstance(node.get("and"), list) else [node]
    atoms = [atom for atom in atoms if isinstance(atom, Mapping) and atom.get("atom") != "static"]
    if len(atoms) != 1 or "atom" not in atoms[0]:
        raise RenderRefusal("MOLMOSPACES_GOAL", "an episode holds one task: the goal must be one placing or one joint atom")
    atom = atoms[0]
    if atom["atom"] in ("on", "in"):
        return {"task_cls": f"{TASKS}.pick_and_place_task.PickAndPlaceTask", "task_type": "pick_and_place",
                "pickup_obj_name": name_of(atom.get("a"))[1], "place_receptacle_name": str(atom.get("region"))}
    if atom["atom"] == "height":
        return {"task_cls": f"{TASKS}.pick_task.PickTask", "task_type": "pick", "pickup_obj_name": name_of(atom.get("a"))[1]}
    if atom["atom"] == "joint":
        joint = str(atom.get("joint"))
        holder = next((str(item.get("name")) for item in objects if joint in (item.get("joints") or [])), None)
        if holder is None:
            raise RenderRefusal("MOLMOSPACES_GOAL", f"the open or close task names the object that holds the joint, and env/objects.json "
                                f"lists none with the joint {joint!r}")
        lo = atom.get("lo")
        return {"task_cls": f"{TASKS}.open_close_task.OpenCloseTask", "task_type": "open" if isinstance(lo, (int, float)) and lo > 0 else "close",
                "pickup_obj_name": holder, "articulation_object_name": holder, "joint_name": joint}
    raise RenderRefusal("MOLMOSPACES_GOAL", f"no task form holds the atom {atom['atom']!r}")


def _seven(start: Mapping[str, Any], name: str, number: int) -> list[float]:
    pose = start.get(name)
    if not isinstance(pose, Sequence) or len(pose) != 7:
        raise RenderRefusal("MOLMOSPACES_POSE", f"start {number} has no pose of seven numbers for {name}")
    return [float(n) for n in pose]


def export(files: Mapping[str, bytes], starts: Sequence[Mapping[str, Any]], *, scene_dataset: str, house: int = 0,
           img_resolution: Sequence[int] | None = None) -> dict[str, bytes]:
    """``{path: bytes}`` of ``<name>.xml``, ``benchmark/house_<n>/episode_<8 digits>.json`` and ``notes.json``."""
    env, robot = doc(files, "env/env.json"), doc(files, "env/robot.json")
    objects = (doc(files, "env/objects.json", required=False) or {}).get("objects") or []
    task = _task(doc(files, "hidden/success.json").get("success"), objects)
    instructions = (doc(files, "env/task.json", required=False) or {}).get("instructions") or [""]
    cameras = (doc(files, "env/observe.json", required=False) or {}).get("cameras") or []
    if not starts:
        raise RenderRefusal("MOLMOSPACES_NO_START", "an episode needs a start")
    if not scene_dataset:
        raise RenderRefusal("MOLMOSPACES_SCENE", "name the MolmoSpaces scene dataset the house index belongs to")
    if img_resolution is None:
        img_resolution = next(((camera["width"], camera["height"]) for camera in cameras
                               if isinstance(camera, Mapping) and isinstance(camera.get("width"), int) and isinstance(camera.get("height"), int)), None)
    if img_resolution is None or len(img_resolution) != 2:
        raise RenderRefusal("MOLMOSPACES_RESOLUTION", "an episode states its image size: give img_resolution, or a camera with width and height")
    name = module_name(env.get("id"))
    out = {f"{name}.xml": files["env/scene.xml"]}
    for number, start in enumerate(starts):
        poses = {str(body): _seven(start, body, number) for body in start if body not in ("robot_base", "robot_qpos", "joints")}
        spec = dict(task, robot_base_pose=_seven(start, "robot_base", number))
        spec["pickup_obj_start_pose"] = _seven(start, spec["pickup_obj_name"], number)
        if "place_receptacle_name" in spec:
            spec["place_receptacle_start_pose"] = _seven(start, spec["place_receptacle_name"], number)
        if "joint_name" in spec:
            position = (start.get("joints") or {}).get(spec["joint_name"])
            if isinstance(position, bool) or not isinstance(position, (int, float)):
                raise RenderRefusal("MOLMOSPACES_POSE", f"start {number} has no position for the joint {spec['joint_name']}")
            spec["joint_start_position"] = float(position)
        qpos = start.get("robot_qpos") if isinstance(start.get("robot_qpos"), Mapping) else {}
        out[f"benchmark/house_{house}/episode_{number:08d}.json"] = dump({
            "house_index": int(house), "scene_dataset": str(scene_dataset), "data_split": "val", "seed": None,
            "robot": {"robot_name": str(robot.get("robot", "")), "init_qpos": {str(group): [float(n) for n in row] for group, row in qpos.items()}},
            "img_resolution": [int(n) for n in img_resolution], "cameras": [],
            "scene_modifications": {"added_objects": {}, "primitive_objects": {}, "object_poses": poses, "removed_objects": []},
            "task": spec, "task_relevant_objects": sorted({spec["pickup_obj_name"], *([spec["place_receptacle_name"]] if "place_receptacle_name" in spec else [])}),
            "language": {"task_description": str(instructions[0])}})
    out["notes.json"] = dump({"episodes": len(starts), "task_cls": task["task_cls"], "form": "EpisodeSpec, one file an episode",
                              "not_exported": ["cameras: a camera needs MolmoSpaces' own fields (pose, up, forward, field of view), so none is written",
                                               "the house: the runner loads the house of that index from the named scene dataset, and the model here is for reference",
                                               "success thresholds and the joint's goal position: the task class's defaults stand"],
                              "assumed": ["robot.robot_name is a name MolmoSpaces registers", "an empty init_qpos leaves the robot at its default"],
                              "unverified": ["no MolmoSpaces runner has loaded these episodes"]})
    return out
