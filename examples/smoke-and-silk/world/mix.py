# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "Smoke and Silk": 640 frames at 24. A waltz at 90 (a beat is 16 frames). The wings are made on the moth's own
# clock and then played through the same ramp as the picture, so they slow and fall in pitch exactly as it does.
import json, math
from sampler import *

load()
T = 640 / 24.0
M = Mix(T)
fx, amb, mus = M.z(), M.z(), M.z()
PR = json.load(open('params.json'))['ramp']


def speed(n):
    d = abs(n - PR['centre'])
    if d <= PR['hold'] / 2:
        return PR['peak']
    u = (d - PR['hold'] / 2) / PR['ease']
    return 1.0 if u >= 1 else math.exp(math.log(PR['peak']) * (1 - u * u * (3 - 2 * u)))


FOUT = 432


def mg(inst, n, f, beats, g, pan=0.0, bus=None, **k):
    M.add(mus if bus is None else bus, note(inst, midi(n) if isinstance(n, str) else n, beats * 2 / 3.0, g, **k), at(f), 1.0, pan)


# ---- the room: wind at the pane, the flame's small breath
wind = noise_(T, 90, 700, 1.0)
tt = np.arange(M.N) / SR
sw = (0.55 + 0.45 * np.sin(tt * 0.9) * np.sin(tt * 0.37 + 1))[:, None]
M.add(
    amb,
    wind
    * sw
    * M.env(
        [
            (0, 0.8),
            (at(112), 0.8),
            (at(114), 0.4),
            (at(350), 0.3),
            (at(396), 0.35),
            (at(FOUT), 1.6),
            (at(FOUT + 1), 0.0),
            (at(FOUT + 10), 0.0),
            (at(470), 0.30),
            (at(529), 0.40),
            (at(600), 0.7),
            (T, 0.7),
        ]
    ),
    0,
    0.028,
)
fl = noise_(T, 200, 1400, 0.6)
fl *= (np.clip(np.interp(tt, np.linspace(0, T, 400), np.random.RandomState(3).normal(0, 1, 400)), 0, 2))[:, None]
M.add(
    amb,
    fl
    * M.env(
        [
            (0, 0.6),
            (at(200), 0.6),
            (at(225), 0.9),
            (at(273), 1.6),
            (at(297), 1.0),
            (at(352), 0.8),
            (at(FOUT - 1), 2.0),
            (at(FOUT), 0),
            (T, 0),
        ]
    ),
    0,
    0.014,
)
r = np.random.RandomState(8)
for k in range(14):
    M.add(
        amb, filt(tap(k + 60, 1800, 7000, 0.03, 0.003), None, 6000, 2), at(8 + k * 7.6 + r.uniform(-2, 2)), 0.035 * r.uniform(0.4, 1), 0.4
    )
for f in (27, 31, 64, 69, 74, 79):
    M.add(fx, tap(int(f) + 5, 2200, 6000, 0.02, 0.002), at(f), 0.035, -0.3)  # feet and antennae
sh = noise_(1.0, 300, 2600, 0.4)
n = len(sh)
e = np.linspace(0, 1, n) ** 2 * (0.5 + 0.5 * np.sin(np.arange(n) / SR * 2 * np.pi * 23))
M.add(fx, sh * e[:, None], at(89), 0.10, -0.2)


# ---- wings, where the moth flies at life's speed
def beat(seed, g):
    x = noise_(0.11, 120, 1500, 0.7, False) * np.sin(np.pi * np.linspace(0, 1, int(0.11 * SR))) ** 1.4
    return x * g


def flight(f0, f1, hz, g, p0, p1):
    f, k = f0, 0
    while f < f1:
        u = (f - f0) / (f1 - f0)
        M.add(fx, beat(k, 1.0) * (1 if k % 2 else 0.7), at(f), g * (0.6 + 0.4 * math.sin(u * 3.1)), p0 + (p1 - p0) * u)
        f += 12.0 / hz
        k += 1


