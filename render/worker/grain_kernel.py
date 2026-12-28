"""The numba kernel of ``softbody.mpm`` for sand, rice and sugar: every grain a sphere that presses, rubs and rolls on its
neighbours (the discrete element method), on every core, repeating to the bit.

A contact is a spring and a damper along the line of centres, a sliding spring capped by friction, and a rolling spring
capped by rolling resistance, which stands in for the corners a real grain has. The springs remember, so a heap truly
stops. As a continuum the same pour kept creeping: it rested 6 to 17 degrees too flat, or its grains lost volume.

Each grain adds up its own contacts in the order of its own list, so the answer does not depend on the threads.
"""
from __future__ import annotations

import math

import numpy as np
from numba import njit, prange

from mpm_kernel import distance

MOST = 32  # neighbours in one grain's list
WALLS = 5  # the floor, then the four sides of the domain


@njit(cache=False)
def touch(n, gap_v, over, rel, spin, m, k, mu, roll, r, dt, h, out):
    """One contact on a grain: ``n`` points into it, ``gap_v`` is the speed of parting, ``rel`` the velocity of its surface
    against the other's, ``spin`` its turning against the other's; ``h`` keeps the sliding and the rolling spring. Adds
    force and torque to the first six of ``out``, the rest is room to work in. ``k``: normal, sliding, rolling stiffness (times r squared) and the share of critical damping."""
    push = max(k[0] * over - 2 * k[3] * math.sqrt(k[0] * m) * gap_v, 0.0)
    along = h[0] * n[0] + h[1] * n[1] + h[2] * n[2]
    slide = rel[0] * n[0] + rel[1] * n[1] + rel[2] * n[2]
    ct, cr = 2 * k[3] * math.sqrt(k[1] * m), 2 * k[3] * math.sqrt(k[2] * 0.4 * m) * r * r
    size = turn = 0.0
    for a in range(3):
        h[a] += (rel[a] - slide * n[a]) * dt - along * n[a]
        out[6 + a] = -k[1] * h[a] - ct * (rel[a] - slide * n[a])
        size += out[6 + a] ** 2
        h[3 + a] += spin[a] * dt
        out[9 + a] = -k[2] * r * r * h[3 + a] - cr * spin[a]
        turn += out[9 + a] ** 2
    size, turn = math.sqrt(size), math.sqrt(turn)
    if size > mu * push:
        for a in range(3):
            out[6 + a] *= mu * push / size
            h[a] = -out[6 + a] / k[1]
    if turn > roll * r * push:
        for a in range(3):
            out[9 + a] *= roll * r * push / turn
            h[3 + a] = -out[9 + a] / (k[2] * r * r)
    for a in range(3):
        out[a] += push * n[a] + out[6 + a]
    out[3] += out[9] - r * (n[1] * out[8] - n[2] * out[7])
    out[4] += out[10] - r * (n[2] * out[6] - n[0] * out[8])
    out[5] += out[11] - r * (n[0] * out[7] - n[1] * out[6])


