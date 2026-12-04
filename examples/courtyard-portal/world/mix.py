# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "A Door Opens in the Courtyard": 640 frames at 24, 96 beats a minute (a beat is 15 frames). Winter is a wind and a harp
# in E minor; the door lets in the summer, in C and G. Everything stops at 376, when the light goes, until the door meets the bowl at 412.
import json, math
from sampler import *

load()
T = 640 / 24.0
M = Mix(T)
fx, amb, mus = M.z(), M.z(), M.z()
m2 = M.z()
PR = json.load(open('params.json'))
DX = PR['door_x']
cx, cy = PR['cat'][:2]
qx, qy, qr = PR['column']
ox = DX + 0.43
ln = math.hypot(cx - ox, cy)
REACHED = abs((qx - ox) * cy / ln - qy * (cx - ox) / ln) > qr + 0.10


def mg(inst, n, f, beats, g, pan=0.0, bus=None, **k):
    M.add(mus if bus is None else bus, note(inst, midi(n) if isinstance(n, str) else n, beats * 0.625, g, **k), at(f), 1.0, pan)


def st(n):
    return 'csus' if midi(n) < 55 else ('asus' if midi(n) < 64 else 'vsus')


def chord(f, beats, nts, g, bus=None, a=0.3, rl=0.5):
    for q, nt in enumerate(nts):
        mg(st(nt), nt, f, beats, g, -0.35 + 0.2 * q, bus, att=a, rel=rl)


r = np.random.RandomState(4)
X = np.arange(M.N) / SR
# ---- the winter: wind over a wall, and the hush of snow
gust = 0.55 + 0.45 * np.interp(X, np.linspace(0, T, 40), r.random(40))
wind = noise_(T, 90, 520, 1.0) * gust[:, None] + 0.35 * noise_(T, 500, 1500, 0.9) * (gust**3)[:, None]
M.add(
    amb,
    wind
    * M.env(
        [
            (0, 1),
            (at(150), 1),
            (at(185), 0.45),
            (at(300), 0.40),
            (at(345), 0.9),
            (at(372), 1.1),
            (at(412), 1.0),
            (at(440), 0.6),
            (at(516), 0.55),
            (at(520), 0.30),
            (T, 0.25),
        ]
    ),
    0,
    0.050,
)
M.add(amb, noise_(T, 5000, 12000, 0.2) * M.env([(0, 1), (T, 1)]), 0, 0.0022)
# ---- the summer on the other side of the door: birds and bees, as loud as the door is open
OPEN = [
    (0, 0.05),
    (at(113), 0.05),
    (at(116), 0.16),
    (at(135), 0.35),
    (at(165), 0.6),
    (at(168), 0.7),
    (at(204), 1),
    (at(300), 0.9),
    (at(330), 0.7),
    (at(360), 0.35),
    (at(376), 0.03),
    (at(411), 0.03),
    (at(413), 0.30),
    (at(516), 0.30),
    (at(519), 0.42),
    (at(530), 0.42),
    (at(566), 1.0 if REACHED else 0.5),
    (T, 1.0 if REACHED else 0.55),
]
summer = M.z()
ins = noise_(T, 3800, 5200, 0.2)
M.add(summer, ins * (0.6 + 0.4 * np.sin(X * 2 * np.pi * 13.0))[:, None], 0, 0.010)
bee = sum(np.sin(2 * np.pi * np.cumsum(h * (212 + 9 * np.sin(X * 2.1) + 5 * np.sin(X * 5.3))) / SR) / h for h in (1, 2, 3, 4))
M.add(summer, bee * np.clip(np.sin(X * 0.9 + 1), 0, 1) ** 2, 0, 0.012, 0.4)


def bird(f, fq, seq, g, pan, bus):
    t0 = at(f)
    for d, r0, r1 in seq:
        q = int(d * SR)
        u = np.arange(q) / q
        M.add(bus, np.sin(2 * np.pi * np.cumsum(fq * (r0 + (r1 - r0) * u)) / SR) * np.sin(np.pi * u) ** 1.2, t0, g, pan)
        t0 += d + 0.05


