"""``flow.lbm``'s compiled lattices: the steps ``lbm.simulate`` (2D) and ``lbm.simulate3`` (3D) take in NumPy, on threads.

    python flow_kernel.py <folder>     # reads scene.npz, writes result.npz (or refused.json)

``lbm.py`` prepares the scene, runs this file in the interpreter that holds numba, and measures the result. No fast-math is
allowed and each cell's new populations are written by one thread alone, so the numbers do not change with the threads.
In 2D every sum is taken in the order NumPy takes it, so a call answers the same bits by either road; in 3D NumPy hands
its sums to BLAS, and the two roads agree to rounding. Jets, policies and curved walls stay with NumPy.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from numba import get_num_threads, njit, prange, set_num_threads

# the 2D lattice of lbm.py (E, W, OPP), written out where the loop needs it
EX, EY = np.array([0, 1, 0, -1, 0, 1, -1, -1, 1]), np.array([0, 0, 1, 0, -1, 1, 1, -1, -1])
W0, W1, W5 = 4 / 9, 1 / 9, 1 / 36


@njit(parallel=True, cache=False)
def advance(f, g, rho, ux, uy, solid, tau, inflows, first, last, since, sums):
    """Steps ``first`` to ``last``: the new populations are the first array returned; rho, ux and uy hold the last step's."""
    ny, nx = solid.shape
    for step in range(first, last + 1):
        u_in = inflows[step]
        for y in range(ny):
            if not solid[y, 0]:
                r_in = (f[0, y, 0] + f[2, y, 0] + f[4, y, 0] + 2 * (f[3, y, 0] + f[6, y, 0] + f[7, y, 0])) / (1 - u_in)
                f[1, y, 0] = f[3, y, 0] + 2 / 3 * r_in * u_in
                f[5, y, 0] = f[7, y, 0] - 0.5 * (f[2, y, 0] - f[4, y, 0]) + r_in * u_in / 6
                f[8, y, 0] = f[6, y, 0] + 0.5 * (f[2, y, 0] - f[4, y, 0]) + r_in * u_in / 6
            f[3, y, nx - 1] = f[3, y, nx - 2]
            f[6, y, nx - 1] = f[6, y, nx - 2]
            f[7, y, nx - 1] = f[7, y, nx - 2]
        for y in prange(ny):
            up, down = (y + 1) % ny, (y + ny - 1) % ny
            for x in range(nx):
                east = x + 1 if x + 1 < nx else 0
                west = x - 1 if x > 0 else nx - 1
                a, b, c, d, e = f[0, y, x], f[1, y, x], f[2, y, x], f[3, y, x], f[4, y, x]
                p, q, r, s = f[5, y, x], f[6, y, x], f[7, y, x], f[8, y, x]
                n = a + b + c + d + e + p + q + r + s
                u = (b - d + p - q - r + s) / n
                v = (c - e + p + q - r - s) / n
                rho[y, x] = n
                ux[y, x] = u
                uy[y, x] = v
                if step >= since:  # lbm.Watch.add's five sums, in its order
                    fast = u * u + v * v
                    sums[0, y, x] += u
                    sums[1, y, x] += v
                    sums[2, y, x] += np.sqrt(fast)
                    sums[3, y, x] += fast
                if solid[y, x]:  # full-way bounce-back: each population leaves the way it came
                    g[0, y, x] = a
                    g[1, y, east] = d
                    g[2, up, x] = e
                    g[3, y, west] = b
                    g[4, down, x] = c
                    g[5, up, east] = r
                    g[6, up, west] = s
                    g[7, down, west] = p
                    g[8, down, east] = q
                    continue
                slow = 1.5 * (u * u + v * v)
                n0, n1, n5 = W0 * n, W1 * n, W5 * n
                sw, se = -u - v, u - v
                ne, nw = u + v, -u + v
                g[0, y, x] = a - (a - n0 * (1.0 - slow)) / tau
                g[1, y, east] = b - (b - n1 * (1 + 3 * u + 4.5 * u * u - slow)) / tau
                g[2, up, x] = c - (c - n1 * (1 + 3 * v + 4.5 * v * v - slow)) / tau
                g[3, y, west] = d - (d - n1 * (1 + 3 * -u + 4.5 * -u * -u - slow)) / tau
                g[4, down, x] = e - (e - n1 * (1 + 3 * -v + 4.5 * -v * -v - slow)) / tau
                g[5, up, east] = p - (p - n5 * (1 + 3 * ne + 4.5 * ne * ne - slow)) / tau
                g[6, up, west] = q - (q - n5 * (1 + 3 * nw + 4.5 * nw * nw - slow)) / tau
                g[7, down, west] = r - (r - n5 * (1 + 3 * sw + 4.5 * sw * sw - slow)) / tau
                g[8, down, east] = s - (s - n5 * (1 + 3 * se + 4.5 * se * se - slow)) / tau
        f, g = g, f
    return f, g


