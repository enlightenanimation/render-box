"""``cloth.sim``'s compiled solver (params.solver ``gauss_seidel``): constraints swept in turn, on threads.

    python cloth_swept.py <folder>     # reads scene.npz, writes result.npz (or refused.json)

XPBD in small steps with Gauss-Seidel sweeps: each constraint sees what the one before it moved, so a sheet falling on an
edge stays within a few percent of its length where averaged passes let it stretch. The constraints are coloured: no two
of one colour share a point, so a colour runs on any number of threads and the bits stay the same. ``media_sim.py``
prepares the scene, runs this file in the interpreter that holds numba, and measures the result.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from numba import get_num_threads, njit, prange, set_num_threads


def colours(edges: np.ndarray, points: int) -> tuple[np.ndarray, np.ndarray]:
    """The edges' order by colour, and where each colour starts."""
    used = np.zeros(points, np.int64)  # a bit for every colour a point already has
    colour = np.zeros(len(edges), np.int64)
    for k, (a, b) in enumerate(edges.tolist()):
        taken = int(used[a] | used[b])
        c = 0
        while taken >> c & 1:
            c += 1
        colour[k] = c
        used[a] |= 1 << c
        used[b] |= 1 << c
    order = np.argsort(colour, kind="stable")
    return order, np.r_[0, np.cumsum(np.bincount(colour))]


@njit(parallel=True, cache=False)
def sweep(x, w, a, b, rest, alpha, lam, starts):
    for c in range(len(starts) - 1):
        for k in prange(starts[c], starts[c + 1]):
            i, j = a[k], b[k]
            ws = w[i] + w[j] + alpha[k]
            if w[i] + w[j] == 0.0:
                continue
            d0, d1, d2 = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            ln = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
            dl = (-(ln - rest[k]) - alpha[k] * lam[k]) / ws
            lam[k] += dl
            s = dl / max(ln, 1e-12)
            x[i, 0] += w[i] * s * d0
            x[i, 1] += w[i] * s * d1
            x[i, 2] += w[i] * s * d2
            x[j, 0] -= w[j] * s * d0
            x[j, 1] -= w[j] * s * d1
            x[j, 2] -= w[j] * s * d2


@njit(cache=False)
def rub(x, prev, p, n0, n1, n2, depth, friction, s0, s1, s2):
    """Moves a point out along the normal and holds back its sliding against a surface that moved by ``s``."""
    x[p, 0] += depth * n0
    x[p, 1] += depth * n1
    x[p, 2] += depth * n2
    b0, b1, b2 = prev[p, 0] + s0, prev[p, 1] + s1, prev[p, 2] + s2
    d0, d1, d2 = x[p, 0] - b0, x[p, 1] - b1, x[p, 2] - b2
    dn = d0 * n0 + d1 * n1 + d2 * n2
    keep = 1 - friction
    x[p, 0] = b0 + dn * n0 + keep * (d0 - dn * n0)
    x[p, 1] = b1 + dn * n1 + keep * (d1 - dn * n1)
    x[p, 2] = b2 + dn * n2 + keep * (d2 - dn * n2)


