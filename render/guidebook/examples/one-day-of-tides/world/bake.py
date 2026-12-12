# bake.py: one real day of water, from the NOAA file in data/ (kept as it arrived), turned into the film's numbers.
# Every frame gets a clock time, the water level at that time (the six-minute readings joined by straight lines), the
# sun where it stood over San Francisco at that minute, the passing ship and its wake, and what the boat does about it.
# film.py, shots.py and mix.py read only out/bake.json.
#   python3 bake.py params.json out
import csv, json, math, os, sys

P = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'params.json'))
OUT = sys.argv[2] if len(sys.argv) > 2 else 'out'
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.reader(open(os.path.join(here, 'data', 'water_level.csv'))))[1:]
READ = [(int(r[0][11:13]) * 60 + int(r[0][14:16]), float(r[1])) for r in rows]
N = P['frames']


def level(minute):
    for (a, x), (b, y) in zip(READ, READ[1:]):
        if a <= minute <= b:
            return x + (y - x) * (minute - a) / (b - a)
    return READ[-1][1]


def clock(f):
    """Film frame to minutes after midnight: slow at dawn, fast through the flood, nearly real time from the high to the
    wake, fast again through the ebb."""
    for (f0, m0), (f1, m1) in zip(P['clock'], P['clock'][1:]):
        if f0 <= f <= f1:
            return m0 + (m1 - m0) * (f - f0) / (f1 - f0)
    return P['clock'][-1][1]


PROF = P['profile']


def ground(x):
    """The mud along the boat's line, metres above the datum: the land, the bank the boat lies on, the long flat, the
    channel."""
    for (x0, z0), (x1, z1) in zip(PROF, PROF[1:]):
        if x < x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0) if x >= x0 else z0
    return PROF[-1][1] - 1.2 * min(1.0, (x - PROF[-1][0]) / 6.0)


def edge(z):
    """Where the water's edge is, on the boat's line, for a level z."""
    if z >= PROF[0][1]:
        return PROF[0][0]
    for (x0, z0), (x1, z1) in zip(PROF, PROF[1:]):
        if z >= z1:
            return round(x0 + (z0 - z) * (x1 - x0) / (z0 - z1), 4)
    return round(PROF[-1][0] + 6.0 * min(1.0, (PROF[-1][1] - z) / 1.2), 4)


def sun(minute):
    """Where the sun stood (bearing from north, elevation, degrees) at station 9414290 on 24 November, local standard time."""
    lat, lon, tz, doy = math.radians(37.8063), -122.4659, -8, 328
    g = 2 * math.pi / 365 * (doy - 1 + (minute / 60 - 12) / 24)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
           - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    ha = math.radians((minute + eqt + 4 * lon - 60 * tz) / 4 - 180)
    el = math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(ha))
    az = math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(lat) - math.tan(dec) * math.cos(lat))) + 180
    return [round(az, 3), round(math.degrees(el), 3)]


W, B = P['wave'], P['boat']
ships = P['ships']
# ---- the wake: a crest that leaves the deep water at x0 on frame f0 and runs in at the speed shallow water allows
# (k times the square root of g times the depth), growing as the water under it gets shallower
crest, amp = [None] * (N + 3), [0.0] * (N + 3)
if ships:
    x = W['x0']
    for f in range(W['f0'], N + 3):
        h = max(0.03, level(clock(f)) - ground(x))
        crest[f] = round(x, 4)
        amp[f] = round(min(W['amp'] * (max(0.03, level(clock(W['f0'])) - ground(W['x0'])) / h) ** 0.25, 0.14), 5)
        x -= W['k'] * math.sqrt(9.81 * h) / 24.0
        if x < edge(level(clock(f))) - 2.5:
            break


def surge(x, f):
    """The wake at x on frame f: the crest, a trough behind it, and a smaller second crest."""
    if crest[f] is None:
        return 0.0
    u = (x - crest[f]) / W['width']
    return amp[f] * (math.exp(-u * u) - 0.35 * math.exp(-(u - 1.6) ** 2) + 0.4 * math.exp(-(u - 3.4) ** 2))


# ---- the boat: aground and heeled until the water at it reaches 'float'; then it rights, the backwash takes it off the
# bank, and from then on it rides at its draft wherever the water is deep enough
slope = math.degrees(math.atan((ground(B['x'] - 1.5) - ground(B['x'] + 1.5)) / 3.0))
fr, lv, wet, sn, bx, bz, heel, pitch = [], [], [], [], [], [], [], []
afloat, at, best, top, to = None, B['x'], -9.0, -9.0, B['x']
for f in range(1, N + 3):
    m = clock(f)
    L = level(m)
    here_ = L + surge(B['x'], f)
    best = max(best, here_)
    top = max(top, L + surge(edge(L) - 0.3, f))
    fr.append(round(m, 4)); lv.append(round(L, 5)); wet.append(round(top, 5)); sn.append(sun(m))
    if afloat is None and here_ >= B['float']:
        afloat = f
    if afloat is None:
        bx.append(B['x']); bz.append(round(ground(B['x']) - B['sink'], 5)); heel.append(B['heel']); pitch.append(round(slope, 4))
        continue
    k = min(1.0, (f - afloat) / 30.0)
    k = k * k * (3 - 2 * k)
    if f == afloat:
        to = edge(L - B['draft'] - 0.03)                         # where the water is deep enough for it, on the high
    off = min(1.0, max(0.0, (f - afloat - 4) / 44.0))
    want = B['x'] + (to - B['x']) * off * off * (3 - 2 * off)   # the backwash takes it off the bank, in two seconds
    if off >= 1.0:
        want = max(want, edge(L - B['draft'] - 0.03))           # then it goes out with the water
    at = max(at, want)
    z = L + surge(at, f) - B['draft']
    bx.append(round(at, 4)); bz.append(round(max(ground(at) - B['sink'], z), 5))
    heel.append(round(B['heel'] * (1 - k), 4)); pitch.append(round(slope * (1 - k), 4))
ship = None
if ships:
    ship = [round(P['ship']['y0'] + P['ship']['speed'] * (f - P['ship']['f0']), 3) for f in range(1, N + 3)]
high = max(READ, key=lambda r: r[1] if r[0] < 720 else -9)
os.makedirs(OUT, exist_ok=True)
json.dump({'clock': fr, 'level': lv, 'wet': wet, 'sun': sn, 'edge': [edge(v) for v in lv], 'crest': crest[1:], 'amp': amp[1:],
           'afloat': afloat, 'boat': {'x': bx, 'z': bz, 'heel': heel, 'pitch': pitch}, 'ship': ship, 'high': high,
           'needs': B['float'], 'best': round(best, 4), 'readings': len(READ)},
          open(os.path.join(OUT, 'bake.json'), 'w'), separators=(',', ':'))
print('afloat at frame', afloat, '; morning high', high, '; water at the boat, best', round(best, 4), 'needs', B['float'])
