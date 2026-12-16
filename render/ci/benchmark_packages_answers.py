"""Example packages in the answer form (``robot_env.is_answer``): benchmarks that score an answer, not a control loop.
Each gives a prompt and small inputs written out as numbers or text, names the benchmark's own data by reference, and
scores a produced answer (a point set, a pose, an image or a scene) with the benchmark's published metric
(``robot_env.ANSWER_METRICS``). ``hidden/sample.json`` holds one oracle answer that passes and one wrong answer that fails.

Usage: python ci/benchmark_packages_answers.py [slug ...]   (writes, seals, lints and scores each package)

Every shape, pose, image and scene here is ours, made by the functions below; nothing of a benchmark's code, models,
images or annotations is copied. Pass marks are ours (the suites report a mean, not a pass), and each package says so."""
from __future__ import annotations

import importlib
import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "skills/render-box-benchmark-environments/examples"
SCRIPT = "`ci/benchmark_packages_answers.py`"


def jitter(i, size=0.004):
    """A fixed small offset for point i (no random state, so the files are the same on every run)."""
    return size * math.sin(12.9898 * i + 78.233)


def box(sx, sy, sz, n=4, at=(0.0, 0.0, 0.0)):
    """Points on the six faces of an axis box with a corner at ``at``: an n by n grid on each face."""
    out = []
    for axis in range(3):
        a, b = [d for d in range(3) if d != axis]
        size = (sx, sy, sz)
        for side in (0.0, size[axis]):
            for i in range(n):
                for j in range(n):
                    p = [0.0, 0.0, 0.0]
                    p[axis], p[a], p[b] = side, size[a] * (i + 0.5) / n, size[b] * (j + 0.5) / n
                    out.append([round(p[k] + at[k], 4) for k in range(3)])
    return out


def cylinder(radius, height, rings=4, around=12):
    out = [[round(radius * math.cos(2 * math.pi * k / around), 4), round(radius * math.sin(2 * math.pi * k / around), 4),
            round(height * (r + 0.5) / rings, 4)] for r in range(rings) for k in range(around)]
    for z in (0.0, height):
        out += [[round(radius * 0.5 * math.cos(2 * math.pi * k / 6), 4), round(radius * 0.5 * math.sin(2 * math.pi * k / 6), 4), z]
                for k in range(6)]
    return out


def shaken(points, size=0.0005):
    return [[round(x + jitter(3 * i + k, size), 4) for k, x in enumerate(p)] for i, p in enumerate(points)][::-1]


def scaled(points, factor):
    return [[round(x * factor, 4) for x in p] for p in points]


