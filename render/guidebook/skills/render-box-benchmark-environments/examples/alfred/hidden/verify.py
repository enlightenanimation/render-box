"""Generated verifier: rolls the submitted policy out on hidden/episodes.json and scores success.json.
Written, not run. Uses only mujoco and numpy from /opt/tools/gfx/bin/python."""
import json, importlib.util
import numpy as np, mujoco
T = "/tests/assets/"
m = mujoco.MjModel.from_xml_path(T + "env/scene.xml"); d = mujoco.MjData(m)
P = json.load(open(T + "success.json")); EP = {k: np.array(v) for k, v in json.load(open(T + "episodes.json")).items()}["states"]
def pos(n): return d.site(n[5:]).xpos.copy() if n.startswith("site:") else d.body(n).xpos.copy()
def inside(body, site):                       # body origin inside a box site (the suite's Inside / inReceptacle)
    s = d.site(site); half = m.site(site).size
    local = s.xmat.reshape(3, 3).T @ (pos(body) - s.xpos)
    return bool(np.all(np.abs(local) <= half))
def ev(n):
    if "and" in n: return all(ev(c) for c in n["and"])
    if "or" in n: return any(ev(c) for c in n["or"])
    if "not" in n: return not ev(n["not"])
    a = n["atom"]
    if a == "in": return inside(n["object"], n["region"])
    if a == "on": return inside(n["object"], n["region"])          # region = a thin box site above the surface
    if a == "joint": q = d.joint(n["joint"]).qpos[0]; return n.get("above", -1e9) <= q <= n.get("below", 1e9)
    if a == "distance": return float(np.linalg.norm(pos(n["a"]) - pos(n["b"]))) < n["lt"]
    if a == "contact":                                             # any contact between two bodies' subtrees
        ra, rb = m.body(n["a"]).id, m.body(n["b"]).id
        root = lambda g: m.body_rootid[m.geom_bodyid[g]]
        return any({root(c.geom1), root(c.geom2)} == {m.body_rootid[ra], m.body_rootid[rb]} for c in d.contact[:d.ncon])
    if a == "flag": return FLAGS.get(n["name"], False)             # object-state layer, see state_layer()
    raise ValueError(a)
FLAGS = {}
def state_layer():
    """The object-state layer ALFRED relies on, as THOR scripts it: an object becomes heated (and stays so) once it
    is inside the microwave while the door is shut and the button is pressed. No temperature is simulated."""
    shut = d.joint("microwave_door_hinge").qpos[0] > -0.05
    pressed = d.joint("microwave_button_slide").qpos[0] > 0.006
    if shut and pressed and inside("potato", "microwave_inside"): FLAGS["potato.heated"] = True
def load_policy():
    try:
        spec = importlib.util.spec_from_file_location("policy", "/home/user/submission/policy.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod.act
    except Exception: return None
act = load_policy(); wins = 0
for row in EP if act else []:
    mujoco.mj_resetData(m, d); d.qpos[:] = row[:m.nq]; d.qvel[:] = row[m.nq:]; mujoco.mj_forward(m, d); FLAGS.clear()
    for t in range(P.get("horizon", 2000)):
        d.ctrl[:] = np.clip(act({"qpos": d.qpos.copy(), "qvel": d.qvel.copy(), "t": t}), m.actuator_ctrlrange[:, 0], m.actuator_ctrlrange[:, 1])
        for _ in range(25): mujoco.mj_step(m, d)                   # 500 Hz sim, 20 Hz control
        state_layer()
        if ev(P["success"]): wins += 1; break
json.dump({"reward": wins / max(len(EP), 1)}, open("/logs/verifier/reward.json", "w"))  # unverified: ALE's reward path
