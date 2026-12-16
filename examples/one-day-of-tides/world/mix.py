# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "One Day of Tides": 624 frames at 24. Everything that happens is read from bake.json: how near the water
# is, whether a ship passes, when its wake arrives, the frame the boat floats. The instruments are VSCO 2 CE (CC0); the
# water, wind, mud, birds, horn and wood are made here.
import json, math
from sampler import *

load()
N = 624
T = N / 24.0
M = Mix(T)
fx, amb, mus = M.z(), M.z(), M.z()
BK = json.load(open('bake.json'))
AF = BK['afloat']
SHIP = BK['ship'] is not None
EDGE = np.array(BK['edge'])
X = np.arange(M.N) / SR
R = np.random.RandomState(21)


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


# ---- the air over the flat: a low wind that breathes, and a thin high hiss
gust = np.interp(X, np.linspace(0, T, 40), 0.55 + 0.45 * R.random(40))[:, None]
M.add(amb, noise_(T, 50, 500, 1.1) * gust * M.env([(0, 1), (at(330), 0.8), (at(371), 0.55), (at(476), 0.7), (at(531), 1.0), (T, 0.9)]), 0, 0.055)
M.add(amb, noise_(T, 2500, 9000, 0.3) * M.env([(0, 0.6), (T, 0.6)]), 0, 0.0035)
# ---- the water: far and soft while the edge is far, in close little laps when it is at the lens and the boat
near = np.clip(1 - frames(EDGE) / 22.0, 0, 1)[:, None]
lap = filt(R.normal(0, 1, (M.N, 2)), 150, 1600, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.31 * X + 0.6 * np.sin(0.21 * X)))[:, None] ** 2)
lap /= np.abs(lap).max()
M.add(amb, lap * (0.15 + near**1.5), 0, 0.05)
for k, (f0, f1) in enumerate(((141, 232), (477, 530))):  # the time-lapses: hours of water in a few seconds, a rush
    n_ = int((f1 - f0 + 12) / 24 * SR)
    e = np.sin(np.pi * np.linspace(0, 1, n_)) ** 1.5
    M.add(amb, noise_((f1 - f0 + 12) / 24, 200, 3500, 0.7) * e[:, None], at(f0 - 6), 0.05, 0.2 - 0.4 * k)


def laps(f0, f1, rate, g, hollow):
    """Small waves against something: a soft splash, and a hollow knock if it is the boat's planks."""
    t = at(f0)
    while t < at(f1):
        t += R.uniform(0.5, 1.4) / rate
        x = filt(R.normal(0, 1, int(0.4 * SR)) * np.exp(-np.linspace(0, 7, int(0.4 * SR))), 250, 2600, 2)
        M.add(fx, x / np.abs(x).max(), t, g * R.uniform(0.5, 1.0), R.uniform(-0.3, 0.3))
        if hollow:
            M.add(fx, modal([(185, 1, 0.06), (420, 0.4, 0.035), (980, 0.15, 0.02)], 0.3, 0.2, int(t * 100)), t + 0.01, g * 0.9 * R.uniform(0.4, 1.0))


laps(233, 290, 1.4, 0.02, False)
laps(291, 372, 1.0, 0.025, True)  # it lies in four centimetres of water: the water knocks, the boat does not move
# ---- the mud: tiny ticks and pops from the flat while it is uncovered
for f0, f1, dens in ((1, 232, 9.0), (480, 624, 7.0 if AF else 11.0)):
    t = at(f0)
    while t < at(f1):
        t += R.exponential(1 / dens)
        M.add(fx, tap(int(t * 1000) % 9999, 2200, 9000, 0.012, 0.0015), t, R.uniform(0.004, 0.016), R.uniform(-0.8, 0.8))


# ---- the birds: a curlew's two notes, far off
def curlew(t, g, pan):
    for a, b, d, o in ((1850, 2250, 0.26, 0.0), (1950, 2900, 0.46, 0.34)):
        n_ = int(d * SR)
        tt = np.arange(n_) / SR
        f = a + (b - a) * (tt / d) ** 1.4 + 40 * np.sin(2 * np.pi * 28 * tt)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 0.8
        x += 0.15 * np.sin(4 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d)
        M.add(amb, reverb(np.repeat(x[:, None], 2, 1), 1.8, 0.5, 5000), t + o, g, pan)


