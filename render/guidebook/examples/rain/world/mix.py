# The sound of "Rain": 25 s, 48 kHz stereo, every event placed by its film frame; the boots land where params.json says.
import glob, json, os, wave
import numpy as np

BOOTS = json.load(open('params.json'))['boots']
SAVED = BOOTS <= 403
SR = 48000
N = int(25.0 * SR)
rng = np.random.RandomState(4)
S = {os.path.basename(p)[:-4]: np.fromfile(p, np.float32).reshape(-1, 2).astype(float) for p in glob.glob('w/*.f32')}
print({k: round(len(v) / SR, 1) for k, v in S.items()})


def at(f):
    return (f - 1) / 24.0  # the time a film frame begins


def z():
    return np.zeros((N, 2))


def add(bus, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0:
        x = x[-i:]
        i = 0
    x = x[: max(0, N - i)]
    l = g * min(1, 1 - pan)
    r = g * min(1, 1 + pan)
    bus[i : i + len(x)] += x * (l, r)


def env(pts):
    t = np.arange(N) / SR
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])[:, None]


def filt(x, lo=None, hi=None, sl=4):
    n = len(x)
    F = np.fft.rfft(x, axis=0)
    fr = np.fft.rfftfreq(n, 1 / SR)[:, None] + 1e-9
    H = np.ones_like(fr)
    if lo:
        H = H / np.sqrt(1 + (lo / fr) ** (2 * sl))
    if hi:
        H = H / np.sqrt(1 + (fr / hi) ** (2 * sl))
    return np.fft.irfft(F * H, n, axis=0)


def noise_(T, lo, hi, tilt=0.5):
    n = int(T * SR)
    F = np.fft.rfft(rng.normal(0, 1, (n, 2)), axis=0)
    fr = np.fft.rfftfreq(n, 1 / SR)[:, None] + 20
    F = F / fr**tilt
    x = np.fft.irfft(F, n, axis=0)
    x = filt(x, lo, hi)
    return x / np.abs(x).max()


def reverb(x, T, wet, hi=6000, pre=0.012):
    n = int(T * SR)
    ir = rng.normal(0, 1, (n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]
    ir = filt(ir, 180, hi)
    ir /= np.sqrt((ir**2).sum(0))
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)
    y = np.concatenate([np.zeros((int(pre * SR), 2)), y])[: len(x)]
    return x + wet * y


def drop(f0=1400, T=0.09, up=1.6, br=0.35):  # a small drop: a bubble tone that rises, over a tick
    n = int(T * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + (up - 1) * (t / T) ** 1.5)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (T * 0.28))
    tick = rng.normal(0, 1, n) * np.exp(-t / 0.0016) * br
    x = x * np.clip(t / 0.002, 0, 1) + tick
    return np.repeat(x[:, None], 2, 1) * 0.5


def patter(T, rate, g):
    out = np.zeros((int(T * SR) + SR, 2))
    n = rng.poisson(rate * T)
    for _ in range(n):
        k = int(0.02 * SR)
        t = np.arange(k) / SR
        x = rng.normal(0, 1, k) * np.exp(-t / rng.uniform(0.0006, 0.003))
        i = int(rng.uniform(0, T) * SR)
        p = rng.uniform(-0.8, 0.8)
        out[i : i + k] += (x * rng.uniform(0.2, 1.0) * g)[:, None] * (1 - max(0, p), 1 + min(0, p))
    return filt(out, 900, 9000, 2)


def norm(x):
    return x / max(1e-9, np.abs(x).max())


def cut(name, a, b, fade=0.05):
    x = S[name][int(a * SR) : int(b * SR)].copy()
    k = int(fade * SR)
    x[:k] *= np.linspace(0, 1, k)[:, None]
    x[-k:] *= np.linspace(1, 0, k)[:, None]
    return x


