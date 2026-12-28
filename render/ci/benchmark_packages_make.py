"""Writes the template-made example packages of the skill render-box-benchmark-environments: one package a
benchmark, each from one of seven family templates (table-top arm, generated arm, mocap hand, planar bodies,
quadrotor, legged, mobile base in rooms). Benchmarks of one family differ only in the rows of SPECS.

Usage: python ci/benchmark_packages_make.py [slug ...]   (no slug: every package of SPECS)

Each package is written in the loader's one form, sealed, given its frozen episodes by ``rbenv.episodes``, linted,
loaded and stepped once. A robot the scene does not carry is a generated, marked stand-in (primitive shapes, the
real joint and actuator names) or the stand-in an older example already holds; no binary file is written. What the
benchmark says that the form cannot is kept under ``native`` and ``not_in_the_form``. Numbers this script could not
confirm against the benchmark's own source are marked ``unverified`` or ``ours`` where they stand."""
import importlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "skills/render-box-benchmark-environments/examples"
sys.path[:0] = [str(ROOT / "worker")]


def engine(name):
    """The engine's own module ``name`` as package ``render``, loaded from this folder (as ``images/bake.py`` does), so
    nothing above the engine's folder is read."""
    if "render" not in sys.modules:
        spec = importlib.util.spec_from_loader("render", loader=None, is_package=True)
        spec.submodule_search_locations = [str(ROOT)]
        sys.modules["render"] = importlib.util.module_from_spec(spec)
    return importlib.import_module(f"render.{name}")