@njit(parallel=True, cache=False)
def collide(x, prev, w, friction, half, floor, spheres, boxes, ca, cb, cr, gaps, meta, low, cell, pos, R, pos0, R0, rubs):
    for p in prange(len(x)):
        if w[p] == 0.0:
            continue
        if x[p, 2] < floor + half:
            rub(x, prev, p, 0.0, 0.0, 1.0, floor + half - x[p, 2], friction, 0.0, 0.0, 0.0)
        for k in range(len(spheres)):
            d0, d1, d2 = x[p, 0] - spheres[k, 0], x[p, 1] - spheres[k, 1], x[p, 2] - spheres[k, 2]
            r, ln = spheres[k, 3] + half, max(math.sqrt(d0 * d0 + d1 * d1 + d2 * d2), 1e-12)
            if ln < r:
                rub(x, prev, p, d0 / ln, d1 / ln, d2 / ln, r - ln, friction, 0.0, 0.0, 0.0)
        for k in range(len(boxes)):
            least, axis, sign = 1e30, 0, 1.0
            for d in range(3):
                under, over = x[p, d] - boxes[k, d] + half, boxes[k, 3 + d] + half - x[p, d]
                if under < least:
                    least, axis, sign = under, d, -1.0
                if over < least:
                    least, axis, sign = over, d, 1.0
            if least > 0:
                rub(x, prev, p, sign * (axis == 0), sign * (axis == 1), sign * (axis == 2), least, friction, 0.0, 0.0, 0.0)
        for k in range(len(cr)):
            e0, e1, e2 = cb[k, 0] - ca[k, 0], cb[k, 1] - ca[k, 1], cb[k, 2] - ca[k, 2]
            u = ((x[p, 0] - ca[k, 0]) * e0 + (x[p, 1] - ca[k, 1]) * e1 + (x[p, 2] - ca[k, 2]) * e2) / max(e0 * e0 + e1 * e1 + e2 * e2, 1e-12)
            u = min(max(u, 0.0), 1.0)
            d0, d1, d2 = x[p, 0] - ca[k, 0] - u * e0, x[p, 1] - ca[k, 1] - u * e1, x[p, 2] - ca[k, 2] - u * e2
            ln = max(math.sqrt(d0 * d0 + d1 * d1 + d2 * d2), 1e-12)
            if ln < cr[k] + half:
                rub(x, prev, p, d0 / ln, d1 / ln, d2 / ln, cr[k] + half - ln, friction, 0.0, 0.0, 0.0)
        for k in range(len(cell)):
            q0, q1, q2 = x[p, 0] - pos[k, 0], x[p, 1] - pos[k, 1], x[p, 2] - pos[k, 2]
            l0 = R[k, 0, 0] * q0 + R[k, 1, 0] * q1 + R[k, 2, 0] * q2
            l1 = R[k, 0, 1] * q0 + R[k, 1, 1] * q1 + R[k, 2, 1] * q2
            l2 = R[k, 0, 2] * q0 + R[k, 1, 2] * q1 + R[k, 2, 2] * q2
            f0, f1, f2 = (l0 - low[k, 0]) / cell[k], (l1 - low[k, 1]) / cell[k], (l2 - low[k, 2]) / cell[k]
            at, nx, ny, nz = meta[k, 0], meta[k, 1], meta[k, 2], meta[k, 3]
            if f0 < 0 or f1 < 0 or f2 < 0 or f0 >= nx - 1 or f1 >= ny - 1 or f2 >= nz - 1:
                continue
            i, j, m = int(f0), int(f1), int(f2)
            f0, f1, f2 = f0 - i, f1 - j, f2 - m
            o = at + (i * ny + j) * nz + m
            g000, g001, g010, g011 = gaps[o], gaps[o + 1], gaps[o + nz], gaps[o + nz + 1]
            o += ny * nz
            g100, g101, g110, g111 = gaps[o], gaps[o + 1], gaps[o + nz], gaps[o + nz + 1]
            h00, h01 = g000 + f0 * (g100 - g000), g001 + f0 * (g101 - g001)
            h10, h11 = g010 + f0 * (g110 - g010), g011 + f0 * (g111 - g011)
            gap = (h00 * (1 - f1) + h10 * f1) * (1 - f2) + (h01 * (1 - f1) + h11 * f1) * f2
            if gap >= half:
                continue
            n0 = (((g100 - g000) * (1 - f1) + (g110 - g010) * f1) * (1 - f2) + ((g101 - g001) * (1 - f1) + (g111 - g011) * f1) * f2)
            n1, n2 = (h10 - h00) * (1 - f2) + (h11 - h01) * f2, (h01 - h00) * (1 - f1) + (h11 - h10) * f1
            ln = max(math.sqrt(n0 * n0 + n1 * n1 + n2 * n2), 1e-12)
            n0, n1, n2 = n0 / ln, n1 / ln, n2 / ln
            # what the solid moved in this step carries the cloth along
            s0 = q0 + pos[k, 0] - (R0[k, 0, 0] * l0 + R0[k, 0, 1] * l1 + R0[k, 0, 2] * l2 + pos0[k, 0])
            s1 = q1 + pos[k, 1] - (R0[k, 1, 0] * l0 + R0[k, 1, 1] * l1 + R0[k, 1, 2] * l2 + pos0[k, 1])
            s2 = q2 + pos[k, 2] - (R0[k, 2, 0] * l0 + R0[k, 2, 1] * l1 + R0[k, 2, 2] * l2 + pos0[k, 2])
            rub(x, prev, p, R[k, 0, 0] * n0 + R[k, 0, 1] * n1 + R[k, 0, 2] * n2, R[k, 1, 0] * n0 + R[k, 1, 1] * n1 + R[k, 1, 2] * n2,
                R[k, 2, 0] * n0 + R[k, 2, 1] * n1 + R[k, 2, 2] * n2, half - gap, rubs[k], s0, s1, s2)


