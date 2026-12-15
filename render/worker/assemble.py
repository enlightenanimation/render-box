"""``physics.assemble``: an assembly with joints from part meshes, as MuJoCo MJCF and as URDF. The call's assembly file
names each part's mesh (an STL or OBJ, such as cad.build writes), its density and its parent, and the joint that
holds it to the parent (fixed, hinge or slide, an axis, an anchor point in assembly coordinates, limits). Each part's
mass, centre of mass and inertia tensor come from its closed mesh by the signed-tetrahedron integrals, so the model
moves as the parts weigh. A part with no parent is the base (fixed to the world, or free with ``free_base``). An open
or inside-out mesh, a cycle, or a second base refuses the call. A closed chain (a four-bar, a parallel gripper, a
delta) is a tree plus ``loops``: each loop joins two parts at one anchor point with a MuJoCo ``connect`` equality, a
ball joint the solver holds to its ``solref`` stiffness, with a site on each side at the anchor so physics.run can
measure how far the loop opens. URDF holds trees only, so loops are written in the MJCF and the report alone.
Standard library only."""
from __future__ import annotations

import json
import re
import struct
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
PARTS_MAX, TRIANGLES_MAX, LOOPS_MAX = 64, 400_000, 16
JOINTS = ("fixed", "hinge", "slide")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The assembly gave no result worth using."""


def triangles(path: str) -> list[tuple[tuple[float, ...], ...]]:
    """The mesh's triangles: binary or ASCII STL, or OBJ (faces fanned into triangles)."""
    data = Path(path).read_bytes()
    tris = []
    if path.lower().endswith(".obj"):
        vs = []
        for line in data.decode("utf-8", "replace").splitlines():
            bits = line.split()
            if bits[:1] == ["v"]:
                vs.append(tuple(float(b) for b in bits[1:4]))
            elif bits[:1] == ["f"]:
                idx = [int(b.split("/")[0]) for b in bits[1:]]
                idx = [i - 1 if i > 0 else len(vs) + i for i in idx]
                tris += [(vs[idx[0]], vs[idx[k]], vs[idx[k + 1]]) for k in range(1, len(idx) - 1)]
    elif data[:5].lower() == b"solid" and b"facet" in data[:400]:
        nums = [tuple(float(x) for x in m) for m in re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)]
        tris = [tuple(nums[i:i + 3]) for i in range(0, len(nums) - 2, 3)]
    else:
        count = struct.unpack_from("<I", data, 80)[0]
        if len(data) < 84 + 50 * count:
            raise Refusal(f"{path} is not a whole STL ({count} triangles named)")
        for k in range(count):
            v = struct.unpack_from("<12f", data, 84 + 50 * k)
            tris.append((v[3:6], v[6:9], v[9:12]))
    if not tris or len(tris) > TRIANGLES_MAX:
        raise Refusal(f"{path} has {len(tris)} triangles; 1 to {TRIANGLES_MAX}")
    return tris


def mass_properties(tris, density: float) -> dict[str, Any]:
    """Volume, mass, centre of mass and the inertia tensor about the centre of mass of a closed, outward mesh
    (Tonon's tetrahedron integrals summed over the triangles with the origin as the fourth corner)."""
    vol = 0.0
    c = [0.0, 0.0, 0.0]
    s = [[0.0] * 3 for _ in range(3)]       # second moments: integral of x_i x_j over the volume
    for a, b, d in tris:
        v6 = (a[0] * (b[1] * d[2] - b[2] * d[1]) - a[1] * (b[0] * d[2] - b[2] * d[0]) + a[2] * (b[0] * d[1] - b[1] * d[0]))
        vol += v6 / 6
        for i in range(3):
            c[i] += v6 / 24 * (a[i] + b[i] + d[i])
            for j in range(3):
                s[i][j] += v6 / 120 * (a[i] * a[j] + b[i] * b[j] + d[i] * d[j] + (a[i] + b[i] + d[i]) * (a[j] + b[j] + d[j]))
    if vol <= 1e-12:
        raise Refusal("a mesh encloses no volume: it is open or its triangles face inward")
    com = [ci / vol for ci in c]
    mass = density * vol
    inertia = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            sij = density * (s[i][j] - vol * com[i] * com[j])
            inertia[i][j] = -sij if i != j else 0.0
    for i in range(3):
        a, b = (i + 1) % 3, (i + 2) % 3
        inertia[i][i] = density * ((s[a][a] - vol * com[a] ** 2) + (s[b][b] - vol * com[b] ** 2))
    return {"volume": vol, "mass": mass, "com": com, "inertia": inertia}


def _f(v: float) -> str:
    return f"{v:.6g}"


def _v(vs) -> str:
    return " ".join(_f(v) for v in vs)


