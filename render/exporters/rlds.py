"""RLDS episodes: a rollout record becomes one table of steps an episode in the layout Open X-Embodiment datasets
use (``observation``, ``action``, ``reward``, ``discount``, ``is_first``, ``is_last``, ``is_terminal``,
``language_instruction``), with the TensorFlow Datasets builder that reads them. The tables are arrays by path;
``npz_bytes`` makes each a file where NumPy is. Building the dataset needs TensorFlow Datasets, somewhere else."""
from __future__ import annotations

import io
from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import class_name, doc, dump, module_name
from .demonstrations import episodes


def rlds(files: Mapping[str, bytes], record: Mapping[str, Any], *, only_success: bool = False) -> dict[str, Any]:
    """``{path: arrays or bytes}``: ``episodes/episode_<n>.npz`` as arrays by name, the builder module and notes."""
    import numpy as np

    env = doc(files, "env/env.json")
    task = doc(files, "env/task.json", required=False) or {}
    name = module_name(env.get("id"))
    instruction = str((task.get("instructions") or [""])[0])
    rows = episodes(record, only_success=only_success)
    for needed in ("observations", "rewards"):
        if needed not in rows[0]:
            raise RenderRefusal(f"DEMO_{needed.upper()}_NOT_RECORDED", f"RLDS needs each step's {needed} and the rollout record holds none")
    out: dict[str, Any] = {}
    for count, row in enumerate(rows):
        steps = row["steps"]
        last = np.zeros(steps, bool)
        last[-1] = True
        out[f"{name}/episodes/episode_{count:06d}.npz"] = {
            "observation": np.asarray(row["observations"][:steps], "float32"), "action": np.asarray(row["actions"], "float32"),
            "reward": np.asarray(row["rewards"], "float32"), "discount": np.ones(steps, "float32"),
            "is_first": np.arange(steps) == 0, "is_last": last, "is_terminal": last & row["success"],
            "success": np.array(row["success"]), "source_episode": np.array(row["index"])}
    first = out[f"{name}/episodes/episode_000000.npz"]
    width, actions = first["observation"].shape[1:], first["action"].shape[1:]
    builder = f'''"""RLDS dataset {name}, written from the environment package {env.get("id")}."""
import glob
import os

import numpy as np
import tensorflow_datasets as tfds

INSTRUCTION = {instruction!r}


class {class_name(env.get("id"))}(tfds.core.GeneratorBasedBuilder):
    VERSION = tfds.core.Version("1.0.0")
    RELEASE_NOTES = {{"1.0.0": "Written from the environment package."}}

    def _info(self):
        return self.dataset_info_from_configs(features=tfds.features.FeaturesDict({{
            "steps": tfds.features.Dataset({{
                "observation": tfds.features.FeaturesDict({{"state": tfds.features.Tensor(shape={tuple(width)!r}, dtype=np.float32)}}),
                "action": tfds.features.Tensor(shape={tuple(actions)!r}, dtype=np.float32),
                "reward": tfds.features.Scalar(dtype=np.float32),
                "discount": tfds.features.Scalar(dtype=np.float32),
                "is_first": tfds.features.Scalar(dtype=np.bool_),
                "is_last": tfds.features.Scalar(dtype=np.bool_),
                "is_terminal": tfds.features.Scalar(dtype=np.bool_),
                "language_instruction": tfds.features.Text(),
            }}),
            "episode_metadata": tfds.features.FeaturesDict({{
                "file_path": tfds.features.Text(),
                "success": tfds.features.Scalar(dtype=np.bool_),
            }}),
        }}))

    def _split_generators(self, dl_manager):
        return {{"train": self._generate_examples(os.path.join(os.path.dirname(__file__), "episodes", "episode_*.npz"))}}

    def _generate_examples(self, pattern):
        for path in sorted(glob.glob(pattern)):
            with np.load(path) as data:
                steps = [{{"observation": {{"state": data["observation"][i]}}, "action": data["action"][i],
                          "reward": data["reward"][i], "discount": data["discount"][i], "is_first": bool(data["is_first"][i]),
                          "is_last": bool(data["is_last"][i]), "is_terminal": bool(data["is_terminal"][i]),
                          "language_instruction": INSTRUCTION}} for i in range(len(data["action"]))]
                yield os.path.basename(path), {{"steps": steps, "episode_metadata": {{"file_path": os.path.basename(path), "success": bool(data["success"])}}}}
'''
    out[f"{name}/{name}_dataset_builder.py"] = builder.encode()
    out[f"{name}/notes.json"] = dump({
        "dataset": name, "episodes": len(rows), "steps": int(sum(row["steps"] for row in rows)), "only_success": only_success,
        "layout": "one step an action: the observation before it, the reward after it; the observation after the last action is not written",
        "not_expressed": ["camera images: the record holds the observation vector only", "the episode's simulator states"],
        "unverified": ["no TensorFlow Datasets has built this dataset"]})
    return out


def npz_bytes(arrays: Mapping[str, Any]) -> bytes:
    """One episode's arrays as an ``.npz`` file."""
    import numpy as np

    buffer = io.BytesIO()
    np.savez(buffer, **arrays)
    return buffer.getvalue()