CAT = {row["slug"]: row for row in json.loads((ROOT / "docs/benchmarks/catalogue.json").read_text())["benchmarks"]}
def _robot_env():
    """robot_env.py read by its path in this folder (it imports nothing of the engine), so nothing above it is put on
    sys.path."""
    spec = importlib.util.spec_from_file_location("robot_env", ROOT / "robot_env.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("robot_env", module)
    spec.loader.exec_module(module)
    return module


TOP = 0.8  # the table top of the table families, metres
NOTE = ("primitive shapes with the real robot's joint and actuator names; the loader uses the real model where the "
        "machine holds it and the names and widths agree, and says which one ran")


def half(shape: str, size: list[float]) -> float:
    return size[0] if shape == "sphere" else size[1] if shape == "cylinder" else size[-1]


def obj(name, shape, size, x, y, mass=0.1, rgba="0.8 0.2 0.2 1", top=None, category=None, z=None):
    """A free object resting on the table (or at ``z``); ``top`` adds a box region site above it."""
    return {"name": name, "shape": shape, "size": size, "x": x, "y": y, "mass": mass, "rgba": rgba, "top": top,
            "category": category or name.rstrip("_0123456789"), "z": z}


def rolls(shape: str) -> str:
    """A fruit is no perfect ball: a sphere resists rolling, or it leaves the plate it was put on. A cylinder, which fingers touch on a
    line, carries the friction robosuite 1.5.2 gives its Panda's finger pads."""
    held = {"sphere": 'condim="6" friction="1 0.005 0.005"', "cylinder": 'condim="4" friction="2 0.05 0.0001"'}
    return held.get(shape, 'friction="1 0.005 0.0001"')


def obj_xml(o: dict, base: float) -> str:
    z = o["z"] if o["z"] is not None else base + half(o["shape"], o["size"]) + 0.001
    site = ""
    if o["top"]:
        h = half(o["shape"], o["size"])
        site = (f'<site name="{o["top"]}" type="box" pos="0 0 {h + 0.02:.3f}" size="{o["size"][0]:.3f} {o["size"][0]:.3f} 0.03" '
                'rgba="0 0 1 0.05"/>')
    return (f'    <body name="{o["name"]}" pos="{o["x"]} {o["y"]} {z:.4f}"><freejoint name="{o["name"]}_free"/>'
            f'<geom name="{o["name"]}_g" type="{o["shape"]}" size="{" ".join(map(str, o["size"]))}" mass="{o["mass"]}" '
            f'rgba="{o["rgba"]}" {rolls(o["shape"])}/>{site}</body>\n')


def region(name, x, y, sx, sy, z=TOP + 0.03, sz=0.03) -> str:
    return f'    <site name="{name}" type="box" pos="{x} {y} {z:.3f}" size="{sx} {sy} {sz}" rgba="0 1 0 0.1"/>\n'


def goal(name, x, y, z) -> str:
    return f'    <site name="{name}" type="sphere" pos="{x} {y} {z}" size="0.02" rgba="0 1 0 0.4"/>\n'


def drawer(name, x, y, travel, base=TOP):
    """A drawer that slides toward the robot (-x): a casing nothing collides with and one moving box."""
    xml = (f'    <body name="{name}" pos="{x} {y} {base}"><geom type="box" pos="0.02 0 0.08" size="0.12 0.11 0.08" rgba="0.5 0.4 0.3 0.4" '
           f'contype="0" conaffinity="0"/><body name="{name}_box" pos="0 0 0.08"><joint name="{name}_slide" type="slide" axis="-1 0 0" '
           f'limited="true" range="0 {travel}" damping="5" frictionloss="1"/><geom type="box" size="0.1 0.09 0.05" mass="0.5" '
           f'rgba="0.6 0.45 0.3 1"/><geom name="{name}_handle" type="capsule" fromto="-0.12 -0.03 0 -0.12 0.03 0" size="0.008" mass="0.02"/>'
           '</body></body>\n')
    return xml, {"name": name, "body": name, "category": "drawer", "role": "fixture", "made_by": "carried", "licence": "ours",
                 "joints": [{"name": f"{name}_slide", "type": "slide", "range": [0, travel]}]}


def door(name, x, y, lo, hi, base=TOP):
    """A box with a door on a vertical hinge; the box itself collides with nothing."""
    xml = (f'    <body name="{name}" pos="{x} {y} {base}"><geom type="box" pos="0.08 0 0.1" size="0.1 0.12 0.1" rgba="0.3 0.3 0.3 0.4" '
           f'contype="0" conaffinity="0"/><body name="{name}_door" pos="-0.03 -0.12 0.1"><joint name="{name}_hinge" type="hinge" '
           f'axis="0 0 1" limited="true" range="{lo} {hi}" damping="1" frictionloss="0.2"/><geom type="box" pos="0 0.12 0" '
           'size="0.008 0.12 0.1" mass="0.4" rgba="0.2 0.2 0.25 1"/></body></body>\n')
    return xml, {"name": name, "body": name, "category": name.rstrip("_0123456789"), "role": "fixture", "made_by": "carried",
                 "licence": "ours", "joints": [{"name": f"{name}_hinge", "type": "hinge", "range": [lo, hi]}]}


def block(name, x, y, sx, sy, sz, base=TOP, rgba="0.5 0.5 0.5 1", sites=""):
    """A fixed block (a socket, a bin wall, a piece of furniture)."""
    xml = (f'    <body name="{name}" pos="{x} {y} {base + sz:.3f}"><geom name="{name}_g" type="box" size="{sx} {sy} {sz}" rgba="{rgba}"/>'
           f'{sites}</body>\n')
    return xml, {"name": name, "body": name, "category": name.rstrip("_0123456789"), "role": "fixture", "made_by": "carried", "licence": "ours"}


# ---- robots ------------------------------------------------------------------------------------------------------

#: The licence of the model a machine would fetch, bare, as the stand-in test reads it. The dVRK arm is named from
#: SurRoL's MIT description for every surgical package, since the other two benchmarks state no licence for theirs
#: (14 Dec 2026). The stand-in's own "licence" line keeps what each benchmark says.
REAL_LICENCE = {"universal_robots_ur5e": "BSD-3-Clause", "ufactory_xarm6": "BSD-3-Clause", "dvrk_psm": "MIT", "fetch": "Apache-2.0", None: None}

def row_of(joint, rows) -> bool:
    return any(row[0] == joint for row in rows)


def arm(real, licence, ranges_note, base, pos, joints, ee, jaws=(), real_key=None, repository=None, lengths=None, quat="1 0 0 0", home=None, tip=0.0):
    """A generated stand-in arm: a chain of capsules with the real joint and actuator names. ``joints`` rows are
    (joint, actuator, type, axis, lo, hi); ``jaws`` rows the same for the gripper; ``lengths`` the metres from the base
    to the first joint, from joint to joint and on to the tool; ``home`` the joints' start, by name; ``tip`` how far past the last link the tool ends."""
    lengths = lengths or [0.12] * (len(joints) + 1)
    head = (f"<!-- STAND-IN, not the real robot: primitive shapes that carry the joint and actuator names of {real} so the package "
            f"loads on a machine with no robot library. Joint ranges: {ranges_note}. The worker image substitutes the real model "
            f"({licence}). -->\n")
    body = (f'<mujoco model="stand_in"><compiler angle="radian"/><worldbody><body name="{base}" pos="{pos}" quat="{quat}">'
            '<geom type="cylinder" size="0.06 0.03" mass="1" contype="0" conaffinity="0"/>')
    for (joint, _, kind, axis, lo, hi), before, after in zip(joints, lengths, lengths[1:]):
        body += (f'<body name="{joint}_link" pos="0 0 {before}" gravcomp="1"><joint name="{joint}" type="{kind}" axis="{axis}" limited="true" '
                 f'range="{lo} {hi}" damping="10" armature="0.02"/><geom type="capsule" fromto="0 0 0 0 0 {after}" size="0.025" mass="0.3" '
                 'contype="0" conaffinity="0"/>')
    body += (f'<body name="{ee}_body" pos="0 0 {lengths[-1]}" gravcomp="1"><geom type="sphere" size="0.03" mass="0.1" contype="1" conaffinity="0"/>'
             f'<site name="{ee}" pos="0 0 {tip}" size="0.01"/>')
    for index, (joint, _, kind, axis, lo, hi) in enumerate(jaws):
        side = 0.02 if index == 0 else -0.02
        body += (f'<body name="{joint}_link" pos="0 {side} 0.05"><joint name="{joint}" type="{kind}" axis="{axis}" limited="true" '
                 f'range="{lo} {hi}" damping="5" armature="0.01"/><geom type="box" size="0.01 0.005 0.03" mass="0.02" contype="1" '
                 'conaffinity="0"/></body>')
    body += "</body>" + "</body>" * len(joints) + "</body></worldbody><actuator>"
    rows = list(joints) + list(jaws)
    for joint, actuator, kind, _, lo, hi in rows:
        body += f'<position name="{actuator}" joint="{joint}" kp="{5000 if kind == "slide" and row_of(joint, joints) else 100}" ctrllimited="true" ctrlrange="{lo} {hi}"/>'
    body += "</actuator></mujoco>\n"
    robot = {"robot": real, "base": base, "actuators": [row[1] for row in rows], "controller": {"type": "joint_position"},
             "action": {"low": [float(row[4]) for row in rows], "high": [float(row[5]) for row in rows]}, "end_effector": ee,
             "stand_in": {"real_model": real, "licence": licence, "joint_ranges": ranges_note, "note": NOTE,
                          "real": {"model": real_key, "file": None, "repository": repository, "licence": REAL_LICENCE[real_key],
                                   "why": "this model is not among those the worker image fetches yet"}}}
    return head + body, robot, [row[0] for row in joints], home or {}


def ur5e():
    """The UR5e as MuJoCo Menagerie describes it, link by link, so that the real file takes the stand-in's place; it is mounted
    by ``attach``. The suction cup is ours: a small cylinder on the flange that the ``suction`` actuator makes sticky."""
    lim = 6.28319
    rows = [("shoulder_pan_joint", "shoulder_pan", "hinge", "0 0 1", -lim, lim), ("shoulder_lift_joint", "shoulder_lift", "hinge", "0 1 0", -lim, lim),
            ("elbow_joint", "elbow", "hinge", "0 1 0", -3.1415, 3.1415), ("wrist_1_joint", "wrist_1", "hinge", "0 1 0", -lim, lim),
            ("wrist_2_joint", "wrist_2", "hinge", "0 0 1", -lim, lim), ("wrist_3_joint", "wrist_3", "hinge", "0 1 0", -lim, lim)]
    links = [("shoulder_link", "0 0 0.163", "1 0 0 0", "0 0 0 0 0 0.05"), ("upper_arm_link", "0 0.138 0", "1 0 1 0", "0 0 0 0 0 0.425"),
             ("forearm_link", "0 -0.131 0.425", "1 0 0 0", "0 0 0 0 0 0.392"), ("wrist_1_link", "0 0 0.392", "1 0 1 0", "0 0 0 0 0.127 0"),
             ("wrist_2_link", "0 0.127 0", "1 0 0 0", "0 0 0 0 0 0.1"), ("wrist_3_link", "0 0 0.1", "1 0 0 0", "0 0 0 0 0.08 0")]
    text, robot, joints, _ = arm("Universal Robots UR5e", "BSD-3-Clause (mujoco_menagerie universal_robots_ur5e)",
                                 "the UR5e's published limits (two turns, the elbow one); links and names follow mujoco_menagerie",
                                 "base", "0 0 0", rows, "attachment_site", real_key="universal_robots_ur5e", repository="google-deepmind/mujoco_menagerie")
    body = '<body name="base" quat="0 0 0 -1"><geom type="cylinder" size="0.06 0.03" mass="1" contype="0" conaffinity="0"/>'
    for (joint, _, kind, axis, lo, hi), (link, at, turn, along) in zip(rows, links):
        body += (f'<body name="{link}" pos="{at}" quat="{turn}" gravcomp="1"><joint name="{joint}" type="{kind}" axis="{axis}" limited="true" range="{lo} {hi}" '
                 f'damping="10" armature="0.1"/><geom type="capsule" fromto="{along}" size="0.035" mass="1" contype="0" conaffinity="0"/>')
    body += (f'{CUP}<site name="attachment_site" pos="0 0.1 0" quat="-1 1 0 0" size="0.01"/>' + "</body>" * len(links) + "</body>")
    text = text[:text.index("<body")] + body + text[text.index("</worldbody>"):].replace('kp="100"', 'kp="2000" kv="400" forcerange="-150 150"')
    robot["stand_in"]["real"].update(file="ur5e.xml", commit="c78175e250ba36b0c131b8886bdce64eb77bb22a", directory="universal_robots_ur5e")
    robot["stand_in"]["real"].pop("why")
    return text, robot, joints, dict(zip(joints, (-3.1416, -1.5708, 1.5708, -1.5708, -1.5708, 0.0)))


CUP = ('<body name="suction_cup" pos="0 0.1 0"><geom name="suction_cup_g" type="cylinder" fromto="0 0 0 0 0.04 0" size="0.015" mass="0.05" rgba="0.1 0.1 0.1 1"/>'
       '<site name="suction_tip" pos="0 0.04 0" size="0.005"/></body>')
CUP_ACTUATOR = '  <actuator><adhesion name="suction" body="suction_cup" ctrlrange="0 1" gain="20"/></actuator>\n'


def xarm6(pos):
    rows = [(f"joint{i}", f"act{i}", "hinge", "0 0 1" if i in (1, 4, 6) else "0 1 0", -3.14, 3.14) for i in range(1, 7)]
    text, *rest = arm("UFACTORY xArm 6", "BSD-3-Clause (xarm_ros description, unverified)", "unverified: every joint is given -3.14 to 3.14",
               "link_base", pos, rows, "link_tcp", real_key="ufactory_xarm6", repository="xArm-Developer/xarm_ros",
               lengths=[0.12, 0.147, 0.2845, 0.1, 0.2425, 0.076, 0.12], home={"joint2": 0.93, "joint3": 1.29, "joint5": 0.92})
    return (text.replace('kp="100"', 'kp="2000"').replace('damping="10"', 'damping="200"'), *rest)


def psm(pos, licence, quat="1 0 0 0"):
    rows = [("psm_yaw_joint", "psm_yaw", "hinge", "0 0 1", -1.57, 1.57), ("psm_pitch_end_joint", "psm_pitch", "hinge", "0 1 0", -0.78, 0.78),
            ("psm_main_insertion_joint", "psm_insertion", "slide", "0 0 1", 0.0, 0.24), ("psm_tool_roll_joint", "psm_tool_roll", "hinge", "0 0 1", -2.27, 2.27),
            ("psm_tool_pitch_joint", "psm_tool_pitch", "hinge", "0 1 0", -1.57, 1.57), ("psm_tool_yaw_joint", "psm_tool_yaw", "hinge", "1 0 0", -1.4, 1.4)]
    jaws = [("psm_tool_gripper1_joint", "psm_gripper1", "hinge", "1 0 0", -0.5, 0.5), ("psm_tool_gripper2_joint", "psm_gripper2", "hinge", "1 0 0", -0.5, 0.5)]
    return arm("da Vinci Research Kit patient side manipulator (PSM)", licence,
               "unverified: joint names follow ORBIT-Surgical's PSM, the ranges are rounded", "psm_base_link", pos, rows, "psm_tool_tip",
               jaws, real_key="dvrk_psm", repository="med-air/SurRoL", quat=quat, tip=0.08)


def carried(example: str, files: list[str]):
    """The robot record and stand-in files an older example already holds, by path under env/."""
    robot = json.loads((EX / example / "env/robot.json").read_text())
    return robot, {path: (EX / example / "env" / path).read_text() for path in files}


PANDA = "assets/robots/franka_emika_panda/panda.xml"
ARMS = {"xarm6": xarm6}  # generated arm stand-ins the table family includes, by name; the UR5e and the Panda are attached
PANDA_JOINTS = [f"r_joint{i}" for i in range(1, 8)]
PANDA_HOME = dict(zip(PANDA_JOINTS, (0.0, 0.0, 0.0, -1.5708, 0.0, 1.5708, -0.7853)))  # MuJoCo Menagerie's own home key: zero is outside joint 4's range


# ---- families ----------------------------------------------------------------------------------------------------

def table(spec: dict) -> dict:
    """A table 0.8 m square with its top at 0.8 m, an arm at its edge, objects, fixtures and regions."""
    files, rows, parts, tail = {}, [], "", ""
    which = spec.get("arm", "panda")
    if which == "panda":
        robot, held = carried("robosuite", [PANDA])
        robot.pop("original_controller", None)
        files.update(held)
        head = f'  <asset><model name="robot" file="{PANDA}"/></asset>\n'
        mount = '    <body name="mount" pos="-0.56 0 0.8"><attach model="robot" body="link0" prefix="r_"/></body>\n'
        joints, hand, home = PANDA_JOINTS, "body:r_hand", PANDA_HOME
    elif which == "ur5e":
        text, robot, joints, home = ur5e()
        name = "assets/robots/universal_robots_ur5e/ur5e.xml"
        files[name] = text
        robot["stand_in"]["file"] = name
        head, hand = f'  <asset><model name="robot" file="{name}"/></asset>\n', "site:attachment_site"
        mount = '    <body name="mount" pos="-0.5 0 0.8"><attach model="robot" body="base" prefix=""/></body>\n'
        if spec.get("suction"):
            tail = CUP_ACTUATOR
            robot["actuators"].append("suction")
            robot["suction"] = {"body": "suction_cup", "site": "suction_tip", "newtons": 20, "note": "ours, by MuJoCo adhesion"}
            robot["action"]["low"].append(0.0)
            robot["action"]["high"].append(1.0)
    else:
        text, robot, joints, home = ARMS[which]("-0.5 0 0.8") if which != "psm" else psm(*spec.get("psm_at", ("-0.3 0 0.8", spec["psm_licence"])))
        name = f"robot_{which}.xml"
        files[name] = text
        robot["stand_in"]["file"] = name
        head, mount, hand = f'  <include file="{name}"/>\n', "", "site:" + robot["end_effector"]
    robot["native"] = spec["native_robot"]
    for kind, args in spec.get("fixtures", []):
        xml, row = {"drawer": drawer, "door": door, "block": block}[kind](*args)
        parts, rows = parts + xml, rows + [row]
    for o in spec.get("objects", []):
        parts += obj_xml(o, TOP)
        rows.append({"name": o["name"], "body": o["name"], "category": o["category"], "role": "object", "made_by": "carried",
                     "mass": o["mass"], "licence": "ours", "native_made_by": "primitive (stand-in for the benchmark's own mesh)"})
    parts += spec.get("sites", "")
    files["scene.xml"] = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_make.py: the table, the objects and the fixtures are '
                          'primitives of ours standing in for the benchmark\'s own meshes. -->\n'
                          f'<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n  <compiler angle="radian"/>\n  <option timestep="0.002" cone="elliptic" impratio="20"/>\n{head}'
                          '  <worldbody>\n    <light pos="0 0 3" dir="0 0 -1"/>\n    <geom name="floor" type="plane" size="3 3 0.1"/>\n'
                          f'{mount}    <geom name="table" type="box" pos="0 0 {TOP - 0.025}" size="0.4 0.4 0.025" rgba="0.6 0.5 0.4 1" '
                          f'friction="1 0.005 0.0001"/>\n    <camera name="front" pos="1.1 0 1.6" xyaxes="0 1 0 -0.55 0 0.84"/>\n{parts}'
                          f'  </worldbody>\n{tail}</mujoco>\n')
    keys = [{"name": "robot_joint_pos", "read": "qpos", "joints": joints, "dim": len(joints)},
            {"name": "eef_pos", "read": hand + "/pos", "dim": 3}]
    keys += [{"name": o["name"] + "_pos", "read": f'body:{o["name"]}/pos', "dim": 3} for o in spec.get("objects", [])]
    keys += [{"name": j["name"], "read": f'joint:{j["name"]}/qpos', "dim": 1} for row in rows for j in row.get("joints", [])]
    keys += [{"name": name, "read": f"site:{name}/pos", "dim": 3} for name in spec.get("goal_sites", [])]
    variables = [{"target": f'body:{o["name"]}/pos.xy', "uniform": {"lo": [o["x"] - 0.02, o["y"] - 0.02], "hi": [o["x"] + 0.02, o["y"] + 0.02]}}
                 for o in spec.get("objects", []) if not o.get("fixed_start")]
    variables += spec.get("variables", [])
    return {"files": files, "robot": robot, "objects": rows, "keys": keys, "variables": variables, "settle": 50,
            "fixed": {f"joint:{joint}/qpos": angle for joint, angle in home.items()}, "hz": (500, 20), "cameras": ["front"]}


