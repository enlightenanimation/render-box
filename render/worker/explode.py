"""``mesh.explode``: an exploded view and a section cut of an assembly, for an explainer film (NumPy, CPU).

    python explode.py views <spec json>

``model`` is an .obj whose ``o`` / ``g`` groups are the parts (a CAD export, ``robot.fetch``'s meshes joined, a
home-built mechanism). Each part moves out from the assembly's centre along the line from it to the part's centre
(or only along ``axis``), ``factor`` times that distance at the end; ``stagger`` 0..1 starts the parts one after
another in ``order`` (``out`` the nearest first, ``in`` the farthest first) or ``order_names`` (part names), over ``frames``
frames with an ease in and out. ``section_point`` [x, y, z] and ``section_normal`` [nx, ny, nz] cut every part with a
plane, keeps the side the normal points away from, and closes each cut with a cap (the cut's loops triangulated by
ear clipping), so the film shows the inside of a gearbox or an actuator.

Writes ``out/exploded.obj`` (the parts at the end pose), ``out/explode.json`` (each part's centre, direction, the
offset a frame, its volume before and after, and the end pose's box overlaps, which should be none), ``out/section.obj``
and ``out/section.svg`` (the cap outlines in the plane) when a section is asked, and ``out/report.json``. Blender reads
``exploded.obj`` and the offsets as keyframes through ``blender.render``.

Mates keep mating faces aligned through the move. ``mates`` (a .json list of ``{"part", "on", "axis"?}``) or
``mating: touching`` (every pair whose faces touch within ``mate_tol``) makes a tree of parts, rooted at the
largest part of each group, and moves each mated part relative to the part it sits on only along one straight
line: the given axis, or the free direction its touching faces allow (no contact normal points along it, the
non-directional blocking test). A face contact lifts straight off; a shaft, peg or rail slides out along itself, so
a gear never leaves its shaft's axis at any frame. Each mate's distance is the length that clears its parent along
that line plus the gap between their centres, times ``factor``. The explosion-graph idea is Li, Agrawala, Curless
and Salesin's (SIGGRAPH 2008). ``explode.json`` lists each mate's line, kind (``face`` or ``slide``), the largest
off-axis drift between the pair over every frame (the measured check, zero within float error), the end separation
and whether it clears.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

PARTS_MAX = 512
FACES_MAX = 2_000_000
FRAMES_MAX = 2000


def read_obj(path: str) -> list[tuple[str, np.ndarray, np.ndarray]]:
    verts, parts, name, faces = [], [], "part", []
    for line in Path(path).read_text(errors="replace").splitlines():
        head, _, rest = line.strip().partition(" ")
        if head == "v":
            verts.append([float(t) for t in rest.split()[:3]])
        elif head in ("o", "g"):
            if faces:
                parts.append((name, faces))
            name, faces = rest.strip() or f"part{len(parts)}", []
        elif head == "f":
            idx = [int(t.split("/")[0]) for t in rest.split()]
            idx = [k - 1 if k > 0 else len(verts) + k for k in idx]
            faces.extend([idx[0], idx[a], idx[a + 1]] for a in range(1, len(idx) - 1))
    if faces:
        parts.append((name, faces))
    v = np.asarray(verts, float)
    out = []
    for name, f in parts:
        f = np.asarray(f, int)
        used, inv = np.unique(f, return_inverse=True)
        out.append((name, v[used], inv.reshape(-1, 3)))
    if not out:
        P.fail("model has no faces")
    if len(out) > PARTS_MAX or sum(len(f) for _, _, f in out) > FACES_MAX:
        P.fail(f"model has at most {PARTS_MAX} parts and {FACES_MAX} triangles")
    return out


def volume(v: np.ndarray, f: np.ndarray) -> float:
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)


def centre(v: np.ndarray, f: np.ndarray) -> np.ndarray:
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    return ((a + b + c) / 3 * area[:, None]).sum(0) / max(area.sum(), 1e-30)


def ease(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def clip(v: np.ndarray, f: np.ndarray, p0: np.ndarray, n: np.ndarray) -> tuple[list, list, list]:
    """The triangles on the kept side (d <= 0) of the plane, and the cut segments."""
    d = (v - p0) @ n
    tris, segs = [], []
    for tri in f:
        pts, ds = v[tri], d[tri]
        keep = ds <= 0
        if keep.all():
            tris.append(pts)
            continue
        if not keep.any():
            continue
        poly, cut = [], []
        for k in range(3):
            a, b, da, db = pts[k], pts[(k + 1) % 3], ds[k], ds[(k + 1) % 3]
            if da <= 0:
                poly.append(a)
            if (da <= 0) != (db <= 0):
                q = a + (b - a) * (da / (da - db))
                poly.append(q)
                cut.append(q)
        for k in range(1, len(poly) - 1):
            tris.append(np.stack([poly[0], poly[k], poly[k + 1]]))
        if len(cut) == 2:
            segs.append((cut[0], cut[1]))
    return tris, segs, []


def loops(segs: list, tol: float) -> list[list[np.ndarray]]:
    left = list(segs)
    out = []
    while left:
        a, b = left.pop()
        loop = [a, b]
        grown = True
        while grown and np.linalg.norm(loop[-1] - loop[0]) > tol:
            grown = False
            for k, (c, d) in enumerate(left):
                if np.linalg.norm(c - loop[-1]) <= tol:
                    loop.append(d)
                elif np.linalg.norm(d - loop[-1]) <= tol:
                    loop.append(c)
                else:
                    continue
                left.pop(k)
                grown = True
                break
        if len(loop) >= 4:
            out.append(loop[:-1])
    return out


def ear_clip(pts2: np.ndarray) -> list[tuple[int, int, int]]:
    idx = list(range(len(pts2)))
    if sum((pts2[i - 1, 0] * pts2[i, 1] - pts2[i, 0] * pts2[i - 1, 1]) for i in idx) < 0:
        idx.reverse()
    tris, guard = [], 0
    while len(idx) > 3 and guard < 10 * len(pts2) ** 2:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pts2[i0], pts2[i1], pts2[i2]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 0:
                continue
            inside = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = pts2[j]
                d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
                d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
                if d1 > 0 and d2 > 0 and d3 > 0:
                    inside = True
                    break
            if not inside:
                tris.append((i0, i1, i2))
                idx.pop(k)
                break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


MATE_PARALLEL = 0.98   # |cos| above which two contact normals count as opposed (about 11 degrees)
MATE_FREE = 0.02       # a contact normal may point this far along a free direction (cos) and not block it


def triangles(v: np.ndarray, f: np.ndarray) -> dict[str, np.ndarray]:
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    cr = np.cross(b - a, c - a)
    length = np.linalg.norm(cr, axis=1)
    keep = length > 1e-30
    edge = np.max([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)], axis=0)
    return {"cen": ((a + b + c) / 3)[keep], "n": (cr[keep] / length[keep, None]), "area": length[keep] / 2,
            "edge": float(edge.max()) if len(edge) else 0.0}


def contact(A: Mapping[str, Any], B: Mapping[str, Any], tol: float) -> tuple[np.ndarray, np.ndarray]:
    """The outward normals and areas of A's triangles that lie on B's surface, facing it (opposed, within tol)."""
    from scipy.spatial import cKDTree
    if not len(A["cen"]) or not len(B["cen"]):
        return np.zeros((0, 3)), np.zeros(0)
    k = min(8, len(B["cen"]))
    _, j = cKDTree(B["cen"]).query(A["cen"], k=k, distance_upper_bound=B["edge"] + tol)
    j = j.reshape(len(A["cen"]), k)
    valid = j < len(B["cen"])
    jc = np.where(valid, j, 0)
    bn, bc = B["n"][jc], B["cen"][jc]
    opposed = np.einsum("ij,ikj->ik", A["n"], bn) < -MATE_PARALLEL
    on_plane = np.abs(np.einsum("ikj,ikj->ik", A["cen"][:, None, :] - bc, bn)) < tol
    hit = (valid & opposed & on_plane).any(1)
    return A["n"][hit], A["area"][hit]


def touching(A: Mapping[str, Any], B: Mapping[str, Any], tol: float) -> tuple[np.ndarray, np.ndarray]:
    """A's outward contact normals against B, read from whichever side's triangles are the finer net (a large face
    of one part has centres too far from a small part's for the nearest-centre search to pair them)."""
    n, w = contact(A, B, tol)
    if len(n):
        return n, w
    n, w = contact(B, A, tol)
    return -n, w


def free_direction(n: np.ndarray, w: np.ndarray, away: np.ndarray) -> np.ndarray | None:
    """The straight line out that no contact normal blocks, the most open first, pointing away from the parent."""
    m = (n * w[:, None]).T @ n
    _, vecs = np.linalg.eigh(m)
    cands = [vecs[:, i] for i in range(3)] + list(np.eye(3)) + [-(n * w[:, None]).sum(0)]
    best, key = None, None
    for c in cands:
        size = np.linalg.norm(c)
        if size < 1e-12:
            continue
        for d in (c / size, -c / size):
            worst = float((n @ d).max())
            if worst > MATE_FREE:
                continue
            k = (round(worst / 0.05), -float(d @ away))
            if key is None or k < key:
                best, key = d, k
    return best


def mate_tree(parts: list, tris: list, centres: np.ndarray, volumes: list, p: Mapping[str, Any], tol: float) -> dict:
    """Each mated part's parent, its line out and its kind: {child: (parent, axis, kind)}."""
    names = [n for n, _, _ in parts]
    index = {n: k for k, n in enumerate(names)}
    edges: dict[int, tuple[int, Any]] = {}
    if "mates" in p:
        doc = json.loads(Path(p["mates"]).read_text())
        if not isinstance(doc, list):
            P.fail("mates is a JSON list of {part, on, axis}")
        for m in doc:
            if not isinstance(m, dict) or m.get("part") not in index or m.get("on") not in index:
                P.fail(f"mates names a part the model lacks: {m!r:.120}")
            a, b = index[m["part"]], index[m["on"]]
            if a == b or a in edges:
                P.fail(f"mates gives {m['part']} more than one part to sit on, or itself")
            axis = m.get("axis")
            if axis is not None and (len(axis) != 3 or np.linalg.norm(axis) < 1e-12):
                P.fail(f"mates axis for {m['part']} is three numbers, not all zero")
            edges[a] = (b, axis)
        for a in edges:
            seen, k = {a}, edges[a][0]
            while k in edges:
                if k in seen:
                    P.fail(f"mates loop back through {names[a]}")
                seen.add(k)
                k = edges[k][0]
    else:
        boxes = [(v.min(0) - tol, v.max(0) + tol) for _, v, _ in parts]
        touch: dict[int, set] = {k: set() for k in range(len(parts))}
        for a in range(len(parts)):
            for b in range(a + 1, len(parts)):
                if np.all(boxes[a][1] >= boxes[b][0]) and np.all(boxes[b][1] >= boxes[a][0]):
                    if len(touching(tris[a], tris[b], tol)[0]):
                        touch[a].add(b)
                        touch[b].add(a)
        done: set = set()
        for root in sorted(range(len(parts)), key=lambda k: -abs(volumes[k])):
            if root in done or not touch[root]:
                continue
            done.add(root)
            line = [root]
            while line:
                k = line.pop(0)
                for c in sorted(touch[k], key=lambda c: -abs(volumes[c])):
                    if c not in done:
                        done.add(c)
                        edges[c] = (k, None)
                        line.append(c)
    tree = {}
    for a, (b, axis) in edges.items():
        away = centres[a] - centres[b]
        away = away / max(np.linalg.norm(away), 1e-12)
        n, w = touching(tris[a], tris[b], tol)
        if axis is not None:
            d = np.asarray(axis, float) / np.linalg.norm(axis)
            if d @ away < 0:
                d = -d
        elif not len(n):
            P.fail(f"{names[a]} and {names[b]} have no touching faces within mate_tol {tol:.3g}; give its axis in mates")
        else:
            d = free_direction(n, w, away)
            if d is None:
                P.fail(f"{names[a]} is locked in {names[b]}: no straight line out; give its axis in mates")
        kind = "face" if len(n) and float((n @ d).max()) < -MATE_PARALLEL else "slide"
        tree[a] = (b, d, kind)
    return tree


def views(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    parts = read_obj(p["model"])
    frames = int(p.get("frames", 48))
    if not 2 <= frames <= FRAMES_MAX:
        P.fail(f"params.frames is 2 to {FRAMES_MAX}")
    factor, stagger = float(p.get("factor", 1.0)), float(p.get("stagger", 0.0))
    centres = np.stack([centre(v, f) for _, v, f in parts])
    middle = centres.mean(0)
    axis = np.asarray(p["axis"], float) / np.linalg.norm(p["axis"]) if "axis" in p else None
    dist = np.linalg.norm(centres - middle, axis=1)
    order = list(p["order_names"]) if p.get("order_names") else p.get("order", "out")
    names = [n for n, _, _ in parts]
    if isinstance(order, list):
        missing = [n for n in order if n not in names]
        if missing:
            P.fail(f"params.order names no part {missing[0]}")
        rank = {n: k for k, n in enumerate(order)}
        seq = sorted(range(len(parts)), key=lambda k: rank.get(names[k], len(order) + k))
    else:
        seq = list(np.argsort(dist if order == "out" else -dist, kind="stable"))
    start = {k: (r / max(len(parts) - 1, 1)) * stagger for r, k in enumerate(seq)}
    tt = np.linspace(0, 1, frames)
    volumes = [volume(v, f) for _, v, f in parts]
    tree: dict = {}
    if "mates" in p or p.get("mating") == "touching":
        scale = float(np.linalg.norm(np.ptp(np.concatenate([v for _, v, _ in parts]), axis=0)))
        tol = float(p.get("mate_tol", 1e-4 * scale))
        tris = [triangles(v, f) for _, v, f in parts]
        tree = mate_tree(parts, tris, centres, volumes, p, tol)
    offs: dict[int, np.ndarray] = {}
    dirs: dict[int, np.ndarray] = {}
    clear: dict[int, float] = {}

    def place(k: int) -> np.ndarray:
        if k in offs:
            return offs[k]
        prog = ease((tt - start[k]) / max(1 - start[k], 1e-9))
        if k in tree:
            b, d, _ = tree[k]
            pc, pp = parts[k][1] @ d, parts[b][1] @ d
            clear[k] = max(float(pp.max() - pc.min()), 0.0)
            dirs[k] = d * (clear[k] + abs(float((centres[k] - centres[b]) @ d)))
            offs[k] = place(b) + prog[:, None] * factor * dirs[k][None, :]
        else:
            d = centres[k] - middle
            if axis is not None:
                d = axis * (d @ axis)
            dirs[k] = d
            offs[k] = prog[:, None] * factor * d[None, :]
        return offs[k]

    doc_parts, moved = [], []
    for k, (name, v, f) in enumerate(parts):
        offsets = place(k)
        end_v = v + offsets[-1]
        moved.append((name, end_v, f))
        row = {"name": name, "centre": centres[k].round(6).tolist(), "direction": dirs[k].round(6).tolist(),
               "offsets": offsets.round(6).tolist(), "volume_before": volumes[k], "volume_after": volume(end_v, f)}
        if k in tree:
            row["on"] = names[tree[k][0]]
        doc_parts.append(row)
    mates = []
    for k, (b, d, kind) in tree.items():
        rel = offs[k] - offs[b]
        along = rel @ d
        drift = float(np.linalg.norm(rel - along[:, None] * d[None, :], axis=1).max())
        sep = float(along[-1])
        mates.append({"part": names[k], "on": names[b], "kind": kind, "axis": d.round(9).tolist(),
                      "drift_max": drift, "separation_end": round(sep, 9), "clear_length": round(clear[k], 9),
                      "clears": sep >= clear[k] - 1e-9 * max(clear[k], 1.0)})
    boxes = [(ve.min(0), ve.max(0)) for _, ve, _ in moved]
    overlaps = [[names[a], names[b]] for a in range(len(boxes)) for b in range(a + 1, len(boxes))
                if np.all(boxes[a][1] > boxes[b][0]) and np.all(boxes[b][1] > boxes[a][0])]
    P.OUT.mkdir(exist_ok=True)
    write_obj(P.OUT / "exploded.obj", moved)
    section = None
    if "section_point" in p:
        p0 = np.asarray(p["section_point"], float)
        n = np.asarray(p["section_normal"], float)
        n = n / max(np.linalg.norm(n), 1e-12)
        u = np.cross(n, [1, 0, 0] if abs(n[0]) < 0.9 else [0, 1, 0])
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        cut_parts, outlines, cap_area = [], [], 0.0
        scale = float(np.ptp(np.concatenate([v for _, v, _ in parts]), axis=0).max())
        for name, v, f in parts:
            tris, segs, _ = clip(v, f, p0, n)
            for loop in loops(segs, 1e-7 * scale):
                pts = np.stack(loop)
                pts2 = np.stack([(pts - p0) @ u, (pts - p0) @ w], 1)
                outlines.append(pts2)
                for a, b, c in ear_clip(pts2):
                    tri = np.stack([pts[a], pts[b], pts[c]])
                    if np.cross(tri[1] - tri[0], tri[2] - tri[0]) @ n < 0:
                        tri = tri[[0, 2, 1]]
                    cap_area += 0.5 * float(np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])))
                    tris.append(tri)
            if tris:
                allv = np.concatenate(tris)
                cut_parts.append((name, allv, np.arange(len(allv)).reshape(-1, 3)))
        write_obj(P.OUT / "section.obj", cut_parts)
        write_svg(P.OUT / "section.svg", outlines)
        section = {"parts_cut": len(cut_parts), "cap_loops": len(outlines), "cap_area": cap_area}
    doc = {"schema": "render.explode.v1", "frames": frames, "factor": factor, "assembly_centre": middle.round(6).tolist(),
           "parts": doc_parts, "end_overlaps": overlaps, "section": section, "mates": mates}
    body = json.dumps(doc, sort_keys=True)
    (P.OUT / "explode.json").write_text(body)
    report = {"op": "mesh.explode", "engine": "numpy", "parts": len(parts), "end_overlaps": len(overlaps), "mates": len(mates),
              "mate_drift_max": max((m["drift_max"] for m in mates), default=0.0),
              "output_hash": hashlib.sha256(body.encode()).hexdigest(), "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def write_obj(path: Path, parts: list) -> None:
    lines, base = [], 1
    for name, v, f in parts:
        lines.append(f"o {name}")
        lines.extend(f"v {a:.6g} {b:.6g} {c:.6g}" for a, b, c in v)
        lines.extend(f"f {a + base} {b + base} {c + base}" for a, b, c in f)
        base += len(v)
    path.write_text("\n".join(lines) + "\n")


def write_svg(path: Path, outlines: list) -> None:
    if not outlines:
        path.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>\n')
        return
    allp = np.concatenate(outlines)
    lo, size = allp.min(0), max(float(np.ptp(allp, axis=0).max()), 1e-12)
    k = 480 / size
    paths = []
    for o in outlines:
        q = (o - lo) * k + 10
        paths.append('<path d="M ' + " L ".join(f"{x:.2f} {500 - y:.2f}" for x, y in q) +
                     ' Z" fill="#d8d8d8" stroke="#202020" stroke-width="1"/>')
    path.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="500" height="500">' + "".join(paths) + "</svg>\n")


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "views":
        print("usage: explode.py views <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: views(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
