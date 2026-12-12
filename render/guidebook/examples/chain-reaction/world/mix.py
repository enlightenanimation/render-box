# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "The Chain Reaction": 642 frames at 24, 120 beats a minute (a beat is 12 frames). Every knock of a domino is
# a contact from the physics; the instruments are VSCO 2 CE (CC0); the rest is made here.
import json, math
from sampler import *

load()
T = 642 / 24.0
M = Mix(T)
fx, amb, mus, dry = M.z(), M.z(), M.z(), M.z()
BK = json.load(open('bake.json'))
FALL, SPRUNG, SNAP = dict(BK['fall']), BK['snap'] is not None, BK['snap'] or 1665
PN = BK['params']['nudge']
K0 = SNAP - 43
FELL = {k: v is not None for k, v in FALL.items()}
PLAN = np.interp(
    range(85), [0, 10, 20, 28, 30, 40, 50, 61, 70, 84], [624, 706, 769, 816, 828, 889, 951, 1018, 1077, 1161]
)  # the cut's own times, for a wave that does not come this way
for i in range(85):
    FALL['a%03d' % i] = int(PLAN[i]) if FALL['a%03d' % i] is None else FALL['a%03d' % i]
SH = {
    1: (1, 96),
    2: (97, 114),
    3: (115, 150),
    4: (151, 180),
    5: (181, 228),
    6: (229, 252),
    7: (253, 282),
    8: (283, 300),
    9: (301, 330),
    10: (331, 354),
    11: (355, 390),
    12: (391, 426),
    13: (427, 450),
    14: (451, 474),
    15: (475, 486),
    16: (487, 516),
}
CL = {
    6: (480, 7.0),
    7: (FALL['a000'] + 6, 5.6),
    8: (FALL['a028'], 8),
    9: (FALL['a030'] - 4, 6.4),
    10: (FALL['a061'], (FALL['a084'] + 12 - FALL['a061']) / 23.0),
    11: (FALL['a084'] + 12, 3.2),
    13: (K0 - 8, (SNAP - 2 - K0 + 8) / 23.0),
    14: (SNAP - 3, 2.0),
    15: (SNAP + 20, 3),
    16: (SNAP + 62, 9.0),
}


def fr(step, shot):
    s, v = CL[shot]
    f = SH[shot][0] + (step - s) / v
    return f if SH[shot][0] - 0.01 <= f <= SH[shot][1] + 1 else None


def mg(inst, n, f, beats, g, pan=0.0, bus=None, **k):
    M.add(mus if bus is None else bus, note(inst, midi(n) if isinstance(n, str) else n, beats * 0.5, g, **k), at(f), 1.0, pan)


# ---- knocks from the physics
def clk(seed, st, slow=1.0):
    r = np.random.RandomState(seed)
    b = r.uniform(0.9, 1.12) * slow
    return modal(
        [(2350 * b, 0.6, 0.010), (3870 * b, 0.5, 0.008), (5620 * b, 0.35, 0.005), (1180 * b, 0.35, 0.014), (640 * b, 0.22, 0.016)],
        0.12,
        0.55,
        seed,
    )


n = 0
for i, (st, nm, s, p) in enumerate(BK['contacts']):
    for sh in CL:
        f = fr(st, sh)
        if f is None or s < 0.10:
            continue
        near = {7: 1.0, 10: 1.0, 9: 0.62, 8: 0.30, 11: 0.9, 13: 1.1, 14: 0.8, 16: 0.55, 6: 0.9, 15: 0.5}[sh]
        pan = max(-0.6, min(0.6, (p[0] - {9: 0.0, 8: -0.3}.get(sh, 0.15)) * 1.6)) if sh != 10 else 0.2
        if nm.startswith('cheese'):
            x = modal([(190, 0.7, 0.03), (330, 0.4, 0.02)], 0.15, 0.25, i)
            M.add(fx, x, at(f), min(0.5, 0.28 * s) if sh == 16 else 0.10, pan)
        elif nm == 'lime':
            M.add(fx, modal([(210, 0.8, 0.03), (420, 0.3, 0.02)], 0.2, 0.2, i), at(f), 0.35, pan)
        else:
            M.add(fx, clk(i, s), at(f), near * min(0.55, 0.20 + 0.35 * s), pan)
        n += 1
