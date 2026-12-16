# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "Hover Rally": 624 frames at 24, 120 beats a minute (a beat is 12 frames). The two fans are made from the
# game's own numbers (bake.json): their pitch is the fan, their sand is the speed, the cough is the game's choke and the
# knock is its bump. The instruments are VSCO 2 CE (CC0); the rest is made here.
import json
from sampler import *

load()
T = 624 / 24.0
M = Mix(T)
fx, amb, mus, eng = M.z(), M.z(), M.z(), M.z()
BK = json.load(open('bake.json'))
Q = BK['q16']
TK = BK['ticks']
EV = {(c, w): t for t, c, w in BK['events']}
CHOKE, BACK, BUMP = EV.get(('seven', 'choke'), 342), EV.get(('one', 'back')), EV.get(('one', 'bump'))
FLAG7, FLAG1 = EV.get(('seven', 'flag')), EV.get(('one', 'flag'))
HELPED = BUMP is not None
X = np.arange(M.N) / SR


def curve(c, k):
    return np.interp(X * 24 + 1, np.arange(len(TK[c][k])), np.array(TK[c][k], float) / (Q if k != 'alive' else 1))


def mg(inst, n, f, beats, g, pan=0.0, **k):
    M.add(mus, note(inst, midi(n) if isinstance(n, str) else n, beats * 0.5, g, **k), at(f), 1.0, pan)


# ---- the desert: wind over sand, louder when nothing else is
calm = M.env(
    [
        (0, 1),
        (at(98), 1),
        (at(104), 0.35),
        (at(342), 0.35),
        (at(352), 1.2),
        (at(424), 1.0),
        (at(428), 0),
        (at(439), 0),
        (at(442), 0.3),
        (at(500), 0.4),
        (at(520), 1),
        (T, 1),
    ]
)
M.add(
    amb,
    noise_(T, 80, 700, 1.0) * (0.6 + 0.4 * np.interp(X, np.linspace(0, T, 30), np.random.RandomState(3).random(30)))[:, None] * calm,
    0,
    0.05,
)
M.add(amb, noise_(T, 3000, 9000, 0.3) * calm, 0, 0.004)


# ---- the fans: a buzz at the blade rate and the air through the duct, for each craft
def fan(c, gain, rattle):
    f = curve(c, 'fan') * curve(c, 'alive')
    v = np.abs(curve(c, 'v'))
    f0 = 70 + 230 * f + 30 * np.clip(v, 0, 2)
    ph = np.cumsum(f0) / SR
    x = sum(np.sin(2 * np.pi * k * ph + k) / k**1.15 for k in range(1, 9))
    air = filt(np.random.RandomState(len(c)).normal(0, 1, M.N), 500, 3800, 2)
    air /= np.abs(air).max()
    y = (0.6 * x / 3 + 0.5 * air * f) * f**1.4
    if rattle:
        y = y * (0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 17.3 * X))) + 0.2 * f * filt(
            np.random.RandomState(9).normal(0, 1, M.N) * (np.random.RandomState(8).random(M.N) > 0.9993), 1500, 6000
        )
    sand = filt(np.random.RandomState(5 + len(c)).normal(0, 1, M.N), 2200, 9000, 2)
    sand /= np.abs(sand).max()
    M.add(eng, y, 0, gain, -0.1 if c == 'seven' else 0.15)
    M.add(fx, sand * (f * np.clip(v, 0, 2) / 2) ** 1.2, 0, gain * 0.35, 0.0)


