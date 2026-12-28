"""The numba kernel of ``softbody.mpm``: one step of the moving-least-squares material point method (MLS-MPM, quadratic
B-splines) on every core, repeating to the bit.

Every labelled piece has its own velocity field on the grid, so two pieces press and slide on each other and never weld.
Particles scatter by blocks of 4 x 4 columns in four colours: no two threads write one node, and each node's sum has one
order whatever the number of threads.
"""
from __future__ import annotations

import math

import numpy as np
from numba import njit, prange

f = np.float32
ELASTIC, PLASTIC = 0, 1
BOX, SPHERE, CYLINDER, CUP, TRAY = range(5)
MATHS = {"contract", "nsz", "arcp"}


@njit(cache=False)
def distance(kind, d, x, y, z):
    """Signed distance to a shape in its own frame, its bottom centre at the origin (a sphere's lowest point)."""
    if kind == SPHERE:
        return math.sqrt(x * x + y * y + (z - d[0]) ** 2) - d[0]
    if kind == BOX or kind == TRAY:
        qx, qy, qz = abs(x) - d[0] / 2, abs(y) - d[1] / 2, abs(z - d[2] / 2) - d[2] / 2
        if kind == TRAY:  # d: outer x, y, z, wall; open at the top
            w = d[3]
            inner = max(abs(x) - d[0] / 2 + w, abs(y) - d[1] / 2 + w, w - z)
            return max(max(qx, qy, qz), -inner)
        out = math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2 + max(qz, 0.0) ** 2)
        return out + min(max(qx, qy, qz), 0.0)
    r = math.sqrt(x * x + y * y)
    qr, qz = r - d[0], abs(z - d[2] / 2) - d[2] / 2
    if kind == CUP:  # d: outer radius, unused, outer height, wall; open at the top
        return max(max(qr, qz), -max(r - d[0] + d[3], d[3] - z))
    return math.sqrt(max(qr, 0.0) ** 2 + max(qz, 0.0) ** 2) + min(max(qr, qz), 0.0)


@njit(cache=False)
def tool_at(kind, d, p, R, x, y, z, h, out):
    """A tool's signed distance at a world point; its outward normal there into ``out`` when the point is inside."""
    a, b, c = x - p[0], y - p[1], z - p[2]
    lx, ly, lz = R[0, 0] * a + R[1, 0] * b + R[2, 0] * c, R[0, 1] * a + R[1, 1] * b + R[2, 1] * c, R[0, 2] * a + R[1, 2] * b + R[2, 2] * c
    phi = distance(kind, d, lx, ly, lz)
    if phi < 0:
        gx = distance(kind, d, lx + h, ly, lz) - distance(kind, d, lx - h, ly, lz)
        gy = distance(kind, d, lx, ly + h, lz) - distance(kind, d, lx, ly - h, lz)
        gz = distance(kind, d, lx, ly, lz + h) - distance(kind, d, lx, ly, lz - h)
        s = max(math.sqrt(gx * gx + gy * gy + gz * gz), 1e-12)
        for i in range(3):
            out[i] = (R[i, 0] * gx + R[i, 1] * gy + R[i, 2] * gz) / s
    return phi


@njit(cache=False)
def spread(B, U, s):
    """Eigenvalues ``s`` and vectors ``U`` of the symmetric ``B`` by cyclic Jacobi turns."""
    for i in range(3):
        for j in range(3):
            U[i, j] = 1.0 if i == j else 0.0
    for _ in range(8):
        if B[0, 1] ** 2 + B[0, 2] ** 2 + B[1, 2] ** 2 < 1e-22 * (B[0, 0] ** 2 + B[1, 1] ** 2 + B[2, 2] ** 2):
            break
        for p in range(2):
            for q in range(p + 1, 3):
                if B[p, q] == 0.0:
                    continue
                th = (B[q, q] - B[p, p]) / (2 * B[p, q])
                t = (1.0 if th >= 0 else -1.0) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                n = t * c
                for k in range(3):
                    a, b = B[k, p], B[k, q]
                    B[k, p], B[k, q] = c * a - n * b, n * a + c * b
                for k in range(3):
                    a, b = B[p, k], B[q, k]
                    B[p, k], B[q, k] = c * a - n * b, n * a + c * b
                for k in range(3):
                    a, b = U[k, p], U[k, q]
                    U[k, p], U[k, q] = c * a - n * b, n * a + c * b
    for i in range(3):
        s[i] = max(B[i, i], 1e-12)


