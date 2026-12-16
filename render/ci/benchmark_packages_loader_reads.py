"""Example packages for the benchmarks the loader's one form could not hold until it read body sets, replayed actors
and one placement (``worker/rbenv.py``): six deformable benchmarks (a flexcomp cloth or a cup of particles is the set
``set:<prefix>``, scored by ``spread``, ``share_in`` and its mean position), three log-replay driving benchmarks (other
vehicles are mocap bodies replayed by ``reset.json`` ``tracks``) and PHYRE (controller ``place_once``).

Usage: python ci/benchmark_packages_loader_reads.py [slug ...]   (writes, seals, lints, loads and steps each package)

Every fact here comes from the catalogue row or from memory and is marked unverified or ours in the package; nothing
of a benchmark's own code, logs or assets is copied: the cloths, particles, tracks and puzzle are ours."""
from __future__ import annotations

import importlib
import json
import sys

import benchmark_packages_more as more

m = more.m
TOP = m.TOP
SCRIPT = "`ci/benchmark_packages_loader_reads.py`"


def cloth(name, x, y, n=5, spacing=0.04):
    """A square cloth of n by n vertices (MuJoCo flexcomp); its vertices are the set ``set:<name>``."""
    return (f'    <flexcomp name="{name}" type="grid" count="{n} {n} 1" spacing="{spacing} {spacing} {spacing}" pos="{x} {y} {TOP + 0.01:.3f}" '
            f'radius="0.004" dim="2" mass="0.05" rgba="0.2 0.4 0.8 1"><edge equality="true"/><contact selfcollide="none"/></flexcomp>\n')


def particles(name, cells, radius=0.012, rgba="0.3 0.6 0.9 1"):
    """Small free spheres named <name>_0, <name>_1, ...: a particle set standing in for an MPM or PBD material."""
    return "".join(f'    <body name="{name}_{i}" pos="{x:.3f} {y:.3f} {z:.3f}"><freejoint/><geom type="sphere" size="{radius}" mass="0.002" '
                   f'rgba="{rgba}"/></body>\n' for i, (x, y, z) in enumerate(cells))


def grid(x0, y0, nx, ny, step, layers=1, radius=0.012):
    return [(x0 + i * step, y0 + j * step, TOP + radius + k * 2 * radius) for k in range(layers) for i in range(nx) for j in range(ny)]


def box_site(name, x, y, sx, sy, z=TOP + 0.05, sz=0.05, rgba="0 1 0 0.3"):
    return f'    <site name="{name}" type="box" pos="{x} {y} {z}" size="{sx} {sy} {sz}" rgba="{rgba}"/>\n'


def set_key(name):
    return {"name": f"{name}_set", "read": f"set:{name}/pos+spread", "dim": 6}


def table(slug, native_id, note, instructions, success, leaves, sites, keys, reward=None, native=None, **extra):
    spec = m.tabletop(slug, native_id, note, instructions, success, leaves, sites=sites,
                      native=native or {}, reward=reward, **extra)
    spec["extra_keys"] = keys
    return spec


def agent(name, x, y):
    return (f'    <body name="{name}" mocap="true" pos="{x} {y} 0.75"><geom name="{name}_box" type="box" size="2.3 0.9 0.7" '
            'rgba="0.3 0.3 0.9 1"/></body>\n')


def leg(x0, y0, x1, y1, seconds, hz=2):
    """[x, y, yaw] points ``hz`` apart along a straight leg of ``seconds``."""
    import math  # noqa: PLC0415
    steps = int(seconds * hz)
    yaw = math.atan2(y1 - y0, x1 - x0)
    return [[round(x0 + (x1 - x0) * k / steps, 3), round(y0 + (y1 - y0) * k / steps, 3), round(yaw, 4)] for k in range(steps + 1)]


