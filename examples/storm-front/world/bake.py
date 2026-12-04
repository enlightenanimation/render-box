"""bake.py <params.json> <out>: the storm front, the wind it brings and the old weathercock on the barn, once, into
<out>/bake.json.

The wind on every step is a front passing over the farm: before it, a light breeze from the south-south-east; as the
gust front arrives it veers to the south-west and rises to a gust, then settles to a strong wind, with a little
turbulence made of sums of sines. The weathercock turns on a rusted spindle. The wind on its tail turns it with a
torque k v^2 sin(wind - heading); the rust holds it fast while that torque is below `rust` (newton metres), and once
it is beaten the bond is broken and the spindle turns with only a little friction. Free, the cock swings like a
damped pendulum: it overshoots the wind, comes back and settles. Lightning strikes at three distances and bearings,
and each thunderclap comes as late as sound takes to cover the distance. Standard library only; it repeats byte for byte.
"""
import json
import math
import os
import sys

P = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
FPS, N = 24, P['frames']
W, V = P['wind'], P['vane']
SUB = 10                                         # steps a frame
F_FRONT = W['front_frame']                       # the gust front reaches the barn


def sm(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def wind(f):
    """Speed (m/s) and the direction it blows from (degrees clockwise from north) at frame f (fractional)."""
    t = f / FPS
    veer = sm(F_FRONT - 18, F_FRONT + 22, f)
    frm = W['before_from'] + (W['after_from'] - W['before_from']) * veer
    base = W['before'] + (W['after'] - W['before']) * sm(F_FRONT - 10, F_FRONT + 30, f)
    g0 = F_FRONT + W['gust_after']
    gust = W['gust'] * math.exp(-((f - g0) / W['gust_width']) ** 2)
    turb = sum(a * math.sin(2 * math.pi * fr * t + ph) for a, fr, ph in ((0.55, 0.31, 0.4), (0.35, 0.83, 1.9), (0.22, 1.7, 3.1)))
    turb *= 0.25 + 0.75 * veer
    frm += (6.0 * math.sin(2 * math.pi * 0.21 * t + 0.7) + 3.5 * math.sin(2 * math.pi * 0.67 * t + 2.2)) * veer
    return max(0.0, base + gust + turb), frm


k = 0.5 * 1.2 * V['cd'] * V['area'] * V['arm']    # torque per (m/s)^2 at right angles
phi, om = float(V['heading']), 0.0               # degrees, degrees a second
free, broke = False, None
dt = 1.0 / (FPS * SUB)
rows, peak = [], (0.0, 0)
for f in range(1, N + 1):
    for s in range(SUB):
        ff = f - 1 + s / SUB
        v, frm = wind(ff)
        d = (frm - phi + 180.0) % 360.0 - 180.0  # how far the wind is round from where it points
        tq = k * v * v * math.sin(math.radians(d))
        if not free:
            if abs(tq) > peak[0]:
                peak = (abs(tq), f)
            if abs(tq) > P['rust']:              # the rust gives
                free, broke = True, f
        if free:
            c = V['damp'] * (0.4 + v)            # the tail is damped by the air it swings through
            fr_ = V['turn'] * (1 if om > 0 else -1 if om < 0 else 0)
            acc = math.degrees((tq - fr_) / V['inertia']) - c * om
            om += acc * dt
            phi += om * dt
    v, frm = wind(f)
    d = (frm - phi + 180.0) % 360.0 - 180.0
    tq = k * v * v * math.sin(math.radians(d))
    rows.append([round(v, 4), round(frm, 3), round(phi % 360.0, 3), round(tq, 4), round(om, 3)])

THUNDER = [[fl, km, round(fl + km * 1000.0 / 343.0 * FPS, 1), b] for fl, km, b in P['lightning']]   # flash, km, thunder, bearing
rain = [round(sm(P['rain_from'], P['rain_from'] + 60, f) * (0.7 + 0.3 * sm(P['rain_from'] + 60, N, f)), 4) for f in range(1, N + 1)]
cover = [round(sm(F_FRONT - 150, F_FRONT + 40, f), 4) for f in range(1, N + 1)]
out = {'frames': N, 'rust': P['rust'], 'broke': broke, 'peak_torque': round(peak[0], 3), 'peak_frame': peak[1],
       'front_frame': F_FRONT, 'k': round(k, 6), 'thunder': THUNDER, 'wind': rows, 'rain': rain, 'cover': cover}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'bake.json'), 'w') as fh:
    json.dump(out, fh, separators=(',', ':'))
end = rows[-1]
print('rust', P['rust'], 'N m ; the gust turns it with up to', round(peak[0], 2), 'N m at frame', peak[1], ';',
      ('it breaks free at frame %d and ends at %.0f deg, the wind from %.0f' % (broke, end[2], end[1])) if broke else
      ('it holds, still at %.0f deg with the wind from %.0f' % (end[2], end[1])),
      '; thunder at', [t[2] for t in THUNDER])