M.add(fx, beat(0, 1), at(113), 0.75, -0.3)
M.add(fx, filt(noise_(0.5, 60, 500, 0.9) * np.exp(-np.arange(int(0.5 * SR)) / SR / 0.12)[:, None], 60, 500), at(113), 0.5, -0.2)
flight(116, 144, 9, 0.30, -0.3, 0.1)
flight(145, 176, 9, 0.13, -0.1, 0.4)
flight(177, 200, 8, 0.34, -0.4, 0.3)
flight(203, 221, 10, 0.40, -0.6, 0.6)
gut = noise_(0.5, 90, 900, 0.8)
M.add(fx, gut * (np.sin(np.pi * np.linspace(0, 1, len(gut))) ** 2)[:, None], at(207), 0.34)
M.add(fx, filt(tap(3, 1500, 5000, 0.05, 0.006), None, 4500), at(226), 0.10, -0.2)
tk = noise_(0.9, 400, 2400, 0.4)
M.add(
    fx,
    tk * (np.linspace(0, 1, len(tk)) ** 2 * (0.5 + 0.5 * np.sin(np.arange(len(tk)) / SR * 2 * np.pi * 25)))[:, None],
    at(299),
    0.10,
    -0.2,
)
# ---- the leap, on the moth's clock: source sound, then the ramp reads it
src_T = 40 / 24.0
m = int(src_T * SR)
s = np.arange(m) / SR
ph = s * 8.6 * 2 * np.pi
src = (
    noise_(src_T, 120, 5000, 0.55) * (0.10 + 0.90 * np.clip(np.sin(ph + 0.8), 0, 1) ** 1.5)[:, None]
    + 0.35 * (np.sin(2 * np.pi * 172 * s) * np.clip(np.sin(ph + 0.8), 0, 1))[:, None]
)
N_ = int(136 / 24 * SR)
fr_ = np.arange(N_) / SR * 24
inv = np.array([1 / speed(x) for x in np.arange(0, 136, 0.05)])
cum = np.concatenate([[0], np.cumsum(inv) * 0.05])
tau = np.interp(fr_, np.arange(len(cum)) * 0.05, cum) / 24.0
idx = np.clip(tau * SR, 0, m - 2)
k = idx.astype(int)
u = (idx - k)[:, None]
wing = src[k] * (1 - u) + src[k + 1] * u
sp = np.interp(fr_, np.arange(0, 136, 0.05), 1 / inv)
ga = np.clip(1.0 / np.maximum(sp, 1) ** 0.12, 0.0, 1) * (tau > 2.6 / 24) * (fr_ < FOUT - 321)
M.add(fx, wing * ga[:, None], at(321), 0.42, -0.1)


# the slow moment: a low tone, a heart, glass, and the dust
def glass(fq, T_, g, seed):
    t = np.arange(int(T_ * SR)) / SR
    return (
        g
        * sum(
            a * np.sin(2 * np.pi * fq * h * t + p) * np.exp(-t / d)
            for h, a, p, d in ((1, 1, 0, 2.2), (2.76, 0.3, 1, 1.1), (5.4, 0.12, 2, 0.5))
        )
        * np.clip(t / 0.05, 0, 1)
    )


L = int((FOUT - 338) / 24 * SR)
t = np.arange(L) / SR
dr = (
    sum(a * np.sin(2 * np.pi * fq * t + 0.3 * np.sin(2 * np.pi * 0.21 * t)) for fq, a in ((55, 1), (82.4, 0.5), (110, 0.28), (164.8, 0.10)))
    * np.clip(t / 1.6, 0, 1)
    * (1 + 0.4 * t / t[-1])
)
M.add(fx, dr, at(338), 0.11)
for f in (350, 382, 414):
    for o, g in ((0, 1), (6, 0.7)):
        x = modal([(48, 1, 0.11), (71, 0.5, 0.07)], 0.6, 0, 1)
        M.add(fx, x, at(f + o), 0.55 * g)
for k, (f, n_) in enumerate(((346, 'E6'), (362, 'B5'), (378, 'A6'), (394, 'E6'), (410, 'C6'))):
    M.add(
        fx,
        reverb(np.repeat(glass(440 * 2 ** ((midi(n_) - 69) / 12), 2.6, 0.5, k)[:, None], 2, 1), 1.5, 0.25),
        at(f),
        0.075,
        (-1) ** k * 0.4,
    )
for k in range(46):
    f = 340 + 88 * r.random()
    M.add(
        fx,
        glass(r.uniform(3800, 7600), 0.35, 1, k) * np.exp(-np.arange(int(0.35 * SR)) / SR / 0.06),
        at(f),
        0.010 * r.uniform(0.3, 1),
        r.uniform(-0.8, 0.8),
    )
