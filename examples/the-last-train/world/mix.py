# ruff: noqa: F403, F405  (every name that is not here is sampler.py)
# The sound of "The Last Train": 624 frames at 24. Everything that happens is read from bake.json: where the train is
# and how fast, when it brakes and stops, when the doors open and close, where the rat is and whether it got in. The
# instruments are VSCO 2 CE (CC0); the rain, the wheels, the brakes, the doors and the rat are made here.
import json
from sampler import *

load()
N = 624
T = N / 24.0
M = Mix(T)
fx, amb, mus, inside = M.z(), M.z(), M.z(), M.z()
BK = json.load(open('bake.json'))
PR = json.load(open('params.json'))
ABOARD = BK['aboard']
F_STOP, F_OPEN, F_CLOSE, F_SHUT, F_GO, F_REACH = (BK[k] for k in ('f_stop', 'f_open', 'f_close', 'f_shut', 'f_go', 'f_reach'))
OFF = PR['lamps_off']
X = np.arange(M.N) / SR
FR = X * 24 + 1                                    # the film frame at each sample
R = np.random.RandomState(23)


def frames(k):
    return np.interp(FR, np.arange(1, len(k) + 1), k)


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


def win(a, b, fade=3):
    """1 between frames a and b, with short fades: a stretch of the film."""
    return (np.clip((FR - a) / fade, 0, 1) * np.clip((b - FR) / fade, 0, 1))[:, None]