def mocap_hand(spec: dict) -> dict:
    """A gripper welded to a mocap body over a table: the part of the arm the task controls."""
    o = spec["objects"][0]
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_make.py: the arm is a mocap-welded gripper, which is what the '
             'task controls; the table and the object are primitives of ours. -->\n'
             f'<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n  <option timestep="0.002" cone="elliptic" impratio="20"/>\n  <worldbody>\n    <light pos="1.3 0.75 2" dir="0 0 -1"/>\n'
             '    <geom name="floor" type="plane" size="3 3 0.1"/>\n    <geom name="table" type="box" pos="1.3 0.75 0.2" size="0.25 0.35 0.2" friction="1 0.005 0.0001"/>\n'
             '    <body name="mocap" mocap="true" pos="1.34 0.75 0.53"/>\n    <body name="hand" pos="1.34 0.75 0.53"><freejoint name="hand_free"/>\n'
             '      <geom name="hand_geom" type="box" size="0.02 0.03 0.02" mass="0.5"/><site name="grip" pos="0 0 -0.055" size="0.005"/>\n'
             '      <body name="r_finger" pos="0 0.055 -0.045"><joint name="r_finger_joint" type="slide" axis="0 -1 0" range="0 0.05" damping="50"/>'
             '<geom type="box" size="0.01 0.005 0.025" mass="0.05" friction="1 0.1 0.002"/></body>\n'
             '      <body name="l_finger" pos="0 -0.055 -0.045"><joint name="l_finger_joint" type="slide" axis="0 1 0" range="0 0.05" damping="50"/>'
             '<geom type="box" size="0.01 0.005 0.025" mass="0.05" friction="1 0.1 0.002"/></body>\n    </body>\n'
             f'{obj_xml(o, 0.4)}{spec["sites"]}  </worldbody>\n'
             '  <tendon><fixed name="squeeze"><joint joint="r_finger_joint" coef="0.5"/><joint joint="l_finger_joint" coef="0.5"/></fixed></tendon>\n'
             '  <actuator><position name="fingers" tendon="squeeze" kp="6000" ctrllimited="true" ctrlrange="0 0.05"/></actuator>\n'
             '  <equality><weld body1="mocap" body2="hand" solref="0.02 1"/><joint joint1="l_finger_joint" joint2="r_finger_joint"/></equality>\n</mujoco>\n')
    robot = {"robot": spec["robot_name"], "notes": spec["robot_note"], "actuators": ["fingers"],
             "controller": {"type": "mocap_weld", "mocap_body": "mocap", "mocap": "mocap", "action": "delta_xyz", "action_scale": 0.05,
                            "clip_low": [1.05, 0.4, 0.42], "clip_high": [1.55, 1.1, 0.9]},
             "action": {"low": [-1.0, -1.0, -1.0, 0.0], "high": [1.0, 1.0, 1.0, 0.05]}, "base": "hand", "end_effector": "grip",
             "native": spec["native_robot"]}
    keys = [{"name": "grip_pos", "read": "site:grip/pos", "dim": 3}, {"name": "fingers", "read": "joint:r_finger_joint/qpos", "dim": 1},
            {"name": "object_pos", "read": f'body:{o["name"]}/pos', "dim": 3}, {"name": "object_quat", "read": f'body:{o["name"]}/quat', "dim": 4},
            {"name": "desired_goal", "read": "site:goal/pos", "dim": 3}]
    rows = [{"name": o["name"], "body": o["name"], "category": o["category"], "role": "object", "made_by": "carried", "mass": o["mass"], "licence": "ours"}]
    return {"files": {"scene.xml": scene}, "robot": robot, "objects": rows, "keys": keys, "variables": spec["variables"], "settle": 20,
            "hz": (500, 25), "cameras": []}


def planar(spec: dict) -> dict:
    """Bodies that move in the plane on two slides (and a yaw hinge), written in the scene itself."""
    parts, actuators, lows, highs, keys = "", "", [], [], []
    for b in spec["bodies"]:
        yaw = f'<joint name="{b["name"]}_yaw" type="hinge" axis="0 0 1" damping="{b.get("yaw_damping", 0.05)}"/>' if b.get("yaw") else ""
        parts += (f'    <body name="{b["name"]}" pos="{b["x"]} {b["y"]} {b["z"]}"><joint name="{b["name"]}_x" type="slide" axis="1 0 0" damping="{b["damping"]}"/>'
                  f'<joint name="{b["name"]}_y" type="slide" axis="0 1 0" damping="{b["damping"]}"/>{yaw}{b["geoms"]}</body>\n')
        keys.append({"name": b["name"] + "_pos", "read": f'body:{b["name"]}/pos.xy', "dim": 2})
        if b.get("drive") == "position":
            for axis in "xy":
                actuators += f'<position name="{b["name"]}_{axis}_act" joint="{b["name"]}_{axis}" kp="{b["kp"]}" ctrllimited="true" ctrlrange="{b["lo"]} {b["hi"]}"/>'
                lows.append(b["lo"])
                highs.append(b["hi"])
        elif b.get("drive") == "force":
            for axis in ("x", "y") + (("yaw",) if b.get("yaw") else ()):
                actuators += f'<motor name="{b["name"]}_{axis}_act" joint="{b["name"]}_{axis}" gear="{b["gear"]}" ctrllimited="true" ctrlrange="-1 1"/>'
                lows.append(-1.0)
                highs.append(1.0)
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_make.py. -->\n<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n'
             '  <compiler angle="radian"/>\n  <option timestep="0.002"/>\n  <worldbody>\n    <light pos="0 0 5" dir="0 0 -1"/>\n'
             f'    <camera name="top" pos="0 0 {spec.get("camera_z", 3)}" zaxis="0 0 1"/>\n    <geom name="floor" type="plane" size="15 15 0.1"/>\n'
             f'{parts}{spec.get("sites", "")}{spec.get("static", "")}  </worldbody>\n  <actuator>{actuators}</actuator>\n</mujoco>\n')
    names = [word.split('"')[1] for word in actuators.split("name=")[1:]]
    robot = {"robot": spec["robot_name"], "notes": spec["robot_note"], "actuators": names,
             "controller": {"type": "joint_position" if spec["bodies"][0].get("drive") == "position" else "torque"},
             "action": {"low": lows, "high": highs}, "base": spec["bodies"][0]["name"], "native": spec["native_robot"]}
    return {"files": {"scene.xml": scene}, "robot": robot, "objects": spec.get("object_rows", []), "keys": keys + spec.get("keys", []),
            "variables": spec["variables"], "settle": 0, "hz": spec.get("hz", (500, 10)), "cameras": ["top"]}


def quadrotor(spec: dict) -> dict:
    """One quadrotor in free flight, four rotor thrusts, a target site."""
    q = spec["quad"]
    a, top, k = q["arm"] * 0.7071, q["mass"] * 9.81 * q["thrust_to_weight"] / 4, q["yaw_gear"]
    rotors = "".join(f'<site name="rotor{i}" pos="{x * a:.5f} {y * a:.5f} 0" size="{q["arm"] * 0.6:.4f} 0.002" type="cylinder" rgba="0.2 0.2 0.2 0.5"/>'
                     for i, (x, y) in enumerate(((1, -1), (-1, -1), (-1, 1), (1, 1))))
    motors = "".join(f'<motor name="rotor{i}" site="rotor{i}" gear="0 0 1 0 0 {k if i % 2 else -k}" ctrllimited="true" ctrlrange="0 {top:.4f}"/>' for i in range(4))
    sim, control = spec["hz"]
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_make.py. Each motor\'s control is its thrust in newtons; gear adds '
             'the reaction torque about z. unverified: which rotors turn which way. -->\n'
             f'<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n  <option timestep="{1 / sim:.10g}" integrator="RK4"/>\n  <worldbody>\n    <light pos="0 0 4"/>\n'
             '    <camera name="side" pos="0 -2.5 1" xyaxes="1 0 0 0 0 1"/>\n    <geom name="floor" type="plane" size="5 5 0.1"/>\n'
             f'    <site name="target" pos="{" ".join(map(str, spec["target"]))}" size="0.03" rgba="1 0 0 0.6"/>\n{spec.get("static", "")}'
             f'    <body name="drone" pos="{" ".join(map(str, spec["start"]))}"><freejoint name="drone"/>'
             f'<inertial pos="0 0 0" mass="{q["mass"]}" diaginertia="{q["ixx"]} {q["ixx"]} {q["izz"]}"/>'
             f'<geom name="frame" type="cylinder" size="{q["arm"] * 1.5:.4f} 0.0125" mass="0"/>{rotors}</body>\n  </worldbody>\n'
             f'  <actuator>{motors}</actuator>\n</mujoco>\n')
    robot = {"robot": q["name"], "notes": q["note"], "actuators": [f"rotor{i}" for i in range(4)], "controller": {"type": "torque"},
             "action": {"low": [0.0] * 4, "high": [round(top, 4)] * 4}, "base": "drone", "native": spec["native_robot"]}
    keys = [{"name": "position", "read": "body:drone/pos", "dim": 3}, {"name": "orientation_quat", "read": "body:drone/quat", "dim": 4},
            {"name": "velocity", "read": "body:drone/linvel", "dim": 3}, {"name": "angular_velocity", "read": "body:drone/angvel", "dim": 3},
            {"name": "target", "read": "site:target/pos", "dim": 3}]
    return {"files": {"scene.xml": scene}, "robot": robot, "objects": spec.get("object_rows", []), "keys": keys, "variables": spec["variables"],
            "settle": 0, "hz": spec["hz"], "cameras": ["side"]}


def legged(spec: dict) -> dict:
    """The Unitree Go1 stand-in of the legged-gym example on a plane, with boxes for a course."""
    robot, held = carried("legged-gym", ["go1_torque.xml"])
    robot["native"] = spec["native_robot"]
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_make.py. -->\n<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n'
             '  <option timestep="0.005"/>\n  <include file="go1_torque.xml"/>\n  <worldbody>\n    <light pos="0 0 4" dir="0 0 -1"/>\n'
             f'    <geom name="floor" type="plane" size="30 30 0.1" friction="1 0.005 0.0001"/>\n{spec.get("static", "")}  </worldbody>\n</mujoco>\n')
    keys = [{"name": "joint_positions", "read": "qpos", "minus": "default", "dim": 19}, {"name": "base_linvel", "read": "body:trunk/linvel", "dim": 3},
            {"name": "base_angvel", "read": "body:trunk/angvel", "dim": 3}, {"name": "base_up", "read": "body:trunk/up", "dim": 3}]
    return {"files": {**held, "scene.xml": scene}, "robot": robot, "objects": spec.get("object_rows", []), "keys": keys, "variables": [],
            "settle": 0, "hz": (200, 50), "cameras": []}