# silk on the wind, the flame's end
sk = noise_((FOUT + 22 - 396) / 24, 500, 7000, 0.5)
n = len(sk)
e = np.linspace(0, 1, n)
rip = 0.55 + 0.45 * np.sin(np.arange(n) / SR * 2 * np.pi * (5 + 5 * e))
M.add(
    fx,
    sk * (np.interp(e, [0, 0.3, (FOUT - 396) / (FOUT - 374), (FOUT - 396) / (FOUT - 374) + 0.002, 1], [0, 0.25, 1, 0.0, 0]) * rip)[:, None],
    at(396),
    0.17,
    0.25,
)
low = noise_((FOUT - 400) / 24, 40, 260, 0.9)
n = len(low)
M.add(fx, low * (np.linspace(0, 1, n) ** 2)[:, None], at(400), 0.32, 0.2)
pf = noise_(0.16, 120, 2600, 0.6) * np.exp(-np.arange(int(0.16 * SR)) / SR / 0.035)[:, None]
M.add(fx, pf, at(FOUT), 0.55)
# after: nothing, then a soft weight on silk
for f, g in ((476, 0.34), (483, 0.14)):
    M.add(fx, filt(modal([(96, 1, 0.05), (150, 0.4, 0.03)], 0.25, 0.10, int(f)), None, 1400, 2), at(f), g, 0.2)
    M.add(fx, filt(tap(int(f), 700, 3600, 0.12, 0.03), None, 3200, 2), at(f), g * 0.35, 0.2)
hs = noise_(1.6, 1800, 9000, 0.3)
M.add(fx, hs * (np.exp(-np.linspace(0, 5, len(hs))))[:, None], at(FOUT + 24), 0.018, 0)


def bird(f, fq, seq, g, pan):
    t0 = at(f)
    for d, r0, r1 in seq:
        q = int(d * SR)
        u = np.arange(q) / q
        M.add(amb, np.sin(2 * np.pi * np.cumsum(fq * (r0 + (r1 - r0) * u)) / SR) * np.sin(np.pi * u) ** 1.2, t0, g, pan)
        t0 += d + 0.05


bird(548, 3500, [(0.10, 1, 1.22), (0.07, 1.2, 0.95), (0.12, 1, 1.28)], 0.020, -0.6)
bird(572, 4200, [(0.06, 1, 1.1)] * 4, 0.015, 0.7)
bird(596, 3500, [(0.10, 1, 1.22), (0.08, 1.2, 0.95), (0.13, 0.95, 1.33)], 0.026, -0.6)
bird(618, 4000, [(0.07, 1.1, 0.9), (0.11, 1, 1.2)], 0.02, 0.6)

# ---- the waltz
for nt, g in (('A2', 0.5), ('E3', 0.4), ('A3', 0.4), ('C4', 0.4), ('E4', 0.4)):
    mg('harp', nt, 113, 2, g)
BARS = [(113, 'A2', ('A3', 'C4', 'E4')), (161, 'F2', ('A3', 'C4', 'F4')), (209, 'D2', ('A3', 'D4', 'F4'))]
for f0, b_, ch in BARS:
    mg('harp', b_, f0, 2.4, 0.40, -0.2)
    mg('cpizz', b_, f0, 1, 0.30, -0.2)
    for j in (16, 32):
        if f0 + j < 222:
            for q, nt in enumerate(ch):
                mg('apizz' if q < 2 else 'vpizz', nt, f0 + j, 0.45, 0.17, -0.1 + 0.15 * q)
for f, nt, b in (
    (113, 'E5', 1),
    (129, 'A5', 1),
    (145, 'G5', 0.5),
    (153, 'F5', 0.5),
    (161, 'C6', 1.4),
    (185, 'A5', 0.6),
    (193, 'F5', 1),
    (209, 'D5', 0.8),
):
    mg('flt', nt, f, b * 0.97, 0.26, 0.12, att=0.03, rel=0.14)
for f, nts in ((113, ('A3', 'E4')), (161, ('F3', 'C4')), (209, ('D3', 'A3'))):
    for q, nt in enumerate(nts):
        mg('csus' if midi(nt) < 55 else 'asus', nt, f, 3 if f < 209 else 0.8, 0.10, -0.3 + 0.5 * q, att=0.25, rel=0.25)
for k, nt in enumerate(('E4', 'A4', 'B4', 'E5', 'C5', 'A4', 'B4', 'E5')):
    mg('harp', nt, 229 + 5.5 * k, 2, 0.20, -0.2 + 0.05 * k)
for nt, p in (('A5', 0.2), ('E5', -0.2)):
    mg('vsus', nt, 229, 4.0, 0.055, p, att=0.6, rel=0.6)
