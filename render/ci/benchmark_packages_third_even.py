"""Third round of example packages for benchmark pages that had none: the even positions (0, 2, 4, ...) of the
sorted list ``benchmark_packages_missing.py --json`` printed on 14 Dec 2026. Rows reuse the templates of
``benchmark_packages_make.py`` and ``benchmark_packages_more.py`` and add one writer for symbolic (scene graph) packages.

Usage: python ci/benchmark_packages_third_even.py [slug ...]   (writes, seals, lints, loads and steps each package)
       python ci/benchmark_packages_third_even.py --open        (prints the benchmarks of this half the form cannot hold)

Every fact here comes from the catalogue row or from memory and is marked unverified or ours in the package; nothing
of a benchmark's own code or assets is copied."""
from __future__ import annotations

import importlib
import shutil
import sys

import benchmark_packages_more as more

m = more.m
TOP = m.TOP
H1 = more.H1
FELL = more.FELL
PD_EE = more.PD_EE

# What the form cannot hold, and what the loader would need to hold it (the ten the loader's set, track and
# placement reads now hold are built by benchmark_packages_loader_reads.py). Kept as data so the status page can say why.
OPEN = {
    "bop": ("not a control task: 6-D pose estimation scored on real test images",
            "an image-dataset task form (frames, camera intrinsics, object models) and the VSD, MSSD and MSPD pose errors"),
    "cad-recode": ("not a control task: point cloud to CadQuery program", "a CAD task form: a target shape, a program answer and a Chamfer or IoU metric"),
    "cadbench": ("not a control task: text to bpy CAD script", "a CAD task form: a target shape, a program answer and a geometry metric"),
    "text2cad": ("not a control task: text to CAD sequence; DeepCAD data under research terms",
                 "a CAD task form: a target shape, a program answer and a geometry metric"),
    "fusion360-gallery": ("its gym needs Autodesk Fusion (licence-gated) and its data has no stated open licence", "nothing the loader can add"),
    "openeqa": ("question answering over recorded episodes; no action is taken",
                "a question task form: recorded frames, a free-text answer and a judged score"),
    "roboarena": ("real robots scored by pairwise human preference; no simulator", "nothing: the benchmark is the real-world protocol"),
    "robot-daily-exam": ("its engine and tasks were not read from the source", "nothing until the source is read"),
}

TABLE_NOTE = "the table, the objects and the fixtures are primitives of ours"

