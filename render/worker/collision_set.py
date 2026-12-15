"""``mesh.collision_set``: many meshes made collision geometry in one call, from a manifest, and one scene.

A manifest (``.json``) lists the parts of an asset or a scene::

    {"defaults": {"threshold": 0.05, "max_hulls": 16, "scale": 1.0},
     "floor": true,
     "parts": [{"mesh": "chassis.obj", "name": "chassis", "pos": [0, 0, 0.1], "free": true},
               {"mesh": "wheel.stl", "name": "wheel", "pos": [0.2, 0, 0.05], "quat": [1, 0, 0, 0],
                "threshold": 0.03, "rgba": [0.2, 0.2, 0.2, 1]}]}

Each part goes through the same steps as one ``mesh.collision`` call (``mesh_collision.build``: repair, convex
decomposition, a drop onto a floor) into ``out/parts/<name>/``, and is judged by the same checks
(``collision_check.judge``). Beside its hulls each part keeps its visual mesh (``visual.obj`` or ``visual.stl``,
the source bytes unchanged; another format falls back to the repaired solid). ``out/scene.xml`` holds every part
as one body: a visual geom (group 1, no contact, no mass) and its hull geoms (group 3), placed at ``pos``/``quat``,
with a free joint unless ``free`` is false, over an optional floor. MuJoCo must compile the scene.

``out/metrics.json`` folds each check across parts: a check passes when it passes for every part, and ``where``
names the parts that failed it; ``scene`` (blocker) is the compiled combined model. A part refused by name fails the
call's ``built`` check without stopping the other parts; a missing library refuses the call ``NOT_IN_IMAGE``.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collision_check as CC  # noqa: E402
import mesh_collision as MC  # noqa: E402
import physics as P  # noqa: E402
import physics_fit as F  # noqa: E402

rr = F.rr
SCHEMA = "render.collision_set.v1"
PARTS_MAX = 16
HULLS_MAX = 32
SUFFIXES = (".obj", ".stl", ".ply", ".glb", ".off")
VISUAL_SUFFIXES = (".obj", ".stl")
PART_KEYS = frozenset({"mesh", "name", "pos", "quat", "free", "rgba", "scale", "threshold", "max_hulls"})
BUILD_KEYS = ("scale", "threshold", "max_hulls")
NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,31}$")


def _numbers(value: Any, n: int, what: str) -> list[float]:
    if (not isinstance(value, list) or len(value) != n
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value)):
        P.fail(f"{what} is a list of {n} numbers")
    return [float(v) for v in value]


def _build_args(source: Mapping[str, Any], what: str) -> dict[str, Any]:
    args: dict[str, Any] = {}
    if "scale" in source:
        args["scale"] = float(source["scale"])
        if not 1e-6 <= args["scale"] <= 1e6:
            P.fail(f"{what}.scale is between 1e-6 and 1e6")
    if "threshold" in source:
        args["threshold"] = float(source["threshold"])
        if not 0.01 <= args["threshold"] <= 1:
            P.fail(f"{what}.threshold is between 0.01 and 1")
    if "max_hulls" in source:
        if not isinstance(source["max_hulls"], int) or not 1 <= source["max_hulls"] <= HULLS_MAX:
            P.fail(f"{what}.max_hulls is a whole number from 1 to {HULLS_MAX}")
        args["max_hulls"] = source["max_hulls"]
    return args


def read_manifest(path: Path) -> tuple[list[dict[str, Any]], bool]:
    """The manifest's parts (each with its mesh, name, placement and build arguments) and whether to add a floor."""
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        P.fail(f"the manifest does not read as JSON: {error}")
    if not isinstance(doc, dict) or not isinstance(doc.get("parts"), list) or not 1 <= len(doc["parts"]) <= PARTS_MAX:
        P.fail(f"the manifest is an object whose parts list holds 1 to {PARTS_MAX} parts")
    unknown = set(doc) - {"parts", "defaults", "floor"}
    if unknown:
        P.fail(f"the manifest has keys it does not know: {sorted(unknown)}")
    defaults = _build_args(doc.get("defaults") or {}, "defaults")
    defaults.setdefault("max_hulls", HULLS_MAX)
    parts, seen = [], set()
    for i, raw in enumerate(doc["parts"]):
        what = f"parts[{i}]"
        if not isinstance(raw, dict) or not isinstance(raw.get("mesh"), str):
            P.fail(f"{what} is an object naming its mesh")
        extra = set(raw) - PART_KEYS
        if extra:
            P.fail(f"{what} has keys it does not know: {sorted(extra)}")
        mesh = raw["mesh"]
        if mesh.startswith(("/", "-")) or ".." in Path(mesh).parts or not mesh.lower().endswith(SUFFIXES):
            P.fail(f"{what}.mesh is a {' or '.join(SUFFIXES)} file among the call's inputs, by relative name")
        if not Path(mesh).is_file():
            P.fail(f"{what}.mesh {mesh} is not among the call's inputs")
        name = raw.get("name") or re.sub(r"[^A-Za-z0-9_]", "_", Path(mesh).stem)
        if not NAME.match(name) or name in seen:
            P.fail(f"{what}.name {name!r} is a unique name of letters, digits and _, starting with a letter")
        seen.add(name)
        part = {"mesh": mesh, "name": name, "free": bool(raw.get("free", True)),
                "pos": _numbers(raw.get("pos", [0, 0, 0]), 3, f"{what}.pos"),
                "quat": _numbers(raw.get("quat", [1, 0, 0, 0]), 4, f"{what}.quat"),
                "build": {**defaults, **_build_args(raw, what)}}
        if not any(part["quat"]):
            P.fail(f"{what}.quat is not all zero")
        if "rgba" in raw:
            part["rgba"] = _numbers(raw["rgba"], 4, f"{what}.rgba")
        parts.append(part)
    return parts, bool(doc.get("floor", True))