def rooms(spec: dict) -> dict:
    """The Hello Robot Stretch stand-in of the habitat example in a walled floor with furniture and a goal."""
    robot, held = carried("habitat", ["robot_stretch.xml"])
    robot["native"] = spec["native_robot"]
    w, d = spec["floor"]
    walls = "".join(f'    <geom name="wall_{i}" type="box" pos="{x} {y} 1.25" size="{sx} {sy} 1.25" rgba=".85 .85 .8 1"/>\n'
                    for i, (x, y, sx, sy) in enumerate(((0, d, w, 0.05), (0, -d, w, 0.05), (w, 0, 0.05, d), (-w, 0, 0.05, d))))
    parts, rows = "", []
    for name, x, y, sx, sy, sz, sites in spec["furniture"]:
        xml, row = block(name, x, y, sx, sy, sz, base=0.0, rgba=".45 .3 .2 1", sites=sites)
        parts, rows = parts + xml, rows + [row]
    for o in spec.get("objects", []):
        parts += obj_xml(o, 0.0)
        rows.append({"name": o["name"], "body": o["name"], "category": o["category"], "role": "object", "made_by": "carried", "mass": o["mass"],
                     "licence": "ours", "native_made_by": "primitive (stand-in for a scanned or authored mesh)"})
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_make.py: one walled floor with box furniture of ours stands in for '
             'the benchmark\'s scanned or generated houses. -->\n'
             f'<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n  <compiler angle="radian"/>\n  <option timestep="0.002"/>\n'
             '  <include file="robot_stretch.xml"/>\n  <worldbody>\n    <light pos="0 0 2.6" dir="0 0 -1"/>\n'
             f'    <camera name="overview" pos="0 -{d + 1} {d + 1}" xyaxes="1 0 0 0 0.66 0.75"/>\n    <geom name="floor" type="plane" size="{w + 1} {d + 1} 0.1"/>\n'
             f'{walls}{parts}{spec.get("sites", "")}  </worldbody>\n</mujoco>\n')
    keys = [{"name": "base_pos", "read": "body:base_link/pos", "dim": 3}, {"name": "base_quat", "read": "body:base_link/quat", "dim": 4},
            {"name": "base_linvel", "read": "body:base_link/linvel", "dim": 3}] + spec.get("keys", [])
    start = spec["start"]
    variables = [{"target": "body:base_link/pos.xy", "uniform": {"lo": [start[0] - 0.3, start[1] - 0.3], "hi": [start[0] + 0.3, start[1] + 0.3]}},
                 {"target": "body:base_link/yaw", "uniform": {"lo": [-3.14], "hi": [3.14]}}] + spec.get("variables", [])
    return {"files": {**held, "scene.xml": scene}, "robot": robot, "objects": rows, "keys": keys, "variables": variables, "settle": 50,
            "hz": (500, 10), "cameras": ["overview"]}


FAMILIES = {"table": table, "mocap_hand": mocap_hand, "planar": planar, "quadrotor": quadrotor, "legged": legged, "rooms": rooms}


# ---- predicates --------------------------------------------------------------------------------------------------

def near(a, b, lt, xy=False):
    return {"atom": "distance_xy" if xy else "distance", "a": a, "b": b, "lt": lt}


def closer(a, b, margin, xy=False, weight=1.0):
    return {"atom": "distance_xy" if xy else "distance", "a": a, "b": b, "tolerance": {"lo": None, "hi": 0.0, "margin": margin}, "weight": weight}


def on(a, region_name, atom="on"):
    return {"atom": atom, "a": "body:" + a, "region": region_name}


WALK = [{"atom": "spin", "a": "body:trunk", "tolerance": {"lo": None, "hi": 0.0, "margin": 2.0}, "weight": 0.5},
        {"atom": "up", "a": "body:trunk", "tolerance": {"lo": 0.9, "hi": None, "margin": 0.9}, "weight": 0.5},
        {"atom": "control", "tolerance": {"lo": None, "hi": 0.0, "margin": 1.0}, "weight": 0.01}]
FALLEN = {"atom": "up", "a": "body:trunk", "lt": 0.0}
OSC = {"controller": "OSC_POSE, 7-D: delta position, delta axis-angle, gripper", "ours": "joint position targets, 8-D"}
IK = {"controller": "end-effector pose through CoppeliaSim planning or IK (RLBench action modes)", "ours": "joint position targets, 8-D"}
SUCTION = {"controller": "pick and place poses in SE(2), executed by a scripted primitive with a suction cup", "ours": "joint position targets, 6-D, and a suction cup of ours (MuJoCo adhesion, up to 20 N)"}
CAMERAS = {"cameras": "the benchmark's RGB (and depth) cameras; the form holds no camera read"}
STRETCH = {"note": "the stand-in carries Stretch 3's joint names; the benchmark's discrete or velocity base actions are not in the form"}
CF2X = {"name": "Crazyflie 2.x, X layout", "mass": 0.027, "ixx": 1.4e-5, "izz": 2.17e-5, "arm": 0.0397, "thrust_to_weight": 2.25, "yaw_gear": 0.02513,
        "note": "mass, inertia, arm and thrust to weight are those of gym-pybullet-drones' cf2x.urdf (MIT), the same airframe"}


def cube(name, x, y, s=0.02, rgba="0.8 0.2 0.2 1", top=None, mass=0.08, shape="box"):
    return obj(name, shape, [s, s, s] if shape == "box" else [s, s], x, y, mass, rgba, top)


def bin_walls(x, y):
    walls = [(f"bin_wall_{i}", x + dx, y + dy, sx, sy, 0.04) for i, (dx, dy, sx, sy) in
             enumerate(((0.09, 0, 0.005, 0.09), (-0.09, 0, 0.005, 0.09), (0, 0.09, 0.09, 0.005), (0, -0.09, 0.09, 0.005)))]
    return [("block", wall) for wall in walls]


def socket(name, x, y, hole):
    return ("block", (name, x, y, 0.04, 0.04, 0.01, TOP, "0.4 0.4 0.45 1", f'<site name="{hole}" pos="0 0 0.03" size="0.006"/>'))


def nav(slug, native_id, note, instruction, target, threshold, form, leaves, not_in, extra=None, floor=(4, 4), start=(-2.5, -2.5)):
    """One navigation package: reach ``target`` (a furniture name or a goal site) within ``threshold`` metres in the plane."""
    spec = {"slug": slug, "family": "rooms", "native_id": native_id, "scene_note": note, "instructions": [instruction], "floor": floor, "start": start,
            "furniture": [("sofa", -2.6, 1.5, 0.45, 0.9, 0.22, ""), ("table", 0.5, -2.4, 0.5, 0.4, 0.37, ""), ("bed", 2.6, 2.4, 1.0, 0.8, 0.25, ""),
                          ("chair", 2.2, -1.0, 0.25, 0.25, 0.23, ""), ("tv_stand", -0.5, 3.4, 0.6, 0.2, 0.3, "")],
            "native_robot": STRETCH, "success": near("body:base_link", target, threshold, xy=True), "metric": "spl", "horizon": 500, "form": form,
            "leaves": leaves, "not_in": not_in + [CAMERAS], "native": {}}
    spec.update(extra or {})
    return spec


def flight(slug, native_id, note, instruction, quad, hz, start, target, variables, form, leaves, native_robot, extra=None):
    spec = {"slug": slug, "family": "quadrotor", "native_id": native_id, "scene_note": note, "instructions": [instruction], "quad": quad, "hz": hz,
            "start": start, "target": target, "variables": variables, "native_robot": native_robot, "metric": "mean_return", "horizon": 500,
            "reward": [closer("body:drone", "site:target", 2.0)], "terminate": {"atom": "height", "a": "body:drone", "lt": 0.03}, "form": form,
            "leaves": leaves, "not_in": [], "native": {}}
    spec.update(extra or {})
    return spec


def tabletop(slug, native_id, note, instructions, success, leaves, native_robot=OSC, horizon=400, form=None, **more):
    spec = {"slug": slug, "family": "table", "native_id": native_id, "scene_note": note, "instructions": instructions, "success": success,
            "leaves": leaves, "native_robot": native_robot, "metric": "success_rate", "horizon": horizon, "form": form, "not_in": [CAMERAS], "native": {}}
    spec.update(more)
    return spec


GENERIC_QUAD = {"name": "a generic X quadrotor (ours)", "mass": 1.0, "ixx": 0.01, "izz": 0.02, "arm": 0.17, "thrust_to_weight": 2.5, "yaw_gear": 0.016,
                "note": "ours: mass, inertia, arm and thrust to weight are round numbers, not the benchmark's airframe (unverified)"}
PSM_SURROL = "MIT (SurRoL's dVRK URDF)"