SPECS = [
    # -- one arm at a table
    m.tabletop("articulate-anything", "one reconstructed articulated object (a cabinet door)",
               "Articulate-Anything: a vision-language model writes the URDF of an articulated object; one cabinet door on a hinge stands for one generated object.",
               ["Open the cabinet door."], {"atom": "joint", "joint": "cabinet_hinge", "gt": 1.0},
               "the URDF generation from text, images or video, which is the benchmark, and the PartNet-Mobility meshes (research terms)",
               native_robot=PD_EE, fixtures=[("door", ("cabinet", 0.15, 0.0, 0.0, 1.57))],
               native={"success": "the generated object's joint type, axis and limits match the reference (checked in SAPIEN)",
                       "threshold": "unverified: opening the door past 1.0 rad is ours, a manipulation check on the generated object"}),
    m.tabletop("urdformer", "one predicted cabinet (a drawer)",
               "URDFormer: a network predicts a URDF of a cabinet or kitchen from one image; one drawer stands for one predicted part.",
               ["Open the drawer."], {"atom": "joint", "joint": "drawer_slide", "gt": 0.12},
               "the image-to-URDF prediction, which is the benchmark, and its part meshes",
               fixtures=[("drawer", ("drawer", 0.2, 0.0, 0.2))],
               native={"success": "the predicted parts, their joint types and their placement match the labelled URDF",
                       "threshold": "unverified: 0.12 m of drawer travel is ours"}),
    m.tabletop("gen2sim", "one generated articulated task (open a drawer)",
               "Gen2Sim: image-to-3D assets and language-model rewards make tasks; one drawer stands for one generated task.",
               ["Pull the drawer open."], {"atom": "joint", "joint": "drawer_slide", "gt": 0.15},
               "the asset and reward generation, which are the benchmark, the Isaac Gym parallel worlds and the PartNet-Mobility objects",
               fixtures=[("drawer", ("drawer", 0.2, 0.0, 0.2))],
               native={"success": "the generated reward's success term on the joint state", "threshold": "unverified: 0.15 m is ours"}),
    m.tabletop("embodied-playground", "one ManiSkill pick task",
               "Embodied Playground: agents build and solve tasks on ManiSkill and Isaac Lab; one pick-cube task stands for its ManiSkill side.",
               ["Pick up the cube and lift it."], {"atom": "height", "a": "body:cube", "gt": TOP + 0.1},
               "the task authoring by the agent, the Isaac Lab side and the other tasks",
               native_robot=PD_EE, objects=[m.cube("cube", 0.0, 0.0)],
               native={"success": "unverified: the cube is lifted; 0.1 m is ours"}),
    m.tabletop("gym-anything-robotics", "one lift task", "Gym-Anything robotics: agents build environments on Newton physics; one lift task stands for one built environment.",
               ["Lift the block."], {"atom": "height", "a": "body:block", "gt": TOP + 0.05},
               "the environment building, which is the benchmark, the Newton solver and the Isaac Sim cameras",
               objects=[m.cube("block", 0.05, 0.0, 0.025)], native={"success": "unverified: 0.05 m of lift is ours"}),
    m.tabletop("robotworld", "one wrapped MuJoCo task (push a block to a region)",
               "RobotWorld: one harness over 20 simulator integrations; one MuJoCo push task stands for its wrapped suites.",
               ["Push the block into the green region."], m.on("block", "goal_region"),
               "the other 19 simulator integrations and their task suites", objects=[m.cube("block", 0.0, -0.1, 0.025)],
               sites=m.region("goal_region", 0.0, 0.15, 0.06, 0.06), native={"success": "each wrapped suite keeps its own check; the region is ours (unverified)"}),
    m.tabletop("real2simlab", "one reconstructed push", "Real2SimLab: rebuild a filmed experiment as a simulation; one pushed block stands for one rebuilt scene.",
               ["Push the block to the marked spot."], m.near("body:block", "site:spot", 0.03),
               "the video-to-simulation reconstruction, which is the benchmark, and its Blender, Matplotlib and PyBullet runtimes",
               objects=[m.cube("block", -0.05, 0.0, 0.025)], sites=m.goal("spot", 0.15, 0.0, TOP + 0.025),
               native={"success": "the rebuilt simulation's trajectory matches the video's", "threshold": "unverified: 0.03 m is ours",
                       "licence_note": "its licence file was not read; nothing of it is copied"}),
    # -- two arms at one table
    {"slug": "bi-dexhands", "family": "table2", "second": "panda", "native_id": "ShadowHandOver",
     "scene_note": "Bi-DexHands ShadowHandOver: one hand throws an object to the other. Two Panda arms with grippers stand in for the two Shadow hands.",
     "instructions": ["Pass the ball from the right hand to the left."], "objects": [m.obj("ball", "sphere", [0.03], 0.0, -0.2, 0.05, "0.2 0.4 0.9 1")],
     "sites": m.goal("handover_goal", 0.0, 0.2, TOP + 0.2), "goal_sites": ["handover_goal"],
     "success": m.near("body:ball", "site:handover_goal", 0.05), "reward": [m.closer("body:ball", "site:handover_goal", 0.5)],
     "native_robot": {"controller": "joint targets of two 24-DoF Shadow hands (20 actuated each), Isaac Gym", "ours": "joint position targets of two Pandas, 16-D"},
     "metric": "success_rate", "horizon": 300, "form": "ours: a bounded distance is the reward",
     "leaves": "the Shadow hands and their fingers, the other 19 bimanual tasks and the Isaac Gym parallel worlds",
     "native": {"success": "the object is within a goal distance of the target pose", "threshold": "unverified: 0.05 m is ours"}, "not_in": [m.CAMERAS]},
    # -- a humanoid on a plane
    {"slug": "controlharbor", "family": "humanoid", "native_id": "humanoid stand (MuJoCo plant)",
     "scene_note": "ControlHarbor: an agent designs controllers for plants; the humanoid plant keeping its balance stands for its MuJoCo plants.",
     "instructions": ["Keep standing."], "native_robot": dict(H1, ours="joint position targets, 19-D"),
     "success": {"held": {"steps": 200, "of": {"atom": "height", "a": "body:pelvis", "gt": 0.8}}}, "reward": [{"atom": "height", "a": "body:pelvis", "tolerance": {"lo": 0.8, "hi": None, "margin": 0.4}}],
     "terminate": FELL, "metric": "success_rate", "horizon": 500, "form": "ours: the pelvis held above 0.8 m for 200 steps",
     "leaves": "the controller design by the agent, which is the benchmark, and the hopper, walker and non-MuJoCo plants",
     "native": {"success": "each plant's own control specification (settling, overshoot, tracking)", "threshold": "unverified: 0.8 m and 200 steps are ours"}, "not_in": []},
    {"slug": "rle-bench", "family": "humanoid", "native_id": "one motion-tracking clip",
     "scene_note": "RLE-Bench: an agent writes the reward and training loop; tracking a reach pose with a humanoid stands for its motion-tracking tasks (the original is a Unitree G1).",
     "instructions": ["Reach the marked point with your left hand and stay up."], "native_robot": dict(H1, model="Unitree G1 in the original; H1 stand-in here", ours="joint position targets, 19-D"),
     "sites": m.goal("target", 0.3, 0.3, 1.2), "keys": [{"name": "target", "read": "site:target/pos", "dim": 3}],
     "success": m.near("body:left_elbow_link", "site:target", 0.1), "reward": [m.closer("body:left_elbow_link", "site:target", 1.0)], "terminate": FELL,
     "metric": "success_rate", "horizon": 500, "form": "ours: one reach pose stands for a tracked clip",
     "leaves": "the agent-written reward and training loop, which are the benchmark, the LAFAN1 clips and the G1 model", "native": {"success": "unverified: tracking error below a bound"}, "not_in": []},
    # -- a quadrotor
    m.flight("airsim", "one waypoint flight", "AirSim: fly a multirotor to a waypoint. The original is Unreal Engine with a city or a forest; nothing here is a scene.",
             "Fly to the red marker.", m.GENERIC_QUAD, (500, 50), [0.0, 0.0, 0.3], [1.0, 0.5, 1.2],
             [{"target": "site:target/pos", "uniform": {"lo": [-1.5, -1.5, 0.8], "hi": [1.5, 1.5, 1.6]}}],
             "ours: a bounded distance is the reward, a fall ends the episode", "the Unreal scenes, the cameras and lidar, the cars and the weather",
             {"controller": "velocity, angle or rate commands through the flight controller", "ours": "four rotor thrusts"},
             {"native": {"success": "unverified: reach the waypoint within 0.5 m"}, "success": m.near("body:drone", "site:target", 0.5)}),
    # -- a mobile base in rooms
    m.nav("infinigen", "one generated indoor scene", "Infinigen Indoors: procedurally generated houses exported to MuJoCo; one walled floor of ours stands for one generated house.",
          "Go to the bed.", "body:bed", 1.0, "ours: within 1 m of the bed in the plane", "the procedural generator itself, which is the benchmark, and its rooms and objects", []),
    m.nav("internnav", "one VLN-CE episode", "InternNav: vision-and-language navigation in Isaac Sim and Habitat; one walled floor stands for a scanned house.",
          "Walk past the table and stop at the chair.", "body:chair", 1.0, "ours: within 1 m of the chair stands for the 3 m success radius",
          "the scanned scenes (MP3D terms, GRScenes CC-BY-NC-SA), the instruction set and the cameras", []),
    m.nav("r2r", "one Room-to-Room episode in continuous space", "R2R: follow a route instruction through a house. The original moves on a panorama graph; here the base drives on a floor.",
          "Go past the sofa and stop at the TV stand.", "body:tv_stand", 3.0, "ours: the original's 3 m success radius on a floor of ours",
          "the Matterport3D panoramas (non-commercial terms), the navigation graph and its discrete moves", [{"atom": "moves along the panorama graph"}]),
    m.nav("tdw", "one transport episode, the navigation part", "ThreeDWorld transport challenge: carry objects to a goal room; the drive to the goal stands for it.",
          "Go to the sofa.", "body:sofa", 1.0, "ours: within 1 m of the sofa", "the carrying and containers, the Unity build (a closed binary) and its model library", []),
    # -- planar bodies
    {"slug": "robocup-sim", "family": "planar", "native_id": "2D league, one striker", "hz": (500, 10), "camera_z": 10,
     "scene_note": "RoboCup simulation: a striker dribbles the ball into the goal. The original is rcssserver's 2-D soccer; here one disc player and a ball slide on the plane.",
     "instructions": ["Score a goal."], "robot_name": "one holonomic disc player (the scene carries it)",
     "robot_note": "the action is a 2-D force; rcssserver's dash, turn and kick commands and its stamina are not modelled",
     "native_robot": {"action": "dash, turn and kick commands of a server-side player", "ours": "a 2-D force"},
     "bodies": [{"name": "player", "x": -1.0, "y": 0.0, "z": 0.1, "damping": 1.0, "drive": "force", "gear": 20,
                 "geoms": '<geom type="cylinder" size="0.15 0.1" mass="5" rgba="0.2 0.4 0.9 1"/>'},
                {"name": "ball", "x": 0.0, "y": 0.0, "z": 0.11, "damping": 0.2, "geoms": '<geom type="sphere" size="0.11" mass="0.43" rgba="1 1 1 1"/>'}],
     "object_rows": [{"name": "ball", "body": "ball", "category": "ball", "role": "object", "made_by": "carried", "mass": 0.43, "licence": "ours"}],
     "sites": '    <site name="goal" type="box" pos="4 0 0.01" size="0.3 0.8 0.01" rgba="0 1 0 0.3"/>\n',
     "keys": [{"name": "goal", "read": "site:goal/pos.xy", "dim": 2}],
     "variables": [{"target": "joint:ball_y/qpos", "uniform": {"lo": [-1.0], "hi": [1.0]}}],
     "success": m.near("body:ball", "site:goal", 0.5, xy=True), "reward": [m.closer("body:ball", "site:goal", 5.0, xy=True)],
     "metric": "success_rate", "horizon": 300, "form": "ours: the ball within 0.5 m of the goal mouth's centre",
     "leaves": "the other 21 players, the referee, the 3-D and humanoid leagues and the server's noise model",
     "native": {"success": "the ball crosses the goal line between the posts", "licence_note": "rcssserver is LGPL-3.0: nothing of it is copied here"}, "not_in": []},
    {"slug": "vrx", "family": "planar", "native_id": "station keeping", "hz": (500, 10), "camera_z": 20,
     "scene_note": "VRX station keeping: hold the WAM-V at a goal pose on the water. The original is Gazebo with waves and wind; here the hull slides on a plane with drag.",
     "instructions": ["Hold the boat at the marked pose."], "robot_name": "a WAM-V-sized hull (ours)",
     "robot_note": "surge, sway and yaw forces in the world frame stand for two thrusters; damping stands for water drag; no waves, wind or buoyancy",
     "native_robot": {"action": "thrust and angle of two (or four) thrusters", "ours": "x, y and yaw force in the world frame"},
     "bodies": [{"name": "hull", "x": 0.0, "y": 0.0, "z": 0.3, "damping": 200, "drive": "force", "gear": 400, "yaw": True, "yaw_damping": 300,
                 "geoms": '<geom type="box" size="2.4 1.2 0.3" mass="180" rgba="0.9 0.9 0.9 1"/>'}],
     "sites": '    <site name="station" pos="6 3 0.01" size="0.3" rgba="0 1 0 0.4"/>\n', "keys": [{"name": "station", "read": "site:station/pos.xy", "dim": 2}],
     "variables": [{"target": "site:station/pos.xy", "uniform": {"lo": [-8.0, -8.0], "hi": [8.0, 8.0]}}],
     "success": {"held": {"steps": 50, "of": m.near("body:hull", "site:station", 1.0, xy=True)}}, "reward": [m.closer("body:hull", "site:station", 10.0, xy=True)],
     "metric": "mean_return", "horizon": 600, "form": "ours: within 1 m of the station for 50 control steps; the goal heading is not scored",
     "leaves": "the waves, wind and buoyancy, the goal heading, the other VRX tasks (wayfinding, perception, docking) and the sensors",
     "native": {"score": "mean pose error over the scored window, position and heading together", "threshold": "unverified: 1 m and 50 steps are ours"},
     "not_in": [{"atom": "heading error at the station"}]},
    {"slug": "holoocean", "family": "planar", "native_id": "one waypoint at fixed depth", "hz": (500, 10), "camera_z": 20,
     "scene_note": "HoloOcean: an underwater vehicle reaches a waypoint. The original is Unreal Engine with sonar; here the vehicle holds one depth and moves in the plane with drag.",
     "instructions": ["Swim to the waypoint."], "robot_name": "a torpedo AUV (ours)",
     "robot_note": "surge, sway and yaw forces in the world frame stand for thrusters; damping stands for water drag; depth is held, buoyancy not modelled",
     "native_robot": {"action": "thruster commands of the HoveringAUV or TorpedoAUV", "ours": "x, y and yaw force in the world frame"},
     "bodies": [{"name": "auv", "x": 0.0, "y": 0.0, "z": 1.0, "damping": 30, "drive": "force", "gear": 60, "yaw": True, "yaw_damping": 20,
                 "geoms": '<geom type="capsule" fromto="-0.8 0 0 0.8 0 0" size="0.15" mass="30" rgba="0.9 0.6 0.1 1"/>'}],
     "sites": '    <site name="waypoint" pos="5 2 1" size="0.25" rgba="0 1 0 0.4"/>\n', "keys": [{"name": "waypoint", "read": "site:waypoint/pos.xy", "dim": 2}],
     "variables": [{"target": "site:waypoint/pos.xy", "uniform": {"lo": [-6.0, -6.0], "hi": [6.0, 6.0]}}],
     "success": m.near("body:auv", "site:waypoint", 0.5, xy=True), "reward": [m.closer("body:auv", "site:waypoint", 8.0, xy=True)],
     "metric": "success_rate", "horizon": 600, "form": "ours: within 0.5 m of the waypoint in the plane",
     "leaves": "the depth axis and buoyancy, the sonar and cameras, the ocean scenes (Unreal binaries) and the currents",
     "native": {"success": "unverified: the task defines its own waypoint tolerance"}, "not_in": [m.CAMERAS]},
]