A_, B_, C_ = (
    [(0.06, 1, 1.15), (0.05, 1.1, 0.95), (0.08, 1, 1.1)],
    [(0.12, 0.8, 1.05), (0.06, 1.1, 0.9), (0.06, 1.05, 0.9), (0.10, 0.95, 1.2)],
    [(0.04, 1, 1.1)] * 6,
)
for f, fq, sq, g, p in (
    (20, 3900, A_, 0.03, 0.5),
    (70, 3300, B_, 0.03, -0.2),
    (122, 3900, A_, 0.05, 0.3),
    (150, 4600, C_, 0.04, 0.6),
    (170, 3300, B_, 0.07, 0.3),
    (188, 3900, A_, 0.07, -0.4),
    (206, 4700, C_, 0.05, 0.5),
    (222, 3400, B_, 0.06, -0.2),
    (247, 4000, A_, 0.06, 0.4),
    (266, 3300, B_, 0.06, 0.2),
    (284, 4600, C_, 0.05, -0.5),
    (310, 3900, A_, 0.06, 0.4),
    (340, 3300, B_, 0.06, 0.2),
    (430, 3900, A_, 0.06, -0.2),
    (452, 3300, B_, 0.05, 0.3),
    (493, 4000, A_, 0.05, 0.2),
    (526, 3300, B_, 0.06, -0.3),
    (549, 4600, C_, 0.05, 0.5),
    (575, 3900, A_, 0.06, -0.1),
    (604, 3300, B_, 0.06, 0.4),
    (626, 4000, A_, 0.05, -0.4),
):
    bird(f, fq, sq, g, p, summer)
dull = filt(summer, 80, 900, 2)
e = np.interp(X, [a for a, _ in OPEN], [b for _, b in OPEN])[:, None]
amb += summer * e**1.6 + dull * np.clip(e, 0, 0.5) * 0.9


# ---- the door: old iron, old wood
def iron(f, g):
    M.add(fx, modal([(310, 1, 0.10), (742, 0.7, 0.07), (1260, 0.5, 0.05), (2210, 0.4, 0.04), (3480, 0.2, 0.03)], 0.5, 0.9, 3), at(f), g)
    M.add(fx, modal([(92, 1, 0.09), (148, 0.7, 0.06)], 0.4, 0.2, 9), at(f), g * 0.8)


def creak(f, d, g, f0=210, f1=330, seed=1, pan=0.1):
    n = int(d * SR)
    t = np.arange(n) / SR
    rr = np.random.RandomState(seed)
    rate = np.interp(t, [0, d * 0.35, d], [f0 * 0.10, f1 * 0.10, f0 * 0.07]) * (
        1 + 0.25 * np.interp(t, np.linspace(0, d, 14), rr.randn(14))
    )
    ph = np.cumsum(rate) / SR
    x = np.zeros(n)
    k = np.flatnonzero(np.diff(np.floor(ph)) > 0)
    x[k] = 0.5 + 0.5 * rr.random(len(k))
    y = np.zeros(n + int(0.2 * SR))
    for fq, a, dc in ((f0 * 2.1, 1, 0.012), (f1 * 3.2, 0.8, 0.009), (f1 * 5.3, 0.5, 0.006), (f0 * 9, 0.25, 0.004)):
        q = np.arange(int(0.1 * SR)) / SR
        ir = a * np.sin(2 * np.pi * fq * q) * np.exp(-q / dc)
        c_ = np.convolve(x, ir)
        y[: min(len(y), len(c_))] += c_[: len(y)]
    M.add(fx, reverb(np.repeat((y * np.hanning(len(y)) ** 0.3)[:, None], 2, 1), 0.9, 0.18), at(f), g, pan)


iron(113, 0.42)
creak(115, 0.95, 0.10, 190, 300, 2)
creak(138, 1.15, 0.055, 200, 280, 3)
creak(167, 1.5, 0.095, 170, 340, 4)
creak(214, 0.9, 0.03, 190, 260, 5)
creak(306, 1.0, 0.06, 210, 300, 6)
creak(334, 1.1, 0.07, 180, 250, 7)
creak(362, 0.55, 0.09, 170, 230, 8)
if REACHED:
    creak(529, 1.5, 0.060, 160, 290, 9)
