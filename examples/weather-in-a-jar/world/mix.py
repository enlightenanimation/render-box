# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "Weather in a Jar": 600 frames at 24, 120 beats a minute (a beat is 12 frames). A hot, quiet room; a storm
# heard through glass; one full stop; the glass gives and the rain is heard as it is, on wood, on fur and, when the crack
# faces the dish, in the dish. The instruments are VSCO 2 CE (CC0); the rest is made here. Writes out/mix.wav and its stems.
import json, math
from sampler import *

load()
T = 600 / 24.0
M = Mix(T)
fx, amb, mus = M.z(), M.z(), M.z()
CRACK = json.load(open('params.json'))['crack_deg']  # the same geometry film.py reads: where the storm goes
J, DSH, DR, WIN_Y, OPEN = (0.10, -0.02), (-0.11, -0.065), 0.034, 0.13, (-0.42, 0.42)
CD = (math.cos(math.radians(CRACK)), math.sin(math.radians(CRACK)))
rel = (DSH[0] - J[0], DSH[1] - J[1])
S_D = rel[0] * CD[0] + rel[1] * CD[1]
OFF = math.hypot(rel[0] - CD[0] * S_D, rel[1] - CD[1] * S_D)
WET = S_D > 0 and OFF < DR * 1.6
OUT = (not WET) and CD[1] > 0.05 and OPEN[0] < J[0] + CD[0] * (WIN_Y - J[1]) / max(CD[1], 0.05) < OPEN[1]
print('crack', CRACK, 'WET', WET, 'OUT', OUT)
BREAK, CRACK0, HUSH = 414, 389, (372, 388)
FLASH = [(109, 1.0), (118, 0.35), (171, 0.55), (236, 0.4), (292, 0.6), (366, 0.25), (397, 0.18), (BREAK, 1.3), (452, 0.5), (523, 0.3)]


def mg(inst, n, f, beats, g, pan=0.0, bus=None, **k):
    M.add(mus if bus is None else bus, note(inst, midi(n) if isinstance(n, str) else n, beats * 0.5, g, **k), at(f), 1.0, pan)


def burst(T_, lo, hi, d, seed=0, st=False):
    r = np.random.RandomState(seed)
    n = int(T_ * SR)
    t = np.arange(n) / SR
    x = filt(r.normal(0, 1, (n, 2) if st else n) * (np.exp(-t / d)[:, None] if st else np.exp(-t / d)), lo, hi, 2)
    return x / (np.abs(x).max() + 1e-9)


# ---- the room: a hot afternoon. Room tone, insects outside the open window, until the storm is let out.
room = noise_(T, 50, 700, 0.9)
M.add(
    amb, room * M.env([(0, 0.7), (at(HUSH[0]), 0.7), (at(HUSH[0] + 4), 0.15), (at(BREAK), 0.15), (at(BREAK + 2), 0.6), (T, 0.6)]), 0, 0.02
)
n = int(T * SR)
t = np.arange(n) / SR
ins = (
    noise_(T, 3800, 7600, 0.1)
    * (0.55 + 0.45 * np.sin(2 * np.pi * 31 * t) ** 2)[:, None]
    * (0.7 + 0.3 * np.sin(2 * np.pi * 0.23 * t))[:, None]
)
M.add(amb, ins * M.env([(0, 1), (at(96), 1), (at(130), 0.55), (at(HUSH[0]), 0.45), (at(HUSH[0] + 6), 0), (T, 0)]), 0, 0.012, 0.0)


# ---- the mouse: licks at a dry dish, sniffs, runs, claws on glass, pushes, slumps
def lick(f, g, pan=-0.3):
    M.add(fx, tap(int(f * 13), 2600, 9000, 0.02, 0.0025), at(f), g, pan)  # tongue on dry glaze: a tiny tick


def sniff(f, num, g, pan=0.0, rate=3.4):
    for k in range(num):
        x = noise_(0.05, 2600, 7800, 0.2, False)
        m = len(x)
        x *= np.sin(np.pi * np.arange(m) / m) ** 1.5
        M.add(fx, x, at(f + k * rate), g * (1 if k % 2 == 0 else 0.7), pan)


def feet(f0_, f1_, rate, g, pan0=0.0, pan1=0.0):
    k = 0
    f = f0_
    r = np.random.RandomState(int(f0_))
    while f < f1_:
        u = (f - f0_) / max(1, f1_ - f0_)
        M.add(fx, filt(tap(int(f0_ * 7 + k), 1500, 7000), None, 5200, 2), at(f), g * r.uniform(0.5, 1), pan0 + (pan1 - pan0) * u)
        f += 24.0 / rate * r.uniform(0.8, 1.2)
        k += 1


