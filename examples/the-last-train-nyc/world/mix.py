# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "The Last Train", New York: 2016 frames at 24. No dialogue: the station, the porter, the train and the
# rats. The timings are the film's own (film.py, train.py, shots.py); the instruments are VSCO 2 CE (CC0), every other
# sound is made here. The door chime is our own two notes.
import math
from sampler import *

load()
N = 2016
T = N / 24.0
M = Mix(T)
fx, amb, mus, inside = M.z(), M.z(), M.z(), M.z()
X = np.arange(M.N) / SR
FR = X * 24 + 1
R = np.random.RandomState(31)

CUTS = [1, 121, 193, 289, 361, 457, 553, 649, 745, 817, 937, 1009, 1081, 1153, 1249, 1345, 1417, 1489, 1561, 1633, 1705, 1777, 1873, 1921, 2017]
TR_STOP, TR_GO, TR_A, TR_V, TR_A2 = 1340, 1790, 1.15, 14.0, 1.0
TR_OFF = {13: -140, 14: -140, 15: -60, 23: 60}
INSIDE = [(1345, 1416), (1489, 1560), (1705, 1776), (1777, 1872)]
LISTEN_X = {14: 7.6, 15: -3.4, 22: None}


def shot(f):
    for k in range(24):
        if CUTS[k] <= f < CUTS[k + 1]:
            return k + 1
    return 24


def anchor(s):
    if s <= TR_STOP:
        t = (TR_STOP - s) / 24.0
        tc = TR_V / TR_A
        return 0.5 * TR_A * t * t if t <= tc else 0.5 * TR_A * tc * tc + TR_V * (t - tc)
    if s <= TR_GO:
        return 0.0
    t = (s - TR_GO) / 24.0
    return -0.5 * TR_A2 * t * t


