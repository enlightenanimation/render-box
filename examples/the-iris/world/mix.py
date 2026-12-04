# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "The Iris": 640 frames at 24. A small march at 120 (a beat is 12 frames): bassoon, pizzicato, a clarinet that asks.
# Everything stops at 409 and stays stopped until the iris closes (params.json close_frame); the picture brings the tune back.
import json, math
from sampler import *

load()
T = 640 / 24.0
M = Mix(T)
fx, amb, mus = M.z(), M.z(), M.z()
m2 = M.z()
CLOSE = json.load(open('params.json'))['close_frame']


def mg(inst, n, f, beats, g, pan=0.0, bus=None, **k):
    M.add(mus if bus is None else bus, note(inst, midi(n) if isinstance(n, str) else n, beats * 0.5, g, **k), at(f), 1.0, pan)


r = np.random.RandomState(8)
# ---- the street: a murmur far off, steps that pass
mur = noise_(T, 120, 900, 1.0) * (0.6 + 0.4 * np.interp(np.arange(M.N) / SR, np.linspace(0, T, 300), r.random(300)))[:, None]
M.add(
    amb,
    mur * M.env([(0, 0.9), (at(108), 0.9), (at(110), 0.45), (at(400), 0.40), (at(409), 0.12), (at(468), 0.10), (at(493), 0.5), (T, 0.5)]),
    0,
    0.030,
)
hi = noise_(T, 1800, 7000, 0.7)
M.add(amb, hi * M.env([(0, 0.6), (at(108), 0.6), (at(110), 0.25), (at(409), 0.05), (at(492), 0.05), (at(500), 0.5), (T, 0.6)]), 0, 0.0035)


def step(f, g, pan, seed):
    x = modal([(92, 1, 0.03), (170, 0.5, 0.02)], 0.16, 0.12, seed) + 0.0
    M.add(fx, filt(x, 50, 1500, 2), at(f), g, pan)
    M.add(fx, tap(seed + 9, 500, 2600, 0.05, 0.008), at(f + 0.8), g * 0.40, pan)


for k in range(7):
    u = k / 6
    step(8 + 11.5 * k, 0.05 + 0.16 * math.exp(-(((u - 0.55) / 0.28) ** 2)), -0.8 + 1.6 * u, k)
for k in range(3):
    step(112 + 11.5 * k, 0.22, -0.3 + 0.4 * k, 20 + k)
for k in range(4):
    step(134 + 6.5 * k, 0.16, (-0.6, 0.5, -0.1, 0.7)[k], 30 + k)
for k in range(3):
    step(160 + 8 * k, 0.14, 0.5 - 0.5 * k, 40 + k)
for k in range(4):
    step(266 + 9 * k, 0.13 + 0.03 * k, 0.7 - 0.25 * k, 50 + k)


def whoosh(f, d, g, p0, p1, lo=150, hi_=1200):
    x = noise_(d, lo, hi_, 0.9)
    e = np.sin(np.pi * np.linspace(0, 1, len(x))) ** 2
    pan = np.linspace(p0, p1, len(x))
    x = x * e[:, None]
    x[:, 0] *= np.minimum(1, 1 - pan)
    x[:, 1] *= np.minimum(1, 1 + pan)
    M.add(fx, x, at(f), g)


whoosh(34, 1.1, 0.22, -0.8, 0.8)
whoosh(112, 0.8, 0.30, -0.6, 0.7)
whoosh(138, 0.7, 0.26, -0.7, 0.7)
whoosh(160, 0.8, 0.20, 0.8, -0.8)
whoosh(270, 1.1, 0.26, 0.8, -0.6)


# ---- the iris: twelve thin blades
def blades(f, d, g, open_=True, seed=1):
    x = noise_(d, 2600, 9500, 0.2, False)
    e = np.linspace(0, 1, len(x))
    e = np.sin(np.pi * np.clip(e, 0, 1)) ** 0.8 * (0.5 + 0.5 * np.sin(np.arange(len(x)) / SR * 2 * np.pi * 12 / d) ** 2)
    M.add(fx, x * e, at(f), g)
    M.add(
        fx,
        modal([(3150 if open_ else 2600, 0.5, 0.03), (5200, 0.4, 0.02), (7400, 0.2, 0.015)], 0.12, 0.2, seed),
        at(f + d * 24 - 0.6),
        g * 0.6,
    )