for nt, p in (('F2', -0.3), ('C3', 0.3), ('A3', 0)):
    mg('csus', nt, 273, 1.5, 0.13, p, att=0.3, rel=0.25)
mg('harp', 'F2', 273, 2, 0.3)
mg('glk', 'C6', 281, 2, 0.07, 0.3)
for nt, p in (('E3', -0.3), ('B3', 0), ('G#4', 0.3), ('E5', 0.2)):
    mg('ctrem' if midi(nt) < 57 else 'vtrem', nt, 297, 1.46, 0.20, p, att=0.8, rel=0.02)
for k, nt in enumerate(('E4', 'G#4', 'B4', 'D5', 'E5', 'G#5')):
    mg('harp', nt, 305 + 2.6 * k, 1, 0.22, -0.1 + 0.05 * k)
for nt, g in (('A2', 0.5), ('E3', 0.4), ('C4', 0.4)):
    mg('harp', nt, 322, 2, g * 0.8)
mg('timp', 'A2', 322, 1, 0.25)
mus *= M.env([(0, 1), (at(336), 1), (at(352), 0.25), (at(380), 0), (T, 0)])
m2 = M.z()
mg('csus', 'A2', 500, 2.2, 0.10, -0.1, m2, att=0.7, rel=0.6)
mg('harp', 'E4', 505, 2, 0.14, 0.2, m2)
mg('harp', 'C4', 517, 2, 0.14, 0.2, m2)


def chord(f, beats, nts, g):
    for q, nt in enumerate(nts):
        mg('csus' if midi(nt) < 55 else ('asus' if midi(nt) < 64 else 'vsus'), nt, f, beats, g, -0.35 + 0.2 * q, m2, att=0.35, rel=0.6)


chord(533, 2.6, ('A2', 'E3', 'C#4'), 0.10)
chord(575, 1.5, ('D3', 'A3', 'F#4'), 0.14)
chord(597, 1.3, ('E3', 'B3', 'G#4', 'D5'), 0.16)
chord(617, 1.6, ('A2', 'E3', 'C#4', 'A4', 'E5'), 0.18)
for k in range(21):
    f = 541 + 5.33 * k
    if f > 618:
        break
    c = (
        ('A3', 'C#4', 'E4', 'A4', 'E4', 'C#4')
        if f < 575
        else (('D3', 'A3', 'D4', 'F#4', 'D4', 'A3') if f < 597 else ('E3', 'B3', 'D4', 'G#4', 'D4', 'B3'))
    )
    mg('harp', c[k % 6], f, 1.6, 0.20 + 0.004 * k, -0.2, m2)
for f, nt, b in (
    (549, 'E5', 1),
    (565, 'A5', 0.6),
    (575, 'F#5', 0.9),
    (589, 'D5', 0.5),
    (597, 'E5', 0.7),
    (607, 'B4', 0.6),
    (617, 'C#5', 1.5),
):
    mg('clr', nt, f, b * 0.97, 0.24, 0.1, m2, att=0.04, rel=0.2)
for nt in ('A2', 'E3', 'A3', 'C#4', 'E4', 'A4'):
    mg('harp', nt, 617 + 0.9 * midi(nt) / 12 - 4, 2.5, 0.24, 0, m2)
mg('glk', 'E6', 617, 2, 0.08, 0.3, m2)
mg('glk', 'A6', 625, 2, 0.07, 0.3, m2)
mix = reverb(fx, 0.7, 0.12) * 0.95 + amb * 1.9 + reverb(mus, 1.8, 0.20) * 0.80 + reverb(m2, 2.0, 0.22) * 1.15
mix *= M.env(
    [
        (0, 0),
        (0.05, 1),
        (at(FOUT + 2), 1),
        (at(FOUT + 5), 0.10),
        (at(FOUT + 20), 0.10),
        (at(FOUT + 24), 1),
        (at(628), 1),
        (T - 0.02, 0),
        (T, 0),
    ]
)
for a, b in ((1, 112), (113, 224), (225, 296), (297, 336), (337, 400), (401, 434), (435, 474), (475, 528), (529, 580), (581, 640)):
    y = mix[int(at(a) * SR) : int(at(b) * SR)]
    print('%d-%d rms %.1f dB peak %.2f' % (a, b, 20 * np.log10(np.sqrt((y**2).mean()) + 1e-9), np.abs(y).max()))
print('peak', np.abs(mix).max())
G = 1.3
write('out/mix.wav', np.tanh(mix * G) * 0.89)