for f in (6, 9, 13, 16, 20, 24, 27, 31, 74, 77, 81, 84, 88):
    lick(f, 0.09)
sniff(42, 4, 0.05, -0.3)
sniff(64, 3, 0.04, -0.25)
sniff(150, 4, 0.05, -0.1)
feet(193, 222, 28, 0.17, -0.5, 0.25)
sniff(224, 2, 0.05, 0.2)
for k in range(16):  # claws on glass while it rears and looks in
    f = 236 + k * 1.7 + 0.6 * math.sin(k)
    M.add(fx, burst(0.05, 3000, 9500, 0.006, 40 + k), at(f), 0.07 * (0.6 + 0.4 * (k % 3 == 0)), 0.25)
for f, g in ((272, 0.2), (286, 0.24)):  # two pushes: fur on glass, and the jar does not move
    x = noise_(0.35, 180, 1200, 0.6, False)
    m = len(x)
    x *= np.sin(np.pi * np.arange(m) / m)
    M.add(fx, x, at(f - 4), g * 0.6, 0.2)
    M.add(fx, modal([(410, 0.7, 0.05), (980, 0.4, 0.03), (2650, 0.25, 0.02)], 0.25, 0.3, int(f)), at(f), g, 0.2)
feet(306, 324, 14, 0.10, 0.2, 0.0)
x = noise_(1.1, 120, 500, 0.7, False)
m = len(x)
x *= np.sin(np.pi * np.arange(m) / m) ** 2
M.add(fx, x, at(322), 0.05, 0)  # it sits down: a long breath out
# ---- the storm in the jar: rain heard through glass, thunder that cannot get out
inside = noise_(T, 400, 2400, 0.3) * M.env(
    [
        (0, 0),
        (at(108), 0),
        (at(110), 1),
        (at(HUSH[0]), 1),
        (at(HUSH[0] + 3), 0.0),
        (at(388), 0),
        (at(392), 0.5),
        (at(BREAK), 0.8),
        (at(BREAK + 1), 0),
        (T, 0),
    ]
)
ring = sum(np.sin(2 * np.pi * fr_ * t)[:, None] * g_ for fr_, g_ in ((1180, 0.2), (1740, 0.12), (2630, 0.07)))  # the jar's own ring
M.add(
    fx,
    (inside * (1 + 0.4 * ring)) * M.env([(0, 0.9), (at(156), 0.9), (at(193), 0.55), (at(229), 1.0), (at(300), 0.7), (T, 0.7)]),
    0,
    0.035,
    0.2,
)


def thunder(f, a, open_, seed):
    d = 0.9 + 1.4 * a
    x = burst(d, 25, 220 if not open_ else 2400, d / 3.5, seed, True)
    c = burst(0.06, 600 if open_ else 300, 9000 if open_ else 1400, 0.012, seed + 1, True)
    M.add(fx, reverb(x, 0.9, 0.25) * (0.5 if not open_ else 1.0), at(f + (4 if f != BREAK else 0)), a * (0.25 if not open_ else 0.36))
    M.add(fx, c, at(f), a * (0.10 if not open_ else 0.26))


for f, a in FLASH:
    if HUSH[0] <= f <= HUSH[1]:
        continue  # nothing at all in the stop
    thunder(f, a, f >= BREAK, f)
M.add(fx, burst(1.3, 30, 160, 0.5, 3, True), at(96), 0.12)  # the J-cut: the first rumble under shot 1
# ---- the stop, then the crack: the glass ticks, faster, then gives
for k in range(18):
    f = CRACK0 + 23 * (1 - (1 - k / 18) ** 1.7)
    M.add(
        fx, modal([(4200 + 300 * k, 0.6, 0.010), (7300, 0.3, 0.006), (2600, 0.3, 0.012)], 0.08, 0.4, 60 + k), at(f), 0.05 + 0.012 * k, 0.15
    )
M.add(
    fx, modal([(2900, 0.7, 0.03), (5300, 0.5, 0.02), (8100, 0.35, 0.012), (1300, 0.4, 0.04)], 0.5, 0.8, 77), at(BREAK), 0.40, 0.1
)  # the pop of the glass
M.add(fx, burst(0.4, 1800, 12000, 0.05, 78, True), at(BREAK), 0.35)
for k, f in enumerate((BREAK + 12, BREAK + 15, BREAK + 17)):
    M.add(fx, modal([(3100 + 900 * k, 0.6, 0.08), (5600, 0.3, 0.05)], 0.4, 0.3, 80 + k), at(f), 0.22 * 0.7**k, -0.2)  # the shard lands