def tone(f0, sec, parts=((1, 1.0),), vib=0.0, rate=5.0):
    n = int(sec * SR)
    t = np.arange(n) / SR
    f = f0 + vib * np.sin(2 * np.pi * rate * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(g * np.sin(k * ph) for k, g in parts)


# where we listen from: by the rat (it is in every shot), inside the carriage in the shots that are inside
FRONT = np.array(BK['front'])
RATX = np.array([r[0] for r in BK['rat']])
fr_s, rat_s = frames(FRONT), frames(RATX)
SPEED = frames(np.array(BK['speed']))
near = np.where(rat_s < fr_s, fr_s - rat_s, np.where(rat_s > fr_s + 20, rat_s - fr_s - 20, 0.0))
TG = (1.0 / (1.0 + (np.hypot(near, 1.6) / 6.0) ** 1.3))[:, None]   # how loud the train is from there
IN = (win(337, 396) + win(541, 624)) if ABOARD else np.zeros((M.N, 1))   # the camera is inside (shots 6 and 9)

# ---- the rain: a hiss on everything, the patter on the concrete, drips on the bin and the lamp posts
M.add(amb, noise_(T, 300, 11000, 0.25), 0, 0.05)
imp = np.zeros((M.N, 2))
k = R.randint(0, M.N, int(T * 900))
imp[k, R.randint(0, 2, len(k))] = R.uniform(0.2, 1.0, len(k)) ** 2
M.add(amb, filt(imp, 1400, 7500, 2), 0, 0.5)
t = 0.1
while t < T:
    M.add(amb, modal([(R.uniform(1800, 2600), 1, 0.05), (R.uniform(3400, 4200), 0.5, 0.03)], 0.2, 0.3, int(t * 100)), t,
          R.uniform(0.002, 0.006), R.uniform(-0.8, 0.8))
    t += R.exponential(0.35)
M.add(amb, noise_(T, 25, 180, 1.2), 0, 0.025)                      # the town, far off
# the lamps' mains buzz, and the relay that puts them out at midnight
lb = np.repeat(tone(100, T, ((1, 1.0), (2, 0.5), (3, 0.3)))[:, None], 2, 1) * win(-10, OFF, 1)
M.add(amb, lb, 0, 0.0035)
M.add(fx, modal([(70, 1, 0.18), (190, 0.6, 0.08), (900, 0.2, 0.02)], 0.6, 0.4, 7), at(OFF + 1), 0.08, 0.3)

# ---- the train: its horn far off, the rails singing, the wheels over the joints, the brakes, the stop, pulling away
hn = tone(311, 1.3, ((1, 1), (2, 0.5), (3, 0.3), (4, 0.15))) + tone(370, 1.3, ((1, 0.8), (2, 0.4), (3, 0.25)))
hn *= np.minimum(1, np.arange(len(hn)) / 2000) * np.minimum(1, (len(hn) - np.arange(len(hn))) / 6000)
M.add(fx, reverb(filt(np.repeat(hn[:, None], 2, 1), 150, 2500), 2.5, 0.6), at(14), 0.05, 0.4)
sing = noise_(T, 2800, 5200, 0.0) * (1.0 / (1.0 + near / 25.0))[:, None] * (near > 0.5)[:, None]
M.add(fx, sing, 0, 0.012)
# the wheels: four axles cross a rail joint every 18.3 m
for off in (2.2, 4.6, 15.4, 17.8):
    ax = fr_s + off
    j = np.floor((ax - 7.0) / 18.3)
    for i in np.nonzero(np.diff(j) != 0)[0]:
        s = SPEED[i]
        if s < 0.2:
            continue
        g = (s / 8.0) ** 0.8 * TG[i, 0]
        cl = filt(R.normal(0, 1, int(0.08 * SR)) * np.exp(-np.arange(int(0.08 * SR)) / SR / 0.018), 120, 1800, 2)
        cl = cl / np.abs(cl).max() + 0.6 * modal([(140, 1, 0.05), (420, 0.4, 0.02)], 0.08, 0.0, i)
        M.add(fx, cl, i / SR, 0.09 * g, 0.2)
        M.add(inside, cl, i / SR, 0.12 * (s / 8.0) ** 0.8, 0.0)
run = noise_(T, 40, 600, 0.8) * ((SPEED / 8.0) ** 1.2)[:, None]
M.add(fx, run * TG, 0, 0.09)
M.add(inside, run, 0, 0.08)
# the brakes: a squeal from the board to the stop, louder as it slows; then the air let go
br = (np.clip((FR - BK['f_board']) / 12, 0, 1) * (FR < F_STOP) * (SPEED > 0.05) * (0.35 + 0.65 * (1 - SPEED / 8.0)))[:, None]
sq = tone(2900, T, ((1, 1.0), (1.5, 0.35), (2.2, 0.15)), vib=60, rate=6.3)
sq *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * X + 1.0)
M.add(fx, np.repeat(sq[:, None], 2, 1) * br * TG, 0, 0.022, -0.1)
M.add(fx, noise_(T, 500, 3500, 0.4) * br * (SPEED / 8.0)[:, None] * TG, 0, 0.05)
air = noise_(1.6, 1200, 9000, 0.2) * np.exp(-np.arange(int(1.6 * SR)) / SR / 0.45)[:, None]
M.add(fx, air, at(F_STOP + 5), 0.06 * TG[int(at(F_STOP + 5) * SR), 0], 0.1)
# pulling away: the motors' whine rising with the speed
go = (FR > F_GO).astype(float)
mf = 160 + 85 * SPEED
mw = np.sin(2 * np.pi * np.cumsum(mf) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(mf) / SR) + 0.25 * np.sin(6 * np.pi * np.cumsum(mf) / SR)
mw = np.repeat((mw * go * np.clip(SPEED / 2.0, 0, 1))[:, None], 2, 1)
M.add(fx, mw * TG, 0, 0.018)
M.add(inside, mw, 0, 0.02)

# ---- the doors: a chime, the slide open, the warning beeps, the slide shut and the thump
for k, n in enumerate(('G5', 'E5')):
    M.add(fx, note('glk', midi(n), 1.6, 1.0), at(F_OPEN - 16 + 9 * k), 0.07 * TG[int(at(F_OPEN) * SR), 0] + 0.02, 0.15)
