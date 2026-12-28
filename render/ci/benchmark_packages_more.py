"""Second round of example packages for benchmark pages that had none: the rows here reuse the templates of
``benchmark_packages_make.py`` and add four (two arms at one table, a humanoid on a plane, a wheeled car, a Fetch arm).
Usage: python ci/benchmark_packages_more.py [slug ...]. It writes, seals, lints, loads and steps each package.

Facts marked ``read`` were read in the benchmark's own source on 13 Dec 2026 (file and line beside them); every other
fact comes from the catalogue row or from memory and is marked unverified or ours in the package."""
from __future__ import annotations

import json
import sys

import benchmark_packages_make as m

TOP = m.TOP


def fetch(pos):
    rows = [("shoulder_pan_joint", "shoulder_pan", "hinge", "0 0 1", -1.6056, 1.6056), ("shoulder_lift_joint", "shoulder_lift", "hinge", "0 1 0", -1.221, 1.518),
            ("upperarm_roll_joint", "upperarm_roll", "hinge", "0 0 1", -3.14, 3.14), ("elbow_flex_joint", "elbow_flex", "hinge", "0 1 0", -2.251, 2.251),
            ("forearm_roll_joint", "forearm_roll", "hinge", "0 0 1", -3.14, 3.14), ("wrist_flex_joint", "wrist_flex", "hinge", "0 1 0", -2.16, 2.16),
            ("wrist_roll_joint", "wrist_roll", "hinge", "0 0 1", -3.14, 3.14)]
    jaws = [("l_gripper_finger_joint", "l_gripper_finger", "slide", "0 1 0", 0.0, 0.05), ("r_gripper_finger_joint", "r_gripper_finger", "slide", "0 -1 0", 0.0, 0.05)]
    return m.arm("Fetch Robotics Fetch (arm and gripper; the base and the torso lift are not built)", "Apache-2.0 (ManiSkill's fetch.urdf; the fetch_ros description is CC BY-NC-SA 4.0 and is not used)",
                 "unverified: joint names and limits are from memory of the Fetch URDF; the three continuous rolls are given -3.14 to 3.14",
                 "torso_lift_link", pos, rows, "gripper_link", jaws, real_key="fetch", repository="haosulab/ManiSkill")


m.ARMS["fetch"] = fetch


def table2(spec: dict) -> dict:
    """The table family with a second arm across the table: the same Panda again, or a generated UR5e stand-in."""
    built = m.table(spec)
    robot, files = built["robot"], built["files"]
    if spec["second"] == "panda":
        mount = '    <body name="mount2" pos="0.56 0 0.8" quat="0 0 0 1"><attach model="robot2" body="link0" prefix="l_"/></body>\n'
        left = m.PANDA.replace("panda.xml", "panda_left.xml")  # the same text under a second path: the lint reads one attach a file
        files[left] = files[m.PANDA]
        scene = files["scene.xml"].replace("</asset>", f'<model name="robot2" file="{left}"/></asset>', 1)
        files["scene.xml"] = scene.replace('    <geom name="table"', mount + '    <geom name="table"', 1)
        built["fixed"].update({f"joint:{name.replace('r_', 'l_', 1)}/qpos": angle for name, angle in m.PANDA_HOME.items()})
        joints = [name.replace("r_", "l_", 1) for name in m.PANDA_JOINTS]
        for key in ("actuators", "joints"):
            if key in robot:
                robot[key] = robot[key] + [name.replace("r_", "l_", 1) for name in robot[key]]
        for key in ("home", "home_ctrl"):
            if key in robot:
                robot[key] = robot[key] * 2
        robot["action"] = {key: value * 2 if isinstance(value, list) else value for key, value in robot["action"].items()}
        robot["second"] = {"robot": "panda", "prefix": "l_", "mount": "mount2", "note": "the same carried model, attached a second time"}
    else:
        text, other, joints, home = m.ur5e()
        files["robot_ur5e.xml"] = text
        scene = files["scene.xml"].replace("</asset>", '<model name="robot2" file="robot_ur5e.xml"/></asset>', 1)
        mount = '    <body name="mount2" pos="0.5 0 0.8" quat="0 0 0 1"><attach model="robot2" body="base" prefix=""/></body>\n'
        files["scene.xml"] = scene.replace('    <geom name="table"', mount + '    <geom name="table"', 1)
        built["fixed"].update({f"joint:{joint}/qpos": angle for joint, angle in home.items()})
        robot["actuators"] = robot["actuators"] + other["actuators"]
        robot["action"] = {key: value + other["action"][key] if isinstance(value, list) else value for key, value in robot["action"].items()}
        if "joints" in robot:
            robot["joints"] = robot["joints"] + joints
        for key in ("home", "home_ctrl"):
            if key in robot:
                robot[key] = robot[key] + [0.0] * len(joints)
        robot["second"] = {"robot": other["robot"], "end_effector": other["end_effector"], "stand_in": dict(other["stand_in"], file="robot_ur5e.xml")}
    built["keys"].insert(1, {"name": "second_joint_pos", "read": "qpos", "joints": joints, "dim": len(joints)})
    return built


