"""Demonstration and episode writers: the record of a batch of rollouts of a robot environment package becomes
the dataset forms policies are trained from. Four forms: robomimic's demonstration file, D4RL's flat arrays,
Minari's episode file and LeRobot's tables.

The record is the arrays ``env.rollout`` saves, by name: ``steps``, ``success`` and ``diverged`` per episode,
``states`` [E, T, D] and ``actions`` [E, T, A] padded after each episode's end. Two more are read when a record
carries them and are never invented: ``rewards`` [E, T] and ``observations`` [E, T or T + 1, O]. A form that
needs one the record lacks is refused by name.

Each form is first a plain tree of arrays, which needs numpy alone; ``hdf5_bytes`` and ``parquet_bytes`` turn a
tree or a table into the file, and need h5py and pyarrow where they run. Nothing here loads a benchmark: the
benchmark's own reader checks the file somewhere else."""
from __future__ import annotations

import io
import json
from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import doc, dump

ATTRS = "@"  # the key of a group's attributes in a tree
INDEX = "@index"  # the key naming the column a table is indexed by, where its reader looks rows up by index
#: The dataset version written to Minari's metadata: the reader refuses a version outside its supported set.
MINARI_VERSION = "0.5.0"


def _np() -> Any:
    import numpy

    return numpy


def _facts(files: Mapping[str, bytes]) -> dict[str, Any]:
    env = doc(files, "env/env.json")
    task = doc(files, "env/task.json", required=False) or {}
    robot = doc(files, "env/robot.json", required=False) or {}
    observe = doc(files, "env/observe.json", required=False) or {}
    keys = [key for key in observe.get("keys", []) if not key.get("privileged")]
    instructions = [str(text) for text in task.get("instructions", [])]
    return {"id": str(env.get("id")), "env_name": f"rb/{env.get('id')}-v0", "control_hz": env.get("control_hz"),
            "horizon": env.get("horizon"), "instruction": instructions[0] if instructions else "",
            "robot": str(robot.get("robot", "")), "action": robot.get("action") or {}, "controller": (robot.get("controller") or {}).get("type"),
            "observation_names": [f"{key.get('name')}[{index}]" for key in keys for index in range(int(key.get("dim", 0)))]}


def episodes(record: Mapping[str, Any], *, only_success: bool = False) -> list[dict[str, Any]]:
    """The record as one entry per episode, cut to its own length. A diverged episode is never a demonstration."""
    np = _np()
    for name in ("steps", "success", "states", "actions"):
        if name not in record:
            raise RenderRefusal("DEMO_RECORD_MISSING", f"the rollout record holds no {name}: record the rollouts with their states")
    steps = np.asarray(record["steps"]).astype(int)
    success = np.asarray(record["success"]).astype(bool)
    diverged = np.asarray(record["diverged"]).astype(bool) if "diverged" in record else np.zeros(len(steps), bool)
    states, actions = np.asarray(record["states"]), np.asarray(record["actions"])
    if states.ndim != 3 or actions.ndim != 3 or not len(states) == len(actions) == len(steps) == len(success):
        raise RenderRefusal("DEMO_RECORD_MISSING", "states and actions must be [episodes, steps, width] and as many as steps")
    out = []
    for index in range(len(steps)):
        count = int(steps[index])
        if diverged[index] or count < 1 or (only_success and not success[index]):
            continue
        if count > actions.shape[1] or not np.isfinite(actions[index, :count]).all() or not np.isfinite(states[index, :count]).all():
            raise RenderRefusal("DEMO_RECORD_MISSING", f"episode {index} says {count} steps and its record does not hold them")
        entry = {"index": index, "steps": count, "success": bool(success[index]),
                 "states": states[index, :count], "actions": actions[index, :count]}
        if "rewards" in record:
            entry["rewards"] = np.asarray(record["rewards"])[index, :count].astype("float64")
        if "observations" in record:
            rows = np.asarray(record["observations"])[index]
            entry["observations"] = rows[:count + 1] if rows.shape[0] > actions.shape[1] else rows[:count]
        out.append(entry)
    if not out:
        raise RenderRefusal("DEMO_NO_EPISODES", "no episode of the record can be written" + (": none succeeded" if only_success else ""))
    return out


