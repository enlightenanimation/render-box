"""``cad.build`` and ``model.preview`` inside the CAD interpreter (``python.cad``: build123d on OCCT, and F3D).

``cad.build``: ``cad_build.py build <script> <out> [--view V] [--size W H]`` runs the call's parametric CAD script
(build123d, Apache-2.0, on the OCCT kernel) as ``__main__`` with its own folder as the current one. The script binds
``result`` to what it made: a build123d shape (``Part``, ``Solid``, ``Compound``), a ``BuildPart`` (its ``part`` is
taken), a list of shapes (made one compound) or an OCP ``TopoDS_Shape``. This file then measures the B-rep, writes
``out/model.step`` and ``out/model.stl``, reads the STL back to see whether the file itself is watertight, draws
``out/preview.png`` with F3D (BSD-3-Clause) and writes ``out/facts.json`` (``render.cad_facts.v1``)::

    {"schema", "kernel": {"build123d", "ocp"}, "result_type",
     "valid": bool,                                   # BRepCheck_Analyzer on the whole shape
     "solids", "shells", "faces", "edges", "open_shells", # open_shells: shells whose edges do not all close
     "volume", "area", "center_of_mass": [3],         # model units (build123d: millimetres)
     "bounds": {"min": [3], "max": [3], "size": [3]} or null,
     "mesh": {"triangles", "vertices", "boundary_edges", "nonmanifold_edges", "closed", "degenerate"},
     "preview": {"file", "width", "height", "view", "backend"} or {"error"}, "build_s", "measure_s"}

``model.preview``: ``cad_build.py preview <model> <out> [--view V] [--size W H]`` draws one model file (STEP, STL,
glTF, OBJ, PLY, 3MF and the rest F3D reads) to ``out/preview.png`` and writes ``out/preview.json``.

``cad_check.py`` (standard library only) judges the facts against the call's spec. A script that raises, or binds no
shape, exits 1 with ``TOOL_FAILED <reason>`` on stderr, the traceback above it, so the call fails by name.
"""
from __future__ import annotations

import json
import math
import os
import runpy
import struct
import sys
import time
import traceback
from pathlib import Path

SCHEMA = "render.cad_facts.v1"
#: Tessellation for the STL and its watertight check: chordal deviation as a fraction of the model's diagonal, and
#: the angular deviation in radians.
LINEAR_FRACTION = 1e-3
ANGULAR = 0.2
#: Where the camera looks from, as a direction from the model's centre (Z up).
VIEWS = {"iso": (1.0, -1.0, 0.8), "front": (0.0, -1.0, 0.0), "side": (1.0, 0.0, 0.0), "top": (0.0, 0.0, 1.0)}
#: F3D's offscreen backends, tried in order: EGL (Mesa's software device on a CPU machine), OSMesa, then F3D's own
#: choice for the platform (a hidden window: GLX, WGL or Cocoa), for a native host with a display.
BACKENDS = ("egl", "osmesa", "auto")


class CadFailure(Exception):
    """A named reason the call cannot finish."""


def _round(values) -> list[float]:
    return [round(float(v), 6) for v in values]


def shape_of(result):
    """The build123d shape a script's ``result`` names (module docstring), or ``CadFailure``."""
    import build123d as bd  # noqa: PLC0415
    from OCP.TopoDS import TopoDS_Shape  # noqa: PLC0415

    if result is None:
        raise CadFailure("the script bound no result: set result = <a build123d Part, Solid or BuildPart>")
    if hasattr(result, "part") and not isinstance(result, bd.Shape):
        result = result.part
    if isinstance(result, (list, tuple)):
        if not result or not all(isinstance(r, bd.Shape) for r in result):
            raise CadFailure("result is a list: every member must be a build123d shape")
        return bd.Compound(list(result)), "list"
    if isinstance(result, TopoDS_Shape):
        return bd.Compound(result), "TopoDS_Shape"
    if not isinstance(result, bd.Shape) or result.wrapped is None or result.wrapped.IsNull():
        raise CadFailure(f"result is a {type(result).__name__}, not a build123d shape")
    return result, type(result).__name__


