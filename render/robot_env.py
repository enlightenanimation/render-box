"""A robot environment as files: ``render.robot_env.v1``, the package one world version holds under ``env/`` and
``hidden/``, and ``render env lint``, which checks one before anything loads it.

A robot benchmark's environment is a scene, a robot and its controller, how an episode is reset, what the policy
observes, the task's words, and what counts as success. Suites write those as a Python class each. Here they are
data, so one runtime can load any of them and an exporter can write a suite's own form from the same files::

    env/env.json        render.robot_env.v1: id, units (m, kg, s), sim_hz, control_hz, horizon, the engine pin, and
                        files: the sha256 of every other file under env/
    env/scene.xml       MJCF; <include> reaches other files under env/ only
    env/objects.json    objects: body, category, role (fixture | object), made_by (cad.build | blender | real2sim |
                        carried), licence, and where they apply mass, friction, joints with ranges, an articulation
                        (joint, open_below or closed_above) and regions (each a site of scene.xml)
    env/robot.json      robot, base (a body), end_effector (a site), actuators, controller {type}, action {low, high}
    env/task.json       instructions (the phrasings a policy may be given), goal (what it may see)
    env/reset.json      render.reset.v1: fixed {target: value}, variables [{target, uniform | normal | choice, on,
                        yaw}], reject [atoms], settle_steps, frozen {count, seed}
    env/observe.json    keys [{name, read, dim, privileged}], stack, pad_to, cameras [{name, width, height, modes}]
    hidden/success.json render.predicate.v1: success (and | or | not | held over atoms) or reward terms
    hidden/eval.json    episodes, metric (success_rate | mean_return | spl), seeds
    hidden/episodes.npz the frozen episode list: states [episodes, n]

A **target** names what a reset sets: ``body:<name>/pos``, ``/pos.xy``, ``/pos.z``, ``/quat`` or ``/yaw``;
``site:<name>/pos`` or ``/pos.xy``; ``joint:<name>/qpos``. A **read** names what an observation key holds:
``joint:<name>/qpos`` or ``/qvel``, ``body:<name>/pos`` or ``/quat``, ``site:<name>/pos``, ``actuator:<name>/ctrl``,
``sensor:<name>/value``, ``set:<prefix>/pos``, ``/points`` or ``/spread``. A **set** ``set:<prefix>`` is the bodies
``<prefix>_0``, ``<prefix>_1``, ... and stands wherever a body or site may. ``reset.json`` ``tracks`` replay mocap bodies;
controller ``place_once`` writes its action into ``controller.targets`` once, on an episode's first step.
A predicate **atom** is one of ``ATOMS``; its ``a`` and ``b`` are ``body:<name>`` or ``site:<name>``, its ``region``
a site, its ``joint`` a joint.

``lint(files)`` takes the package's files by path and answers every fault by its rule (``RULES``): a missing or
malformed file, a hash that is not the file's, a name the scene does not hold, a predicate that is not the
vocabulary's, an episode list that is not the one ``eval.json`` counts, and a visible file that carries or names a
hidden one. It reads the scene as XML and the episode list as a zip of ``.npy`` headers, so it needs no simulator:
it proves the files agree with each other, not that the physics behaves. ``seal(files)`` writes ``env.json``'s
``files`` table for an author. Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
import math
import re
import sys
import zipfile
from pathlib import Path
from typing import Any, Mapping, Sequence, TextIO
from xml.etree import ElementTree

KIND = "render.robot_env.v1"
RESET_KIND = "render.reset.v1"
PREDICATE_KIND = "render.predicate.v1"
ENV, HIDDEN = "env/", "hidden/"
ENV_FILE, SCENE = "env/env.json", "env/scene.xml"
REQUIRED = (ENV_FILE, SCENE, "env/objects.json", "env/robot.json", "env/task.json", "env/reset.json",
            "env/observe.json", "hidden/success.json", "hidden/eval.json")
EPISODES = "hidden/episodes.npz"
#: The same columns as JSON lists of numbers, for a package that carries no binary file (the examples).
EPISODES_TEXT = "hidden/episodes.json"
ENGINES = {"mujoco"}
ROLES = ("fixture", "object")
MADE_BY = ("cad.build", "blender", "real2sim", "carried")
CONTROLLERS = ("joint_position", "joint_velocity", "torque", "osc_pose", "ik_pose", "mocap_weld", "place_once")
METRICS = ("success_rate", "mean_return", "spl")
CAMERA_MODES = ("rgb", "depth", "segmentation")
TARGET_FIELDS = {"body": ("pos", "pos.xy", "pos.z", "quat", "yaw"), "site": ("pos", "pos.xy"), "joint": ("qpos", "qvel")}
READ_FIELDS = {"joint": ("qpos", "qvel"), "body": ("pos", "pos.xy", "pos.z", "quat", "up", "linvel", "angvel"),
               "site": ("pos", "pos.xy", "pos.z", "quat"), "actuator": ("ctrl", "force"),
               "sensor": ("value",), "set": ("pos", "points", "spread")}
#: Each atom: the keys that name things (and what kind each names) and the numbers it compares with.
ATOMS: dict[str, tuple[dict[str, str], tuple[str, ...]]] = {
    "distance": ({"a": "thing", "b": "thing"}, ()),
    "distance_xy": ({"a": "thing", "b": "thing"}, ()),
    "offset": ({"a": "thing", "b": "thing"}, ()),
    "height": ({"a": "thing"}, ()),
    "joint": ({"joint": "joint"}, ()),
    "cos": ({"joint": "joint"}, ()),
    "sin": ({"joint": "joint"}, ()),
    "joint_velocity": ({"joint": "joint"}, ()),
    "velocity": ({"a": "body"}, ()),
    "speed": ({"a": "body"}, ()),
    "spin": ({"a": "body"}, ()),
    "up": ({"a": "body"}, ()),
    "control": ({}, ()),
    "on": ({"a": "thing", "region": "site"}, ()),
    "in": ({"a": "thing", "region": "site"}, ()),
    "contact": ({"a": "body", "b": "body"}, ()),
    "upright": ({"a": "body"}, ()),
    "static": ({"a": "body"}, ()),
    "spread": ({"a": "set"}, ()),
    "share_in": ({"a": "set", "region": "site"}, ()),
}
#: The atoms that are a number, compared by lt, gt, lo and hi (at least one) or scored by a tolerance.
VALUE_ATOMS = ("spread", "share_in", "distance", "distance_xy", "offset", "height", "joint", "cos", "sin", "joint_velocity", "velocity", "speed", "spin",
               "up", "control")
TASK_CONTROLLERS = ("osc_pose", "ik_pose", "mocap_weld")
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,62}")
SHA = re.compile(r"[0-9a-f]{64}")
#: The scene's named things, by the kind the package's files name them as.
SCENE_TAGS = {"body": "body", "site": "site", "joint": "joint", "freejoint": "joint", "camera": "camera"}

RULES = {
    "ROBOT_ENV_MISSING": "the package holds every file of render.robot_env.v1",
    "ROBOT_ENV_SCHEMA": "each file is JSON in its declared form, with every required field",
    "ROBOT_ENV_HASH": "env.json lists every other file under env/ once, with its bytes' sha256",
    "ROBOT_ENV_SCENE": "scene.xml is MJCF whose includes stay under env/",
    "ROBOT_ENV_NAME": "every body, site, joint, actuator and camera a file names is in the scene",
    "ROBOT_ENV_PREDICATE": "success.json is and, or, not and held over the vocabulary's atoms, or reward terms",
    "ROBOT_ENV_EPISODES": "episodes.npz holds states, one row for each episode eval.json counts",
    "ROBOT_ENV_LEAK": "no file under env/ equals or names a file under hidden/",
    "ROBOT_ENV_ANSWER": "an answer package's metric fits its answer, and its sample oracle passes while its wrong answer fails",
}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _numbers(value: Any, least: int = 1) -> bool:
    return isinstance(value, list) and len(value) >= least and all(_number(v) for v in value)


class _Faults:
    def __init__(self) -> None:
        self.rows: list[dict[str, str]] = []

    def add(self, code: str, message: str) -> None:
        assert code in RULES, code
        self.rows.append({"code": code, "message": message[:500]})


def scene_names(files: Mapping[str, bytes]) -> dict[str, set[str]]:
    """The names ``scene.xml`` and the files it includes hold, by kind (``body``, ``site``, ``joint``, ``camera``,
    ``actuator``, ``sensor``, ``mocap`` bodies). ``ValueError`` says why a scene cannot be read."""
    names: dict[str, set[str]] = {kind: set() for kind in (*SCENE_TAGS.values(), "actuator", "sensor", "mocap")}
    seen: set[str] = set()

    def read(path: str, prefix: str = "") -> None:
        if path in seen:
            raise ValueError(f"{path} includes itself")
        seen.add(path)
        if path not in files:
            raise ValueError(f"{path} is included and is not in the package")
        try:
            root = ElementTree.fromstring(files[path])
        except ElementTree.ParseError as error:
            raise ValueError(f"{path} is not XML: {error}") from None
        if root.tag != "mujoco" and (path == SCENE or root.tag != "mujocoinclude"):
            raise ValueError(f"{path} is <{root.tag}>, not MJCF")
        for node in root.iter():
            name = node.get("name")
            if name and node.tag in SCENE_TAGS:
                names[SCENE_TAGS[node.tag]].add(prefix + name)
            if node.tag == "body" and name and node.get("mocap") == "true":
                names["mocap"].add(prefix + name)
            if node.tag == "flexcomp" and name:  # MuJoCo names one body a vertex: <name>_0 .. <name>_(n - 1)
                count = [int(part) for part in str(node.get("count") or "").split() if part.isdigit()]
                vertices = count[0] * count[1] * count[2] if len(count) == 3 else 0
                names["body"].update(f"{prefix}{name}_{index}" for index in range(vertices))
            if node.tag in ("include", "model") and node.get("file"):
                target = (Path(path).parent / str(node.get("file") or "")).as_posix()
                parts = Path(target).parts
                if ".." in parts or not target.startswith(ENV) or Path(str(node.get("file") or "/")).is_absolute():
                    raise ValueError(f"{path} includes {node.get('file')!r}, which is not a file under {ENV}")
                attach = next((a for a in root.iter("attach") if a.get("model") == name), None) if node.tag == "model" else None
                read(target, prefix + str(attach.get("prefix") or "") if attach is not None else prefix)
        for block in root.iter("actuator"):
            names["actuator"].update(prefix + n.get("name") for n in block if n.get("name"))
        for block in root.iter("sensor"):
            names["sensor"].update(prefix + n.get("name") for n in block if n.get("name"))

    read(SCENE)
    return names


def _npy_shape(raw: bytes) -> tuple[int, ...]:
    """The shape a ``.npy`` file's header states (format 1.0 to 3.0)."""
    if raw[:6] != b"\x93NUMPY" or len(raw) < 12:
        raise ValueError("not a .npy array")
    wide = raw[6] >= 2
    size = int.from_bytes(raw[8:12] if wide else raw[8:10], "little")
    header = ast.literal_eval(raw[12 if wide else 10:(12 if wide else 10) + size].decode("latin-1"))
    return tuple(int(n) for n in header["shape"])