@njit(parallel=True, cache=False)
def neighbours(x, r, N, reach, lo, dims, near, count, hist):
    """Each grain's list of the grains within ``reach`` of touching it, its springs carried over from the old list."""
    side = 2 * r[:N].max() + reach
    n0, n1, n2 = max(int(dims[0] / side), 1), max(int(dims[1] / side), 1), max(int(dims[2] / side), 1)
    at, start, order = np.empty((N, 3), np.int64), np.zeros(n0 * n1 * n2 + 1, np.int64), np.empty(N, np.int64)
    for i in range(N):
        for a, n in ((0, n0), (1, n1), (2, n2)):
            at[i, a] = min(max(int((x[i, a] - lo[a]) * n / dims[a]), 0), n - 1)
        start[(at[i, 0] * n1 + at[i, 1]) * n2 + at[i, 2] + 1] += 1
    for b in range(n0 * n1 * n2):
        start[b + 1] += start[b]
    fill = start[:-1].copy()
    for i in range(N):
        b = (at[i, 0] * n1 + at[i, 1]) * n2 + at[i, 2]
        order[fill[b]] = i
        fill[b] += 1
    full = np.zeros(N, np.bool_)
    for i in prange(N):
        old, kept, was = near[i].copy(), hist[i].copy(), count[i]
        c = 0
        for p in range(max(at[i, 0] - 1, 0), min(at[i, 0] + 2, n0)):
            for q in range(max(at[i, 1] - 1, 0), min(at[i, 1] + 2, n1)):
                for s in range(max(at[i, 2] - 1, 0), min(at[i, 2] + 2, n2)):
                    b = (p * n1 + q) * n2 + s
                    for e in range(start[b], start[b + 1]):
                        j = order[e]
                        if j == i:
                            continue
                        gap = (x[i, 0] - x[j, 0]) ** 2 + (x[i, 1] - x[j, 1]) ** 2 + (x[i, 2] - x[j, 2]) ** 2
                        if gap >= (r[i] + r[j] + reach) ** 2:
                            continue
                        if c == MOST:
                            full[i] = True
                            continue
                        near[i, c] = j
                        hist[i, c] = 0.0
                        for o in range(was):
                            if old[o] == j:
                                hist[i, c] = kept[o]
                                break
                        c += 1
        count[i] = c
    return full.any()