for f, d, g, o in (
    (14, 0.22, 0.10, 1),
    (62, 0.9, 0.045, 0),
    (95, 0.5, 0.03, 0),
    (111, 0.17, 0.26, 1),
    (164, 0.55, 0.08, 0),
    (196, 0.16, 0.07, 0),
    (200, 0.16, 0.13, 1),
    (252, 0.18, 0.15, 1),
    (306, 0.55, 0.08, 0),
    (397, 0.25, 0.06, 1),
    (564, 0.5, 0.06, 1),
):
    blades(f, d, g, bool(o), int(f))
for k in range(9):
    M.add(fx, tap(k + 200, 2200, 7000, 0.02, 0.002), at(15 + 3.4 * k), 0.035)  # the focus ring's clicks
for f0, f1, n in ((112, 124, 8), (246, 262, 22), (302, 320, 10), (432, 440, 5)):
    for k in range(n):
        M.add(fx, tap(k + f0, 2000, 6500, 0.02, 0.0022), at(f0 + (f1 - f0) * k / n), 0.10 if f0 == 246 else 0.06, 0.1)
# the sun on the glass; the spot of light
M.add(
    fx, reverb(np.repeat(modal([(4186, 0.5, 0.9), (6271, 0.3, 0.6), (8372, 0.15, 0.4)], 1.4, 0, 1)[:, None], 2, 1), 1.0, 0.3), at(203), 0.10
)
for f in (221, 325):
    M.add(fx, noise_(0.5, 3000, 11000, 0.3) * (np.exp(-np.linspace(0, 6, int(0.5 * SR))))[:, None], at(f), 0.035)
M.add(fx, filt(noise_(0.4, 200, 1400, 0.7) * np.exp(-np.linspace(0, 6, int(0.4 * SR)))[:, None], 150, 1500), at(291), 0.12)


