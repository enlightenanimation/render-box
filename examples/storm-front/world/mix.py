# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "Storm Front": 624 frames at 24. Everything that happens is read from bake.json: how hard the wind
# blows on every frame, how hard it leans on the rusted vane, whether and when the rust gives, how the vane swings, the
# rain, and when each thunderclap arrives. The instruments are VSCO 2 CE (CC0); the wind, the grass, the rust, the rain
# and the thunder are made here.
import json
from sampler import *

load()
N = 624
T = N / 24.0
M = Mix(T)
fx, amb, mus = M.z(), M.z(), M.z()
BK = json.load(open('bake.json'))
W = np.array(BK['wind'])
BROKE = BK['broke']
X = np.arange(M.N) / SR
FR = X * 24 + 1                                    # the film frame at each sample
R = np.random.RandomState(31)
SHOTS = [(1, 72), (73, 138), (139, 210), (211, 282), (283, 342), (343, 414), (415, 486), (487, 552), (553, 624)]


def frames(k):
    return np.interp(FR, np.arange(1, len(k) + 1), k)


V = frames(W[:, 0])                                # the wind, m/s
TQ = np.abs(frames(W[:, 3]))                       # how hard it leans on the vane, N m
OM = np.abs(frames(W[:, 4]))                       # how fast the vane turns, deg/s
RN = frames(np.array(BK['rain']))


def by_shot(g):
    """A level for each shot (how near the camera is to a thing), eased across the cuts."""
    a = np.zeros(M.N)
    for (s0, s1), v in zip(SHOTS, g):
        a[(FR >= s0) & (FR < s1 + 1)] = v
    k = int(0.15 * SR)
    return np.convolve(a, np.ones(k) / k, mode='same')


NEAR_VANE = by_shot([0.25, 1.0, 0.18, 0.3, 1.0, 0.45, 0.35, 0.4, 0.9])
NEAR_SOCK = by_shot([0.1, 0.05, 1.0, 0.35, 0.05, 0.3, 0.2, 0.15, 0.3])


def mg(inst, n, f, sec, g, pan=0.0, **k):
    M.add(mus, note(inst, midi(n) if isinstance(n, str) else n, sec, g, **k), at(f), 1.0, pan)


def sus(n, f, sec, g, pan=0.0, att=0.7, rel=1.4):
    m = midi(n)
    mg('csus' if m < 55 else ('asus' if m < 64 else 'vsus'), n, f, sec, g, pan, att=att, rel=rel)


def chord(ns, f, sec, g, att=0.7, rel=1.4):
    for q, n in enumerate(ns):
        sus(n, f, sec, g, -0.35 + 0.7 * q / max(1, len(ns) - 1), att, rel)


def arp(ns, f0, f1, step, g, pan=0.25):
    for k, f in enumerate(range(int(f0), int(f1), step)):
        mg('harp', ns[k % len(ns)], f, 1.8, g, pan - 0.15 * (k % 2))


def glide(f_, amp):
    """A tone that follows a frequency curve sample by sample."""
    return np.sin(2 * np.pi * np.cumsum(f_) / SR) * amp


# ---- the wind: a low roar that grows with the square of its speed, a thin whistle in the gusts, the grass hissing
M.add(amb, noise_(T, 30, 260, 1.0) * ((V / 10.0) ** 2)[:, None], 0, 0.2)
M.add(amb, noise_(T, 250, 1500, 0.6) * ((V / 10.0) ** 1.6)[:, None], 0, 0.05)
lfo = filt(R.normal(0, 1, M.N), None, 1.5, 2)
lfo /= np.abs(lfo).max()
wh = np.clip((V - 5.0) / 8.0, 0, 1.6) ** 1.5 * (0.6 + 0.4 * lfo)
M.add(amb, glide(380 + 38 * V + 30 * np.sin(2 * np.pi * 0.23 * X), wh), 0, 0.006, -0.3)
M.add(amb, glide(610 + 52 * V + 45 * np.sin(2 * np.pi * 0.17 * X + 1), wh * 0.6), 0, 0.004, 0.3)
rus = (V / 10.0) ** 1.3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.41 * X + 0.3)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * X))
M.add(amb, noise_(T, 1800, 9000, 0.3) * rus[:, None], 0, 0.07)
# the windsock's cloth: flapping faster as the wind rises
fl = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(4.0 + 0.45 * V) / SR), 0, 1) ** 4
M.add(fx, noise_(T, 300, 4000, 0.4) * (fl * (V / 10.0) ** 1.2 * NEAR_SOCK)[:, None], 0, 0.05, -0.2)