M.add(fx, noise_(1.6, 70, 420, 1.0) * (np.sin(np.pi * np.linspace(0, 1, int(1.6 * SR))) ** 2)[:, None], at(172), 0.20)


# ---- light has no sound: a breath of glass where it lands
def gleam(f, g, n=5):
    for k in range(n):
        M.add(
            fx,
            reverb(
                np.repeat(
                    modal(
                        [((3136, 3951, 4699, 5274, 6271)[k % 5], 1, 0.5), ((3136, 3951, 4699, 5274, 6271)[k % 5] * 2.01, 0.3, 0.25)],
                        1.0,
                        0,
                        k,
                    )[:, None],
                    2,
                    1,
                ),
                1.0,
                0.4,
            ),
            at(f + 2.5 * k),
            g,
            -0.4 + 0.2 * k,
        )


gleam(170, 0.020)
gleam(243, 0.016, 4)
gleam(273, 0.020)


# ---- the butterfly
def flutter(f, d, g, p0, p1):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = noise_(d, 300, 2600, 0.6, False) * np.clip(np.sin(2 * np.pi * 5.7 * t), 0, 1) ** 3 * np.sin(np.pi * t / d) ** 0.5
    M.add(fx, np.stack([x * (1 - np.linspace(p0, p1, n)), x * (1 + np.linspace(p0, p1, n))], 1), at(f), g)


if REACHED:
    flutter(272, 0.9, 0.10, -0.6, 0)
    flutter(304, 1.1, 0.10, 0, -0.2)
flutter(184, 1.1, 0.05, 0.2, 0)
flutter(541, 1.6, 0.06, 0.5, 0)
# ---- the shadow, the stop, the bowl
for k in range(3):
    M.add(fx, filt(modal([(88, 1, 0.03), (160, 0.5, 0.02)], 0.16, 0.12, k), 40, 900, 2), at(363 + 6 * k), 0.16 + 0.05 * k, 0.2)
M.add(fx, noise_(0.5, 50, 260, 1.0) * np.exp(-np.linspace(0, 7, int(0.5 * SR)))[:, None], at(376), 0.22)
n = int(0.46 * SR)
t = np.arange(n) / SR
scr = noise_(0.46, 900, 5200, 0.4, False) * (0.6 + 0.4 * np.sin(2 * np.pi * 47 * t)) * np.sin(
    np.pi * np.clip(t / 0.46, 0, 1)
) ** 0.5 + 0.25 * sum(np.sin(2 * np.pi * q * (1 + 0.01 * np.sin(2 * np.pi * 9 * t)) * t) for q in (1860, 2790, 4130)) / 3 * np.sin(
    np.pi * t / 0.46
)
M.add(fx, reverb(np.repeat(scr[:, None], 2, 1), 0.5, 0.15), at(394), 0.085, 0.1)


def tok(f, g):
    M.add(fx, modal([(420, 1, 0.05), (980, 0.6, 0.03), (205, 0.9, 0.07)], 0.4, 0.5, 5), at(f), g)
    M.add(
        fx,
        reverb(
            np.repeat(modal([(1870, 1, 0.32), (3120, 0.6, 0.22), (4710, 0.35, 0.16), (6420, 0.15, 0.10)], 1.2, 0.3, 6)[:, None], 2, 1),
            0.8,
            0.25,
        ),
        at(f),
        g * 0.30,
    )


tok(412, 0.50)
for k, (f, g) in enumerate(((416, 0.10), (420, 0.07), (426, 0.05), (433, 0.035), (441, 0.03))):
    M.add(fx, filt(modal([(640 + 60 * k, 1, 0.05), (1010, 0.4, 0.03)], 0.2, 0.0, k), 300, 2400, 2), at(f), g)  # the milk rocks