# ---- the rain let out: on the sill, on fur and, if the storm's way crosses it, into the dish
rate = M.env([(0, 0), (at(BREAK + 4), 0), (at(BREAK + 16), 1), (at(500), 1), (at(590), 0.15), (T, 0.1)])
sill = noise_(T, 900, 7000, 0.2) * rate
M.add(fx, sill, 0, 0.05 if not OUT else 0.012, 0.1)
for k in range(260):  # single drops on wood, near the camera
    f = BREAK + 6 + rng.uniform(0, 175)
    g = float(rate[min(M.N - 1, int(at(f) * SR)), 0])
    M.add(fx, tap(900 + k, 1200, 6500, 0.03, 0.003), at(f), 0.05 * g * (0.3 if OUT else 1.0), rng.uniform(-0.6, 0.6))
if OUT:  # the storm goes out of the window: rain on the outside sill, further off
    far = noise_(T, 300, 3000, 0.4) * M.env([(0, 0), (at(BREAK + 40), 0), (at(480), 1), (at(600), 0.8)])
    M.add(amb, reverb(far, 1.2, 0.3), 0, 0.03, 0.3)
if WET:  # into the dish: plinks that rise as it fills
    for k in range(120):
        f = BREAK + 30 + (560 - BREAK - 30) * (k / 120) ** 0.9 + rng.uniform(-2, 2)
        u = k / 120
        fq = 900 + 900 * u + rng.uniform(-60, 60)
        M.add(fx, modal([(fq, 0.7, 0.03), (fq * 2.4, 0.25, 0.015)], 0.1, 0.15, 200 + k), at(f), 0.07 * (1 - 0.5 * u), -0.3)
    for f in range(486, 560, 7):
        M.add(fx, tap(int(f), 600, 3600, 0.04, 0.006), at(f), 0.06, -0.3)  # the mouse laps
    feet(452, 470, 30, 0.18, 0.3, -0.3)
else:
    sniff(530, 4, 0.05, -0.3)
    sniff(552, 3, 0.04, -0.3)
for f in (566, 579, 590, 598):
    M.add(fx, modal([(1500 + f % 7 * 90, 0.6, 0.05)], 0.12, 0.1, f), at(f), 0.05, 0.3)  # last drops


def bird(f, fq, seq, g, pan):
    t0 = at(f)
    for d, r0, r1 in seq:
        m = int(d * SR)
        u = np.arange(m) / m
        x = np.sin(2 * np.pi * np.cumsum(fq * (r0 + (r1 - r0) * u)) / SR) * np.sin(np.pi * u) ** 1.2
        M.add(amb, x, t0, g, pan)
        t0 += d + 0.045


bird(540, 3600, [(0.09, 1, 1.25), (0.07, 1.2, 0.95), (0.11, 1, 1.3)], 0.03, 0.6)
bird(575, 4300, [(0.06, 1, 1.1)] * 3, 0.02, -0.5)

# ---- the music. E minor, from the first flash; it stops dead at the hush; the glass gives in silence; it comes home in E major.
for i_, nt in (('vpizz', 'E4'), ('apizz', 'B3'), ('cpizz', 'E3'), ('bpizz', 'E2')):
    mg(i_, nt, 109, 1, 0.45)
mg('timp', 'E2', 109, 1.5, 0.45)
for f, nt, b in ((133, 'E3', 0.5), (139, 'G3', 0.5), (145, 'F#3', 0.5), (151, 'B2', 1)):
    mg('bsn', nt, f, b * 0.9, 0.30, 0.2, rel=0.08)
CH = [
    ('E', 'm'),
    ('E', 'm'),
    ('C', ''),
    ('C', ''),
    ('A', 'm'),
    ('A', 'm'),
    ('B', ''),
    ('B', ''),
    ('E', 'm'),
    ('E', 'm'),
    ('C', ''),
    ('C', ''),
    ('A', 'm'),
    ('A', 'm'),
    ('B', ''),
    ('B', ''),
    ('C', ''),
    ('B', ''),
]


def tones(r, q):
    b = NOTE[r.replace('#', 's')] + 60
    return [b, b + (3 if q == 'm' else 4), b + 7, b + 12]


for k in range(18):
    f = 157 + 12 * k
    t_ = tones(*CH[k])
    grow = 0.6 + 0.03 * k
    if f >= HUSH[0]:
        break
    mg('bpizz', t_[0] - 24, f, 0.9, 0.42 * grow, -0.2)
    for j in range(4 if f >= 193 else 2):
        g = f + 3 * j * (1 if f >= 193 else 2)
        if g < HUSH[0]:
            mg(
                'vpizz',
                t_[[0, 2, 1, 2][j]] if t_[[0, 2, 1, 2][j]] < 74 else t_[[0, 2, 1, 2][j]] - 12,
                g,
                0.22,
                (0.26 if j else 0.32) * grow,
                0.15 if j % 2 else -0.1,
                rel=0.08,
            )