SPECS = [
    # -- table-top arm, Franka Emika Panda (the stand-in the robosuite example holds)
    tabletop("mimicgen", "Stack_D0", "MimicGen Stack_D0: robosuite's Stack with MimicGen's default reset distribution.",
             ["Stack the red cube on the green cube."], on("cubeA", "cubeB_top"),
             "the D1 and D2 reset distributions, the other eleven tasks, the generated demonstration datasets and the data generation itself",
             objects=[cube("cubeA", 0.0, -0.08), cube("cubeB", 0.0, 0.08, 0.025, "0.2 0.7 0.2 1", top="cubeB_top")],
             native={"success": "cubeA rests on cubeB and the gripper does not touch cubeA (robosuite Stack._check_success)"},
             not_in=[CAMERAS, {"atom": "the gripper is not touching cubeA"}]),
    tabletop("libero-plus", "libero_spatial, one perturbed task", "LIBERO-Plus: one LIBERO-Spatial task; the benchmark perturbs camera, robot start, language, light, background, noise and layout.",
             ["Pick up the black bowl and place it on the plate.", "Put the black bowl onto the plate."], on("akita_black_bowl_1", "plate_1_top"),
             "every perturbation axis but the object layout (the reset spread here), and the other LIBERO suites",
             objects=[obj("akita_black_bowl_1", "cylinder", [0.05, 0.025], -0.05, -0.12, 0.2, "0.1 0.1 0.1 1", category="akita_black_bowl"),
                      obj("plate_1", "cylinder", [0.09, 0.008], 0.05, 0.12, 0.25, "0.9 0.9 0.9 1", top="plate_1_top", category="plate"),
                      obj("cookies_1", "box", [0.04, 0.03, 0.02], 0.15, -0.15, 0.15, "0.8 0.7 0.4 1", category="cookies")],
             native={"bddl_goal": "(On akita_black_bowl_1 plate_1)", "perturbations": "camera, robot initial state, language, light, background, sensor noise, object layout"}),
    tabletop("colosseum", "slide_block_to_target", "THE COLOSSEUM: RLBench's slide_block_to_target, one of its 20 tasks, with no perturbation factor applied.",
             ["Slide the block to the target."], on("block", "target"), "the 14 perturbation factors (colour, texture, size, light, distractor, camera, table) and the other 19 tasks",
             native_robot=IK, objects=[cube("block", 0.0, 0.0, 0.03)], sites=region("target", 0.0, 0.2, 0.06, 0.06),
             native={"success": "RLBench DetectedCondition: the block is inside the target's proximity sensor"}),
    tabletop("peract-rlbench18", "open_drawer", "PerAct's 18-task RLBench protocol: open_drawer, one variation (the bottom drawer).",
             ["Open the bottom drawer."], {"atom": "joint", "joint": "drawer_slide", "gt": 0.15}, "the other 17 tasks, the 249 variations, the four RGB-D cameras and the 25 test episodes a task",
             native_robot=IK, fixtures=[("drawer", ("drawer", 0.2, 0.0, 0.2))],
             native={"success": "RLBench JointCondition on the drawer's joint", "threshold": "unverified: 0.15 m is ours"}),
    tabletop("furniturebench", "one_leg", "FurnitureBench one_leg: screw one leg into the square table top. The parts here are primitives, not the printable models.",
             ["Assemble one leg onto the table top."], near("body:leg", "site:leg_hole", 0.02), "the screwing itself (a distance stands for it), the other seven furniture models, the AprilTag poses and the real-robot protocol",
             fixtures=[("block", ("table_top", 0.08, 0.05, 0.08, 0.08, 0.01, TOP, "0.9 0.9 0.9 1", '<site name="leg_hole" pos="0.06 0.06 0.04" size="0.008"/>'))],
             objects=[obj("leg", "cylinder", [0.012, 0.04], -0.1, -0.15, 0.05, "0.9 0.9 0.9 1")], horizon=600,
             native={"success": "the leg's pose relative to the table top is within the assembled pose's thresholds (FurnitureSim)", "threshold": "unverified: 0.02 m is ours"}),
    tabletop("arnold", "PickupObject", "ARNOLD PickupObject: lift the object to a goal height and hold it. The original runs in Isaac Sim on 3D-FRONT scenes.",
             ["Raise the bottle 20 centimetres above the ground."], {"held": {"steps": 40, "of": {"atom": "height", "a": "body:bottle", "lo": TOP + 0.21, "hi": TOP + 0.31}}},
             "the other seven tasks (fluids among them), the continuous goal states beyond this one, the scenes and the five cameras",
             objects=[obj("bottle", "cylinder", [0.03, 0.06], 0.0, 0.0, 0.2, "0.2 0.5 0.8 1")],
             native={"success": "the object stays within a tolerance of the goal height for two seconds", "tolerance": "unverified: a 0.05 m band either side is ours"}),
    tabletop("vlabench", "select_fruit", "VLABench select_fruit: put the named fruit on the plate, among distractors.",
             ["Put the apple on the plate."], on("apple", "plate_top"), "the language variation, the other primitive and composite tasks, and the Objaverse meshes",
             objects=[obj("apple", "sphere", [0.035], -0.05, -0.15, 0.15, "0.8 0.1 0.1 1"), obj("banana", "box", [0.07, 0.02, 0.02], -0.05, 0.0, 0.12, "0.9 0.8 0.2 1"),
                      obj("plate", "cylinder", [0.09, 0.008], 0.1, 0.15, 0.25, "0.9 0.9 0.9 1", top="plate_top")],
             native={"success": "the target entity is on the target container (VLABench conditions)"}),
    tabletop("voxposer", "PutRubbishInBin", "VoxPoser's RLBench set: PutRubbishInBin.", ["Throw away the rubbish into the bin."], on("rubbish", "bin_inside", "in"),
             "the language model that writes the value maps, and the other tasks of the set", native_robot=IK,
             fixtures=bin_walls(0.1, 0.18), objects=[cube("rubbish", -0.05, -0.1, 0.02, "0.6 0.6 0.6 1", mass=0.03), cube("tomato1", 0.1, -0.15, 0.025, "0.8 0.1 0.1 1", shape="sphere")],
             sites=region("bin_inside", 0.1, 0.18, 0.085, 0.085, TOP + 0.04, 0.04), native={"success": "RLBench DetectedCondition: the rubbish is inside the bin's sensor"}),
    tabletop("industreal", "IndustRealTaskPegsInsert", "IndustReal peg insertion: the peg into its socket. The original uses SDF contact in Isaac Gym.",
             ["Insert the peg into the socket."], near("body:peg", "site:socket_hole", 0.005), "the SDF contact model, the gear task, the curriculum and the real-robot transfer",
             fixtures=[socket("socket", 0.1, 0.0, "socket_hole")], objects=[obj("peg", "cylinder", [0.008, 0.025], -0.05, 0.1, 0.03, "0.7 0.7 0.75 1")],
             native={"success": "the peg's keypoints are within a threshold of the socket's", "threshold": "unverified: 0.005 m is ours"}),
    tabletop("automate", "one assembly of the 100", "AutoMate: assemble a plug into its socket. Which of the 100 assemblies is not chosen: the two parts here are a cylinder and a block.",
             ["Assemble the plug into the socket."], near("body:plug", "site:socket_hole", 0.005), "the 100 part geometries, the disassembly-derived demonstrations and the SDF contact model",
             fixtures=[socket("socket", 0.12, -0.05, "socket_hole")], objects=[obj("plug", "cylinder", [0.01, 0.02], -0.05, 0.12, 0.03, "0.8 0.6 0.2 1")],
             native={"success": "the plug is inserted to its assembled pose within a threshold", "threshold": "unverified: 0.005 m is ours"}),
    tabletop("text2reward", "PickCube-v0", "Text2Reward's ManiSkill2 set: PickCube-v0, for which the method writes a dense reward from the instruction.",
             ["Pick up the cube and move it to the goal position."], near("body:cube", "site:goal", 0.025), "the generated reward code (this package's reward is the success rule), the Meta-World and locomotion tasks",
             native_robot={"controller": "pd_ee_delta_pose", "ours": "joint position targets, 8-D"}, objects=[cube("cube", 0.0, 0.0)],
             sites=goal("goal", 0.05, 0.1, TOP + 0.2), goal_sites=["goal"],
             variables=[{"target": "site:goal/pos", "uniform": {"lo": [-0.1, -0.1, TOP + 0.1], "hi": [0.1, 0.1, TOP + 0.3]}}],
             native={"success": "the cube is within goal_thresh 0.025 m of the goal and the robot is static"}, not_in=[CAMERAS, {"atom": "the robot is static"}]),
    tabletop("tacsl", "peg insertion with tactile sensing", "TacSL: peg insertion with GelSight tactile images on the fingers. The tactile image is not in the form.",
             ["Insert the peg into the socket."], near("body:peg", "site:socket_hole", 0.005), "the tactile RGB images and force fields, which are the benchmark's point, and its policy distillation",
             fixtures=[socket("socket", 0.1, 0.05, "socket_hole")], objects=[obj("peg", "cylinder", [0.008, 0.025], -0.02, -0.1, 0.03, "0.7 0.7 0.75 1")],
             native={"success": "the peg is inserted within a threshold", "threshold": "unverified: 0.005 m is ours"},
             not_in=[CAMERAS, {"key": {"name": "tactile_rgb", "read": "GelSight image on each finger"}}, {"key": {"name": "tactile_force_field", "read": "shear and normal force field"}}]),
    tabletop("d4rl-manip", "kitchen-complete-v0", "D4RL kitchen: the Franka kitchen with its microwave and slide cabinet. The kettle and the light switch of the four-part goal are not built.",
             ["Open the microwave and the slide cabinet."],
             {"and": [{"atom": "joint", "joint": "microwave_hinge", "lt": -0.45}, {"atom": "joint", "joint": "slide_cabinet_slide", "gt": 0.07}]},
             "the kettle and the light switch, the 9-D joint velocity action, the datasets (complete, partial, mixed) and the Adroit sets",
             native_robot={"controller": "joint velocity, 9-D", "ours": "joint position targets, 8-D"},
             fixtures=[("door", ("microwave", 0.2, 0.15, -2.094, 0.0)), ("drawer", ("slide_cabinet", 0.2, -0.2, 0.44))], horizon=280,
             native={"reward": "the number of the four parts within BONUS_THRESH 0.3 of their goal values", "goals": {"microwave": -0.75, "slide cabinet": 0.37},
                     "note": "unverified: the joint names, and that the thresholds here are the goal value less 0.3"},
             not_in=[CAMERAS, {"atom": "kettle at its goal pose"}, {"atom": "light switch on"}]),
    tabletop("robohive", "FrankaReachRandom-v0", "RoboHive FrankaReachRandom-v0: reach a random target with the hand.", ["Reach the target."],
             near("body:r_hand", "site:target", 0.05), "the other suites (hand, kitchen, muscle, quadruped) and the visual variants",
             native_robot={"controller": "joint position, normalised", "ours": "joint position targets, 8-D"}, sites=goal("target", 0.0, 0.0, TOP + 0.3), goal_sites=["target"],
             variables=[{"target": "site:target/pos", "uniform": {"lo": [-0.2, -0.3, TOP + 0.1], "hi": [0.2, 0.3, TOP + 0.5]}}],
             reward=[closer("body:r_hand", "site:target", 1.0)], form="ours: one bounded distance term stands for the original's reach, bonus and penalty terms",
             native={"reward": "weighted reach distance, bonus and penalty (robohive reach_v0)", "threshold": "unverified: 0.05 m is ours"}),
    tabletop("eureka", "FrankaCabinet", "Eureka's Isaac Gym set: FrankaCabinet, open the cabinet's top drawer. Eureka writes the reward; this is the task's own fitness.",
             ["Open the cabinet drawer."], {"atom": "joint", "joint": "drawer_top_slide", "gt": 0.39}, "the reward search itself, and the other 28 tasks (the Shadow Hand pen spin among them)",
             native_robot={"controller": "joint position targets, 9-D, scaled by dof speed", "ours": "joint position targets, 8-D"},
             fixtures=[("drawer", ("drawer_top", 0.25, 0.0, 0.4))], reward=[{"atom": "joint", "joint": "drawer_top_slide", "tolerance": {"lo": 0.39, "hi": None, "margin": 0.39}}],
             form="ours: the drawer's opening, bounded, stands for the task fitness", native={"fitness": "the drawer is open past 0.39 m (unverified)"}),
    # -- table-top arm, generated stand-ins
    tabletop("ravens", "block-insertion", "Ravens block-insertion: put the L-shaped block into its fixture.", ["Put the L-shaped block in the L-shaped fixture."],
             near("body:block", "site:fixture_slot", 0.01), "the block's L shape and the 15 degree rotation check, the other nine Ravens tasks and the CLIPort language tasks",
             arm="ur5e", suction=True, native_robot=SUCTION, fixtures=[("block", ("fixture", 0.1, 0.15, 0.05, 0.05, 0.005, TOP, "0.4 0.4 0.4 1", '<site name="fixture_slot" pos="0 0 0.03" size="0.01"/>'))],
             objects=[obj("block", "box", [0.04, 0.02, 0.02], -0.05, -0.15, 0.1)], horizon=200,
             native={"success": "the block's pose is within 0.01 m and 15 degrees of the fixture's (ravens tasks/task.py)", "metric": "partial reward by matched poses"}),
    tabletop("vima-bench", "visual_manipulation", "VIMA-Bench visual_manipulation: put the object shown in the prompt into the container shown.",
             ["Put the red block into the container."], on("block", "container_inside", "in"), "the multimodal prompt (images in the instruction), the other 16 tasks and the four generalisation levels",
             arm="ur5e", suction=True, native_robot=SUCTION, fixtures=bin_walls(0.1, 0.15), objects=[cube("block", -0.05, -0.15, 0.025)],
             sites=region("container_inside", 0.1, 0.15, 0.085, 0.085, TOP + 0.04, 0.04), horizon=200, native={"success": "the dragged object is inside the base object (within its bounds)"}),
    tabletop("code-as-policies", "tabletop blocks and bowls", "Code as Policies' tabletop: coloured blocks and bowls, moved by generated code.", ["Put the red block in the red bowl."],
             on("red_block", "red_bowl_top"), "the language model programs, which are what the benchmark scores (RoboCodeGen), and the other tabletop instructions",
             arm="ur5e", suction=True, native_robot={"controller": "pick and place positions through a scripted primitive, Robotiq 2F-85", "ours": "joint position targets, 6-D, and a suction cup of ours in the gripper's place"},
             objects=[cube("red_block", -0.1, -0.1), cube("blue_block", -0.1, 0.1, rgba="0.2 0.2 0.8 1"),
                      obj("red_bowl", "cylinder", [0.06, 0.015], 0.1, -0.12, 0.2, "0.8 0.2 0.2 1", top="red_bowl_top"),
                      obj("blue_bowl", "cylinder", [0.06, 0.015], 0.1, 0.12, 0.2, "0.2 0.2 0.8 1", top="blue_bowl_top")], horizon=200,
             form="ours: the released notebooks hold no success check; the block on its bowl is ours", native={"success": "none in the released notebooks"}),
    tabletop("gensim", "stack-block-pyramid", "GenSim: a language model writes new tasks in the CLIPort form. This is stack-block-pyramid, a CLIPort task its library starts from, cut to two blocks.",
             ["Put the red block on the green block."], on("red_block", "green_block_top"), "the task generation, which is the benchmark, the full six-block pyramid and the 100 generated tasks",
             arm="ur5e", suction=True, native_robot=SUCTION, objects=[cube("red_block", -0.05, -0.1), cube("green_block", 0.05, 0.1, 0.025, "0.2 0.7 0.2 1", top="green_block_top")], horizon=200,
             native={"success": "each block's pose matches its target pose in the pyramid (ravens task goals)"}),
    tabletop("ogbench-manip", "cube-single-v0", "OGBench cube-single: move the cube to a goal position, goal-conditioned.", ["Move the cube to the goal."],
             {"held": {"steps": 10, "of": near("body:cube", "site:goal", 0.04)}}, "the goal given as an observation, the double, triple and quadruple cube tasks, scene and puzzle, and the offline datasets",
             arm="ur5e", native_robot={"controller": "end-effector position delta, yaw delta and gripper, 5-D (UR5e with Robotiq 2F-85)", "ours": "joint position targets, 6-D; no gripper"},
             objects=[cube("cube", 0.0, -0.1)], sites=goal("goal", 0.0, 0.1, TOP + 0.02), goal_sites=["goal"],
             variables=[{"target": "site:goal/pos", "uniform": {"lo": [-0.15, -0.2, TOP + 0.02], "hi": [0.15, 0.2, TOP + 0.02]}}], horizon=200, reject=[near("body:cube", "site:goal", 0.12)],
             native={"success": "the cube is within 0.04 m of its goal position", "stricter": "ours, because some starts were solved before the first action: the goal starts at least 0.12 m away and the cube must stay for 10 control steps"}),
    tabletop("language-table", "block2block", "Language-Table block2block: push one block next to another with a cylinder on an xArm 6.", ["Push the red moon to the blue cube."],
             near("body:red_moon", "body:blue_cube", 0.05, xy=True), "the 2-D end-effector delta action, the block shapes (boxes here), the other task families and the 600k-trajectory dataset",
             arm="xarm6", native_robot={"controller": "2-D end-effector position delta at 10 Hz", "ours": "joint position targets, 6-D"},
             objects=[cube("red_moon", -0.05, -0.12), cube("blue_cube", 0.08, 0.12, rgba="0.2 0.2 0.8 1")], horizon=200,
             native={"success": "the two blocks are within a distance threshold", "threshold": "unverified: 0.05 m is ours"}),
    tabletop("surrol", "NeedleReach-v0", "SurRoL NeedleReach: move the PSM's tip to a point above the needle. The original runs in PyBullet at a 5x scene scale.",
             ["Reach the needle with the instrument tip."], near("site:psm_tool_tip", "site:goal", 0.02), "the scene scale, the other tasks (GauzeRetrieve, NeedlePick, PegTransfer, the ECM tasks) and the haptic interface",
             arm="psm", psm_licence=PSM_SURROL, psm_at=("0 0.05 1.9", PSM_SURROL, "0 1 0 0"), native_robot={"controller": "tip position delta and jaw, 5-D", "ours": "joint position targets, 8-D"},
             objects=[obj("needle", "box", [0.02, 0.003, 0.003], 0.0, 0.05, 0.005, "0.7 0.7 0.7 1")], sites=goal("goal", 0.0, 0.05, TOP + 0.05), goal_sites=["goal"],
             variables=[{"target": "site:goal/pos", "uniform": {"lo": [-0.05, 0.0, TOP + 0.03], "hi": [0.05, 0.1, TOP + 0.08]}}], horizon=50,
             reward=[closer("site:psm_tool_tip", "site:goal", 0.5)], form="ours: a bounded distance term stands for the original's sparse -1 or 0",
             native={"reward": "0 within the threshold of the goal, else -1", "threshold": "unverified: 0.02 m is ours"}),
    tabletop("orbit-surgical", "Isaac-Reach-PSM-v0", "ORBIT-Surgical reach: bring the PSM's tip to a commanded pose.", ["Move the instrument tip to the target."],
             near("site:psm_tool_tip", "site:target", 0.01), "the orientation part of the command, the dual-arm, needle and suture tasks, and the STAR arm",
             arm="psm", psm_licence="unstated (ORBIT-Surgical's dVRK USD)", native_robot={"controller": "joint position targets", "ours": "joint position targets, 8-D"},
             sites=goal("target", 0.0, 0.0, TOP + 0.3), goal_sites=["target"],
             variables=[{"target": "site:target/pos", "uniform": {"lo": [-0.1, -0.1, TOP + 0.2], "hi": [0.1, 0.1, TOP + 0.4]}}], horizon=100,
             reward=[closer("site:psm_tool_tip", "site:target", 0.5)], form="ours: one bounded distance term stands for the original's position, orientation and action-rate terms",
             native={"reward": "end-effector position and orientation tracking with action penalties (Isaac Lab reach)", "note": "unverified: the registered id"}),
    tabletop("surgical-robotics-challenge", "needle grasp and approach", "AccelNet Surgical Robotics Challenge: bring the needle to the entry point of the phantom. The original runs in AMBF with a thread.",
             ["Move the needle to the entry point."], near("body:needle", "site:entry_1", 0.01), "the thread, the suturing throws, the needle pose estimation task and the stereo endoscope",
             arm="psm", psm_licence="unstated (the challenge's AMBF description files)", native_robot={"controller": "PSM joint or Cartesian commands over ROS", "ours": "joint position targets, 8-D"},
             fixtures=[("block", ("phantom", 0.08, 0.0, 0.06, 0.08, 0.01, TOP, "0.9 0.6 0.6 1", '<site name="entry_1" pos="0 -0.02 0.02" size="0.004"/><site name="exit_1" pos="0 0.02 0.02" size="0.004"/>'))],
             objects=[obj("needle", "box", [0.015, 0.002, 0.002], -0.03, 0.0, 0.003, "0.7 0.7 0.7 1")], horizon=400,
             native={"success": "task 2: the needle is driven from the entry to the exit point within position and angle thresholds", "threshold": "unverified: 0.01 m is ours"},
             not_in=[CAMERAS, {"atom": "the needle passes from entry_1 to exit_1"}]),
    # -- a mocap-welded hand
    {"slug": "gymnasium-robotics-fetch-hand", "family": "mocap_hand", "native_id": "FetchPickAndPlace-v4",
     "scene_note": "Gymnasium-Robotics FetchPickAndPlace: move the block to a goal that may be in the air. The original welds the Fetch's gripper to a mocap body the same way.",
     "instructions": ["Pick up the block and move it to the goal."], "objects": [cube("object0", 1.3, 0.75, 0.025, mass=2.0)], "sites": goal("goal", 1.3, 0.85, 0.6),
     "variables": [{"target": "body:object0/pos.xy", "uniform": {"lo": [1.15, 0.6], "hi": [1.45, 0.9]}},
                   {"target": "site:goal/pos", "uniform": {"lo": [1.15, 0.6, 0.42], "hi": [1.45, 0.9, 0.87]}}],
     "robot_name": "Fetch (gripper only)", "robot_note": "the 4-D action (dx, dy, dz, fingers) is the original's; the action scale 0.05 is the original's, the table height and the clip box are unverified",
     "native_robot": {"model": "gymnasium_robotics/envs/assets/fetch (MIT)", "controller": "mocap weld on robot0:mocap, position delta scaled by 0.05"},
     "success": near("body:object0", "site:goal", 0.05), "metric": "success_rate", "horizon": 50, "form": None,
     "leaves": "the arm's own joints (the mocap gripper is what the task controls), FetchReach, Push and Slide (the same scene with another goal rule) and the Shadow Hand tasks",
     "native": {"success": "the object is within distance_threshold 0.05 m of the goal", "reward": "sparse: -1 until success; dense variant: minus the distance"}, "not_in": [CAMERAS]},
    # -- planar bodies
    {"slug": "pusht", "family": "planar", "native_id": "gym_pusht/PushT-v0",
     "scene_note": "Push-T: a round pusher moves a T block onto its goal pose. The original is pymunk in a 512-pixel square; here one pixel is one millimetre and MuJoCo holds the plane.",
     "instructions": ["Push the T-shaped block onto the goal."], "robot_name": "a round pusher (the scene carries it)",
     "robot_note": "the action is the pusher's target position, as in the original; the gain is ours", "native_robot": {"action": "target x, y in pixels, 0 to 512", "ours": "target x, y in metres about the centre"},
     "bodies": [{"name": "pusher", "x": 0.0, "y": -0.15, "z": 0.02, "damping": 5, "drive": "position", "kp": 200, "lo": -0.25, "hi": 0.25,
                 "geoms": '<geom type="cylinder" size="0.015 0.02" mass="0.2" rgba="0.1 0.3 0.9 1"/>'},
                {"name": "tee", "x": 0.0, "y": 0.05, "z": 0.02, "damping": 3, "yaw": True, "yaw_damping": 0.02,
                 "geoms": '<geom type="box" pos="0 0.03 0" size="0.06 0.015 0.02" mass="0.3" rgba="0.5 0.5 0.5 1"/><geom type="box" pos="0 -0.03 0" size="0.015 0.045 0.02" mass="0.2" rgba="0.5 0.5 0.5 1"/>'}],
     "sites": '    <site name="goal" pos="0 0 0.001" size="0.02" rgba="0 1 0 0.3"/>\n', "keys": [{"name": "tee_yaw", "read": "joint:tee_yaw/qpos", "dim": 1}],
     "variables": [{"target": "joint:pusher_x/qpos", "uniform": {"lo": [-0.2], "hi": [0.2]}}, {"target": "joint:tee_x/qpos", "uniform": {"lo": [-0.15], "hi": [0.15]}},
                   {"target": "joint:tee_y/qpos", "uniform": {"lo": [-0.1], "hi": [0.15]}}, {"target": "joint:tee_yaw/qpos", "uniform": {"lo": [-3.14], "hi": [3.14]}}],
     "success": {"and": [near("body:tee", "site:goal", 0.02, xy=True), {"atom": "joint", "joint": "tee_yaw", "lo": 0.7, "hi": 0.87}]},
     "reward": [closer("body:tee", "site:goal", 0.3, xy=True)], "metric": "success_rate", "horizon": 300,
     "form": "ours: the block's centre within 0.02 m of the goal and its yaw within 0.085 rad of 45 degrees stands for the original's 95% area coverage",
     "leaves": "the coverage measure itself, the pixel observation and the keypoint variant",
     "native": {"success": "the block covers at least 95% of the goal area", "reward": "coverage / 0.95, clipped to 0 to 1"}, "not_in": [{"key": {"name": "pixels", "read": "96 x 96 RGB"}}]},
    {"slug": "vmas", "family": "planar", "native_id": "navigation", "hz": (500, 10),
     "scene_note": "VMAS navigation: each agent reaches its own goal. The original is a vectorised 2-D simulator in PyTorch; here two agents are discs on slides.",
     "instructions": ["Each agent moves to its own goal."], "robot_name": "two holonomic disc agents (the scene carries them)",
     "robot_note": "the action is a 2-D force for each agent, as in the original's default dynamics; mass 1 kg and the force scale are ours",
     "native_robot": {"action": "2-D force a agent, one policy call for all agents and all vectorised worlds", "ours": "one 4-D action for both agents, one world"},
     "bodies": [{"name": f"agent_{i}", "x": x, "y": -0.6, "z": 0.05, "damping": 0.25, "drive": "force", "gear": 1,
                 "geoms": f'<geom type="cylinder" size="0.1 0.05" mass="1" rgba="{c} 1"/>'} for i, (x, c) in enumerate(((-0.5, "0.2 0.4 0.9"), (0.5, "0.9 0.4 0.2")))],
     "sites": '    <site name="goal_0" pos="0.5 0.6 0.01" size="0.05" rgba="0.2 0.4 0.9 0.5"/>\n    <site name="goal_1" pos="-0.5 0.6 0.01" size="0.05" rgba="0.9 0.4 0.2 0.5"/>\n',
     "keys": [{"name": "goal_0", "read": "site:goal_0/pos.xy", "dim": 2}, {"name": "goal_1", "read": "site:goal_1/pos.xy", "dim": 2},
              {"name": "lidar_0", "lidar": {"from": "body:agent_0", "to": ["body:agent_1"], "bins": 12, "max": 0.35}, "dim": 12}],
     "variables": [{"target": f"joint:agent_{i}_{a}/qpos", "uniform": {"lo": [-0.3], "hi": [0.3]}} for i in range(2) for a in "xy"] +
                  [{"target": f"site:goal_{i}/pos.xy", "uniform": {"lo": [-1.0, 0.3], "hi": [1.0, 1.0]}} for i in range(2)],
     "success": {"and": [near("body:agent_0", "site:goal_0", 0.1, xy=True), near("body:agent_1", "site:goal_1", 0.1, xy=True)]},
     "reward": [closer("body:agent_0", "site:goal_0", 2.0, xy=True), closer("body:agent_1", "site:goal_1", 2.0, xy=True)],
     "cost": [{"atom": "distance_xy", "a": "body:agent_0", "b": "body:agent_1", "tolerance": {"lo": 0.21, "hi": None, "margin": 0.1}}],
     "metric": "mean_return", "horizon": 100, "form": "ours: bounded distances to the goals stand for the original's change in distance; the collision penalty is the cost",
     "leaves": "the vectorised batch, the other scenarios, and a lidar of 12 rays that sees every agent",
     "native": {"reward": "each agent's decrease in distance to its goal, a shared final reward, and -1 a collision", "licence_note": "the original is GPL-3.0: nothing of it is copied here"}, "not_in": []},
    {"slug": "arena-rosnav", "family": "planar", "native_id": "BARN Challenge, one world", "hz": (500, 10), "camera_z": 12,
     "scene_note": "BARN Challenge: drive a Clearpath Jackal 10 m through a cluttered field without touching anything. One hand-placed field of cylinders stands in for the 300 generated worlds.",
     "instructions": ["Drive to the goal without colliding."], "robot_name": "Clearpath Jackal, as a planar disc (the scene carries it)",
     "robot_note": "ours: a disc driven by forces in x, y and yaw stands for the Jackal's differential drive; no wheel is modelled",
     "native_robot": {"model": "Clearpath Jackal with a 2-D lidar of 720 beams", "action": "linear and angular velocity (cmd_vel)", "ours": "forces in x, y and yaw"},
     "bodies": [{"name": "jackal", "x": 0.0, "y": 0.0, "z": 0.1, "damping": 8, "yaw": True, "yaw_damping": 1, "drive": "force", "gear": 20,
                 "geoms": '<geom type="cylinder" size="0.25 0.1" mass="17" rgba="0.9 0.7 0.1 1"/>'}],
     "sites": '    <site name="goal" pos="0 10 0.01" size="0.3" rgba="0 1 0 0.3"/>\n',
     "static": "".join(f'    <body name="obstacle_{i}" pos="{x} {y} 0.5"><geom type="cylinder" size="0.075 0.5" rgba="0.6 0.2 0.2 1"/></body>\n'
                       for i, (x, y) in enumerate(((-0.8, 2.5), (0.6, 3.2), (-0.2, 4.4), (1.2, 5.0), (-1.3, 5.6), (0.3, 6.3), (-0.7, 7.2), (0.9, 7.6)))),
     "object_rows": [{"name": f"obstacle_{i}", "body": f"obstacle_{i}", "category": "obstacle", "role": "fixture", "made_by": "carried", "licence": "ours"} for i in range(8)],
     "keys": [{"name": "yaw", "read": "joint:jackal_yaw/qpos", "dim": 1}, {"name": "goal", "read": "site:goal/pos.xy", "dim": 2},
              {"name": "scan", "lidar": {"from": "body:jackal", "to": [f"body:obstacle_{i}" for i in range(8)], "bins": 36, "max": 5.0}, "dim": 36}],
     "variables": [{"target": "joint:jackal_x/qpos", "uniform": {"lo": [-0.5], "hi": [0.5]}}],
     "success": near("body:jackal", "site:goal", 1.0, xy=True), "reward": [closer("body:jackal", "site:goal", 10.0, xy=True)],
     "cost": [{"atom": "distance_xy", "a": "body:jackal", "b": f"body:obstacle_{i}", "tolerance": {"lo": 0.33, "hi": None, "margin": 0.1}} for i in range(8)],
     "metric": "success_rate", "horizon": 500,
     "form": "ours: reaching within 1 m of the goal is the success; a bounded distance is the reward and nearness to an obstacle the cost. The challenge's score also weighs the traversal time",
     "leaves": "the 300 cellular-automaton worlds, the time-weighted score, the 720-beam scan (36 bins here) and the Arena-Rosnav planners and dynamic obstacles",
     "native": {"score": "1 for a collision-free run, scaled by the optimal time over the clipped actual time", "goal": "10 m ahead of the start"}, "not_in": []},
    # -- quadrotors
    flight("safe-control-gym", "quadrotor stabilization (3-D)", "safe-control-gym quadrotor: stabilise a Crazyflie at a goal position inside state constraints. The original is PyBullet with a CasADi model.",
           "Fly to the goal position and hold it inside the allowed region.", CF2X, (1000, 50), [0, 0, 1.0], [0, 0, 1.5],
           [{"target": "body:drone/pos", "uniform": {"lo": [-0.5, -0.5, 0.8], "hi": [0.5, 0.5, 1.2]}}],
           "ours: a bounded distance stands for the original's quadratic state and input cost; the height band is the constraint",
           "the symbolic CasADi model, the disturbances and parameter randomisation, trajectory tracking, the cartpole and the 2-D quadrotor",
           {"controller": "rotor thrusts, normalised", "ours": "rotor thrusts in newtons"},
           {"cost": [{"atom": "height", "a": "body:drone", "tolerance": {"lo": 0.5, "hi": 2.0, "margin": 0.25}}],
            "native": {"reward": "minus the quadratic cost on state error and input (rew_state_weight, rew_act_weight)", "constraints": "bounds on state and input; a violation is counted, and may end the episode",
                       "rates": "unverified: 1000 Hz simulation and 50 Hz control"}}),
    flight("aerial-gym", "position_setpoint_task", "Aerial Gym position setpoint: fly a quadrotor to a commanded position. The original runs thousands of copies in Isaac Gym.",
           "Fly to the target position.", GENERIC_QUAD, (250, 50), [0, 0, 1.0], [1.0, 0, 1.5],
           [{"target": "site:target/pos", "uniform": {"lo": [-2.0, -2.0, 0.5], "hi": [2.0, 2.0, 2.5]}}],
           "ours: a bounded distance stands for the original's position, attitude and rate terms",
           "the parallel batch, the obstacle and navigation tasks with depth cameras, and the other airframes and controllers",
           {"controller": "one of several levels: attitude and thrust, velocity, position, or rotor forces", "ours": "rotor thrusts in newtons"},
           {"native": {"reward": "exponential terms on position error, attitude and angular rate; a crash ends the episode"}}),
    flight("flightmare", "QuadrotorEnv-v1", "Flightmare's quadrotor environment: fly to and hold a goal state. Unity renders the original; its dynamics are its own.",
           "Fly to the goal state and hold it.", dict(GENERIC_QUAD, mass=0.73, note="ours: mass 0.73 kg and arm 0.17 m follow Flightmare's default quadrotor (unverified); the inertia is round numbers"),
           (250, 50), [0, 0, 1.0], [0, 0, 5.0], [{"target": "body:drone/pos", "uniform": {"lo": [-1.0, -1.0, 0.5], "hi": [1.0, 1.0, 1.5]}}],
           "ours: a bounded distance to the goal stands for the original's quadratic state and action cost",
           "the Unity rendering and its cameras, the DodgeDrone obstacle course, and the 100-environment vectorised wrapper",
           {"controller": "collective thrust and body rates, or rotor thrusts", "ours": "rotor thrusts in newtons"},
           {"reward": [closer("body:drone", "site:target", 5.0)], "native": {"reward": "minus weighted squared errors of position, orientation, velocities and action", "goal": "hover at 5 m (unverified)"}}),
    # -- legged
    {"slug": "dreureka", "family": "legged", "native_id": "forward locomotion (Go1)",
     "scene_note": "DrEureka forward locomotion: a Unitree Go1 runs forward; a language model writes the reward and the domain randomisation.",
     "instructions": ["Run forward as fast as possible without falling."], "native_robot": {"controller": "joint position targets through a PD loop at 50 Hz", "model": "Unitree Go1"},
     "reward": [{"atom": "velocity", "a": "body:trunk", "axis": "x", "tolerance": {"lo": 2.0, "hi": None, "margin": 2.0}, "weight": 1.0}] + WALK, "terminate": FALLEN,
     "metric": "mean_return", "horizon": 1000, "form": "ours: forward speed, saturating at 2 m/s, with upright, spin and effort terms; the original's reward is whatever the language model wrote",
     "leaves": "the generated reward and domain randomisation, which are the benchmark, the globe-walking task and the real-robot test",
     "native": {"fitness": "forward distance in the real-world test; in simulation the forward velocity (unverified)"}, "not_in": []},
    {"slug": "eurekaverse", "family": "legged", "native_id": "parkour course, one generated terrain",
     "scene_note": "Eurekaverse: a language model writes terrain courses for quadruped parkour. Three steps of ours stand in for one generated course.",
     "instructions": ["Cross the course."], "native_robot": {"controller": "joint position targets through a PD loop at 50 Hz", "model": "Unitree Go1"},
     "static": "".join(f'    <body name="step_{i}" pos="{2.0 + 1.2 * i} 0 {0.05 * (i + 1):.2f}"><geom type="box" size="0.6 1.5 {0.05 * (i + 1):.2f}" rgba="0.5 0.5 0.55 1"/></body>\n' for i in range(3)) +
               '    <site name="course_end" pos="6.0 0 0.3" size="0.2" rgba="0 1 0 0.3"/>\n',
     "object_rows": [{"name": f"step_{i}", "body": f"step_{i}", "category": "step", "role": "fixture", "made_by": "carried", "licence": "ours"} for i in range(3)],
     "success": near("body:trunk", "site:course_end", 0.5, xy=True),
     "reward": [closer("body:trunk", "site:course_end", 6.0, xy=True)] + WALK, "terminate": FALLEN, "metric": "success_rate", "horizon": 1000,
     "form": "ours: progress to the end of the course with upright, spin and effort terms", "leaves": "the generated courses and their curriculum, which are the benchmark, the depth camera and the goal waypoints",
     "native": {"metric": "the number of goals reached along each course"}, "not_in": [{"key": {"name": "depth", "read": "forward depth camera"}}]},
    # -- a mobile base in rooms (the Stretch stand-in the habitat example holds)
    nav("habitat-objectnav", "ObjectNav (HM3D)", "Habitat ObjectNav: find an object of the named category in an unseen home and stop near it.", "Find a chair.", "body:chair", 1.0,
        "ours: within 1 m of the object in the plane stands for stopping within 0.1 m of one of its viewpoints",
        "the HM3D scans, the stop action, the discrete move and turn actions and the egocentric camera", [{"atom": "the agent called stop"}],
        {"native": {"success": "the agent calls stop within 0.1 m of a viewpoint of the goal category (unverified)", "metric": "success, SPL and soft SPL", "max_steps": 500}}),
    nav("hm3d-ovon", "open-vocabulary ObjectNav", "HM3D-OVON: ObjectNav where the goal is a free-form category, some never seen in training.", "Find the tv stand.", "body:tv_stand", 1.0,
        "ours: within 1 m of the object in the plane stands for stopping near one of its viewpoints",
        "the open vocabulary of 379 categories and its seen, synonym and unseen splits, the HM3D scans and the stop action", [{"atom": "the agent called stop"}],
        {"native": {"success": "the agent calls stop within the success distance of a viewpoint of the goal", "metric": "success and SPL"}}),
    nav("goat-bench", "one episode, its first goal", "GOAT-Bench: reach a sequence of goals given as a category, a description or an image. The form holds one goal: the first.", "Find the bed.", "body:bed", 1.5,
        "ours: the first goal of the sequence only, within 1.5 m in the plane (the bed is 1 m across)",
        "the later goals of the episode, the language and image goal kinds, the memory across goals and the HM3D scans",
        [{"atom": "the agent called stop"}, {"subtask": "a goal given as a description: the chair next to the table"}, {"subtask": "a goal given as an image"}],
        {"native": {"success": "each subtask: stop within 1 m of the goal instance (unverified)", "metric": "success and SPL a subtask"}}),
    nav("vln-ce", "R2R-CE, one episode", "VLN-CE: follow a written route in a continuous scan. The instruction and the room are ours, in the benchmark's form.",
        "Walk past the table, turn left at the chair and stop next to the bed.", "site:goal", 3.0, None,
        "the Matterport3D scans, the R2R and RxR instructions, the discrete actions (forward 0.25 m, turn 15 degrees, stop) and the path-fidelity metrics",
        [{"atom": "the agent called stop"}],
        {"sites": '    <site name="goal" pos="1.6 1.4 0.01" size="0.1" rgba="0 1 0 0.3"/>\n', "keys": [{"name": "goal", "read": "site:goal/pos.xy", "dim": 2, "privileged": True}],
         "native": {"success": "the agent stops within 3 m of the goal", "metric": "success, SPL, nDTW, oracle success"}}),
    nav("homerobot-ovmm", "OVMM, one episode", "HomeRobot OVMM: move an object from where it starts onto the goal receptacle. The Stretch is the benchmark's own robot.",
        "Move the cup from the table to the tv stand.", "body:tv_stand", 1.0, None,
        "the HSSD homes, the open vocabulary of objects, the four-stage partial score and the real-world protocol", [],
        {"objects": [obj("cup", "cylinder", [0.035, 0.05], 0.5, -2.4, 0.2, "0.8 0.2 0.2 1", z=0.795)],
         "furniture": [("sofa", -2.6, 1.5, 0.45, 0.9, 0.22, ""), ("table", 0.5, -2.4, 0.5, 0.4, 0.37, ""), ("bed", 2.6, 2.4, 1.0, 0.8, 0.25, ""), ("chair", 2.2, -1.0, 0.25, 0.25, 0.23, ""),
                       ("tv_stand", -0.5, 3.4, 0.6, 0.2, 0.3, '<site name="tv_stand_top" type="box" pos="0 0 0.36" size="0.6 0.2 0.06" rgba="0 0 1 0.05"/>')],
         "success": on("cup", "tv_stand_top"), "metric": "success_rate", "horizon": 1250,
         "keys": [{"name": "cup_pos", "read": "body:cup/pos", "dim": 3, "privileged": True}],
         "native": {"success": "the object rests on the goal receptacle", "partial": "find the object, pick it, find the receptacle, place it: one quarter each"}}),
    nav("spoc-chores", "Fetch (CHORES)", "SPOC / CHORES Fetch: find the named object and pick it up. The original is a Stretch RE-1 in ProcTHOR-Objaverse houses.",
        "Fetch the mug.", "body:table", 1.0, None, "the generated houses, the other task types (ObjectNav, PickUp, RoomVisit), the 20 discrete actions and the two cameras", [],
        {"objects": [obj("mug", "cylinder", [0.04, 0.05], 0.5, -2.4, 0.25, "0.2 0.5 0.8 1", z=0.795)], "success": {"atom": "height", "a": "body:mug", "gt": 0.95},
         "metric": "success_rate", "horizon": 600, "form": "ours: the mug 0.15 m above where it rests stands for the mug held by the gripper",
         "keys": [{"name": "mug_pos", "read": "body:mug/pos", "dim": 3, "privileged": True}],
         "native_robot": {"note": "the original is a Stretch RE-1 with 20 discrete actions; the stand-in carries Stretch 3's joint names"},
         "native": {"success": "an object of the named type is held by the gripper"}}),
]