def sm(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def door(s):
    if s < 1352:
        return 0.0
    if s < 1598:
        return sm(1352, 1368, s)
    if s < 1650:
        return 1.0 - 0.98 * sm(1598, 1650, s) ** 0.8
    if s < 1741:
        return 0.02 + 0.86 * sm(1652, 1668, s)
    return 0.88 * (1.0 - sm(1741, 1758, s))


# the train as each frame of the film shows it: how near its nearest part is to where we listen, and how fast
ff = np.arange(1, N + 2)
st_ = np.array([f + TR_OFF.get(shot(f), 0) for f in ff], float)
anc = np.array([anchor(s) for s in st_])
spd = np.abs(np.array([anchor(s + 0.5) - anchor(s - 0.5) for s in st_])) * 24          # metres a second
lx = np.array([LISTEN_X.get(shot(f), 0.0) if LISTEN_X.get(shot(f), 0.0) is not None else 0.0 for f in ff])
front, rear = anc - 45.75, anc + 9.15
gap = np.where(lx < front, front - lx, np.where(lx > rear, lx - rear, 0.0))
gap = np.where(np.array([shot(f) == 22 for f in ff]), 0.0, gap)


def frames(k):
    return np.interp(FR, ff, k)


GAP, SPEED = frames(gap), frames(spd)
TG = (1.0 / (1.0 + (np.hypot(GAP, 1.6) / 7.0) ** 1.35))[:, None]
IN = sum((np.clip((FR - a) / 2, 0, 1) * np.clip((b + 1 - FR) / 2, 0, 1))[:, None] for a, b in INSIDE)


def win(a, b, fade=3):
    return (np.clip((FR - a) / fade, 0, 1) * np.clip((b - FR) / fade, 0, 1))[:, None]


def tone(f0, sec, parts=((1, 1.0),), vib=0.0, rate=5.0):
    n = int(sec * SR)
    t = np.arange(n) / SR
    f = f0 + vib * np.sin(2 * np.pi * rate * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(g * np.sin(k * ph) for k, g in parts)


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
        mg('harp', ns[k % len(ns)], f, 1.6, g, pan - 0.15 * (k % 2))


def burst(sec, lo, hi, dec, tilt=0.4):
    n = int(sec * SR)
    return noise_(sec, lo, hi, tilt)[:n] * np.exp(-np.arange(n) / SR / dec)[:, None]


# ---- the station: its room, the tubes' buzz, the flickering one, the city far above, another line far off
M.add(amb, noise_(T, 25, 220, 1.2), 0, 0.05)
M.add(amb, noise_(T, 60, 900, 1.0), 0, 0.006)     # the tunnel's air, dark: a bright steady hiss reads as rain
hum = tone(120, T, ((1, 1.0), (2, 0.45), (3, 0.25), (5, 0.08)))
M.add(amb, np.repeat(hum[:, None], 2, 1), 0, 0.004)
t = 0.4
while at(t * 24 + 1) < at(1975):                                       # the tube that flickers: its starter ticks
    f = t * 24 + 1
    k = int(R.randint(2, 6))
    for j in range(k):
        M.add(fx, modal([(R.uniform(2600, 3400), 1, 0.006), (R.uniform(5200, 6800), 0.4, 0.003)], 0.03, 0.4, int(f) + j), at(f + 1.5 * j), 0.004, -0.3)
    zz = np.repeat(tone(120, 0.3, ((1, 1), (3, 0.6), (7, 0.3)))[:, None], 2, 1) * np.sin(np.pi * np.linspace(0, 1, int(0.3 * SR)))[:, None]
    M.add(fx, zz, at(f), 0.006, -0.3)
    t += R.uniform(1.2, 3.4)
M.add(fx, modal([(3100, 1, 0.02), (6200, 0.3, 0.01)], 0.1, 0.5, 7), at(1975), 0.008, -0.3)   # it steadies
M.add(amb, np.repeat(tone(120, T - at(1975), ((1, 1.0), (3, 0.5)))[:, None], 2, 1), at(1975), 0.0025, -0.3)
far = noise_(9.0, 30, 400, 1.0) * np.sin(np.pi * np.linspace(0, 1, int(9.0 * SR)))[:, None] ** 2
M.add(amb, far, at(330), 0.05, 0.5)                                       # a train on another line, far off
for f in (30, 72, 108, 160, 2000):                                        # the drip into the puddle
    M.add(fx, reverb(modal([(R.uniform(1500, 1900), 1, 0.05), (R.uniform(3000, 3600), 0.35, 0.03)], 0.25, 0.25, f)[:, None].repeat(2, 1), 1.4, 0.35), at(f), 0.02, -0.2)
M.add(fx, modal([(900, 1, 0.03), (2400, 0.5, 0.02), (180, 0.4, 0.06)], 0.3, 0.6, 150), at(150), 0.035, 0.1)   # the clock's minute hand

# ---- the rats' feet, their squeaks, the crust
def feet(f0, f1, rate, g, pan=0.0):
    t_ = at(f0)
    while t_ < at(f1):
        M.add(fx, tap(int(t_ * 1000), 250, 1500, 0.03, 0.006), t_, g * 0.8, pan + R.uniform(-0.15, 0.15))   # soft pads: fast high clicks read as rain
        t_ += 1.0 / rate * R.uniform(0.85, 1.15)


def squeak(f, g, f0=5200, df=1800, dur=0.09, pan=0.0):
    n_ = int(dur * SR)
    tt = np.arange(n_) / SR
    q = np.sin(2 * np.pi * np.cumsum(f0 + df * np.sin(np.pi * tt / dur)) / SR) * np.sin(np.pi * tt / dur)
    M.add(fx, reverb(np.repeat(q[:, None], 2, 1), 0.5, 0.25), at(f), g, pan)


feet(193, 234, 10.0, 0.012)                       # Pip at the stairs
feet(361, 410, 7.0, 0.010, -0.2)                  # Mags out of the wall
feet(457, 512, 9.0, 0.012, 0.1)
M.add(fx, burst(0.08, 600, 4000, 0.02), at(522), 0.04)          # the crust taken up
feet(684, 698, 15.0, 0.02)
squeak(698, 0.02, 4600, 2400, 0.12)                             # knocked
M.add(fx, tap(714, 400, 3000, 0.03, 0.006), at(714), 0.03, 0.3)  # the crust lands, and once more
M.add(fx, tap(722, 400, 3000, 0.03, 0.006), at(722), 0.015, 0.3)
feet(758, 790, 16.0, 0.022, -0.1)                # Grey's dash
feet(817, 936, 16.0, 0.024, 0.0)                 # the chase
feet(1009, 1030, 14.0, 0.016)
M.add(fx, tap(1040, 400, 3000, 0.03, 0.006), at(1040), 0.02)    # the crust dropped
squeak(1050, 0.03, 3800, -900, 0.22, -0.1)                       # Grey turns on Mags
squeak(1062, 0.02, 4300, 900, 0.10, 0.2)
feet(1120, 1146, 13.0, 0.014, 0.2)               # Pip onto the patch
feet(1712, 1722, 16.0, 0.02)                     # Pip's run and leap
M.add(inside, tap(1731, 1500, 7000, 0.02, 0.003), at(1731), 0.04)
feet(1731, 1744, 16.0, 0.02)
M.add(fx, noise_(1.6, 300, 2500, 0.6) * (0.6 + 0.4 * np.sign(np.sin(np.arange(int(1.6 * SR)) / SR * 2 * np.pi * 3.0)))[:, None], at(1921), 0.006)  # the crust pushed
feet(1921, 1960, 6.0, 0.010)
for k, f in enumerate((1968, 1972, 1976, 1981, 1987)):          # the litter, behind the tile
    squeak(f, 0.035, 6400 + 300 * k, 1200, 0.06, -0.3)
feet(1994, 2016, 9.0, 0.010)

# ---- the porter: rubber boots, the sign, the broom
def steps(f0, f1, per, g, pan=0.0):
    f = f0
    while f < f1:
        h = modal([(95, 1, 0.05), (240, 0.5, 0.025)], 0.18, 0.2, int(f))
        tp = tap(int(f) * 3, 300, 2500, 0.06, 0.01)
        h[:len(tp)] += 0.4 * tp
        M.add(fx, h, at(f), g, pan)
        if R.random() < 0.35:                                       # the rubber squeaks on the tile
            M.add(fx, tone(R.uniform(900, 1400), 0.07, ((1, 1), (2, 0.4)), vib=120, rate=40) * np.sin(np.pi * np.linspace(0, 1, int(0.07 * SR))), at(f + 2), g * 0.25, pan)
        f += per * R.uniform(0.92, 1.08)


steps(553, 606, 11.5, 0.05, -0.3)
M.add(fx, modal([(420, 1, 0.05), (1300, 0.6, 0.03), (2900, 0.3, 0.012)], 0.4, 0.8, 622), at(622), 0.07, -0.2)  # the sign, set down
for k in range(3):
    M.add(fx, modal([(800 + 200 * k, 1, 0.02), (2100, 0.4, 0.01)], 0.1, 0.3, 623 + k), at(624 + 2 * k), 0.02 / (k + 1), -0.2)
steps(649, 744, 16.0, 0.045, -0.2)
for a, b, g in ((649, 672, 0.05), (684, 702, 0.08), (716, 740, 0.05)):   # the broom's strokes
    n = int(at(b + 1) * SR) - int(at(a) * SR)
    sw = noise_(n / SR + 0.01, 1500, 9000, 0.3)[:n] * np.sin(np.pi * np.linspace(0, 1, n))[:, None] ** 1.5
    M.add(fx, sw, at(a), g, 0.0)
    M.add(fx, noise_(0.5, 2000, 7000, 0.4) * np.exp(-np.arange(int(0.5 * SR)) / SR / 0.15)[:, None], at(b), g * 0.3, 0.3)   # the litter skitters
steps(1395, 1490, 8.5, 0.07, 0.0)                 # he hurries, and aboard
M.add(inside, modal([(70, 1, 0.08), (180, 0.5, 0.04)], 0.25, 0.3, 1476), at(1476), 0.06)

# ---- the train
sing = noise_(T, 2600, 5600, 0.0) * (np.clip((60 - GAP) / 50, 0, 1) * (GAP > 0.5))[:, None]
M.add(fx, sing, 0, 0.012)
run = noise_(T, 35, 700, 0.8) * (np.clip(SPEED / 10.0, 0, 1.2) ** 1.1)[:, None]
M.add(fx, run * TG, 0, 0.11)
M.add(inside, run, 0, 0.09)
fw = noise_(T, 60, 1200, 0.9) * (np.clip((40 - GAP) / 40, 0, 1) ** 2 * (SPEED > 1))[:, None]    # its wind
M.add(fx, fw, 0, 0.03)
for off in (2.2, 4.6, 15.4, 17.8):                # four axles of each car over the rail joints
    for car in range(3):
        ax = anc - 45.75 + car * 18.3 + off
        j = np.floor(ax / 13.7)
        for i in np.nonzero(np.diff(j) != 0)[0]:
            s = spd[i]
            if s < 0.3:
                continue
            fr_ = ff[i]
            g = (s / 10.0) ** 0.8 * float(np.interp(at(fr_) * SR, np.arange(M.N), TG[:, 0]))
            cl = filt(R.normal(0, 1, int(0.08 * SR)) * np.exp(-np.arange(int(0.08 * SR)) / SR / 0.018), 120, 1800, 2)
            cl = cl / np.abs(cl).max() + 0.6 * modal([(140, 1, 0.05), (420, 0.4, 0.02)], 0.08, 0.0, i)
            M.add(fx, cl, at(fr_), 0.08 * g, 0.2)
            M.add(inside, cl, at(fr_), 0.10 * (s / 10.0) ** 0.8 * (shot(fr_) == 22), 0.0)
br = (((FR > 1255) & (FR < 1342)) * (SPEED > 0.05) * (0.35 + 0.65 * (1 - np.clip(SPEED / 10.0, 0, 1))))[:, None]
sq = tone(3100, T, ((1, 1.0), (1.5, 0.35), (2.2, 0.15)), vib=70, rate=6.1)
sq *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * X + 1.0)
M.add(fx, np.repeat(sq[:, None], 2, 1) * br * TG, 0, 0.02, -0.1)
air = noise_(1.6, 1200, 9000, 0.2) * np.exp(-np.arange(int(1.6 * SR)) / SR / 0.45)[:, None]
M.add(fx, air, at(1346), 0.06)
M.add(inside, filt(air, 400, 3000, 2), at(1346), 0.05)   # heard through the car too
go = (FR > TR_GO).astype(float)
mf = 160 + 70 * SPEED
mw = np.sin(2 * np.pi * np.cumsum(mf) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(mf) / SR) + 0.25 * np.sin(6 * np.pi * np.cumsum(mf) / SR)
mw = np.repeat((mw * go * np.clip(SPEED / 2.0, 0, 1))[:, None], 2, 1)
M.add(fx, mw * TG, 0, 0.016)
M.add(inside, mw * win(1777, 1873), 0, 0.022)
M.add(inside, np.repeat(tone(110, T, ((1, 1), (2, 0.4), (4, 0.1)))[:, None], 2, 1), 0, 0.004)      # the car's own hum

# ---- the doors
dv = np.array([door(s) for s in st_])
for a, b in ((1352, 1368), (1598, 1650), (1652, 1668), (1741, 1758)):
    n = int(at(b + 1) * SR) - int(at(a) * SR)
    sl = noise_(n / SR + 0.01, 300, 4500, 0.5)[:n] * np.sin(np.pi * np.linspace(0, 1, n))[:, None] ** 2
    M.add(fx, sl, at(a), 0.05, 0.1)
for k, n in enumerate(('A5', 'F5')):              # our two notes, before they close
    M.add(fx, note('glk', midi(n), 1.4, 1.0), at(1580 + 8 * k), 0.15, 0.1)
    M.add(inside, note('glk', midi(n), 1.4, 1.0), at(1580 + 8 * k), 0.10, 0.0)
M.add(fx, modal([(140, 1, 0.08), (520, 0.5, 0.03), (1900, 0.2, 0.01)], 0.4, 0.5, 1650), at(1650), 0.09, 0.0)   # bitten on the handle
M.add(fx, modal([(90, 1, 0.12), (260, 0.5, 0.05), (1100, 0.15, 0.01)], 0.4, 0.6, 1758), at(1758), 0.09, 0.0)   # shut
M.add(fx, modal([(120, 1, 0.06), (380, 0.4, 0.03)], 0.2, 0.3, 1368), at(1368), 0.04, 0.1)

# ---- music: three small lines that meet
mg('csus', 'D2', 1, 6.5, 0.05, -0.2, att=2.5, rel=2.0)
for f, n in ((24, 'D4'), (48, 'F4'), (72, 'A4'), (100, 'E4')):
    mg('harp', n, f, 2.4, 0.045, 0.25)
for f, n in ((200, 'A4'), (226, 'C5'), (252, 'D5')):         # Pip
    mg('harp', n, f, 2.0, 0.04, 0.35)
chord(['D3', 'F3', 'A3'], 300, 3.0, 0.03, att=1.4)              # Grey in the dark
for f, n in ((380, 'F3'), (410, 'G3'), (440, 'A3')):            # Mags
    mg('cpizz', n, f, 0.6, 0.045, -0.2)
chord(['Bb2', 'F3', 'D4'], 520, 2.6, 0.035, att=1.0)
for f in range(560, 650, 12):
    mg('cpizz', 'D2', f, 0.5, 0.05, -0.2)
chord(['G2', 'D3', 'Bb3'], 700, 1.6, 0.04, att=0.3, rel=0.8)
for f in range(760, 936, 6):                                    # the chase
    mg('cpizz', ['D2', 'D2', 'A2', 'F2'][(f // 6) % 4], f, 0.4, 0.06, -0.2)
chord(['A2', 'E3', 'C#4'], 940, 2.8, 0.035, att=1.2)          # a light in the tunnel
chord(['D3', 'A3', 'F4'], 1012, 2.6, 0.035, att=0.9)
chord(['Bb2', 'F3', 'D4', 'F4'], 1084, 2.8, 0.04, att=0.9)
chord(['G2', 'D3', 'Bb3', 'G4'], 1160, 3.6, 0.045, att=1.4)
chord(['A2', 'E3', 'C#4', 'A4'], 1250, 3.8, 0.05, att=1.2)
chord(['D2', 'A2', 'F#3', 'D4', 'A4'], 1354, 3.4, 0.06, att=0.6)   # the doors open, warm
arp(['D4', 'F#4', 'A4', 'D5', 'A4', 'F#4'], 1354, 1410, 4, 0.04)
chord(['G2', 'D3', 'B3', 'G4'], 1500, 3.0, 0.04, att=1.0)
chord(['C#3', 'D3', 'G#3', 'A3'], 1600, 2.1, 0.045, att=0.4, rel=0.3)   # closing on him
chord(['D2', 'A2', 'F#3', 'D4'], 1652, 2.0, 0.05, att=0.2)           # sprung back open
for k, n in enumerate(('A5', 'D6')):
    mg('glk', n, 1731 + 4 * k, 1.8, 0.035, 0.3)                       # in
chord(['D2', 'A2', 'F#3', 'D4', 'F#4'], 1794, 3.4, 0.055, att=0.8)    # going home
arp(['D4', 'F#4', 'A4', 'D5', 'F#5', 'D5', 'A4', 'F#4'], 1794, 1870, 4, 0.04, 0.1)
chord(['Bb2', 'F3', 'D4'], 1876, 2.0, 0.035, att=0.8)                # the ones left behind
chord(['G2', 'D3', 'B3', 'D4'], 1930, 2.2, 0.04, att=1.0)
chord(['D2', 'A2', 'F#3', 'D4', 'F#4'], 1976, 3.0, 0.05, att=0.9, rel=1.8)   # the tube steadies
for k in range(5):
    mg('glk', ['D6', 'A5', 'F#5'][k % 3], 1984 + k * 5, 1.2, 0.018, R.uniform(-0.5, 0.5))

# ---- the mix: outside muffled while the camera is inside the car
outside = reverb(fx, 1.3, 0.25) + reverb(amb, 1.8, 0.2)
muffle = filt(outside, None, 900, 2) * 0.6
mix = outside * (1 - IN) + (muffle + reverb(inside, 0.4, 0.15)) * IN + reverb(mus, 2.4, 0.3)
mix = mix * M.env([(0, 0), (0.3, 1), (T - 1.5, 1), (T, 0)])
mix = mix / max(1e-6, np.abs(mix).max()) * 0.84


def level(x, thr_db=-30.0, ratio=2.6, att=0.008, rel=0.35, blk_s=0.005):
    # a slow leveller: the quiet platform up, the train down, so every shot sits near the same loudness
    m = np.sqrt((x ** 2).mean(1))
    blk = int(blk_s * SR); nb = len(m) // blk
    e = np.sqrt((m[:nb * blk].reshape(nb, blk) ** 2).mean(1)) + 1e-9
    s = np.empty(nb); v = e[0]
    aa, rr = np.exp(-blk_s / att), np.exp(-blk_s / rel)
    for i in range(nb):
        c = aa if e[i] > v else rr
        v = c * v + (1 - c) * e[i]; s[i] = v
    d = 20 * np.log10(s)
    g = np.where(d > thr_db, (thr_db - d) * (1 - 1 / ratio), 0.0)
    return x * np.interp(np.arange(len(x)), np.arange(nb) * blk + blk / 2, 10 ** (g / 20))[:, None]


mix = level(mix)
mix = mix * 10 ** ((-20.5 - 20 * np.log10(np.sqrt((mix ** 2).mean()))) / 20)
write('out/mix.wav', np.tanh(mix))
print('mix', round(T, 2), 's')