# the wave has a contact for every domino; where the engine reported none, the fall itself is the knock
for k in range(85):
    for sh in (7, 8, 9, 10):
        f = fr(FALL['a%03d' % k], sh)
        if f and FELL['a%03d' % k]:
            M.add(fx, clk(500 + k, 0.4), at(f), {7: 0.34, 8: 0.12, 9: 0.22, 10: 0.36}[sh], 0.5 * math.sin(k * 0.5))
            n += 1
print('knocks', n)


def tick(f, g, hi):
    M.add(amb, modal([(2500 if hi else 2050, 0.6, 0.006), (4700, 0.3, 0.003), (900, 0.3, 0.008)], 0.06, 0.4, 3 + hi), at(f), g, -0.35)


for k in range(54):
    f = 1 + k * 12
    g = 0.055 if f < 97 else (0.04 if f < 181 else (0.085 if 355 <= f < 451 else (0.022 if f >= 517 else 0.0)))
    if g:
        tick(f, g, k % 2)
room = noise_(T, 60, 900, 0.9)
M.add(
    amb,
    room
    * M.env(
        [
            (0, 0.6),
            (at(180), 0.6),
            (at(253), 0.4),
            (at(354), 0.4),
            (at(356), 0.5),
            (at(450), 0.5),
            (at(452), 0.3),
            (at(516), 0.3),
            (at(517), 0.9),
            (T, 0.9),
        ]
    ),
    0,
    0.016,
)


# ---- the mice
def feet(f0_, f1_, rate, g, pan0=0.0, pan1=0.0, wood=1):
    k = 0
    f = f0_
    r = np.random.RandomState(int(f0_))
    while f < f1_:
        u = (f - f0_) / max(1, f1_ - f0_)
        M.add(fx, filt(tap(int(f0_ * 7 + k), 1500, 7000), None, 5200, 2), at(f), g * r.uniform(0.5, 1), mix_(pan0, pan1, u))
        f += 24.0 / rate * r.uniform(0.8, 1.2)
        k += 1


def mix_(a, b, u):
    return a + (b - a) * u


def sniff(f, num, g, pan=0.0, rate=3.4):
    for k in range(num):
        x = noise_(0.05, 2600, 7800, 0.2, False)
        m = len(x)
        x *= np.sin(np.pi * np.arange(m) / m) ** 1.5
        M.add(fx, x, at(f + k * rate), g * (1 if k % 2 == 0 else 0.7), pan)


feet(6, 15, 24, 0.16, 0.5, 0.4)
sniff(19, 4, 0.05, 0.35)
feet(34, 42, 24, 0.18, 0.35, 0.25)
sniff(45, 5, 0.06, 0.22)
feet(56, 80, 13, 0.13, 0.2, 0.05)
sniff(78, 4, 0.075, 0.05)
tk = modal([(3180, 0.5, 0.11), (5230, 0.4, 0.08), (7410, 0.25, 0.05), (1460, 0.2, 0.05)], 0.6, 0.3, 9)
M.add(fx, reverb(np.repeat(tk[:, None], 2, 1), 0.5, 0.15), at(93.5), 0.22, -0.1)
feet(97, 99, 40, 0.5, 0.0, 0.2)
feet(103, 112, 34, 0.30, 0.3, 0.5)
sniff(128, 3, 0.05)
# three shoves: skin and wood, then the lime goes
for f, g in ((184, 0.16), (198, 0.2), (212, 0.24)):
    x = noise_(0.42, 160, 900, 0.6, False)
    m = len(x)
    x *= np.sin(np.pi * np.arange(m) / m)
    M.add(fx, x, at(f), g, -0.1)
    feet(f, f + 9, 22, 0.16, -0.3, -0.3)
    M.add(fx, modal([(140, 0.6, 0.05), (260, 0.3, 0.03)], 0.3, 0.1, int(f)), at(f + 8), g, 0.1)