# ---- writing -----------------------------------------------------------------------------------------------------

def dump(doc) -> str:
    return json.dumps(doc, indent=1) + "\n"


def readme(spec: dict, built: dict, row: dict) -> str:
    stand = built["robot"].get("stand_in")
    robot = (f"`env/{stand['file']}` is a marked stand-in for the {stand['real_model']} ({stand['licence']}): primitive shapes with the real joint and "
             "actuator names. It proves the package's data, not the robot's dynamics.") if stand else f"The scene carries its robot: {built['robot']['robot']}."
    return (f"# Example: {row['name']} `{spec['native_id']}` as a Render Box environment package\n\n"
            f"Source: {row['code']} (code: {row['licence_code']}; assets: {row['licence_assets']}). The benchmark runs on {row['engine']}.\n"
            f"Generated by `ci/benchmark_packages_make.py` from its `{spec['family']}` template, loaded by the loader and stepped. No policy was trained,\n"
            "and nothing of the benchmark's own code or assets is copied: lines marked `unverified` or `ours` in the files were not confirmed against its source.\n\n"
            f"## What it holds\n\n{spec['scene_note']}\n\n{robot}\n\n"
            "## Calls, in order\n\n1. `world_create` with the files of `env/` and `hidden/`.\n2. `render env lint <folder>`, then `render env seal <folder>` after any edit.\n"
            "3. `physics.run {model: env/scene.xml}`: the model loads and stays finite under zero control.\n"
            "4. `render env export <folder> --to gymnasium` (or another form the package's reads allow), then train in `sandbox.run`.\n\n"
            f"## Leaves out\n\n{spec['leaves'][0].upper() + spec['leaves'][1:]}. No `hidden/verify.py`: the loader scores `hidden/success.json` on the frozen episodes.\n")