@njit(parallel=True, cache=False)
def run(steps, first, dt, x, v, w, r, m, mu, roll, k, N, lo, hi, gravity, floor_friction, near, count, hist, wall, reach, moved,
        tk, td, tp, tR, tv, tw, tf, took):
    """``steps`` steps for the first ``N`` grains; ``tp``, ``tR``, ``tv``, ``tw`` hold the tools' poses for each step from
    ``first``. ``took`` [grain, tool, 3] gathers the push on each tool. Returns how far a grain may have moved since the
    lists were made, or -1 when one overflowed."""
    tools, dims = len(tk), hi - lo
    shares = min(256, N)
    force, speed, room = np.empty((N, 6)), np.empty(N), np.empty((shares, 24))
    for s in range(steps):
        if moved < 0 or 2 * moved > reach:
            if neighbours(x, r, N, reach, lo, dims, near, count, hist):
                return -1.0
            moved = 0.0
        g = min(first + s, len(tp) - 1)
        for c in prange(shares):
            out, n, rel, spin = room[c, :12], room[c, 12:15], room[c, 15:18], room[c, 18:21]
            for i in range(c * N // shares, (c + 1) * N // shares):
                out[:] = 0.0
                for e in range(count[i]):
                    j = near[i, e]
                    d0, d1, d2 = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
                    gap = d0 * d0 + d1 * d1 + d2 * d2
                    if gap >= (r[i] + r[j]) ** 2:
                        hist[i, e] = 0.0
                        continue
                    gap = max(math.sqrt(gap), 1e-12)
                    n[0], n[1], n[2] = d0 / gap, d1 / gap, d2 / gap
                    a0, a1, a2 = r[i] * w[i, 0] + r[j] * w[j, 0], r[i] * w[i, 1] + r[j] * w[j, 1], r[i] * w[i, 2] + r[j] * w[j, 2]
                    rel[0] = v[i, 0] - v[j, 0] - (a1 * n[2] - a2 * n[1])
                    rel[1] = v[i, 1] - v[j, 1] - (a2 * n[0] - a0 * n[2])
                    rel[2] = v[i, 2] - v[j, 2] - (a0 * n[1] - a1 * n[0])
                    part = rel[0] * n[0] + rel[1] * n[1] + rel[2] * n[2]
                    for a in range(3):
                        spin[a] = w[i, a] - w[j, a]
                    both = m[i] * m[j] / (m[i] + m[j])
                    touch(n, part, r[i] + r[j] - gap, rel, spin, both, k, 0.5 * (mu[i] + mu[j]), 0.5 * (roll[i] + roll[j]), r[i], dt,
                          hist[i, e], out)
                for t in range(WALLS + tools):
                    u0 = u1 = u2 = q0 = q1 = q2 = 0.0
                    rub, turn = 0.0, 0.0
                    if t < WALLS:
                        a = 2 if t == 0 else (t - 1) // 2
                        up = t == 0 or t % 2 == 1
                        phi = x[i, a] - lo[a] if up else hi[a] - x[i, a]
                        if phi >= r[i]:
                            wall[i, t] = 0.0
                            continue
                        n[:] = 0.0
                        n[a] = 1.0 if up else -1.0
                        if t == 0:
                            rub, turn = floor_friction, roll[i]
                    else:
                        o, R = t - WALLS, tR[g, t - WALLS]
                        c0, c1, c2 = x[i, 0] - tp[g, o, 0], x[i, 1] - tp[g, o, 1], x[i, 2] - tp[g, o, 2]
                        p0 = R[0, 0] * c0 + R[1, 0] * c1 + R[2, 0] * c2
                        p1 = R[0, 1] * c0 + R[1, 1] * c1 + R[2, 1] * c2
                        p2 = R[0, 2] * c0 + R[1, 2] * c1 + R[2, 2] * c2
                        d = td[o]
                        phi = distance(tk[o], d, p0, p1, p2)
                        if phi >= r[i]:
                            wall[i, t] = 0.0
                            continue
                        h = 0.02 * r[i]
                        g0 = distance(tk[o], d, p0 + h, p1, p2) - distance(tk[o], d, p0 - h, p1, p2)
                        g1 = distance(tk[o], d, p0, p1 + h, p2) - distance(tk[o], d, p0, p1 - h, p2)
                        g2 = distance(tk[o], d, p0, p1, p2 + h) - distance(tk[o], d, p0, p1, p2 - h)
                        z = max(math.sqrt(g0 * g0 + g1 * g1 + g2 * g2), 1e-12)
                        for a in range(3):
                            n[a] = (R[a, 0] * g0 + R[a, 1] * g1 + R[a, 2] * g2) / z
                        q0, q1, q2 = tw[g, o, 0], tw[g, o, 1], tw[g, o, 2]
                        u0 = tv[g, o, 0] + q1 * c2 - q2 * c1
                        u1 = tv[g, o, 1] + q2 * c0 - q0 * c2
                        u2 = tv[g, o, 2] + q0 * c1 - q1 * c0
                        rub, turn = tf[o], roll[i]
                    rel[0] = v[i, 0] - u0 - r[i] * (w[i, 1] * n[2] - w[i, 2] * n[1])
                    rel[1] = v[i, 1] - u1 - r[i] * (w[i, 2] * n[0] - w[i, 0] * n[2])
                    rel[2] = v[i, 2] - u2 - r[i] * (w[i, 0] * n[1] - w[i, 1] * n[0])
                    spin[0], spin[1], spin[2] = w[i, 0] - q0, w[i, 1] - q1, w[i, 2] - q2
                    part = rel[0] * n[0] + rel[1] * n[1] + rel[2] * n[2]
                    b0, b1, b2 = out[0], out[1], out[2]
                    touch(n, part, r[i] - phi, rel, spin, m[i], k, rub, turn, r[i], dt, wall[i, t], out)
                    if t >= WALLS:
                        took[i, t - WALLS, 0] -= (out[0] - b0) * dt
                        took[i, t - WALLS, 1] -= (out[1] - b1) * dt
                        took[i, t - WALLS, 2] -= (out[2] - b2) * dt
                for a in range(6):
                    force[i, a] = out[a]
        for i in prange(N):
            q = 0.0
            for a in range(3):
                v[i, a] += dt * (force[i, a] / m[i] + gravity[a])
                w[i, a] += dt * force[i, 3 + a] / (0.4 * m[i] * r[i] * r[i])
                x[i, a] += dt * v[i, a]
                q += v[i, a] ** 2
            speed[i] = q
        moved += math.sqrt(speed.max()) * dt
    return moved