@njit(cache=False)
def bucket(cx, cy, cz, size):
    return ((cx * 73856093) ^ (cy * 19349663) ^ (cz * 83492791)) & (size - 1)


@njit(parallel=True, cache=False)
def part(x, w, thick, start, item, out):
    """Pushes every two points at least ``thick`` apart; each point sums its own pushes, so threads change nothing."""
    n, size = len(x), len(start) - 1
    start[:] = 0
    for p in range(n):
        start[bucket(math.floor(x[p, 0] / thick), math.floor(x[p, 1] / thick), math.floor(x[p, 2] / thick), size) + 1] += 1
    for b in range(size):
        start[b + 1] += start[b]
    at = start[:-1].copy()
    for p in range(n):
        b = bucket(math.floor(x[p, 0] / thick), math.floor(x[p, 1] / thick), math.floor(x[p, 2] / thick), size)
        item[at[b]] = p
        at[b] += 1
    for p in prange(n):
        s0 = s1 = s2 = 0.0
        if w[p] > 0:
            cx, cy, cz = math.floor(x[p, 0] / thick), math.floor(x[p, 1] / thick), math.floor(x[p, 2] / thick)
            for i in range(cx - 1, cx + 2):
                for j in range(cy - 1, cy + 2):
                    for k in range(cz - 1, cz + 2):
                        b = bucket(i, j, k, size)
                        for m in range(start[b], start[b + 1]):
                            q = item[m]
                            if q == p or math.floor(x[q, 0] / thick) != i or math.floor(x[q, 1] / thick) != j or math.floor(x[q, 2] / thick) != k:
                                continue
                            d0, d1, d2 = x[p, 0] - x[q, 0], x[p, 1] - x[q, 1], x[p, 2] - x[q, 2]
                            ln = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
                            if ln < thick:
                                g = (thick - ln) / max(ln, 1e-12) * w[p] / (w[p] + w[q])
                                s0 += g * d0
                                s1 += g * d1
                                s2 += g * d2
        out[p, 0], out[p, 1], out[p, 2] = s0, s1, s2
    for p in prange(n):
        for d in range(3):
            x[p, d] += out[p, d]


@njit(cache=False)
def blow(x, v, tris, wind, f):
    f[:] = 0.0
    for k in range(len(tris)):
        i, j, m = tris[k]
        e, g = x[j] - x[i], x[m] - x[i]
        n0, n1, n2 = e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]
        area2 = max(math.sqrt(n0 * n0 + n1 * n1 + n2 * n2), 1e-12)
        rel = wind - (v[i] + v[j] + v[m]) / 3
        push = 0.5 * (n0 * rel[0] + n1 * rel[1] + n2 * rel[2]) / area2 / 3
        for p in (i, j, m):
            f[p, 0] += push * n0
            f[p, 1] += push * n1
            f[p, 2] += push * n2