def rot_z(degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return [[round(c, 6), round(-s, 6), 0.0], [round(s, 6), round(c, 6), 0.0], [0.0, 0.0, 1.0]]


def image(square_at, base=0.2, value=0.9, size=8, square=3, wobble=0.0):
    return [[round((value if square_at[0] <= r < square_at[0] + square and square_at[1] <= c < square_at[1] + square else base)
                   + jitter(r * size + c, wobble), 4) for c in range(size)] for r in range(size)]


def thing(category, lo, hi):
    return {"category": category, "min": lo, "max": hi}


CUBE = [[x, y, z] for x in (-0.05, 0.05) for y in (-0.05, 0.05) for z in (-0.05, 0.05)] + \
       [[0.0, y, z] for y in (-0.05, 0.05) for z in (-0.05, 0.05)] + [[x, 0.0, z] for x in (-0.05, 0.05) for z in (-0.05, 0.05)] + \
       [[x, y, 0.0] for x in (-0.05, 0.05) for y in (-0.05, 0.05)]
BRACKET = box(0.1, 0.04, 0.01) + box(0.01, 0.04, 0.06, at=(0.0, 0.0, 0.01))
#: A stepped block: a 0.12 x 0.08 x 0.02 m plate extruded from its sketch, and a 0.04 x 0.08 x 0.03 m step on its right end.
STEPPED = box(0.12, 0.08, 0.02) + box(0.04, 0.08, 0.03, at=(0.08, 0.0, 0.02))
CHAMFER = {"squared": False, "note": "mean nearest distance both ways, in metres (ours); the suites' own point count and scaling are unverified"}

SPECS = [
    {"slug": "cad-recode", "name": "CAD-Recode", "url": "https://github.com/filaPro/cad-recode",
     "licence": "code: no SPDX licence detected (NOASSERTION); data: CC BY-NC (not used, not copied)",
     "what": "a point cloud of a part in, a CadQuery program out, scored by Chamfer distance (also IoU and invalidity ratio)",
     "instructions": ["Write a CadQuery program whose solid matches the scanned part in inputs.point_cloud (metres)."],
     "answer": {"kind": "program", "language": "cadquery", "made_by": "cad.build", "produces": "points",
                "note": "cad.build runs the program; points are sampled on the built solid's faces"},
     "inputs": {"point_cloud": shaken(box(0.4, 0.3, 0.2, n=3), 0.004)},
     "metric": "chamfer", "params": CHAMFER, "reference": box(0.4, 0.3, 0.2), "pass_at": 0.002,
     "oracle": shaken(box(0.4, 0.3, 0.2)), "wrong": box(0.3, 0.3, 0.2),
     "leaves": "IoU, the invalidity ratio over a test set (an unreadable answer scores invalid here), and the DeepCAD, Fusion 360 and CC3D test sets."},
    {"slug": "text2cad", "name": "Text2CAD", "url": "https://github.com/SadilKhan/Text2CAD",
     "licence": "code: no SPDX licence detected (NOASSERTION); data: CC BY-NC-SA (not used, not copied)",
     "what": "a text prompt in, a parametric CAD sequence out, scored by Chamfer distance, invalidity ratio and primitive F1",
     "instructions": ["Model a solid cylinder 0.1 m in radius and 0.2 m tall, standing on its base at the origin."],
     "answer": {"kind": "program", "language": "cadquery", "made_by": "cad.build", "produces": "points",
                "note": "a sketch-and-extrude sequence written as a CadQuery program; points are sampled on the solid"},
     "inputs": {"units": "m"},
     "metric": "chamfer", "params": CHAMFER, "reference": cylinder(0.1, 0.2), "pass_at": 0.002,
     "oracle": shaken(cylinder(0.1, 0.2)), "wrong": cylinder(0.12, 0.2),
     "leaves": "primitive F1 over the sketch sequence, the invalidity ratio over a test set, and the DeepCAD-derived prompts."},
    {"slug": "cadagentbench", "name": "CADAgentBench", "url": None, "licence": "code and data licences not read; nothing used",
     "what": "an agent reconstructs a perturbed industrial part from its drawing; a part out of scale fails",
     "instructions": ["Build the L bracket in inputs.drawing: a 100 x 40 x 10 mm base and a 10 x 40 x 60 mm upright on its left end."],
     "answer": {"kind": "program", "language": "cadquery", "made_by": "cad.build", "produces": "points",
                "note": "points sampled on the built part, in metres"},
     "inputs": {"drawing": {"units": "mm", "base": [100, 40, 10], "upright": [10, 40, 60], "upright_at": "left end, on top of the base"}},
     "metric": "chamfer", "params": CHAMFER, "reference": BRACKET, "pass_at": 0.0006,
     "oracle": shaken(BRACKET, 0.0001), "wrong": scaled(BRACKET, 1.02),
     "leaves": "the real parts and standards, the agent's tool budget and the suite's own match measure; this pass mark fails a part 2% out of scale."},
    {"slug": "fusion360-gallery", "name": "Fusion 360 Gallery (reconstruction)", "url": "https://github.com/AutodeskAILab/Fusion360GalleryDataset",
     "licence": "code: no SPDX licence detected (NOASSERTION); data: Autodesk non-commercial research licence (not used, not copied); the gym needs Autodesk Fusion (not used)",
     "what": "rebuild a target solid by sketch and extrude steps, scored by how closely the result matches the target (the gym's IoU)",
     "instructions": ["Rebuild the target solid in inputs.target_points with sketch-and-extrude steps only: sketch a profile on a plane, "
                      "extrude it, and repeat (metres)."],
     "answer": {"kind": "program", "language": "build123d", "made_by": "cad.build", "produces": "points",
                "note": "the open kernel stands in for Fusion 360: cad.build runs the sketch-and-extrude program and points are sampled on the solid"},
     "inputs": {"target_points": shaken(STEPPED, 0.0005), "steps": "sketch and extrude only (no fillet, chamfer or boolean other than the extrude's join)"},
     "metric": "chamfer", "params": CHAMFER, "reference": STEPPED, "pass_at": 0.002,
     "oracle": shaken(STEPPED), "wrong": box(0.12, 0.08, 0.05),
     "leaves": "the gym's IoU over the solid, the human design sequences (8,625) and assemblies (8,251) under their non-commercial licence, "
               "and Fusion 360 itself; the target here is ours, made anew."},
    {"slug": "cadbench", "name": "CADBench (BlenderLLM)", "url": "https://github.com/FreedomIntelligence/BlenderLLM",
     "licence": "code: Apache-2.0; instructions: dataset on Hugging Face (not used, not copied)",
     "what": "an instruction in, a Blender Python script out that builds the object; the suite grades attributes, spatial relations and "
             "instruction following with a vision-language model on renders",
     "instructions": ["Write a Blender Python script that builds a small table: one rectangular top 0.8 x 0.5 m, 0.04 m thick, at 0.7 m, "
                      "standing on four legs; name each part top or leg."],
     "answer": {"kind": "program", "language": "blender-python", "made_by": "blender.render", "produces": "scene",
                "note": "the script runs in Blender; the scene is each mesh object's name as category and its world axis box in metres"},
     "inputs": {"units": "m", "categories": ["top", "leg"]},
     "metric": "scene_checks", "params": {"overlap_tolerance": 0.005,
                                          "note": "the checkable part of the criteria (count and collision), ours; the suite's own grading is a vision model's"},
     "reference": {"counts": {"top": 1, "leg": 4}}, "pass_at": 1.0,
     "oracle": {"objects": [thing("top", [0.0, 0.0, 0.7], [0.8, 0.5, 0.74])] +
                [thing("leg", [x, y, 0.0], [x + 0.05, y + 0.05, 0.7]) for x in (0.02, 0.73) for y in (0.02, 0.43)]},
     "wrong": {"objects": [thing("top", [0.0, 0.0, 0.7], [0.8, 0.5, 0.74])] +
               [thing("leg", [x, y, 0.0], [x + 0.05, y + 0.05, 0.72]) for x in (0.02, 0.73) for y in (0.02, 0.43)][:3]},
     "leaves": "the vision-language judge and its graded criteria on attributes, spatial relations and instruction following (a model the "
               "package does not carry), and the 700 instructions; only object count and collision are scored here."},
    {"slug": "bop", "name": "BOP", "url": "https://github.com/thodan/bop_toolkit",
     "licence": "toolkit: MIT; datasets: each under its own terms (not used, not copied)",
     "what": "6D pose of a known object from an image, scored by average recall of VSD, MSSD and MSPD (bop_toolkit_lib/pose_error.py)",
     "instructions": ["Estimate the pose (R, t in metres, camera frame) of the object whose model is inputs.model_points in the frame inputs.image refers to."],
     "answer": {"kind": "pose", "note": "{R: 3x3 rotation, t: 3}"},
     "inputs": {"model_points": CUBE, "K": [[572.4, 0.0, 325.3], [0.0, 573.6, 242.0], [0.0, 0.0, 1.0]],
                "image": "an RGB-D frame of a BOP test scene, fetched from the dataset by reference"},
     "metric": "bop_ar", "params": {"model_input": "model_points", "diameter": 0.1732,
                                     "K": [[572.4, 0.0, 325.3], [0.0, 573.6, 242.0], [0.0, 0.0, 1.0]], "image_width": 640,
                                     "mssd_fractions": [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5],
                                     "mspd_pixels": [5, 10, 15, 20, 25, 30, 35, 40, 45, 50], "symmetries": [],
                                     "note": "thresholds as the BOP challenge states them (unverified); VSD needs a depth render and is left out"},
     "reference": {"R": rot_z(30), "t": [0.02, -0.01, 0.6]}, "pass_at": 0.7,
     "oracle": {"R": rot_z(31), "t": [0.021, -0.01, 0.602]}, "wrong": {"R": rot_z(30), "t": [0.07, -0.01, 0.6]},
     "leaves": "VSD (it needs the depth image and a render of the model), the datasets' frames and models, and recall over many instances."},
    {"slug": "blendergym", "name": "BlenderGym", "url": "https://github.com/richard-guyunqi/BlenderGym-Open",
     "licence": "code: none stated (not used); scenes: Infinigen-made (not used, not copied)",
     "what": "edit a start scene's Blender program until its render matches a goal render, scored by photometric and CLIP distance",
     "instructions": ["Edit the start scene so that its render matches inputs.goal_image: move the bright square."],
     "answer": {"kind": "program", "language": "blender-python", "made_by": "blender.render", "produces": "image",
                "note": "the edited program is rendered to an 8 by 8 grey image with values 0 to 1"},
     "inputs": {"start_scene": {"background": 0.2, "square": {"value": 0.9, "size": 3, "row": 4, "column": 4}},
                "goal_image": image((2, 2))},
     "metric": "photometric_loss", "params": {"scale": 1.0, "note": "mean squared pixel difference (our reading; unverified)"},
     "reference_input": "goal_image", "pass_at": 0.01,
     "oracle": image((2, 2), wobble=0.01), "wrong": image((4, 4)),
     "leaves": "CLIP distance (it needs a vision model), the 245 Infinigen scenes and the five task types."},
    {"slug": "sceneeval", "name": "SceneEval", "url": "https://github.com/3dlg-hcvc/SceneEval",
     "licence": "code and annotations: MIT; scene assets under their own terms (not used, not copied)",
     "what": "score a text-to-scene result on object count, attributes, relations, collision, support, navigability and accessibility",
     "instructions": ["Lay out a bedroom with one bed, two nightstands and one lamp."],
     "answer": {"kind": "scene", "note": "{objects: [{category, min, max}]}: axis boxes in metres"},
     "inputs": {"room": {"min": [0, 0, 0], "max": [4, 3, 2.6]}},
     "metric": "scene_checks", "params": {"overlap_tolerance": 0.01, "note": "object count and collision of configs/metrics.yaml, by our reading"},
     "reference": {"counts": {"bed": 1, "nightstand": 2, "lamp": 1}}, "pass_at": 1.0,
     "oracle": {"objects": [thing("bed", [1.0, 0.0, 0.0], [2.6, 2.0, 0.6]), thing("nightstand", [0.5, 0.0, 0.0], [0.95, 0.45, 0.55]),
                            thing("nightstand", [2.65, 0.0, 0.0], [3.1, 0.45, 0.55]), thing("lamp", [0.6, 0.1, 0.55], [0.85, 0.35, 1.0])]},
     "wrong": {"objects": [thing("bed", [1.0, 0.0, 0.0], [2.6, 2.0, 0.6]), thing("nightstand", [0.5, 0.0, 0.0], [0.95, 0.45, 0.55]),
                           thing("lamp", [1.2, 0.5, 0.3], [1.4, 0.7, 0.9])]},
     "leaves": "attributes, relations, support, navigability and accessibility (they need the assets and a renderer), and the 500 annotated descriptions."},
]


def readme(spec):
    source = f"Source: {spec['url']} ({spec['licence']})." if spec["url"] else f"Source: none read ({spec['licence']})."
    answer = spec["answer"]
    run = (f"`{answer['made_by']}` runs the {answer['language']} answer and gives the produced {answer['produces']}" if answer["kind"] == "program"
           else f"the answer is the {answer['kind']} itself")
    return f"""# Example: {spec['name']} as a Render Box answer package

{source}
Generated by {SCRIPT}. The answer form: {spec['what']}. No model was run, and nothing of the benchmark's own code, models or data is
copied: the shapes, poses, images and scenes are ours, and the pass mark is ours (the suite reports a mean).

## What it holds

`env/task.json` (the prompt and the answer it wants), `env/inputs.json` (small inputs written out, and the benchmark's data by
reference), `hidden/score.json` (metric `{spec['metric']}`, its reference and the pass mark) and `hidden/sample.json` (an oracle that
passes and a wrong answer that fails).

## Calls, in order

1. `world_create` with the files of `env/` and `hidden/`.
2. `render env lint <folder>` (it also scores the sample's two answers), then `render env seal <folder>` after any edit.
3. The agent answers; {run}.
4. `render env score <folder> --answer produced.json` prints `{{metric, value, pass, parts}}`; without `--answer` it scores the oracle.

## Leaves out

{spec['leaves']}
"""


def write(spec, robot_env):
    root = EXAMPLES / spec["slug"]
    for top in ("env", "hidden"):
        (root / top).mkdir(parents=True, exist_ok=True)

    def put(path, doc):
        (root / path).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")

    put("env/task.json", {"instructions": spec["instructions"], "goal": {}, "answer": spec["answer"]})
    refs = [{"name": spec["name"], "url": spec["url"], "licence": spec["licence"]}] if spec["url"] else []
    put("env/inputs.json", {"inputs": spec["inputs"], "refs": refs})
    score = {"kind": robot_env.ANSWER_KIND, "metric": spec["metric"], "params": spec["params"], "pass_at": spec["pass_at"],
             "pass_mark": "ours"}
    score.update({"reference_input": spec["reference_input"]} if "reference_input" in spec else {"reference": spec["reference"]})
    put("hidden/score.json", score)
    put("hidden/sample.json", {"oracle": spec["oracle"], "wrong": spec["wrong"]})
    env = {"kind": robot_env.KIND, "id": spec["slug"] + "-example", "engine": {"name": robot_env.ANSWER},
           "benchmark": spec["slug"], "files": {}}
    put("env/env.json", env)
    env["files"] = robot_env.seal(robot_env.read_dir(root))
    put("env/env.json", env)
    (root / "README.md").write_text(readme(spec))
    files = robot_env.read_dir(root)
    sample = json.loads(files["hidden/sample.json"])
    return (robot_env.lint(files), robot_env.score_answer(files, sample["oracle"]), robot_env.score_answer(files, sample["wrong"]))


def _robot_env():
    """robot_env.py read by its path in this folder (it imports nothing of the engine), so nothing above it is put on
    sys.path."""
    spec = importlib.util.spec_from_file_location("robot_env", ROOT / "robot_env.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("robot_env", module)
    spec.loader.exec_module(module)
    return module


def main(argv):
    robot_env = _robot_env()
    bad = 0
    for spec in SPECS:
        if argv and spec["slug"] not in argv:
            continue
        faults, oracle, wrong = write(spec, robot_env)
        bad += bool(faults) or not oracle["pass"] or wrong["pass"]
        print(spec["slug"], "ok" if not faults else faults, "oracle", oracle["value"], "wrong", wrong["value"])
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