@njit(cache=False, error_model="numpy")
def slab(z, f, g, rho, u, solid, tau, les, u_in, e, w, opp, qm, watching, sums):
    """One step of the cells of layer ``z``, a row at a time: its new populations go to ``g``, one layer around it."""
    nz, ny, nx = solid.shape
    n, a, b, c, slow, tmp, norm = (np.empty(nx), np.empty(nx), np.empty(nx), np.empty(nx), np.empty(nx),
                                   np.empty(nx), np.empty(nx))
    rate, eq = np.full(nx, tau), np.empty((19, nx))
    for y in range(ny):
        if not solid[z, y, nx - 1]:  # outflow: equilibrium at density 1, the velocity of the column before it
            m = p = q = r = 0.0
            for i in range(19):
                v = f[i, z, y, nx - 2]
                m, p, q, r = m + v, p + e[i, 0] * v, q + e[i, 1] * v, r + e[i, 2] * v
            p, q, r = p / m, q / m, r / m
            for i in range(19):
                eu = e[i, 0] * p + e[i, 1] * q + e[i, 2] * r
                f[i, z, y, nx - 1] = w[i] * (1 + 3 * eu + 4.5 * eu * eu - 1.5 * (p * p + q * q + r * r))
        if not solid[z, y, 0]:  # inflow: equilibrium at the inflow's speed and the next column's density
            m = 0.0
            for i in range(19):
                m += f[i, z, y, 1]
            for i in range(19):
                eu = e[i, 0] * u_in
                f[i, z, y, 0] = w[i] * m * (1 + 3 * eu + 4.5 * eu * eu - 1.5 * u_in * u_in)
        n[:] = 0.0
        a[:] = 0.0
        b[:] = 0.0
        c[:] = 0.0
        for i in range(19):
            row, ex, ey, ez = f[i, z, y], e[i, 0], e[i, 1], e[i, 2]
            for x in range(nx):
                n[x] += row[x]
                a[x] += ex * row[x]
                b[x] += ey * row[x]
                c[x] += ez * row[x]
        for x in range(nx):
            a[x] /= n[x]
            b[x] /= n[x]
            c[x] /= n[x]
            slow[x] = 1 - 1.5 * (a[x] * a[x] + b[x] * b[x] + c[x] * c[x])
        for i in range(19):
            made, ex, ey, ez, wi = eq[i], e[i, 0], e[i, 1], e[i, 2], w[i]
            for x in range(nx):
                eu = ex * a[x] + ey * b[x] + ez * c[x]
                made[x] = wi * n[x] * (slow[x] + 3 * eu + 4.5 * eu * eu)
        if les > 0:  # each cell's own relaxation time, from the norm of its non-equilibrium stress (lbm.les_tau)
            norm[:] = 0.0
            for k in range(6):
                tmp[:] = 0.0
                for i in range(19):
                    if qm[k, i] != 0:
                        row, made, by = f[i, z, y], eq[i], qm[k, i]
                        for x in range(nx):
                            tmp[x] += by * (row[x] - made[x])
                twice = 1.0 if k < 3 else 2.0
                for x in range(nx):
                    norm[x] += twice * tmp[x] * tmp[x]
            for x in range(nx):
                rate[x] = 0.5 * (tau + np.sqrt(tau * tau + les * np.sqrt(norm[x]) / n[x]))
        rho[z, y] = n
        u[0, z, y] = a
        u[1, z, y] = b
        u[2, z, y] = c
        if watching:  # lbm.Watch.add's five sums, in its order
            for x in range(nx):
                fast = a[x] * a[x] + b[x] * b[x] + c[x] * c[x]
                sums[0, z, y, x] += a[x]
                sums[1, z, y, x] += b[x]
                sums[2, z, y, x] += c[x]
                sums[3, z, y, x] += np.sqrt(fast)
                sums[4, z, y, x] += fast
        wall = solid[z, y]
        for i in range(19):
            row, back, made = f[i, z, y], f[opp[i], z, y], eq[i]
            for x in range(nx):  # full-way bounce-back on solid cells
                tmp[x] = back[x] if wall[x] else row[x] - (row[x] - made[x]) / rate[x]
            ex = int(e[i, 0])
            out = g[i, (z + int(e[i, 2]) + nz) % nz, (y + int(e[i, 1]) + ny) % ny]
            if ex == 0:
                out[:] = tmp
            elif ex > 0:
                out[1:] = tmp[:-1]
                out[0] = tmp[-1]
            else:
                out[:-1] = tmp[1:]
                out[-1] = tmp[0]