# the balloon: rubber, a string, the air it pushes
def squeak(f, f0, f1, d, g, pan=0.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    fq = np.interp(t, [0, d * 0.4, d], [f0, f1, f0 * 0.92]) * (1 + 0.02 * np.sin(2 * np.pi * 31 * t))
    ph = 2 * np.pi * np.cumsum(fq) / SR
    x = (
        sum(a * np.sin(h * ph) for h, a in ((1, 1), (2, 0.5), (3, 0.35), (4, 0.2)))
        * (0.6 + 0.4 * np.sin(2 * np.pi * 43 * t))
        * np.sin(np.pi * t / d) ** 0.6
    )
    M.add(fx, filt(x, 300, 5000, 2), at(f), g, pan)


squeak(380, 620, 780, 0.10, 0.030, -0.6)
squeak(386, 700, 640, 0.08, 0.022, -0.5)
squeak(418, 560, 720, 0.13, 0.045)
squeak(428, 640, 590, 0.10, 0.03)
M.add(fx, noise_(1.2, 90, 500, 1.0) * (np.sin(np.pi * np.linspace(0, 1, int(1.2 * SR))) ** 2)[:, None], at(404), 0.16)
for f in (500, 540, 590, 622):
    squeak(f, 540, 600, 0.09, 0.010, 0.4)


# ---- the click
def click(f, g):
    for df, fr, gg in ((0, (1400, 2600, 4300), 1.0), (1.2, (900, 1900, 3600), 0.8), (1.9, (2400, 5200, 6900), 0.35)):
        M.add(
            fx,
            modal([(q, 0.6 / (i + 1), 0.018 / (i + 1) + 0.006) for i, q in enumerate(fr)], 0.14, 0.9, int(df * 10)),
            at(f + df),
            g * gg,
        )
    M.add(fx, modal([(150, 1, 0.035), (240, 0.5, 0.025)], 0.2, 0.1, 3), at(f), g * 0.55)
    blades(f, 0.09, g * 0.5, False, 77)


click(CLOSE, 0.62)
blades(CLOSE + 9, 0.20, 0.10, True, 78)
if CLOSE > 447:
    whoosh(448, 0.7, 0.22, -0.1, -0.8)
else:
    whoosh(450, 0.7, 0.18, -0.1, -0.8)


# ---- the march
def oom(f, b_, ch, g=0.30, beats=2):
    for k in range(beats):
        mg(
            'bpizz' if k % 2 == 0 else 'cpizz',
            b_ if k % 2 == 0 else ch[0],
            f + 24 * k / 2 * 1,
            0.8,
            g * (1.15 if k % 2 == 0 else 0.8),
            -0.2,
        )
    for k in range(beats):
        for q, nt in enumerate(ch):
            mg('apizz' if q < 2 else 'vpizz', nt, f + 12 * k + 6, 0.4, g * 0.62, -0.1 + 0.15 * q)


G_, C_, D_, Em, Am, B7 = (
    ('G2', ('B3', 'D4', 'G4')),
    ('C2', ('C4', 'E4', 'G4')),
    ('D2', ('A3', 'D4', 'F#4')),
    ('E2', ('B3', 'E4', 'G4')),
    ('A2', ('A3', 'C4', 'E4')),
    ('B1', ('A3', 'D#4', 'F#4')),
)
seq = [
    (109, G_),
    (133, C_),
    (157, Em),
    (181, None),
    (217, C_),
    (241, D_),
    (265, G_),
    (289, None),
    (325, Em),
    (349, Am),
    (361, B7),
    (385, None),
]
for f, c in ((109, G_), (133, C_), (217, C_), (241, D_), (265, G_), (325, Em), (349, Am)):
    oom(f, c[0], c[1], 0.30 if f < 300 else 0.34)
for nt, g in (('G1', 0.6), ('G2', 0.4), ('B3', 0.25), ('D4', 0.25), ('G4', 0.3)):
    mg('harp', nt, 109, 2, g)
mg('timp', 'G2', 109, 1, 0.5)
# the bassoon walks; the clarinet asks
for f, nt, b in ((115, 'G2', 0.5), (121, 'B2', 0.5), (127, 'D3', 0.5), (139, 'E3', 0.5), (145, 'C3', 0.5), (151, 'G2', 0.5)):
    mg('bsn', nt, f, b, 0.30, -0.3)
for f, nt, b in (
    (109, 'D5', 0.5),
    (115, 'G5', 0.5),
    (121, 'F#5', 0.5),
    (127, 'D5', 0.5),
    (133, 'E5', 1),
    (145, 'G5', 0.5),
    (151, 'E5', 0.5),
    (157, 'D5', 1),
    (169, 'B4', 1),
):
    mg('clr' if b < 1 else 'clrs', nt, f, b * 0.95, 0.34, 0.15, att=0.012, rel=0.1)
for nt, p in (('E3', -0.3), ('B3', 0), ('G4', 0.3)):
    mg('csus' if midi(nt) < 57 else 'asus', nt, 157, 2, 0.10, p, att=0.2, rel=0.3)
# the sun comes down the table
for k, nt in enumerate(('C4', 'E4', 'G4', 'C5', 'E5', 'G5', 'C6', 'E6')):
    mg('harp', nt, 183 + 2.6 * k, 2, 0.18 + 0.01 * k, -0.3 + 0.08 * k)
for nt, p in (('C3', -0.4), ('G3', -0.2), ('E4', 0.1), ('C5', 0.3)):
    mg('csus' if midi(nt) < 57 else ('asus' if midi(nt) < 64 else 'vsus'), nt, 187, 5, 0.15, p, att=0.9, rel=0.3)
mg('glk', 'G6', 204, 2, 0.14, 0.2)
mg('glk', 'C7', 206, 2, 0.10, 0.2)
for f, nt, b in (
    (217, 'G5', 0.5),
    (223, 'C6', 1.4),
    (241, 'A5', 0.5),
    (247, 'D6', 0.5),
    (253, 'C6', 0.5),
    (259, 'A5', 0.5),
    (265, 'B5', 0.75),
    (274, 'G5', 0.25),
    (277, 'D5', 0.75),
    (286, 'G5', 0.25),
):
    mg('flt', nt, f, b * 0.95, 0.26, 0.15, att=0.02, rel=0.1)
    mg('clr', nt if midi(nt) < 80 else midi(nt) - 12, f, min(b, 0.5), 0.16, -0.1)
for k in range(8):
    mg('mar', ('D4', 'F#4', 'A4', 'F#4', 'D4', 'F#4', 'A4', 'C5')[k], 241 + 3 * k, 0.3, 0.14, 0.25)
# nobody stops
for k, nt in enumerate(('D4', 'C4', 'Bb3', 'A3', 'G3')):
    mg('bsn', nt, 290 + 4 * k, 0.6, 0.26, -0.3)
for f, nt, b in ((301, 'E5', 1), (313, 'D5', 0.9)):
    mg('clrs', nt, f, b, 0.28, 0.1, att=0.04, rel=0.2)
for nt, p in (('A2', -0.3), ('E3', 0), ('C4', 0.3)):
    mg('csus', nt, 301, 1.9, 0.12, p, att=0.2, rel=0.2)
# once more
for k in range(12):
    f = 325 + 3 * k
    mg('apizz', ('E4', 'G4', 'B4', 'G4', 'E4', 'G4', 'B4', 'G4', 'A4', 'C5', 'E5', 'C5')[k], f, 0.25, 0.16 + 0.012 * k, 0.2)
for f, nt in ((325, 'B4'), (331, 'E5'), (337, 'G5'), (343, 'F#5'), (349, 'E5'), (355, 'A5')):
    mg('clr', nt, f, 0.45, 0.34, 0.1)
    mg('flt', midi(nt) + 12, f, 0.45, 0.18, 0.3)
for nt, p in (('B1', -0.2), ('F#3', -0.3), ('A3', 0), ('D#4', 0.3), ('F#4', 0.2)):
    mg('ctrem' if midi(nt) < 57 else 'vtrem', nt, 361, 1.9, 0.22, p, att=0.4, rel=0.05)
for k, nt in enumerate(('B4', 'D#5', 'F#5', 'A5', 'B5', 'D#6')):
    mg('harp', nt, 367 + 2.6 * k, 1, 0.22, -0.1 + 0.05 * k)
# the balloon
for nt, p, g in (('E2', -0.3, 0.2), ('B2', -0.3, 0.2), ('G3', -0.1, 0.2), ('E4', 0.1, 0.2), ('B4', 0.3, 0.2)):
    mg('csus' if midi(nt) < 57 else ('asus' if midi(nt) < 64 else 'vsus'), nt, 385, 1.8, g, p, att=0.06, rel=0.35)
for k, nt in enumerate(('E5', 'G5', 'B5', 'E6')):
    mg('glk', nt, 385 + 1.5 * k, 2, 0.16, -0.3 + 0.2 * k)
    mg('harp', nt, 385 + 1.5 * k, 2, 0.24, -0.2 + 0.1 * k)
for f, nt in ((397, 'G5'), (403, 'F#5')):
    mg('flt', nt, f, 0.45, 0.22, 0.1, att=0.02, rel=0.2)
mus *= M.env(
    [
        (0, 1),
        (at(298), 1),
        (at(302), 0.62),
        (at(323), 0.62),
        (at(325), 1.05),
        (at(382), 1.6),
        (at(385), 1.5),
        (at(400), 1.2),
        (at(407), 1),
        (at(414), 0),
        (T, 0),
    ]
)


# ---- the picture, the evening: the same tune, at half the pace, at home in G
def chord(f, beats, nts, g):
    for q, nt in enumerate(nts):
        mg('csus' if midi(nt) < 55 else ('asus' if midi(nt) < 64 else 'vsus'), nt, f, beats, g, -0.35 + 0.2 * q, m2, att=0.35, rel=0.6)


for k, nt in enumerate(('G4', 'B4', 'D5', 'G5')):
    mg('glk', nt if midi(nt) >= 72 else midi(nt) + 12, 471 + 5.5 * k, 2, 0.10, -0.2 + 0.1 * k, m2)
    mg('harp', nt, 471 + 5.5 * k, 2, 0.24, -0.2 + 0.1 * k, m2)
chord(495, 2.8, ('G2', 'D3', 'B3'), 0.11)
chord(529, 3, ('C3', 'G3', 'E4'), 0.13)
chord(565, 1.9, ('A2', 'E3', 'C4', 'F#4'), 0.14)
chord(589, 1.8, ('D3', 'A3', 'F#4', 'C5'), 0.16)
chord(611, 2.2, ('G2', 'D3', 'B3', 'G4', 'D5'), 0.18)
for k in range(19):
    f = 499 + 6 * k
    if f > 606:
        break
    c = (
        ('G3', 'B3', 'D4', 'G4', 'D4', 'B3')
        if f < 529
        else (
            ('C3', 'G3', 'C4', 'E4', 'C4', 'G3')
            if f < 565
            else (('A3', 'C4', 'E4', 'A4', 'E4', 'C4') if f < 589 else ('D3', 'A3', 'C4', 'F#4', 'C4', 'A3'))
        )
    )
    mg('harp', c[k % 6], f, 1.6, 0.20, -0.2, m2)
for f, nt, b in (
    (505, 'D5', 1),
    (517, 'G5', 1),
    (529, 'F#5', 0.5),
    (535, 'E5', 1.5),
    (553, 'G5', 1),
    (565, 'E5', 1),
    (577, 'C5', 1),
    (589, 'A4', 1),
    (601, 'F#5', 0.8),
    (611, 'G5', 2),
):
    mg('clrs', nt, f, b * 0.97, 0.26, 0.1, m2, att=0.05, rel=0.25)
for nt in ('G1', 'D3', 'G3', 'B3', 'D4', 'G4'):
    mg('harp', nt, 611 + 0.8 * midi(nt) / 12 - 3, 2.5, 0.24, 0, m2)
mg('glk', 'D6', 613, 2, 0.08, 0.3, m2)
mg('glk', 'G6', 622, 2, 0.08, 0.3, m2)


def bird(f, fq, seq, g, pan):
    t0 = at(f)
    for d, r0, r1 in seq:
        q = int(d * SR)
        u = np.arange(q) / q
        M.add(amb, np.sin(2 * np.pi * np.cumsum(fq * (r0 + (r1 - r0) * u)) / SR) * np.sin(np.pi * u) ** 1.2, t0, g, pan)
        t0 += d + 0.05


for f, fq, g, p in ((500, 5200, 0.010, 0.6), (531, 5600, 0.008, -0.5), (566, 5100, 0.010, 0.3), (604, 5500, 0.007, -0.6)):
    bird(f, fq, [(0.05, 1, 1.12), (0.05, 1.1, 0.96), (0.05, 1, 1.1), (0.07, 1.1, 0.9)], g, p)  # swifts
mix = reverb(fx, 0.6, 0.12) * 0.95 + amb * 1.6 + reverb(mus, 1.2, 0.16) * 0.85 + reverb(m2, 2.0, 0.22) * 1.0
mix *= M.env(
    [
        (0, 0),
        (0.05, 1),
        (at(430), 1),
        (at(434), 0.25),
        (at(CLOSE) - 0.02, 0.25),
        (at(CLOSE) - 0.005, 1),
        (at(628), 1),
        (T - 0.02, 0),
        (T, 0),
    ]
)
for a, b in (
    (1, 108),
    (109, 180),
    (181, 216),
    (217, 300),
    (301, 324),
    (325, 396),
    (397, 432),
    (433, 468),
    (469, 528),
    (529, 600),
    (601, 640),
):
    y = mix[int(at(a) * SR) : int(at(b) * SR)]
    print('%d-%d rms %.1f dB peak %.2f' % (a, b, 20 * np.log10(np.sqrt((y**2).mean()) + 1e-9), np.abs(y).max()))
print('peak', np.abs(mix).max())
G = 1.15
write('out/mix.wav', np.tanh(mix * G) * 0.89)
