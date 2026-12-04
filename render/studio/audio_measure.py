"""Numbers a model can read in place of listening: spectra, loudness blocks, onsets, pitch and stereo, in numpy.

Every function takes samples as float arrays in -1..1, either (frames,) or (frames, channels); several channels are
averaged to mono where a measure is about the sound rather than its stereo image. Spectral measures work on the
power matrix from ``stft_power`` (frames x bins), so one transform feeds all of them. Spectral power is scaled so a
full-scale sine reads 0 dB; RMS levels read -3.01 dBFS for it. Silence reads ``DB_FLOOR`` so every value stays a
finite JSON number.
"""
from __future__ import annotations

import numpy as np

#: The level of digital silence: low enough that any real signal is above it, finite so JSON can carry it.
DB_FLOOR = -150.0
_TINY = 1e-30


def mono(x: np.ndarray) -> np.ndarray:
    """The channel average of (frames, channels) samples; (frames,) passes through."""
    x = np.asarray(x, dtype=np.float64)
    return x.mean(axis=1) if x.ndim == 2 else x


def to_db(power: np.ndarray | float) -> np.ndarray:
    """Power as decibels, floored at ``DB_FLOOR``."""
    return np.maximum(10.0 * np.log10(np.maximum(power, _TINY)), DB_FLOOR)


# -- spectra ---------------------------------------------------------------------------------------------------------