for f, nt, b in ((301, 'B4', 1), (313, 'A4', 1), (325, 'G4', 1), (337, 'F#4', 2)):
    mg('clr', nt, f, b * 0.95, 0.22, 0.1, att=0.03, rel=0.12)  # the slump: a falling line
for nt, p in (('B2', -0.3), ('F#3', 0), ('D#4', 0.3)):
    mg('ctrem' if midi(nt) < 57 else 'vtrem', nt, 349, 1.9, 0.20, p, att=0.8, rel=0.02)
cut = M.env([(0, 1), (at(HUSH[0]), 1), (at(HUSH[0] + 0.6), 0), (T, 0)])
mus[:] = reverb(mus, 1.2, 0.16) * cut
mu2 = M.z()
for i_, nt, g in (('cpizz', 'E3', 0.5), ('bpizz', 'E2', 0.6), ('timp', 'E2', 0.7)):
    mg(i_, nt, BREAK, 1.5, g, 0, mu2)
for k, nt in enumerate(('E7', 'B6', 'G#6', 'E6', 'B5', 'G#5', 'E5')):
    mg('glk' if midi(nt) > 78 else 'harp', nt, BREAK + 8 + k * 4, 1.5, 0.09 + 0.01 * k, 0.4 - 0.1 * k, mu2)
for k, nt in enumerate(('E2', 'B2', 'E3', 'G#3', 'B3', 'E4', 'G#4', 'B4')):
    mg('harp', nt, 481 + k * 0.9, 3.5, 0.26, -0.2 + 0.05 * k, mu2)


def chord(f, beats, notes, g):
    for j, nt in enumerate(notes):
        mg('csus' if midi(nt) < 55 else ('asus' if midi(nt) < 64 else 'vsus'), nt, f, beats, g, -0.35 + 0.22 * j, mu2, att=0.3, rel=0.6)


if WET:
    chord(433, 4, ('E3', 'B3', 'G#4'), 0.10)
    chord(481, 4, ('E3', 'B3', 'G#4', 'E5'), 0.14)
    chord(529, 4, ('A2', 'C#4', 'E4', 'A4'), 0.14)
    chord(577, 2, ('E3', 'B3', 'G#4', 'E5'), 0.14)
else:
    chord(433, 4, ('E3', 'B3', 'G4'), 0.10)
    chord(481, 4, ('E3', 'B3', 'G4', 'E5'), 0.12)
    chord(529, 4, ('C3', 'G3', 'E4', 'G4'), 0.12)
    chord(577, 2, ('B2', 'F#3', 'D#4', 'B4'), 0.12)
for f, nt, b in (
    (493, 'B4', 2),
    (517, 'G#4' if WET else 'G4', 1),
    (529, 'A4', 2),
    (553, 'G#4' if WET else 'F#4', 1),
    (565, 'F#4', 1),
    (577, 'E4' if WET else 'D#4', 3),
):
    mg('clr', nt, f, b * 0.97, 0.20, 0.12, mu2, att=0.04, rel=0.14)
mu2 *= M.env([(0, 1), (at(480), 1), (at(484), 1.3), (T, 1.4)])
mus += reverb(mu2, 1.6, 0.18)
fx *= M.env(
    [(0, 1), (at(HUSH[0] - 2), 1), (at(HUSH[0] + 1), 0.03), (at(HUSH[1]), 0.03), (at(HUSH[1] + 1), 1), (T, 1)]
)  # the stop: nothing carries into it
fxr = reverb(fx, 0.45, 0.08)
mix_ = fxr * 1.0 + amb + mus * 0.8
env = M.env([(0, 0), (0.04, 1), (at(590), 1), (T - 0.02, 0), (T, 0)])
mix_ *= env
for a, b in ((1, 108), (109, 192), (193, 300), (301, 371), (372, 388), (389, 413), (414, 480), (481, 600)):
    y = mix_[int(at(a) * SR) : int(at(b) * SR)]
    print('%d-%d rms %.1f dB peak %.2f' % (a, b, 20 * np.log10(np.sqrt((y**2).mean()) + 1e-9), np.abs(y).max()))
write('out/mix.wav', np.tanh(mix_ * 1.6) * 0.89)  # 1.6: about -14 LUFS, level with the other films
for nm, x in (('effects', fxr * env), ('ambience', amb * env), ('music', mus * 0.8 * env)):
    write('out/%s.wav' % nm, np.tanh(x * 1.05) * 0.89)
