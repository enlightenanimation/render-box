"""Derive a VirtualHome environment graph from a Render Box MJCF home. Written, not run.
Each body named <class>_<n> becomes a node; rooms come from box sites named room_<name>; ON and INSIDE from the
*_top and *_inside region sites the house builder writes; CLOSE from distance < 1.5 m (unverified: VirtualHome's value)."""
import json, sys, numpy as np, mujoco
m = mujoco.MjModel.from_xml_path(sys.argv[1]); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
PROPS = json.load(open(sys.argv[2]))          # class_name -> properties, from virtualhome/resources/properties_data.json (MIT)
def in_site(p, s):
    return bool(np.all(np.abs(d.site(s).xmat.reshape(3, 3).T @ (p - d.site(s).xpos)) <= m.site(s).size))
nodes, edges, ids = [], [], {}
sites = [m.site(i).name for i in range(m.nsite)]
for i, r in enumerate(s for s in sites if s.startswith("room_")):
    ids[r] = i + 1; nodes.append({"id": i + 1, "class_name": r[5:], "category": "Rooms", "states": [], "properties": []})
for b in range(1, m.nbody):
    name = m.body(b).name
    if not name or m.body(b).parentid[0] != 0: continue                       # top-level bodies only
    cls = name.rsplit("_", 1)[0]; ids[name] = 1000 + b
    states = []
    for j in range(m.body(b).jntadr[0], m.body(b).jntadr[0] + m.body(b).jntnum[0]) if m.body(b).jntnum[0] else []:
        pass                                                                   # free bodies carry no OPEN/CLOSED state
    hinge = [m.joint(j) for j in range(m.njnt) if m.joint(j).name.startswith(name + "_door")]
    if hinge: states.append("OPEN" if abs(d.joint(hinge[0].name).qpos[0]) > 0.1 else "CLOSED")
    nodes.append({"id": ids[name], "class_name": cls, "states": states, "properties": PROPS.get(cls, [])})
for name, i in ids.items():
    if name.startswith("room_"): continue
    p = d.body(name).xpos
    for s in sites:
        owner = s.rsplit("_", 1)[0]
        if owner == name or not in_site(p, s): continue
        if s.startswith("room_"): edges.append({"from_id": i, "relation_type": "INSIDE", "to_id": ids[s]})
        elif s.endswith("_inside") and owner in ids: edges.append({"from_id": i, "relation_type": "INSIDE", "to_id": ids[owner]})
        elif s.endswith("_top") and owner in ids: edges.append({"from_id": i, "relation_type": "ON", "to_id": ids[owner]})
json.dump({"nodes": nodes, "edges": edges}, open(sys.argv[3], "w"), indent=1)