sl = noise_(0.6, 300, 5000, 0.5) * np.sin(np.pi * np.linspace(0, 1, int(0.6 * SR)))[:, None] ** 2
M.add(fx, sl, at(F_OPEN), 0.06 * TG[int(at(F_OPEN) * SR), 0], 0.2)
M.add(fx, modal([(120, 1, 0.06), (380, 0.4, 0.03)], 0.2, 0.3, 3), at(F_OPEN + 12), 0.05 * TG[int(at(F_OPEN) * SR), 0], 0.2)
for k in range(3):
    bp = tone(2400, 0.14, ((1, 1), (3, 0.3))) * np.minimum(1, np.arange(int(0.14 * SR)) / 200)
    M.add(fx, bp, at(F_CLOSE - 28 + 8 * k), 0.02 + 0.03 * TG[int(at(F_CLOSE) * SR), 0], 0.15)
sl = noise_(1.4, 300, 4000, 0.5) * np.sin(np.pi * np.linspace(0, 1, int(1.4 * SR)))[:, None] ** 2
M.add(fx, sl, at(F_CLOSE), 0.05 * TG[int(at(F_CLOSE) * SR), 0], 0.2)
M.add(fx, modal([(85, 1, 0.14), (230, 0.5, 0.06), (1200, 0.15, 0.01)], 0.4, 0.6, 5), at(F_SHUT), 0.1 * TG[int(at(F_SHUT) * SR), 0] + 0.02, 0.2)

# ---- the rat: its feet on the wet concrete, a shake when it is in, a squeak at the shut door
rat = BK['rat']


def feet(f0, f1, rate, g, wet=0.3):
    t_ = at(f0)
    while t_ < at(f1):
        M.add(fx, tap(int(t_ * 1000), 2500, 9000, 0.012, 0.0015), t_, g, R.uniform(-0.2, 0.2))
        if R.random() < wet:
            M.add(fx, noise_(0.05, 900, 6000, 0.3) * np.exp(-np.arange(int(0.05 * SR)) / SR / 0.012)[:, None], t_, g * 0.6)
        t_ += 1.0 / rate * R.uniform(0.85, 1.15)


feet(PR['rat']['come_frame'], PR['rat']['edge_frame'], 10.8, 0.012)
runs = [i + 1 for i, r in enumerate(rat) if r[3] == 'dash']
if runs:
    feet(runs[0], runs[-1], 16.5, 0.03, 0.5)
if ABOARD:
    feet(F_REACH, F_REACH + 12, 18, 0.025)
    sh = noise_(0.8, 2000, 7000, 0.3) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 15 * np.arange(int(0.8 * SR)) / SR)))[:, None]
    M.add(fx, sh * np.sin(np.pi * np.linspace(0, 1, int(0.8 * SR)))[:, None], at(F_REACH + 15), 0.02)
else:
    for k in range(2):
        n_ = int(0.09 * SR)
        tt = np.arange(n_) / SR
        q = np.sin(2 * np.pi * np.cumsum(5200 + 1800 * tt / 0.09) / SR) * np.sin(np.pi * tt / 0.09)
        M.add(fx, reverb(np.repeat(q[:, None], 2, 1), 0.4, 0.2), at(F_REACH + 10 + 7 * k), 0.012, -0.1)

# ---- inside: the rain drums on the roof, the outside is muffled, the carriage hums
roof = np.zeros((M.N, 2))
k = R.randint(0, M.N, int(T * 500))
roof[k, R.randint(0, 2, len(k))] = R.uniform(0.2, 1.0, len(k))
M.add(inside, filt(roof, 150, 2200, 2), 0, 0.9)
M.add(inside, np.repeat(tone(120, T, ((1, 1), (2, 0.3)))[:, None], 2, 1), 0, 0.004)

# ---- music: D minor while it waits; strings as the train comes in; then the bake decides
mg('csus', 'D2', 1, 5.5, 0.06, -0.2, att=2.0, rel=1.5)
for f, n in ((10, 'D4'), (26, 'F4'), (42, 'A4'), (58, 'E4'), (74, 'D4'), (90, 'C4'), (104, 'A3')):
    mg('harp', n, f, 2.5, 0.06, 0.25)
chord(['D3', 'A3', 'F4'], 112, 3.0, 0.04, att=1.2)
for f in range(124, int(F_STOP) - 10, 12):
    mg('cpizz', 'D2', f, 0.6, 0.06, -0.2)
