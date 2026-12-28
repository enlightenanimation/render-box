"""``contact.drake``: grasp and friction checks with a contact that has an area. Drake's MultibodyPlant steps an MJCF,
URDF or SDF model whose shapes are given hydroelastic stiffness, so two flat faces meet over a patch with a pressure
across it, not at a few points: a held object turns against the patch's friction, and a box starts to slide at the
angle its friction says. The scene file gives stiffness and friction by shape, constant joint forces (a grip), a tilt,
what to watch, and, for a slide test, the angles to search. CPU only, by Drake's design.

Drake combines two shapes' frictions a and b as 2ab / (a + b); MuJoCo takes the larger. So a model tuned in MuJoCo can
slip here, and each watched pair's friction is reported."""
from __future__ import annotations

import fnmatch
import json
import math
import re
import sys
from importlib import metadata
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
#: Where the image keeps Drake's wheel, apart from the graphics Python that imports it.
DRAKE = Path("/opt/tools/drake")
STEPS_MAX, SAMPLES, SEARCH_MAX = 200_000, 400, 24
SURFACE = {"friction": 0.5, "modulus": 1e7, "rigid": False, "dissipation": 5.0, "resolution_m": 0.01}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The run gave no result worth using."""


def _number(v: Any, lo: float, hi: float) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi


def read_scene(name: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(name).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"params.scene is not a readable JSON file: {error}") from None
    known = {"surface", "surfaces", "weld", "start", "forces", "tilt", "time", "watch", "slide"}
    if not isinstance(doc, dict) or set(doc) - known:
        raise Refusal(f"the scene file is an object of {', '.join(sorted(known))}")
    ranges = {"friction": (0, 5), "modulus": (1e3, 1e12), "dissipation": (0, 1e4), "resolution_m": (1e-4, 1)}
    for where, props in [("surface", doc.setdefault("surface", {})), *doc.setdefault("surfaces", {}).items()]:
        if not isinstance(props, dict) or set(props) - set(SURFACE):
            raise Refusal(f"scene {where}: a surface has {', '.join(SURFACE)}")
        for k, v in props.items():
            if k in ranges and not _number(v, *ranges[k]):
                raise Refusal(f"scene {where}.{k} is a number from {ranges[k][0]:g} to {ranges[k][1]:g}")
    run = doc.setdefault("time", {})
    for k, v, lo, hi in (("seconds", 1.0, 0.01, 60), ("dt", 0.001, 1e-5, 0.01), ("settle_s", 0.2, 0, 59)):
        if not _number(run.setdefault(k, v), lo, hi):
            raise Refusal(f"scene.time.{k} is a number from {lo:g} to {hi:g}")
    if run["settle_s"] >= run["seconds"] or run["seconds"] / run["dt"] > STEPS_MAX:
        raise Refusal(f"scene.time: settle_s is under seconds, and seconds / dt is at most {STEPS_MAX}")
    watch = doc.setdefault("watch", [])
    if "slide" in doc:
        s = doc["slide"]
        if not isinstance(s, dict) or not {"body", "on"} <= set(s) or set(s) - {"body", "on", "axis", "lo", "hi", "tol", "slip_m"}:
            raise Refusal("scene.slide is {body, on, axis, lo, hi, tol, slip_m}: the angles in degrees to search for body's first slide on on")
        for k, v in (("axis", [0, 1, 0]), ("lo", 0.0), ("hi", 80.0), ("tol", 0.25), ("slip_m", 0.001)):
            s.setdefault(k, v)
        if not (_number(s["lo"], 0, 89) and _number(s["hi"], 0, 89) and s["lo"] < s["hi"] and _number(s["tol"], 0.02, 10) and _number(s["slip_m"], 1e-6, 1)):
            raise Refusal("scene.slide: 0 <= lo < hi <= 89 and tol 0.02 to 10, in degrees; slip_m over 0")
        if "tilt" in doc:
            raise Refusal("scene.slide finds the tilt itself: leave scene.tilt out")
        if not watch:
            watch.append({"body": s["body"], "on": s["on"]})
    if not watch or not all(isinstance(w, dict) and set(w) == {"body", "on"} for w in watch):
        raise Refusal("scene.watch lists what to measure: {body, on}, on another body or world")
    tilt = doc.get("tilt")
    if tilt is not None and not (isinstance(tilt, dict) and set(tilt) == {"axis", "degrees"} and _number(tilt["degrees"], -180, 180)):
        raise Refusal("scene.tilt is {axis, degrees}: the whole scene turned about a world axis")
    for axis in [d["axis"] for d in (tilt, doc.get("slide")) if d]:
        if not (isinstance(axis, list) and len(axis) == 3 and all(_number(v, -1e6, 1e6) for v in axis) and any(axis)):
            raise Refusal("a tilt's axis is three numbers, not all 0")
    return doc


def tilted_gravity(axis: Any, degrees: float) -> list[float]:
    """Gravity seen from a scene turned by ``degrees`` about ``axis``: the scene stays, gravity turns the other way."""
    n = math.sqrt(sum(v * v for v in axis))
    k, a = [v / n for v in axis], math.radians(-degrees)
    g = (0.0, 0.0, -9.81)
    cross = (k[1] * g[2] - k[2] * g[1], k[2] * g[0] - k[0] * g[2], k[0] * g[1] - k[1] * g[0])
    dot = sum(p * q for p, q in zip(k, g))
    return [g[i] * math.cos(a) + cross[i] * math.sin(a) + k[i] * dot * (1 - math.cos(a)) for i in range(3)]


def named(model: str) -> str:
    """``model``, or a copy beside it with a name where an MJCF has none: MuJoCo needs no model name and Drake does."""
    if not model.lower().endswith(".xml"):
        return model
    path = Path(model)
    text = path.read_text(errors="replace")
    head = re.search(r"<mujoco\b[^>]*>", text)
    if head is None or re.search(r"\bmodel\s*=", head.group()):
        return model
    copy = path.with_name(path.stem + ".named.xml")
    copy.write_text(text[:head.start()] + '<mujoco model="model"' + text[head.start() + len("<mujoco"):])
    return str(copy)


def pair_friction(a: float, b: float) -> float:
    return 2 * a * b / (a + b) if a + b else 0.0


def _drake() -> Any:
    if DRAKE.is_dir() and str(DRAKE) not in sys.path:
        sys.path.append(str(DRAKE))
    try:
        import numpy as np
        from pydrake import geometry, math as dmath
        from pydrake.multibody import parsing, plant, tree
        from pydrake.systems import analysis, framework
    except ImportError as error:
        raise Absent("contact.drake needs Drake (pydrake), which only the hosted image holds. Here, run the same model with "
                     "physics.run: give the held shapes friction, condim 4 and priority 1, set the option cone to elliptic "
                     f"with impratio 10, and read the slip from the trace ({error})") from None
    return {"np": np, "version": metadata.version("drake"), "geometry": geometry, "math": dmath,
            "parsing": parsing, "plant": plant, "tree": tree, "analysis": analysis, "framework": framework}


class Bench:
    """The model built once for one gravity, with the scene's surfaces, welds, joint starts and forces."""

    def __init__(self, dk: Mapping[str, Any], model: str, scene: Mapping[str, Any], gravity: Any) -> None:
        self.dk, self.scene, self.np = dk, scene, dk["np"]
        mp, geo = dk["plant"], dk["geometry"]
        builder = dk["framework"].DiagramBuilder()
        config = mp.MultibodyPlantConfig(time_step=scene["time"]["dt"], contact_model="hydroelastic_with_fallback",
                                         discrete_contact_approximation="lagged")
        self.plant, self.graph = mp.AddMultibodyPlant(config, builder)
        try:
            dk["parsing"].Parser(self.plant).AddModels(named(model))
        except Exception as error:                             # Drake's parser raises its own kinds of RuntimeError
            raise Refusal(f"Drake cannot read params.model: {str(error)[:300]}") from None
        for name in scene.get("weld", []):
            self.plant.WeldFrames(self.plant.world_frame(), self.body(name).body_frame())
        self.friction: dict[Any, float] = {}
        self.surfaces()
        self.plant.mutable_gravity_field().set_gravity_vector(self.np.asarray(gravity, float))
        self.plant.Finalize()
        self.diagram = builder.Build()
        self.geo = geo

    def body(self, name: str) -> Any:
        if name == "world":
            return self.plant.world_body()
        if not self.plant.HasBodyNamed(name):
            tree = self.dk["tree"]
            names = [self.plant.get_body(tree.BodyIndex(i)).name() for i in range(self.plant.num_bodies())]
            raise Refusal(f"the model has no body {name!r}; it has {', '.join(names[:20])}")
        return self.plant.GetBodyByName(name)

    def joint(self, name: str) -> Any:
        if not self.plant.HasJointNamed(name):
            names = [self.plant.get_joint(j).name() for j in self.plant.GetJointIndices()]
            raise Refusal(f"the model has no joint {name!r}; it has {', '.join(names[:20])}")
        joint = self.plant.GetJointByName(name)
        if joint.num_velocities() != 1:
            raise Refusal(f"joint {name!r} does not move along one axis: name a hinge or a slide")
        return joint

    def surfaces(self) -> None:
        """Every collision shape's stiffness and friction: the scene's own for the shapes its names match, then
        ``surface``, then the model's friction and this file's defaults."""
        geo, inspector, source = self.dk["geometry"], self.graph.model_inspector(), self.plant.get_source_id()
        tree, used = self.dk["tree"], set()
        for i in range(self.plant.num_bodies()):
            body = self.plant.get_body(tree.BodyIndex(i))
            for gid in self.plant.GetCollisionGeometriesForBody(body):
                name = inspector.GetName(gid).split("::")[-1]
                props = dict(SURFACE)
                old = inspector.GetProximityProperties(gid)
                if old is not None and old.HasProperty("material", "coulomb_friction"):
                    props["friction"] = float(old.GetProperty("material", "coulomb_friction").static_friction())
                props.update(self.scene["surface"])
                for pattern, own in self.scene["surfaces"].items():
                    if fnmatch.fnmatchcase(name, pattern) or fnmatch.fnmatchcase(body.name(), pattern):
                        props.update(own)
                        used.add(pattern)
                self.friction[gid] = props["friction"]
                new = geo.ProximityProperties()
                geo.AddContactMaterial(dissipation=props["dissipation"], point_stiffness=None,
                                       friction=self.dk["plant"].CoulombFriction(props["friction"], props["friction"]), properties=new)
                shape = inspector.GetShape(gid)
                flat = isinstance(shape, geo.HalfSpace)
                if props["rigid"] or isinstance(shape, geo.Mesh):   # Drake makes a surface mesh rigid only
                    if flat:
                        geo.AddRigidHydroelasticProperties(new)
                    else:
                        geo.AddRigidHydroelasticProperties(props["resolution_m"], new)
                elif flat:
                    geo.AddCompliantHydroelasticPropertiesForHalfSpace(0.05, props["modulus"], new)
                else:
                    geo.AddCompliantHydroelasticProperties(props["resolution_m"], props["modulus"], new)
                self.graph.AssignRole(source, gid, new, geo.RoleAssign.kReplace)
        lost = sorted(set(self.scene["surfaces"]) - used)
        if lost:
            raise Refusal(f"scene.surfaces names {lost[0]!r}, which matches no shape and no body of the model")

    def pairs(self, body: Any, on: Any) -> list[float]:
        """The friction Drake gives each pair of these two bodies' shapes, least and greatest."""
        own = [self.friction[g] for g in self.plant.GetCollisionGeometriesForBody(body)]
        other = [self.friction[g] for g in self.plant.GetCollisionGeometriesForBody(on)]
        found = [pair_friction(a, b) for a in own for b in other]
        return [round(min(found), 4), round(max(found), 4)] if found else []

    def touch(self, context: Any, body: Any, on: Any) -> dict[str, float]:
        """The contact between two bodies now: total normal and friction force, patch area and greatest pressure."""
        np, inspector = self.np, self.graph.model_inspector()
        found = self.plant.get_contact_results_output_port().Eval(context)
        want = {int(body.index()), int(on.index())}
        normal, shear, area, peak, points = 0.0, 0.0, 0.0, 0.0, 0

        def owner(gid: Any) -> int:
            return int(self.plant.GetBodyFromFrameId(inspector.GetFrameId(gid)).index())

        for i in range(found.num_hydroelastic_contacts()):
            info = found.hydroelastic_contact_info(i)
            patch = info.contact_surface()
            if {owner(patch.id_M()), owner(patch.id_N())} != want:
                continue
            tri = patch.is_triangle()
            mesh, field = (patch.tri_mesh_W(), patch.tri_e_MN()) if tri else (patch.poly_mesh_W(), patch.poly_e_MN())
            force = np.asarray(info.F_Ac_W().translational())
            push = np.zeros(3)
            for f in range(mesh.num_faces() if hasattr(mesh, "num_faces") else mesh.num_elements()):
                push += mesh.area(f) * np.asarray(mesh.face_normal(f))
            push /= max(float(np.linalg.norm(push)), 1e-12)
            along = float(force @ push)
            normal += abs(along)
            shear += float(np.linalg.norm(force - along * push))
            area += float(patch.total_area())
            peak = max(peak, max(float(field.EvaluateAtVertex(v)) for v in range(mesh.num_vertices())))
        for i in range(found.num_point_pair_contacts()):
            info = found.point_pair_contact_info(i)
            if {int(info.bodyA_index()), int(info.bodyB_index())} != want:
                continue
            force, n = np.asarray(info.contact_force()), np.asarray(info.point_pair().nhat_BA_W)
            along = float(force @ n)
            normal, shear, points = normal + abs(along), shear + float(np.linalg.norm(force - along * n)), points + 1
        return {"normal_n": normal, "friction_n": shear, "area_m2": area, "peak_pa": peak, "points": points}

    def run(self, seconds: float, settle: float, samples: int, stop_at: float | None = None) -> dict[str, Any]:
        """Steps the scene and reads each watched pair. A body's slip is how far it moved in the other's frame since
        ``settle``; ``stop_at`` ends the run once a slip passes it."""
        np, plant = self.np, self.plant
        sim = self.dk["analysis"].Simulator(self.diagram)
        root = sim.get_mutable_context()
        context = plant.GetMyMutableContextFromRoot(root)
        for name, q in self.scene.get("start", {}).items():
            plant.SetPositions(context, self._with(plant.GetPositions(context), self.joint(name).position_start(), q))
        push = np.zeros(plant.num_velocities())
        for name, force in self.scene.get("forces", {}).items():
            push[self.joint(name).velocity_start()] = float(force)
        plant.get_applied_generalized_force_input_port().FixValue(context, push)
        pairs = [(self.body(w["body"]), self.body(w["on"])) for w in self.scene["watch"]]
        sim.Initialize()
        rows: list[list[dict[str, float]]] = []
        start: list[Any] | None = None
        times = np.unique(np.concatenate([np.linspace(0, seconds, samples), [settle]]))
        clock = []
        for t in times:
            try:
                sim.AdvanceTo(float(t))
            except RuntimeError as error:
                raise Failure(f"Drake stopped at {t:.4f} s: {str(error)[:300]}: give softer surfaces (modulus) or a smaller dt") from None
            poses = [plant.CalcRelativeTransform(context, on.body_frame(), body.body_frame()) for body, on in pairs]
            if not all(np.isfinite(p.translation()).all() for p in poses):
                raise Failure(f"the state at {t:.4f} s is not finite: give a smaller dt")
            if start is None and t >= settle - 1e-12:
                start = poses
            row = []
            for (body, on), pose, first in zip(pairs, poses, start or poses):
                turned = first.rotation().inverse().multiply(pose.rotation()).ToAngleAxis().angle()
                row.append({"slip_m": float(np.linalg.norm(pose.translation() - first.translation())),
                            "turn_deg": math.degrees(abs(float(turned))), **self.touch(context, body, on)})
            rows.append(row)
            clock.append(float(t))
            if stop_at is not None and row[0]["slip_m"] > stop_at:
                break
        return {"t": clock, "rows": rows}

    def _with(self, q: Any, at: int, value: Any) -> Any:
        if not _number(value, -1e6, 1e6):
            raise Refusal("scene.start gives each joint one number")
        q = self.np.array(q)
        q[at] = value
        return q


