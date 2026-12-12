"""bake.py <params.json> <out>: one dandelion seed's flight across the courtyard, once, into <out>/bake.json.

The seed is carried by the air and sinks through it at its own speed: on every step its velocity is the wind where it
is plus a steady fall (about a third of a metre a second, what dandelion seeds are measured to do). The wind is a
steady breeze, a warm updraft off the sunny wall that dies away from it, a little turbulence (sums of sines), and one
gust, `gust` times a fixed puff, at frames gust_at. Where the seed comes down decides the rest: soil in the joint
between two slabs (it can grow), water (it sticks in the puddle) or bare stone. Standard library only; it repeats
byte for byte.
"""
import json
import math
import os
import sys

P = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
FPS, N = 24, P['frames']
DT = 1.0 / FPS / 8          # eight steps a frame
W, S = P['wind'], P['seed']


def bump(f, a, b):
    """0 outside [a, b], a smooth hump inside."""
    if f <= a or f >= b:
        return 0.0
    u = (f - a) / (b - a)
    return math.sin(math.pi * u) ** 2


def wind(x, y, z, f):
    """The air's velocity (m/s) at a point on frame f (fractional)."""
    ramp = min(1.0, max(0.0, (f - S['seed_detach_frame'] + 30) / 30.0))     # the breeze that takes the seed builds for 1.25 s
    u, v = W['u'][0] * ramp, W['u'][1] * ramp
    d = max(0.0, W['wall_y'] - y)                                   # distance out from the sunny wall
    up = W['up'] * math.exp(-d / W['up_fall']) * math.exp(-max(0.0, z - 0.3) / 1.2) * ramp
    t = f / FPS
    k = W['turb']
    tu = k * (math.sin(1.7 * t + 2.1 * x) + 0.6 * math.sin(3.1 * t - 1.3 * y + 0.4))
    tv = k * (math.sin(1.3 * t + 1.7 * y + 1.0) + 0.5 * math.sin(2.7 * t + 0.9 * x))
    tw = k * 0.7 * (math.sin(2.3 * t + 1.1 * x + 0.3) + 0.5 * math.sin(4.1 * t - 1.7 * x))
    g = P['gust'] * bump(f, *P['gust_at'])
    gx, gy, gz = (g * c for c in P['gust_v'])
    return u + tu + gx, v + tv + gy, up + tw + gz


def puddle(x, y, wet=1.0):
    """How far inside the puddle a point is (>0 inside). The film draws the same outline."""
    c = P['puddle']
    dx, dy = (x - c['x']) / c['rx'], (y - c['y']) / c['ry']
    a = math.atan2(dy, dx)
    r = 1.0 + 0.16 * math.sin(3 * a + 0.7) + 0.09 * math.sin(5 * a + 2.1) + 0.05 * math.sin(9 * a)
    return wet * r - math.hypot(dx, dy)


def joint(x, y):
    """Distance (m) from the soil joint the seed can grow in: a line between two slabs."""
    j = P['joint']
    ax, ay, bx, by = j['a'] + j['b']
    px, py = x - ax, y - ay
    lx, ly = bx - ax, by - ay
    t = max(0.0, min(1.0, (px * lx + py * ly) / (lx * lx + ly * ly)))
    return math.hypot(px - t * lx, py - t * ly)


def ground(x, y):
    return P['water_z'] if puddle(x, y) > 0 else 0.0


x, y, z = P['clock']
x, y, z = x + S['off'][0], y + S['off'][1], z + S['off'][2]
path, spin, where, landed = [], [], None, None
yaw = 0.0
for f in range(1, N + 1):
    if f > S['seed_detach_frame'] and landed is None:
        for k in range(8):
            fr = f - 1 + k / 8.0
            u, v, w = wind(x, y, z, fr)
            x, y, z = x + u * DT, y + v * DT, z + (w - S['sink']) * DT
            yaw += S['spin'] * DT * (1.0 + 0.5 * math.sin(fr * 0.11))
            if z <= ground(x, y) + S['rest']:
                z = ground(x, y) + S['rest']
                landed = f
                if puddle(x, y) > 0:
                    where = 'water'
                elif joint(x, y) < P['joint']['w'] / 2:
                    where = 'soil'
                else:
                    where = 'stone'
                break
    path.append([round(x, 5), round(y, 5), round(z, 5)])
    spin.append(round(yaw, 4))



def lerp(tab, f):
    """Straight lines through [frame, value] pairs."""
    if f <= tab[0][0]:
        return tab[0][1]
    for (fa, va), (fb, vb) in zip(tab, tab[1:]):
        if f <= fb:
            return va + (vb - va) * (f - fa) / (fb - fa)
    return tab[-1][1]


# the film's two clocks: days for what grows, the hour of the day for the light; and the puddle drying in the sun
days = [round(lerp(P['days'], f), 4) for f in range(1, N + 1)]
hour = [round(lerp(P['hours'], f), 4) for f in range(1, N + 1)]
wet = [round(max(0.0, 1.0 - d / P['dry_days']) ** 0.7, 4) for d in days]
hi = max(p[2] for p in path)
out = {'frames': N, 'seed_detach_frame': S['seed_detach_frame'], 'landed': landed, 'where': where, 'path': path, 'yaw': spin,
       'days': days, 'hour': hour, 'wet': wet, 'gust_at': P['gust_at'],
       'high': round(hi, 4), 'gust': P['gust'],
       'near_water': round(min(p[2] - P['water_z'] for p, f in zip(path, range(1, N + 1))
                               if puddle(p[0], p[1]) > 0 and f > S['seed_detach_frame']) if any(
           puddle(p[0], p[1]) > 0 for p in path) else 1.0, 4)}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'bake.json'), 'w') as fh:
    json.dump(out, fh, separators=(',', ':'))
print('released', S['seed_detach_frame'], '; landed', landed, 'on', where, 'at', path[-1], '; highest', round(hi, 3),
      '; closest to the water', out['near_water'])