def episode_rows(raw: bytes) -> tuple[int, dict[str, tuple[int, ...]]]:
    """``episodes.npz``'s row count and each column's shape. ``ValueError`` says what is wrong with it."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            shapes = {name[:-4]: _npy_shape(archive.read(name)) for name in archive.namelist() if name.endswith(".npy")}
    except (zipfile.BadZipFile, KeyError, SyntaxError, TypeError) as error:
        raise ValueError(f"not an .npz of arrays: {error}") from None
    return _even_rows(shapes)


def _even_rows(shapes: dict[str, tuple[int, ...]]) -> tuple[int, dict[str, tuple[int, ...]]]:
    if "states" not in shapes or len(shapes["states"]) != 2:
        raise ValueError(f"it holds {sorted(shapes)}, with no two-dimensional states")
    rows = shapes["states"][0]
    uneven = sorted(name for name, shape in shapes.items() if not shape or shape[0] != rows)
    if uneven:
        raise ValueError(f"column {uneven[0]} has {shapes[uneven[0]]} and states has {rows} rows")
    return rows, shapes


def episode_rows_text(raw: bytes) -> tuple[int, dict[str, tuple[int, ...]]]:
    """``episodes.json``'s row count and each column's shape: the columns of ``episodes.npz`` as lists of numbers."""
    try:
        columns = json.loads(raw)
    except ValueError as error:
        raise ValueError(f"not JSON: {error}") from None
    if not isinstance(columns, dict):
        raise ValueError("not an object of columns")

    def shape(value: Any) -> tuple[int, ...]:
        dims: list[int] = []
        while isinstance(value, list):
            dims.append(len(value))
            if not value:
                break
            value = value[0]
        return tuple(dims)
    return _even_rows({str(name): shape(value) for name, value in columns.items()})


def seal(files: Mapping[str, bytes]) -> dict[str, str]:
    """``env.json``'s ``files`` table: the sha256 of every other file under ``env/``."""
    return {path: _sha(data) for path, data in sorted(files.items()) if path.startswith(ENV) and path != ENV_FILE}


def _ref(text: Any, fields: Mapping[str, Sequence[str]] | None) -> tuple[str, str] | None:
    """``kind:name`` (``fields`` None) or ``kind:name/field`` as (kind, name), or None when it is not that form."""
    if not isinstance(text, str) or ":" not in text:
        return None
    kind, _, rest = text.partition(":")
    name, slash, field = rest.partition("/")
    if fields is None:
        return (kind, name) if name and not slash and kind in ("body", "site", "set") else None
    return (kind, name) if name and kind in fields and field in fields[kind] else None


def _check_env(doc: Any, files: Mapping[str, bytes], faults: _Faults) -> None:
    if not isinstance(doc, dict) or doc.get("kind") != KIND:
        faults.add("ROBOT_ENV_SCHEMA", f"{ENV_FILE} is not a {KIND} object")
        return
    if not isinstance(doc.get("id"), str) or not SLUG.fullmatch(doc["id"]):
        faults.add("ROBOT_ENV_SCHEMA", f"{ENV_FILE} id is a lowercase slug (letters, digits, - and _)")
    if doc.get("units") != {"length": "m", "mass": "kg", "time": "s"}:
        faults.add("ROBOT_ENV_SCHEMA", f'{ENV_FILE} units is {{"length": "m", "mass": "kg", "time": "s"}}')
    sim, control, horizon = doc.get("sim_hz"), doc.get("control_hz"), doc.get("horizon")
    if not (_int(sim) and _int(control) and 1 <= control <= sim <= 10_000 and sim % control == 0):
        faults.add("ROBOT_ENV_SCHEMA", f"{ENV_FILE} sim_hz is a whole multiple of control_hz, both whole numbers: a "
                   "control step is a whole number of simulation steps")
    if not (_int(horizon) and 1 <= horizon <= 1_000_000):
        faults.add("ROBOT_ENV_SCHEMA", f"{ENV_FILE} horizon is the episode's length in control steps, 1 or more")
    engine = doc.get("engine")
    if not (isinstance(engine, dict) and engine.get("name") in ENGINES
            and isinstance(engine.get("version"), str) and re.fullmatch(r"\d+\.\d+\.\d+", engine["version"])):
        faults.add("ROBOT_ENV_SCHEMA", f"{ENV_FILE} engine is {{name: mujoco, version: x.y.z}}: the pin the scene was built on")
    listed, real = doc.get("files"), seal(files)
    if not isinstance(listed, dict):
        faults.add("ROBOT_ENV_HASH", f"{ENV_FILE} files lists every other file under {ENV} with its sha256")
        return
    for path in sorted(set(listed) | set(real)):
        if path not in real:
            faults.add("ROBOT_ENV_HASH", f"{ENV_FILE} lists {path}, which is not in the package")
        elif path not in listed:
            faults.add("ROBOT_ENV_HASH", f"{path} is in the package and {ENV_FILE} does not list it")
        elif listed[path] != real[path]:
            faults.add("ROBOT_ENV_HASH", f"{path} is not the sha256 {ENV_FILE} lists for it")