def check(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    scene = read_scene(str(params["scene"]))
    if not all(_number(v, -1e6, 1e6) for v in scene.get("forces", {}).values()):
        raise Refusal("scene.forces gives each joint one number, in newtons or newton metres")
    dk = _drake()
    model, run = str(params["model"]), scene["time"]
    report: dict[str, Any] = {"op": "contact.drake", "drake": dk["version"], "contact": "hydroelastic", "dt": run["dt"]}
    tilt = scene.get("tilt")
    gravity = tilted_gravity(tilt["axis"], tilt["degrees"]) if tilt else [0.0, 0.0, -9.81]
    if "slide" in scene:
        s = scene["slide"]
        lo, hi, tried = float(s["lo"]), float(s["hi"]), []

        def slides(angle: float) -> bool:
            got = Bench(dk, model, scene, tilted_gravity(s["axis"], angle)).run(run["seconds"], run["settle_s"], 60, s["slip_m"])
            tried.append({"degrees": round(angle, 4), "slip_m": round(got["rows"][-1][0]["slip_m"], 7)})
            return got["rows"][-1][0]["slip_m"] > s["slip_m"]

        if slides(lo):
            raise Failure(f"{s['body']} already moves on {s['on']} at {lo:g} degrees: it rolls, tips or was dropped; lower slide.lo or raise time.settle_s")
        if not slides(hi):
            raise Failure(f"{s['body']} still holds on {s['on']} at {hi:g} degrees: raise slide.hi or lower the friction")
        while hi - lo > s["tol"] and len(tried) < SEARCH_MAX:
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if slides(mid) else (mid, hi)
        report["slide"] = {"body": s["body"], "on": s["on"], "degrees": round((lo + hi) / 2, 4), "holds_at": round(lo, 4),
                           "slides_at": round(hi, 4), "tried": tried}
        gravity = tilted_gravity(s["axis"], lo)                # the traces below are of the steepest angle that held
    bench = Bench(dk, model, scene, gravity)
    got = bench.run(run["seconds"], run["settle_s"], SAMPLES)
    first = next(i for i, t in enumerate(got["t"]) if t >= run["settle_s"] - 1e-12)
    pairs = []
    for i, w in enumerate(scene["watch"]):
        rows = [r[i] for r in got["rows"]]
        mu, last = bench.pairs(bench.body(w["body"]), bench.body(w["on"])), rows[-1]
        pairs.append({**w, "pair_friction": mu, "slip_m": round(last["slip_m"], 8), "slip_max_m": round(max(r["slip_m"] for r in rows[first:]), 8),
                      "turn_deg": round(last["turn_deg"], 5), "normal_n": round(last["normal_n"], 4), "friction_n": round(last["friction_n"], 4),
                      "area_m2": round(last["area_m2"], 8), "peak_pa": round(last["peak_pa"], 2), "points": last["points"],
                      # 1 is the edge of sliding; above it the pair already slides
                      "friction_used": round(last["friction_n"] / (mu[0] * last["normal_n"]), 4) if mu and mu[0] * last["normal_n"] > 0 else None})
    report["pairs"] = pairs
    if any(p["points"] for p in pairs):
        report["warning"] = ("a pair met at points, not over a patch, so its slide angle and turning are not to be trusted: two rigid shapes "
                             "(a mesh is always rigid here) have no patch; make one of them a primitive shape that is not rigid")
    report["read"] = ("engineering grade only where the surfaces' modulus and friction are measured ones; halve dt and "
                      "resolution_m once and compare before quoting a pressure")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "contact.json").write_text(json.dumps(report, indent=1) + "\n")
    names = ("slip_m", "turn_deg", "normal_n", "friction_n", "area_m2", "peak_pa")
    with (OUT / "contact.csv").open("w") as f:
        f.write(",".join(["t", *(f"{w['body']}|{w['on']}|{n}" for w in scene["watch"] for n in names)]) + "\n")
        for t, row in zip(got["t"], got["rows"]):
            f.write(",".join([f"{t:.5f}", *(f"{r[n]:.6g}" for r in row for n in names)]) + "\n")
    return {"pairs": len(pairs), "slip_max_m": max(p["slip_max_m"] for p in pairs),
            **({"slide_degrees": report["slide"]["degrees"]} if "slide" in report else {})}