def measure_brep(shape) -> dict:
    """Validity, topology counts, closed shells, volume, area, centre of mass and tight bounds of the B-rep."""
    from OCP.Bnd import Bnd_Box  # noqa: PLC0415
    from OCP.BRep import BRep_Tool  # noqa: PLC0415
    from OCP.BRepBndLib import BRepBndLib  # noqa: PLC0415
    from OCP.BRepCheck import BRepCheck_Analyzer  # noqa: PLC0415
    from OCP.BRepGProp import BRepGProp  # noqa: PLC0415
    from OCP.GProp import GProp_GProps  # noqa: PLC0415

    s = shape.wrapped
    shells = shape.shells()   # build123d's lists hold each sub-shape once
    open_shells = sum(1 for shell in shells if not BRep_Tool.IsClosed_s(shell.wrapped))
    volume_props, area_props = GProp_GProps(), GProp_GProps()
    BRepGProp.VolumeProperties_s(s, volume_props)
    BRepGProp.SurfaceProperties_s(s, area_props)
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(s, box, False, False)
    bounds = None
    if not box.IsVoid():
        lo, hi = box.CornerMin(), box.CornerMax()
        lo, hi = [lo.X(), lo.Y(), lo.Z()], [hi.X(), hi.Y(), hi.Z()]
        if all(math.isfinite(v) for v in lo + hi):
            bounds = {"min": _round(lo), "max": _round(hi), "size": _round(b - a for a, b in zip(lo, hi))}
    centre = volume_props.CentreOfMass()
    return {"valid": bool(BRepCheck_Analyzer(s).IsValid()), "solids": len(shape.solids()), "shells": len(shells),
            "faces": len(shape.faces()), "edges": len(shape.edges()), "open_shells": open_shells,
            "volume": round(volume_props.Mass(), 9), "area": round(area_props.Mass(), 9),
            "center_of_mass": _round((centre.X(), centre.Y(), centre.Z())), "bounds": bounds}


def read_stl(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    """The triangles of an STL file, binary or ASCII."""
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0] if len(data) >= 84 else -1
    if 84 + 50 * n == len(data):   # binary: the size says so, whatever the header's first word
        return [tuple(struct.unpack_from("<3f", data, 84 + 50 * i + 12 + 12 * k) for k in range(3)) for i in range(n)]
    tris, corner = [], []
    for line in data.decode("ascii", "replace").splitlines():
        words = line.split()
        if words[:1] == ["vertex"]:
            corner.append(tuple(float(w) for w in words[1:4]))
            if len(corner) == 3:
                tris.append(tuple(corner))
                corner = []
    return tris


def measure_mesh(triangles) -> dict:
    """Whether a triangle soup is a closed surface: vertices welded where their coordinates are equal (OCCT meshes a
    shared edge once, so both faces carry the same points), then every edge used by exactly two triangles."""
    index: dict[tuple[float, float, float], int] = {}
    uses: dict[tuple[int, int], int] = {}
    degenerate = 0
    for tri in triangles:
        ids = [index.setdefault(tuple(round(c, 5) for c in p), len(index)) for p in tri]
        if len(set(ids)) < 3:
            degenerate += 1
            continue
        for a, b in ((ids[0], ids[1]), (ids[1], ids[2]), (ids[2], ids[0])):
            key = (a, b) if a < b else (b, a)
            uses[key] = uses.get(key, 0) + 1
    boundary = sum(1 for n in uses.values() if n == 1)
    nonmanifold = sum(1 for n in uses.values() if n > 2)
    return {"triangles": len(triangles), "vertices": len(index), "boundary_edges": boundary,
            "nonmanifold_edges": nonmanifold, "degenerate": degenerate,
            "closed": bool(triangles) and boundary == 0 and nonmanifold == 0}


