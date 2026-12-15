"""Load and step every benchmark example package on the machine's real engines, one row a package.

Usage: python ci/benchmark_packages_step.py --out <dir> [--steps 200] [slug ...]
Shards by FARM_SHARD / FARM_SHARDS when set (a farm job). Each package writes ``<out>/<slug>.json``:
loads, steps done, reward finite, seconds a step, the robot that ran (``real``, ``stand_in``, ``scene``) and the
fault when one stops it. MuJoCo packages run ``rbenv.Core`` with a uniform random policy from seed 0, resetting
when an episode ends; answer packages are scored with their own metric (the sample oracle must pass); symbolic
packages are linted and exported to PDDL (nothing is simulated); a package with its own ``env/env.py`` is stepped
through that Gymnasium class.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import shutil
import subprocess
import tempfile
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.cwd()
EXAMPLES = ROOT / "skills/render-box-benchmark-environments/examples"
sys.path[:0] = [str(ROOT / "worker")]


def engine(name: str):
    """The engine's own module ``name`` as package ``render``, loaded from this folder (as ``images/bake.py`` does), so
    nothing above the engine's folder is read."""
    if "render" not in sys.modules:
        spec = importlib.util.spec_from_loader("render", loader=None, is_package=True)
        spec.submodule_search_locations = [str(ROOT)]
        sys.modules["render"] = importlib.util.module_from_spec(spec)
    return importlib.import_module(f"render.{name}")


def _engine(doc: dict) -> str:
    engine = doc.get("engine")
    return str(engine.get("name") if isinstance(engine, dict) else engine)


def step_mujoco(folder: Path, steps: int) -> dict:
    import numpy as np  # noqa: PLC0415

    import rbenv  # noqa: PLC0415

    started = time.perf_counter()
    core = rbenv.Core(folder)
    row = {"loads": True, "robot": core.robot_model, "load_s": round(time.perf_counter() - started, 3)}
    rng = np.random.default_rng(0)
    core.reset(seed=0)
    rewards, resets, diverged, done = [], 0, 0, 0
    clock = time.perf_counter()
    for _ in range(steps):
        _, reward, terminated, truncated, info = core.step(rng.uniform(core.low, core.high))
        rewards.append(float(reward))
        diverged += bool(info.get("diverged"))
        done += bool(info.get("success"))
        if terminated or truncated:
            core.reset(seed=int(rng.integers(2 ** 31)))
            resets += 1
    spent = time.perf_counter() - clock
    return {**row, "steps": steps, "reward_finite": all(math.isfinite(r) for r in rewards),
            "reward_mean": round(sum(rewards) / len(rewards), 4), "s_per_step": round(spent / steps, 6),
            "resets": resets, "diverged_steps": diverged, "success_steps": done}


