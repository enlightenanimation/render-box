"""Third round of example packages for benchmark pages that had none (the odd positions of the sorted missing list on
14 Dec 2026). The rows reuse the templates of ``benchmark_packages_make.py`` and ``benchmark_packages_more.py`` and add
two deformable parts written in the scene: a rope of capsule links on ball joints, and a cloth grid (MuJoCo flexcomp,
whose vertices are bodies the loader reads by name). Usage: python ci/benchmark_packages_third.py [slug ...].
It writes, seals, lints, loads and steps each package.

No fact here was read in a benchmark's own source this round: every task, threshold and rate comes from the catalogue
row or is ours, and the packages say so (``unverified`` or ``ours``)."""
from __future__ import annotations

import sys

import benchmark_packages_make as m
import benchmark_packages_more as more  # noqa: F401 - registers the table2, humanoid and car templates

TOP = m.TOP
CAM = m.CAMERAS
U = "unverified: from the catalogue row, not read in the source"


def rope(name, x, y, links=10, half=0.015, radius=0.006):
    """A rope of ``links`` capsules joined by ball joints, lying along +y on the table; links are bodies name_0 .. name_n."""
    def link(i):
        inner = link(i + 1) if i + 1 < links else ""
        joint = f'<freejoint name="{name}_free"/>' if i == 0 else f'<joint name="{name}_j{i}" type="ball" damping="0.002"/>'
        pos = f"{x} {y} {TOP + radius + 0.001:.4f}" if i == 0 else f"0 {2 * half} 0"
        return (f'<body name="{name}_{i}" pos="{pos}">{joint}<geom type="capsule" fromto="0 {-half} 0 0 {half} 0" size="{radius}" mass="0.005" '
                f'rgba="0.9 0.6 0.1 1" friction="1 0.005 0.0001"/>{inner}</body>')
    return f"    {link(0)}\n"


def cloth(name, x, y, n=5, spacing=0.04):
    """A square cloth of n by n vertices (MuJoCo flexcomp); vertex k is the body name_k, corners 0, n-1, n*n-n and n*n-1."""
    return (f'    <flexcomp name="{name}" type="grid" count="{n} {n} 1" spacing="{spacing} {spacing} {spacing}" pos="{x} {y} {TOP + 0.01:.3f}" '
            f'radius="0.004" dim="2" mass="0.05" rgba="0.2 0.4 0.8 1"><edge equality="true"/><contact selfcollide="none"/></flexcomp>\n')