def stft_power(x: np.ndarray, rate: int, n_fft: int = 2048, hop: int = 480) -> tuple[np.ndarray, np.ndarray,
                                                                                         np.ndarray]:
    """Short-time power spectrum of the mono signal: ``(power[frames, bins], freqs_hz, times_s)``.

    Frames are centred (the signal is zero-padded by half a frame each side) so ``times_s`` is each frame's middle.
    Power is scaled so a full-scale sine centred on a bin reads 1.0 (0 dBFS) whatever the frame length."""
    signal = mono(x)
    window = np.hanning(n_fft)
    padded = np.pad(signal, (n_fft // 2, n_fft // 2))
    count = max(1, 1 + (len(padded) - n_fft) // hop)
    padded = np.pad(padded, (0, max(0, (count - 1) * hop + n_fft - len(padded))))
    index = np.arange(n_fft)[None, :] + hop * np.arange(count)[:, None]
    spectrum = np.fft.rfft(padded[index] * window, axis=1)
    power = np.abs(spectrum) ** 2 * (4.0 / window.sum() ** 2)
    return power, np.fft.rfftfreq(n_fft, 1.0 / rate), np.arange(count) * hop / rate


def log_freq_edges(rows: int, f_lo: float = 40.0, f_hi: float = 20000.0) -> np.ndarray:
    """The ``rows + 1`` edges of ``rows`` bands spaced evenly in log frequency from ``f_lo`` to ``f_hi``."""
    return np.geomspace(f_lo, f_hi, rows + 1)


def log_freq_rows(power: np.ndarray, freqs: np.ndarray, rows: int, f_lo: float = 40.0,
                  f_hi: float = 20000.0) -> np.ndarray:
    """Power resampled onto ``rows`` log-spaced bands, lowest first: (frames, rows).

    A band holding bins takes their mean; a band narrower than one bin (the bottom octaves) takes the bin nearest its
    centre, so low notes are drawn rather than left as gaps."""
    edges = log_freq_edges(rows, f_lo, f_hi)
    out = np.empty((power.shape[0], rows))
    for r in range(rows):
        inside = (freqs >= edges[r]) & (freqs < edges[r + 1])
        if inside.any():
            out[:, r] = power[:, inside].mean(axis=1)
        else:
            out[:, r] = power[:, int(np.argmin(np.abs(freqs - np.sqrt(edges[r] * edges[r + 1]))))]
    return out


def centroid(power: np.ndarray, freqs: np.ndarray) -> np.ndarray:
    """Spectral centroid per frame in Hz: where the energy sits on average (0 for a silent frame)."""
    total = power.sum(axis=1)
    return np.where(total > _TINY, (power * freqs).sum(axis=1) / np.maximum(total, _TINY), 0.0)


def rolloff(power: np.ndarray, freqs: np.ndarray, fraction: float = 0.85) -> np.ndarray:
    """The frequency below which ``fraction`` of each frame's energy lies, in Hz: how bright or dull it is."""
    cumulative = np.cumsum(power, axis=1)
    return freqs[np.argmax(cumulative >= fraction * cumulative[:, -1:], axis=1)]


def flatness(power: np.ndarray) -> np.ndarray:
    """Spectral flatness per frame (geometric over arithmetic mean, DC left out): near 0 for a few pure partials,
    near 1 for white noise, and 0 for a silent frame so silence never reads as noise."""
    total = power[:, 1:].sum(axis=1)
    p = np.maximum(power[:, 1:], _TINY)
    return np.where(total > _TINY, np.exp(np.log(p).mean(axis=1)) / p.mean(axis=1), 0.0)


def third_octave_centres() -> np.ndarray:
    """The 31 base-10 third-octave centres from 20 Hz to 20 kHz (IEC 61260)."""
    return 1000.0 * 10.0 ** (np.arange(-17, 14) / 10.0)


def third_octave_levels(power: np.ndarray, freqs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """``(centres_hz, levels_db[frames, bands])``: the summed power in each third-octave band, in dB.

    A band with no bin in it (low bands at a short frame) is NaN, so a brick-wall check never reads a false drop;
    use a longer ``n_fft`` to resolve them."""
    centres = third_octave_centres()
    half = 10.0 ** (1.0 / 20.0)
    levels = np.full((power.shape[0], len(centres)), np.nan)
    for b, centre in enumerate(centres):
        inside = (freqs >= centre / half) & (freqs < centre * half)
        if inside.any():
            levels[:, b] = to_db(power[:, inside].sum(axis=1))
    return centres, levels


def band_share(power: np.ndarray, freqs: np.ndarray, lo: float, hi: float) -> float:
    """The fraction (0..1) of all energy above DC that lies in ``lo <= f < hi``: 0 for silence."""
    above_dc = freqs > 0
    total = power[:, above_dc].sum()
    inside = power[:, (freqs >= lo) & (freqs < hi) & above_dc].sum()
    return float(inside / total) if total > _TINY else 0.0


def chroma(power: np.ndarray, freqs: np.ndarray, f_lo: float = 27.5, f_hi: float = 5000.0) -> np.ndarray:
    """Energy per pitch class per frame, (frames, 12) with C first, each row summing to 1 (0 when silent).

    Each bin goes to the equal-tempered pitch class nearest it (A4 = 440 Hz), so a score's notes can be compared with
    what was heard bar by bar."""
    inside = (freqs >= f_lo) & (freqs <= f_hi)
    classes = np.round(69 + 12 * np.log2(freqs[inside] / 440.0)).astype(int) % 12
    out = np.zeros((power.shape[0], 12))
    for pc in range(12):
        out[:, pc] = power[:, inside][:, classes == pc].sum(axis=1)
    total = out.sum(axis=1, keepdims=True)
    return np.where(total > _TINY, out / np.maximum(total, _TINY), 0.0)


# -- events and pitch ------------------------------------------------------------------------------------------------

def _rise_time(signal: np.ndarray, rate: int, t0: float, t1: float) -> float:
    """The start of the 1 ms block between ``t0`` and ``t1`` whose level rises most over the block before it (before
    the stem starts is silence). Blocks sit on whole milliseconds of the stem, so a sound placed on a millisecond is
    reported exactly there."""
    block = max(1, rate // 1000)
    lo, hi = max(0, int(t0 * rate) // block - 1) * block, min(len(signal), int(t1 * rate) + block)
    count = (hi - lo) // block
    if count < 1:
        return t0
    levels = to_db((signal[lo:lo + count * block] ** 2).reshape(count, block).mean(axis=1))
    if lo == 0:
        levels, lo = np.concatenate([[DB_FLOOR], levels]), -block
    if len(levels) < 2:
        return t0
    return (lo + (int(np.argmax(np.diff(levels))) + 1) * block) / rate


def onsets(x: np.ndarray, rate: int, *, n_fft: int = 2048, hop: int = 480, ratio: float = 1.5,
           min_gap_s: float = 0.05) -> np.ndarray:
    """Onset times in seconds: spectral-flux peaks, each placed on the millisecond where the sound starts.

    Flux is the summed rise of log-compressed magnitude over every bin from 40 Hz to 20 kHz; summing many bins keeps
    steady noise flat, so rain or a room tone does not read as events. A frame is an onset when its flux is a local
    peak above ``ratio`` times the median flux within 100 ms either side, at least ``min_gap_s`` after the last. A
    frame hears a sound anywhere under its window, so each onset is then moved to the 1 ms block inside that window
    where the level rises most: a sync check needs the frame the sound starts on, not the middle of an analysis
    frame."""
    signal = mono(x)
    lead = n_fft // 2  # silence before the stem, so a sound on its first sample is a rise too
    power, freqs, times = stft_power(np.concatenate([np.zeros(lead), signal]), rate, n_fft, hop)
    times = times - lead / rate
    compressed = np.log1p(100.0 * np.sqrt(power[:, (freqs >= 40.0) & (freqs <= 20000.0)]))
    flux = np.concatenate([[0.0], np.maximum(np.diff(compressed, axis=0), 0.0).sum(axis=1)])
    if len(flux) < 3 or not flux.any():
        return np.zeros(0)
    k = max(1, int(round(0.1 * rate / hop)))
    local = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(flux, k, mode="edge"), 2 * k + 1), axis=1)
    threshold = np.maximum(ratio * local, 1e-3 * flux.max())
    peaks = [i for i in range(1, len(flux) - 1)
             if flux[i] > threshold[i] and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1]]
    half = n_fft / 2 / rate
    found: list[float] = []
    for i in peaks:
        t = _rise_time(signal, rate, max(0.0, times[i] - half), max(0.0, times[i] + half))
        if not found or t - found[-1] >= min_gap_s:
            found.append(t)
    return np.array(found)


def yin(x: np.ndarray, rate: int, *, frame: int = 2048, hop: int = 480, f_min: float = 60.0, f_max: float = 500.0,
        threshold: float = 0.15, min_db: float = -50.0) -> tuple[np.ndarray, np.ndarray]:
    """Fundamental frequency per frame by YIN (de Cheveigne and Kawahara 2002): ``(times_s, f0_hz)``.

    ``f0_hz`` is NaN where the frame is unvoiced or quieter than ``min_db``. Good for one voice; a chord has no single
    F0 (``peak_cents`` measures notes in a chord)."""
    signal = mono(x)
    tau_max = min(int(rate / f_min), frame // 2)
    tau_min = max(2, int(rate / f_max))
    width = frame - tau_max
    starts = np.arange(0, max(1, len(signal) - frame + 1), hop)
    times = (starts + frame / 2) / rate
    f0 = np.full(len(starts), np.nan)
    for n, s in enumerate(starts):
        chunk = signal[s:s + frame]
        if len(chunk) < frame or 10 * np.log10(np.mean(chunk ** 2) + _TINY) < min_db:
            continue
        head = chunk[:width]
        correlation = np.correlate(chunk[:width + tau_max], head, mode="valid")[:tau_max + 1]
        energy = np.concatenate([[0.0], np.cumsum(chunk ** 2)])
        shifted = energy[np.arange(tau_max + 1) + width] - energy[np.arange(tau_max + 1)]
        diff = shifted + energy[width] - 2.0 * correlation
        normalised = np.ones_like(diff)
        running = np.cumsum(diff[1:])
        normalised[1:] = diff[1:] * np.arange(1, tau_max + 1) / np.maximum(running, _TINY)
        below = np.nonzero(normalised[tau_min:tau_max] < threshold)[0]
        if not len(below):
            continue
        tau = tau_min + int(below[0])
        while tau + 1 < tau_max and normalised[tau + 1] < normalised[tau]:
            tau += 1
        a, b, c = normalised[tau - 1], normalised[tau], normalised[tau + 1]
        bend = a - 2 * b + c
        f0[n] = rate / (tau + (0.5 * (a - c) / bend if bend > _TINY else 0.0))
    return times, f0


def peak_cents(x: np.ndarray, rate: int, t: float, f_expected: float, *, n_fft: int = 8192,
               search_cents: float = 100.0) -> float | None:
    """How far, in cents, the strongest spectral peak near ``f_expected`` at time ``t`` sits from it.

    An 8,192-point Hann FFT centred on ``t``, searched within ``search_cents`` of the expected pitch, with a parabolic
    fit on the log magnitude for sub-bin accuracy. This measures one note inside a chord, which YIN cannot. ``None``
    when nothing sounds there."""
    signal = mono(x)
    centre = int(round(t * rate))
    chunk = np.zeros(n_fft)
    lo, hi = centre - n_fft // 2, centre + n_fft // 2
    part = signal[max(0, lo):max(0, min(len(signal), hi))]
    chunk[max(0, -lo):max(0, -lo) + len(part)] = part
    magnitude = np.abs(np.fft.rfft(chunk * np.hanning(n_fft)))
    freqs = np.fft.rfftfreq(n_fft, 1.0 / rate)
    ratio = 2.0 ** (search_cents / 1200.0)
    inside = np.nonzero((freqs >= f_expected / ratio) & (freqs <= f_expected * ratio))[0]
    if not len(inside) or magnitude[inside].max() <= _TINY:
        return None
    k = int(inside[np.argmax(magnitude[inside])])
    if 0 < k < len(magnitude) - 1:
        a, b, c = np.log(np.maximum(magnitude[k - 1:k + 2], _TINY))
        bend = a - 2 * b + c
        offset = 0.5 * (a - c) / bend if bend < 0 else 0.0
    else:
        offset = 0.0
    return float(1200.0 * np.log2((k + offset) * rate / n_fft / f_expected))


# -- levels and stereo -----------------------------------------------------------------------------------------------

def rms_db_blocks(x: np.ndarray, block: int) -> np.ndarray:
    """RMS level in dBFS of each whole ``block`` of samples over all channels (a partial last block is dropped)."""
    frames = np.asarray(x, dtype=np.float64)
    frames = frames[:, None] if frames.ndim == 1 else frames
    count = len(frames) // block
    if count == 0:
        return np.zeros(0)
    squares = (frames[:count * block] ** 2).reshape(count, block, -1).mean(axis=(1, 2))
    return to_db(squares)


def lr_correlation(x: np.ndarray, block: int | None = None) -> np.ndarray:
    """Pearson correlation of left and right, one value per ``block`` samples (one value for the whole file when
    ``block`` is None). +1 is mono, 0 unrelated, -1 antiphase and lost on a mono fold-down. A block where either
    channel is constant reads 1.0: nothing there can cancel. Mono input reads 1.0."""
    frames = np.asarray(x, dtype=np.float64)
    size = min(len(frames), block or len(frames)) or 1
    count = max(1, len(frames) // size)
    if frames.ndim == 1 or frames.shape[1] < 2 or len(frames) == 0:
        return np.ones(count)
    pairs = frames[:count * size, :2].reshape(count, size, 2)
    centred = pairs - pairs.mean(axis=1, keepdims=True)
    left, right = centred[:, :, 0], centred[:, :, 1]
    spread = np.sqrt((left ** 2).sum(axis=1) * (right ** 2).sum(axis=1))
    return np.where(spread > _TINY, (left * right).sum(axis=1) / np.maximum(spread, _TINY), 1.0)
