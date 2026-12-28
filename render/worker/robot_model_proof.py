"""The bake's proof that a real robot keeps the integrator its file asks for once a package's scene holds it.

``python robot_model_proof.py``: for each arm of ``ARMS`` a small package is written whose stand-in is the real model's own
file without its ``<option>``, and ``rbenv.scene_model`` puts the real model in its place, as ``env.rollout`` does. The real
model must run, under the integrator its file names, and the arm, held at its home pose, must hold its last body still:
MuJoCo's attach drops the integrator, and under Euler at 2 ms the damping of the Panda's servos makes the hand
swing (2.5 mm in the second second, 23 Dec 2026).
One ``ROBOT_PROOF`` line an arm; exit 1 with the fault of the first arm that fails.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import mujoco  # noqa: E402
import numpy as np  # noqa: E402
import rbenv  # noqa: E402

#: The two arms the example packages run most whose files ask for an integrator: model folder, file, first and last body.
ARMS = (("franka_emika_panda", "panda.xml", "link0", "hand"), ("universal_robots_ur5e", "ur5e.xml", "base", "wrist_3_link"))
#: How far the last body may wander over the second second, in metres.
STILL_M = 0.0005

SCENE = """<mujoco model="proof"><option timestep="0.002"/>
<asset><model name="robot" file="assets/{file}"/></asset>
<worldbody><body name="mount"><attach model="robot" body="{first}" prefix="r_"/></body></worldbody></mujoco>"""


def package(root: Path, models: Path, model: str, file: str, first: str, home: mujoco.MjModel) -> dict:
    """``root`` as a package whose stand-in is the real file without its option, its meshes beside it; its robot.json."""
    source, assets = models / model, root / "env/assets"
    text = (source / file).read_text()
    shutil.copytree(source, assets, dirs_exist_ok=True)   # the meshes as the file asks for them, in its own mesh folder
    for name in re.findall(r'file="([^"]+)"', text):      # and beside it, where an include looks
        for found in source.rglob(name):
            (assets / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(found, assets / name)
    plain = re.sub(r"<option\b[^>]*/>|<option\b.*?</option>", "", text, flags=re.S)
    (assets / file).write_text(plain)
    (root / "env/scene.xml").write_text(SCENE.format(file=file, first=first))
    robot = {"robot": model, "actuators": [f"r_{home.actuator(k).name}" for k in range(home.nu)], "controller": {"type": "joint_position"},
             "stand_in": {"file": f"assets/{file}", "real_model": model, "real": {"model": model, "file": file}}}
    (root / "env/robot.json").write_text(json.dumps(robot))
    return robot


def wander(model: mujoco.MjModel, home: mujoco.MjModel, body: str) -> float:
    """How far ``body`` moves over the second second, the arm held at the real file's first keyframe."""
    data = mujoco.MjData(model)
    data.qpos[:], data.ctrl[:] = home.key_qpos[0], home.key_ctrl[0]
    steps, at = round(1 / model.opt.timestep), []
    for step in range(2 * steps):
        mujoco.mj_step(model, data)
        if step >= steps:
            at.append(data.body(body).xpos.copy())
    return float(np.linalg.norm(np.ptp(np.array(at), axis=0)))


def main() -> int:
    models = Path(os.environ.get("RENDER_ROBOT_MODELS", rbenv.ROBOT_MODELS))
    for model, file, first, last in ARMS:
        home = mujoco.MjModel.from_xml_path(str(models / model / file))
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            made, told = rbenv.scene_model(root, package(root, models, model, file, first, home))
        moved = wander(made, home, f"r_{last}")
        facts = {"model": model, "ran": told["ran"], "why": told.get("why"), "integrator": int(made.opt.integrator),
                 "asked": int(home.opt.integrator), "moved_m": round(moved, 6)}
        print("ROBOT_PROOF " + json.dumps(facts), flush=True)
        if told["ran"] != "real" or made.opt.integrator != home.opt.integrator or not moved <= STILL_M:
            print(f"{model} did not run as its file asks: {json.dumps(facts)}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