# ---- the evening before it: birds in the hedge, falling quiet as the wind gets up
t = 0.4
while t < at(150):
    if R.random() < max(0.0, 1.0 - (t * 24) / 150.0):
        for k in range(R.randint(2, 4)):
            n_ = int(0.07 * SR)
            tt = np.arange(n_) / SR
            f0 = R.uniform(3000, 4200)
            ch = np.sin(2 * np.pi * np.cumsum(f0 + 1400 * tt / 0.07) / SR) * np.sin(np.pi * tt / 0.07) ** 2
            M.add(amb, reverb(np.repeat(ch[:, None], 2, 1), 0.5, 0.25), t + 0.09 * k, 0.006, R.uniform(-0.7, 0.7))
    t += R.exponential(0.7)

# ---- the rust: while the vane is held, it creaks under the wind; when the rust gives, a crack and a squealing turn
stuck = OM < 1e-6
t = 0.2
while t < T:
    i = int(t * SR)
    if i >= M.N:
        break
    q = TQ[i] / 3.0
    if stuck[i] and q > 0.3:
        dur = R.uniform(0.12, 0.4)
        n_ = int(dur * SR)
        imp = np.zeros(n_)
        rate = R.uniform(35, 70)
        pos = np.cumsum(R.uniform(0.6, 1.4, int(dur * rate) + 2) / rate)
        pos = (pos[pos < dur] * SR).astype(int)
        imp[pos] = R.uniform(0.5, 1.0, len(pos))
        f0 = R.uniform(700, 1300)
        ker = modal([(f0, 1.0, 0.006), (2.27 * f0, 0.5, 0.004), (3.9 * f0, 0.2, 0.002)], 0.03)
        cr = np.convolve(imp, ker)[:n_] * np.sin(np.pi * np.arange(n_) / n_)
        M.add(fx, cr / (np.abs(cr).max() + 1e-9), t, 0.05 * min(q, 1.5) * NEAR_VANE[i], 0.1)
    t += R.exponential(1.0 / (0.25 + 3.0 * min(q, 1.5) ** 2))
if BROKE:
    tb = at(BROKE)
    g = NEAR_VANE[int(tb * SR)]
    M.add(fx, modal([(310, 1, 0.25), (870, 0.6, 0.15), (2400, 0.3, 0.06), (4100, 0.15, 0.03)], 1.0, 0.6, 9), tb, 0.12 * g, 0.1)
    M.add(fx, noise_(0.2, 800, 7000, 0.3) * np.exp(-np.arange(int(0.2 * SR)) / SR / 0.03)[:, None], tb, 0.08 * g)
    sq = glide(520 + 2.2 * OM, np.clip(OM / 150.0, 0, 1) * (FR >= BROKE))
    sq *= 0.7 + 0.3 * np.sin(2 * np.pi * 37 * X)
    M.add(fx, np.repeat((sq * NEAR_VANE)[:, None], 2, 1), 0, 0.03, 0.1)

# ---- the rain: a hiss over everything, drops on the grass, a drumming on the slates
M.add(amb, noise_(T, 400, 11000, 0.25) * RN[:, None], 0, 0.08)
imp = np.zeros((M.N, 2))
hit = R.random(M.N) < RN * 1400 / SR
imp[hit, R.randint(0, 2, hit.sum())] = R.uniform(0.2, 1.0, hit.sum()) ** 2
M.add(amb, filt(imp, 1200, 8000, 2), 0, 0.5)
imp = np.zeros((M.N, 2))
hit = R.random(M.N) < RN * 500 / SR
imp[hit, R.randint(0, 2, hit.sum())] = R.uniform(0.2, 1.0, hit.sum())
M.add(amb, filt(imp, 180, 2400, 2) * NEAR_VANE[:, None], 0, 0.5)

# ---- the thunder: each clap as late as the sound takes to come, a crack first when it is close, then the long roll
for fl_, km, thf, b in BK['thunder']:
    L = 4.0 + 3.0 * km
    n_ = int(L * SR)
    tt = np.arange(n_) / SR
    env = np.zeros(n_)
    for k in range(R.randint(3, 6)):
        t0 = R.uniform(0, 0.4 + 0.6 * km) * (k > 0)
        env += R.uniform(0.4, 1.0) * np.clip((tt - t0) / (0.05 + 0.15 * km), 0, 1) * np.exp(-np.clip(tt - t0, 0, None) / (0.6 + 0.5 * km))
    rb = noise_(L, 20, 380 / (0.5 + km), 1.0) * env[:, None]
    M.add(fx, rb / (np.abs(rb).max() + 1e-9), at(thf), 0.45 / (0.4 + km), -0.2 if b > 180 else 0.2)
    if km < 0.6:
        cr = noise_(0.35, 500, 9000, 0.2) * np.exp(-np.arange(int(0.35 * SR)) / SR / 0.05)[:, None]
        M.add(fx, cr, at(thf), 0.3, 0.2)