def _named(faults: _Faults, names: Mapping[str, set[str]], where: str, kind: str, name: Any) -> None:
    if kind == "set":      # a set is the bodies <prefix>_0, <prefix>_1, ...
        prefix = name[4:] if isinstance(name, str) and name.startswith("set:") else name
        pattern = re.compile(re.escape(str(prefix)) + r"_\d+")
        if not isinstance(prefix, str) or not prefix or not any(pattern.fullmatch(body) for body in names["body"]):
            faults.add("ROBOT_ENV_NAME", f"{where} names set {prefix!r}, whose bodies {prefix}_0, {prefix}_1, ... the scene does not hold")
        return
    kinds = ("body", "site") if kind == "thing" else (kind,)
    if isinstance(name, str) and name.startswith(kind + ":"):   # the loader reads "site:goal" as the site goal
        name = name[len(kind) + 1:]
    if not isinstance(name, str) or not any(name in names[k] for k in kinds):
        faults.add("ROBOT_ENV_NAME", f"{where} names {kind} {name!r}, which the scene does not hold")


def _check_objects(doc: Any, names: Mapping[str, set[str]], faults: _Faults) -> None:
    rows = doc.get("objects") if isinstance(doc, dict) else None
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):     # a robot alone has no object
        faults.add("ROBOT_ENV_SCHEMA", "env/objects.json is {objects: [...]} with a row an object")
        return
    seen: set[str] = set()
    for index, row in enumerate(rows):
        where = f"env/objects.json objects[{index}]"
        body = row.get("body")
        _named(faults, names, where, "body", body)
        if body in seen:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} is a second row for body {body!r}")
        seen.add(body)
        if row.get("role") not in ROLES or row.get("made_by") not in MADE_BY:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} role is one of {ROLES} and made_by one of {MADE_BY}")
        if not isinstance(row.get("category"), str) or not row.get("category") \
                or not isinstance(row.get("licence"), str) or not row.get("licence"):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} states its category and its licence")
        if row.get("role") == "object" and not (_number(row.get("mass")) and row["mass"] > 0):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} is an object and states no mass in kg above 0")
        if "friction" in row and not (_number(row["friction"]) or _numbers(row["friction"], 3)):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} friction is one number or MuJoCo's three")
        joints = row.get("joints") or []
        if not isinstance(joints, list):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} joints is a list")
            joints = []
        for joint in joints:
            ok = isinstance(joint, dict) and _numbers(joint.get("range"), 2) and len(joint["range"]) == 2 \
                and joint["range"][0] < joint["range"][1]
            if not ok:
                faults.add("ROBOT_ENV_SCHEMA", f"{where} each joint is {{name, range: [lo, hi]}} with lo below hi")
            else:
                _named(faults, names, where, "joint", joint.get("name"))
        hinge = row.get("articulation")
        if hinge is not None:
            if not (isinstance(hinge, dict) and (_number(hinge.get("open_below")) or _number(hinge.get("closed_above")))):
                faults.add("ROBOT_ENV_SCHEMA", f"{where} articulation is {{joint, open_below or closed_above}}")
            else:
                _named(faults, names, where, "joint", hinge.get("joint"))
        regions = row.get("regions") or []
        for region in regions if isinstance(regions, list) else [regions]:
            _named(faults, names, where + " regions", "site", region)


def _check_robot(doc: Any, names: Mapping[str, set[str]], faults: _Faults) -> None:
    if not isinstance(doc, dict) or not isinstance(doc.get("robot"), str) or not doc.get("robot"):
        faults.add("ROBOT_ENV_SCHEMA", "env/robot.json is an object that names its robot")
        return
    _named(faults, names, "env/robot.json base", "body", doc.get("base"))
    if "end_effector" in doc or (isinstance(doc.get("controller"), dict) and doc["controller"].get("type") in TASK_CONTROLLERS):
        _named(faults, names, "env/robot.json end_effector", "site", doc.get("end_effector"))
    place = isinstance(doc.get("controller"), dict) and doc["controller"].get("type") == "place_once"
    actuators = doc.get("actuators")
    if not isinstance(actuators, list) or (not actuators and not place):
        faults.add("ROBOT_ENV_SCHEMA", "env/robot.json actuators lists the scene's actuators the controller drives")
    else:
        for name in actuators:
            _named(faults, names, "env/robot.json actuators", "actuator", name)
    controller = doc.get("controller")
    if not isinstance(controller, dict) or controller.get("type") not in CONTROLLERS:
        faults.add("ROBOT_ENV_SCHEMA", f"env/robot.json controller.type is one of {CONTROLLERS}")
    action = doc.get("action")
    ok = isinstance(action, dict) and _numbers(action.get("low")) and _numbers(action.get("high")) \
        and len(action["low"]) == len(action["high"]) and all(lo < hi for lo, hi in zip(action["low"], action["high"]))
    if not ok:
        faults.add("ROBOT_ENV_SCHEMA", "env/robot.json action is {low, high}: two lists of one length, each low below its high")
    if place:      # one placement: the action's numbers go into reset targets on an episode's first step
        targets = doc["controller"].get("targets")
        refs = [_ref(target, TARGET_FIELDS) for target in targets] if isinstance(targets, list) and targets else [None]
        width = sum({"pos": 3, "pos.xy": 2, "quat": 4}.get(str(target).partition("/")[2], 1) for target in targets or [])
        if None in refs or (ok and len(action["low"]) != width):
            faults.add("ROBOT_ENV_SCHEMA", "env/robot.json controller place_once lists targets (reset targets) that take the action's numbers")
        else:
            for kind, name in refs:
                _named(faults, names, "env/robot.json controller.targets", kind, name)


def _check_task(doc: Any, faults: _Faults) -> None:
    lines = doc.get("instructions") if isinstance(doc, dict) else None
    if not isinstance(lines, list) or not lines or not all(isinstance(line, str) and line.strip() for line in lines):
        faults.add("ROBOT_ENV_SCHEMA", "env/task.json instructions lists at least one phrasing of the task")
    if isinstance(doc, dict) and not isinstance(doc.get("goal", {}), dict):
        faults.add("ROBOT_ENV_SCHEMA", "env/task.json goal is an object: the goal parameters a policy may see")


def _check_atom(node: Any, where: str, names: Mapping[str, set[str]], faults: _Faults) -> None:
    keys, numbers = ATOMS.get(node.get("atom"), ({}, ()))
    if node.get("atom") not in ATOMS:
        faults.add("ROBOT_ENV_PREDICATE", f"{where} atom {node.get('atom')!r} is not one of {sorted(ATOMS)}")
        return
    for key, kind in keys.items():
        value = node.get(key)
        if kind in ("thing", "body", "set"):
            ref = _ref(value, None)
            if ref is None or (kind in ("body", "set") and ref[0] != kind):
                faults.add("ROBOT_ENV_PREDICATE", f"{where} {key} is {kind + ':<name>' if kind != 'thing' else 'body:<name>, site:<name> or set:<prefix>'}")
            else:
                _named(faults, names, where, ref[0], ref[1])
        else:
            _named(faults, names, where, kind, value)
    for key in numbers:
        if not _number(node.get(key)):
            faults.add("ROBOT_ENV_PREDICATE", f"{where} atom {node['atom']} compares with a number {key}")
    if node["atom"] in VALUE_ATOMS:
        bounds = [key for key in ("lt", "gt", "lo", "hi") if key in node]
        if not bounds or not all(_number(node[key]) for key in bounds) or ("lo" in node and "hi" in node and _number(node["lo"])
                                                                              and _number(node["hi"]) and node["lo"] >= node["hi"]):
            faults.add("ROBOT_ENV_PREDICATE", f"{where} atom {node['atom']} compares its value with numbers: lt, gt, or lo below hi")
        if (node["atom"] in ("offset", "velocity") or "axis" in node) and node.get("axis") not in ("x", "y", "z"):
            faults.add("ROBOT_ENV_PREDICATE", f"{where} atom {node['atom']} names its axis: x, y or z")