@njit(parallel=True, cache=False, error_model="numpy")
def advance3(f, g, rho, u, solid, tau, les, inflows, first, last, e, w, opp, qm, since, sums):
    """The D3Q19 steps ``first`` to ``last``: ``les`` is 18 sqrt(2) C^2 (0: no large-eddy model). The new populations are
    the first array returned; rho and u hold the last step's."""
    for step in range(first, last + 1):
        for z in prange(len(solid)):
            slab(z, f, g, rho, u, solid, tau, les, inflows[step], e, w, opp, qm, step >= since, sums)
        f, g = g, f
    return f, g


def watched(d: dict, stops: set, steps: int) -> tuple:
    """What ``lbm.Watch`` asked for: the first step of the mean and its sums (empty without one), the points' cells and
    how often they are read, whose steps join ``stops``."""
    since, every, shape = int(d["mean_from"]) or steps + 1, int(d["point_every"]), d["solid"].shape
    if every:
        stops |= {*range(every, steps + 1, every)}
    return (since, np.zeros((len(shape) + 2, *shape) if since <= steps else (len(shape) + 2, *(0,) * len(shape))),
            tuple(d["cells"].T), every, [])


def duct(d: dict, folder: Path) -> None:
    """The 3D run: records, frames of the middle plane, the late velocity and the last density and velocity."""
    solid, body, inflows, tau, les = d["solid"], d["body"], d["inflows"], float(d["tau"]), float(d["les"])
    e, w, opp, qm = d["e"].astype(float), d["w"], d["opp"], d["qm"]
    steps, every, frames, tail = (int(d[k]) for k in ("steps", "record_every", "frames", "tail"))
    start = np.where(solid, 0.0, inflows[0])
    f = np.stack([wi * (1 + 3 * ei[0] * start + 4.5 * (ei[0] * start) ** 2 - 1.5 * start * start) for ei, wi in zip(e, w)])
    g, rho, u = np.empty_like(f), np.empty(solid.shape), np.empty((3, *solid.shape))
    fluid = ~solid
    links = [np.flatnonzero(body & np.roll(fluid, (int(v[2]), int(v[1]), int(v[0])), axis=(0, 1, 2))) for v in e]
    frame_every, k = (max(1, steps // frames) if frames else 0), solid.shape[0] // 2
    stops = {*range(every, steps + 1, every), steps, steps - tail}
    if frames:
        stops |= {j * frame_every for j in range(1, frames + 1)}
    since, means, cells, point_every, seen = watched(d, stops, steps)
    at, history, mass, shots, snap = 0, [], [], [], np.empty(0)
    for step in sorted(s for s in stops if 0 < s <= steps):
        f, g = advance3(f, g, rho, u, solid, tau, les, inflows, at + 1, step, e, w, opp, qm, since, means)
        at = step
        if point_every and (step % point_every == 0 or step == steps):
            seen.append([step, *u[(slice(None), *cells)].T.ravel()])
        if step % every == 0 or step == steps:
            sums = np.array([f[i].ravel()[at_body].sum() for i, at_body in enumerate(links)])
            history.append([step, *(2 * (sums[:, None] * e).sum(axis=0))])
            mass.append(float(rho[fluid].sum()))
            if not np.isfinite(mass[-1]):
                (folder / "refused.json").write_text(json.dumps({"step": step}))
                return
        if frames and step % frame_every == 0 and len(shots) < frames:
            shots.append((np.gradient(u[1][k], axis=1) - np.gradient(u[0][k], axis=0)).astype(np.float32))
        if step == steps - tail:
            snap = u.copy()
    del g
    rho = f.sum(axis=0)
    u = np.stack([sum(ei[j] * f[i] for i, ei in enumerate(e) if ei[j]) / rho for j in range(3)])
    np.savez(folder / "result.npz", u=u, rho=rho, history=np.array(history), mass=np.array(mass),
             shots=np.array(shots, np.float32).reshape(-1, *solid.shape[1:]), snap=snap, sums=means, seen=np.array(seen))


def main(folder: Path) -> None:
    with np.load(folder / "scene.npz") as z:
        d = {k: z[k] for k in z.files}
    set_num_threads(max(1, min(int(d["threads"]), get_num_threads())))
    if d["solid"].ndim == 3:
        return duct(d, folder)
    solid, body, inflows, tau = d["solid"], d["body"], d["inflows"], float(d["tau"])
    steps, every, frames, tail = (int(d[k]) for k in ("steps", "record_every", "frames", "tail"))
    f, g = d["f"].copy(), np.empty_like(d["f"])
    rho, ux, uy = np.empty(solid.shape), np.empty(solid.shape), np.empty(solid.shape)
    fluid = ~solid
    incoming = [body & np.roll(fluid, (EY[i], EX[i]), axis=(0, 1)) for i in range(9)]
    frame_every = max(1, steps // frames) if frames else 0
    stops = {*range(every, steps + 1, every), steps, steps - tail}
    if frames:
        stops |= {k * frame_every for k in range(1, frames + 1)}
    since, means, cells, point_every, seen = watched(d, stops, steps)
    at, history, mass, shots, snap = 0, [], [], [], []
    for step in sorted(s for s in stops if 0 < s <= steps):
        f, g = advance(f, g, rho, ux, uy, solid, tau, inflows, at + 1, step, since, means)
        at = step
        if point_every and (step % point_every == 0 or step == steps):
            seen.append([step, *np.stack([ux[cells], uy[cells]], 1).ravel()])
        if step % every == 0 or step == steps:
            sums = [f[i][incoming[i]].sum() for i in range(9)]
            force = 2 * np.array([[s * EX[i], s * EY[i]] for i, s in enumerate(sums)]).sum(axis=0)
            history.append([step, force[0], force[1]])
            mass.append(float(rho[fluid].sum()))
            if not np.isfinite(mass[-1]):
                (folder / "refused.json").write_text(json.dumps({"step": step}))
                return
        if frames and step % frame_every == 0 and len(shots) < frames:
            shots.append((np.gradient(uy, axis=1) - np.gradient(ux, axis=0)).astype(np.float32))
        if step == steps - tail:
            snap = [ux.copy(), uy.copy()]
    np.savez(folder / "result.npz", f=f, history=np.array(history), mass=np.array(mass),
             shots=np.array(shots, np.float32).reshape(-1, *solid.shape), snap=np.array(snap), sums=means,
             seen=np.array(seen))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
