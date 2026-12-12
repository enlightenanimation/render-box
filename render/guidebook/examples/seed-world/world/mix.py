# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "A World from a Seed": 624 frames at 24. Everything that happens is read from bake.json: when the seed
# lets go, how fast it flies, whether the gust comes, where it lands and on which frame, the days and the hour of the
# day. The instruments are VSCO 2 CE (CC0); the air, the sparrows, the crickets and the landing are made here.
import json, math
from sampler import *

load()
N = 624
T = N / 24.0
M = Mix(T)
fx, amb, mus = M.z(), M.z(), M.z()
BK = json.load(open('bake.json'))
REL, LAND, WHERE = BK['seed_detach_frame'], BK['landed'] or 9999, BK['where']
GROW = WHERE == 'soil'
X = np.arange(M.N) / SR
R = np.random.RandomState(31)


def frames(k):
    return np.interp(X * 24 + 1, np.arange(1, len(k) + 1), k)


def mg(inst, n, f, sec, g, pan=0.0, **k):
    M.add(mus, note(inst, midi(n) if isinstance(n, str) else n, sec, g, **k), at(f), 1.0, pan)


def sus(n, f, sec, g, pan=0.0, att=0.7, rel=1.4):
    m = midi(n)
    mg('csus' if m < 55 else ('asus' if m < 64 else 'vsus'), n, f, sec, g, pan, att=att, rel=rel)


def chord(ns, f, sec, g, att=0.7, rel=1.4):
    for q, n in enumerate(ns):
        sus(n, f, sec, g, -0.35 + 0.7 * q / max(1, len(ns) - 1), att, rel)


def arp(ns, f0, f1, step, g, pan=0.25):
    for k, f in enumerate(range(f0, f1, step)):
        mg('harp', ns[k % len(ns)], f, 1.6, g, pan - 0.15 * (k % 2))


# the sun: is it up on this frame (the same June day at 48 degrees north as the picture)
LAT, DEC = math.radians(48.0), math.radians(23.3)
hr = np.array(BK['hour'])
h = np.radians(15.0 * ((hr % 24.0) - 12.0))
el = np.arcsin(math.sin(LAT) * math.sin(DEC) + math.cos(LAT) * math.cos(DEC) * np.cos(h))
day = np.clip((el + 0.06) / 0.14, 0, 1)
DAY = frames(day)[:, None]

# ---- the courtyard air: a soft breeze that breathes, the town far off, and the flight's own rush of air
P = np.array(BK['path'])
sp = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1) * 24]
fly = np.clip(frames(sp) / 0.6, 0, 1.6)[:, None]
gust = np.interp(X, np.linspace(0, T, 50), 0.5 + 0.5 * R.random(50))[:, None]
M.add(amb, noise_(T, 60, 700, 1.0) * gust * (0.5 + 0.5 * DAY), 0, 0.045)
M.add(amb, noise_(T, 35, 220, 1.2) * (0.3 + 0.7 * DAY), 0, 0.03)          # the town
M.add(amb, noise_(T, 900, 6000, 0.6) * fly * 0.5, 0, 0.03)                # air past the seed while it flies
g_on = BK['gust']
if g_on:  # the gust: a swell of wind that lifts it off the water
    a, b = BK['gust_at']
    e = np.clip(np.sin(np.pi * np.clip((X * 24 + 1 - a + 6) / (b - a + 10), 0, 1)), 0, 1)[:, None] ** 2
    M.add(fx, noise_(T, 120, 4500, 0.7) * e, 0, 0.09, 0.2)


# ---- sparrows by day, crickets by night
def chirp(t, g, pan, n=3):
    for k in range(n):
        d = R.uniform(0.05, 0.11)
        m = int(d * SR)
        tt = np.arange(m) / SR
        f0, f1 = R.uniform(3600, 4800), R.uniform(2600, 6200)
        f = f0 + (f1 - f0) * tt / d + 300 * np.sin(2 * np.pi * 60 * tt)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 0.6
        M.add(amb, reverb(np.repeat(x[:, None], 2, 1), 0.5, 0.25, 7000), t + k * R.uniform(0.09, 0.16), g, pan)