def _fmt(values: Sequence[float]) -> str:
    return " ".join(repr(round(float(v), 9)) for v in values)


def scene_xml(parts: Sequence[Mapping[str, Any]], floor: bool) -> str:
    """One MJCF of every built part: its visual mesh (group 1, no contact) and its hulls (group 3) on one body."""
    asset, bodies = [], []
    for part in parts:
        n = part["name"]
        asset.append(f'    <mesh name="{n}_visual" file="{part["visual"]}" scale="{_fmt([part["visual_scale"]] * 3)}"/>')
        geoms = [f'      <geom name="{n}_visual" type="mesh" mesh="{n}_visual" group="1" contype="0" conaffinity="0" '
                 f'density="0"' + (f' rgba="{_fmt(part["rgba"])}"' if "rgba" in part else "") + "/>"]
        for i, hull in enumerate(part["hulls"]):
            asset.append(f'    <mesh name="{n}_hull_{i:03d}" file="{hull}"/>')
            geoms.append(f'      <geom name="{n}_hull_{i:03d}" type="mesh" mesh="{n}_hull_{i:03d}" group="3"/>')
        joint = ["      <freejoint/>"] if part["free"] else []
        bodies.append("\n".join([f'    <body name="{n}" pos="{_fmt(part["pos"])}" quat="{_fmt(part["quat"])}">',
                                 *joint, *geoms, "    </body>"]))
    ground = ['    <geom name="floor" type="plane" size="0 0 0.05" group="0"/>'] if floor else []
    return "\n".join(['<mujoco model="collision_set">', '  <compiler angle="radian"/>', "  <asset>", *asset,
                      "  </asset>", "  <worldbody>", '    <light pos="0 0 3" dir="0 0 -1"/>', *ground, *bodies,
                      "  </worldbody>", "</mujoco>"]) + "\n"


def compile_scene(path: Path) -> dict[str, Any]:
    """MuJoCo's own reading of the combined scene: bodies and geoms, or the compiler's error."""
    import mujoco  # noqa: PLC0415 - in the image with the mesh preparation set

    try:
        model = mujoco.MjModel.from_xml_path(str(path))
    except Exception as error:  # noqa: BLE001 - the compiler's message is the check's reason
        return {"compiled": False, "error": str(error)[:300]}
    return {"compiled": True, "bodies": int(model.nbody) - 1, "geoms": int(model.ngeom),
            "mass": float(model.body_mass.sum())}


def _check(cid: str, kind: str, ok: bool, value: Any, limit: Any, reason: str) -> dict[str, Any]:
    return {"id": cid, "kind": kind, "status": "pass" if ok else "fail", "value": value, "limit": limit,
            "where": [], "tool": CC.TOOL, **({} if ok else {"reason": reason})}


