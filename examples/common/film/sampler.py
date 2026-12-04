# sampler.py: a small sampler for recorded instruments and the foley tools the films share. 48 kHz stereo, every event
# placed by film frame.
import json, re, wave
import numpy as np

SR = 48000
rng = np.random.RandomState(4)


def at(f):
    return (f - 1) / 24.0


NOTE = {'C': 0, 'Cs': 1, 'D': 2, 'Ds': 3, 'E': 4, 'F': 5, 'Fs': 6, 'G': 7, 'Gs': 8, 'A': 9, 'As': 10, 'B': 11}


def midi(s):
    m = re.match(r'([A-G])([#sb]?)(-?\d)', s)
    if not m:
        return 72
    v = NOTE[m.group(1)] + {'': 0, '#': 1, 's': 1, 'b': -1}[m.group(2)]
    return v + 12 * (int(m.group(3)) + 1)


BANK = {}


def load():
    """The film's recordings (samples.json), as sound.sh left them: each starts at its own first sound, at peak 1."""
    for row in json.load(open('samples.json'))['files']:
        x = np.fromfile('w/%s.f32' % row['name'], np.float32).reshape(-1, 2).astype(float)
        on = np.argmax(np.abs(x).max(1) > 0.02 * np.abs(x).max())
        x = x[max(0, on - 200) :]
        BANK.setdefault(row['inst'], []).append((row['midi'], x / np.abs(x).max()))


class Mix:
    def __init__(s, seconds):
        s.N = int(seconds * SR)
        s.T = seconds

    def z(s):
        return np.zeros((s.N, 2))

    def add(s, bus, x, t, g=1.0, pan=0.0):
        i = int(t * SR)
        x = x if x.ndim == 2 else np.repeat(x[:, None], 2, 1)
        if i < 0:
            x = x[-i:]
            i = 0
        x = x[: max(0, s.N - i)]
        if len(x):
            bus[i : i + len(x)] += x * (g * min(1, 1 - pan), g * min(1, 1 + pan))

    def env(s, pts):
        t = np.arange(s.N) / SR
        return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])[:, None]


def filt(x, lo=None, hi=None, sl=4):
    n = len(x)
    F = np.fft.rfft(x, axis=0)
    fr = np.fft.rfftfreq(n, 1 / SR) + 1e-9
    fr = fr[:, None] if x.ndim == 2 else fr
    H = np.ones_like(fr)
    if lo:
        H = H / np.sqrt(1 + (lo / fr) ** (2 * sl))
    if hi:
        H = H / np.sqrt(1 + (fr / hi) ** (2 * sl))
    return np.fft.irfft(F * H, n, axis=0)


def noise_(T, lo, hi, tilt=0.5, st=True):
    n = int(T * SR)
    F = np.fft.rfft(rng.normal(0, 1, (n, 2) if st else n), axis=0)
    fr = np.fft.rfftfreq(n, 1 / SR) + 20
    fr = fr[:, None] if st else fr
    x = filt(np.fft.irfft(F / fr**tilt, n, axis=0), lo, hi)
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


def note(inst, m, dur, g=1.0, att=0.004, rel=0.12, bright=None, off=0.0):
    """One sampled note, seconds long, at midi m."""
    b = BANK[inst]
    sm, x = min(b, key=lambda q: abs(q[0] - m))
    r = 2 ** ((m - sm) / 12.0)
    n = int((dur + rel) * SR)
    src = off * SR + np.arange(n) * r
    src = src[src < len(x) - 2]
    k = src.astype(int)
    u = (src - k)[:, None]
    y = x[k] * (1 - u) + x[k + 1] * u
    e = np.ones(len(y))
    a = max(1, int(att * SR))
    e[:a] = np.linspace(0, 1, a)[: len(e)] if len(e) >= a else np.linspace(0, 1, len(e))
    d = int(dur * SR)
    if len(y) > d:
        e[d:] *= np.linspace(1, 0, len(y) - d)
    else:
        q = min(len(y), int(0.02 * SR))
        e[-q:] *= np.linspace(1, 0, q)
    y = y * e[:, None] * g
    return filt(y, None, bright, 2) if bright else y


def modal(parts, T, click=0.0, seed=0):
    """A struck thing: (frequency, gain, decay seconds) parts and a click."""
    n = int(T * SR)
    t = np.arange(n) / SR
    x = sum(g * np.sin(2 * np.pi * f * t + i) * np.exp(-t / d) for i, (f, g, d) in enumerate(parts))
    r = np.random.RandomState(seed)
    if click:
        x = x + click * r.normal(0, 1, n) * np.exp(-t / 0.0012)
    x[:24] *= np.linspace(0, 1, 24)
    return x


def tap(seed, lo=1800, hi=6500, T=0.03, d=0.004):
    r = np.random.RandomState(seed)
    n = int(T * SR)
    t = np.arange(n) / SR
    x = filt(r.normal(0, 1, n) * np.exp(-t / d), lo, hi, 2)
    return x / (np.abs(x).max() + 1e-9)


def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())