def _check_node(node: Any, where: str, names: Mapping[str, set[str]], faults: _Faults, depth: int = 0) -> None:
    if not isinstance(node, dict) or depth > 16:
        faults.add("ROBOT_ENV_PREDICATE", f"{where} is not a predicate node")
        return
    forms = [key for key in ("and", "or", "not", "held", "atom") if key in node]
    if len(forms) != 1:
        faults.add("ROBOT_ENV_PREDICATE", f"{where} is exactly one of and, or, not, held or an atom")
    elif forms[0] in ("and", "or"):
        parts = node[forms[0]]
        if not isinstance(parts, list) or not parts:
            faults.add("ROBOT_ENV_PREDICATE", f"{where} {forms[0]} lists at least one node")
        else:
            for index, part in enumerate(parts):
                _check_node(part, f"{where}.{forms[0]}[{index}]", names, faults, depth + 1)
    elif forms[0] == "not":
        _check_node(node["not"], f"{where}.not", names, faults, depth + 1)
    elif forms[0] == "held":
        held = node["held"]
        if not (isinstance(held, dict) and _int(held.get("steps")) and held["steps"] >= 1 and "of" in held):
            faults.add("ROBOT_ENV_PREDICATE", f"{where} held is {{steps: 1 or more control steps, of: node}}")
        else:
            _check_node(held["of"], f"{where}.held.of", names, faults, depth + 1)
    else:
        _check_atom(node, where, names, faults)


def _check_reset(doc: Any, names: Mapping[str, set[str]], faults: _Faults) -> int | None:
    """Faults of ``reset.json``; answers ``frozen.count`` when it states one."""
    if not isinstance(doc, dict) or doc.get("kind") != RESET_KIND:
        faults.add("ROBOT_ENV_SCHEMA", f"env/reset.json is a {RESET_KIND} object")
        return None

    def target(where: str, text: Any) -> None:
        if text in ("qpos", "qvel"):
            return
        ref = _ref(text, TARGET_FIELDS)
        if ref is None:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} target {text!r} is body:<name>/pos, /pos.xy, /pos.z, /quat or /yaw, "
                       "site:<name>/pos or /pos.xy, or joint:<name>/qpos")
        else:
            _named(faults, names, where, ref[0], ref[1])

    fixed = doc.get("fixed", {})
    if not isinstance(fixed, dict):
        faults.add("ROBOT_ENV_SCHEMA", "env/reset.json fixed is {target: value}")
        fixed = {}
    for text, value in fixed.items():
        target("env/reset.json fixed", text)
        if not (_number(value) or _numbers(value)):
            faults.add("ROBOT_ENV_SCHEMA", f"env/reset.json fixed {text} is a number or a list of numbers")
    variables = doc.get("variables", [])
    if not isinstance(variables, list) or not all(isinstance(v, dict) for v in variables):
        faults.add("ROBOT_ENV_SCHEMA", "env/reset.json variables is a list of objects")
        variables = []
    for index, variable in enumerate(variables):
        where = f"env/reset.json variables[{index}]"
        target(where, variable.get("target"))
        draws = [key for key in ("uniform", "normal", "choice") if key in variable]
        if len(draws) != 1:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} draws by exactly one of uniform, normal or choice")
            continue
        draw = variable[draws[0]]
        if draws[0] == "uniform":
            ok = isinstance(draw, dict) and _numbers(draw.get("lo")) and _numbers(draw.get("hi")) \
                and len(draw["lo"]) == len(draw["hi"]) and all(lo <= hi for lo, hi in zip(draw["lo"], draw["hi"]))
        elif draws[0] == "normal":
            ok = isinstance(draw, dict) and _numbers(draw.get("mean")) and _numbers(draw.get("sd")) \
                and len(draw["mean"]) == len(draw["sd"]) and all(sd >= 0 for sd in draw["sd"])
        else:
            ok = isinstance(draw, list) and len(draw) >= 1 and all(_number(v) or _numbers(v) for v in draw)
        if not ok:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} {draws[0]} is uniform {{lo, hi}}, normal {{mean, sd}} (lists of one "
                       "length) or choice [values]")
        if "on" in variable:
            _named(faults, names, where + " on", "site", variable["on"])
        if "yaw" in variable and not (_numbers(variable["yaw"], 2) and len(variable["yaw"]) == 2
                                      and variable["yaw"][0] <= variable["yaw"][1]):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} yaw is [lo, hi] in radians")
    for index, atom in enumerate(doc.get("reject", []) if isinstance(doc.get("reject", []), list) else [None]):
        if not isinstance(atom, dict) or "atom" not in atom:
            faults.add("ROBOT_ENV_SCHEMA", f"env/reset.json reject[{index}] is an atom: a draw it holds for is drawn again")
        else:
            _check_atom(atom, f"env/reset.json reject[{index}]", names, faults)
    tracks = doc.get("tracks", [])
    for index, track in enumerate(tracks if isinstance(tracks, list) else [None]):
        where = f"env/reset.json tracks[{index}]"
        ref = _ref(track.get("body"), None) if isinstance(track, dict) else None
        points = track.get("points") if isinstance(track, dict) else None
        if ref is None or ref[0] != "body" or not (_number(track.get("hz")) and track["hz"] > 0) or not isinstance(points, list) \
                or not points or not all(_numbers(point, 3) and len(point) == 3 for point in points):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} is {{body: body:<mocap body>, hz, points: [[x, y, yaw], ...]}}")
        else:
            _named(faults, names, where, "mocap", ref[1])
    settle = doc.get("settle_steps", 0)
    if not (_int(settle) and 0 <= settle <= 100_000):
        faults.add("ROBOT_ENV_SCHEMA", "env/reset.json settle_steps is a whole number of simulation steps, 0 or more")
    frozen = doc.get("frozen")
    if frozen is None:
        return None
    if not (isinstance(frozen, dict) and _int(frozen.get("count")) and frozen["count"] >= 1 and _int(frozen.get("seed"))):
        faults.add("ROBOT_ENV_SCHEMA", "env/reset.json frozen is {count: episodes drawn once, seed}")
        return None
    return frozen["count"]


def _check_read(key: dict, where: str, names: Mapping[str, set[str]], faults: _Faults) -> None:
    """One key's read: a lidar, named joints' qpos or qvel, qpos or qvel whole, or ``<kind>:<name>/<field>`` with
    fields joined by ``+``; then its options."""
    read = key.get("read")
    if "lidar" in key:
        lidar = key["lidar"]
        ok = isinstance(lidar, dict) and (_ref(lidar.get("from"), None) or ("", ""))[0] == "body" and isinstance(lidar.get("to"), list) \
            and lidar["to"] and all(_ref(ref, None) for ref in lidar["to"]) and _int(lidar.get("bins")) and lidar["bins"] >= 1 \
            and _number(lidar.get("max")) and lidar["max"] > 0
        if not ok:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} lidar is {{from: body:<name>, to: [body or site], bins, max}}")
        else:
            for ref in (lidar["from"], *lidar["to"]):
                _named(faults, names, where, *_ref(ref, None))
    elif "joints" in key:
        if not (isinstance(key["joints"], list) and key["joints"] and read in ("qpos", "qvel")):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} joints is a list of joint names read as qpos or qvel")
        else:
            for name in key["joints"]:
                _named(faults, names, where, "joint", name)
    elif read not in ("qpos", "qvel"):
        head, _, fields = read.partition("/") if isinstance(read, str) else ("", "", "")
        refs = [_ref(f"{head}/{field}", READ_FIELDS) for field in fields.split("+")] if fields else [None]
        if None in refs:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} read {read!r} is qpos, qvel, or <kind>:<name>/<field>: joint qpos, qvel; body pos, "
                       "pos.xy, pos.z, quat, up, linvel, angvel; site pos, pos.xy, pos.z, quat; actuator ctrl, force; sensor value; set pos, points, spread; fields joined by +")
        else:
            _named(faults, names, where, refs[0][0], refs[0][1])
    pair = lambda v: isinstance(v, list) and len(v) == 2 and all(x is None or _number(x) for x in v)  # noqa: E731
    if key.get("apply", "cos") not in ("cos", "sin", "cos_sin") or not all(pair(key[o]) for o in ("slice", "clip") if o in key) \
            or not isinstance(key.get("minus", ""), str):
        faults.add("ROBOT_ENV_SCHEMA", f"{where} options are apply (cos, sin, cos_sin), slice [from, to], clip [lo, hi], minus (default or a read)")