# ---- music: a gentle evening in G; E minor as the front comes; then the bake decides
arp(['G3', 'B3', 'D4', 'G4', 'D4', 'B3'], 4, 130, 8, 0.045)
chord(['G2', 'D3', 'B3'], 6, 5.0, 0.03, att=2.0, rel=2.0)
mg('vsus', 'D4', 70, 3.0, 0.025, 0.2, att=1.2, rel=1.5)
for f in (139, 199, 259):
    mg('csus', 'E1', f, 2.8, 0.06, -0.2, att=1.5, rel=1.2)
chord(['E3', 'G3', 'B3'], 150, 4.0, 0.03, att=1.6)
for f in list(range(200, 250, 12)) + list(range(250, 292, 8)):
    mg('cpizz', 'E1', f, 0.5, 0.06, -0.2)
chord(['E2', 'B2', 'G3', 'E4'], 262, 1.4, 0.05, att=0.5, rel=0.6)            # the gust front
chord(['F2', 'B2', 'F#3', 'C4'], 284, 0.5 if BROKE else 2.4, 0.045, att=0.3, rel=0.4 if BROKE else 1.0)   # the strain
if BROKE:
    chord(['G2', 'D3', 'B3', 'G4'], BROKE + 1, 3.2, 0.065, att=0.4, rel=1.6)  # the rust gives
    arp(['G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5'], BROKE + 1, BROKE + 22, 3, 0.05, 0.15)
    chord(['C3', 'G3', 'E4'], 330, 2.5, 0.05)
    chord(['D2', 'A2', 'F#3', 'D4'], 372, 2.8, 0.05)
    chord(['G2', 'D3', 'B3', 'G4'], 428, 3.6, 0.055)
    arp(['G3', 'D4', 'B4', 'D4'], 440, 540, 12, 0.035, 0.1)
    mg('csus', 'G1', 470, 4.0, 0.05, -0.2, att=1.5, rel=1.5)
    for k, n in enumerate(('G5', 'D6', 'B5')):
        mg('glk', n, 562 + 3 * k, 1.8, 0.03, 0.3)
    chord(['G2', 'D3', 'B3', 'G4'], 562, 2.4, 0.06, att=0.4)
    chord(['G1', 'D2', 'B2', 'G3', 'D4'], 586, 3.0, 0.07, att=0.8, rel=1.8)    # true into the storm
    mg('tri', 'C6', 594, 2.0, 0.025, 0.4)
else:
    chord(['E2', 'F2', 'B2'], 330, 3.0, 0.05, att=0.8)                         # it holds, wrong
    for f in range(344, 470, 10):
        mg('cpizz', 'E1', f, 0.4, 0.055, -0.2)
    chord(['E2', 'B2', 'G3'], 428, 3.6, 0.045)
    chord(['F2', 'C3', 'B3'], 488, 2.6, 0.045)
    chord(['E2', 'F2', 'B2', 'C4'], 562, 1.0, 0.06, att=0.1, rel=0.6)
    mg('csus', 'E1', 584, 3.6, 0.07, -0.2, att=0.6, rel=2.0)
    for f, n in ((590, 'B4'), (598, 'G4'), (606, 'E4'), (614, 'B3')):
        mg('harp', n, f, 2.6, 0.045, 0.25)

# ---- the mix
outside = reverb(fx, 0.9, 0.2) + amb
mix = outside + reverb(mus, 2.6, 0.32)
mix = mix * M.env([(0, 0), (0.2, 1), (T - 1.0, 1), (T, 0)])
mix = mix / max(1e-6, np.abs(mix).max()) * 0.84
write('out/mix.wav', np.tanh(mix * 2.5) * 0.89)  # 2.5: about -15 LUFS with the thunder in it, as the other films
print('mix', round(T, 2), 's; rust', BK['rust'], '; broke', BROKE, '; thunder', [round(t[2]) for t in BK['thunder']])