def build(spec: dict) -> Path:
    import numpy as np  # noqa: PLC0415 - only the writer needs them
    import rbenv  # noqa: PLC0415
    robot_env = engine("robot_env")
    robot_env = _robot_env()

    row, built = CAT[spec["slug"]], FAMILIES[spec["family"]](spec)
    root = EX / spec["slug"]
    run = (root / "run.json").read_bytes() if (root / "run.json").is_file() else None  # how the suite is run: not this script's to write
    if root.exists():
        shutil.rmtree(root)
    sim, control = built["hz"]
    count = 20
    success = {"kind": "render.predicate.v1"}
    for key in ("form", "success", "reward", "cost", "terminate"):
        if spec.get(key):
            success[key] = spec[key]
    success["native"] = spec["native"]
    if spec["not_in"]:
        success["not_in_the_form"] = [item for item in spec["not_in"] if "cameras" not in item]
    observe = {"keys": built["keys"]}
    cameras = [item for item in spec["not_in"] if "cameras" in item or "key" in item]
    if cameras:
        observe["not_in_the_form"] = cameras
        success["not_in_the_form"] = [item for item in success.get("not_in_the_form", []) if "key" not in item]
    if not success.get("not_in_the_form"):
        success.pop("not_in_the_form", None)
    docs = {"env/robot.json": built["robot"], "env/objects.json": {"objects": built["objects"]}, "env/observe.json": observe,
            "env/task.json": {"instructions": spec["instructions"]},
            "env/reset.json": {"kind": "render.reset.v1", "fixed": built.get("fixed", {}), "variables": built["variables"], "reject": spec.get("reject", []), "settle_steps": built["settle"],
                               "frozen": {"count": count, "seed": 0}},
            "hidden/success.json": success, "hidden/eval.json": {"episodes": count, "seeds": [0], "metric": spec["metric"]}}
    for path, text in built["files"].items():
        (root / "env" / path).parent.mkdir(parents=True, exist_ok=True)
        (root / "env" / path).write_text(text)
    (root / "hidden").mkdir()
    for path, doc in docs.items():
        (root / path).write_text(dump(doc))
    env = {"kind": "render.robot_env.v1", "id": spec["slug"] + "-example", "units": {"length": "m", "mass": "kg", "time": "s"},
           "engine": {"name": "mujoco", "version": "4.1.0"}, "sim_hz": sim, "control_hz": control, "horizon": spec["horizon"],
           "notes": "rates and horizon are ours unless the predicate's native block says otherwise (unverified)", "native_id": spec["native_id"], "files": {}}
    (root / "env/env.json").write_text(dump(env))
    env["files"] = robot_env.seal(robot_env.read_dir(root))
    (root / "env/env.json").write_text(dump(env))
    frozen = rbenv.episodes(root, count, 0)
    (root / "hidden/episodes.json").write_text(json.dumps({name: np.asarray(rows).round(6).tolist() for name, rows in frozen.items()}) + "\n")
    (root / "README.md").write_text(readme(spec, built, row))
    if run is not None:
        (root / "run.json").write_bytes(run)
    return root