@njit(cache=False)
def settle(G, model, mu, lam, limit, S, B, U, s, e):
    """The stress of one particle from its elastic deformation ``G``: yields it first where the material says so.
    ``limit`` is the yield stress (Pa) of a plastic one."""
    if model == ELASTIC:
        J = (G[0, 0] * (G[1, 1] * G[2, 2] - G[1, 2] * G[2, 1]) - G[0, 1] * (G[1, 0] * G[2, 2] - G[1, 2] * G[2, 0])
             + G[0, 2] * (G[1, 0] * G[2, 1] - G[1, 1] * G[2, 0]))
        lj = lam * math.log(max(J, 1e-4)) - mu
        k = 0
        for a in range(3):
            for b in range(a, 3):
                S[k] = mu * (G[a, 0] * G[b, 0] + G[a, 1] * G[b, 1] + G[a, 2] * G[b, 2]) + (lj if a == b else 0.0)
                k += 1
        return
    for a in range(3):
        for b in range(3):
            B[a, b] = float(G[a, 0]) * G[b, 0] + float(G[a, 1]) * G[b, 1] + float(G[a, 2]) * G[b, 2]
    spread(B, U, s)
    for i in range(3):
        e[i] = 0.5 * math.log(s[i])
    tr = e[0] + e[1] + e[2]
    old0, old1, old2 = e[0], e[1], e[2]
    size = math.sqrt((e[0] - tr / 3) ** 2 + (e[1] - tr / 3) ** 2 + (e[2] - tr / 3) ** 2)
    most = math.sqrt(2.0 / 3.0) * limit / (2 * mu)
    if size > most:
        for i in range(3):
            e[i] = tr / 3 + (e[i] - tr / 3) * most / size
    if e[0] != old0 or e[1] != old1 or e[2] != old2:
        for i in range(3):
            s[i] = math.exp(e[i] - 0.5 * math.log(s[i]))
        for a in range(3):
            for b in range(3):
                B[a, b] = U[a, 0] * s[0] * U[b, 0] + U[a, 1] * s[1] * U[b, 1] + U[a, 2] * s[2] * U[b, 2]
        for b in range(3):
            g0, g1, g2 = float(G[0, b]), float(G[1, b]), float(G[2, b])
            for a in range(3):
                G[a, b] = B[a, 0] * g0 + B[a, 1] * g1 + B[a, 2] * g2
    tr = lam * (e[0] + e[1] + e[2])
    k = 0
    for a in range(3):
        for b in range(a, 3):
            S[k] = (U[a, 0] * (2 * mu * e[0] + tr) * U[b, 0] + U[a, 1] * (2 * mu * e[1] + tr) * U[b, 1]
                    + U[a, 2] * (2 * mu * e[2] + tr) * U[b, 2])
            k += 1


@njit(cache=False)
def sort(x, N, inv, bx, by, order, start):
    start[:] = 0
    for p in range(N):
        start[(int(x[p, 0] * inv - f(0.5)) >> 2) * by + (int(x[p, 1] * inv - f(0.5)) >> 2) + 1] += 1
    for b in range(bx * by):
        start[b + 1] += start[b]
    at = start[:-1].copy()
    for p in range(N):
        b = (int(x[p, 0] * inv - f(0.5)) >> 2) * by + (int(x[p, 1] * inv - f(0.5)) >> 2)
        order[at[b]] = p
        at[b] += 1