# -- symbolic packages: a scene graph, a goal over its edges and states, and the verbs an agent may use
GRAPHS = [
    {"slug": "alfworld", "native_id": "pick_and_place_simple, one game",
     "note": "ALFWorld: a text game over an AI2-THOR room; the goal is a PDDL condition on objects and receptacles.",
     "instructions": ["Put a mug on the desk."], "verbs": ["go to", "take", "put", "open", "close", "toggle", "clean", "heat", "cool", "use", "examine"],
     "nodes": [(1, "bedroom", "Rooms", [], []), (10, "desk", "Furniture", [], ["SURFACES"]), (11, "drawer", "Furniture", ["CLOSED"], ["CAN_OPEN", "CONTAINERS"]),
               (12, "shelf", "Furniture", [], ["SURFACES"]), (20, "mug", "Props", [], ["GRABBABLE", "RECIPIENT"]), (21, "pen", "Props", [], ["GRABBABLE"])],
     "edges": [(10, "INSIDE", 1), (11, "INSIDE", 1), (12, "INSIDE", 1), (20, "ON", 12), (21, "INSIDE", 11)],
     "goal": {"atom": "edge", "a": 20, "relation": "ON", "b": 10},
     "native": {"goal": "(exists (?o - mug ?r - desk) (inReceptacle ?o ?r))", "horizon": "50 text steps in the original's evaluation (unverified)"},
     "leaves": "the AI2-THOR embodied side, the text parser and the other five task types"},
    {"slug": "embodied-agent-interface", "native_id": "VirtualHome goal interpretation, one task",
     "note": "Embodied Agent Interface: a language model's plan is checked on a symbolic home (VirtualHome EvolvingGraph and BEHAVIOR); one VirtualHome task.",
     "instructions": ["Turn on the light and put the book on the sofa."], "verbs": ["WALK", "GRAB", "PUTBACK", "SWITCHON", "SWITCHOFF", "OPEN", "CLOSE"],
     "nodes": [(1, "livingroom", "Rooms", [], []), (10, "sofa", "Furniture", [], ["SURFACES", "SITTABLE"]), (11, "light", "Electronics", ["OFF"], ["HAS_SWITCH"]),
               (12, "bookshelf", "Furniture", [], ["SURFACES"]), (20, "book", "Props", [], ["GRABBABLE"])],
     "edges": [(10, "INSIDE", 1), (11, "INSIDE", 1), (12, "INSIDE", 1), (20, "ON", 12)],
     "goal": {"and": [{"atom": "state", "a": 11, "state": "ON"}, {"atom": "edge", "a": 20, "relation": "ON", "b": 10}]},
     "native": {"modules": "goal interpretation, subgoal decomposition, action sequencing, transition modelling", "metric": "goal and trajectory success, unverified"},
     "leaves": "the BEHAVIOR side, the four module splits and their error taxonomy"},
    {"slug": "coela", "native_id": "C-WAH, one two-agent task",
     "note": "CoELA: two agents that talk to each other share a household task on VirtualHome (C-WAH); one task, both agents act on one graph.",
     "instructions": ["Together, put the plate and the cupcake on the kitchen table."], "verbs": ["walk", "grab", "putback", "open", "close", "send_message"],
     "nodes": [(1, "kitchen", "Rooms", [], []), (2, "livingroom", "Rooms", [], []), (10, "kitchentable", "Furniture", [], ["SURFACES"]),
               (11, "cabinet", "Furniture", ["CLOSED"], ["CAN_OPEN", "CONTAINERS"]), (12, "coffeetable", "Furniture", [], ["SURFACES"]),
               (20, "plate", "Props", [], ["GRABBABLE"]), (21, "cupcake", "Food", [], ["GRABBABLE"]), (30, "alice", "Characters", [], []), (31, "bob", "Characters", [], [])],
     "edges": [(10, "INSIDE", 1), (11, "INSIDE", 1), (12, "INSIDE", 2), (20, "INSIDE", 11), (21, "ON", 12), (30, "INSIDE", 1), (31, "INSIDE", 2)],
     "goal": {"and": [{"atom": "edge", "a": 20, "relation": "ON", "b": 10}, {"atom": "edge", "a": 21, "relation": "ON", "b": 10}]},
     "native": {"metric": "steps to finish the shared goal (efficiency improvement over one agent)", "agents": 2},
     "leaves": "the TDW-MAT side, the partial observation of each agent and the cost of messages"},
]