t = 0.2
while t < T - 0.5:
    t += R.exponential(0.9)
    f = int(t * 24) + 1
    if f <= N and day[min(f, N) - 1] > 0.5:
        chirp(t, R.uniform(0.006, 0.016), R.uniform(-0.8, 0.8), R.randint(2, 5))
cr = np.sin(2 * np.pi * 4300 * X) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * X))) * (np.sin(2 * np.pi * 1.6 * X) > 0.2)
M.add(amb, np.repeat(cr[:, None], 2, 1) * (1 - DAY) ** 2, 0, 0.004)
# the time-lapse: each day goes past in a breath
for f0 in range(313, 361, 16):
    n_ = int(0.8 * SR)
    M.add(amb, noise_(0.8, 300, 4000, 0.7) * np.sin(np.pi * np.linspace(0, 1, n_))[:, None] ** 2, at(f0), 0.03, 0.3)

# ---- the seed lets go, and where it comes down
M.add(fx, tap(116, 3000, 9000, 0.02, 0.002), at(REL), 0.03, 0.1)
if WHERE == 'soil':
    M.add(fx, tap(302, 900, 5000, 0.03, 0.003), at(LAND), 0.05, 0.15)
    M.add(fx, modal([(2400, 1, 0.05), (3900, 0.4, 0.03)], 0.2, 0.0, 3), at(LAND), 0.012, 0.15)
elif WHERE == 'water':  # a plip, and the rings
    n_ = int(0.35 * SR)
    tt = np.arange(n_) / SR
    pl = np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-tt / 0.03) + 700) / SR) * np.exp(-tt / 0.06)
    M.add(fx, reverb(np.repeat(pl[:, None], 2, 1), 0.6, 0.3), at(LAND), 0.05, -0.1)
# the evening seeds lifting away from the new clock
if GROW:
    for k in range(14):
        n_ = int(1.2 * SR)
        M.add(fx, noise_(1.2, 2500, 9000, 0.4) * np.sin(np.pi * np.linspace(0, 1, n_))[:, None] ** 3, at(585 + k * 2.7 + R.uniform(0, 2)), 0.012, R.uniform(-0.6, 0.6))

# ---- music: G major, light, while the seed waits and flies; it thins over the puddle; after that the edit decides
mg('csus', 'G1', 1, 6.0, 0.08, -0.2, att=1.5, rel=1.5)
for f, n in ((20, 'D4'), (44, 'G4'), (66, 'B4'), (88, 'A4'), (104, 'D5')):
    mg('harp', n, f, 2.5, 0.08, 0.25)
mg('glk', 'D6', REL, 2.0, 0.05, 0.3)
for f0, ns in ((133, ['G3', 'B3', 'D4', 'G4']), (154, ['D3', 'A3', 'D4', 'F#4']), (175, ['E3', 'G3', 'B3', 'E4']), (196, ['C3', 'G3', 'C4', 'E4'])):
    chord(ns[:3], f0, 1.8, 0.05, att=0.5, rel=1.0)
    arp(ns, f0, f0 + 21, 3, 0.06)
chord(['E2', 'B2', 'G3'], 217, 2.4, 0.06, att=0.8, rel=1.2)  # over the water
for f, n in ((222, 'B4'), (240, 'A4'), (256, 'G4')):
    mg('harp', n, f, 2.0, 0.05, 0.3)