def _check_terms(terms: Any, where: str, names: Mapping[str, set[str]], faults: _Faults) -> None:
    if not isinstance(terms, list) or not terms:
        faults.add("ROBOT_ENV_PREDICATE", f"{where} lists at least one term")
        return
    for index, term in enumerate(terms):
        band = term.get("tolerance") if isinstance(term, dict) else None
        ok = isinstance(term, dict) and term.get("atom") in VALUE_ATOMS and isinstance(band, dict) \
            and all(band.get(k) is None or _number(band.get(k)) for k in ("lo", "hi")) and _number(band.get("margin", 0)) \
            and band.get("margin", 0) >= 0 and _number(term.get("weight", 1)) and term.get("weight", 1) > 0 \
            and (band.get("lo") is None or band.get("hi") is None or band["lo"] <= band["hi"])
        if not ok:
            faults.add("ROBOT_ENV_PREDICATE", f"{where}[{index}] is a value atom ({', '.join(VALUE_ATOMS)}) with tolerance "
                       "{lo, hi, margin} (a null bound is open) and a weight above 0")
        else:
            _check_atom({**term, "lt": 0}, f"{where}[{index}]", names, faults)


def _check_observe(doc: Any, names: Mapping[str, set[str]], faults: _Faults) -> None:
    keys = doc.get("keys") if isinstance(doc, dict) else None
    if not isinstance(keys, list) or not keys or not all(isinstance(key, dict) for key in keys):
        faults.add("ROBOT_ENV_SCHEMA", "env/observe.json keys lists at least one {name, read, dim}")
        return
    seen: set[str] = set()
    for index, key in enumerate(keys):
        where = f"env/observe.json keys[{index}]"
        if not isinstance(key.get("name"), str) or not key.get("name") or key["name"] in seen:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} has a name no other key has")
        seen.add(key.get("name"))
        if not (_int(key.get("dim")) and key["dim"] >= 1):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} dim is how many numbers it holds, 1 or more")
        _check_read(key, where, names, faults)
        if not isinstance(key.get("privileged", False), bool):
            faults.add("ROBOT_ENV_SCHEMA", f"{where} privileged is true or false")
    for option in ("stack", "pad_to"):
        if option in doc and not (_int(doc[option]) and doc[option] >= 1):
            faults.add("ROBOT_ENV_SCHEMA", f"env/observe.json {option} is a whole number, 1 or more")
    cameras = doc.get("cameras", [])
    if not isinstance(cameras, list):
        faults.add("ROBOT_ENV_SCHEMA", "env/observe.json cameras is a list")
        return
    for index, camera in enumerate(cameras):
        where = f"env/observe.json cameras[{index}]"
        ok = isinstance(camera, dict) and all(_int(camera.get(side)) and 8 <= camera[side] <= 4096 for side in ("width", "height")) \
            and isinstance(camera.get("modes"), list) and camera["modes"] and set(camera["modes"]) <= set(CAMERA_MODES)
        if not ok:
            faults.add("ROBOT_ENV_SCHEMA", f"{where} is {{name, width, height (8 to 4096), modes from {CAMERA_MODES}}}")
        else:
            _named(faults, names, where, "camera", camera.get("name"))


def _check_success(doc: Any, names: Mapping[str, set[str]], faults: _Faults) -> None:
    if not isinstance(doc, dict) or doc.get("kind") != PREDICATE_KIND or not ("success" in doc or "reward" in doc):
        faults.add("ROBOT_ENV_PREDICATE", f"hidden/success.json is a {PREDICATE_KIND} object with success (a node), "
                   "reward (terms), or both")
        return
    for name in ("success", "terminate"):
        if name in doc:
            _check_node(doc[name], f"hidden/success.json {name}", names, faults)
    for name in ("reward", "cost"):
        if name in doc:
            _check_terms(doc[name], f"hidden/success.json {name}", names, faults)


def _check_eval(doc: Any, faults: _Faults) -> int | None:
    ok = isinstance(doc, dict) and _int(doc.get("episodes")) and doc["episodes"] >= 1 and doc.get("metric") in METRICS \
        and isinstance(doc.get("seeds"), list) and doc["seeds"] and all(_int(seed) for seed in doc["seeds"])
    if not ok:
        faults.add("ROBOT_ENV_SCHEMA", f"hidden/eval.json is {{episodes: 1 or more, metric: one of {METRICS}, seeds: [whole numbers]}}")
        return None
    if not isinstance(doc.get("publish_success", False), bool) or not isinstance(doc.get("end_on_success", False), bool):
        faults.add("ROBOT_ENV_SCHEMA", "hidden/eval.json publish_success and end_on_success are true or false")
    return doc["episodes"]


SYMBOLIC = "symbolic"
GRAPH = "env/graph.json"
SYMBOLIC_REQUIRED = (ENV_FILE, GRAPH, "env/task.json", "hidden/success.json")


def is_symbolic(files: Mapping[str, bytes]) -> bool:
    """A package whose world is a graph of objects, states and relations: ``env.json`` ``engine.name`` is
    ``symbolic`` and ``env/graph.json`` stands where ``scene.xml`` would."""
    try:
        engine = json.loads(files.get(ENV_FILE, b"null")).get("engine")
    except (ValueError, AttributeError):
        return False
    return isinstance(engine, dict) and engine.get("name") == SYMBOLIC


def symbolic_atoms(node: Any, where: str = "success") -> list[dict[str, Any]]:
    """The ``edge {a, relation, b}`` and ``state {a, state}`` atoms of a symbolic predicate under ``and``, ``or``
    and ``not``, in order. ValueError names the node that is neither."""
    if isinstance(node, dict):
        for key in ("and", "or"):
            if isinstance(node.get(key), list) and node[key]:
                return [atom for index, child in enumerate(node[key]) for atom in symbolic_atoms(child, f"{where}.{key}[{index}]")]
        if "not" in node:
            return symbolic_atoms(node["not"], f"{where}.not")
        if node.get("atom") == "edge" and isinstance(node.get("relation"), str) and "a" in node and "b" in node:
            return [node]
        if node.get("atom") == "state" and isinstance(node.get("state"), str) and "a" in node:
            return [node]
    raise ValueError(f"{where} is and, or, not over edge {{a, relation, b}} and state {{a, state}} atoms")


def _lint_symbolic(files: Mapping[str, bytes], faults: _Faults) -> None:
    docs: dict[str, Any] = {}
    for path in SYMBOLIC_REQUIRED:
        if path not in files:
            faults.add("ROBOT_ENV_MISSING", f"the symbolic package holds no {path}")
            continue
        try:
            docs[path] = json.loads(files[path])
        except ValueError:
            faults.add("ROBOT_ENV_SCHEMA", f"{path} is not JSON")
    env = docs.get(ENV_FILE)
    if isinstance(env, dict):
        if env.get("kind") != KIND or not isinstance(env.get("id"), str) or not SLUG.fullmatch(env["id"]):
            faults.add("ROBOT_ENV_SCHEMA", f"{ENV_FILE} is a {KIND} object whose id is a lowercase slug")
        if env.get("files") != seal(files):
            faults.add("ROBOT_ENV_HASH", f"{ENV_FILE} files lists every other file under {ENV} with its sha256")
    if "env/task.json" in docs:
        _check_task(docs["env/task.json"], faults)
        verbs = docs["env/task.json"].get("action_vocabulary") if isinstance(docs["env/task.json"], dict) else None
        if not isinstance(verbs, list) or not verbs or not all(isinstance(verb, str) and verb for verb in verbs):
            faults.add("ROBOT_ENV_SCHEMA", "env/task.json action_vocabulary lists the verbs a symbolic agent may use")
    ids: set[Any] = set()
    graph = docs.get(GRAPH)
    if graph is not None:
        nodes = graph.get("nodes") if isinstance(graph, dict) else None
        if not isinstance(nodes, list) or not nodes or not all(
                isinstance(node, dict) and "id" in node and isinstance(node.get("class_name"), str) for node in nodes):
            faults.add("ROBOT_ENV_SCHEMA", f"{GRAPH} nodes is a list of {{id, class_name, states, properties}}")
        else:
            ids = {node["id"] for node in nodes}
            if len(ids) != len(nodes):
                faults.add("ROBOT_ENV_SCHEMA", f"{GRAPH} gives two nodes the same id")
            for edge in graph.get("edges", []):
                if not (isinstance(edge, dict) and isinstance(edge.get("relation_type"), str)
                        and edge.get("from_id") in ids and edge.get("to_id") in ids):
                    faults.add("ROBOT_ENV_NAME", f"{GRAPH} has an edge that does not join two of its nodes: {edge!r}"[:300])
    success = docs.get("hidden/success.json")
    if success is not None:
        if not isinstance(success, dict) or success.get("kind") != PREDICATE_KIND:
            faults.add("ROBOT_ENV_SCHEMA", f"hidden/success.json is not a {PREDICATE_KIND} object")
        else:
            try:
                atoms = symbolic_atoms(success.get("success"))
            except ValueError as error:
                faults.add("ROBOT_ENV_PREDICATE", f"hidden/success.json {error}")
            else:
                for atom in atoms:
                    for key in ("a", "b"):
                        if key in atom and ids and atom[key] not in ids:
                            faults.add("ROBOT_ENV_NAME", f"hidden/success.json names node {atom[key]!r}, which {GRAPH} lacks")