def humanoid(spec: dict) -> dict:
    """The Unitree H1 stand-in of the humanoidbench example (its file holds the floor), with sites and boxes of ours."""
    robot, held = m.carried("humanoidbench", ["assets/h1/h1_pos.xml"])
    robot["native"] = spec["native_robot"]
    source = json.loads((m.EX / "humanoidbench/env/env.json").read_text())
    parts, rows = spec.get("sites", ""), []
    for args in spec.get("blocks", []):
        xml, row = m.block(*args)
        parts, rows = parts + xml, rows + [row]
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_more.py: the humanoid is the H1 stand-in, the rest primitives of ours. -->\n'
             f'<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n  <include file="assets/h1/h1_pos.xml"/>\n  <worldbody>\n    <geom name="ground" type="plane" size="0 0 0.05" rgba="0.5 0.5 0.5 1"/>\n{parts}  </worldbody>\n</mujoco>\n')
    keys = [{"name": "qpos", "read": "qpos", "dim": 26}, {"name": "qvel", "read": "qvel", "dim": 25}] + spec.get("keys", [])
    return {"files": {**held, "scene.xml": scene}, "robot": robot, "objects": rows, "keys": keys, "variables": spec.get("variables", []), "settle": 0,
            "hz": (source["sim_hz"], source["control_hz"]), "cameras": []}