def step_gym_file(folder: Path, steps: int) -> dict:
    import numpy as np  # noqa: PLC0415

    made = []
    if (folder / "env/generators").is_dir():   # the files a package's README makes (a terrain picture): made first
        scratch = Path(tempfile.mkdtemp(prefix=f"bench-{folder.name}-"))
        shutil.copytree(folder, scratch / folder.name)
        folder = scratch / folder.name
        for script in sorted((folder / "env/generators").glob("*.py")):
            subprocess.run([sys.executable, str(script), "0", str(folder / "env")], check=True, capture_output=True,
                           timeout=600)
            made.append(script.name)
    os.chdir(folder / "env")      # a package's own file opens its scene beside it
    spec = importlib.util.spec_from_file_location(f"pkg_{folder.name.replace('-', '_')}", folder / "env/env.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    import gymnasium as gym  # noqa: PLC0415

    classes = [v for v in vars(module).values() if isinstance(v, type) and issubclass(v, gym.Env) and v is not gym.Env]
    try:
        env = classes[0]()
    finally:
        os.chdir(HOME)
    env.reset(seed=0)
    env.action_space.seed(0)
    rewards, resets = [], 0
    clock = time.perf_counter()
    for _ in range(steps):
        _, reward, terminated, truncated, _ = env.step(env.action_space.sample())
        rewards.append(float(reward))
        if terminated or truncated:
            env.reset(seed=int(np.random.default_rng(resets).integers(2 ** 31)))
            resets += 1
    spent = time.perf_counter() - clock
    return {"loads": True, "robot": {"ran": "scene"}, "steps": steps, "generated_by": made,
            "reward_finite": all(math.isfinite(r) for r in rewards), "reward_mean": round(sum(rewards) / len(rewards), 4),
            "s_per_step": round(spent / steps, 6), "resets": resets}


def check_answer(folder: Path) -> dict:
    robot_env = engine("robot_env")

    files = robot_env.read_dir(folder)
    faults = robot_env.lint(files)
    sample = json.loads(files["hidden/sample.json"])
    oracle = robot_env.score_answer(files, sample.get("oracle", sample.get("answer")))
    wrong = robot_env.score_answer(files, sample["wrong"]) if "wrong" in sample else None
    return {"loads": not faults, "faults": faults[:3], "oracle": oracle, "wrong": wrong,
            "scores": bool(oracle.get("pass")) and (wrong is None or not wrong.get("pass"))}


def check_symbolic(folder: Path) -> dict:
    robot_env = engine("robot_env")
    pddl = engine("exporters.pddl")

    files = robot_env.read_dir(folder)
    faults = robot_env.lint(files)
    out = pddl.export(files) if hasattr(pddl, "export") else None
    return {"loads": not faults, "faults": faults[:3], "pddl": sorted(out) if isinstance(out, dict) else None}


def one(folder: Path, steps: int) -> dict:
    doc = json.loads((folder / "env/env.json").read_text())
    engine = _engine(doc)
    row = {"slug": folder.name, "engine": engine}
    started = time.perf_counter()
    try:
        if engine == "answer":
            row.update(check_answer(folder))
        elif engine == "symbolic":
            row.update(check_symbolic(folder))
        elif engine == "mujoco":
            row.update(step_mujoco(folder, steps))
            if (folder / "env/env.py").is_file():
                try:
                    row["env_py"] = step_gym_file(folder, steps)
                except Exception as error:  # noqa: BLE001 - the package's own Gymnasium file, reported beside
                    row["env_py"] = {"fault": f"{type(error).__name__}: {str(error)[:300]}"}
        elif (folder / "env/env.py").is_file():
            row.update(step_gym_file(folder, steps))
        else:
            row.update({"loads": False, "fault": f"engine {engine} is not on the machine"})
    except Exception as error:  # noqa: BLE001 - every fault is a row
        row.update({"loads": row.get("loads", False), "fault": f"{type(error).__name__}: {str(error)[:400]}",
                    "trace": traceback.format_exc()[-1500:]})
    row["wall_s"] = round(time.perf_counter() - started, 3)
    return row


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--steps", type=int, default=200)
    parser.add_argument("slugs", nargs="*")
    a = parser.parse_args(argv)
    folders = sorted(p for p in EXAMPLES.iterdir() if (p / "env/env.json").is_file())
    if a.slugs:
        folders = [p for p in folders if p.name in a.slugs]
    shard, shards = int(os.environ.get("FARM_SHARD", 0)), int(os.environ.get("FARM_SHARDS", 1))
    folders = folders[shard::shards]
    a.out.mkdir(parents=True, exist_ok=True)
    bad = 0
    for folder in folders:
        row = one(folder, a.steps)
        (a.out / f"{folder.name}.json").write_text(json.dumps(row, indent=1, default=str) + "\n")
        ok = row.get("loads") and "fault" not in row
        bad += not ok
        print(("ok   " if ok else "FAIL ") + folder.name + " " + str(row.get("fault", ""))[:160], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
