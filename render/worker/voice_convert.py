"""Audio-to-audio voice identity conversion with OpenVoice V2's tone colour converter (MIT), on CPU.

One call takes two WAV files from the working folder: ``source``, an isolated performance (one voice, no music), and
``target``, a cleared reference recording of the voice to convert to. It extracts a speaker embedding (the "tone
colour", 256 numbers) from each with the model's own reference encoder, converts the source to the target's
embedding, and writes five separately editable files under ``out/``:

- ``out/converted.wav``: the converted take, mono, 24-bit PCM, at the source's sample rate and exactly the source's
  sample count (see "Length policy");
- ``out/source_se.json`` and ``out/target_se.json``: the two embeddings, so a caller can reuse or inspect them;
- ``out/timing.json``: whether the take still lines up with the source: the global lag between their loudness
  envelopes in samples, a lag for each stretch of speech, and the pauses of each matched to the other's;
- ``out/report.json``: what ran (options, model pins, library versions), each input's and output's sha256, the length
  arithmetic, a weak identity measure and the timing verdict. Timings and peak memory differ from run to run, so
  ``run`` returns them (``VOLATILE``) but leaves them out of the file.

Entry points: ``run(spec, workdir) -> dict`` (``spec`` is ``tool_run.py``'s ``{params, inputs, room}``; ``params`` are
``source``, ``target``, ``tau`` and ``seed``, checked by ``validate_spec``; an optional top-level ``model_dir`` names
the folder holding ``checkpoint.pth`` and ``config.json``), and ``main()`` for ``python voice_convert.py <spec.json>
[workdir]``. ``python voice_convert.py compare <a.json> <b.json>`` compares two ``audio.transcribe`` transcripts
(``compare_transcripts``).

**Imports.** This module imports only the standard library at the top, so a contract test can load it anywhere;
numpy is imported by the functions that process audio, and torch only by ``load_model`` (through ``openvoice_lite``,
the vendored model code beside this file). The pure parts (spec checks, length arithmetic, checkpoint pins, lag
estimation, pauses, transcript comparison) are plain Python on lists.

**Length policy.** The converter works at 22,050 Hz. The source is resampled to 22,050 Hz (``resampled_length``
samples), converted, and resampled back to its own rate. The model's spectrogram has ``n // 256`` frames for ``n``
samples, and its decoder makes 256 samples a frame, so it returns up to 255 samples fewer than it was given; those
are padded with zeros at the end before resampling back, and the result is trimmed or zero-padded at the end to the
source's exact sample count. ``round_trip_plan`` is that arithmetic, and the report states each number. Nothing is
time-stretched: a sample of the take sits at the same time as the source's.

**Channels.** The converter is mono. A multi-channel source is averaged to mono before conversion and the take is
mono; a caller who needs the original layout places the mono take back into it.

**Resampling.** No librosa (upstream's ``librosa.load(sr=22050)`` uses soxr): ``resample`` is a Hann-windowed sinc
polyphase filter in numpy (16 zero crossings, roll-off 0.99, the same design as torchaudio's default
``sinc_interp_hann``), written here. Output length is ``ceil(n * new / old)`` with the rates reduced by their gcd.

**Speaker embedding.** Upstream's ``se_extractor.get_se`` finds speech with Silero VAD, joins it, cuts it into
about 10 s pieces and averages the reference encoder's vector over them. Here an energy detector on a 1 ms loudness
envelope (``speech_segments``) stands in for Silero VAD; the joining, the 10 s pieces and the average are upstream's.

**Watermark.** Upstream adds a WavMark watermark after conversion when ``enable_watermark`` is on (the default). This
module never loads or applies it: no watermark is in the take. Say so to anyone who expects one.

**Randomness.** The converter draws one Gaussian sample (the posterior latent, scaled by ``tau``); it is drawn from
``torch.Generator().manual_seed(seed)``, and torch runs ``TORCH_THREADS`` threads on every machine, so the same inputs,
options and seed gave the same take on the machine where that was checked (16 vCPU, run twice). Repeatability across
different CPUs or torch builds has not been checked.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import math
import operator
import os
import struct
import sys
import time
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

#: The pinned OpenVoice V2 converter: Hugging Face myshell-ai/OpenVoiceV2 at revision
#: fd981100305a0e4291f93a9ad169c6d9f7bed54a, MIT. Both files are checked before torch reads either.
CHECKPOINT_URL = ("https://huggingface.co/myshell-ai/OpenVoiceV2/resolve/fd981100305a0e4291f93a9ad169c6d9f7bed54a/"
                  "converter/checkpoint.pth")
CHECKPOINT_SHA256 = "9652c27e92b6b2a91632590ac9962ef7ae2b712e5c5b7f4c34ec55ee2b37ab9e"
CHECKPOINT_BYTES = 131_320_490
CONFIG_URL = ("https://huggingface.co/myshell-ai/OpenVoiceV2/resolve/fd981100305a0e4291f93a9ad169c6d9f7bed54a/"
              "converter/config.json")
CONFIG_SHA256 = "9dfff60350b8c63f2c664efd92a61b2516efb22671466960f0e5dfebd881fa47"
CONFIG_BYTES = 838
#: Where the image installs the two files (``<models>/openvoice-v2-converter/``), unless the spec names another folder.
DEFAULT_MODEL_DIR = "/opt/tools/models/openvoice-v2-converter"
MODEL_DIR_ENV = "RENDER_OPENVOICE_DIR"

#: The converter's sample rate and its samples a spectrogram frame (config.json data.sampling_rate, hop_length).
MODEL_RATE = 22_050
MODEL_HOP = 256
#: Upstream's default tau (how much of the posterior's spread is sampled) and the accepted range.
TAU_DEFAULT, TAU_MIN, TAU_MAX = 0.3, 0.0, 1.0
SEED_MAX = 2 ** 31 - 1
#: The longest source taken in one call, in seconds: the decoder holds the whole take in memory (a 45 s take
#: peaked at 1.5 GiB; the call's notes carry each run's run_peak_rss_mib).
MAX_SOURCE_S = 300.0
#: The least detected speech a target reference needs, in seconds; upstream asks for one 10 s piece or more.
MIN_TARGET_SPEECH_S = 3.0
#: The shortest source taken: the speaker encoder needs one stretch of at least MODEL_HOP * 64 samples at MODEL_RATE
#: (16,384 at 22,050 Hz, about 0.743 s) of detected speech (``speaker_embedding``), so a shorter source cannot pass.
MIN_SOURCE_S = 0.75
#: Upstream's se_extractor piece length.
SE_PIECE_S = 10.0
#: The lag the take may have against the source and still sit in the same video frame, at this frame rate.
FRAME_RATE = 24
#: The loudness envelope's window; its hop is 1 ms (``envelope_hop``).
ENVELOPE_WINDOW_S = 0.010
#: A gap in speech at least this long is a pause.
MIN_PAUSE_S = 0.20
MIN_SPEECH_S = 0.08
#: How far apart a source pause and a take pause may sit and still be the same pause, in seconds.
PAUSE_MATCH_S = 0.25
PARAMS = ("source", "target", "consent", "tau", "seed")
#: The sample rates a source or target may have. The resampler's filter table is (reduced new rate) x (reduced old
#: rate + taps) numbers, so a rate sharing no factor with 22,050 Hz (44,101 Hz, say) would need gigabytes; every
#: rate here reduces against 22,050 Hz to a table under a megabyte. Convert any other rate with audio.process.
RATES = (8000, 11025, 16000, 22050, 24000, 32000, 44100, 48000, 88200, 96000)
#: The largest resampler table ``resample`` builds, in numbers (old x new after the gcd): a guard beside ``RATES``.
MAX_KERNEL_CELLS = 1_000_000
#: torch's thread count, fixed so a take does not depend on the machine's core count (a reduction split across a
#: different number of threads can round differently). 16 is the hosted worker's vCPU count, where repeatability was
#: checked; a smaller machine runs the same 16 threads, only slower.
TORCH_THREADS = 16
#: Keys of the report that change from run to run (clock, memory, a model already loaded): the verb hands them to
#: the call's notes, and ``out/report.json`` never holds them.
VOLATILE = ("seconds_per_input_second", "peak_rss_mib", "timings_s", "warm")


class VoiceRefusal(ValueError):
    """A call this module will not run, with a code: ``BAD_SPEC``, ``BAD_INPUT`` or ``BAD_MODEL``."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(reason)
        self.code = code