#: The second form: a benchmark that scores an answer instead of running a control loop. ``env.json`` ``engine.name``
#: is ``answer``; the agent reads ``env/task.json`` (the prompt and the answer it must give) and ``env/inputs.json``
#: (small inputs written out as numbers or text, and references to the benchmark's own data, never copied); the
#: verifier holds ``hidden/score.json`` (the benchmark's published metric, its reference and the pass mark) and
#: ``hidden/sample.json`` (one oracle answer that passes and one wrong answer that fails).
ANSWER = "answer"
ANSWER_KIND = "render.answer_score.v1"
ANSWER_REQUIRED = (ENV_FILE, "env/task.json", "env/inputs.json", "hidden/score.json", "hidden/sample.json")
#: What an answer is once produced; a program answer names the operation that runs it and what that produces.
ANSWER_PRODUCES = ("points", "pose", "image", "scene")
#: Each metric, the produced answer it reads, and whether a lower value is better.
ANSWER_METRICS = {"chamfer": ("points", True), "bop_ar": ("pose", False), "photometric_loss": ("image", True),
                  "scene_checks": ("scene", False)}


def is_answer(files: Mapping[str, bytes]) -> bool:
    """A package scored on an answer: ``env.json`` ``engine.name`` is ``answer``."""
    try:
        engine = json.loads(files.get(ENV_FILE, b"null")).get("engine")
    except (ValueError, AttributeError):
        return False
    return isinstance(engine, dict) and engine.get("name") == ANSWER


def _points(value: Any, width: int = 3) -> list[list[float]]:
    if not isinstance(value, list) or not value or not all(
            isinstance(row, list) and len(row) == width and all(_number(x) for x in row) for row in value):
        raise ValueError(f"is a non-empty list of {width}-number rows")
    return [[float(x) for x in row] for row in value]


def _nearest(a: list[list[float]], b: list[list[float]], squared: bool) -> float:
    total = 0.0
    for p in a:
        best = min(sum((x - y) ** 2 for x, y in zip(p, q)) for q in b)
        total += best if squared else math.sqrt(best)
    return total / len(a)


def _apply(rot: list[list[float]], t: list[float], p: list[float]) -> list[float]:
    return [sum(rot[i][j] * p[j] for j in range(3)) + t[i] for i in range(3)]


def _pose(value: Any) -> tuple[list[list[float]], list[float]]:
    if not isinstance(value, dict):
        raise ValueError("is {R: 3x3, t: 3}")
    rot, t = _points(value.get("R")), value.get("t")
    if len(rot) != 3 or not _numbers(t, 3) or len(t) != 3:
        raise ValueError("is {R: 3x3, t: 3}")
    return rot, [float(x) for x in t]


def _image(value: Any) -> list[float]:
    if not isinstance(value, list) or not value or not all(isinstance(row, list) and row for row in value):
        raise ValueError("is rows of pixels")
    flat: list[float] = []
    for row in value:
        for pixel in row:
            for x in (pixel if isinstance(pixel, list) else [pixel]):
                if not _number(x):
                    raise ValueError("is rows of pixels whose channels are numbers")
                flat.append(float(x))
    return flat


def _metric_value(metric: str, params: Mapping[str, Any], answer: Any, reference: Any,
                  inputs: Mapping[str, Any]) -> tuple[float, dict[str, float]]:
    if metric == "chamfer":
        a, b = _points(answer), _points(reference)
        squared = bool(params.get("squared", False))
        there, back = _nearest(a, b, squared), _nearest(b, a, squared)
        return there + back, {"answer_to_reference": there, "reference_to_answer": back}
    if metric == "bop_ar":
        model = _points(inputs[params["model_input"]])
        k = params["K"]
        (r_e, te), (rg, tg) = _pose(answer), _pose(reference)
        symmetries = [_pose(s) for s in params.get("symmetries", [])] or [([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0])]

        def project(p: list[float]) -> list[float]:
            return [k[0][0] * p[0] / p[2] + k[0][2], k[1][1] * p[1] / p[2] + k[1][2]]

        mssd = mspd = math.inf
        for rs, ts in symmetries:
            moved = [_apply(rg, tg, _apply(rs, ts, x)) for x in model]
            guess = [_apply(r_e, te, x) for x in model]
            mssd = min(mssd, max(math.dist(g, m) for g, m in zip(guess, moved)))
            mspd = min(mspd, max(math.dist(project(g), project(m)) for g, m in zip(guess, moved)))
        diameter, scale = float(params["diameter"]), float(params.get("image_width", 640)) / 640.0
        ar_mssd = sum(mssd < f * diameter for f in params["mssd_fractions"]) / len(params["mssd_fractions"])
        ar_mspd = sum(mspd < r * scale for r in params["mspd_pixels"]) / len(params["mspd_pixels"])
        return (ar_mssd + ar_mspd) / 2, {"mssd": mssd, "mspd": mspd, "ar_mssd": ar_mssd, "ar_mspd": ar_mspd}
    if metric == "photometric_loss":
        a, b = _image(answer), _image(reference)
        if len(a) != len(b):
            raise ValueError("has another size than the reference image")
        scale = float(params.get("scale", 1.0))
        return sum(((x - y) / scale) ** 2 for x, y in zip(a, b)) / len(a), {}
    if metric == "scene_checks":
        objects = answer.get("objects") if isinstance(answer, dict) else None
        if not isinstance(objects, list) or not all(isinstance(o, dict) and isinstance(o.get("category"), str) for o in objects):
            raise ValueError("is {objects: [{category, min, max}]}")
        boxes = [(_points([o["min"]])[0], _points([o["max"]])[0]) for o in objects]
        counts = reference["counts"]
        right = sum(sum(o["category"] == c for o in objects) == n for c, n in counts.items()) / len(counts)
        tol = float(params.get("overlap_tolerance", 0.0))

        def hits(i: int) -> bool:
            return any(j != i and all(min(boxes[i][1][d], boxes[j][1][d]) - max(boxes[i][0][d], boxes[j][0][d]) > tol
                                      for d in range(3)) for j in range(len(boxes)))
        free = sum(not hits(i) for i in range(len(boxes))) / len(boxes) if boxes else 0.0
        return (right + free) / 2, {"object_count": right, "collision_free": free}
    raise ValueError(f"metric {metric!r} is not one of {sorted(ANSWER_METRICS)}")


def score_answer(files: Mapping[str, bytes], answer: Any) -> dict[str, Any]:
    """Score one produced answer with the package's metric: ``{metric, value, pass, parts}``, or ``{metric, value:
    None, pass: False, invalid}`` for an answer the metric cannot read (it counts toward an invalidity ratio)."""
    score = json.loads(files["hidden/score.json"])
    inputs = json.loads(files["env/inputs.json"]).get("inputs", {})
    metric, params = score["metric"], score.get("params", {})
    reference = inputs[score["reference_input"]] if "reference_input" in score else score.get("reference")
    try:
        value, parts = _metric_value(metric, params, answer, reference, inputs)
    except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as error:
        return {"metric": metric, "value": None, "pass": False, "invalid": str(error)[:200]}
    lower = ANSWER_METRICS[metric][1]
    passed = value <= score["pass_at"] if lower else value >= score["pass_at"]
    return {"metric": metric, "value": round(value, 6), "pass": bool(passed), "parts": {k: round(v, 6) for k, v in parts.items()}}