def drive(slug, native_id, note, goal, agents, horizon, native, leaves, instructions):
    """The car family, with other vehicles as mocap bodies replayed through ``tracks`` and a collision ending the episode."""
    contact = [{"atom": "contact", "a": "body:car", "b": f"body:{name}"} for name in agents]
    return {"slug": slug, "family": "car", "native_id": native_id, "scene_note": note, "instructions": instructions,
            "goal": goal, "static": "".join(agent(name, *track[0][:2]) for name, track in agents.items()),
            "robot_note": "a rigid car of ours driven by throttle and steering; the benchmark's ego planner outputs a trajectory",
            "native_robot": {"controller": "a planned trajectory (poses over the next seconds) tracked by the simulator", "ours": "throttle and steering, 2-D"},
            "variables": [{"target": "body:car/yaw", "uniform": {"lo": [-0.05], "hi": [0.05]}}],
            "success": {"and": [{"atom": "in", "a": "body:car", "region": "goal"}]},
            "reward": [m.closer("body:car", "site:goal", 40.0, xy=True)], "terminate": {"or": contact} if len(contact) > 1 else contact[0],
            "metric": "success_rate", "horizon": horizon, "form": None, "leaves": leaves, "native": native,
            "not_in": [{"cameras": "the benchmark's cameras and lidar; the form holds no camera read"}],
            "tracks": [{"body": f"body:{name}", "hz": 2, "points": track} for name, track in agents.items()],
            "extra_keys": [{"name": f"{name}_pos", "read": f"body:{name}/pos.xy", "dim": 2} for name in agents]}


def place(spec: dict) -> dict:
    """PHYRE's world in the vertical x-z plane: balls on slide x, slide z and hinge y joints, a static ledge and a target basket."""
    def ball(name, x, z, r, rgba):
        return (f'    <body name="{name}" pos="{x} 0 {z}"><joint name="{name}_x" type="slide" axis="1 0 0"/><joint name="{name}_z" type="slide" '
                f'axis="0 0 1"/><joint name="{name}_spin" type="hinge" axis="0 1 0"/><geom name="{name}_g" type="sphere" size="{r}" mass="0.1" '
                f'rgba="{rgba}" friction="0.5 0.005 0.0001"/></body>\n')
    scene = (f'<!-- {spec["scene_note"]} Generated by ci/benchmark_packages_loader_reads.py: a two-dimensional puzzle of ours in the x-z plane. -->\n'
             f'<mujoco model="rb_{spec["slug"]}">\n  <compiler angle="radian"/>\n  <option timestep="0.005"/>\n  <worldbody>\n'
             '    <light pos="0 -3 3" dir="0 1 -1"/>\n    <camera name="side" pos="0 -4 1" xyaxes="1 0 0 0 0 1"/>\n'
             '    <geom name="floor" type="plane" size="3 3 0.1"/>\n'
             '    <geom name="ledge" type="box" pos="-0.3 0 0.6" size="0.3 0.1 0.02"/>\n'
             '    <body name="target" pos="0.25 0 0.02"><geom name="target_g" type="box" size="0.2 0.1 0.02" rgba="0.2 0.3 0.9 1"/>'
             '<geom name="target_l" type="box" pos="-0.2 0 0.06" size="0.01 0.1 0.06" rgba="0.2 0.3 0.9 1"/>'
             '<geom name="target_r" type="box" pos="0.2 0 0.06" size="0.01 0.1 0.06" rgba="0.2 0.3 0.9 1"/></body>\n'
             f'{ball("green", -0.06, 0.67, 0.05, "0.1 0.8 0.1 1")}{ball("red", 0, 0, 0.08, "0.9 0.1 0.1 1")}'
             '  </worldbody>\n</mujoco>\n')
    robot = {"robot": "the placed red ball (ours)", "notes": "PHYRE's one action places a red ball by x, y and radius; the radius is fixed here at 0.08 m",
             "actuators": [], "controller": {"type": "place_once", "targets": ["joint:red_x/qpos", "joint:red_z/qpos"]},
             "action": {"low": [-1.0, 0.3], "high": [1.0, 1.5]}, "base": "red", "native": spec["native_robot"]}
    keys = [{"name": "green_pos", "read": "body:green/pos", "dim": 3}, {"name": "red_pos", "read": "body:red/pos", "dim": 3},
            {"name": "target_pos", "read": "body:target/pos", "dim": 3}]
    return {"files": {"scene.xml": scene}, "robot": robot, "objects": [], "keys": keys,
            "variables": [{"target": "joint:green_x/qpos", "uniform": {"lo": [-0.02], "hi": [0.0]}}], "settle": 0, "hz": (200, 10),
            "cameras": ["side"]}