# -- the spec ----------------------------------------------------------------------------------------------------------

def _input_name(value: Any, key: str) -> str:
    if not isinstance(value, str) or not value or len(value) > 200:
        raise VoiceRefusal("BAD_SPEC", f"params.{key} names one input file")
    parts = value.split("/")
    if value.startswith(("/", "-")) or "\\" in value or any(p in ("", ".", "..") for p in parts):
        raise VoiceRefusal("BAD_SPEC", f"params.{key} is a relative path inside the working folder")
    if not value.lower().endswith(".wav"):
        raise VoiceRefusal("BAD_SPEC", f"params.{key} is a .wav file (convert other audio with audio.process first)")
    return value


def validate_spec(spec: Any) -> dict[str, Any]:
    """The call's options from ``spec`` (``{params, inputs?, ...}``), or ``VoiceRefusal("BAD_SPEC")`` naming the
    first problem: ``source`` and ``target`` are relative ``.wav`` names (among ``inputs`` when it is given), ``tau`` a
    number from 0 to 1 (default 0.3), ``seed`` an integer from 0 to 2**31 - 1 (default 0); no other key."""
    if not isinstance(spec, Mapping) or not isinstance(spec.get("params"), Mapping):
        raise VoiceRefusal("BAD_SPEC", "the spec is a JSON object with a params object")
    p = spec["params"]
    unknown = sorted(set(p) - set(PARAMS))
    if unknown:
        raise VoiceRefusal("BAD_SPEC", f"unknown params: {', '.join(map(str, unknown))} (accepted: {', '.join(PARAMS)})")
    for key in ("source", "target"):
        if key not in p:
            raise VoiceRefusal("BAD_SPEC", f"params.{key} is required")
    source, target = _input_name(p["source"], "source"), _input_name(p["target"], "target")
    inputs = spec.get("inputs")
    if inputs is not None:
        if not isinstance(inputs, list) or not all(isinstance(n, str) for n in inputs):
            raise VoiceRefusal("BAD_SPEC", "inputs lists the call's input names")
        for key, name in (("source", source), ("target", target)):
            if name not in inputs:
                raise VoiceRefusal("BAD_SPEC", f"params.{key} {name!r} is not one of the call's inputs")
    tau = p.get("tau", TAU_DEFAULT)
    if isinstance(tau, bool) or not isinstance(tau, (int, float)) or not math.isfinite(tau) \
            or not TAU_MIN <= tau <= TAU_MAX:
        raise VoiceRefusal("BAD_SPEC", f"params.tau is a number from {TAU_MIN} to {TAU_MAX}")
    seed = p.get("seed", 0)
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= SEED_MAX:
        raise VoiceRefusal("BAD_SPEC", f"params.seed is an integer from 0 to {SEED_MAX}")
    return {"source": source, "target": target, "tau": float(tau), "seed": seed}


# -- the model's pinned files -------------------------------------------------------------------------------------------

def sha256_file(path: Path) -> tuple[str, int]:
    digest, size = hashlib.sha256(), 0
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def verify_pinned(path: Path, sha256: str, size: int, what: str) -> str:
    """``path``'s sha256 when it is the pinned file, else ``VoiceRefusal("BAD_MODEL")``. The size is checked first,
    so a wrong file is refused before it is read; torch never opens a file that fails here."""
    path = Path(path)
    if not path.is_file():
        raise VoiceRefusal("BAD_MODEL", f"the {what} is not at {path.name} in the model folder")
    got_size = path.stat().st_size
    if got_size != size:
        raise VoiceRefusal("BAD_MODEL", f"the {what} is {got_size} bytes; the pinned file is {size}")
    got, _ = sha256_file(path)
    if got != sha256:
        raise VoiceRefusal("BAD_MODEL", f"the {what}'s sha256 is {got[:12]}...; the pinned file's is {sha256[:12]}...")
    return got