for f, g, pan in ((22, 0.018, -0.6), (75, 0.012, 0.5), (128, 0.010, -0.2), (568, 0.012, 0.6), (600, 0.008, -0.5)):
    curlew(at(f), g, pan)
# ---- the ship: its horn, far across the water, and its engine under everything while it passes
if SHIP:
    n_ = int(3.4 * SR)
    tt = np.arange(n_) / SR
    e = np.clip(tt / 0.18, 0, 1) * np.clip((2.6 - tt) / 0.7, 0, 1)
    hn = sum(sum(np.sin(2 * np.pi * k * f * tt + k) / k for k in range(1, 14)) for f in (98.0, 146.8))
    hn = filt(hn * e, 70, 900, 2)
    hn = reverb(np.repeat((hn / np.abs(hn).max())[:, None], 2, 1), 3.2, 0.9, 2500, 0.08)
    M.add(fx, hn, at(380), 0.11, 0.35)
    eng = filt(R.normal(0, 1, M.N), 30, 160, 3) * (0.6 + 0.4 * np.sin(2 * np.pi * 6.3 * X))
    M.add(fx, (eng / np.abs(eng).max())[:, None] * M.env([(0, 0), (at(371), 0), (at(392), 1), (at(440), 0.6), (at(480), 0), (T, 0)]), 0, 0.05, 0.3)
    # the wake: a wash that grows as it comes in over the shallows, then breaks along the shore
    n_ = int(2.2 * SR)
    e = np.linspace(0, 1, n_) ** 2.2
    M.add(fx, noise_(2.2, 300, 5000, 0.5) * e[:, None], at(AF - 52 if AF else 380), 0.07, 0.15)
    M.add(fx, noise_(1.6, 200, 6000, 0.4) * np.exp(-np.linspace(0, 4, int(1.6 * SR)))[:, None], at(AF - 1 if AF else 432), 0.09, -0.1)
if AF:
    # it floats: the slap of the crest, the old wood creaking as it rights, the mud letting go, then laps on its planks
    M.add(fx, modal([(150, 1, 0.09), (310, 0.5, 0.05), (720, 0.25, 0.03)], 0.5, 0.6, 7), at(AF), 0.35)
    t = at(AF + 3)
    k = 0
    while t < at(AF + 32):
        k += 1
        gap = 0.012 + 0.03 * abs(math.sin(k * 0.37)) + 0.02 * R.random()
        M.add(fx, modal([(530 + 40 * math.sin(k), 1, 0.018), (860, 0.6, 0.012), (1340, 0.3, 0.008)], 0.06, 0.4, k), t, 0.05 * (0.5 + 0.5 * math.sin(k * 0.21) ** 2))
        t += gap
    n_ = int(1.9 * SR)
    sq = filt(R.normal(0, 1, n_) * (0.5 + 0.5 * np.sin(np.linspace(0, 23, n_)) ** 2), 70, 700, 2)
    M.add(fx, (sq / np.abs(sq).max()) * np.sin(np.pi * np.linspace(0, 1, n_)) ** 0.7, at(AF + 8), 0.10, 0.05)
    laps(AF + 20, 476, 1.5, 0.03, True)
    laps(531, 624, 1.1, 0.03, True)
# ---- music: D minor while it waits; it hangs unresolved at the high; D major the moment it floats; without the ship,
# the minor comes back and stays
mg('csus', 'D2', 1, 5.0, 0.11, -0.2, att=1.2, rel=1.5)
mg('csus', 'D2', 112, 4.5, 0.10, -0.2, att=1.0, rel=1.5)
for f, n in ((30, 'A3'), (58, 'D4'), (86, 'F4'), (118, 'E4'), (132, 'C4')):
    mg('harp', n, f, 2.5, 0.11, 0.25)
for f, ns in ((141, ['D3', 'F3', 'A3']), (185, ['Bb2', 'D3', 'F3', 'Bb3']), (219, ['C3', 'E3', 'G3', 'C4']), (253, ['A2', 'E3', 'A3']), (291, ['G2', 'D3', 'Bb3'])):
    chord(ns, f, 2.4 if f < 291 else 3.2, 0.075, att=0.5, rel=1.0)