def graph_package(spec: dict) -> str:
    robot_env = importlib.import_module(m.ROOT.name + ".robot_env")
    root = m.EX / spec["slug"]
    if root.exists():
        shutil.rmtree(root)
    (root / "env").mkdir(parents=True)
    (root / "hidden").mkdir()
    graph = {"nodes": [{"id": i, "class_name": name, "category": cat, "states": states, "properties": props} for i, name, cat, states, props in spec["nodes"]],
             "edges": [{"from_id": a, "relation_type": rel, "to_id": b} for a, rel, b in spec["edges"]]}
    docs = {"env/graph.json": graph, "env/task.json": {"instructions": spec["instructions"], "action_vocabulary": spec["verbs"]},
            "hidden/success.json": {"kind": "render.predicate.v1", "success": spec["goal"], "native": spec["native"]},
            "hidden/eval.json": {"episodes": 1, "seeds": [0], "metric": "success_rate"}}
    for path, doc in docs.items():
        (root / path).write_text(m.dump(doc))
    env = {"kind": "render.robot_env.v1", "id": spec["slug"] + "-example", "units": {"length": "m", "mass": "kg", "time": "s"},
           "engine": {"name": "symbolic", "note": "a scene graph changed by rules; nothing is simulated"}, "sim_hz": 1, "control_hz": 1, "horizon": 50,
           "native_id": spec["native_id"], "files": {}}
    (root / "env/env.json").write_text(m.dump(env))
    env["files"] = robot_env.seal(robot_env.read_dir(root))
    (root / "env/env.json").write_text(m.dump(env))
    row = m.CAT[spec["slug"]]
    (root / "README.md").write_text(
        f"# Example: {row['name']} `{spec['native_id']}` as a Render Box environment package\n\n"
        f"Source: {row['code']} (code: {row['licence_code']}; assets: {row['licence_assets']}). The benchmark runs on {row['engine']}.\n"
        "Generated by `ci/benchmark_packages_third_even.py` as a symbolic package: a scene graph, a goal over its edges and states, and the verbs\n"
        "an agent may use. Nothing is simulated and nothing of the benchmark's own code or data is copied.\n\n"
        f"## What it holds\n\n{spec['note']}\n\n## Calls, in order\n\n1. `world_create` with the files of `env/` and `hidden/`.\n"
        "2. `render env lint <folder>`, then `render env seal <folder>` after any edit.\n3. The agent answers with verbs from `env/task.json`; the goal in "
        "`hidden/success.json` is read on the graph its program leaves.\n\n"
        f"## Leaves out\n\n{spec['leaves'][0].upper() + spec['leaves'][1:]}.\n")
    faults = robot_env.lint(robot_env.read_dir(root))
    return "ok symbolic" if not faults else "LINT " + "; ".join(f"{f['code']}: {f['message'][:110]}" for f in faults[:4])


def main(argv: list[str]) -> int:
    if "--open" in argv:
        for slug, (why, need) in sorted(OPEN.items()):
            print(f"{slug}: {why}. The loader would need: {need}.")
        return 0
    m.SPECS[:] = SPECS
    bad = m.main(argv)
    for spec in SPECS:  # the template's README names the template's own script
        readme = m.EX / spec["slug"] / "README.md"
        if (not argv or spec["slug"] in argv) and readme.exists():
            readme.write_text(readme.read_text().replace("`ci/benchmark_packages_make.py`", "`ci/benchmark_packages_third_even.py`", 1))
    for spec in GRAPHS:
        if argv and spec["slug"] not in argv:
            continue
        try:
            line = graph_package(spec)
        except Exception as error:  # noqa: BLE001 - one package's fault must not hide the others'
            line = f"FAULT {type(error).__name__}: {str(error)[:260]}"
        bad += not line.startswith("ok")
        print(f"{spec['slug']}: {line}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