def assemble(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"assembly", "meshes", "free_base", "scale"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    try:
        spec = json.loads(Path(str(params["assembly"])).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"params.assembly is not a readable JSON file: {error}") from None
    parts = spec.get("parts") if isinstance(spec, dict) else None
    if not isinstance(parts, list) or not 1 <= len(parts) <= PARTS_MAX:
        raise Refusal(f"the assembly file has a parts list of 1 to {PARTS_MAX}")
    scale = float(params.get("scale", 1.0))
    names = [p.get("name") for p in parts]
    if len(set(names)) != len(names) or not all(isinstance(n, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n) for n in names):
        raise Refusal("every part has its own name of letters, digits and underscores")
    bases = [p["name"] for p in parts if not p.get("parent")]
    if len(bases) != 1:
        raise Refusal(f"one part has no parent (the base); this assembly has {len(bases)}")
    by = {p["name"]: p for p in parts}
    for p in parts:
        seen, at = set(), p
        while at.get("parent"):
            if at["parent"] not in by:
                raise Refusal(f"part {at['name']} names parent {at['parent']!r}, which is not a part")
            if at["name"] in seen:
                raise Refusal(f"the parts form a cycle through {at['name']}")
            seen.add(at["name"])
            at = by[at["parent"]]
        if p.get("parent"):
            j = p.get("joint") or {}
            if j.get("type", "fixed") not in JOINTS:
                raise Refusal(f"part {p['name']}: joint type is one of {', '.join(JOINTS)}")
            if j.get("type", "fixed") != "fixed" and not (isinstance(j.get("axis"), list) and len(j["axis"]) == 3):
                raise Refusal(f"part {p['name']}: a {j['type']} joint has an axis of three numbers")
    props, rows = {}, []
    for p in parts:
        mesh = str(p.get("mesh", ""))
        if mesh not in (params.get("meshes") or []):
            raise Refusal(f"part {p['name']}: mesh {mesh!r} is not one of params.meshes")
        tris = [tuple(tuple(x * scale for x in v) for v in t) for t in triangles(mesh)]
        density = float(p.get("density", 1000.0))
        if not 1 <= density <= 25_000:
            raise Refusal(f"part {p['name']}: density is 1 to 25000 kg/m3")
        props[p["name"]] = mass_properties(tris, density)
    loops = spec.get("loops") or []
    if not isinstance(loops, list) or len(loops) > LOOPS_MAX:
        raise Refusal(f"loops is a list of at most {LOOPS_MAX} {{a, b, anchor, solref}}")
    sites: dict[str, list[tuple[str, list[float]]]] = {}
    for k, lp in enumerate(loops):
        if not isinstance(lp, dict) or lp.get("a") not in by or lp.get("b") not in by or lp["a"] == lp["b"]:
            raise Refusal(f"loops[{k}] joins two different parts by name: a and b")
        anchor = lp.get("anchor")
        if not (isinstance(anchor, list) and len(anchor) == 3 and all(isinstance(x, (int, float)) for x in anchor)):
            raise Refusal(f"loops[{k}].anchor is a point of three numbers in assembly coordinates")
        ref = lp.get("solref", [0.002, 1.0])
        if not (isinstance(ref, list) and len(ref) == 2 and all(isinstance(x, (int, float)) and x > 0 for x in ref)):
            raise Refusal(f"loops[{k}].solref is [time constant, damping ratio], both above 0")
        for side in ("a", "b"):
            sites.setdefault(lp[side], []).append((f"loop{k}_{side}", [float(x) for x in anchor]))
    children: dict[str, list[str]] = {}
    for p in parts:
        if p.get("parent"):
            children.setdefault(p["parent"], []).append(p["name"])
    model = str(spec.get("name", "assembly")).replace('"', "")
    mj = [f'<mujoco model="{model}">', '  <compiler angle="radian" meshdir="."/>', "  <asset>"]
    mj += [f'    <mesh name="{p["name"]}_mesh" file="{p["mesh"]}" scale="{_f(scale)} {_f(scale)} {_f(scale)}"/>' for p in parts]
    mj += ["  </asset>", "  <worldbody>"]
    urdf = [f'<robot name="{model}">', '  <link name="world"/>']

    def anchor_of(name: str) -> list[float]:
        return [float(x) for x in ((by[name].get("joint") or {}).get("anchor") or [0, 0, 0])]

    def frame_of(name: str) -> list[float]:
        # a body's frame in assembly coordinates: its joint anchor; the base's frame is the assembly's origin, which
        # base_pos then places in the world
        return anchor_of(name) if by[name].get("parent") else [0.0, 0.0, 0.0]

    def body(name: str, depth: int) -> None:
        p, m = by[name], props[name]
        pad = "  " * depth
        pos = frame_of(name)
        ppos = frame_of(p["parent"]) if p.get("parent") else [0.0, 0.0, 0.0]
        local = [a - b for a, b in zip(pos, ppos)] if p.get("parent") else [float(x) for x in spec.get("base_pos", [0, 0, 0])]
        # Each body's frame sits at its joint anchor, so the mesh (drawn in assembly coordinates) is offset back.
        mj.append(f'{pad}<body name="{name}" pos="{_v(local)}">')
        i = m["inertia"]
        mj.append(f'{pad}  <inertial pos="{_v([c - a for c, a in zip(m["com"], pos)])}" mass="{_f(m["mass"])}" '
                  f'fullinertia="{_v([i[0][0], i[1][1], i[2][2], i[0][1], i[0][2], i[1][2]])}"/>')
        j = p.get("joint") or {}
        if not p.get("parent") and params.get("free_base"):
            mj.append(f'{pad}  <freejoint name="{name}_free"/>')
        elif p.get("parent") and j.get("type", "fixed") != "fixed":
            limited = f' range="{_v(j["range"])}" limited="true"' if j.get("range") else ""
            mj.append(f'{pad}  <joint name="{name}_joint" type="{j["type"]}" axis="{_v(j["axis"])}"{limited} '
                      f'damping="{_f(float(j.get("damping", 0.1)))}"/>')
        mj.append(f'{pad}  <geom type="mesh" mesh="{name}_mesh" pos="{_v([-a for a in pos])}" contype="1" conaffinity="1"/>')
        for site, at in sites.get(name, []):
            mj.append(f'{pad}  <site name="{site}" pos="{_v([x - a for x, a in zip(at, pos)])}" size="0.005"/>')
        for child in children.get(name, []):
            body(child, depth + 1)
        mj.append(f"{pad}</body>")
        kind = {"fixed": "fixed", "hinge": "revolute" if j.get("range") else "continuous", "slide": "prismatic"}[j.get("type", "fixed")]
        if not p.get("parent"):
            kind = "floating" if params.get("free_base") else "fixed"
        urdf.append(f'  <link name="{name}">')
        urdf.append(f'    <inertial><origin xyz="{_v([c - a for c, a in zip(m["com"], pos)])}"/><mass value="{_f(m["mass"])}"/>'
                    f'<inertia ixx="{_f(i[0][0])}" ixy="{_f(i[0][1])}" ixz="{_f(i[0][2])}" iyy="{_f(i[1][1])}" '
                    f'iyz="{_f(i[1][2])}" izz="{_f(i[2][2])}"/></inertial>')
        for tag in ("visual", "collision"):
            urdf.append(f'    <{tag}><origin xyz="{_v([-a for a in pos])}"/><geometry><mesh filename="{p["mesh"]}" '
                        f'scale="{_v([scale] * 3)}"/></geometry></{tag}>')
        urdf.append("  </link>")
        urdf.append(f'  <joint name="{name}_joint" type="{kind}"><parent link="{p.get("parent") or "world"}"/>'
                    f'<child link="{name}"/><origin xyz="{_v(local)}"/>'
                    + (f'<axis xyz="{_v(j["axis"])}"/>' if kind in ("revolute", "continuous", "prismatic") else "")
                    + (f'<limit lower="{_f(j["range"][0])}" upper="{_f(j["range"][1])}" effort="{_f(float(j.get("effort", 100)))}" '
                       f'velocity="{_f(float(j.get("velocity", 10)))}"/>' if kind in ("revolute", "prismatic") and j.get("range") else "")
                    + "</joint>")
        rows.append({"name": name, "parent": p.get("parent"), "joint": kind, "mass": round(m["mass"], 6),
                     "volume": round(m["volume"], 9), "com": [round(x, 6) for x in m["com"]],
                     "inertia": [[round(x, 9) for x in r] for r in i]})

    body(bases[0], 2)
    mj.append("  </worldbody>")
    if loops:
        mj.append("  <equality>")
        for k, lp in enumerate(loops):
            at = [float(x) - a for x, a in zip(lp["anchor"], frame_of(lp["a"]))]
            mj.append(f'    <connect name="loop{k}" body1="{lp["a"]}" body2="{lp["b"]}" anchor="{_v(at)}" '
                      f'solref="{_v(lp.get("solref", [0.002, 1.0]))}"/>')
        mj.append("  </equality>")
        # parts that meet at a loop's anchor would otherwise collide there for ever
        mj.append("  <contact>")
        mj += [f'    <exclude body1="{lp["a"]}" body2="{lp["b"]}"/>' for lp in loops]
        mj.append("  </contact>")
    mj.append("</mujoco>")
    urdf.append("</robot>")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "assembly.xml").write_text("\n".join(mj) + "\n")
    (OUT / "assembly.urdf").write_text("\n".join(urdf) + "\n")
    total = sum(r["mass"] for r in rows)
    report = {"op": "physics.assemble", "parts": rows, "total_mass": round(total, 6),
              "joints": [r["name"] for r in rows if r["joint"] not in ("fixed", "floating")],
              "loops": [{"name": f"loop{k}", "a": lp["a"], "b": lp["b"], "anchor": [float(x) for x in lp["anchor"]],
                         "sites": [f"loop{k}_a", f"loop{k}_b"]} for k, lp in enumerate(loops)],
              "tree_dof": sum(1 for r in rows if r["joint"] not in ("fixed", "floating")),
              "loop_constraints": 3 * len(loops),
              "urdf_note": "URDF holds the spanning tree only; the loops are connect equalities in assembly.xml" if loops else None,
              "next": "physics.run loads assembly.xml (the meshes beside it); robot.check reads assembly.urdf"}
    (OUT / "assembly.json").write_text(json.dumps(report, indent=1) + "\n")
    notes = {"parts": len(rows), "joints": len(report["joints"]), "total_mass": report["total_mass"]}
    if loops:
        notes["loops"] = len(loops)
    return notes