def solve(d: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    x, mass, w = d["x"].copy(), d["mass"], d["w"].copy()
    v, free = np.zeros_like(x), d["w"]
    steps, subs, iters, stride = (int(d[k]) for k in ("steps", "substeps", "iterations", "stride"))
    h, thick, friction, damping = (float(d[k]) for k in ("h", "thick", "friction", "damping"))
    order, starts = colours(d["edges"], len(x))
    a, b, rest, alpha = d["edges"][order, 0], d["edges"][order, 1], d["rest"][order], d["alpha"][order]
    ns = int(d["stretch"])
    se, sr = d["edges"][:ns], d["rest"][:ns]
    size = 1 << max(8, math.ceil(math.log2(2 * len(x))))
    start, item, out, force = np.zeros(size + 1, np.int64), np.zeros(len(x), np.int64), np.zeros_like(x), np.zeros_like(x)
    grips, held, taken = len(d["grip_radius"]), {}, [0] * len(d["grip_radius"])
    samples, worst = [x.copy()], 0.0
    for k in range(steps * subs):
        t = (k + 1) * h
        for g in range(grips):
            if g not in held and not taken[g] and d["grip_start"][g] < t <= d["grip_stop"][g]:
                local = (x - d["grip_pos"][k, g]) @ d["grip_R"][k, g]
                far = np.linalg.norm(local, axis=1)
                patch = np.flatnonzero((far <= d["grip_radius"][g]) & (w > 0))
                if not len(patch):
                    raise LookupError(f"scene grasps[{g}] closes at {d['grip_start'][g]} s on nothing: the nearest point is "
                                      f"{far.min():.3f} m from it, and its radius is {d['grip_radius'][g]} m")
                held[g], taken[g] = (patch, local[patch]), len(patch)
                w[patch] = 0.0
            elif g in held and t > d["grip_stop"][g]:
                patch = held.pop(g)[0]
                w[patch] = free[patch]
        move = w > 0
        accel = d["gravity"]
        if d["wind"].any() and len(d["tris"]):
            blow(x, v, d["tris"], d["wind"], force)
            accel = accel + force[move] / mass[move, None]
        v[move] += accel * h
        v *= max(0.0, 1 - damping * h)
        prev = x.copy()
        x += v * h
        x[d["static"]] = prev[d["static"]]
        x[d["anchors"]] = d["anchor_at"][k]
        for g, (patch, local) in held.items():
            x[patch] = local @ d["grip_R"][k + 1, g].T + d["grip_pos"][k + 1, g]
        lam = np.zeros(len(a))
        for _ in range(iters):
            sweep(x, w, a, b, rest, alpha, lam, starts)
        if d["self"]:
            part(x, w, thick, start, item, out)
        collide(x, prev, w, friction, thick * 0.5, float(d["floor"]), d["spheres"], d["boxes"], d["cap_a"][k + 1], d["cap_b"][k + 1],
                d["cap_r"], d["gaps"], d["gap_meta"], d["gap_low"], d["gap_cell"], d["solid_pos"][k + 1], d["solid_R"][k + 1],
                d["solid_pos"][k], d["solid_R"][k], d["solid_friction"])
        v = (x - prev) / h
        step, last = divmod(k + 1, subs)
        if last == 0 and step % stride == 0:
            samples.append(x.copy())
            if step >= steps * 0.1:
                ln = np.linalg.norm(x[se[:, 0]] - x[se[:, 1]], axis=1)
                worst = max(worst, float(np.max(np.abs(ln / sr - 1))))
    return {"pos": np.stack(samples), "x": x, "v": v, "strain_max": np.array(worst), "grasped": np.array(taken, np.int64)}


def main(folder: Path) -> int:
    with np.load(folder / "scene.npz") as z:
        d = {k: z[k] for k in z.files}
    set_num_threads(max(1, min(int(d["threads"]), get_num_threads())))
    started = time.perf_counter()
    try:
        made = solve(d)
    except LookupError as e:
        (folder / "refused.json").write_text(json.dumps(str(e.args[0])))
        return 0
    np.savez(folder / "result.npz", seconds=np.array(time.perf_counter() - started), **made)
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