# -- length arithmetic ----------------------------------------------------------------------------------------------------

def reduced_rates(old: int, new: int) -> tuple[int, int]:
    """``(old, new)`` divided by their gcd: 48,000 to 22,050 is 320 to 147."""
    if old <= 0 or new <= 0:
        raise VoiceRefusal("BAD_INPUT", "sample rates are positive")
    g = math.gcd(old, new)
    return old // g, new // g


def resampled_length(n: int, old: int, new: int) -> int:
    """Samples ``resample`` returns for ``n`` samples from ``old`` Hz to ``new`` Hz: ``ceil(n * new / old)``."""
    o, w = reduced_rates(old, new)
    return (n * w + o - 1) // o


def round_trip_plan(n: int, rate: int) -> dict[str, int]:
    """Every length on the way from an ``n``-sample source at ``rate`` to the take: at the model's rate, what the
    model returns (``frames * 256``), the zeros padded after it, the length back at ``rate``, and the trim (positive)
    or pad (negative) that makes it exactly ``n``."""
    at_model = resampled_length(n, rate, MODEL_RATE)
    frames = at_model // MODEL_HOP
    model_out = frames * MODEL_HOP
    back = resampled_length(at_model, MODEL_RATE, rate)
    return {"source_samples": n, "model_rate_samples": at_model, "model_frames": frames,
            "model_output_samples": model_out, "model_pad_samples": at_model - model_out,
            "back_samples": back, "fit_trim_samples": back - n, "take_samples": n}


# -- lag, speech and pauses (plain Python on envelope lists) --------------------------------------------------------------

def decimate(values: Sequence[float], k: int) -> list[float]:
    """The mean of each run of ``k`` values (the last run may be shorter)."""
    return [sum(values[i:i + k]) / len(values[i:i + k]) for i in range(0, len(values), k)]


def _pearson(a: Sequence[float], b: Sequence[float], lag: int, start: int, end: int) -> float | None:
    """The correlation of ``a[i]`` with ``b[i + lag]`` over ``start <= i < end``, both in range; None if under 8."""
    lo, hi = max(start, -lag, 0), min(end, len(a), len(b) - lag)
    n = hi - lo
    if n < 8:
        return None
    xs, ys = a[lo:hi], b[lo + lag:hi + lag]
    sx, sy = sum(xs), sum(ys)
    sxx, syy, sxy = sum(map(operator.mul, xs, xs)), sum(map(operator.mul, ys, ys)), sum(map(operator.mul, xs, ys))
    vx, vy = n * sxx - sx * sx, n * syy - sy * sy
    if vx <= 0 or vy <= 0:
        return None
    return (n * sxy - sx * sy) / math.sqrt(vx * vy)


def best_lag(a: Sequence[float], b: Sequence[float], lags: Iterable[int], start: int = 0,
             end: int | None = None) -> dict[str, Any]:
    """The lag (in envelope frames) at which ``b`` best matches ``a``: positive when ``b`` is late. Each candidate is
    scored by correlation over ``a[start:end]``; the best one is refined to a fraction of a frame by a parabola through
    it and its neighbours. Returns ``{lag, lag_frames, score}`` (``lag`` the float, ``lag_frames`` the integer), or
    ``{lag: None, ...}`` when nothing overlapped."""
    a, b = list(a), list(b)
    end = len(a) if end is None else end
    scores = {lag: _pearson(a, b, lag, start, end) for lag in lags}
    scores = {lag: s for lag, s in scores.items() if s is not None}
    if not scores:
        return {"lag": None, "lag_frames": None, "score": None}
    top = max(scores, key=lambda lag: (scores[lag], -abs(lag)))
    left, mid, right = scores.get(top - 1), scores[top], scores.get(top + 1)
    shift = 0.0
    if left is not None and right is not None:
        curve = left - 2 * mid + right
        if curve < 0:
            shift = max(-0.5, min(0.5, 0.5 * (left - right) / curve))
    return {"lag": top + shift, "lag_frames": top, "score": round(mid, 4)}


def _percentile(values: Sequence[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, int(round(q * (len(ordered) - 1)))))]


def speech_segments(env_db: Sequence[float], hop_s: float, min_pause_s: float = MIN_PAUSE_S,
                    min_speech_s: float = MIN_SPEECH_S) -> list[tuple[float, float]]:
    """``[(start_s, end_s)]`` of speech in a loudness envelope (dB a frame, ``hop_s`` apart): frames above a threshold
    40 % of the way from the 10th to the 90th percentile, gaps shorter than ``min_pause_s`` closed, bursts shorter
    than ``min_speech_s`` dropped. An energy detector: it hears breaths and room noise loud enough as speech."""
    if not env_db:
        return []
    low, high = _percentile(env_db, 0.10), _percentile(env_db, 0.90)
    if high - low < 6.0:   # no contrast: one long sound or silence; call it all speech if loud, none if not
        return [(0.0, len(env_db) * hop_s)] if high > -60 else []
    threshold = low + 0.4 * (high - low)
    runs, start = [], None
    for i, value in enumerate(env_db):
        if value >= threshold and start is None:
            start = i
        elif value < threshold and start is not None:
            runs.append([start, i])
            start = None
    if start is not None:
        runs.append([start, len(env_db)])
    merged: list[list[int]] = []
    for run_ in runs:
        if merged and (run_[0] - merged[-1][1]) * hop_s < min_pause_s:
            merged[-1][1] = run_[1]
        else:
            merged.append(run_)
    return [(s * hop_s, e * hop_s) for s, e in merged if (e - s) * hop_s >= min_speech_s]