def _lint_answer(files: Mapping[str, bytes], faults: _Faults) -> None:
    docs: dict[str, Any] = {}
    for path in ANSWER_REQUIRED:
        if path not in files:
            faults.add("ROBOT_ENV_MISSING", f"the answer package holds no {path}")
            continue
        try:
            docs[path] = json.loads(files[path])
        except ValueError:
            faults.add("ROBOT_ENV_SCHEMA", f"{path} is not JSON")
    for path, data in sorted(files.items()):
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            faults.add("ROBOT_ENV_SCHEMA", f"{path} is not text: an answer package carries no binary file")
    env = docs.get(ENV_FILE)
    if isinstance(env, dict):
        if env.get("kind") != KIND or not isinstance(env.get("id"), str) or not SLUG.fullmatch(env["id"]):
            faults.add("ROBOT_ENV_SCHEMA", f"{ENV_FILE} is a {KIND} object whose id is a lowercase slug")
        if env.get("files") != seal(files):
            faults.add("ROBOT_ENV_HASH", f"{ENV_FILE} files lists every other file under {ENV} with its sha256")
    task = docs.get("env/task.json")
    produced = None
    if task is not None:
        _check_task(task, faults)
        spec = task.get("answer") if isinstance(task, dict) else None
        if not isinstance(spec, dict) or spec.get("kind") not in (*ANSWER_PRODUCES, "program"):
            faults.add("ROBOT_ENV_SCHEMA", f"env/task.json answer.kind is one of {[*ANSWER_PRODUCES, 'program']}")
        elif spec["kind"] == "program":
            produced = spec.get("produces")
            if produced not in ANSWER_PRODUCES or not isinstance(spec.get("made_by"), str) or not isinstance(spec.get("language"), str):
                faults.add("ROBOT_ENV_SCHEMA", "env/task.json a program answer names its language, made_by (the operation that runs it) and produces")
        else:
            produced = spec["kind"]
    inputs = docs.get("env/inputs.json")
    if inputs is not None:
        if not isinstance(inputs, dict) or not isinstance(inputs.get("inputs"), dict) or not isinstance(inputs.get("refs", []), list):
            faults.add("ROBOT_ENV_SCHEMA", "env/inputs.json is {inputs: {name: data}, refs: [{name, url, licence}]}")
        else:
            for ref in inputs.get("refs", []):
                if not (isinstance(ref, dict) and str(ref.get("url", "")).startswith("https://") and isinstance(ref.get("licence"), str)):
                    faults.add("ROBOT_ENV_SCHEMA", f"env/inputs.json a ref is {{name, url (https), licence}}: {ref!r}"[:300])
    score, sample = docs.get("hidden/score.json"), docs.get("hidden/sample.json")
    if score is None:
        return
    if not isinstance(score, dict) or score.get("kind") != ANSWER_KIND or score.get("metric") not in ANSWER_METRICS \
            or not _number(score.get("pass_at")):
        faults.add("ROBOT_ENV_SCHEMA", f"hidden/score.json is a {ANSWER_KIND} object with a metric of {sorted(ANSWER_METRICS)} and a pass_at")
        return
    if produced is not None and ANSWER_METRICS[score["metric"]][0] != produced:
        faults.add("ROBOT_ENV_ANSWER", f"{score['metric']} reads {ANSWER_METRICS[score['metric']][0]} and the answer produces {produced}")
    if "reference_input" in score and isinstance(inputs, dict) and score["reference_input"] not in inputs.get("inputs", {}):
        faults.add("ROBOT_ENV_NAME", f"hidden/score.json reference_input names {score['reference_input']!r}, which env/inputs.json lacks")
    if not isinstance(sample, dict) or "oracle" not in sample or "wrong" not in sample:
        faults.add("ROBOT_ENV_SCHEMA", "hidden/sample.json is {oracle, wrong}: one answer that passes and one that fails")
    elif not faults.rows:
        oracle, wrong = score_answer(files, sample["oracle"]), score_answer(files, sample["wrong"])
        if not oracle["pass"]:
            faults.add("ROBOT_ENV_ANSWER", f"the sample oracle answer does not pass: {oracle}"[:300])
        if wrong["pass"]:
            faults.add("ROBOT_ENV_ANSWER", f"the sample wrong answer passes: {wrong}"[:300])


def _check_leak(files: Mapping[str, bytes], faults: _Faults) -> None:
    hidden = {_sha(data): path for path, data in files.items() if path.startswith(HIDDEN)}
    for path, data in sorted(files.items()):
        if not path.startswith(ENV):
            continue
        if _sha(data) in hidden:
            faults.add("ROBOT_ENV_LEAK", f"{path} equals {hidden[_sha(data)]}: the policy would see the verifier's file")
        elif b"hidden/" in data:
            faults.add("ROBOT_ENV_LEAK", f"{path} names a path under {HIDDEN}")


def lint(files: Mapping[str, bytes]) -> list[dict[str, str]]:
    """Every fault of the package in ``files`` (its ``env/**`` and ``hidden/**`` by path), each ``{code, message}``
    with a code of ``RULES``. An empty list is a package whose files agree with each other. A symbolic package
    (``is_symbolic``) is checked in its own form: a graph and a goal over it, no scene, robot or reset; so is an answer package
    (``is_answer``): a prompt, inputs, a metric and a sample."""
    faults = _Faults()
    if is_answer(files):
        _lint_answer(files, faults)
        _check_leak(files, faults)
        return faults.rows
    if is_symbolic(files):
        _lint_symbolic(files, faults)
        _check_leak(files, faults)
        return faults.rows
    missing = [path for path in REQUIRED if path not in files]
    for path in missing:
        faults.add("ROBOT_ENV_MISSING", f"the package holds no {path}")
    docs: dict[str, Any] = {}
    for path in REQUIRED:
        if path in files and path.endswith(".json"):
            try:
                docs[path] = json.loads(files[path])
            except ValueError:
                faults.add("ROBOT_ENV_SCHEMA", f"{path} is not JSON")
    names = None
    if SCENE in files:
        try:
            names = scene_names(files)
        except ValueError as error:
            faults.add("ROBOT_ENV_SCENE", str(error))
    if ENV_FILE in docs:
        _check_env(docs[ENV_FILE], files, faults)
    if "env/task.json" in docs:
        _check_task(docs["env/task.json"], faults)
    frozen = episodes = None
    if "hidden/eval.json" in docs:
        episodes = _check_eval(docs["hidden/eval.json"], faults)
    if names is not None:
        for path, check in (("env/objects.json", _check_objects), ("env/robot.json", _check_robot),
                            ("env/observe.json", _check_observe), ("hidden/success.json", _check_success)):
            if path in docs:
                check(docs[path], names, faults)
        if "env/reset.json" in docs:
            frozen = _check_reset(docs["env/reset.json"], names, faults)
    held = next((path for path in (EPISODES, EPISODES_TEXT) if path in files), None)
    if held is not None:
        try:
            rows, _ = (episode_rows if held == EPISODES else episode_rows_text)(files[held])
        except ValueError as error:
            faults.add("ROBOT_ENV_EPISODES", f"{held}: {error}")
        else:
            for label, count in (("hidden/eval.json episodes", episodes), ("env/reset.json frozen.count", frozen)):
                if count is not None and count != rows:
                    faults.add("ROBOT_ENV_EPISODES", f"{held} holds {rows} rows and {label} is {count}")
    elif frozen is not None:
        faults.add("ROBOT_ENV_EPISODES", f"env/reset.json freezes {frozen} episodes and the package holds no {EPISODES}")
    _check_leak(files, faults)
    return faults.rows


def read_dir(root: Path) -> dict[str, bytes]:
    """The package files of a folder that holds ``env/`` and ``hidden/``, by path. A link is not followed."""
    files = {}
    for top in ("env", "hidden"):
        for path in sorted((root / top).rglob("*")) if (root / top).is_dir() else ():
            if path.is_file() and not path.is_symlink():
                files[path.relative_to(root).as_posix()] = path.read_bytes()
    return files


#: The benchmark forms ``render env export --to`` writes, by the module of ``exporters/`` that writes each.
EXPORTERS = {"gymnasium": "gymnasium_registration", "maniskill": "maniskill", "pddl": "pddl", "mjx": "mjx",
             "isaac-lab": "isaac_lab", "dm-control": "dm_control_suite", "roboverse": "roboverse_bundle",
             "procthor": "procthor_house", "openscenario": "openscenario"}