m.FAMILIES["place"] = place

CLOTH = "the cloth is a MuJoCo flexcomp of ours whose vertices are the set the predicate reads"
PARTICLES = "the material is a set of small free spheres of ours standing in for the solver's particles"
SPECS = [
    # -- deformables: a cloth or a particle set on the table
    table("dedo", "HangGarment (one DEDO task)",
          "DEDO: deformable objects in PyBullet (cloths, bags, ropes) hung, buttoned or dressed; one cloth and one hook stand for HangGarment.",
          ["Hang the cloth on the hook."],
          {"and": [m.near("set:cloth", "site:hook", 0.06), {"atom": "height", "a": "set:cloth", "gt": TOP + 0.15}]},
          "PyBullet's FEM soft bodies, the procedural garments and the other DEDO tasks",
          cloth("cloth", 0.05, 0.0) + '    <geom name="pole" type="cylinder" fromto="0.2 0.2 0.8 0.2 0.2 1.1" size="0.01"/>\n'
          '    <site name="hook" pos="0.2 0.17 1.08" size="0.015" rgba="1 0.5 0 1"/>\n', [set_key("cloth")],
          reward=[m.closer("set:cloth", "site:hook", 0.5)],
          native={"success": "the garment's hole is on the hook and the garment hangs (DEDO's per-task check)",
                  "threshold": "unverified: the cloth's centre within 0.06 m of the hook and 0.15 m above the table is ours; " + CLOTH}),
    table("dexgarmentlab", "Fold Tops (one DexGarmentLab task)",
          "DexGarmentLab: two dexterous hands fold, hang and wear garments in Isaac Sim; one square cloth stands for one garment folded in half.",
          ["Fold the garment in half."],
          {"and": [{"atom": "spread", "a": "set:garment", "axis": "y", "lt": 0.12}, {"atom": "height", "a": "set:garment", "lt": TOP + 0.08}]},
          "Isaac Sim (licence-gated), the ClothesNet garments (research terms), the dexterous hands and the other tasks",
          cloth("garment", 0.05, 0.0, n=6), [set_key("garment")],
          reward=[{"atom": "spread", "a": "set:garment", "axis": "y", "tolerance": {"lo": None, "hi": 0.12, "margin": 0.1}}],
          native={"success": "the garment's keypoints reach the folded pose within the task's tolerance (unverified)",
                  "threshold": "unverified: the garment's extent across y under 0.12 m (from 0.2 m) is ours; " + CLOTH}),
    table("softgym", "ClothFold",
          "SoftGym: cloth, rope and liquid tasks in NVIDIA FleX; one square cloth stands for ClothFold.",
          ["Fold the cloth corner to corner."],
          m.near("body:cloth_0", "body:cloth_24", 0.04),
          "NVIDIA FleX (a closed binary), the rope and liquid tasks and the picker action",
          cloth("cloth", 0.05, 0.0), [set_key("cloth"), {"name": "corners", "read": "body:cloth_0/pos", "minus": "body:cloth_24/pos", "dim": 3}],
          reward=[m.closer("body:cloth_0", "body:cloth_24", 0.25)],
          native={"success": "the mean distance between the matched particles of the two halves (SoftGym's fold measure)",
                  "threshold": "unverified: two opposite corners within 0.04 m is ours; " + CLOTH}),
    table("plasticinelab", "Move",
          "PlasticineLab: elastoplastic dough in a differentiable MLS-MPM solver shaped by grippers and pins; one lump moved to a target stands for Move.",
          ["Move the dough onto the marked spot."],
          {"atom": "share_in", "a": "set:dough", "region": "target", "gt": 0.9},
          "the MLS-MPM solver and its gradients, the shape-matching (IoU) score and the other nine tasks",
          particles("dough", grid(0.0, -0.12, 3, 3, 0.025, layers=2)) + box_site("target", 0.1, 0.15, 0.06, 0.06), [set_key("dough")],
          reward=[m.closer("set:dough", "site:target", 0.4)],
          native={"success": "the dough's particles match the target shape (an IoU over the grid, unverified)",
                  "threshold": "unverified: nine tenths of the particles inside the target box is ours; " + PARTICLES}),
    table("fluidlab", "Gathering",
          "FluidLab: fluids in a differentiable MPM, PBD and stable-fluid engine (pouring, gathering, latte art); scattered drops gathered to one spot stand for Gathering.",
          ["Gather the floating drops into the corner."],
          {"atom": "share_in", "a": "set:drop", "region": "pile", "gt": 0.75},
          "the fluid engine and its gradients, the water and the other tasks",
          particles("drop", grid(-0.05, -0.15, 4, 4, 0.1)) + box_site("pile", 0.25, 0.25, 0.08, 0.08), [set_key("drop")],
          reward=[{"atom": "share_in", "a": "set:drop", "region": "pile", "tolerance": {"lo": 0.75, "hi": None, "margin": 0.75}}],
          native={"success": "the share of target particles in the goal region (unverified)",
                  "threshold": "unverified: three quarters of the drops inside the corner box is ours; " + PARTICLES}),
    table("lapgym", "TissueManipulation (one LapGym task)",
          "LapGym: laparoscopic tasks on FEM tissue in SOFA; one tissue flap lifted toward a mark stands for TissueManipulation.",
          ["Lift the tissue toward the marked point."],
          {"and": [{"atom": "height", "a": "set:tissue", "gt": TOP + 0.04}, m.near("set:tissue", "site:mark", 0.05)]},
          "SOFA's FEM tissue, the laparoscopic instruments and the other LapGym tasks",
          cloth("tissue", 0.05, 0.0, spacing=0.03) + '    <site name="mark" pos="0.05 0.0 0.9" size="0.01" rgba="1 0 0 1"/>\n', [set_key("tissue")],
          reward=[m.closer("set:tissue", "site:mark", 0.3)], arm="psm", psm_licence="unstated (LapGym's own instrument models)",
          native_robot={"controller": "instrument tip motion (pivot about the trocar)", "ours": "joint position targets"},
          native={"success": "the tissue's tracked point reaches the target within the task's tolerance (unverified)",
                  "threshold": "unverified: the tissue's centre 0.04 m up and within 0.05 m of the mark is ours; " + CLOTH}),
    # -- log-replay driving: other vehicles replayed by tracks
    drive("navsim", "navtest (one scene)",
          "NAVSIM: a planner scored on logged nuPlan scenes with a non-reactive 4 s rollout (PDM score); one lead vehicle and one in the next lane stand for one scene.",
          (14.0, 0.0), {"agent_1": leg(12, 0, 30, 0, 4), "agent_2": leg(-10, 3.5, 14, 3.5, 4)}, 20,
          {"success": "PDM score: no collision, drivable area, progress, time to collision and comfort (unverified)",
           "threshold": "unverified: reaching the goal box in 4 s without touching a vehicle is ours"},
          "the nuPlan logs, maps and sensors (CC BY-NC-SA), the PDM score's sub-metrics and the lane graph; the tracks are ours",
          ["Drive forward behind the lead car without touching anyone."]),
    drive("nuplan", "closed-loop non-reactive (one scenario)",
          "nuPlan: closed-loop planning against logged agents on city maps (CLS score); one oncoming and one crossing vehicle stand for one scenario.",
          (40.0, 0.0), {"agent_1": leg(60, 3.5, 0, 3.5, 15), "agent_2": leg(25, -20, 25, 20, 15)}, 75,
          {"success": "the closed-loop score (no collision, drivable area, direction, progress, comfort; unverified)",
           "threshold": "unverified: reaching the goal box without touching a vehicle in 15 s is ours"},
          "the nuPlan logs and maps (CC BY-NC-SA), the reactive agents and the score's sub-metrics; the tracks are ours",
          ["Drive to the goal ahead; yield to the crossing car."]),
    drive("scenarionet", "one converted scenario (MetaDrive)",
          "ScenarioNet: real-world scenarios from Waymo, nuPlan, nuScenes and Argoverse replayed in MetaDrive; two replayed vehicles stand for one scenario.",
          (30.0, 0.0), {"agent_1": leg(8, 0, 40, 0, 10), "agent_2": leg(35, -3.5, -5, -3.5, 10)}, 50,
          {"success": "route completion without crash or leaving the road (MetaDrive's scenario env, unverified)",
           "threshold": "unverified: reaching the goal box without touching a vehicle in 10 s is ours"},
          "the converted datasets (each under its own licence), MetaDrive's road network and sensors; the tracks are ours",
          ["Follow the lead car to the goal."]),
    # -- one placement
    {"slug": "phyre", "family": "place", "native_id": "ball tier, one task template",
     "scene_note": "PHYRE: 2-D physics puzzles solved by placing one red ball before the world runs; a green ball on a ledge and a blue basket stand for one ball-tier task.",
     "instructions": ["Place the red ball so that the green ball ends up touching the blue basket."],
     "success": {"held": {"steps": 30, "of": {"atom": "contact", "a": "body:green", "b": "body:target"}}},
     "leaves": "Box2D, the task templates and their variations, the radius of the placed ball and the AUCCESS score over attempts",
     "native_robot": {"controller": "one action: x, y and radius of a red ball, placed once", "ours": "x and z of a red ball of fixed radius, placed once"},
     "metric": "success_rate", "horizon": 100, "form": None, "not_in": [], "reward": None,
     "native": {"success": "the green ball touches the blue object for at least 3 s of simulated time (PHYRE's rule, from memory)",
                "threshold": "unverified: 30 control steps at 10 Hz is 3 s; the puzzle itself is ours"}},
]