# ---- the snow on its head
n = int(0.5 * SR)
M.add(fx, noise_(0.5, 300, 2200, 0.8) * (np.linspace(0, 1, n) ** 2)[:, None], at(463), 0.05)
M.add(fx, filt(noise_(0.35, 60, 900, 1.0), 50, 900, 2) * np.exp(-np.linspace(0, 8, int(0.35 * SR)))[:, None], at(480), 0.55)
M.add(fx, noise_(0.5, 1200, 6000, 0.6) * np.exp(-np.linspace(0, 6, int(0.5 * SR)))[:, None], at(480), 0.05)
# ---- the cat, once nobody can see it walk; and then what a cat says by a bowl of milk
if REACHED:
    for k in range(9):
        M.add(
            fx,
            filt(noise_(0.10, 300, 3200, 0.6, False) * np.exp(-np.linspace(0, 6, int(0.10 * SR))), 250, 3500),
            at(489 + 3.1 * k),
            0.05 * (1 - k / 12),
            0.1 - 0.05 * k,
        )
    pu = (
        noise_(T, 60, 620, 0.9, False)
        * (0.35 + 0.65 * np.clip(np.sin(2 * np.pi * 25.5 * X), 0, 1))
        * (0.55 + 0.45 * np.sin(2 * np.pi * X / 1.45))
    )
    M.add(fx, pu * np.interp(X, [0, at(556), at(586), T - 1.0, T], [0, 0, 1, 1, 0.3]), 0, 0.075, -0.05)
# ---- winter
mg('harp', 'E3', 8, 3, 0.10, -0.2)
mg('harp', 'B4', 60, 3, 0.07, 0.2)
for nt, g in (('E1', 0.34), ('E2', 0.34), ('B2', 0.22)):
    mg('harp', nt, 113, 3, g)
mg('timp', 'E2', 113, 2, 0.30)
for k, nt in enumerate(('E4', 'G4', 'B4', 'E5')):
    mg('harp', nt, 121 + 3.75 * k, 1.5, 0.15, -0.2 + 0.1 * k)
chord(136, 2, ('E2', 'B2', 'G3'), 0.09, a=0.4)
for f, nt, b in ((136, 'B4', 1), (151, 'E5', 0.5), (158.5, 'F#5', 0.5)):
    mg('clrs', nt, f, b * 0.97, 0.24, 0.1, att=0.04, rel=0.15)
for k, nt in enumerate(('E3', 'B3', 'G4', 'B4') * 2):
    mg('harp', nt, 136 + 3.75 * k, 1, 0.13, -0.2)
# ---- the door goes wide
chord(166, 3, ('C2', 'G2', 'E3', 'C4', 'G4', 'E5'), 0.16, a=0.7)
mg('timp', 'C2', 166, 2, 0.25)
for k, nt in enumerate(('C3', 'E3', 'G3', 'C4', 'E4', 'G4', 'B4', 'D5', 'E5', 'G5', 'B5', 'D6')):
    mg('harp', nt, 166 + 1.9 * k, 2, 0.17 + 0.008 * k, -0.4 + 0.07 * k)
for f, nt, b in ((166, 'G5', 1.5), (188.5, 'B5', 0.5), (196, 'A5', 1)):
    mg('flt', nt, f, b * 0.97, 0.28, 0.15, att=0.03, rel=0.2)
    mg('clrs', midi(nt) - 12, f, b * 0.97, 0.22, -0.1, att=0.04, rel=0.2)
mg('glk', 'E6', 190, 2, 0.08, 0.3)
mg('glk', 'G6', 198, 2, 0.08, 0.3)
# the light runs over the snow
chord(211, 2, ('D2', 'A2', 'F#3', 'D4'), 0.11, a=0.15)
chord(241, 1, ('E2', 'B2', 'G3', 'E4'), 0.11, a=0.15)
chord(256, 1, ('C2', 'G2', 'E3', 'C4'), 0.11, a=0.15)
for k in range(8):
    nt = ('D4', 'F#4', 'A4', 'D5', 'F#5', 'D5', 'A4', 'F#4')[k]
    mg('mar', nt, 211 + 3.75 * k, 0.4, 0.16, 0.2)
    mg('harp', nt, 211 + 3.75 * k, 1, 0.13, -0.2)