#: The episode forms ``render env episodes --to`` writes from a rollout record (``exporters/demonstrations.py``,
#: ``exporters/rlds.py``).
EPISODE_FORMS = ("d4rl", "lerobot", "minari", "rlds", "robomimic")


def episodes_to(files: Mapping[str, bytes], record_path: Path, form: str, target: Path, *, only_success: bool = True) -> list[str]:
    """Writes the rollout record at ``record_path`` (``out/rollouts.npz`` of ``env.rollout`` with ``record: states``)
    as the episode files of ``form`` (``EPISODE_FORMS``) under ``target`` and answers the paths written, sorted.
    The package is linted first; a form that needs what the record lacks, or a library this machine lacks, is
    refused by name and nothing is written. D4RL and Minari hold every episode that did not diverge; the others
    hold the successes unless ``only_success`` is false."""
    import importlib  # noqa: PLC0415 - exporters import this module

    import numpy  # noqa: PLC0415 - only this command needs it

    from .protocol import RenderRefusal  # noqa: PLC0415

    if form not in EPISODE_FORMS:
        raise RenderRefusal("BAD_REQUEST", f"--to is one of {', '.join(EPISODE_FORMS)}")
    faults = lint(files)
    if faults:
        raise RenderRefusal(faults[0]["code"], faults[0]["message"])
    with numpy.load(record_path) as held:
        record = {name: held[name] for name in held.files}
    demos = importlib.import_module(".exporters.demonstrations", __package__)
    if form == "robomimic":
        written = {"demo.hdf5": demos.hdf5_bytes(demos.robomimic(files, record, only_success=only_success)),
                   "notes.json": demos.notes(files, record, only_success=only_success)}
    elif form == "d4rl":
        written = {"dataset.hdf5": demos.hdf5_bytes(demos.d4rl(files, record))}
    elif form == "minari":
        tree, metadata = demos.minari(files, record)
        written = {"data/main_data.hdf5": demos.hdf5_bytes(tree), "data/metadata.json": metadata}
    elif form == "lerobot":
        written = {path: value if isinstance(value, bytes) else demos.parquet_bytes(value)
                   for path, value in demos.lerobot(files, record, only_success=only_success).items()}
    else:
        rlds = importlib.import_module(".exporters.rlds", __package__)
        written = {path: value if isinstance(value, bytes) else rlds.npz_bytes(value)
                   for path, value in rlds.rlds(files, record, only_success=only_success).items()}
    for path, data in sorted(written.items()):
        (target / path).parent.mkdir(parents=True, exist_ok=True)
        (target / path).write_bytes(data)
    return sorted(written)


def export_to(files: Mapping[str, bytes], form: str, target: Path, *, with_hidden: bool = False) -> list[str]:
    """Writes the package in ``files`` as benchmark ``form`` (``EXPORTERS``) under ``target`` and answers the paths
    written, sorted. The package is linted first and its first fault refused; an exporter refuses by name what its
    benchmark cannot say. Nothing is written on a refusal."""
    import importlib  # noqa: PLC0415 - exporters import this module

    from .protocol import RenderRefusal  # noqa: PLC0415

    if form not in EXPORTERS:
        raise RenderRefusal("BAD_REQUEST", f"--to is one of {', '.join(sorted(EXPORTERS))}")
    faults = lint(files)
    if faults:
        raise RenderRefusal(faults[0]["code"], faults[0]["message"])
    module = importlib.import_module(f".exporters.{EXPORTERS[form]}", __package__)
    written = module.export(files, with_hidden=True) if form == "gymnasium" and with_hidden else module.export(files)
    for path in written:
        if Path(path).is_absolute() or ".." in Path(path).parts:
            raise RenderRefusal("BAD_REQUEST", f"the exporter named {path}, which leaves the target")
    for path, data in sorted(written.items()):
        (target / path).parent.mkdir(parents=True, exist_ok=True)
        (target / path).write_bytes(data)
    return sorted(written)


def main(argv: Sequence[str], out: TextIO | None = None, err: TextIO | None = None) -> int:
    """``render env lint <folder>`` prints ``{pass, faults}`` and exits 0 on a pass, 2 on a fault; ``render env seal
    <folder>`` rewrites ``env/env.json``'s ``files`` table from the folder's bytes; ``render env export <folder>
    --to <form> --out <dir>`` writes that benchmark's own files from the package (``EXPORTERS`` names the forms);
    ``render env episodes <folder> --record rollouts.npz --to <form> --out <dir>`` writes a rollout record as
    episode files (``EPISODE_FORMS``), the successes only unless ``--all``; ``render env score <folder> [--answer
    a.json]`` scores an answer package's sample oracle (or the given answer) with its metric and exits 0 on a pass."""
    out, err = out or sys.stdout, err or sys.stderr
    parser = argparse.ArgumentParser(prog="render env", description="Robot environment package lint, seal and export.")
    words = parser.add_subparsers(dest="command", required=True)
    for word, text in (("lint", "check a package folder (it holds env/ and hidden/)"),
                       ("seal", "write env/env.json's files table from the folder's bytes"),
                       ("export", "write a benchmark's own files from the package"),
                       ("episodes", "write a rollout record of the package as episode files"),
                       ("score", "score an answer package's sample oracle, or --answer <file>, with its metric")):
        words.add_parser(word, help=text).add_argument("folder", type=Path)
    exporting = words.choices["export"]
    exporting.add_argument("--to", required=True, choices=sorted(EXPORTERS), help="the benchmark form")
    exporting.add_argument("--out", required=True, type=Path, help="the folder to write into")
    exporting.add_argument("--with-hidden", action="store_true",
                           help="gymnasium only: also register the evaluation id that reads hidden/")
    recording = words.choices["episodes"]
    recording.add_argument("--record", required=True, type=Path, help="out/rollouts.npz of env.rollout with record states")
    recording.add_argument("--to", required=True, choices=EPISODE_FORMS, help="the episode form")
    recording.add_argument("--out", required=True, type=Path, help="the folder to write into")
    recording.add_argument("--all", action="store_true", help="keep failed episodes too (never diverged ones)")
    words.choices["score"].add_argument("--answer", type=Path, help="a JSON file holding the produced answer")
    args = parser.parse_args(list(argv))
    try:
        files = read_dir(args.folder)
        if args.command == "seal":
            doc = json.loads(files[ENV_FILE])
            doc["files"] = seal(files)
            (args.folder / ENV_FILE).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
            out.write(json.dumps({"sealed": len(doc["files"])}) + "\n")
            return 0
        if args.command == "score":
            faults = lint(files)
            if faults:
                out.write(json.dumps({"package": str(args.folder), "pass": False, "faults": faults}, indent=2) + "\n")
                return 2
            answer = json.loads(args.answer.read_text()) if args.answer else json.loads(files["hidden/sample.json"])["oracle"]
            result = score_answer(files, answer)
            out.write(json.dumps({"package": str(args.folder), **result}, indent=2) + "\n")
            return 0 if result["pass"] else 2
        if args.command == "episodes":
            from .protocol import RenderRefusal  # noqa: PLC0415

            try:
                written = episodes_to(files, args.record, args.to, args.out, only_success=not args.all)
            except RenderRefusal as refusal:
                out.write(json.dumps({"error": refusal.doc()}, indent=2) + "\n")
                return 2
            out.write(json.dumps({"to": args.to, "out": str(args.out), "files": written}, indent=2) + "\n")
            return 0
        if args.command == "export":
            from .protocol import RenderRefusal  # noqa: PLC0415

            try:
                written = export_to(files, args.to, args.out, with_hidden=args.with_hidden)
            except RenderRefusal as refusal:
                out.write(json.dumps({"error": refusal.doc()}, indent=2) + "\n")
                return 2
            out.write(json.dumps({"to": args.to, "out": str(args.out), "files": written}, indent=2) + "\n")
            return 0
    except (OSError, KeyError, ValueError) as error:
        err.write(f"render: {args.folder}: {error}\n")
        return 2
    faults = lint(files)
    out.write(json.dumps({"package": str(args.folder), "pass": not faults, "faults": faults}, indent=2) + "\n")
    return 0 if not faults else 2