def car(spec: dict) -> dict:
    """One wheeled car on a plane: rear wheels driven through one tendon, front wheels steered together."""
    def wheel(name, x, y, steer):
        roll = (f'<joint name="{name}" type="hinge" axis="0 1 0" damping="2"/><geom name="{name}_g" type="cylinder" fromto="0 -0.1 0 0 0.1 0" size="0.3" '
                'mass="20" friction="1.2 0.005 0.0001"/>')
        if not steer:
            return f'<body name="{name}" pos="{x} {y} -0.1">{roll}</body>'
        return (f'<body name="steer_{name}" pos="{x} {y} -0.1"><joint name="steer_{name}" type="hinge" axis="0 0 1" limited="true" range="-0.7854 0.7854" '
                f'damping="200"/><geom type="sphere" size="0.05" mass="5" contype="0" conaffinity="0"/><body name="{name}">{roll}</body></body>')
    gx, gy = spec["goal"]
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_more.py: a rigid car with four wheels of ours (5 m by 2 m, about 900 kg). -->\n'
             f'<mujoco model="rb_{spec["slug"].replace("-", "_")}">\n  <compiler angle="radian"/>\n  <option timestep="0.005"/>\n  <worldbody>\n'
             '    <light pos="0 0 20" dir="0 0 -1"/>\n    <camera name="top" pos="0 0 45" zaxis="0 0 1"/>\n'
             '    <geom name="floor" type="plane" size="60 60 0.1" friction="1 0.005 0.0001"/>\n'
             f'    <site name="goal" type="box" pos="{gx} {gy} 0.01" size="1.0 2.5 0.01" rgba="0 1 0 0.3"/>\n{spec.get("static", "")}'
             '    <body name="car" pos="0 0 0.4"><freejoint name="car_free"/><geom name="chassis" type="box" size="2.5 0.7 0.2" mass="800" rgba="0.8 0.7 0.1 1"/>'
             f'{wheel("wheel_rl", -1.5, 0.9, False)}{wheel("wheel_rr", -1.5, -0.9, False)}{wheel("wheel_fl", 1.5, 0.9, True)}{wheel("wheel_fr", 1.5, -0.9, True)}'
             '</body>\n  </worldbody>\n'
             '  <tendon><fixed name="drive"><joint joint="wheel_rl" coef="1"/><joint joint="wheel_rr" coef="1"/></fixed></tendon>\n'
             '  <equality><joint joint1="steer_wheel_fr" joint2="steer_wheel_fl"/></equality>\n'
             '  <actuator><motor name="throttle" tendon="drive" gear="600" ctrllimited="true" ctrlrange="-1 1"/>'
             '<position name="steering" joint="steer_wheel_fl" kp="20000" ctrllimited="true" ctrlrange="-0.7854 0.7854"/></actuator>\n</mujoco>\n')
    robot = {"robot": "a passenger car, four wheels (ours)", "notes": spec["robot_note"], "actuators": ["throttle", "steering"], "controller": {"type": "torque"},
             "action": {"low": [-1.0, -0.7854], "high": [1.0, 0.7854]}, "base": "car", "native": spec["native_robot"]}
    keys = [{"name": "position", "read": "body:car/pos.xy", "dim": 2}, {"name": "velocity", "read": "body:car/linvel", "dim": 3},
            {"name": "orientation_quat", "read": "body:car/quat", "dim": 4}, {"name": "goal", "read": "site:goal/pos", "dim": 3}]
    return {"files": {"scene.xml": scene}, "robot": robot, "objects": [], "keys": keys, "variables": spec["variables"], "settle": 20, "hz": (200, 5),
            "cameras": ["top"]}


m.FAMILIES.update({"table2": table2, "humanoid": humanoid, "car": car})
H1 = {"controller": "joint position targets", "model": "Unitree H1"}
FELL = {"atom": "height", "a": "body:pelvis", "lt": 0.4}
PD_EE = {"controller": "pd_ee_delta_pose or pd_joint_delta_pos (ManiSkill control modes)", "ours": "joint position targets"}