def amend(root, spec) -> None:
    """Adds what the templates do not write (extra keys, tracks), then seals and freezes the episodes again."""
    import numpy as np  # noqa: PLC0415
    import rbenv  # noqa: PLC0415
    robot_env = importlib.import_module(m.ROOT.name + ".robot_env")
    observe = json.loads((root / "env/observe.json").read_text())
    observe["keys"] += spec.get("extra_keys", [])
    (root / "env/observe.json").write_text(m.dump(observe))
    if spec.get("tracks"):
        reset = json.loads((root / "env/reset.json").read_text())
        reset["tracks"] = spec["tracks"]
        (root / "env/reset.json").write_text(m.dump(reset))
    env = json.loads((root / "env/env.json").read_text())
    env["files"] = {}
    (root / "env/env.json").write_text(m.dump(env))
    env["files"] = robot_env.seal(robot_env.read_dir(root))
    (root / "env/env.json").write_text(m.dump(env))
    count = json.loads((root / "env/reset.json").read_text())["frozen"]["count"]
    frozen = rbenv.episodes(root, count, 0)
    (root / "hidden/episodes.json").write_text(json.dumps({name: np.asarray(rows).round(6).tolist() for name, rows in frozen.items()}) + "\n")
    readme = root / "README.md"
    readme.write_text(readme.read_text().replace("`ci/benchmark_packages_make.py`", SCRIPT, 1))


def main(argv: list[str]) -> int:
    bad = 0
    for spec in SPECS:
        if argv and spec["slug"] not in argv:
            continue
        try:
            root = m.build(spec)
            amend(root, spec)
            line = m.check(root)
        except Exception as error:  # noqa: BLE001 - one package's fault must not hide the others'
            line = f"FAULT {type(error).__name__}: {str(error)[:260]}"
        bad += not line.startswith("ok")
        print(f"{spec['slug']}: {line}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