def fold(per_part: Mapping[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """One check per id across parts: passes when every part passed it; ``where`` names the parts that failed."""
    order: list[str] = []
    for checks in per_part.values():
        order += [c["id"] for c in checks if c["id"] not in order]
    folded = []
    for cid in order:
        rows = [(name, c) for name, checks in per_part.items() for c in checks if c["id"] == cid]
        failed = [(name, c) for name, c in rows if c["status"] != "pass"]
        check = {"id": cid, "kind": rows[0][1]["kind"], "status": "fail" if failed else "pass",
                 "value": len(rows) - len(failed), "limit": len(rows), "tool": rows[0][1].get("tool", CC.TOOL),
                 "where": [{"part": name, "reason": c.get("reason"), "value": c.get("value")} for name, c in failed]}
        if failed:
            check["reason"] = f"{len(failed)} of {len(rows)} part(s): {failed[0][0]}: {failed[0][1].get('reason')}"
        folded.append(check)
    return folded


def verb_set(spec: Mapping[str, Any], build: Callable[[Path, Path, dict], dict] = MC.build,
             compile_fn: Callable[[Path], dict] = compile_scene) -> dict[str, Any]:
    params = spec["params"]
    manifest = Path(params["manifest"])
    parts, floor = read_manifest(manifest)
    tolerances = {k: params[k] for k in ("coverage_tolerance", "excess_tolerance") if k in params}
    out = P.OUT
    out.mkdir(exist_ok=True)
    per_part: dict[str, list[dict[str, Any]]] = {}
    summary, built = [], []
    for part in parts:
        pdir = out / "parts" / part["name"]
        pdir.mkdir(parents=True, exist_ok=True)
        try:
            facts = build(Path(part["mesh"]), pdir, dict(part["build"]))
        except MC.Refused as refusal:
            if refusal.code == "NOT_IN_IMAGE":
                raise P.PhysicsFailure(f"this image has no mesh preparation set ({refusal})", "NOT_IN_IMAGE") from None
            facts = {"schema": MC.SCHEMA, "file": part["mesh"], "refused": {"code": refusal.code, "reason": str(refusal)}}
        (pdir / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
        refused = facts.get("refused")
        try:
            checks = CC.judge(facts, CC.spec_of({**tolerances, **part["build"]}))
        except CC.CollisionFactsError as error:
            checks = []
            refused = refused or {"code": "FACTS_UNREAD", "reason": str(error)}
        built_ok = not refused
        per_part[part["name"]] = [_check("built", "blocker", built_ok, built_ok, True,
                                            f"{(refused or {}).get('code')}: {(refused or {}).get('reason')}")] + checks
        row = {"name": part["name"], "mesh": part["mesh"], "folder": f"parts/{part['name']}",
               "failed": [c["id"] for c in per_part[part["name"]] if c["status"] != "pass"]}
        hulls = [f"parts/{part['name']}/{h['file']}" for h in facts.get("hulls") or [] if isinstance(h, dict)]
        if built_ok and hulls:
            suffix = Path(part["mesh"]).suffix.lower()
            if suffix in VISUAL_SUFFIXES:
                shutil.copyfile(part["mesh"], pdir / f"visual{suffix}")
                visual, scale = f"parts/{part['name']}/visual{suffix}", part["build"].get("scale", 1.0)
            else:
                visual, scale = f"parts/{part['name']}/repaired.obj", 1.0
            row.update(visual=visual, hulls=len(hulls))
            built.append({**part, "visual": visual, "visual_scale": scale, "hulls": hulls})
        summary.append(row)
    scene: dict[str, Any] = {"compiled": False, "error": "no part built"}
    if built:
        (out / "scene.xml").write_text(scene_xml(built, floor))
        scene = compile_fn(out / "scene.xml")
    checks = fold(per_part)
    want = len(built)
    checks.append(_check("scene", "blocker", scene.get("compiled") is True and scene.get("bodies") == want,
                            scene, {"bodies": want}, f"MuJoCo did not load out/scene.xml: {scene.get('error')}"
                            if scene.get("compiled") is not True else f"{scene.get('bodies')} bodies, not {want}"))
    doc = {"schema": SCHEMA, "parts": summary, "scene": scene, "floor": floor}
    (out / "parts.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    inputs = {manifest.name: P._sha(manifest), **{p["mesh"]: P._sha(Path(p["mesh"])) for p in parts}}
    here = Path(__file__).resolve()
    digest = hashlib.sha256(b"".join((here.parent / f).read_bytes() for f in
                                     ("collision_set.py", "mesh_collision.py", "collision_check.py"))).hexdigest()
    metrics = rr.metrics_doc("mesh.collision_set", inputs=inputs, checks=checks, code_digest=digest,
                             thresholds={"parts": len(parts), **CC.spec_of(tolerances)}, extra={"set": doc})
    (out / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1) + "\n")
    return {"engine": "coacd+mujoco"}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "set":
        print("usage: collision_set.py set <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: verb_set(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
