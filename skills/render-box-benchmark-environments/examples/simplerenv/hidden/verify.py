"""Score a submission on the frozen episodes: tests/verify.py of the ALE task. The same file serves every manipulation example: it reads the package (env.json, robot.json, reset.json, success.json, scene.xml,
episodes.json) from tests/assets and holds no task constants. Runs in sandbox.run with
/opt/tools/gfx/bin/python (MuJoCo 4.1, NumPy). Submission: /home/user/submission/actions.npz with
actions [episode, step, action_dim]. It stands in for rbenv until that exists. Written, not run."""
import json
import sys
from pathlib import Path

import mujoco
import numpy as np

A = Path(__file__).parent / "assets"
SUB = Path("/home/user/submission/actions.npz")


def load(name):
    return json.loads((A / name).read_text())


def pos(data, ref):
    kind, _, key = ref.partition(":")
    return {"site": data.site, "geom": data.geom}.get(kind, data.body)(key).xpos


def put(model, data, target, value):
    """One reset value. A free body or a joint is state; a fixed body or a site is a model edit."""
    kind, rest = target.split(":", 1)
    name, field = rest.split("/")
    if kind == "site":
        model.site(name).pos[:] = value
    elif kind == "joint":
        adr = model.joint(name).qposadr[0]
        data.qpos[adr:adr + np.size(value)] = value
    else:
        body = model.body(name)
        free = body.jntnum[0] and model.jnt_type[body.jntadr[0]] == mujoco.mjtJoint.mjJNT_FREE
        if free:
            adr = model.jnt_qposadr[body.jntadr[0]] + (3 if field == "quat" else 0)
            data.qpos[adr:adr + len(value)] = value
        elif field == "quat":
            model.body_quat[body.id] = value
        else:
            model.body_pos[body.id] = value


def like(name, pattern):
    return name.startswith(pattern[:-1]) if pattern.endswith("*") else name == pattern


def touching(model, data, a, b):
    for c in data.contact[:data.ncon]:
        names = []
        for g in (c.geom1, c.geom2):          # unverified: field names on MuJoCo 4.1 (older: c.geom[0], c.geom[1])
            names.append((model.geom(g).name, model.body(model.geom_bodyid[g]).name))
        for x, y in ((0, 1), (1, 0)):
            if any(like(n, a) for n in names[x]) and any(like(n, b) for n in names[y]):
                return True
    return False


def holds(p, model, data, start):
    if "and" in p:
        return all(holds(q, model, data, start) for q in p["and"])
    if "or" in p:
        return any(holds(q, model, data, start) for q in p["or"])
    if "not" in p:
        return not holds(p["not"], model, data, start)
    atom = p["atom"]
    if atom == "distance":
        return np.linalg.norm(pos(data, p["a"]) - pos(data, p["b"])) < p["below"]
    if atom == "offset":                      # one axis of a minus b, in the world frame
        d = (pos(data, p["a"]) - pos(data, p["b"]))["xyz".index(p["axis"])]
        return abs(d) < p["abs_below"]
    if atom == "height":
        z = pos(data, p["a"])[2]
        return z > p["above"] if "above" in p else z < p["below"]
    if atom == "joint":                       # start_relative: the change since reset (CALVIN's form)
        q = data.qpos[model.joint(p["joint"]).qposadr[0]]
        q -= start[p["joint"]] if p.get("start_relative") else 0.0
        return p.get("above", -np.inf) < q < p.get("below", np.inf)
    if atom == "contact":
        return touching(model, data, p["a"], p["b"])
    if atom == "in":                          # the region is a box site
        s = data.site(p["region"])
        local = s.xmat.reshape(3, 3).T @ (pos(data, p["a"]) - s.xpos)
        return bool(np.all(np.abs(local) <= model.site(p["region"]).size))
    if atom == "rel_box":                     # a inside a box placed at b + offset, world axes
        d = pos(data, p["a"]) - (pos(data, p["b"]) + np.array(p["offset"]))
        return bool(np.all(d >= p["lower"]) and np.all(d <= p["upper"]))
    if atom == "static":
        v = [data.qvel[model.joint(j).dofadr[0]] for j in p["joints"]]
        return float(np.max(np.abs(v))) < p["below"]
    raise ValueError("unknown atom " + atom)


def command(model, data, ctl, a, hold, dt):
    lo, hi = model.actuator_ctrlrange.T
    a = np.asarray(a, dtype=float)[:model.nu]
    if ctl["type"] == "joint_position" and ctl.get("normalized", True):
        data.ctrl[:] = lo + (np.clip(a, -1, 1) + 1) / 2 * (hi - lo)
    elif ctl["type"] == "joint_position":
        data.ctrl[:] = np.clip(a, lo, hi)
    elif ctl["type"] == "joint_velocity":     # integrate a velocity command into the position target
        hold[:] = np.clip(hold + ctl["max_velocity"] * np.clip(a, -1, 1) * dt, lo, hi)
        data.ctrl[:] = hold
    else:
        raise ValueError("controller " + ctl["type"] + " waits for (not available yet)")


def episode(model, env, robot, reset, rule, row, actions):
    data = mujoco.MjData(model)
    mujoco.mj_resetData(model, data)
    for joint, q in zip(robot["joints"], robot["home"]):
        data.qpos[model.joint(joint).qposadr[0]] = q
    data.ctrl[:] = robot["home_ctrl"]
    for target, value in reset.get("fixed", {}).items():
        put(model, data, target, value)
    for var in reset["variables"]:
        put(model, data, var["target"], row[var["name"]])
        if var["name"] + "_quat" in row:
            put(model, data, var["target"].replace("/pos", "/quat"), row[var["name"] + "_quat"])
    mujoco.mj_forward(model, data)
    mujoco.mj_step(model, data, reset.get("settle_steps", 0))
    start = {model.joint(j).name: data.qpos[model.jnt_qposadr[j]] for j in range(model.njnt)}
    skip, dt = env["sim_hz"] // env["control_hz"], 1.0 / env["control_hz"]
    hold, run, need = data.ctrl.copy(), 0, rule.get("hold_steps", 1)
    for a in actions[:env["horizon"]]:
        command(model, data, robot["controller"], a, hold, dt)
        mujoco.mj_step(model, data, skip)
        if not np.isfinite(data.qpos).all():
            return False
        run = run + 1 if holds(rule["success"], model, data, start) else 0
        if run >= need and rule.get("end_on_success", True):
            return True
    return run >= need


def main():
    reward = 0.0
    if SUB.exists():
        env, robot, reset, rule = (load(n) for n in ("env.json", "robot.json", "reset.json", "success.json"))
        eps = {k: np.array(v) for k, v in json.loads((A / "episodes.json").read_text()).items()}
        acts = np.load(SUB)["actions"]
        n = len(eps[reset["variables"][0]["name"]]) if reset["variables"] else int(eps["count"])
        wins = 0
        for i in range(min(n, len(acts))):
            model = mujoco.MjModel.from_xml_path(str(A / "scene.xml"))   # fresh: rows may edit the model
            row = {k: eps[k][i] for k in eps.files if k != "count"}
            wins += episode(model, env, robot, reset, rule, row, acts[i])
        reward = wins / n
    json.dump({"reward": reward}, sys.stdout)


if __name__ == "__main__":
    main()