def _need(rows: list[dict[str, Any]], name: str, form: str) -> None:
    if name not in rows[0]:
        raise RenderRefusal(f"DEMO_{name.upper()}_NOT_RECORDED", f"{form} needs each step's {name} and the rollout record holds none")


def _ends(row: dict[str, Any], horizon: Any) -> tuple[Any, Any]:
    """Where an episode ended by its task (terminations) and where it was cut (truncations). Every episode ends in
    one of the two: D4RL's readers split the flat arrays on them, so an unmarked end would join two episodes."""
    np = _np()
    terminations, truncations = np.zeros(row["steps"], bool), np.zeros(row["steps"], bool)
    if row["success"]:
        terminations[-1] = True
    else:
        truncations[-1] = True
    return terminations, truncations


def robomimic(files: Mapping[str, bytes], record: Mapping[str, Any], *, only_success: bool = True,
              valid_every: int = 10) -> dict[str, Any]:
    """robomimic's file: ``data/demo_<n>`` with states, actions, rewards and dones, and ``mask`` splits.
    Rewards not recorded are the sparse task reward: 1 on the step a successful episode ends. The observation
    vector is ``obs/flat``, the key robomimic's Gym wrapper returns; ``next_obs/flat`` is written when the record
    holds the observation after the last step."""
    np = _np()
    facts, rows = _facts(files), episodes(record, only_success=only_success)
    scene = files.get("env/scene.xml", b"").decode("utf-8", "replace")
    data: dict[str, Any] = {}
    names = []
    for number, row in enumerate(rows):
        terminations, _ = _ends(row, facts["horizon"])
        demo: dict[str, Any] = {ATTRS: {"num_samples": row["steps"], "model_file": scene},
                                "states": row["states"], "actions": row["actions"],
                                "rewards": row.get("rewards", terminations.astype("float64")),
                                "dones": terminations.astype("int64")}
        if "observations" in row:
            demo["obs"] = {"flat": row["observations"][:row["steps"]]}
            if len(row["observations"]) == row["steps"] + 1:
                demo["next_obs"] = {"flat": row["observations"][1:]}
        data[f"demo_{number}"] = demo
        names.append(f"demo_{number}")
    env_args = {"env_name": facts["env_name"], "type": 2,
                "env_kwargs": {"control_freq": facts["control_hz"], "horizon": facts["horizon"], "controller": facts["controller"]}}
    data[ATTRS] = {"total": int(sum(row["steps"] for row in rows)), "env_args": json.dumps(env_args, sort_keys=True)}
    valid = names[valid_every - 1::valid_every] if valid_every > 1 else []
    mask = {"train": np.array([name.encode() for name in names if name not in valid], dtype="S"),
            "valid": np.array([name.encode() for name in valid], dtype="S")}
    return {"data": data, "mask": mask}


def notes(files: Mapping[str, bytes], record: Mapping[str, Any], *, only_success: bool = True) -> bytes:
    """What a reader of the dataset must know and the file cannot say: which parts were recorded, which were made."""
    np = _np()
    rows = episodes(record, only_success=only_success)
    actions = np.concatenate([row["actions"] for row in rows])
    return dump({"env": _facts(files), "episodes": len(rows), "steps": int(len(actions)),
                 "source_episodes": [row["index"] for row in rows],
                 "rewards": "recorded" if "rewards" in rows[0] else "sparse: 1 on the step a successful episode ends",
                 "observations": "recorded" if "observations" in rows[0] else "not recorded: the file holds simulator states only",
                 "next_observations": "written" if "observations" in rows[0] and len(rows[0]["observations"]) == rows[0]["steps"] + 1
                 else "not written: load the file with next observations off",
                 "actions_within_unit_range": bool(np.abs(actions).max() <= 1.0),
                 "unverified": ["no benchmark reader has opened this file", "robomimic env type 2 (Gym) for a registered id"]})