@njit(parallel=True, fastmath=MATHS, cache=False)
def step(x, v, C, F, S, label, model, mu, lam, limit, vol, mass, N, labels, room, gv, dx, dt, gravity, order, start,
         floor_friction, piece_friction, tk, td, tp, tR, tv, tw, tf, push):
    """One step of ``dt`` for the first ``N`` particles. ``x`` counts from the grid's corner; the floor and the walls of
    the domain lie on node 3 from each side. ``push`` [tool, block, 3] gathers the momentum each tool took."""
    nx, ny, nz = gv.shape[1], gv.shape[2], gv.shape[3]
    bx, by = (nx + 3) // 4, (ny + 3) // 4
    inv, h = f(1 / dx), f(dx)
    sort(x, N, inv, bx, by, order, start)
    live = np.zeros((bx, by), np.bool_)
    for b in range(bx * by):
        if start[b + 1] > start[b]:
            for i in range(b // by, min(b // by + 2, bx)):
                for j in range(b % by, min(b % by + 2, by)):
                    live[i, j] = True
    top = 0
    for p in range(N):
        top = max(top, int(x[p, 2] * inv) + 3)
    top = min(top, nz)
    push[:] = 0
    for b in prange(bx * by):
        if live[b // by, b % by]:
            for lab in range(labels):
                gv[lab, 4 * (b // by):4 * (b // by) + 4, 4 * (b % by):4 * (b % by) + 4, :top] = f(0)
    hx, hy = (bx + 1) // 2, (by + 1) // 2
    for colour in range(4):
        for half in prange(hx * hy):
            i0, j0 = 2 * (half // hy) + (colour >> 1), 2 * (half % hy) + (colour & 1)
            if i0 >= bx or j0 >= by:
                continue
            b = i0 * by + j0
            w, A = np.empty((3, 3), f), np.empty((3, 3), f)
            for q in range(start[b], start[b + 1]):
                p = order[q]
                ix, iy, iz = int(x[p, 0] * inv - f(0.5)), int(x[p, 1] * inv - f(0.5)), int(x[p, 2] * inv - f(0.5))
                fx, fy, fz = x[p, 0] * inv - f(ix), x[p, 1] * inv - f(iy), x[p, 2] * inv - f(iz)
                for d in range(3):
                    r = fx if d == 0 else fy if d == 1 else fz
                    w[0, d], w[1, d], w[2, d] = f(0.5) * (f(1.5) - r) ** 2, f(0.75) - (r - f(1)) ** 2, f(0.5) * (r - f(0.5)) ** 2
                m, c = mass[p], -f(dt) * vol[p] * f(4) * inv * inv
                k = 0
                for a in range(3):
                    for e in range(a, 3):
                        A[a, e] = c * S[p, k] + m * C[p, a, e]
                        if e > a:
                            A[e, a] = c * S[p, k] + m * C[p, e, a]
                        k += 1
                g = gv[label[p]]
                for i in range(3):
                    di = (f(i) - fx) * h
                    for j in range(3):
                        dj, wij = (f(j) - fy) * h, w[i, 0] * w[j, 1]
                        q0 = m * v[p, 0] + A[0, 0] * di + A[0, 1] * dj
                        q1 = m * v[p, 1] + A[1, 0] * di + A[1, 1] * dj
                        q2 = m * v[p, 2] + A[2, 0] * di + A[2, 1] * dj
                        for k in range(3):
                            dk, W = (f(k) - fz) * h, wij * w[k, 2]
                            g[ix + i, iy + j, iz + k, 0] += W * (q0 + A[0, 2] * dk)
                            g[ix + i, iy + j, iz + k, 1] += W * (q1 + A[1, 2] * dk)
                            g[ix + i, iy + j, iz + k, 2] += W * (q2 + A[2, 2] * dk)
                            g[ix + i, iy + j, iz + k, 3] += W * m
    tools = len(tk)
    for b in prange(bx * by):
        if not live[b // by, b % by]:
            continue
        n, slope = np.empty(3), np.empty(3)
        for i in range(4 * (b // by), min(4 * (b // by) + 4, nx)):
            for j in range(4 * (b % by), min(4 * (b % by) + 4, ny)):
                for k in range(top):
                    total, here, filled = 0.0, 0, 0.0
                    for lab in range(labels):
                        m = gv[lab, i, j, k, 3]
                        if m > 0:
                            here += 1
                            total += m
                            filled += m / room[lab]
                            for d in range(3):
                                gv[lab, i, j, k, d] = gv[lab, i, j, k, d] / m + f(dt * gravity[d])
                    if not here:
                        continue
                    # pieces that share a full node: each may leave the others, none may enter them
                    if here > 1 and filled > 0.7 and 0 < i < nx - 1 and 0 < j < ny - 1 and 0 < k < top - 1:
                        c0 = c1 = c2 = 0.0
                        for lab in range(labels):
                            m = gv[lab, i, j, k, 3]
                            c0 += m * gv[lab, i, j, k, 0]
                            c1 += m * gv[lab, i, j, k, 1]
                            c2 += m * gv[lab, i, j, k, 2]
                        c0, c1, c2 = c0 / total, c1 / total, c2 / total
                        for lab in range(labels):
                            if gv[lab, i, j, k, 3] <= 0:
                                continue
                            for d in range(3):
                                a, e, g = int(d == 0), int(d == 1), int(d == 2)
                                slope[d] = 0.0
                                for other in range(labels):
                                    rise = (gv[other, i + a, j + e, k + g, 3] - gv[other, i - a, j - e, k - g, 3]) / room[other]
                                    slope[d] += -rise if other == lab else rise
                            size = math.sqrt(slope[0] ** 2 + slope[1] ** 2 + slope[2] ** 2)
                            if size < 1e-6:
                                continue
                            r0, r1, r2 = gv[lab, i, j, k, 0] - c0, gv[lab, i, j, k, 1] - c1, gv[lab, i, j, k, 2] - c2
                            into = (r0 * slope[0] + r1 * slope[1] + r2 * slope[2]) / size
                            if into > 0:
                                t0, t1, t2 = r0 - into * slope[0] / size, r1 - into * slope[1] / size, r2 - into * slope[2] / size
                                slide = math.sqrt(t0 * t0 + t1 * t1 + t2 * t2)
                                keep = max(0.0, 1 - piece_friction * into / slide) if slide > 1e-12 else 0.0
                                gv[lab, i, j, k, 0], gv[lab, i, j, k, 1], gv[lab, i, j, k, 2] = c0 + keep * t0, c1 + keep * t1, c2 + keep * t2
                    for t in range(tools):
                        px, py, pz = i * dx, j * dx, k * dx
                        if tool_at(tk[t], td[t], tp[t], tR[t], px, py, pz, 0.01 * dx, n) >= 0:
                            continue
                        rx, ry, rz = px - tp[t, 0], py - tp[t, 1], pz - tp[t, 2]
                        u0 = tv[t, 0] + tw[t, 1] * rz - tw[t, 2] * ry
                        u1 = tv[t, 1] + tw[t, 2] * rx - tw[t, 0] * rz
                        u2 = tv[t, 2] + tw[t, 0] * ry - tw[t, 1] * rx
                        for lab in range(labels):
                            m = gv[lab, i, j, k, 3]
                            if m <= 0:
                                continue
                            r0, r1, r2 = gv[lab, i, j, k, 0] - u0, gv[lab, i, j, k, 1] - u1, gv[lab, i, j, k, 2] - u2
                            into = -(r0 * n[0] + r1 * n[1] + r2 * n[2])
                            if into <= 0:
                                continue
                            t0, t1, t2 = r0 + into * n[0], r1 + into * n[1], r2 + into * n[2]
                            slide = math.sqrt(t0 * t0 + t1 * t1 + t2 * t2)
                            keep = max(0.0, 1 - tf[t] * into / slide) if slide > 1e-12 else 0.0
                            new0, new1, new2 = u0 + keep * t0, u1 + keep * t1, u2 + keep * t2
                            push[t, b, 0] += m * (gv[lab, i, j, k, 0] - new0)
                            push[t, b, 1] += m * (gv[lab, i, j, k, 1] - new1)
                            push[t, b, 2] += m * (gv[lab, i, j, k, 2] - new2)
                            gv[lab, i, j, k, 0], gv[lab, i, j, k, 1], gv[lab, i, j, k, 2] = new0, new1, new2
                    for lab in range(labels):
                        if gv[lab, i, j, k, 3] <= 0:
                            continue
                        if k <= 3 and gv[lab, i, j, k, 2] < 0:
                            into = -gv[lab, i, j, k, 2]
                            slide = math.sqrt(gv[lab, i, j, k, 0] ** 2 + gv[lab, i, j, k, 1] ** 2)
                            keep = max(0.0, 1 - floor_friction * into / slide) if slide > 1e-12 else 0.0
                            gv[lab, i, j, k, 0] *= f(keep)
                            gv[lab, i, j, k, 1] *= f(keep)
                            gv[lab, i, j, k, 2] = f(0)
                        if k >= nz - 4:
                            gv[lab, i, j, k, 2] = min(gv[lab, i, j, k, 2], f(0))
                        if i <= 3:
                            gv[lab, i, j, k, 0] = max(gv[lab, i, j, k, 0], f(0))
                        if i >= nx - 4:
                            gv[lab, i, j, k, 0] = min(gv[lab, i, j, k, 0], f(0))
                        if j <= 3:
                            gv[lab, i, j, k, 1] = max(gv[lab, i, j, k, 1], f(0))
                        if j >= ny - 4:
                            gv[lab, i, j, k, 1] = min(gv[lab, i, j, k, 1], f(0))
    low = f(2.0) * h
    hi = np.array([nx - 3, ny - 3, nz - 3], f) * h
    for b in prange(bx * by):
        w, c, G = np.empty((3, 3), f), np.empty((3, 3), f), np.empty((3, 3), f)
        B, U, s, e, n = np.empty((3, 3)), np.empty((3, 3)), np.empty(3), np.empty(3), np.empty(3)
        for q in range(start[b], start[b + 1]):
            p = order[q]
            ix, iy, iz = int(x[p, 0] * inv - f(0.5)), int(x[p, 1] * inv - f(0.5)), int(x[p, 2] * inv - f(0.5))
            fx, fy, fz = x[p, 0] * inv - f(ix), x[p, 1] * inv - f(iy), x[p, 2] * inv - f(iz)
            for d in range(3):
                r = fx if d == 0 else fy if d == 1 else fz
                w[0, d], w[1, d], w[2, d] = f(0.5) * (f(1.5) - r) ** 2, f(0.75) - (r - f(1)) ** 2, f(0.5) * (r - f(0.5)) ** 2
            c[:] = f(0)
            v0 = v1 = v2 = f(0)
            g = gv[label[p]]
            for i in range(3):
                di = (f(i) - fx) * h
                for j in range(3):
                    dj, wij = (f(j) - fy) * h, w[i, 0] * w[j, 1]
                    for k in range(3):
                        dk, W = (f(k) - fz) * h, wij * w[k, 2]
                        a0, a1, a2 = W * g[ix + i, iy + j, iz + k, 0], W * g[ix + i, iy + j, iz + k, 1], W * g[ix + i, iy + j, iz + k, 2]
                        v0 += a0
                        v1 += a1
                        v2 += a2
                        c[0, 0] += a0 * di
                        c[0, 1] += a0 * dj
                        c[0, 2] += a0 * dk
                        c[1, 0] += a1 * di
                        c[1, 1] += a1 * dj
                        c[1, 2] += a1 * dk
                        c[2, 0] += a2 * di
                        c[2, 1] += a2 * dj
                        c[2, 2] += a2 * dk
            z = f(4) * inv * inv
            for a in range(3):
                for d in range(3):
                    c[a, d] *= z
                    C[p, a, d], G[a, d] = c[a, d], F[p, a, d]
            for a in range(3):
                for d in range(3):
                    F[p, a, d] = G[a, d] + f(dt) * (c[a, 0] * G[0, d] + c[a, 1] * G[1, d] + c[a, 2] * G[2, d])
            settle(F[p], model[p], mu[p], lam[p], limit[p], S[p], B, U, s, e)
            x[p, 0] += f(dt) * v0
            x[p, 1] += f(dt) * v1
            x[p, 2] += f(dt) * v2
            for t in range(tools):  # a corner between nodes can still hold a particle: put it on the tool's face
                deep = tool_at(tk[t], td[t], tp[t], tR[t], x[p, 0], x[p, 1], x[p, 2], 0.01 * dx, n)
                if deep < 0:
                    out = v0 * n[0] + v1 * n[1] + v2 * n[2]
                    rx, ry, rz = x[p, 0] - tp[t, 0], x[p, 1] - tp[t, 1], x[p, 2] - tp[t, 2]
                    want = (n[0] * (tv[t, 0] + tw[t, 1] * rz - tw[t, 2] * ry) + n[1] * (tv[t, 1] + tw[t, 2] * rx - tw[t, 0] * rz)
                            + n[2] * (tv[t, 2] + tw[t, 0] * ry - tw[t, 1] * rx))
                    fix = max(want - out, 0.0)
                    v0, v1, v2 = f(v0 + fix * n[0]), f(v1 + fix * n[1]), f(v2 + fix * n[2])
                    far = min(-deep, 0.2 * dx)
                    x[p, 0] += f(far * n[0])
                    x[p, 1] += f(far * n[1])
                    x[p, 2] += f(far * n[2])
            v[p, 0], v[p, 1], v[p, 2] = v0, v1, v2
            for d in range(3):
                x[p, d] = min(max(x[p, d], low), hi[d])