m = int((250 - 219) / 24 * SR)
tt = np.arange(m) / SR
roll = noise_(m / SR, 70, 700, 0.7)
rf = 3 + 9 * (tt / tt[-1]) ** 1.4
roll *= ((0.45 + 0.55 * np.abs(np.sin(np.cumsum(rf) / SR * np.pi))) * (tt / tt[-1]) ** 0.8)[:, None]
M.add(fx, roll, at(219), 0.30, -0.15)
M.add(fx, modal([(150, 0.9, 0.05), (310, 0.5, 0.03), (2100, 0.3, 0.01)], 0.3, 0.5, 3), at(249.6), 0.5, 0)
feet(301, 330, 26, 0.13, -0.5, 0.3)
sniff(300 - 12, 3, 0.04)
# the block that stays: a small wooden rock, then nothing
M.add(fx, modal([(820, 0.6, 0.02), (1510, 0.4, 0.014), (330, 0.5, 0.03)], 0.2, 0.5, 4), at(356), 0.5, 0.1)
for k, f in enumerate((362, 367, 371, 374, 376.5, 378.5)):
    M.add(fx, modal([(760, 0.5, 0.014), (1480, 0.3, 0.01)], 0.12, 0.25, 5 + k), at(f), 0.20 * 0.72**k, 0.12)
sniff(396, 5, 0.07, 0.5)
sniff(414, 3, 0.05, 0.45)
sniff(424, 2, 0.04, 0.4)
x = noise_(0.8, 300, 1800, 0.5, False)
m = len(x)
x *= np.linspace(0, 1, m) ** 1.5
M.add(fx, x, at(431), 0.05, 0.1)  # the foot of the block grinds
# snap
sn = at(452.5) if SPRUNG else T + 1.0
cr = rng.normal(0, 1, int(0.25 * SR)) * np.exp(-np.arange(int(0.25 * SR)) / SR / 0.010)
M.add(fx, filt(cr, 300, 12000, 1), sn, 0.42)
M.add(fx, modal([(118, 1.0, 0.10), (187, 0.7, 0.07), (640, 0.5, 0.03), (1230, 0.35, 0.03)], 0.7, 0.5, 2), sn, 0.62)
M.add(fx, modal([(2310, 0.4, 0.30), (3650, 0.3, 0.24), (5170, 0.22, 0.16), (940, 0.25, 0.20)], 1.3, 0, 3), sn, 0.30)
wh = noise_(1.25, 180, 2400, 0.5)
m = len(wh)
e = np.sin(np.pi * (np.arange(m) / m) ** 0.6)
M.add(fx, wh * e[:, None], sn + 0.05, 0.10)
feet(497, 508, 30, 0.2, 0.6, 0.15)
sniff(511, 2, 0.05, 0.1)


def nib(f, g, pan):
    M.add(fx, filt(tap(int(f * 3), 900, 4200, 0.05, 0.011), None, 4200, 2), at(f), g if SPRUNG else 0.0, pan)


for a, b, rate, pan in ((517, 565, 3.5, 0.22), (617, 640, 3.5, 0.22), (518, 553, 4.0, -0.22), (599, 640, 4.0, -0.22)):
    f = a
    while f < b:
        nib(f, 0.07 * rng.uniform(0.6, 1), pan)
        f += 24 / rate / 1.0 * rng.uniform(0.4, 0.62)


