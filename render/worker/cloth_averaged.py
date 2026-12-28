"""``cloth.sim``'s default solver, compiled: the averaged passes ``media_sim.cloth_row`` takes in NumPy, on threads.

    python cloth_averaged.py <folder>     # reads scene.npz, writes result.npz

The same constraints, contacts and order of sums as the NumPy loop. Each point adds up its own constraints, in the order
NumPy adds them, so the bits do not depend on the number of threads. They equal NumPy's own, but for a scene with
capsules, whose nearest points NumPy reads through its linear algebra library: there the last digit of a step may differ.
Grips and mesh colliders stay with NumPy. ``media_sim.py`` prepares the scene, runs this file in the interpreter that
holds numba, and measures the result.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from numba import get_num_threads, njit, prange, set_num_threads


@njit(cache=False)
def touch(x, prev, p, n0, n1, n2, depth, friction):
    """One point pushed out along a normal, its slide held back by friction."""
    x[p, 0] += n0 * depth
    x[p, 1] += n1 * depth
    x[p, 2] += n2 * depth
    d0, d1, d2 = x[p, 0] - prev[p, 0], x[p, 1] - prev[p, 1], x[p, 2] - prev[p, 2]
    along = (d0 * n0 + d2 * n2) + d1 * n1  # the order NumPy's einsum adds three products in
    a0, a1, a2 = along * n0, along * n1, along * n2
    x[p, 0] = prev[p, 0] + a0 + (1 - friction) * (d0 - a0)
    x[p, 1] = prev[p, 1] + a1 + (1 - friction) * (d1 - a1)
    x[p, 2] = prev[p, 2] + a2 + (1 - friction) * (d2 - a2)


@njit(parallel=True, cache=False)
def collide(x, prev, friction, half, floor, has_floor, spheres, boxes, cap_a, cap_b, cap_r):
    for p in prange(len(x)):
        if has_floor:
            depth = floor + half - x[p, 2]
            if depth > 0:
                touch(x, prev, p, 0.0, 0.0, 1.0, depth, friction)
        for s in range(len(spheres)):
            r = spheres[s, 3] + half
            d0, d1, d2 = x[p, 0] - spheres[s, 0], x[p, 1] - spheres[s, 1], x[p, 2] - spheres[s, 2]
            dist = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
            if dist < r:
                far = max(dist, 1e-12)
                touch(x, prev, p, d0 / far, d1 / far, d2 / far, r - dist, friction)
        for b in range(len(boxes)):
            best, axis, sign, inside = np.inf, 0, -1.0, True
            for k in range(3):
                gap = x[p, k] - (boxes[b, k] - half)
                if not gap > 0:
                    inside = False
                if gap < best:
                    best, axis, sign = gap, k, -1.0
            for k in range(3):
                gap = (boxes[b, 3 + k] + half) - x[p, k]
                if not gap > 0:
                    inside = False
                if gap < best:
                    best, axis, sign = gap, k, 1.0
            if inside:
                touch(x, prev, p, sign if axis == 0 else 0.0, sign if axis == 1 else 0.0, sign if axis == 2 else 0.0,
                      best, friction)
        for c in range(len(cap_r)):
            r = cap_r[c] + half
            e0, e1, e2 = cap_b[c, 0] - cap_a[c, 0], cap_b[c, 1] - cap_a[c, 1], cap_b[c, 2] - cap_a[c, 2]
            u = ((x[p, 0] - cap_a[c, 0]) * e0 + (x[p, 1] - cap_a[c, 1]) * e1 + (x[p, 2] - cap_a[c, 2]) * e2) / max(
                e0 * e0 + e1 * e1 + e2 * e2, 1e-12)
            u = min(max(u, 0.0), 1.0)
            d0 = x[p, 0] - (cap_a[c, 0] + u * e0)
            d1 = x[p, 1] - (cap_a[c, 1] + u * e1)
            d2 = x[p, 2] - (cap_a[c, 2] + u * e2)
            dist = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
            if dist < r:
                far = max(dist, 1e-12)
                touch(x, prev, p, d0 / far, d1 / far, d2 / far, r - dist, friction)


@njit(parallel=True, cache=False)
def average(x, w, a, b, rest, alpha, lam, move, start, item, degree):
    """One pass: every constraint sees the same positions; each point takes 1.5 times the mean of its corrections."""
    m = len(a)
    for k in prange(m):
        i, j = a[k], b[k]
        d0, d1, d2 = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
        ln = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
        far = max(ln, 1e-12)
        dl = (-(ln - rest[k]) - alpha[k] * lam[k]) / max(w[i] + w[j] + alpha[k], 1e-30)
        lam[k] += dl
        fi, fj = w[i] * dl, -(w[j] * dl)
        n0, n1, n2 = d0 / far, d1 / far, d2 / far
        move[k, 0], move[k, 1], move[k, 2] = fi * n0, fi * n1, fi * n2
        move[m + k, 0], move[m + k, 1], move[m + k, 2] = fj * n0, fj * n1, fj * n2
    for p in prange(len(x)):
        s0 = s1 = s2 = 0.0
        for q in range(start[p], start[p + 1]):
            e = item[q]
            s0 += move[e, 0]
            s1 += move[e, 1]
            s2 += move[e, 2]
        x[p, 0] += 1.5 * s0 / degree[p]
        x[p, 1] += 1.5 * s1 / degree[p]
        x[p, 2] += 1.5 * s2 / degree[p]


@njit(cache=False)
def pushed(p, x, w, thick, key, order, sk, offs):
    """How far point ``p`` is pushed by the points closer than the sheet's thickness: added as NumPy adds them, the pairs
    it leads, then the pairs it follows, cell by cell."""
    s0 = s1 = s2 = 0.0
    for turn in range(2):
        for o in range(len(offs)):
            want = key[p] + offs[o] if turn == 0 else key[p] - offs[o]
            m = np.searchsorted(sk, want)
            while m < len(x) and sk[m] == want:
                q = order[m]
                m += 1
                if (q <= p) if turn == 0 else (q >= p):
                    continue
                i, j = (p, q) if turn == 0 else (q, p)
                d0, d1, d2 = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
                if not (d0 * d0 + d2 * d2) + d1 * d1 < thick * thick:
                    continue
                dist = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
                far = max(dist, 1e-12)
                share = w[p] / max(w[i] + w[j], 1e-30)
                push = (thick - dist) if turn == 0 else -(thick - dist)
                s0 += push * (d0 / far) * share
                s1 += push * (d1 / far) * share
                s2 += push * (d2 / far) * share
    return s0, s1, s2


@njit(parallel=True, cache=False)
def part(x, w, thick, key, order, sk, offs, out):
    """Points of the sheet closer than its thickness pushed apart, both read from the positions before the pass."""
    for p in prange(len(x)):  # a prange counts in unsigned numbers, which numba joins with signed ones as floats
        s0, s1, s2 = pushed(np.int64(p), x, w, thick, key, order, sk, offs)
        out[p, 0], out[p, 1], out[p, 2] = s0, s1, s2
    for p in prange(len(x)):
        x[p, 0] += out[p, 0]
        x[p, 1] += out[p, 1]
        x[p, 2] += out[p, 2]


@njit(cache=False)
def cells(x, reach, key):
    """Each point's cell number in a grid of ``reach`` around the sheet, and the grid's two strides."""
    low, high = np.empty(3), np.empty(3)
    for k in range(3):
        low[k], high[k] = math.floor(x[:, k].min() / reach), math.floor(x[:, k].max() / reach)
    s1 = high[0] - low[0] + 3
    s2 = s1 * (high[1] - low[1] + 3)
    for p in range(len(x)):
        key[p] = int((math.floor(x[p, 0] / reach) - low[0] + 1) + (math.floor(x[p, 1] / reach) - low[1] + 1) * s1
                     + (math.floor(x[p, 2] / reach) - low[2] + 1) * s2)
    return int(s1), int(s2)


@njit(cache=False)
def blow(x, v, tris, wind, f):
    f[:] = 0.0
    m = len(tris)
    push = np.empty((m, 3))
    for k in range(m):
        i, j, q = tris[k]
        e0, e1, e2 = x[j, 0] - x[i, 0], x[j, 1] - x[i, 1], x[j, 2] - x[i, 2]
        g0, g1, g2 = x[q, 0] - x[i, 0], x[q, 1] - x[i, 1], x[q, 2] - x[i, 2]
        n0, n1, n2 = e1 * g2 - e2 * g1, e2 * g0 - e0 * g2, e0 * g1 - e1 * g0
        area2 = math.sqrt(n0 * n0 + n1 * n1 + n2 * n2)
        far = max(area2, 1e-12)
        n0, n1, n2 = n0 / far, n1 / far, n2 / far
        r0 = wind[0] - (v[i, 0] + v[j, 0] + v[q, 0]) / 3
        r1 = wind[1] - (v[i, 1] + v[j, 1] + v[q, 1]) / 3
        r2 = wind[2] - (v[i, 2] + v[j, 2] + v[q, 2]) / 3
        size = 0.5 * area2 * ((n0 * r0 + n2 * r2) + n1 * r1)
        push[k, 0], push[k, 1], push[k, 2] = size * n0 / 3, size * n1 / 3, size * n2 / 3
    for c in range(3):
        for k in range(m):
            p = tris[k, c]
            f[p, 0] += push[k, 0]
            f[p, 1] += push[k, 1]
            f[p, 2] += push[k, 2]


@njit(cache=False)
def fall(x, v, prev, mass, w, f, gravity, blown, h, keep):
    for p in range(len(x)):
        for k in range(3):
            if w[p] > 0:
                v[p, k] += ((gravity[k] + f[p, k] / mass[p]) if blown else gravity[k]) * h
            v[p, k] *= keep
            prev[p, k] = x[p, k]
            x[p, k] = x[p, k] + v[p, k] * h


@njit(cache=False)
def passes(iters, x, prev, w, a, b, rest, alpha, lam, move, start, item, degree, static, friction, half, floor, has_floor,
           spheres, boxes, cap_a, cap_b, cap_r):
    lam[:] = 0.0
    for _ in range(iters):
        average(x, w, a, b, rest, alpha, lam, move, start, item, degree)
        collide(x, prev, friction, half, floor, has_floor, spheres, boxes, cap_a, cap_b, cap_r)
        for p in static:
            x[p] = prev[p]


def solve(d: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    x, mass, w, tris = d["x"].copy(), d["mass"], d["w"], d["tris"]
    v, prev, force, out = np.zeros_like(x), np.zeros_like(x), np.zeros_like(x), np.zeros_like(x)
    steps, subs, iters, stride, ns = (int(d[k]) for k in ("steps", "substeps", "iterations", "stride", "stretch"))
    h, thick, friction, damping, floor = (float(d[k]) for k in ("h", "thick", "friction", "damping", "floor"))
    a, b, rest, alpha = d["edges"][:, 0].copy(), d["edges"][:, 1].copy(), d["rest"], d["alpha"]
    ends = np.r_[a, b]
    item = np.argsort(ends, kind="stable")  # each point's constraints: those it starts, then those it ends
    start = np.r_[0, np.cumsum(np.bincount(ends, minlength=len(x)))]
    degree = np.maximum(np.diff(start), 1).astype(float)
    lam, move = np.zeros(len(a)), np.zeros((2 * len(a), 3))
    key, static = np.zeros(len(x), np.int64), d["static"]
    blown, has_floor = bool(d["wind"].any() and len(tris)), floor > -1e29
    steady = (d["spheres"], d["boxes"])
    turns = np.array([[i, j, k] for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)])
    samples, worst = [x.copy()], 0.0
    for k in range(steps * subs):
        if blown:
            blow(x, v, tris, d["wind"], force)
        fall(x, v, prev, mass, w, force, d["gravity"], blown, h, max(0.0, 1 - damping * h))
        x[d["anchors"]] = d["anchor_at"][k]
        caps = (d["cap_a"][k + 1], d["cap_b"][k + 1], d["cap_r"])
        passes(iters, x, prev, w, a, b, rest, alpha, lam, move, start, item, degree, static, friction, thick * 0.5, floor,
               has_floor, *steady, *caps)
        if d["self"] and len(x) > 1 and np.isfinite(x).all():
            s1, s2 = cells(x, thick, key)
            order = np.argsort(key, kind="stable")
            part(x, w, thick, key, order, key[order], turns @ np.array([1, s1, s2]), out)
        collide(x, prev, friction, thick * 0.5, floor, has_floor, *steady, *caps)
        x[static] = prev[static]
        x[d["anchors"]] = d["anchor_at"][k]
        v = (x - prev) / h
        step, last = divmod(k + 1, subs)
        if last == 0 and step % stride == 0:
            samples.append(x.copy())
            if step >= steps * 0.1:
                ln = np.linalg.norm(x[a[:ns]] - x[b[:ns]], axis=1)
                worst = max(worst, float(np.max(np.abs(ln / rest[:ns] - 1))))
    return {"pos": np.stack(samples), "x": x, "v": v, "strain_max": np.array(worst), "grasped": np.zeros(0, np.int64)}


def main(folder: Path) -> int:
    with np.load(folder / "scene.npz") as z:
        d = {k: z[k] for k in z.files}
    set_num_threads(max(1, min(int(d["threads"]), get_num_threads())))
    np.savez(folder / "result.npz", **solve(d))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