ARP = {141: ['D3', 'F3', 'A3', 'D4'], 185: ['Bb2', 'D3', 'F3', 'Bb3'], 219: ['C3', 'E3', 'G3', 'C4'], 253: ['A2', 'E3', 'A3', 'C#4'], 291: ['G2', 'D3', 'G3', 'Bb3']}
for f0, ns in ARP.items():
    for k in range(0, 34 if f0 < 291 else 36, 3 if f0 < 253 else 4):
        mg('harp', ns[(k // (3 if f0 < 253 else 4)) % 4], f0 + k, 1.6, 0.07 if f0 < 253 else 0.055, 0.3 - 0.15 * (k % 2))
for k in range(0, 112, 12):
    mg('cpizz', 'D2', 141 + k, 0.8, 0.12, -0.25)
chord(['A2', 'D3', 'E3'], 331, 3.8, 0.07, att=0.8, rel=1.6)  # the high: a chord that does not resolve, and fades
mg('harp', 'A5', 350, 2.5, 0.05, 0.4)
if AF:
    for k in range(18):  # a soft timpani roll as the wake comes in
        mg('timp', 43.0 if k % 2 else 37.345, AF - 20 + k * 1.1, 0.3, 0.025 + 0.004 * k)
    for k, n in enumerate(['D3', 'F#3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6']):
        mg('harp', n, AF + 1 + k * 0.8, 2.0, 0.09, -0.2 + 0.05 * k)
    chord(['D2', 'A2', 'F#3', 'A3', 'D4', 'F#4'], AF + 6, 4.6, 0.085, att=0.6, rel=1.8)
    mg('glk', 'A5', AF + 30, 2.0, 0.05, 0.3)
    mg('glk', 'D6', AF + 34, 2.0, 0.04, 0.35)
    for f, ns in ((477, ['G2', 'D3', 'B3', 'G4']), (503, ['A2', 'E3', 'C#4', 'A4']), (531, ['D2', 'A2', 'F#3', 'D4']), (577, ['D2', 'A2', 'F#3', 'A3', 'D4'])):
        chord(ns, f, 4.2, 0.07, att=0.9, rel=2.0)
    EB = {477: ['G3', 'B3', 'D4', 'G4'], 503: ['A3', 'C#4', 'E4', 'A4'], 531: ['D4', 'F#4', 'A4', 'D5']}
    for f0, ns in EB.items():
        for k in range(0, 26, 2):
            mg('harp', ns[(k // 2) % 4], f0 + k, 1.4, 0.06, 0.25 - 0.1 * (k % 4))
    for f, n, d in ((548, 'A4', 1.0), (563, 'B4', 0.8), (575, 'A4', 0.9), (589, 'F#4', 1.0), (601, 'E4', 0.9), (612, 'D4', 1.4)):
        mg('clr', n, f, d, 0.10, 0.05, att=0.06, rel=0.7)
    mg('tri', 'C6', 612, 2.5, 0.03, 0.4)
else:
    mg('harp', 'D2', 440, 3.5, 0.10, -0.2)
    mg('csus', 'D2', 470, 5.0, 0.09, -0.2, att=1.5, rel=1.5)
    for k in range(0, 52, 4):
        mg('harp', ['D3', 'F3', 'A3', 'C4'][(k // 4) % 4], 480 + k, 1.6, 0.05, 0.25)
    chord(['D2', 'A2', 'F3', 'A3'], 531, 4.5, 0.065, att=1.0, rel=2.0)
    chord(['Bb1', 'F2', 'D3', 'F3'], 577, 4.5, 0.06, att=1.0, rel=2.0)
    for f, n, d in ((548, 'A4', 1.0), (563, 'G4', 0.8), (575, 'F4', 0.9), (589, 'E4', 1.0), (603, 'D4', 0.9), (614, 'E4', 1.4)):
        mg('clr', n, f, d, 0.09, 0.05, att=0.06, rel=0.7)
# ---- the mix
mix = reverb(fx, 0.9, 0.10) + amb + reverb(mus, 2.6, 0.28)
mix = mix * M.env([(0, 0), (0.08, 1), (T - 1.0, 1), (T, 0)])
mix = mix / max(1e-6, np.abs(mix).max()) * 0.84
write('out/mix.wav', np.tanh(mix * 1.6) * 0.89)  # 1.6: about -15 LUFS, as the other films
print('mix', round(T, 2), 's; afloat', AF, 'ship', SHIP)