def check(root: Path) -> str:
    import numpy as np  # noqa: PLC0415
    import rbenv  # noqa: PLC0415
    robot_env = engine("robot_env")
    robot_env = _robot_env()

    faults = robot_env.lint(robot_env.read_dir(root))
    if faults:
        return "LINT " + "; ".join(f"{fault['code']}: {fault['message'][:110]}" for fault in faults[:4])
    core = rbenv.Core(root)
    core.reset(seed=0)
    rng, rewards, wins = np.random.default_rng(0), [], 0
    for _ in range(60):
        _, reward, ended, cut, info = core.step(rng.uniform(core.low, core.high))
        rewards.append(float(reward))
        wins += bool(info.get("success"))
        if info.get("diverged"):
            return "DIVERGED"
        if ended or cut:
            core.reset(seed=1)
    return f"ok nonzero {sum(r != 0 for r in rewards)}/60 best {max(rewards):.3f} success_steps {wins}"


def main(argv: list[str]) -> int:
    bad = 0
    for spec in SPECS:
        if argv and spec["slug"] not in argv:
            continue
        try:
            line = check(build(spec))
        except Exception as error:  # noqa: BLE001 - one package's fault must not hide the others'
            line = f"FAULT {type(error).__name__}: {str(error)[:260]}"
        bad += not line.startswith("ok")
        print(f"{spec['slug']}: {line}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
