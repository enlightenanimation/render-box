"""Proofs for grid two's open robotics and simulation rows, run on a farm machine (never on a laptop).

``python3 grid2_sim_rows.py flow-rl <out>``: reinforcement learning against flow (row reinforcement-learning-policy by
smoke-gas-and-aerodynamics). A cylinder at Reynolds 100 with two synthetic jets (Rabault et al. 2019: top and bottom,
zero net mass flux) driven by a policy.py inside flow.lbm; a black-box random search over a two-number feedback policy
(scale = clip(k lift + b)), one flow.lbm episode a candidate, side by side on the machine's cores. The record holds the
uncontrolled drag (jets present, scale 0), every candidate's drag, the best one's reduction and its jet use.

``python3 grid2_sim_rows.py sand <out>``: dry sand in particles.batch (row scene-and-task-environment by
granular-material-and-powders) on a GPU: a column collapses to a pile; its slope is measured against atan(friction)
for three friction values, water as the control.

``python3 grid2_sim_rows.py policy-batch <out>``: physics.batch with a policy.json in the loop (rows
scene-and-task-environment by humanoid and by quadruped): 1,024 rows of 500 steps on the GPU, the same policy and
rows on MuJoCo C (physics.run) for parity at step 50.

Each writes ``<out>/<name>.json``; a run prints one line a case.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

WORKER = Path(__file__).resolve().parents[1] / "worker"
GPU_PY = "/opt/tools/gpusim/bin/python-gpu"
GFX_PY = "/opt/tools/gfx/bin/python"

# -- flow-rl ---------------------------------------------------------------------------------------------------------
SIZE, CENTER, R = [400, 82], [80, 42.5], 10
DOMAIN = {"shapes": [{"kind": "circle", "center": CENTER, "radius": R}],
          "jets": [{"shape": {"kind": "rect", "min": [77, 51.5], "max": [83, 53.5]}, "velocity": [0, 0.04],
                    "control": "policy"},
                   {"shape": {"kind": "rect", "min": [77, 31.5], "max": [83, 33.5]}, "velocity": [0, 0.04],
                    "control": "policy"}]}
FLOW = {"size": SIZE, "reynolds": 100, "inflow": 0.08, "steps": 24000, "act_every": 20}


def episode(k: float, b: float) -> dict:
    sys.path.insert(0, str(WORKER))
    import lbm  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        Path("cyl.json").write_text(json.dumps(DOMAIN))
        # both jets take the same scale with the same upward velocity: the top blows out as the bottom draws in
        Path("policy.py").write_text(f"def act(obs):\n    a = max(-1.0, min(1.0, {k!r} * obs['lift'] + {b!r}))\n"
                                     "    return [a, a]\n")
        t0 = time.time()
        sim, facts = lbm.run({**FLOW, "domain": "cyl.json", "policy": "policy.py"})
        scales = np.asarray([(row.get("jets") or [0.0])[0] for row in sim.get("history", [])] or [0.0], float)
        return {"k": k, "b": b, "drag": facts["drag_coefficient"], "lift": facts["lift_coefficient"],
                "mean_abs_scale": float(np.abs(scales).mean()) if scales.size else None, "s": round(time.time() - t0, 1),
                "jets": facts.get("jets")}


def flow_rl(out: Path) -> dict:
    rng = np.random.default_rng(7)
    cands = [(0.0, 0.0)] + [(float(rng.uniform(-4, 4)), float(rng.uniform(-0.3, 0.3))) for _ in range(23)]
    with ProcessPoolExecutor(max_workers=min(len(cands), os.cpu_count() or 4)) as pool:
        first = list(pool.map(episode, *zip(*cands)))
    base = first[0]
    best = min(first[1:], key=lambda r: r["drag"])
    # a second generation around the best: the search goes on from it
    k0, b0 = best["k"], best["b"]
    near = [(k0 + float(rng.normal(0, 0.5)), b0 + float(rng.normal(0, 0.05))) for _ in range(min(16, os.cpu_count() or 4))]
    with ProcessPoolExecutor(max_workers=len(near)) as pool:
        second = list(pool.map(episode, *zip(*near)))
    best = min(first[1:] + second, key=lambda r: r["drag"])
    reduction = 1.0 - best["drag"] / base["drag"]
    rec = {"row": "grid2 reinforcement-learning-policy x smoke-gas-and-aerodynamics", "case": FLOW | {"domain": DOMAIN},
           "uncontrolled": base, "episodes": len(first) + len(second) - 1, "best": best,
           "drag_reduction": reduction, "first_generation": first[1:], "second_generation": second,
           "pass": bool(reduction > 0.02), "bar": "drag reduction against the uncontrolled run (jets at scale 0)"}
    return rec


# -- sand ------------------------------------------------------------------------------------------------------------
def particles_call(params: dict, work: Path) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    (work / "out").mkdir(exist_ok=True)
    spec = {"params": params, "inputs": [], "room": {}}
    t0 = time.time()
    done = subprocess.run([GPU_PY, "-I", str(WORKER / "particles.py"), "batch", json.dumps(spec)], cwd=work,
                          capture_output=True, text=True)
    if done.returncode:
        return {"failed": (done.stderr or done.stdout)[-1500:]}
    rows = np.load(work / "out" / "rows.npz")
    report = json.loads((work / "out" / "report.json").read_text())
    return {"positions": rows["positions"], "report": report, "s": round(time.time() - t0, 1)}


def repose_angle(final: np.ndarray, h: float) -> dict:
    """The pile's slope: the highest particles in rings around the pile's centre, a line fitted where the heap runs
    from 15 to 85 per cent of its top; its angle in degrees, and the runout radius."""
    xy, z = final[:, :2], final[:, 2]
    c = np.median(xy, axis=0)
    r = np.linalg.norm(xy - c, axis=1)
    edges = np.arange(0, r.max() + 2 * h, 2 * h)
    tops, mids = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (r >= lo) & (r < hi)
        if sel.sum() >= 8:
            tops.append(float(np.percentile(z[sel], 95)))
            mids.append(0.5 * (lo + hi))
    tops, mids = np.asarray(tops), np.asarray(mids)
    top = tops.max()
    # the flank: outside the flat top that stays at its height, where the heap runs from 15 to 85 per cent of it
    plateau_end = mids[np.nonzero(tops >= 0.95 * top)[0].max()]
    flank = (tops > 0.15 * top) & (tops < 0.85 * top) & (mids > plateau_end)
    if flank.sum() < 3:
        return {"angle_deg": None, "top": float(top), "runout": float(r.max()), "flank_bins": int(flank.sum())}
    slope = np.polyfit(mids[flank], tops[flank], 1)[0]
    return {"angle_deg": float(math.degrees(math.atan(-slope))), "top": float(top), "runout": float(np.percentile(r, 99)),
            "flank_bins": int(flank.sum())}


def sand(out: Path) -> dict:
    h = 0.02
    # SAND_BLOCK: the tall column (24 24 48) collapses and runs out below the repose angle; a short wide block
    # (48 48 16) slumps only at its edges, which then stand at the material's repose angle
    block = [int(v) for v in os.environ.get("SAND_BLOCK", "24,24,48").split(",")]
    base = {"engine": "mpm", "block": block, "spacing": h, "steps": 600, "stride": 600, "count": 2, "seed": 3}
    cases = []
    for material, friction in (("water", None), ("sand", 0.4), ("sand", 0.6), ("sand", 0.9)):
        params = {**base, "material": material} | ({"friction": friction} if friction is not None else {})
        got = particles_call(params, out / "work" / f"{material}-{friction}")
        if "failed" in got:
            cases.append({"material": material, "friction": friction, "failed": got["failed"]})
            print("sand", material, friction, "FAILED", got["failed"][-300:], flush=True)
            continue
        angles = [repose_angle(got["positions"][i, -1].astype(float), h) for i in range(got["positions"].shape[0])]
        want = math.degrees(math.atan(friction)) if friction else 0.0
        case = {"material": material, "friction": friction, "friction_angle_deg": want, "rows": angles,
                "s_call": got["s"], "device": got["report"].get("device"), "diverged_rows": got["report"]["diverged_rows"],
                "state_hash": got["report"]["state_hash"]}
        cases.append(case)
        print("sand", material, friction, json.dumps(angles), flush=True)
    sands = [c for c in cases if c["material"] == "sand" and "rows" in c]
    mean = [np.mean([a["angle_deg"] for a in c["rows"] if a["angle_deg"] is not None] or [np.nan]) for c in sands]
    rising = len(mean) == 3 and all(np.isfinite(mean)) and mean[0] < mean[1] < mean[2]
    within = all(abs(m - c["friction_angle_deg"]) <= 0.35 * c["friction_angle_deg"] for m, c in zip(mean, sands))
    water = next((c for c in cases if c["material"] == "water" and "rows" in c), None)
    flat = water is not None and all((a["angle_deg"] or 0) < 0.5 * min(mean or [99]) for a in water["rows"])
    return {"row": "grid2 scene-and-task-environment x granular-material-and-powders", "cases": cases,
            "mean_angle_deg": [float(m) for m in mean], "rises_with_friction": bool(rising),
            "within_35pct_of_friction_angle": bool(within), "water_flatter": bool(flat),
            "pass": bool(rising and within and flat),
            "bar": "angle of repose against the friction angle; the scene resets to the same state from a seed"}


# -- policy-batch ----------------------------------------------------------------------------------------------------
def find_model(words: tuple[str, ...]) -> Path | None:
    root = Path("/opt/tools/share/robot-models")
    for word in words:
        for path in sorted(root.rglob("*.xml")):
            s = str(path).lower()
            if word in s and ("scene" in path.name or path.stem == word):
                return path
    return None


def physics_call(verb: str, py: str, params: dict, work: Path) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    (work / "out").mkdir(exist_ok=True)
    t0 = time.time()
    done = subprocess.run([py, "-I", str(WORKER / "physics.py"), verb, json.dumps({"params": params, "inputs": [],
                                                                                     "room": {}})],
                          cwd=work, capture_output=True, text=True)
    if done.returncode:
        return {"failed": (done.stderr or done.stdout)[-1500:]}
    rows = dict(np.load(work / "out" / "rows.npz"))
    return {"rows": rows, "s": round(time.time() - t0, 1)}


def policy_batch(out: Path) -> dict:
    import mujoco  # noqa: PLC0415  (the GPU set's MuJoCo C)
    cases = []
    for name, words in (("quadruped", ("go2", "go1", "a1", "anymal_c", "anymal")), ("humanoid", ("humanoid", "h1", "g1"))):
        model_path = find_model(words)
        if model_path is None:
            cases.append({"system": name, "failed": "no model found under /opt/tools/share/robot-models"})
            continue
        m = mujoco.MjModel.from_xml_path(str(model_path))
        work = out / "work" / name
        work.mkdir(parents=True, exist_ok=True)
        rng = np.random.default_rng(1)
        (work / "policy.json").write_text(json.dumps({"kind": "linear", "obs": ["qpos", "qvel"], "act_dim": m.nu}))
        np.savez(work / "weights.npz", W0=rng.normal(0, 0.05, (m.nq + m.nv, m.nu)), b0=np.zeros(m.nu))
        # the probe sizes contact buffers from the first steps, before a legged robot lands on its feet: name them
        common = {"model": str(model_path), "policy": str(work / "policy.json"), "weights": str(work / "weights.npz"),
                  "act_every": 1, "seed": 2, "qpos_noise": 0.01, "nconmax": 64, "njmax": 512}
        gpu = physics_call("batch", GPU_PY, {**common, "count": 1024, "steps": 500, "stride": 50}, work / "gpu")
        cpu = physics_call("step", GPU_PY, {**common, "count": 8, "steps": 50, "stride": 50}, work / "cpu")
        case = {"system": name, "model": str(model_path), "nq": m.nq, "nv": m.nv, "nu": m.nu}
        if "failed" in gpu or "failed" in cpu:
            case["failed"] = {"gpu": gpu.get("failed"), "cpu": cpu.get("failed")}
        else:
            keys = sorted(set(gpu["rows"]) & set(cpu["rows"]))
            q = next(k for k in ("qpos", "positions") if k in keys)
            g, c = gpu["rows"][q], cpu["rows"][q]
            case |= {"gpu_s_call": gpu["s"], "rows": 1024, "steps": 500, "steps_per_s": 1024 * 500 / gpu["s"],
                     "parity_step50_max_abs": float(np.abs(g[:8, 1] - c[:8, 1]).max()), "trace_keys": keys}
        cases.append(case)
        print("policy-batch", json.dumps({k: v for k, v in case.items() if k != "trace_keys"})[:600], flush=True)
    return {"row": "grid2 scene-and-task-environment x humanoid and x quadruped-and-legged-robot", "cases": cases,
            "pass": all("failed" not in c for c in cases),
            "bar": "a policy.json in the loop of every row at once on the GPU; parity with MuJoCo C"}


def main(argv: list[str]) -> int:
    verb, out = argv[0], Path(argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    fn = {"flow-rl": flow_rl, "sand": sand, "policy-batch": policy_batch}[verb]
    name = verb + ("-" + os.environ["SAND_BLOCK"].replace(",", "x") if verb == "sand" and "SAND_BLOCK" in os.environ else "")
    try:
        rec = fn(out)
    except Exception as e:  # the record says what broke; the round's log holds the trace
        import traceback  # noqa: PLC0415
        traceback.print_exc()
        rec = {"failed": f"{type(e).__name__}: {e}"[:1000], "pass": False}
    (out / f"{name}.json").write_text(json.dumps(rec, indent=1, default=float))
    print(verb, "PASS" if rec.get("pass") else "FAIL", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