def loud(name):  # where a recording is loudest, in seconds
    m = np.abs(S[name]).mean(1)
    k = SR // 20
    e = m[: len(m) // k * k].reshape(-1, k).mean(1)
    return e.argmax() / 20.0


for k in S:
    print(k, 'loudest at', loud(k))

C1, C2, C8, C9, C10, C11, C12, C13, C14 = [at(f) for f in (1, 109, 301, 337, 373, 397, 421, 469, 493)]
LAND = at(BOOTS)
fx, amb, mus = z(), z(), z()

# ---- act one: heat, almost silence
air = noise_(5.2, 120, 900, 0.9) * 0.010
add(amb, air * np.linspace(1, 1, len(air))[:, None], 0)
t = np.arange(int(3.2 * SR)) / SR
cic = (
    np.sin(2 * np.pi * 5150 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 43 * t)) * np.clip(np.sin(2 * np.pi * t / 3.2 - 0.6), 0, 1) ** 2 * 0.0065
)
add(amb, np.stack([cic * 0.6, cic], 1), 0.15)
add(fx, reverb(np.concatenate([drop(950, 0.06, 1.2, 1.2), np.zeros((SR // 2, 2))]), 0.35, 0.25), at(24), 0.34, -0.25)
add(fx, reverb(np.concatenate([drop(1150, 0.06, 1.25, 1.2), np.zeros((SR // 2, 2))]), 0.35, 0.25), at(62), 0.46, -0.15)
r5 = np.random.RandomState(5)
for k in range(26):
    add(
        fx,
        drop(r5.uniform(700, 1500), 0.05, 1.2, 1.4),
        at(78 + int(30 * (k / 26.0) ** 0.75)),
        r5.uniform(0.10, 0.26),
        r5.uniform(-0.7, 0.7),
    )
rum = noise_(2.2, 24, 120, 1.0) * np.linspace(0, 1, int(2.2 * SR))[:, None] ** 2.2
add(amb, rum, C2 - 2.2, 0.34)


# ---- the storm
def rainbed(name, off, T):
    return cut(name, off, off + T, 0.02)


rn = norm(rainbed('rain-thunder2', 3.0, 14.0))
rn3 = norm(rainbed('rain-thunder3', 4.0, 14.0))
bed = np.zeros((N, 2))
add(bed, rn, C2, 0.30, -0.2)
add(bed, rn3, C2, 0.26, 0.2)
hiss = noise_(13.2, 700, 11000, 0.35)
add(bed, hiss, C2, 0.075)
add(bed, patter(13.2, 420, 0.5), C2, 0.16)
gain = env(
    [
        (0, 0),
        (C2 - 0.001, 0),
        (C2, 1.0),
        (C2 + 0.8, 0.95),
        (C2 + 1.4, 0.52),
        (C8 - 0.02, 0.58),
        (C8, 0.34),
        (C9 - 0.03, 0.34),
        (C9 + 0.05, 0.0),
        (C11 - 0.02, 0.0),
        (C11, 0.40),
        (LAND + 0.1, 0.40),
        (C12 - 0.05, 0.26),
        (C12 + 0.4, 0.12),
        (C12 + 1.5, 0.0),
        (25, 0),
    ]
)
low = filt(bed, 60, 520)
inside = env([(0, 0), (C8 - 0.02, 0), (C8, 1), (C9, 1), (C9 + 0.02, 0), (25, 0)])
amb += (bed * (1 - inside) + low * 2.2 * inside) * gain
L = loud('rain-thunder1')
thr = norm(cut('rain-thunder1', max(0, L - 0.15), L + 5.0, 0.01))
add(fx, thr, C2 - 0.05, 0.55)
boom = noise_(1.6, 22, 90, 0.8) * np.exp(-np.arange(int(1.6 * SR)) / SR / 0.35)[:, None]
add(fx, boom, C2, 0.70)
crack = noise_(0.5, 300, 9000, 0.5) * np.exp(-np.arange(int(0.5 * SR)) / SR / 0.06)[:, None]
add(fx, crack, C2, 0.38)
add(
    fx, reverb(np.concatenate([drop(520, 0.22, 1.7, 0.8), np.zeros((SR, 2))]), 0.8, 0.35), at(110), 0.5
)  # the drop that breaks on the head, slowed
# the gutter: running water that grows from the wide shot to the mouth
rush = noise_(13.0, 160, 2600, 0.75)
lfo = np.interp(np.arange(len(rush)) / SR, np.arange(0, 13.2, 0.09), 0.55 + 0.45 * rng.uniform(0, 1, 147))[:, None]
bub = np.zeros((int(13.0 * SR) + SR, 2))
for _ in range(520):
    d = drop(rng.uniform(260, 900), rng.uniform(0.03, 0.12), rng.uniform(1.1, 1.9), 0.05)
    i = int(rng.uniform(0, 12.9) * SR)
    p = rng.uniform(-0.6, 0.6)
    bub[i : i + len(d)] += d * rng.uniform(0.1, 0.6) * np.array((1 - max(0, p), 1 + min(0, p)))
g2 = env(
    [
        (0, 0),
        (at(133), 0.03),
        (at(169), 0.10),
        (at(205), 0.30),
        (at(253), 0.42),
        (at(277), 0.46),
        (C8 - 0.01, 0.50),
        (C8, 0.30),
        (C9 - 0.03, 0.34),
        (C9 + 0.06, 0.016),
        (C11 - 0.02, 0.012),
        (LAND, 0.0),
        (C12, 0.05),
        (C13, 0.012),
        (25, 0.006),
    ]
)
b2 = np.zeros((N, 2))
add(b2, rush * lfo, at(133), 1.0)
add(b2, bub[: int(13 * SR)], at(133), 0.30)
amb += b2 * g2
hol = noise_(2.4, 40, 190, 0.8)
h = z()
add(h, hol, C8, 0.22)
amb += h * env([(0, 0), (C8 - 0.02, 0), (C8, 1), (C9, 1), (C9 + 0.04, 0), (25, 0)])
dr = z()
for tt_ in np.arange(C8 + 0.1, C9, 0.27):
    add(dr, drop(rng.uniform(900, 1700), 0.07, 1.5, 0.2), tt_ + rng.uniform(0, 0.1), rng.uniform(0.15, 0.35), rng.uniform(-0.8, 0.8))
fx += reverb(dr, 1.6, 0.9) * env([(0, 1), (C9, 1), (C9 + 0.5, 0), (25, 0)])
# the stop: one small lap of water and nothing else
add(fx, drop(420, 0.16, 1.5, 0.02), C9 + 0.55, 0.14, -0.2)
add(fx, drop(360, 0.18, 1.6, 0.02), C9 + 1.15, 0.13, 0.2)
add(fx, drop(400, 0.16, 1.5, 0.02), C10 + 0.10, 0.11)
wh = noise_(0.62, 90, 900, 0.8) * (np.linspace(0, 1, int(0.62 * SR)) ** 3)[:, None]
add(fx, wh, C11 - 0.62, 0.22)
# the boots
thump = np.sin(2 * np.pi * np.cumsum(np.linspace(105, 42, int(0.5 * SR))) / SR) * np.exp(-np.arange(int(0.5 * SR)) / SR / 0.11)
add(fx, np.repeat(thump[:, None], 2, 1), LAND, 0.85)
slap = noise_(0.35, 180, 3200, 0.5) * np.exp(-np.arange(int(0.35 * SR)) / SR / 0.05)[:, None]
add(fx, slap, LAND, 0.55)
for nm, g_, p in (('watersplash1', 0.62, -0.15), ('watersplash2', 0.50, 0.2)):
    L = loud(nm)
    c_ = norm(cut(nm, max(0, L - 0.08), L + 1.9, 0.02))
    add(fx, c_ * np.exp(-np.arange(len(c_)) / SR / 0.42)[:, None], LAND - 0.05, g_, p)
spr = patter(0.9, 900, 0.6)
spr *= np.exp(-np.arange(len(spr)) / SR / 0.5)[:, None]
add(fx, spr, LAND + 0.10, 0.28)
# after: drips, the duck touches the boot, a ring, the second duck
for tt_, g_ in ((C12 + 0.15, 0.22), (C12 + 0.48, 0.18), (C12 + 0.66, 0.12), (C12 + 0.98, 0.17), (C12 + 1.42, 0.13), (C12 + 1.78, 0.10)):
    add(
        fx,
        reverb(np.concatenate([drop(rng.uniform(700, 1300), 0.10, 1.6, 0.15), np.zeros((SR // 2, 2))]), 0.6, 0.3),
        tt_,
        g_,
        rng.uniform(-0.5, 0.5),
    )


def squeak(f0, T, up):
    n = int(T * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + up * np.sin(np.pi * t / T))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (
        (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph))
        * np.sin(np.pi * np.clip(t / T, 0, 1)) ** 0.7
        * (0.8 + 0.2 * np.sin(2 * np.pi * 62 * t))
    )
    return np.repeat(x[:, None], 2, 1)


bump = np.sin(2 * np.pi * 190 * np.arange(int(0.07 * SR)) / SR) * np.exp(-np.arange(int(0.07 * SR)) / SR / 0.015)
if SAVED:
    add(fx, np.repeat(bump[:, None], 2, 1), at(451), 0.30)
    add(fx, reverb(np.concatenate([squeak(820, 0.13, 0.35), np.zeros((SR // 2, 2))]), 0.4, 0.25), at(452), 0.10)
add(fx, reverb(np.concatenate([drop(1150, 0.16, 1.9, 0.2), np.zeros((SR, 2))]), 1.4, 0.5), at(472), 0.50)
add(fx, reverb(np.concatenate([drop(900, 0.12, 1.7, 0.15), np.zeros((SR, 2))]), 1.2, 0.5), at(486), 0.22, 0.3)
if SAVED:
    add(fx, np.repeat(bump[:, None], 2, 1), at(573), 0.24)
    add(fx, reverb(np.concatenate([squeak(980, 0.11, 0.3), np.zeros((SR // 2, 2))]), 0.4, 0.25), at(574), 0.085)
    add(fx, reverb(np.concatenate([squeak(700, 0.12, 0.25), np.zeros((SR // 2, 2))]), 0.4, 0.25), at(582), 0.06)
lap = noise_(5.6, 150, 900, 0.8) * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(int(5.6 * SR)) / SR / 1.7))[:, None] ** 2
add(amb, lap, C13, 0.016)


def bird(f0, n_):
    out = np.zeros((int(1.2 * SR), 2))
    tt_ = 0.0
    for _ in range(n_):
        T = rng.uniform(0.05, 0.11)
        k = int(T * SR)
        t = np.arange(k) / SR
        f = f0 * (1 + rng.uniform(-0.12, 0.2) * np.sin(np.pi * t / T * rng.uniform(0.7, 2)))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / T) ** 1.5
        i = int(tt_ * SR)
        out[i : i + k] += x[:, None]
        tt_ += T + rng.uniform(0.03, 0.10)
    return out


bd = z()
for tt_, f0, n_, p, g_ in (
    (C12 + 1.25, 3300, 3, 0.6, 0.02),
    (C13 + 0.45, 3700, 4, -0.5, 0.026),
    (C14 + 0.7, 3400, 5, 0.5, 0.030),
    (C14 + 1.9, 4100, 3, -0.6, 0.022),
    (C14 + 3.0, 3300, 4, 0.3, 0.026),
):
    add(bd, bird(f0, n_), tt_, g_, p)
fx += reverb(bd, 1.5, 0.8)


# ---- music: one piano, recorded notes, 120 beats a minute
def midi(n):
    return (
        {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}[n[0]]
        + (1 if '#' in n else 0)
        - (1 if 'b' in n[1:] else 0)
        + 12 * (int(n[-1]) + 1)
    )


BANK = {}
for k in S:
    if k.split('-')[0] in ('mf', 'mp', 'ff', 'pp'):
        x = S[k]
        m = np.abs(x).max(1)
        i = int(np.argmax(m > 0.02 * m.max()))
        BANK.setdefault(k.split('-')[0], {})[midi(k.split('-')[1])] = norm(x[max(0, i - 40) :])


def note(n, dyn, T=None):
    b = BANK.get(dyn) or BANK['mf']
    m = midi(n) if isinstance(n, str) else n
    base = min(b, key=lambda k: abs(k - m))
    r = 2 ** ((m - base) / 12.0)
    x = b[base]
    i = np.arange(0, len(x) - 2, r)
    j = i.astype(int)
    fr = (i - j)[:, None]
    y = x[j] * (1 - fr) + x[j + 1] * fr
    if T:
        k = int(T * SR)
        y = y[: k + int(0.25 * SR)].copy()
        fo = min(len(y), int(0.25 * SR))
        y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return y


dry = z()


def play(t, ns, dyn, g, T=None):
    for i, n in enumerate(ns):
        add(dry, note(n, dyn, T), t + 0.006 * i, g * 0.30, -0.15 + 0.08 * i)


# the storm: a low figure in a minor, one note every half beat, pushing
play(C2, ['a1', 'a2'], 'ff', 1.0)
fig = {0: ['a2', 'e3', 'a3', 'c4'], 1: ['a2', 'e3', 'a3', 'b3'], 2: ['f2', 'c3', 'f3', 'a3'], 3: ['g2', 'd3', 'g3', 'b3']}
t0 = at(133)
k = 0
while t0 + k * 0.25 < C8 - 0.01:
    bar = int(k * 0.25 // 2.0)
    n = fig[bar % 4][k % 4]
    gg = 0.42 + 0.30 * min(1, k / 26.0)
    play(t0 + k * 0.25, [n], 'mf', gg * (1.15 if k % 4 == 0 else 0.85), 0.5)
    k += 1
for f, ns in ((133, ['a1']), (169, ['a1', 'e2']), (205, ['f1', 'f2']), (253, ['g1', 'g2']), (277, ['a1', 'a2'])):
    play(at(f), ns, 'ff', 0.62)
for f, n in ((205, 'c5'), (229, 'b4'), (253, 'd5'), (265, 'e5'), (277, 'e5'), (289, 'f5')):
    play(at(f), [n], 'mf', 0.55)
play(C8, ['e1', 'e2'], 'ff', 0.75)
play(C8 + 0.75, ['f4'], 'mp', 0.30)
play(C8 + 1.0, ['e4'], 'mp', 0.28)
# after the stop: c major, slow, warm
play(C12 + 0.25, ['g3'], 'mp', 0.40)
play(C12 + 0.75, ['c4'], 'mp', 0.42)
play(C12 + 1.25, ['e4'], 'mp', 0.48)
play(C13, ['c3', 'g3', 'g4'], 'mf', 0.46)
play(C13 + 0.5, ['e4'], 'mp', 0.40)
for i, (a_, b_) in enumerate(
    [
        (['f2', 'c3', 'a3'], 'c5'),
        (['f3'], 'a4'),
        (['g3'], 'g4'),
        (['a3'], 'a4'),
        (['c2', 'g2', 'e3'], 'g4'),
        (['g3'], 'e4'),
        (['c4'], 'd4'),
        (['e3'], 'e4'),
    ]
):
    tt_ = C14 + i * 0.5
    play(tt_, a_, 'mp', 0.34)
    play(tt_, [b_], 'mf', 0.44)
play(at(574), ['c2', 'g2', 'e3', 'c4', 'g4', 'c5'], 'mf', 0.46)
mus = reverb(dry, 2.2, 0.22, 5000)
mus *= env([(0, 1), (C9 - 0.25, 1), (C9, 0.0), (C11 + 0.5, 0.0), (C12, 1), (25, 1)])


def r_(b, a, c):
    y = b[int(a * SR) : int(c * SR)]
    return round(20 * np.log10(np.sqrt((y**2).mean()) + 1e-9), 1)


print(
    'storm 7 to 12 s: water and rain',
    r_(amb, 7, 12),
    'music',
    r_(mus * 1.5, 7, 12),
    '; gold: amb',
    r_(amb, 20.6, 24),
    'music',
    r_(mus * 1.5, 20.6, 24),
)
mix = amb * 1.0 + fx * 1.0 + mus * 1.5
mix *= env([(0, 1), (24.35, 1), (25.0, 0.0)])
mix = filt(mix, 22, None, 2)
pk = np.abs(mix).max()
print('peak before', pk)
# loudness: to -15 LUFS-like rms, soft limited
g = 10 ** (3.0 / 20)
x = mix * g
lim = 0.84
x = np.where(np.abs(x) > 0.6, np.sign(x) * (0.6 + (lim - 0.6) * np.tanh((np.abs(x) - 0.6) / (lim - 0.6))), x)


def save(p, x):
    w = wave.open(p, 'wb')
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


save('out/mix.wav', x * 10 ** (-1.5 / 20))


def rms(a, b):
    y = x[int(a * SR) : int(b * SR)]
    return round(20 * np.log10(np.sqrt((y**2).mean()) + 1e-9), 1)


print(
    'rms dB: heat',
    rms(0, 3),
    'first cut',
    rms(C2, C2 + 0.5),
    'storm',
    rms(5.5, 12.4),
    'drain',
    rms(C8, C9),
    'stop',
    rms(C9 + 0.2, C10 + 0.4),
    'boots',
    rms(LAND, LAND + 0.4),
    'after',
    rms(C12, C13),
    'gold',
    rms(C14, 24.3),
)