def bird(f, fq, seq, g, pan):
    t0 = at(f)
    for k, (d, r0, r1) in enumerate(seq):
        m = int(d * SR)
        u = np.arange(m) / m
        x = np.sin(2 * np.pi * np.cumsum(fq * (r0 + (r1 - r0) * u)) / SR) * np.sin(np.pi * u) ** 1.2
        M.add(amb, reverb(np.repeat(x[:, None], 2, 1), 0.05, 0) if m < 100 else x, t0, g, pan)
        t0 += d + 0.045


bird(521, 3600, [(0.09, 1, 1.25), (0.07, 1.2, 0.95), (0.11, 1, 1.3)], 0.035, -0.6)
bird(556, 4300, [(0.06, 1, 1.1)] * 4, 0.022, 0.7)
bird(590, 3600, [(0.09, 1, 1.25), (0.07, 1.2, 0.95), (0.12, 0.95, 1.35)], 0.03, -0.6)
bird(626, 4100, [(0.07, 1.1, 0.9), (0.10, 1, 1.2)], 0.022, 0.6)

# ---- the music. D minor; the beat starts on the first hit, stops dead at 355, comes home in D major.
for i_, nt in (('vpizz', 'D4'), ('vpizz', 'F4'), ('apizz', 'A3'), ('cpizz', 'D3'), ('bpizz', 'D2')):
    mg(i_, nt, 97, 1, 0.5)
mg('timp', 'D2', 97, 1.5, 0.5)
mg('mar', 'D5', 97, 0.5, 0.25)
for f, nt in ((115, 'D2'), (127, 'A2'), (139, 'D2')):
    mg('bpizz', nt, f, 1, 0.42, -0.15)
for f, nt, b in (
    (118, 'D3', 0.4),
    (121, 'F3', 0.4),
    (124, 'E3', 0.4),
    (130, 'D3', 0.4),
    (133, 'F3', 0.4),
    (136, 'A3', 0.4),
    (142, 'G#3', 0.9),
):
    mg('bsn', nt, f, b * 0.8, 0.34, 0.2, rel=0.08)
mg('harp', 'D3', 151, 2.5, 0.34)
mg('harp', 'A3', 152, 2.5, 0.28)
mg('harp', 'D4', 153, 2.5, 0.26)
mg('tri', 72, 151, 2, 0.12, 0.3)
for f, nt in ((151, 'D4'), (157, 'F4'), (163, 'A4'), (169, 'D5'), (175, 'E5')):
    mg('clr', nt, f, 0.55, 0.24, 0.1, att=0.02, rel=0.10)
for f, nt, up in ((184, 'D2', 'D3'), (198, 'D#2', 'D#3'), (212, 'E2', 'E3')):
    mg('bsn', up, f, 0.75, 0.36, -0.1, att=0.03)
    mg('bpizz', nt, f + 8, 0.6, 0.40)
    mg('cpizz', up, f + 8, 0.6, 0.3)
for k, nt in enumerate(('A4', 'B4', 'C#5', 'D5', 'E5', 'F#5')):
    mg('clr', nt, 217 + k * 1.9, 0.2, 0.20, 0.1, rel=0.06)
gl = [m for m in range(50, 87) if m % 12 in (2, 4, 6, 9, 11)]
for k, m_ in enumerate(gl):
    mg('harp', m_, 229 + 20.5 * (k / len(gl)) ** 0.85, 1.2, 0.16 + 0.10 * k / len(gl), -0.2 + 0.4 * k / len(gl))
mg('timp', 'A2', 247, 0.5, 0.22)
mg('timp', 'A2', 250, 0.5, 0.30)
CH = [('D', 'm'), ('D', 'm'), ('G', 'm'), ('G', 'm'), ('F', ''), ('C', ''), ('A#', ''), ('A', ''), ('A', '')]


def tones(r, q):
    b = NOTE[r.replace('#', 's')] + 60
    return [b, b + (3 if q == 'm' else 4), b + 7, b + 12]