def preview(model: Path, png: Path, view: str, size: tuple[int, int]) -> dict:
    """``model`` drawn by F3D offscreen to ``png``, the camera looking from ``VIEWS[view]`` at the whole model."""
    import f3d  # noqa: PLC0415

    f3d.Engine.autoload_plugins()
    engine, backend, errors = None, None, []
    for name in BACKENDS:
        try:
            engine = getattr(f3d.Engine, f"create_{name}")() if name != "auto" else f3d.Engine.create(True)
            backend = name
            break
        except Exception as error:  # noqa: BLE001 - each backend's own failure is named below
            errors.append(f"{name}: {error}")
    if engine is None:
        raise CadFailure("F3D could not start an offscreen window (" + "; ".join(errors) + ")")
    # F3D 4's option names: a light grey ground, FXAA, no grid or axes, Z up (build123d's up)
    engine.options.update({"render.background.color": [0.94, 0.94, 0.94], "render.effect.antialiasing.mode": "fxaa",
                           "render.grid.enable": False, "ui.axis": False, "scene.up_direction": [0.0, 0.0, 1.0]})
    engine.window.size = size
    engine.scene.add(str(model))
    camera = engine.window.camera
    dx, dy, dz = VIEWS[view]
    camera.focal_point = (0.0, 0.0, 0.0)
    camera.position = (dx, dy, dz)
    camera.view_up = (0.0, 1.0, 0.0) if view == "top" else (0.0, 0.0, 1.0)
    camera.reset_to_bounds(0.9)
    engine.window.render_to_image().save(str(png))
    return {"file": png.name, "width": size[0], "height": size[1], "view": view, "backend": backend}


def build(script: Path, out: Path, view: str, size: tuple[int, int]) -> dict:
    import build123d as bd  # noqa: PLC0415
    import OCP  # noqa: PLC0415

    started = time.monotonic()
    os.chdir(script.resolve().parent)
    sys.path.insert(0, str(script.resolve().parent))
    namespace = runpy.run_path(str(script.resolve()), run_name="__main__")
    shape, kind = shape_of(namespace.get("result"))
    built = time.monotonic()
    facts = {"schema": SCHEMA, "kernel": {"build123d": bd.__version__, "ocp": getattr(OCP, "__version__", None)},
             "result_type": kind, **measure_brep(shape)}
    diagonal = math.dist(facts["bounds"]["min"], facts["bounds"]["max"]) if facts["bounds"] else 1.0
    bd.export_step(shape, str(out / "model.step"))
    bd.export_stl(shape, str(out / "model.stl"), tolerance=max(diagonal * LINEAR_FRACTION, 1e-6),
                  angular_tolerance=ANGULAR)
    facts["mesh"] = measure_mesh(read_stl(out / "model.stl"))
    try:
        facts["preview"] = preview(out / "model.stl", out / "preview.png", view, size)
    except Exception as error:  # noqa: BLE001 - a preview that cannot draw is a named blocker in cad_check
        facts["preview"] = {"error": f"{type(error).__name__}: {error}"}
    facts["build_s"], facts["measure_s"] = round(built - started, 3), round(time.monotonic() - built, 3)
    return facts


def _options(argv: list[str]) -> tuple[str, tuple[int, int]]:
    view, size = "iso", (1024, 768)
    if "--view" in argv:
        view = argv[argv.index("--view") + 1]
    if "--size" in argv:
        at = argv.index("--size")
        size = (int(argv[at + 1]), int(argv[at + 2]))
    if view not in VIEWS:
        raise CadFailure(f"view is one of {sorted(VIEWS)}")
    return view, size


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[0] not in ("build", "preview"):
        print("cad_build.py build|preview <file> <out> [--view V] [--size W H]", file=sys.stderr)
        return 2
    verb, source, out = argv[0], Path(argv[1]).resolve(), Path(argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    try:
        view, size = _options(argv[3:])
        if verb == "build":
            doc, name = build(source, out, view, size), "facts.json"
        else:
            doc, name = preview(source, out / "preview.png", view, size), "preview.json"
    except CadFailure as error:
        print(f"TOOL_FAILED {error}", file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 - the caller's script: its traceback goes to the call's log
        traceback.print_exc()
        print(f"TOOL_FAILED the CAD script raised {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    (out / name).write_text(json.dumps(doc, sort_keys=True, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