for k in range(8):
    nt = ('E4', 'G4', 'B4', 'E5', 'C4', 'E4', 'G4', 'C5')[k]
    mg('mar', nt, 241 + 3.75 * k, 0.4, 0.16, 0.2)
    mg('harp', nt, 241 + 3.75 * k, 1, 0.13, -0.2)
for f, nt, b in ((211, 'F#5', 1), (226, 'A5', 1), (241, 'G5', 1), (256, 'E5', 0.5), (263.5, 'F#5', 0.5)):
    mg('flt', nt, f, b * 0.97, 0.24, 0.15, att=0.03, rel=0.15)
# it is warm
chord(271, 2, ('G2', 'D3', 'B3', 'G4', 'D5'), 0.15, a=0.25)
for f, nt, b in ((271, 'G5', 1), (286, 'B5', 0.5), (293.5, 'D6', 0.45)):
    mg('flt', nt, f, b * 0.97, 0.26, 0.15, att=0.03, rel=0.15)
    mg('clrs', midi(nt) - 12, f, b * 0.97, 0.22, -0.1, att=0.04, rel=0.15)
for k, nt in enumerate(('G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5', 'B5')):
    mg('harp', nt, 271 + 3.75 * k, 1.5, 0.16, -0.3 + 0.08 * k)
for nt, f in (('D6', 288), ('G6', 293)):
    mg('glk', nt, f, 2, 0.10, 0.3)
# ---- it closes
chord(301, 2, ('A2', 'E3', 'C4', 'E4'), 0.12, a=0.25)
chord(331, 2, ('E2', 'B2', 'G3', 'B3'), 0.11, a=0.3)
for f, nt, b in ((301, 'E5', 1), (316, 'C5', 1), (331, 'B4', 1), (346, 'G4', 1)):
    mg('clrs', nt, f, b * 0.97, 0.24, 0.05, att=0.05, rel=0.2)
for k, nt in enumerate(('A3', 'C4', 'E4', 'A4', 'E4', 'C4', 'A3', 'E3')):
    mg('harp', nt, 301 + 3.75 * k, 1, 0.12, -0.2)
for k, nt in enumerate(('E3', 'G3', 'B3', 'E4')):
    mg('harp', nt, 331 + 7.5 * k, 1.2, 0.11, -0.2)
for f, nt in ((331, 'E3'), (338.5, 'D3'), (346, 'C3'), (353.5, 'B2')):
    mg('bsn', nt, f, 0.48, 0.24, -0.3)
for nt, p in (('B1', -0.2), ('F#3', -0.3), ('A3', 0), ('D#4', 0.3)):
    mg('ctrem' if midi(nt) < 57 else 'vtrem', nt, 361, 1.1, 0.24, p, att=0.35, rel=0.04)
mus *= M.env([(0, 1), (at(372), 1), (at(376), 0), (T, 0)])
# ---- the tok, and after it
mg('harp', 'G3', 413, 4, 0.12, -0.1, m2)
mg('harp', 'D5', 417, 4, 0.09, 0.2, m2)
chord(427, 2, ('C3', 'G3', 'E4', 'B4'), 0.075, m2, a=0.5)
for k, nt in enumerate(('C3', 'G3', 'E4', 'G4', 'B4', 'G4', 'E4', 'G3')):
    mg('harp', nt, 427 + 3.75 * k, 1.5, 0.15, -0.2, m2)
for f, nt in ((442, 'G6'), (450, 'E6')):
    mg('glk', nt, f, 2, 0.06, 0.3, m2)
mg('bsn', 'D3', 457, 0.45, 0.24, -0.3, m2)
mg('bsn', 'E3', 464.5, 0.45, 0.24, -0.3, m2)
mg('cpizz', 'G2', 457, 0.5, 0.26, -0.2, m2)
mg('cpizz', 'A2', 464.5, 0.5, 0.26, -0.2, m2)
mg('cpizz', 'D2', 480, 1, 0.40, 0, m2)
mg('timp', 'D2', 480, 0.6, 0.24, 0, m2)
mg('clr', 'A5', 483, 0.2, 0.16, 0.2, m2)
for k, nt in enumerate(('D4', 'E4', 'F#4', 'A4', 'G4', 'A4', 'B4', 'D5')):
    mg('vpizz' if midi(nt) >= 57 else 'apizz', nt, 487 + 3.75 * k, 0.25, 0.24, -0.2 + 0.05 * k, m2)