for k in range(9):
    f = 253 + 12 * k
    t_ = tones(*CH[k])
    grow = 0.75 + 0.06 * k
    if f < 355:
        mg('bpizz', t_[0] - 24, f, 0.9, 0.46 * grow, -0.2)
        mg('cpizz', t_[0] - 12, f, 0.5, 0.30 * grow, -0.1)
        if f + 6 < 355:
            mg('bsn', t_[2] - 24, f + 6, 0.3, 0.26 * grow, 0.2, rel=0.06)
            mg('apizz', t_[1], f + 6, 0.3, 0.22 * grow, 0.1)
    pat = [0, 2, 1, 2] if k % 2 == 0 else [0, 2, 3, 2]
    for j in range(4):
        g = f + 3 * j
        if g < 355:
            mg(
                'vpizz',
                t_[pat[j]] if t_[pat[j]] < 74 else t_[pat[j]] - 12,
                g,
                0.22,
                (0.28 if j else 0.36) * grow,
                0.15 if j % 2 else -0.1,
                rel=0.08,
            )
        if g < 355 and k >= 4:
            mg('mar', t_[pat[j]] + 12, g, 0.2, 0.12 * grow, 0.3)
for f, nt, b in (
    (301, 'A4', 1),
    (313, 'G4', 0.5),
    (319, 'C5', 0.5),
    (325, 'A#4', 0.5),
    (331, 'D5', 0.5),
    (337, 'C#5', 0.5),
    (343, 'E5', 0.5),
    (349, 'A5', 0.45),
):
    mg('clr', nt, f, b * 0.95, 0.30, 0.1, att=0.015, rel=0.06)
for k in range(24):
    mg('timp', 'A2', 331 + k, 0.3, 0.03 + 0.011 * k, 0, rel=0.1)
for nt, p in (('A3', -0.2), ('E3', -0.3), ('C#4', 0.2)):
    mg('ctrem' if midi(nt) < 57 else 'vtrem', nt, 331, 2.0, 0.22, p, att=0.9, rel=0.02)
cut = M.env(
    [
        (0, 0.62),
        (at(150), 0.62),
        (at(153), 0.85),
        (at(250), 0.85),
        (at(253), 1),
        (at(354.4), 1),
        (at(355.4), 0),
        (at(389), 0),
        (at(390), 1),
        (T, 1),
    ]
)
mus[:] = reverb(mus, 1.3, 0.16) * cut
mu2 = M.z()
mg('harp', 'A4', 404, 2, 0.22, 0.3, mu2)
mg('harp', 'D5', 416, 2, 0.22, 0.35, mu2)
for nt, p in (('D3', -0.3), ('A3', 0), ('F4', 0.3)):
    mg('ctrem' if midi(nt) < 57 else 'vtrem', nt, 427, 2.05, 0.26, p, mu2, att=1.0, rel=0.02)
for k in range(24):
    mg('timp', 'D2', 427 + k, 0.3, 0.02 + 0.010 * k, 0, mu2, rel=0.08)
for i_, nt, g in (('vpizz', 'D5', 0.5), ('apizz', 'F4', 0.5), ('cpizz', 'D3', 0.5), ('bpizz', 'D2', 0.6), ('timp', 'D2', 0.7)):
    mg(i_, nt, 453, 1.5, g, 0, mu2)
for k, nt in enumerate(('D7', 'A6', 'F#6', 'D6', 'A5', 'F#5', 'D5')):
    mg('glk' if midi(nt) > 78 else 'harp', nt, 456 + k * 4.2, 1.5, 0.10 + 0.012 * k, 0.4 - 0.1 * k, mu2)