fan('seven', 0.20, True)
fan('one', 0.12, False)
TB = np.array([TK['seven']['fan'][t] > Q // 2 for t in range(len(TK['seven']['fan']))])
# the old turbo: a whine that climbs for as long as it burns
boost = [t for t, c, w in BK['events'] if w == 'boost']
b0 = 196
n = int(2.5 * SR)
t_ = np.arange(n) / SR
wh = np.sin(2 * np.pi * np.cumsum(900 + 700 * np.clip(t_ / 2.2, 0, 1)) / SR) * np.sin(np.pi * np.clip(t_ / 2.5, 0, 1)) ** 0.6
M.add(eng, wh, at(b0), 0.025, -0.1)
# ---- the choke: three coughs, the fan running down, the skirt sighing out
for k, f in enumerate((CHOKE - 9, CHOKE - 4, CHOKE)):
    M.add(
        fx,
        filt(
            modal([(95, 1, 0.06), (180, 0.6, 0.04)], 0.25, 0.9, k)
            + 0.3 * noise_(0.25, 200, 2000, 0.5, False) * np.exp(-np.linspace(0, 9, int(0.25 * SR))),
            60,
            3000,
        ),
        at(f),
        0.30 - 0.05 * k,
        -0.1,
    )
n = int(1.6 * SR)
t_ = np.arange(n) / SR
rd = np.sin(2 * np.pi * np.cumsum(260 * np.exp(-t_ * 2.2) + 20) / SR) * np.exp(-t_ * 1.8)
M.add(fx, rd, at(CHOKE + 1), 0.07, -0.1)
M.add(fx, noise_(1.0, 200, 1500, 0.8) * np.linspace(1, 0, int(1.0 * SR))[:, None] ** 2, at(CHOKE + 2), 0.05)
for k, f in enumerate((362, 377, 395, 410)):
    M.add(fx, modal([(2800 + 300 * k, 1, 0.015), (5100, 0.4, 0.01)], 0.06, 0.2, k), at(f), 0.03, -0.1)  # hot metal ticking as it cools
if BACK is not None:
    n = int(1.4 * SR)
    t_ = np.arange(n) / SR
    M.add(
        fx, noise_(1.4, 1500, 7000, 0.4) * (np.sin(np.pi * t_ / 1.4) ** 2)[:, None], at(390), 0.05, 0.4
    )  # the other, sliding past behind it
if HELPED:
    M.add(
        fx,
        modal([(70, 1, 0.12), (140, 0.6, 0.07), (330, 0.3, 0.04)], 0.5, 0.7, 2) + 0.4 * modal([(1900, 1, 0.03)], 0.5, 0.4, 3),
        at(BUMP),
        0.55,
    )  # the knock
    for k, f in enumerate((BUMP + 3, BUMP + 6, BUMP + 8)):
        M.add(fx, filt(modal([(110, 1, 0.05)], 0.2, 0.8, k + 5), 60, 2500), at(f), 0.18, -0.1)
    M.add(fx, noise_(1.2, 300, 5000, 0.6) * np.exp(-np.linspace(0, 4, int(1.2 * SR)))[:, None], at(BUMP + 1), 0.06)
# ---- the flags flapping on the crest, close in the last shot
fl = noise_(T, 300, 3000, 0.6) * (0.5 + 0.5 * np.clip(np.sin(2 * np.pi * 5.1 * X) * np.sin(2 * np.pi * 0.7 * X), 0, 1))[:, None]
M.add(
    fx,
    fl * M.env([(0, 0), (at(20), 0.3), (at(100), 0.3), (at(101), 0), (at(477), 0), (at(480), 0.6), (at(500), 0.5), (at(501), 1), (T, 1)]),
    0,
    0.035,
)
# ---- music: nothing until the start; then a run in D, gone at the choke; after the knock the same tune, slow, in F
mg('timp', 'D2', 101, 2, 0.55)
mg('bpizz', 'D2', 101, 1, 0.5)
mg('cpizz', 'D3', 101, 1, 0.4)
RUN = [('D3', 'A3'), ('D3', 'F3'), ('C3', 'G3'), ('A2', 'E3')]
for b in range(int((CHOKE - 113) / 6)):
    f = 113 + 6 * b
    bar = (b // 8) % 4
    lo, hi = RUN[bar]
    if f >= CHOKE - 2:
        break
    if b % 2 == 0:
        mg('bpizz', lo.replace('3', '2'), f, 0.5, 0.42, -0.2)
    mg('vpizz', hi if b % 4 in (1, 3) else lo.replace('3', '4'), f, 0.5, 0.17 + 0.06 * (b % 2), 0.3)
    if b % 4 == 2:
        mg('mar', hi.replace('3', '4'), f + 3, 0.5, 0.16, 0.1)
    if f >= 196 and b % 8 == 0:
        mg('timp', 'A1' if bar % 2 else 'D2', f, 1, 0.32)
for k in range(8):
    mg('timp', 'A1', 196 + k * 1.5, 0.3, 0.10 + 0.03 * k)  # the turbo
mg('cpizz', 'D3', CHOKE - 1, 0.5, 0.3)  # the last note, cut short
if HELPED:
    for f, ch, g in (
        (BUMP, ['F2', 'C3', 'A3'], 0.16),
        (BUMP + 24, ['F2', 'C3', 'G3', 'A3'], 0.18),
        (BUMP + 48, ['Bb2', 'F3', 'D4'], 0.18),
        (FLAG7 or 494, ['F2', 'C3', 'A3', 'F4'], 0.2),
    ):
        for q, nt in enumerate(ch):
            mg('csus' if midi(nt) < 55 else ('asus' if midi(nt) < 64 else 'vsus'), nt, f, 4, g, -0.3 + 0.2 * q, att=0.4, rel=0.8)
    for k, nt in enumerate(['F3', 'A3', 'C4', 'F4', 'A4', 'C5', 'F5', 'A4', 'C5', 'F5']):
        mg('harp', nt, BUMP + 6 + 3 * k, 2, 0.12, 0.2)
    for b in range(10):
        mg('bpizz', ['F2', 'C3'][b % 2], BUMP + 12 * b, 0.5, 0.3, -0.2)
    for nt in ('F5', 'A5', 'C6'):
        mg('glk', nt, (FLAG7 or 494) + 2, 3, 0.07, 0.3)
    mg('tri', 'C6', (FLAG7 or 494) + 2, 3, 0.05, 0.4)
    for f, ch in ((517, ['F2', 'C3', 'A3', 'G4']), (565, ['Bb2', 'F3', 'D4', 'A4']), (590, ['F2', 'C3', 'A3', 'F4'])):
        for q, nt in enumerate(ch):
            mg('csus' if midi(nt) < 55 else ('asus' if midi(nt) < 64 else 'vsus'), nt, f, 6, 0.13, -0.3 + 0.2 * q, att=0.8, rel=1.5)
    for k, nt in enumerate(['A4', 'G4', 'F4', 'C5', 'A4']):
        mg('harp', nt, 530 + 16 * k, 3, 0.10, 0.1)
else:
    if FLAG1:
        mg('glk', 'A5', FLAG1 + 2, 2, 0.03, 0.5)
    for k, nt in enumerate(['D4', 'F4', 'E4', 'A3']):
        mg('clr', nt, 470 + 30 * k, 2.4, 0.10, 0.0, att=0.1, rel=0.5)
    for k, nt in enumerate(['D3', 'A3', 'D4', 'F4']):
        mg('harp', nt, 540 + 12 * k, 3, 0.08, 0.1)
# ---- the mix: everything stops before the knock; the fans breathe out at the end
gate = M.env([(0, 1), (at(424), 1), (at(427), 0), (at(438), 0), (at(439), 1), (T, 1)])
eng = eng * M.env([(0, 1), (at(500), 1), (at(560), 0.35), (T, 0.25)])
mix = reverb(fx * gate, 0.8, 0.08) + amb + reverb(eng * gate, 0.5, 0.05) + reverb(mus, 2.2, 0.25)
mix = mix * M.env([(0, 0), (0.05, 1), (T - 1.2, 1), (T, 0)])
mix = mix / max(1e-6, np.abs(mix).max()) * 0.84
write('out/mix.wav', np.tanh(mix * 1.6) * 0.89)  # 1.6: about -15 LUFS, as the other films
print('mix', round(T, 2), 's; helped', HELPED, 'choke', CHOKE, 'bump', BUMP)