chord(['Bb2', 'F3', 'D4'], 184, 3.0, 0.045, att=1.0)
chord(['G2', 'D3', 'Bb3', 'G4'], 232, 2.4, 0.045, att=0.9)
if ABOARD:
    chord(['A2', 'E3', 'C#4', 'A4'], 282, 1.2, 0.05, att=0.5, rel=0.8)          # it stops: will it?
    chord(['D2', 'A2', 'F#3', 'D4', 'A4'], F_OPEN + 2, 3.4, 0.065, att=0.6)       # the doors open, warm
    arp(['D4', 'F#4', 'A4', 'D5', 'A4', 'F#4'], F_OPEN + 2, F_OPEN + 48, 4, 0.05)
    for k, n in enumerate(('A5', 'D6')):
        mg('glk', n, F_REACH + 12 + 4 * k, 1.8, 0.035, 0.3)
    chord(['G2', 'D3', 'B3', 'G4'], F_CLOSE, 2.6, 0.05)
    chord(['D2', 'A2', 'F#3', 'A3', 'D4'], F_GO + 4, 3.2, 0.06)                   # going home
    arp(['D4', 'F#4', 'A4', 'D5', 'F#5', 'D5', 'A4', 'F#4'], F_GO + 4, F_GO + 74, 4, 0.045, 0.1)
    chord(['G2', 'D3', 'B3', 'D4'], 545, 2.4, 0.05)
    chord(['D2', 'A2', 'F#3', 'D4', 'F#4'], 576, 2.4, 0.065, att=0.9, rel=1.6)
    for k in range(6):
        mg('glk', ['D6', 'A5', 'F#5'][k % 3], 586 + k * 4, 1.4, 0.02, R.uniform(-0.5, 0.5))
    mg('tri', 'C6', 600, 2.0, 0.02, 0.4)
else:
    chord(['Bb2', 'F3', 'D4'], 284, 2.4, 0.045, att=0.8)                       # it slides on past
    mg('asus', 'A3', F_STOP, 2.0, 0.04, 0.1, att=0.4, rel=1.0)
    for f in range(int(F_OPEN) + 12, int(F_CLOSE) + 30, 6):                     # the run
        mg('cpizz', 'D2', f, 0.4, 0.07, -0.2)
    for f, ns in ((F_OPEN + 16, ['D3', 'F3', 'A3']), (F_OPEN + 52, ['E3', 'G3', 'Bb3']), (F_OPEN + 86, ['F3', 'A3', 'C4'])):
        chord(ns, f, 1.6, 0.05, att=0.3, rel=0.6)
    chord(['C#3', 'D3', 'G#3', 'A3'], F_CLOSE, (F_SHUT - F_CLOSE) / 24.0, 0.05, att=0.3, rel=0.3)   # the doors closing
    chord(['B1', 'F#2', 'D3'], F_GO + 2, 3.6, 0.05, att=1.0, rel=1.8)            # it goes without it
    for f, n in ((F_GO + 18, 'F#4'), (F_GO + 38, 'D4'), (F_GO + 58, 'B3')):
        mg('harp', n, f, 2.4, 0.045, 0.25)
    mg('csus', 'B1', OFF + 2, 3.0, 0.04, -0.2, att=0.2, rel=1.8)                 # the lamps go out
# ---- the mix: outside fades to a muffle while the camera is inside
outside = reverb(fx, 0.9, 0.18) + amb
muffle = filt(outside, None, 900, 2) * 0.6
mix = outside * (1 - IN) + (muffle + reverb(inside, 0.4, 0.15)) * IN + reverb(mus, 2.4, 0.3)
mix = mix * M.env([(0, 0), (0.15, 1), (T - 1.0, 1), (T, 0)])
mix = mix / max(1e-6, np.abs(mix).max()) * 0.84
write('out/mix.wav', np.tanh(mix * 1.6) * 0.89)  # 1.6: about -15 LUFS, as the other films
print('mix', round(T, 2), 's; aboard', ABOARD, '; stop', round(F_STOP), '; doors', round(F_OPEN), round(F_SHUT), '; go', round(F_GO))