m.SPECS[:] = [
    # -- one arm at a table
    m.tabletop("cap-x", "robosuite Lift, driven by the agent's code", "CaP-X: a coding agent writes the policy for a wrapped suite's task; this is robosuite's Lift, one of the wrapped tasks.",
               ["Lift the cube."], {"atom": "height", "a": "body:cube", "gt": TOP + 0.04},
               "the agent's code interface and perception API, which are the benchmark, and the other wrapped tasks (LIBERO-PRO, BEHAVIOR)",
               objects=[m.cube("cube", 0.0, 0.0)],
               native={"success": "cube_height > table_height + 0.04", "read": "robosuite/environments/manipulation/lift.py:444; control_freq 20 and horizon 1000 at :166",
                       "wrapper": "unverified: which robosuite tasks CaP-X wraps was taken from the catalogue row"}),
    m.tabletop("gensim2", "one generated articulated task (open a box lid)", "GenSim2: a language model writes articulated-object tasks and their solvers; one lid on a hinge stands for one generated task.",
               ["Open the box."], {"atom": "joint", "joint": "lid_hinge", "gt": 1.0}, "the task and solver generation, which are the benchmark, the 100 tasks and the PartNet-Mobility objects",
               native_robot=PD_EE, fixtures=[("door", ("lid", 0.15, 0.0, 0.0, 1.57))],
               native={"success": "each generated task carries its own success check on the joint state", "threshold": "unverified: 1.0 rad and the task name are ours"}),
    m.tabletop("molmospaces", "MS-Bench pick", "MolmoSpaces MS-Bench: pick, one of its eight atomic tasks, on a table of ours in place of a generated house.",
               ["Pick up the mug."], {"held": {"steps": 20, "of": {"atom": "height", "a": "body:mug", "lo": TOP + 0.15, "hi": TOP + 0.6}}}, "the houses and their objects, the other seven tasks, the other robots and the cameras",
               native_robot={"controller": "unverified", "ours": "joint position targets, 8-D"},
               objects=[m.obj("mug", "cylinder", [0.035, 0.045], 0.0, 0.05, 0.2, "0.9 0.9 0.9 1")],
               native={"success": "unverified: the benchmark's pick predicate was not read; holding it 0.1 m up for a second is ours"}),
    m.tabletop("partnet-mobility", "one cabinet drawer (as in ManiSkill's OpenCabinetDrawer)", "PartNet-Mobility: an articulated-object set, used as the cabinets of drawer and door tasks. One drawer of ours stands for one model.",
               ["Open the drawer."], {"atom": "joint", "joint": "cabinet_drawer_slide", "gt": 0.18}, "the 2,346 models themselves (research-only terms: none is copied), their meshes and the door tasks",
               native_robot=PD_EE, fixtures=[("drawer", ("cabinet_drawer", 0.2, 0.0, 0.2))],
               native={"success": "the drawer is open to at least 90% of its travel (unverified; ManiSkill2 OpenCabinetDrawer)", "set": "the set itself defines no task"}),
    m.tabletop("tactile-gym", "object_push-v0", "Tactile Gym object_push: push a cube to a goal with a tactile fingertip on a UR5. The tactile image is not in the form.",
               ["Push the object to the goal."], m.near("body:cube", "site:goal", 0.025, xy=True), "the tactile image, which is the benchmark's observation, and the four other tasks",
               arm="ur5e", native_robot={"controller": "end-effector velocity in the work frame, with a TacTip sensor", "ours": "joint position targets, 6-D"}, horizon=1000,
               objects=[m.cube("cube", 0.0, -0.1, 0.03, mass=0.2)], sites=m.goal("goal", 0.15, 0.15, TOP + 0.03), goal_sites=["goal"],
               native={"success": "obj_goal_pos_dist < termination_pos_dist 0.025", "max_steps": 1000, "read": "tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:28, :68, :523"},
               not_in=[m.CAMERAS, {"key": {"name": "tactile", "read": "TacTip image, 128 by 128"}}]),
    m.tabletop("maniskill-hab", "Pick subtask (of TidyHouse)", "ManiSkill-HAB Pick: a Fetch picks an object from a counter. Only the arm is built: the base and the apartment are not.",
               ["Pick up the can."], {"atom": "height", "a": "body:can", "gt": TOP + 0.1}, "the mobile base and torso, the ReplicaCAD apartments, the Place, Open, Close and Navigate subtasks and the long-horizon tasks",
               arm="fetch", native_robot={"controller": "pd_joint_delta_pos with base velocity", "ours": "joint position targets, 9-D; no base"},
               objects=[m.obj("can", "cylinder", [0.03, 0.05], 0.0, 0.0, 0.15, "0.8 0.1 0.1 1")],
               native={"success": "unverified: the object is grasped and the arm is back at rest with the robot static; a 0.05 m lift is ours"}),
    # -- two arms at a table
    dict(m.tabletop("dexmimicgen", "TwoArmThreading", "DexMimicGen TwoArmThreading: two Pandas thread a needle through the ring of a tripod.",
                    ["Thread the needle through the ring."], m.near("body:needle", "site:ring", 0.03),
                    "the generated demonstrations, the eight other tasks, the GR-1 humanoid and dexterous hands",
                    fixtures=[("block", ("tripod", 0.1, 0.1, 0.03, 0.03, 0.06, TOP, "0.5 0.5 0.5 1", '<site name="ring" pos="0 0 0.1" size="0.02"/>'))],
                    objects=[m.obj("needle", "box", [0.06, 0.008, 0.008], -0.05, -0.12, 0.03, "0.7 0.7 0.75 1")],
                    native={"success": "the needle is within the ring's radius of the ring's centre: norm(needle_pos - ring_pos) < tripod.ring_size[1]",
                            "read": "dexmimicgen/environments/two_arm_threading.py:205-230", "threshold": "unverified: ring_size was not read; 0.03 m is ours"}),
         family="table2", second="panda"),
    dict(m.tabletop("rocobench", "PackGroceryTask", "RoCoBench Pack Grocery: a UR5e with a Robotiq gripper and a Panda put the groceries in the bin, planning in dialogue.",
                    ["Pack all the grocery items into the bin."], {"and": [m.on(name, "bin_inside", "in") for name in ("apple", "milk", "cereal")]},
                    "the two agents' dialogue and the language-model planning, which are the benchmark, the other items and the five other tasks",
                    fixtures=m.bin_walls(0.0, 0.25), sites=m.region("bin_inside", 0.0, 0.25, 0.085, 0.085, TOP + 0.04, 0.04),
                    objects=[m.obj("apple", "sphere", [0.03], -0.1, -0.15, 0.1, "0.8 0.1 0.1 1"), m.obj("milk", "box", [0.025, 0.025, 0.05], 0.0, -0.1, 0.2, "0.95 0.95 0.95 1"),
                             m.obj("cereal", "box", [0.04, 0.02, 0.06], 0.12, -0.15, 0.15, "0.9 0.6 0.1 1")],
                    native={"robots": "UR5E_ROBOTIQ_CONSTANTS and PANDA_CONSTANTS", "read": "rocobench/envs/task_pack.py:14, :68, :86",
                            "success": "unverified: every item is in the bin"}),
         family="table2", second="ur5e"),
    # -- navigation in rooms (the Stretch stand-in of the habitat example)
    m.nav("procthor", "ObjectNav in one ProcTHOR house", "ProcTHOR: generated houses, used for ObjectNav. One walled floor of ours stands for one house.",
          "Find a television.", "body:tv_stand", 1.0, "ours: within 1 m of the target in the plane stands for the original's within 1 m and visible",
          "the house generator, which is the benchmark, its 10,000 houses and assets, and the discrete actions",
          [{"atom": "the target is visible in the agent's camera"}], {"native": {"success": "the agent ends within 1 m of the target with it in view (unverified)"}}),
    m.nav("ai2thor-rearrangement", "1-phase rearrangement, one object", "AI2-THOR Rearrangement: put the moved objects back where the goal state has them. One object and one goal pose.",
          "Put the room back the way it was.", "site:mug_goal", 0.3, None,
          "the walkthrough phase, the openness of doors and drawers, every other object and the RoomR houses",
          [{"atom": "openness of each openable object matches"}],
          {"objects": [m.obj("mug", "cylinder", [0.04, 0.05], 0.5, -2.4, 0.2, "0.9 0.9 0.9 1", z=0.80)], "sites": m.goal("mug_goal", 2.2, -1.0, 0.52),
           "success": m.near("body:mug", "site:mug_goal", 0.01), "metric": "success_rate", "horizon": 1000,
           "keys": [{"name": "mug_pos", "read": "body:mug/pos", "dim": 3}, {"name": "mug_goal", "read": "site:mug_goal/pos", "dim": 3}],
           "native": {"success": "each object's pose matches the goal: position within 1 cm, or box overlap above a bar (the catalogue row; unverified against the source)"}}),
    m.nav("rxr", "RxR-Habitat (continuous), one episode", "RxR in its continuous form: follow a long instruction to a goal. The panorama-graph form of RxR is not in the loader's form.",
          "Walk past the sofa, turn left at the table and stop by the bed.", "site:goal", 3.0,
          "ours: ending within 3 m of the goal is the success; the benchmark ranks by nDTW against the reference path, which the form does not hold",
          "the reference paths and nDTW, the three languages, the Matterport3D scans and the panorama graph",
          [{"atom": "nDTW and SDTW against the reference path"}],
          {"sites": m.goal("goal", 2.6, 1.2, 0.05), "keys": [{"name": "goal", "read": "site:goal/pos", "dim": 3}],
           "native": {"metric": "nDTW and SDTW (the catalogue row)", "success": "within 3 m of the goal (unverified)"}}),
    # -- planar base
    {"slug": "igibson", "family": "planar", "native_id": "PointNav (turtlebot_nav.yaml)", "scene_note": "iGibson point navigation: a TurtleBot drives to a goal point among furniture. The robot is a planar disc.",
     "instructions": ["Drive to the goal."], "robot_name": "TurtleBot 2, as a planar disc (the scene carries it)",
     "robot_note": "a disc on two slides and a yaw hinge, driven by forces: not a differential drive", "native_robot": {"controller": "wheel velocities, 2-D", "ours": "planar forces and a yaw torque, 3-D"},
     "bodies": [{"name": "turtlebot", "x": -2.0, "y": -2.0, "z": 0.1, "damping": 10, "yaw": True, "drive": "force", "gear": 5,
                 "geoms": '<geom name="turtlebot_g" type="cylinder" size="0.18 0.1" mass="6" rgba="0.2 0.2 0.2 1"/>'}],
     "sites": m.goal("goal", 2.0, 2.0, 0.05),
     "static": "".join(f'    <geom name="furniture_{i}" type="box" pos="{x} {y} 0.3" size="{sx} {sy} 0.3" rgba="0.45 0.3 0.2 1"/>\n'
                       for i, (x, y, sx, sy) in enumerate(((0.0, 0.0, 0.5, 0.4), (-1.0, 1.5, 0.3, 0.3), (1.5, -1.0, 0.4, 0.2)))),
     "keys": [{"name": "goal", "read": "site:goal/pos", "dim": 3}],
     "variables": [{"target": "site:goal/pos", "uniform": {"lo": [1.0, 1.0, 0.05], "hi": [3.0, 3.0, 0.05]}}],
     "success": m.near("body:turtlebot", "site:goal", 0.36, xy=True), "reward": [m.closer("body:turtlebot", "site:goal", 6.0, xy=True)],
     "metric": "success_rate", "horizon": 500, "form": "ours: a bounded distance to the goal stands for the original's potential reward and collision penalty",
     "leaves": "the scanned and interactive scenes, the BEHAVIOR-100 activities, the cameras and the scan, and the wheel-level control",
     "native": {"success": "within dist_tol 0.36 m of the goal", "max_step": 500, "success_reward": 10.0, "collision_reward_weight": -0.1,
                "read": "igibson/configs/turtlebot_nav.yaml:38-47"}, "not_in": []},
    # -- flight
    m.flight("travel-uav", "one vision-language flight", "TravelUAV: fly a drone to a described object in a city. The original is AirSim on Unreal Engine; nothing here is a city.",
             "Fly to the red car parked beside the tall building.", m.GENERIC_QUAD, (250, 50), [0, 0, 10.0], [40.0, 20.0, 12.0],
             [{"target": "site:target/pos", "uniform": {"lo": [30.0, 10.0, 8.0], "hi": [50.0, 30.0, 16.0]}}],
             "ours: a bounded distance to the target is the reward; ending within 20 m is the success",
             "the city scenes, the cameras and the language grounding, which are the benchmark, and its assistant guidance levels",
             {"controller": "waypoints or velocity commands through AirSim", "ours": "rotor thrusts in newtons"},
             {"success": m.near("body:drone", "site:target", 20.0), "reward": [m.closer("body:drone", "site:target", 60.0)], "metric": "success_rate",
              "native": {"metrics": "SR, OSR, NE and SPL with a 20 m success radius (the catalogue row; unverified against the source)"}}),
    # -- humanoid
    {"slug": "bigym", "family": "humanoid", "native_id": "ReachTargetSingle", "scene_note": "BiGym ReachTargetSingle: a Unitree H1 reaches a target with a wrist. The stand-in has no wrist or gripper: its elbow link stands for the wrist.",
     "instructions": ["Reach the target with your left hand."], "native_robot": dict(H1, controller="joint position targets with a floating or fixed base, and grippers", ours="joint position targets, 19-D"),
     "sites": m.goal("target", 0.35, 0.25, 1.1), "keys": [{"name": "target", "read": "site:target/pos", "dim": 3}],
     "variables": [{"target": "site:target/pos", "uniform": {"lo": [0.25, 0.1, 0.9], "hi": [0.45, 0.4, 1.3]}}],
     "success": m.near("body:left_elbow_link", "site:target", 0.1), "reward": [m.closer("body:left_elbow_link", "site:target", 1.0)],
     "metric": "success_rate", "horizon": 500, "form": "ours: a bounded distance is the reward; the success is the original's tolerance",
     "leaves": "the wrists and grippers, the 39 other tasks (kitchen fixtures among them), the cameras and the demonstrations",
     "native": {"success": "every target is reached within TOLERANCE 0.1 m", "read": "bigym/envs/reach_target.py:85, :98, :127"}, "not_in": [m.CAMERAS]},
    {"slug": "internutopia", "family": "humanoid", "native_id": "object loco-navigation, one episode", "scene_note": "InternUtopia object loco-navigation: a humanoid walks to a described object. The original is Isaac Sim in generated city and indoor scenes.",
     "instructions": ["Walk to the red box."], "native_robot": dict(H1, ours="joint position targets, 19-D"),
     "blocks": [("target_object", 3.0, 0.5, 0.2, 0.2, 0.2, 0.0, "0.8 0.1 0.1 1")],
     "success": m.near("body:pelvis", "body:target_object", 1.0, xy=True), "reward": [m.closer("body:pelvis", "body:target_object", 4.0, xy=True)], "terminate": FELL,
     "metric": "success_rate", "horizon": 1000, "form": "ours: a bounded distance is the reward, a fall ends the episode",
     "leaves": "the scenes, the cameras and the language grounding, the social navigation and loco-manipulation benchmarks, and the other robots",
     "native": {"success": "unverified: the robot ends near the described object; 1 m is ours"}, "not_in": [m.CAMERAS]},
    # -- driving
    {"slug": "highway-env", "family": "car", "native_id": "parking-v0", "scene_note": "highway-env parking-v0: park the car in the goal spot. The original is a kinematic bicycle model in 2-D; this is a rigid car on wheels.",
     "instructions": ["Park in the marked spot."], "robot_note": "throttle is a wheel torque and steering a wheel angle; the original's action is acceleration and steering angle on a kinematic model",
     "native_robot": {"controller": "acceleration and steering, 2-D continuous; steering_range 45 degrees", "ours": "rear wheel torque and front wheel angle, 2-D"},
     "goal": (0.0, 10.0), "variables": [{"target": "site:goal/pos", "uniform": {"lo": [-20.0, 10.0, 0.01], "hi": [20.0, 10.0, 0.01]}}],
     "success": m.near("body:car", "site:goal", 1.0, xy=True), "reward": [m.closer("body:car", "site:goal", 25.0, xy=True)], "metric": "success_rate", "horizon": 100,
     "form": "ours: within 1 m of the spot's centre stands for the original's weighted norm over position, velocity and heading being under 0.12",
     "leaves": "the heading and velocity terms of the goal, the other parked vehicles and walls, and every traffic environment (highway, merge, roundabout, intersection), which need other drivers",
     "native": {"reward": "minus the weighted p-norm of (achieved - desired), weights [1, 0.3, 0, 0, 0.02, 0.02] over x, y, vx, vy, cos h, sin h; collision_reward -5",
                "success": "that reward is above -success_goal_reward (0.12)", "policy_frequency": 5, "simulation_frequency": 15, "duration": 100,
                "read": "highway_env/envs/parking_env.py:100-106"}, "not_in": [{"atom": "heading and speed at the goal"}]},
]

if __name__ == "__main__":
    sys.exit(m.main(sys.argv[1:]))