def pauses(segments: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
    """The gaps between consecutive speech segments (leading and trailing silence is not a pause)."""
    return [(segments[i][1], segments[i + 1][0]) for i in range(len(segments) - 1)]


def match_pauses(source: Sequence[tuple[float, float]], take: Sequence[tuple[float, float]],
                 within_s: float = PAUSE_MATCH_S) -> dict[str, Any]:
    """Each source pause paired with the take pause whose middle is nearest, if within ``within_s``: the start and
    end differences in seconds (take minus source), and the pauses of either side left unpaired."""
    rows, used = [], set()
    for s0, s1 in source:
        mid = (s0 + s1) / 2
        best = min((k for k in range(len(take)) if k not in used), default=None,
                   key=lambda k: abs((take[k][0] + take[k][1]) / 2 - mid))
        if best is not None and abs((take[best][0] + take[best][1]) / 2 - mid) <= within_s:
            used.add(best)
            t0, t1 = take[best]
            rows.append({"source": [round(s0, 3), round(s1, 3)], "take": [round(t0, 3), round(t1, 3)],
                         "start_delta_s": round(t0 - s0, 3), "end_delta_s": round(t1 - s1, 3)})
        else:
            rows.append({"source": [round(s0, 3), round(s1, 3)], "take": None})
    paired = [r for r in rows if r["take"] is not None]
    deltas = [abs(d) for r in paired for d in (r["start_delta_s"], r["end_delta_s"])]
    return {"source_pauses": len(source), "take_pauses": len(take), "paired": len(paired),
            "unpaired_source": len(source) - len(paired), "unpaired_take": len(take) - len(used),
            "max_abs_delta_s": round(max(deltas), 3) if deltas else None,
            "median_abs_delta_s": round(_percentile(deltas, 0.5), 3) if deltas else None, "pauses": rows}


def timing_report(source_db: Sequence[float], take_db: Sequence[float], hop: int, rate: int) -> dict[str, Any]:
    """The take against the source from their 1 ms loudness envelopes (dB, ``hop`` samples a frame at ``rate``).

    Global lag: the best of +-0.5 s at 10 ms frames, then refined at 1 ms frames (+-15 around it) with a parabola,
    in samples at ``rate``. Per segment: each source speech segment of 0.3 s or more, its best lag within +-100 ms at
    5 ms frames. Pauses: each side's own speech detector, paired by ``match_pauses``. ``within_frame`` is whether
    the global lag is within one video frame at ``FRAME_RATE`` (2,000 samples at 48 kHz)."""
    floor = max(max(source_db, default=-120.0), max(take_db, default=-120.0)) - 60.0
    a = [max(v, floor) for v in source_db]
    b = [max(v, floor) for v in take_db]
    coarse = best_lag(decimate(a, 10), decimate(b, 10), range(-50, 51))
    if coarse["lag_frames"] is None:
        raise VoiceRefusal("BAD_INPUT", "the take and the source are too short to compare")
    centre = coarse["lag_frames"] * 10
    fine = best_lag(a, b, range(centre - 15, centre + 16))
    lag_samples = int(round(fine["lag"] * hop))
    hop_s = hop / rate
    source_speech, take_speech = speech_segments(a, hop_s), speech_segments(b, hop_s)
    a5, b5 = decimate(a, 5), decimate(b, 5)
    rows = []
    for s0, s1 in source_speech:
        if s1 - s0 < 0.3:
            continue
        found = best_lag(a5, b5, range(-20, 21), int(s0 / (5 * hop_s)), int(s1 / (5 * hop_s)))
        if found["lag"] is None:
            continue
        rows.append({"start_s": round(s0, 3), "end_s": round(s1, 3), "lag_samples": int(round(found["lag"] * 5 * hop)),
                     "score": found["score"]})
    frame = rate // FRAME_RATE
    seg_lags = [abs(r["lag_samples"]) for r in rows]
    return {"rate": rate, "envelope_hop_samples": hop, "frame_samples": frame,
            "global_lag_samples": lag_samples, "global_score": fine["score"],
            "within_frame": abs(lag_samples) <= frame,
            "segments": rows, "segments_within_frame": sum(1 for v in seg_lags if v <= frame),
            "max_abs_segment_lag_samples": max(seg_lags) if seg_lags else None,
            "median_abs_segment_lag_samples": _percentile(seg_lags, 0.5) if seg_lags else None,
            "source_speech_s": round(sum(e - s for s, e in source_speech), 3),
            "take_speech_s": round(sum(e - s for s, e in take_speech), 3),
            "pauses": match_pauses(pauses(source_speech), pauses(take_speech))}


# -- transcripts ----------------------------------------------------------------------------------------------------------

def _norm_word(word: str) -> str:
    kept = "".join(ch for ch in word.lower() if ch.isalnum() or ch == "'")
    return kept.strip("'")


def edit_distance(a: Sequence[str], b: Sequence[str]) -> int:
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def compare_transcripts(source: Mapping[str, Any], take: Mapping[str, Any]) -> dict[str, Any]:
    """Two ``audio.transcribe`` transcripts (``{words: [{word, start, end}]}``) compared word for word: the word error
    rate of the take against the source (lower-cased, punctuation removed), and for each word the two share in order
    (difflib's longest matching runs) the difference of its start time in seconds, take minus source."""
    def words(doc: Mapping[str, Any]) -> list[dict]:
        rows = []
        for w in doc.get("words") or []:
            text = _norm_word(str(w.get("word", "")))
            if text:
                rows.append({"w": text, "start": float(w.get("start", 0)), "end": float(w.get("end", 0))})
        return rows

    a, b = words(source), words(take)
    sa, sb = [w["w"] for w in a], [w["w"] for w in b]
    matcher = difflib.SequenceMatcher(a=sa, b=sb, autojunk=False)
    deltas = []
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            deltas.append(b[block.b + k]["start"] - a[block.a + k]["start"])
    absd = [abs(d) for d in deltas]
    return {"source_words": len(sa), "take_words": len(sb), "matched_words": len(deltas),
            "word_error_rate": round(edit_distance(sa, sb) / len(sa), 4) if sa else None,
            "sequence_ratio": round(matcher.ratio(), 4),
            "median_abs_start_delta_s": round(_percentile(absd, 0.5), 3) if absd else None,
            "max_abs_start_delta_s": round(max(absd), 3) if absd else None,
            "mean_start_delta_s": round(sum(deltas) / len(deltas), 3) if deltas else None,
            "differences": [{"op": tag, "source": sa[i1:i2], "take": sb[j1:j2]}
                            for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"][:50]}


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(map(operator.mul, a, b))
    na, nb = math.sqrt(sum(map(operator.mul, a, a))), math.sqrt(sum(map(operator.mul, b, b)))
    return dot / (na * nb) if na and nb else 0.0


# -- WAV in and out (numpy) -------------------------------------------------------------------------------------------------

def read_wav(path: Path):
    """``(samples [n, channels] float32 in [-1, 1], rate, info)`` from a RIFF WAVE file: PCM 16, 24 or 32 bit or IEEE
    float 32 or 64 bit, plain or WAVE_FORMAT_EXTENSIBLE, at one of ``RATES``. Anything else is refused ``BAD_INPUT``,
    by header checks that need only the standard library (numpy is imported after them)."""
    data = Path(path).read_bytes()
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise VoiceRefusal("BAD_INPUT", f"{Path(path).name} is not a RIFF WAVE file")
    fmt, body, pos = None, None, 12
    while pos + 8 <= len(data):
        cid, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        chunk = data[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            fmt = chunk
        elif cid == b"data":
            body = chunk
        pos += 8 + size + (size & 1)
    if fmt is None or body is None or len(fmt) < 16:
        raise VoiceRefusal("BAD_INPUT", f"{Path(path).name} has no fmt or data chunk")
    tag, channels, rate, _, align, bits = struct.unpack("<HHIIHH", fmt[:16])
    if tag == 0xFFFE and len(fmt) >= 26:
        tag = struct.unpack("<H", fmt[24:26])[0]   # the sub-format GUID starts with the plain format tag
    if bits not in (16, 24, 32, 64):
        raise VoiceRefusal("BAD_INPUT", f"{Path(path).name}: {bits}-bit samples are not read (PCM 16/24/32 or float 32/64)")
    if rate not in RATES:
        raise VoiceRefusal("BAD_INPUT", f"{Path(path).name} is at {rate} Hz; this op reads "
                                        f"{', '.join(map(str, RATES))} Hz (convert it with audio.process first)")
    if channels < 1 or align != channels * bits // 8:
        raise VoiceRefusal("BAD_INPUT", f"{Path(path).name}: {channels} channels at {rate} Hz is not readable")
    import numpy as np  # noqa: PLC0415 - the module imports only the standard library at the top

    usable = len(body) - len(body) % align
    raw = body[:usable]
    if tag == 1 and bits == 16:
        x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768.0
    elif tag == 1 and bits == 24:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = (np.where(v >= 1 << 23, v - (1 << 24), v)).astype(np.float32) / float(1 << 23)
    elif tag == 1 and bits == 32:
        x = (np.frombuffer(raw, "<i4").astype(np.float64) / 2147483648.0).astype(np.float32)
    elif tag == 3 and bits in (32, 64):
        x = np.frombuffer(raw, "<f4" if bits == 32 else "<f8").astype(np.float32)
    else:
        raise VoiceRefusal("BAD_INPUT", f"{Path(path).name}: format {tag} at {bits} bits is not read "
                                        "(PCM 16/24/32 or float 32/64)")
    x = x.reshape(-1, channels)
    return x, rate, {"channels": channels, "rate": rate, "bits": bits, "format": "float" if tag == 3 else "pcm",
                     "samples": int(x.shape[0])}


def write_wav_pcm24(path: Path, mono, rate: int) -> None:
    """``mono`` (floats, clipped to [-1, 1]) as a mono 24-bit PCM WAV at ``rate``."""
    import numpy as np  # noqa: PLC0415

    v = np.clip(np.round(np.asarray(mono, np.float64) * 8388607.0), -8388608, 8388607).astype(np.int32)
    b = np.empty((v.size, 3), np.uint8)
    b[:, 0], b[:, 1], b[:, 2] = v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF
    payload = b.tobytes()
    header = (b"RIFF" + struct.pack("<I", 36 + len(payload)) + b"WAVE" + b"fmt "
              + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 3, 3, 24) + b"data" + struct.pack("<I", len(payload)))
    Path(path).write_bytes(header + payload + (b"\0" if len(payload) & 1 else b""))


# -- resampling and envelopes (numpy) ---------------------------------------------------------------------------------------

def _sinc_kernels(old: int, new: int, zeros: int = 16, rolloff: float = 0.99):
    """``(kernels [new, taps], width)``: one Hann-windowed sinc low-pass per output phase, for reduced rates."""
    import numpy as np  # noqa: PLC0415

    base = min(old, new) * rolloff
    width = int(math.ceil(zeros * old / base))
    idx = np.arange(-width, width + old, dtype=np.float64) / old
    t = (np.arange(0, -new, -1, dtype=np.float64)[:, None] / new + idx[None, :]) * base
    t = np.clip(t, -zeros, zeros)
    window = np.cos(t * math.pi / zeros / 2) ** 2
    t = t * math.pi
    with np.errstate(divide="ignore", invalid="ignore"):
        sinc = np.where(t == 0, 1.0, np.sin(t) / np.where(t == 0, 1.0, t))
    return sinc * window * (base / old), width


def resample(x, old: int, new: int):
    """``x`` (1-D floats) from ``old`` Hz to ``new`` Hz, ``resampled_length`` samples long, float32."""
    o, w = reduced_rates(old, new)
    if o * w > MAX_KERNEL_CELLS:   # checked before numpy builds anything
        raise VoiceRefusal("BAD_INPUT", f"resampling {old} Hz to {new} Hz needs a {o} x {w} filter table; use one of "
                                        f"{', '.join(map(str, RATES))} Hz")
    import numpy as np  # noqa: PLC0415

    x = np.asarray(x, np.float64)
    want = resampled_length(x.size, old, new)
    if o == w:
        return x.astype(np.float32)
    kernels, width = _sinc_kernels(o, w)
    padded = np.concatenate([np.zeros(width), x, np.zeros(width + o)])
    taps = kernels.shape[1]
    frames = (padded.size - taps) // o + 1
    out = np.empty((frames, w), np.float64)
    step = 8192   # frames a block, so a long take never builds one huge [frames, taps] matrix
    view = np.lib.stride_tricks.sliding_window_view(padded, taps)
    for f0 in range(0, frames, step):
        f1 = min(frames, f0 + step)
        out[f0:f1] = view[f0 * o:(f1 - 1) * o + 1:o] @ kernels.T
    return out.reshape(-1)[:want].astype(np.float32)


def fit_length(x, n: int):
    """``x`` trimmed at the end, or zero-padded at the end, to exactly ``n`` samples."""
    import numpy as np  # noqa: PLC0415

    x = np.asarray(x, np.float32)
    return x[:n] if x.size >= n else np.concatenate([x, np.zeros(n - x.size, np.float32)])


def envelope_hop(rate: int) -> int:
    """Samples between envelope frames: 1 ms, rounded down (48 at 48 kHz, 22 at 22.05 kHz)."""
    return max(1, rate // 1000)


def envelope_db(x, rate: int) -> list[float]:
    """The loudness envelope of mono ``x``: mean power over a 10 ms window centred every ``envelope_hop`` samples, in
    dB (``10 log10``, floored at -120)."""
    import numpy as np  # noqa: PLC0415

    x = np.asarray(x, np.float64)
    hop, half = envelope_hop(rate), max(1, int(round(ENVELOPE_WINDOW_S * rate / 2)))
    csum = np.concatenate([[0.0], np.cumsum(x * x)])
    centres = np.arange(0, x.size, hop)
    lo, hi = np.clip(centres - half, 0, x.size), np.clip(centres + half, 0, x.size)
    power = (csum[hi] - csum[lo]) / np.maximum(hi - lo, 1)
    return (10 * np.log10(power + 1e-12)).clip(-120).tolist()


# -- the model (torch) -------------------------------------------------------------------------------------------------------

#: The loaded converter, by model folder: kept for the life of the process (a session's every call).
_LOADED: dict[str, Any] = {}


def _lite():
    """The vendored package beside this file, as a submodule when this module was imported from its package, else
    from this file's folder (``tool_run.py`` and the script entry run with ``-I``, which puts no folder on the path)."""
    if __package__:
        from . import openvoice_lite  # noqa: PLC0415
        return openvoice_lite
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import openvoice_lite  # noqa: PLC0415
    return openvoice_lite


def load_model(model_dir: Path) -> dict[str, Any]:
    """``{model, config, torch, checkpoint_sha256, missing, unexpected, load_s}``: the pinned converter, checked by
    sha256 before torch reads it, its weight-normed layers folded, loaded strictly on CPU with every core. The
    checkpoint is read with ``weights_only=True`` (tensors and plain containers only, no pickled code)."""
    key = str(Path(model_dir).resolve())
    if key in _LOADED:
        return {**_LOADED[key], "cached": True}
    start = time.monotonic()
    model_dir = Path(model_dir)
    config_sha = verify_pinned(model_dir / "config.json", CONFIG_SHA256, CONFIG_BYTES, "config.json")
    checkpoint_sha = verify_pinned(model_dir / "checkpoint.pth", CHECKPOINT_SHA256, CHECKPOINT_BYTES, "checkpoint")
    config = json.loads((model_dir / "config.json").read_text())
    import torch  # noqa: PLC0415 - the ml interpreter's

    torch.set_num_threads(TORCH_THREADS)
    lite = _lite()
    model = lite.build_converter(config["model"], config["data"])
    state = torch.load(model_dir / "checkpoint.pth", map_location="cpu", weights_only=True)
    state = state.get("model", state) if isinstance(state, dict) else state
    folded = lite.fold_weight_norm(dict(state))
    wanted = model.state_dict()
    missing = sorted(k for k in wanted if k not in folded)
    if missing:
        raise VoiceRefusal("BAD_MODEL", f"the checkpoint lacks {len(missing)} converter weights, first {missing[0]}")
    bad = [k for k in wanted if tuple(folded[k].shape) != tuple(wanted[k].shape)]
    if bad:
        raise VoiceRefusal("BAD_MODEL", f"the checkpoint's {bad[0]} is {tuple(folded[bad[0]].shape)}, "
                                        f"the converter's {tuple(wanted[bad[0]].shape)}")
    unexpected = sorted(k for k in folded if k not in wanted)
    model.load_state_dict({k: folded[k] for k in wanted}, strict=True)
    model.eval()
    entry = {"model": model, "config": config, "torch": torch, "checkpoint_sha256": checkpoint_sha,
             "config_sha256": config_sha, "missing": missing, "unexpected": len(unexpected),
             "unexpected_prefixes": sorted({k.split(".")[0] for k in unexpected}),
             "load_s": round(time.monotonic() - start, 3)}
    _LOADED[key] = entry
    return {**entry, "cached": False}


def _spectrogram(loaded: Mapping[str, Any], audio22):
    torch, data = loaded["torch"], loaded["config"]["data"]
    y = torch.from_numpy(audio22.astype("float32")).unsqueeze(0)
    return _lite().spectrogram_torch(y, data["filter_length"], data["sampling_rate"], data["hop_length"],
                                     data["win_length"], center=False)


def speaker_embedding(loaded: Mapping[str, Any], audio22) -> tuple[Any, dict[str, Any]]:
    """The tone colour embedding (``[1, 256, 1]``) of mono audio at 22,050 Hz, as upstream's ``get_se`` makes it:
    the speech joined (``speech_segments`` instead of Silero VAD), cut into ``round(seconds / 10)`` even pieces (at
    least one), the reference encoder run on each piece's spectrogram, the vectors averaged."""
    import numpy as np  # noqa: PLC0415

    torch, model = loaded["torch"], loaded["model"]
    hop_s = envelope_hop(MODEL_RATE) / MODEL_RATE
    found = speech_segments(envelope_db(audio22, MODEL_RATE), hop_s)
    pieces = [audio22[int(s * MODEL_RATE):int(e * MODEL_RATE)] for s, e in found]
    active = np.concatenate(pieces) if pieces else np.zeros(0, np.float32)
    seconds = active.size / MODEL_RATE
    count = max(1, int(round(seconds / SE_PIECE_S)))
    bounds = [int(round(i * active.size / count)) for i in range(count + 1)]
    vectors = []
    with torch.inference_mode():
        for i in range(count):
            piece = active[bounds[i]:bounds[i + 1]]
            if piece.size < MODEL_HOP * 64:   # under 0.75 s: too short for the encoder's six stride-2 layers to mean much
                continue
            spec = _spectrogram(loaded, piece)
            vectors.append(model.ref_enc(spec.transpose(1, 2)).unsqueeze(-1))
    if not vectors:
        raise VoiceRefusal("BAD_INPUT", "no stretch of speech long enough for a speaker embedding was found")
    se = torch.stack(vectors).mean(0)
    return se, {"speech_s": round(seconds, 3), "segments": len(found), "pieces": len(vectors)}


def convert_audio(loaded: Mapping[str, Any], audio22, source_se, target_se, tau: float, seed: int):
    """``audio22`` (mono, 22,050 Hz) converted from ``source_se`` to ``target_se``: upstream's
    ``ToneColorConverter.convert`` without the watermark, its posterior sample drawn from ``seed``."""
    torch, model = loaded["torch"], loaded["model"]
    with torch.inference_mode():
        spec = _spectrogram(loaded, audio22)
        lengths = torch.LongTensor([spec.size(-1)])
        generator = torch.Generator().manual_seed(seed)
        out = model.voice_conversion(spec, lengths, sid_src=source_se, sid_tgt=target_se, tau=tau,
                                     generator=generator)[0][0, 0]
    return out.numpy().astype("float32")


def _peak_rss_mib() -> float | None:
    try:
        import resource  # noqa: PLC0415 - not on every platform
    except ImportError:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)   # bytes on macOS, KiB on Linux


def _se_doc(se, name: str, sha: str, info: Mapping[str, Any]) -> dict[str, Any]:
    vector = [round(float(v), 6) for v in se.reshape(-1).tolist()]
    return {"model": "OpenVoice V2 tone colour converter, reference encoder", "checkpoint_sha256": CHECKPOINT_SHA256,
            "input": name, "input_sha256": sha, "dim": len(vector), **info, "vector": vector}


def _rms_db(x) -> float:
    import numpy as np  # noqa: PLC0415

    return round(float(10 * np.log10(np.mean(np.asarray(x, np.float64) ** 2) + 1e-12)), 2)


def _consent(workdir: Path, params: Mapping[str, Any], names: tuple[str, ...], kind: str) -> dict[str, Any]:
    """The call's consent record (``consent_record.py``), checked before anything is decoded; what the report keeps."""
    import importlib.util  # noqa: PLC0415

    found = importlib.util.spec_from_file_location("consent_record", Path(__file__).with_name("consent_record.py"))
    record = importlib.util.module_from_spec(found)
    found.loader.exec_module(record)
    try:
        return record.gate(params, names, getattr(record, kind), workdir)
    except record.ConsentRefusal as refused:
        raise VoiceRefusal(refused.code, str(refused)) from None


def run(spec: Mapping[str, Any], workdir: Path) -> dict[str, Any]:
    """One conversion in ``workdir``: reads ``params.source`` and ``params.target`` there, writes the five outputs
    under ``workdir/out/`` and returns the report (also ``out/report.json``). Refuses with ``VoiceRefusal``."""
    import numpy as np  # noqa: PLC0415

    started = time.monotonic()
    opts = validate_spec(spec)
    workdir = Path(workdir)
    granted = _consent(workdir, spec["params"], ("source", "target"), "VOICE_ON_VOICE")   # before the model loads
    out = workdir / "out"
    out.mkdir(parents=True, exist_ok=True)
    model_dir = Path(spec.get("model_dir") or os.environ.get(MODEL_DIR_ENV) or DEFAULT_MODEL_DIR)
    timings: dict[str, float] = {}

    def lap(name: str, since: float) -> float:
        now = time.monotonic()
        timings[name] = round(now - since, 3)
        return now

    t = time.monotonic()
    inputs = {}
    audio = {}
    for key in ("source", "target"):
        path = workdir / opts[key]
        if not path.is_file():
            raise VoiceRefusal("BAD_INPUT", f"params.{key} {opts[key]!r} is not in the working folder")
        sha, size = sha256_file(path)
        samples, rate, info = read_wav(path)
        audio[key] = (samples.mean(axis=1).astype(np.float32), rate)
        inputs[key] = {"name": opts[key], "sha256": sha, "bytes": size, **info,
                       "seconds": round(info["samples"] / rate, 3)}
    source, rate = audio["source"]
    if source.size / rate < MIN_SOURCE_S or source.size / rate > MAX_SOURCE_S:
        raise VoiceRefusal("BAD_INPUT", f"the source is {source.size / rate:.2f} s; this op takes {MIN_SOURCE_S} to "
                                        f"{MAX_SOURCE_S:.0f} s (cut longer takes into parts at pauses)")
    t = lap("read_s", t)

    loaded = load_model(model_dir)
    timings["model_load_s"] = 0.0 if loaded["cached"] else loaded["load_s"]
    t = time.monotonic()

    source22 = resample(source, rate, MODEL_RATE)
    target22 = resample(audio["target"][0], audio["target"][1], MODEL_RATE)
    t = lap("resample_in_s", t)

    source_se, source_info = speaker_embedding(loaded, source22)
    target_se, target_info = speaker_embedding(loaded, target22)
    if target_info["speech_s"] < MIN_TARGET_SPEECH_S:
        raise VoiceRefusal("BAD_INPUT", f"the target has {target_info['speech_s']} s of speech; a reference needs "
                                        f"{MIN_TARGET_SPEECH_S} s or more (10 s or more is better)")
    t = lap("embed_s", t)

    converted22 = convert_audio(loaded, source22, source_se, target_se, opts["tau"], opts["seed"])
    t = lap("convert_s", t)

    plan = round_trip_plan(source.size, rate)
    model_out = int(converted22.size)
    converted22 = fit_length(converted22, source22.size)
    back = resample(converted22, MODEL_RATE, rate)
    take = fit_length(back, source.size)
    if take.size != source.size:   # the op's one promise about length; never ship a take that breaks it
        raise VoiceRefusal("BAD_INPUT", f"internal: the take has {take.size} samples, the source {source.size}")
    t = lap("resample_out_s", t)

    write_wav_pcm24(out / "converted.wav", take, rate)
    written, _, _ = read_wav(out / "converted.wav")
    t = lap("write_s", t)

    # The weak identity proxy: the same reference encoder hears the take (as delivered, back at 22,050 Hz).
    take_se, take_info = speaker_embedding(loaded, resample(take, rate, MODEL_RATE))
    vec = {name: se.reshape(-1).tolist() for name, se in (("source", source_se), ("target", target_se),
                                                           ("take", take_se))}
    identity = {"measure": "cosine similarity of OpenVoice reference-encoder embeddings; a weak same-model proxy: "
                           "the encoder that steered the conversion also scores it, so a high score shows the model "
                           "moved the take toward its own idea of the target, not that a listener hears the target",
                "take_to_target": round(cosine(vec["take"], vec["target"]), 4),
                "take_to_source": round(cosine(vec["take"], vec["source"]), 4),
                "source_to_target": round(cosine(vec["source"], vec["target"]), 4), "take_embedding": take_info}
    t = lap("identity_s", t)

    hop = envelope_hop(rate)
    timing = timing_report(envelope_db(source, rate), envelope_db(take, rate), hop, rate)
    (out / "timing.json").write_text(json.dumps(timing, indent=1))
    t = lap("timing_s", t)

    (out / "source_se.json").write_text(json.dumps(_se_doc(source_se, opts["source"], inputs["source"]["sha256"],
                                                           source_info)))
    (out / "target_se.json").write_text(json.dumps(_se_doc(target_se, opts["target"], inputs["target"]["sha256"],
                                                           target_info)))
    outputs = {}
    for name in ("converted.wav", "source_se.json", "target_se.json", "timing.json"):
        sha, size = sha256_file(out / name)
        outputs[f"out/{name}"] = {"sha256": sha, "bytes": size}
    timings["total_s"] = round(time.monotonic() - started, 3)
    seconds = source.size / rate
    report = {
        "op": "audio.voice_convert", "options": opts, "model": {
            "name": "OpenVoice V2 tone colour converter", "licence": "MIT", "checkpoint_url": CHECKPOINT_URL,
            "checkpoint_sha256": loaded["checkpoint_sha256"], "config_sha256": loaded["config_sha256"],
            "unexpected_checkpoint_keys": loaded["unexpected"],
            "unexpected_prefixes": loaded["unexpected_prefixes"], "warm": loaded["cached"],
            "watermark": "none (upstream's WavMark step is not vendored or applied)"},
        "versions": {"torch": loaded["torch"].__version__, "numpy": np.__version__,
                     "python": sys.version.split()[0], "threads": loaded["torch"].get_num_threads()},
        "inputs": inputs, "outputs": outputs,
        "length": {**plan, "model_output_samples_seen": model_out, "take_samples_written": int(written.shape[0]),
                   "equal_to_source": int(written.shape[0]) == source.size, "rate": rate, "channels_out": 1,
                   "policy": "resampled to 22,050 Hz and back; the model's last partial frame padded with zeros; "
                             "the result trimmed or zero-padded at the end to the source's sample count; mono"},
        "levels_db": {"source_rms": _rms_db(source), "take_rms": _rms_db(take),
                      "take_peak": round(float(20 * np.log10(np.max(np.abs(take)) + 1e-12)), 2)},
        "embeddings": {"source": source_info, "target": target_info},
        "identity": identity,
        "timing": {k: timing[k] for k in ("global_lag_samples", "global_score", "within_frame", "frame_samples",
                                          "segments_within_frame", "max_abs_segment_lag_samples",
                                          "median_abs_segment_lag_samples")}
                  | {"segments": len(timing["segments"]),
                     "pauses_paired": timing["pauses"]["paired"], "source_pauses": timing["pauses"]["source_pauses"],
                     "pause_max_abs_delta_s": timing["pauses"]["max_abs_delta_s"]},
        "timings_s": timings,
        "seconds_per_input_second": {
            "total": round(timings["total_s"] / seconds, 4),
            "without_model_load": round((timings["total_s"] - timings["model_load_s"]) / seconds, 4),
            "convert_only": round(timings["convert_s"] / seconds, 4)},
        "peak_rss_mib": _peak_rss_mib(),
    }
    report["consent"] = granted
    report["warm"] = report["model"].pop("warm")
    (out / "report.json").write_text(json.dumps({k: v for k, v in report.items() if k not in VOLATILE}, indent=1))
    return report


def main(argv: list[str] | None = None) -> int:
    """``voice_convert.py <spec.json> [workdir]`` runs one conversion and prints its report;
    ``voice_convert.py compare <source.json> <take.json>`` prints ``compare_transcripts``. A refusal prints
    ``TOOL_FAILED <code> <reason>`` on stderr and exits 1, as ``tool_run.py``'s verbs do."""
    argv = sys.argv[1:] if argv is None else argv
    try:
        if len(argv) == 3 and argv[0] == "compare":
            docs = [json.loads(Path(p).read_text()) for p in argv[1:]]
            print(json.dumps(compare_transcripts(*docs), indent=1))
            return 0
        if len(argv) not in (1, 2):
            print("usage: voice_convert.py <spec.json> [workdir] | compare <source.json> <take.json>", file=sys.stderr)
            return 2
        spec = json.loads(Path(argv[0]).read_text())
        report = run(spec, Path(argv[1]) if len(argv) == 2 else Path.cwd())
    except VoiceRefusal as refusal:
        print(f"TOOL_FAILED {refusal.code} {refusal}", file=sys.stderr, flush=True)
        return 1
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