def rope_keys(name, links=10):
    return [{"name": f"{name}_{i}_pos", "read": f"body:{name}_{i}/pos", "dim": 3} for i in (0, links // 2, links - 1)]


def drive(slug, native_id, note, instruction, goal, success_r, leaves, native, robot_native, obstacles=(), extra=None):
    """One car package: reach ``goal`` (metres ahead, metres to the left) within ``success_r`` metres, past box obstacles
    of ours given the same way; the car faces +x."""
    static = "".join(f'    <body name="obstacle_{i}" pos="{ox} {oy} 0.75"><geom name="obstacle_{i}_g" type="box" size="2.3 1.0 0.75" rgba="0.3 0.3 0.8 1"/></body>\n'
                     for i, (ox, oy) in enumerate(obstacles))
    gx, gy = goal
    spec = {"slug": slug, "family": "car", "native_id": native_id, "scene_note": note, "instructions": [instruction],
            "robot_note": "throttle is a wheel torque and steering a wheel angle (ours)", "native_robot": robot_native, "goal": goal, "static": static,
            "variables": [{"target": "site:goal/pos", "uniform": {"lo": [gx, gy - 2.0, 0.01], "hi": [gx, gy + 2.0, 0.01]}}],
            "success": m.near("body:car", "site:goal", success_r, xy=True), "reward": [m.closer("body:car", "site:goal", 80.0, xy=True)],
            "metric": "success_rate", "horizon": 200, "form": "ours: reaching the goal region is the success and a bounded distance the reward",
            "leaves": leaves, "native": native, "not_in": [{"atom": "collisions with other agents and route or rule infractions"}, CAM]}
    spec.update(extra or {})
    return spec


ROUTE = {"controller": "throttle, brake and steering through the simulator", "ours": "rear wheel torque and front wheel angle, 2-D"}
TACTILE = {"key": "tactile images from the elastomer sensors; the loader has no touch or tactile read"}

m.SPECS[:] = [
    # -- one arm at a table
    m.tabletop("ale", "one Render Box world exported as an ALE task", "Agent's Last Exam: a task folder with an instruction and a separate verifier. "
               "Render Box exports a finished world into it (render ale export); this package is one such world, a pick-and-place.",
               ["Put the red cube in the green region."], m.on("cube", "target"), "the task folder itself, its instruction file and its separate verifier image",
               objects=[m.cube("cube", 0.0, -0.1, 0.025)], sites=m.region("target", 0.1, 0.15, 0.06, 0.06),
               native={"success": "the task's own verifier, run in a separate environment (environment_mode separate)"}),
    m.tabletop("embodied-first-exam", "one wrapped MuJoCo suite task (push a block)", "Embodied First Exam wraps many suites; one MuJoCo push task stands in.",
               ["Push the block onto the target."], m.on("block", "target"), "the other wrapped suites and their own scorers",
               objects=[m.cube("block", 0.0, -0.05, 0.03)], sites=m.region("target", 0.05, 0.2, 0.06, 0.06), native={"success": U}),
    m.tabletop("genie-sim", "pick one object into a basket", "Genie Sim: Isaac Sim (licence-gated) tabletop tasks; one pick-and-place stands in.",
               ["Put the bottle in the basket."], m.on("bottle", "basket"), "the 5,000 assets, the Agibot G1 robot and the generated scenes",
               objects=[m.obj("bottle", "cylinder", [0.025, 0.06], 0.0, -0.15, 0.15, "0.2 0.6 0.9 1")], sites=m.region("basket", 0.1, 0.18, 0.08, 0.08), native={"success": U}),
    m.tabletop("polaris", "DROID-style pick and place", "PolaRiS: policy evaluation in Gaussian-splat reconstructions of DROID scenes (Isaac Lab); the splat scene is not built.",
               ["Put the marker in the cup."], m.on("marker", "cup_top"), "the splat reconstructions, which are the benchmark, and the six scenes",
               objects=[m.obj("marker", "capsule", [0.01, 0.05], -0.05, -0.1, 0.03, "0.1 0.1 0.1 1"), m.obj("cup", "cylinder", [0.04, 0.05], 0.1, 0.15, 0.2, "0.9 0.9 0.9 1", top="cup_top")],
               sites="", native={"success": U}),
    m.tabletop("robochallenge", "one Table30 task (stack two cubes)", "RoboChallenge: real-robot evaluation, no simulator. A simulated stand-in of one tabletop task.",
               ["Stack the blue cube on the red cube."], m.on("blue_cube", "red_top"), "the real robots and cameras, which are the benchmark, and the other 29 tasks",
               objects=[m.cube("red_cube", 0.0, -0.1, 0.025, top="red_top"), m.cube("blue_cube", 0.05, 0.15, 0.025, "0.2 0.3 0.9 1")], native={"success": U}),
    m.tabletop("text2sim", "one generated pick task", "Text2Sim: Genesis scenes generated from text; one generated pick task stands in.",
               ["Lift the green ball."], {"atom": "height", "a": "body:ball", "gt": TOP + 0.15}, "the text-to-scene generation, which is the benchmark",
               objects=[m.obj("ball", "sphere", [0.03], 0.0, 0.0, 0.05, "0.2 0.8 0.2 1")], native={"success": U}),
    m.tabletop("vabar", "one Arena tabletop task (put the can on the plate)", "VABAR: tasks on Newton through RoboSimStudio; one pick-and-place stands in.",
               ["Put the can on the plate."], m.on("can", "plate_top"), "the Newton and Isaac Lab Arena backends and the other 373 tasks",
               objects=[m.obj("can", "cylinder", [0.03, 0.05], 0.0, -0.15, 0.1, "0.8 0.1 0.1 1"), m.obj("plate", "cylinder", [0.08, 0.008], 0.1, 0.15, 0.3, "0.9 0.9 0.9 1", top="plate_top")],
               native={"success": U}),
    m.tabletop("maniskill-vitac", "peg insertion with tactile sensing", "ManiSkill-ViTac: peg insertion with GelSight elastomers simulated by IPC; the elastomers are not built.",
               ["Insert the peg into the hole."], m.near("body:peg", "site:hole", 0.01), "the IPC elastomer simulation and the tactile images, which are the benchmark",
               objects=[m.obj("peg", "box", [0.01, 0.01, 0.03], 0.0, -0.1, 0.05, "0.7 0.7 0.2 1")], fixtures=[m.socket("socket", 0.1, 0.15, "hole")],
               native={"success": U}, not_in=[TACTILE, CAM]),
    m.tabletop("tacto", "grasp an object with DIGIT fingertips", "TACTO: a vision-based tactile sensor simulator (PyBullet and pyrender); a grasp-and-lift stands in, without the sensor images.",
               ["Grasp the cube and lift it."], {"atom": "height", "a": "body:cube", "gt": TOP + 0.1}, "the tactile rendering, which is the tool",
               objects=[m.cube("cube", 0.0, 0.0, 0.025)], native={"success": U}, not_in=[TACTILE, CAM]),
    # -- articulated objects
    m.tabletop("infinite-mobility", "open one generated drawer", "Infinite Mobility: procedurally generated articulated objects (URDF out); one drawer stands in.",
               ["Open the drawer."], {"atom": "joint", "joint": "drawer_slide", "gt": 0.12}, "the procedural generator, which is the benchmark",
               fixtures=[("drawer", ("drawer", 0.2, 0.0, 0.2))], native={"success": "ours: 0.12 m of travel"}),
    m.tabletop("real2code", "open one reconstructed cabinet door", "Real2Code: articulated objects reconstructed as code (MJCF out); one door stands in.",
               ["Open the cabinet door."], {"atom": "joint", "joint": "cabinet_hinge", "lt": -0.8}, "the reconstruction from images, which is the benchmark",
               fixtures=[("door", ("cabinet", 0.2, 0.0, -1.57, 0.0))], native={"success": "ours: 0.8 rad of opening"}),
    m.tabletop("robogen", "open a generated drawer", "RoboGen: a language model proposes tasks and scenes in PyBullet; one generated drawer task stands in.",
               ["Open the drawer."], {"atom": "joint", "joint": "drawer_slide", "gt": 0.15}, "the task proposal, scene and reward generation, which are the benchmark",
               fixtures=[("drawer", ("drawer", 0.2, 0.05, 0.2))], native={"success": U}),
    # -- two arms
    m.tabletop("codeactionbench", "one RoboTwin dual-arm task (lift the box)", "CodeActionBench: code-writing agents on RoboTwin's dual-arm SAPIEN tasks; one lift task stands in.",
               ["Lift the box with both arms."], {"held": {"steps": 20, "of": {"atom": "height", "a": "body:box", "lo": TOP + 0.15, "hi": TOP + 0.6}}}, "the code-as-action interface and the other 24 tasks",
               objects=[m.obj("box", "box", [0.06, 0.12, 0.04], 0.0, 0.0, 0.3, "0.8 0.5 0.2 1")], family="table2", second="panda", native={"success": U}),
    m.tabletop("robotwin-generator", "one generated dual-arm handover", "RoboTwin generator: expert data for dual-arm SAPIEN tasks; one handover stands in.",
               ["Pass the cube from the right arm to the left arm."], m.on("cube", "left_zone"), "the generated expert trajectories and the 731 objects",
               objects=[m.cube("cube", 0.15, -0.15, 0.025)], sites=m.region("left_zone", 0.15, 0.2, 0.08, 0.08), family="table2", second="panda", native={"success": U}),
    # -- deformable
    m.tabletop("daxbench", "push_rope", "DaXBench push rope: a rope pushed to a goal shape (JAX MPM). The rope here is ten capsule links of ours.",
               ["Push the rope's middle onto the target."], m.near("body:rope_5", "site:rope_goal", 0.05), "the differentiable MPM and cloth, the liquids and the batched JAX simulation",
               sites=rope("rope", 0.0, -0.15) + m.goal("rope_goal", 0.15, 0.0, TOP + 0.01), keys_extra=rope_keys("rope"), native={"success": U}),
    m.tabletop("deformable-ravens", "cable-line-notarget (shape a cable)", "Deformable-Ravens: cables, cloth and bags in PyBullet; one cable task stands in, with ten capsule links.",
               ["Lay the cable's end on the target."], m.near("body:rope_9", "site:cable_goal", 0.04), "the cloth and bag tasks, the suction gripper and the goal images",
               native_robot=m.SUCTION, sites=rope("rope", -0.05, -0.15) + m.goal("cable_goal", 0.2, 0.15, TOP + 0.01), keys_extra=rope_keys("rope"), native={"success": U}),
    m.tabletop("garmentlab", "fold a square cloth corner to corner", "GarmentLab: garments and cloth on Isaac Sim particles (licence-gated); a 5 by 5 cloth of ours stands in.",
               ["Fold the cloth corner to the opposite corner."], m.near("body:cloth_0", "body:cloth_24", 0.04), "the garments, the fluid and the real-robot pipeline",
               sites=cloth("cloth", -0.05, -0.08), keys_extra=[{"name": f"cloth_{k}_pos", "read": f"body:cloth_{k}/pos", "dim": 3} for k in (0, 4, 20, 24)],
               native={"success": U}),
    # -- hand
    {"slug": "dexgraspnet", "family": "mocap_hand", "native_id": "grasp validation of one object", "scene_note": "DexGraspNet: dexterous grasps validated in Isaac Gym (licence-gated). A mocap gripper lifts one object instead of a Shadow hand.",
     "instructions": ["Grasp the object and lift it to the goal."], "robot_name": "a mocap-welded parallel gripper (ours)", "robot_note": "ours: the benchmark's hand is a Shadow hand",
     "native_robot": {"controller": "a static grasp pose, then shaken under gravity", "ours": "mocap position deltas and one finger target"},
     "objects": [m.obj("object", "box", [0.02, 0.02, 0.02], 1.34, 0.75, 0.1, z=0.42)], "sites": m.goal("goal", 1.34, 0.75, 0.6),
     "variables": [{"target": "body:object/pos.xy", "uniform": {"lo": [1.32, 0.73], "hi": [1.36, 0.77]}}],
     "success": m.near("body:object", "site:goal", 0.05), "reward": [m.closer("body:object", "site:goal", 0.3)], "metric": "success_rate", "horizon": 100,
     "form": "ours: lifting to the goal stands in for surviving the six gravity directions", "leaves": "the Shadow hand, the 5,355 objects and the grasp synthesis, which is the benchmark",
     "native": {"success": U}, "not_in": []},
    # -- navigation and household
    m.nav("embodiedbench", "EB-Navigation, one episode", "EmbodiedBench EB-Navigation: walk to a named object in an AI2-THOR room.", "Go to the sofa.", "body:sofa", 1.2,
          "ours: ending within 1.2 m of the sofa", "EB-ALFRED, EB-Habitat and EB-Manipulation, the language model in the loop and the images", []),
    m.nav("holodeck-generator", "one generated house, go to the bed", "Holodeck: a language model writes AI2-THOR houses; one walled floor of ours stands in for a generated one.", "Go to the bed.", "body:bed", 1.5,
          "ours: ending within 1.5 m of the bed", "the house generation, which is the benchmark, and the Objaverse assets", []),
    m.nav("partnr", "one rearrangement step: reach the table", "PARTNR: two agents plan household rearrangement in Habitat 3.0; one agent reaching the table stands in.", "Go to the table.", "body:table", 1.0,
          "ours: ending within 1 m of the table", "the second agent, the object moves, the planner and the 100,000 tasks", [{"atom": "the other agent and the object rearrangement"}]),
    m.nav("physcene", "reachability in one generated room", "PhyScene: a diffusion model generates rooms judged for physical plausibility; reaching the TV stand tests one room's reachability.", "Go to the TV stand.", "body:tv_stand", 1.2,
          "ours: reaching the TV stand stands in for the reachability score", "the scene generation and its collision and reachability scores", [{"atom": "object collision and reachability ratios of the generated layout"}]),
    m.nav("reverie", "REVERIE, one episode: find the remote object", "REVERIE: follow a short instruction to a remote object in Matterport3D. The navigation graph is not built.", "Go to the chair in the far corner.", "body:chair", 1.0,
          "ours: ending within 1 m of the chair stands in for the original's 3 m and the object grounding", "the Matterport3D scans, the navigation graph and the object grounding", [{"atom": "object grounding (RGS)"}]),
    m.nav("teach", "TfD, one episode: go to the table", "TEACh: dialogue-driven household tasks in AI2-THOR; one navigation step stands in.", "Go to the table.", "body:table", 1.0,
          "ours: ending within 1 m of the table", "the dialogue, the object interactions and the state-change success", [{"atom": "object state changes (sliced, cooked, toggled)"}]),
    # -- legged
    {"slug": "language-to-rewards", "family": "legged", "native_id": "quadruped: walk forward", "scene_note": "Language to Rewards: a language model writes reward terms for MuJoCo MPC; a Go1 walks forward instead of Barkour.",
     "instructions": ["Walk forward at half a metre per second."], "native_robot": {"controller": "MuJoCo MPC over the written reward", "model": "Barkour"},
     "reward": [{"atom": "velocity", "a": "body:trunk", "axis": "x", "tolerance": {"lo": 0.5, "hi": 0.5, "margin": 0.5}, "weight": 1.0}] + m.WALK, "terminate": m.FALLEN,
     "metric": "mean_return", "horizon": 1000, "form": "ours: forward speed near 0.5 m/s with upright, spin and effort terms",
     "leaves": "the written reward, the MPC planner and the manipulator tasks", "native": {"reward": "written by the language model per instruction"}, "not_in": []},
    {"slug": "omni-epic", "family": "legged", "native_id": "one generated task: cross the gap", "scene_note": "OMNI-EPIC: a language model writes tasks as PyBullet code; three blocks of ours stand in for one generated course.",
     "instructions": ["Cross the blocks to the far end."], "native_robot": {"controller": "joint torques in the generated environment", "model": "a generic quadruped"},
     "static": "".join(f'    <body name="block_{i}" pos="{2.0 + 1.5 * i} 0 0.05"><geom type="box" size="0.5 1.5 0.05" rgba="0.5 0.5 0.55 1"/></body>\n' for i in range(3)) +
               '    <site name="course_end" pos="6.5 0 0.3" size="0.2" rgba="0 1 0 0.3"/>\n',
     "object_rows": [{"name": f"block_{i}", "body": f"block_{i}", "category": "block", "role": "fixture", "made_by": "carried", "licence": "ours"} for i in range(3)],
     "success": m.near("body:trunk", "site:course_end", 0.5, xy=True), "reward": [m.closer("body:trunk", "site:course_end", 7.0, xy=True)] + m.WALK, "terminate": m.FALLEN,
     "metric": "success_rate", "horizon": 1000, "form": "ours: reaching the course end", "leaves": "the task generation and its success code, which is the benchmark",
     "native": {"success": "the generated task's own success function"}, "not_in": []},
    # -- driving
    drive("alpasim", "one closed-loop drive", "AlpaSim: closed-loop driving in neural reconstructions (NVIDIA microservices); a flat road of ours stands in.", "Drive to the end of the road.",
          (40.0, 0.0), 3.0, "the neural reconstruction, the sensor rendering and the microservices", {"success": U}, ROUTE, obstacles=[(20.0, 4.0)]),
    drive("bench2drive", "one CARLA route with a parked car", "Bench2Drive: 220 short CARLA routes; one route around a parked car stands in.", "Drive past the parked car to the goal.",
          (45.0, 0.0), 3.0, "the CARLA towns, the 44 scenarios and the driving score", {"success": U, "metric": "driving score and success rate"}, ROUTE, obstacles=[(22.0, 0.0)]),
    drive("commonroad", "one scenario: reach the goal region", "CommonRoad: XML scenarios with a goal region and vehicle models; one scenario of ours.", "Reach the goal region.",
          (35.0, 5.0), 2.5, "the scenario XML, the recorded traffic and the vehicle models", {"success": "the planned trajectory ends in the goal region (unverified)"}, ROUTE),
    drive("hugsim", "one closed-loop drive", "HUGSIM: closed-loop driving in Gaussian-splat scenes; a flat road of ours stands in.", "Drive to the goal without hitting the car ahead.",
          (40.0, 0.0), 3.0, "the splat scenes and the HD-Score", {"success": U}, ROUTE, obstacles=[(18.0, -3.0)]),
    drive("neuroncap", "one safety-critical scenario: a stopped car", "NeuroNCAP: safety-critical scenarios in NeRF renderings of nuScenes; a stopped car on a flat road stands in.", "Avoid the stopped car and reach the goal.",
          (40.0, 0.0), 3.0, "the NeRF rendering and the collision score", {"success": U}, ROUTE, obstacles=[(20.0, 0.0)]),
    drive("waymax", "one Womd scenario: reach the logged end point", "Waymax: data-driven driving on the Waymo Open Motion Dataset (non-commercial); a flat road of ours stands in.", "Reach the end point.",
          (40.0, 3.0), 2.0, "the logged and reactive agents, the dataset and its metrics", {"success": U}, ROUTE),
]


def _table_with_keys(spec: dict) -> dict:
    built = m.FAMILIES["table"](spec)
    built["keys"] += spec.get("keys_extra", [])
    return built


m.FAMILIES["table_x"] = _table_with_keys
for _spec in m.SPECS:
    if _spec["family"] == "table" and _spec.get("keys_extra"):
        _spec["family"] = "table_x"

if __name__ == "__main__":
    sys.exit(m.main(sys.argv[1:]))