def d4rl(files: Mapping[str, bytes], record: Mapping[str, Any]) -> dict[str, Any]:
    """D4RL's flat arrays, every episode end to end: observations, actions, rewards, terminals, timeouts."""
    np = _np()
    facts, rows = _facts(files), episodes(record)
    _need(rows, "observations", "the D4RL form")
    _need(rows, "rewards", "the D4RL form")
    ends = [_ends(row, facts["horizon"]) for row in rows]
    return {"observations": np.concatenate([row["observations"][:row["steps"]] for row in rows]),
            "actions": np.concatenate([row["actions"] for row in rows]),
            "rewards": np.concatenate([row["rewards"] for row in rows]),
            "terminals": np.concatenate([end[0] for end in ends]),
            "timeouts": np.concatenate([end[1] for end in ends]),
            "infos": {"qpos_qvel": np.concatenate([row["states"] for row in rows])}}


def _box(rows: Any, low: Any = None, high: Any = None) -> str:
    """The Box space of one row of ``rows``, in the text form Minari's ``deserialize_space`` reads."""
    np = _np()
    shape = tuple(rows.shape[1:])
    fit = lambda value, fill: np.asarray(value, "float64").tolist() if value is not None and np.shape(value) == shape \
        else np.full(shape, fill).tolist()  # noqa: E731
    return json.dumps({"type": "Box", "dtype": str(rows.dtype), "shape": list(shape), "low": fit(low, float("-inf")),
                       "high": fit(high, float("inf"))})


def minari(files: Mapping[str, bytes], record: Mapping[str, Any]) -> tuple[dict[str, Any], bytes]:
    """Minari's ``data/main_data.hdf5`` tree and its ``data/metadata.json``. Observations hold one more row than
    actions, so the record must carry the observation after the last step. The metadata carries what Minari's
    loader reads before any episode: the dataset version, the storage form and both spaces, so it never has to
    build the environment to learn them."""
    facts, rows = _facts(files), episodes(record)
    _need(rows, "observations", "the Minari form")
    _need(rows, "rewards", "the Minari form")
    tree: dict[str, Any] = {}
    for number, row in enumerate(rows):
        if len(row["observations"]) != row["steps"] + 1:
            raise RenderRefusal("DEMO_OBSERVATIONS_NOT_RECORDED",
                                "the Minari form needs the observation after the last step: one more row than actions")
        terminations, truncations = _ends(row, facts["horizon"])
        rewards = row["rewards"]
        tree[f"episode_{number}"] = {
            ATTRS: {"id": number, "total_steps": row["steps"], "rewards_sum": float(rewards.sum()),
                    "rewards_mean": float(rewards.mean()), "rewards_std": float(rewards.std()),
                    "rewards_max": float(rewards.max()), "rewards_min": float(rewards.min())},
            "observations": row["observations"], "actions": row["actions"], "rewards": rewards,
            "terminations": terminations, "truncations": truncations}
    metadata = {"dataset_id": f"rb/{facts['id']}/rollouts-v0", "total_episodes": len(rows),
                "total_steps": int(sum(row["steps"] for row in rows)), "minari_version": MINARI_VERSION, "data_format": "hdf5",
                "observation_space": _box(rows[0]["observations"]),
                "action_space": _box(rows[0]["actions"], facts["action"].get("low"), facts["action"].get("high")),
                "env_spec": json.dumps({"id": facts["env_name"], "max_episode_steps": facts["horizon"], "additional_wrappers": []},
                                       sort_keys=True)}
    return tree, dump(metadata)