if WHERE == 'soil':
    for k, n in enumerate(['D4', 'G4', 'B4', 'D5', 'G5']):  # the gust lifts it
        mg('harp', n, 270 + k * 3, 1.6, 0.06, -0.2 + 0.1 * k)
    mg('glk', 'G5', LAND, 2.0, 0.05, 0.2)
    chord(['G2', 'D3', 'B3'], LAND + 2, 2.4, 0.05, att=0.6, rel=1.2)
    for k, ns in enumerate((['G2', 'D3', 'G3'], ['E2', 'B2', 'G3'], ['C3', 'G3', 'E4'])):  # the days
        chord(ns, 313 + 16 * k, 0.7, 0.045, att=0.4, rel=0.6)
        mg('harp', ns[-1], 313 + 16 * k + 4, 1.2, 0.05, 0.3)
    for k in range(0, 60, 6):  # it comes up: little steps upward
        mg('cpizz', ['G2', 'D3'][(k // 6) % 2], 361 + k, 0.6, 0.08, -0.25)
        mg('harp', ['G4', 'A4', 'B4', 'D5', 'E5'][(k // 6) % 5], 361 + k + 3, 1.2, 0.05, 0.3)
    for f, ns in ((421, ['G2', 'D3', 'B3', 'G4']), (441, ['C3', 'G3', 'E4', 'G4']), (461, ['D3', 'A3', 'F#4', 'A4'])):
        chord(ns, f, 1.9, 0.055, att=0.7, rel=1.3)
    arp(['G3', 'B3', 'D4', 'G4', 'B4', 'D5'], 421, 481, 4, 0.045)
    for k, n in enumerate(['D5', 'F#5', 'A5', 'D6', 'A5', 'F#5']):  # the flower opens to the sun
        mg('glk', n, 497 + k * 2.5, 1.6, 0.035, 0.3 - 0.1 * k)
    chord(['D3', 'A3', 'F#4'], 481, 2.4, 0.05)
    chord(['G2', 'D3', 'B3', 'G4'], 511, 1.8, 0.05)
    chord(['A2', 'E3', 'C#4'], 541, 1.0, 0.045)  # it closes, and waits
    mg('harp', 'E4', 552, 1.4, 0.05, 0.3)
    chord(['D3', 'A3', 'D4', 'F#4'], 565, 1.2, 0.055)  # and opens white
    for k, n in enumerate(['D5', 'A5', 'D6']):
        mg('glk', n, 566 + 3 * k, 1.6, 0.035, 0.25)
    chord(['G1', 'D2', 'B2', 'G3', 'D4', 'G4'], 577, 2.0, 0.07, att=0.9, rel=1.6)  # evening: home
    arp(['G4', 'B4', 'D5', 'G5', 'D5', 'B4'], 585, 622, 4, 0.045, 0.1)
    for k in range(10):
        mg('glk', ['G5', 'B5', 'D6'][k % 3], 588 + k * 3.4, 1.4, 0.022, R.uniform(-0.5, 0.5))
    mg('tri', 'C6', 604, 2.0, 0.025, 0.4)
else:
    mg('csus', 'E1', LAND, 3.0, 0.08, -0.2, att=0.4, rel=1.5)  # it is held: the music stops where the seed did
    mg('harp', 'E4', LAND + 2, 2.0, 0.05, 0.3)
    for k, ns in enumerate((['E2', 'B2', 'G3'], ['A2', 'E3', 'C4'], ['E2', 'B2', 'G3'])):
        chord(ns, 313 + 16 * k, 0.7, 0.04, att=0.5, rel=0.6)
    mg('csus', 'E1', 380, 3.0, 0.06, -0.2, att=1.2, rel=1.5)
    for f, n in ((400, 'B3'), (440, 'G3'), (480, 'A3'), (520, 'E3')):
        mg('harp', n, f, 2.5, 0.045, 0.25)
    chord(['A2', 'E3', 'C4'], 460, 2.0, 0.045, att=1.0, rel=1.4)
    chord(['C3', 'G3', 'D4'], 541, 1.5, 0.04, att=1.0, rel=1.4)
    chord(['E2', 'B2', 'F#3', 'A3'], 577, 2.0, 0.05, att=1.2, rel=1.8)  # evening, and nothing goes: it hangs
    mg('harp', 'F#4', 600, 2.0, 0.04, 0.3)
# ---- the mix
mix = reverb(fx, 0.8, 0.12) + amb + reverb(mus, 2.4, 0.3)
mix = mix * M.env([(0, 0), (0.08, 1), (T - 1.0, 1), (T, 0)])
mix = mix / max(1e-6, np.abs(mix).max()) * 0.84
write('out/mix.wav', np.tanh(mix * 1.6) * 0.89)  # 1.6: about -15 LUFS, as the other films
print('mix', round(T, 2), 's; landed', LAND, 'on', WHERE)