mg('vsus', 'D6', 456, 2.6, 0.05, 0.2, mu2, att=0.4, rel=0.4)
mg('vsus', 'A5', 456, 2.6, 0.05, -0.2, mu2, att=0.4, rel=0.4)
mg('tri', 72, 476, 2, 0.10, 0.2, mu2)
for f, nt in ((498.4, 'D5'), (499.5, 'A4')):
    mg('mar', nt, f, 0.4, 0.34, 0, mu2)
    mg('vpizz', nt, f, 0.4, 0.28, 0, mu2)
for f, nt in ((505, 'A4'), (508, 'B4'), (511, 'C#5'), (514, 'E5')):
    mg('vpizz', nt, f, 0.3, 0.22, 0.1, mu2)
for k, nt in enumerate(('D2', 'A2', 'D3', 'F#3', 'A3', 'D4', 'F#4', 'A4')):
    mg('harp', nt, 517 + k * 0.9, 3.5, 0.30, -0.2 + 0.05 * k, mu2)


def chord(f, beats, notes, g):
    for j, nt in enumerate(notes):
        mg('csus' if midi(nt) < 55 else ('asus' if midi(nt) < 64 else 'vsus'), nt, f, beats, g, -0.35 + 0.22 * j, mu2, att=0.22, rel=0.5)


chord(517, 2.5, ('D3', 'A3', 'F#4'), 0.13)
chord(547, 2, ('D3', 'A3', 'F#4', 'D5'), 0.17)
chord(571, 2, ('G2', 'B3', 'D4', 'G4'), 0.17)
chord(595, 1, ('A2', 'B3', 'E4', 'G4'), 0.17)
chord(607, 1, ('A2', 'C#4', 'E4', 'G4'), 0.17)
chord(619, 1.7, ('D3', 'A3', 'F#4', 'D5'), 0.17)
for f, nt, b in (
    (547, 'A4', 1),
    (559, 'D5', 1),
    (571, 'B4', 1),
    (583, 'D5', 0.5),
    (589, 'E5', 0.5),
    (595, 'D5', 1),
    (607, 'C#5', 1),
    (619, 'D5', 1.7),
):
    mg('clr', nt, f, b * 0.97, 0.26, 0.12, mu2, att=0.03, rel=0.12)
for k in range(15):
    f = 523 + 6 * k + (24 if k >= 4 else 0)
    if f > 618:
        break
    c = ('D3', 'F#3', 'A3', 'D4') if f < 571 else (('G2', 'B3', 'D4', 'G4') if f < 595 else ('A2', 'E3', 'A3', 'C#4'))
    mg('harp', c[k % 4], f, 1.5, 0.20, -0.25, mu2)
for nt in ('D2', 'A3', 'D4', 'F#4', 'D5'):
    mg('harp', nt, 619, 3, 0.22, 0, mu2)
mg('glk', 'D6', 619, 2, 0.10, 0.3, mu2)
mg('glk', 'F#6', 625, 2, 0.08, 0.3, mu2)
mg('harp', 'D5', 631, 2, 0.16, 0.1, mu2)
mu2 *= M.env([(0, 0.8), (at(452), 0.8), (at(453), 0.75), (at(487), 0.8), (at(514), 1.0), (at(518), 1.4), (T, 1.5)])
mus += reverb(mu2, 1.6, 0.18)
fxr = reverb(fx, 0.55, 0.10)
out = fxr * 0.95 + amb * 1.0 + mus * 0.78
out *= M.env([(0, 0), (0.04, 1), (at(632), 1), (T - 0.02, 0), (T, 0)])
for a, b in ((1, 96), (97, 150), (151, 252), (253, 354), (355, 426), (427, 450), (451, 486), (487, 516), (517, 642)):
    y = out[int(at(a) * SR) : int(at(b) * SR)]
    print('%d-%d rms %.1f dB peak %.2f' % (a, b, 20 * np.log10(np.sqrt((y**2).mean()) + 1e-9), np.abs(y).max()))
pk = np.abs(out).max()
out = np.tanh(out * 1.05) * 0.89
write('out/mix.wav', out)
print('peak', pk)