def lerobot(files: Mapping[str, bytes], record: Mapping[str, Any], *, only_success: bool = True) -> dict[str, Any]:
    """LeRobot's tables as columns, and its ``meta/info.json``. ``parquet_bytes`` writes each table."""
    np = _np()
    facts, rows = _facts(files), episodes(record, only_success=only_success)
    _need(rows, "observations", "the LeRobot form")
    fps = facts["control_hz"]
    if not isinstance(fps, (int, float)) or fps <= 0:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/env.json has no control_hz to write as the frame rate")
    frames: dict[str, list[Any]] = {name: [] for name in ("observation.state", "action", "timestamp", "frame_index",
                                                           "episode_index", "index", "task_index", "next.done", "next.success")}
    table: dict[str, list[Any]] = {name: [] for name in ("episode_index", "length", "tasks", "dataset_from_index", "dataset_to_index",
                                                          "data/chunk_index", "data/file_index", "meta/episodes/chunk_index",
                                                          "meta/episodes/file_index")}
    total = 0
    for number, row in enumerate(rows):
        count = row["steps"]
        frames["observation.state"].extend(row["observations"][:count].astype("float32").tolist())
        frames["action"].extend(row["actions"].astype("float32").tolist())
        frames["timestamp"].extend((np.arange(count) / float(fps)).astype("float32").tolist())
        frames["frame_index"].extend(range(count))
        frames["episode_index"].extend([number] * count)
        frames["index"].extend(range(total, total + count))
        frames["task_index"].extend([0] * count)
        frames["next.done"].extend([False] * (count - 1) + [True])
        frames["next.success"].extend([False] * (count - 1) + [row["success"]])
        for name, value in (("episode_index", number), ("length", count), ("tasks", [facts["instruction"]]),
                            ("dataset_from_index", total), ("dataset_to_index", total + count), ("data/chunk_index", 0),
                            ("data/file_index", 0), ("meta/episodes/chunk_index", 0), ("meta/episodes/file_index", 0)):
            table[name].append(value)
        total += count
    width, action_width = len(frames["observation.state"][0]), len(frames["action"][0])
    names = facts["observation_names"] if len(facts["observation_names"]) == width else None
    features = {"observation.state": {"dtype": "float32", "shape": [width], "names": names},
                "action": {"dtype": "float32", "shape": [action_width], "names": None}}
    for name, kind in (("timestamp", "float32"), ("frame_index", "int64"), ("episode_index", "int64"), ("index", "int64"),
                       ("task_index", "int64"), ("next.done", "bool"), ("next.success", "bool")):
        features[name] = {"dtype": kind, "shape": [1], "names": None}
    info = {"codebase_version": "v3.0", "robot_type": facts["robot"], "fps": fps, "total_episodes": len(rows),
            "total_frames": total, "total_tasks": 1, "splits": {"train": f"0:{len(rows)}"}, "chunks_size": 1000,
            "data_files_size_in_mb": 100, "video_files_size_in_mb": 200, "video_path": None,
            "data_path": "data/chunk-{chunk_index:03d}/file-{file_index:03d}.parquet", "features": features}
    return {"meta/info.json": dump(info),
            "data/chunk-000/file-000.parquet": frames,
            "meta/episodes/chunk-000/file-000.parquet": table,
            "meta/tasks.parquet": {"task_index": [0], "task": [facts["instruction"]], INDEX: "task"}}  # LeRobot reads a task as its row's index


def hdf5_bytes(tree: Mapping[str, Any]) -> bytes:
    """A tree as one HDF5 file. Needs h5py where it runs."""
    try:
        import h5py
    except ImportError:
        raise RenderRefusal("EXPORT_LIBRARY_MISSING", "writing an HDF5 file needs h5py, which this machine does not carry") from None

    def fill(group: Any, node: Mapping[str, Any]) -> None:
        for name, value in node.items():
            if name == ATTRS:
                for key, attr in value.items():
                    group.attrs[key] = attr
            elif isinstance(value, Mapping):
                fill(group.create_group(name), value)
            else:
                group.create_dataset(name, data=value)

    buffer = io.BytesIO()
    with h5py.File(buffer, "w") as handle:
        fill(handle, tree)
    return buffer.getvalue()


def parquet_bytes(columns: Mapping[str, list[Any]]) -> bytes:
    """A table of columns as one Parquet file. Needs pyarrow where it runs, and pandas for a table that names its
    index column (``INDEX``), which is written the way pandas marks an index."""
    try:
        import pyarrow
        import pyarrow.parquet
    except ImportError:
        raise RenderRefusal("EXPORT_LIBRARY_MISSING", "writing a Parquet table needs pyarrow, which this machine does not carry") from None
    buffer = io.BytesIO()
    table = pyarrow.table({name: list(values) for name, values in columns.items() if name != INDEX})
    if columns.get(INDEX):
        try:
            table = pyarrow.Table.from_pandas(table.to_pandas().set_index(columns[INDEX]))
        except ImportError:
            raise RenderRefusal("EXPORT_LIBRARY_MISSING", "a table with an index column needs pandas, which this machine does not carry") from None
    pyarrow.parquet.write_table(table, buffer)
    return buffer.getvalue()