for k, nt in enumerate(('D3', 'A3', 'C4', 'F#4')):
    mg('cpizz' if k == 0 else 'apizz', nt, 487 + 7.5 * k, 0.3, 0.22, 0, m2)
chord(517, 2, ('G2', 'D3', 'B3', 'G4'), 0.13, m2, a=0.4)
chord(547, 2, ('E2', 'B2', 'G3', 'E4'), 0.12, m2, a=0.4)
chord(577, 1, ('C3', 'G3', 'E4', 'C5'), 0.13, m2, a=0.3)
chord(592, 1, ('D3', 'A3', 'F#4', 'C5'), 0.13, m2, a=0.3)
chord(607, 2, ('G2', 'D3', 'B3', 'G4', 'B4'), 0.15, m2, a=0.4, rl=0.8)
for k in range(24):
    f = 517 + 3.75 * k
    c = (
        ('G3', 'D4', 'B4', 'D4')
        if f < 547
        else (('E3', 'B3', 'G4', 'B3') if f < 577 else (('C3', 'G3', 'E4', 'G3') if f < 592 else ('D3', 'A3', 'F#4', 'C4')))
    )
    mg('harp', c[k % 4], f, 1.4, 0.15, -0.2, m2)
for f, nt, b in (
    (517, 'D5', 1),
    (532, 'G5', 1),
    (547, 'G5', 0.5),
    (554.5, 'F#5', 0.5),
    (562, 'E5', 1),
    (577, 'G5', 0.5),
    (584.5, 'E5', 0.5),
    (592, 'D5', 0.5),
    (599.5, 'F#5', 0.5),
    (607, 'G5', 2),
):
    mg('clrs', nt, f, b * 0.97, 0.25, 0.1, m2, att=0.05, rel=0.25)
for f, nt, b in ((562, 'B5', 1), (577, 'C6', 1), (592, 'A5', 1), (607, 'B5', 1.8)):
    mg('flt', nt, f, b * 0.97, 0.14, 0.3, m2, att=0.05, rel=0.3)
for nt in ('G1', 'D3', 'G3', 'B3', 'D4', 'G4', 'B4'):
    mg('harp', nt, 607 + 0.12 * (midi(nt) - 31), 2.5, 0.17, 0, m2)
mg('glk', 'D6', 612, 2, 0.07, 0.3, m2)
mg('glk', 'G6', 619, 2, 0.07, 0.3, m2)
mix = reverb(fx, 0.8, 0.14) * 0.95 + amb * 1.3 + reverb(mus, 1.5, 0.20) * 0.9 + reverb(m2, 2.0, 0.24) * 1.0
mix *= M.env(
    [
        (0, 0),
        (0.08, 1),
        (at(375), 1),
        (at(378), 0.16),
        (at(392), 0.16),
        (at(394), 0.8),
        (at(411.6), 0.8),
        (at(411.9), 1),
        (at(624), 1),
        (T - 0.02, 0),
        (T, 0),
    ]
)
for a, b in (
    (1, 105),
    (106, 135),
    (136, 165),
    (166, 210),
    (211, 270),
    (271, 300),
    (301, 360),
    (361, 376),
    (377, 393),
    (394, 426),
    (427, 456),
    (457, 486),
    (487, 516),
    (517, 600),
    (601, 640),
):
    y = mix[int(at(a) * SR) : int(at(b) * SR)]
    print('%d-%d rms %.1f dB peak %.2f' % (a, b, 20 * np.log10(np.sqrt((y**2).mean()) + 1e-9), np.abs(y).max()))
print('peak', np.abs(mix).max())
G = 1.15
write('out/mix.wav', np.tanh(mix * G) * 0.89)
