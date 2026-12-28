"""face.visemes: mouth shapes from a transcript's timed words, with no audio model.

Each word's letters are read as a short run of mouth shapes (nine, named as the Preston Blair set that lip-sync tools
share: A closed for M B P, B teeth together, C open, D wide open, E rounded, F puckered, G teeth on lip for F V,
H tongue up for L, X rest), spread evenly over the word's time. It is spelling, not sound: good for English at
cartoon accuracy, wrong for silent letters it has no rule for, and blind to anything the transcript missed.
"""
from __future__ import annotations

import array
import math
import sys
import wave
from typing import Any, Iterable, Mapping

SCHEMA = "render.viseme_cues.v1"
FACE_SCHEMA = "render.face_curves.v1"
SHAPES = ("A", "B", "C", "D", "E", "F", "G", "H", "X")
#: With six shapes a rig has no G, H or X: the nearest of the six stands in.
SIX = {"G": "B", "H": "C", "X": "A"}
#: Letter pairs read before single letters.
PAIRS = {"oo": "F", "ou": "F", "ow": "F", "ew": "F", "ee": "B", "ea": "B", "ie": "B", "ai": "C", "ay": "C", "ei": "C",
         "th": "B", "sh": "B", "ch": "B", "ph": "G", "wh": "F", "qu": "F", "ck": "B", "ng": "B", "au": "E", "aw": "E",
         "oa": "E", "oi": "E", "oy": "E"}
LETTERS = {"a": "D", "e": "C", "i": "B", "o": "E", "u": "F", "y": "B", "m": "A", "b": "A", "p": "A", "f": "G", "v": "G",
           "l": "H", "w": "F", "r": "E"}
#: A pause longer than this between words closes the mouth to rest.
REST_GAP_S = 0.12
#: What each shape asks of a face that carries the ARKit names face.from_audio writes.
CHANNELS = ("jawOpen", "mouthClose", "mouthFunnel", "mouthPucker", "mouthStretchLeft", "mouthStretchRight",
            "mouthRollLower")
POSES: dict[str, dict[str, float]] = {
    "A": {"mouthClose": 0.1}, "B": {"jawOpen": 0.12, "mouthStretchLeft": 0.3, "mouthStretchRight": 0.3},
    "C": {"jawOpen": 0.35}, "D": {"jawOpen": 0.7}, "E": {"jawOpen": 0.35, "mouthFunnel": 0.5},
    "F": {"jawOpen": 0.12, "mouthPucker": 0.7}, "G": {"jawOpen": 0.08, "mouthRollLower": 0.6},
    "H": {"jawOpen": 0.3}, "X": {}}


# -- by sound, for a face seen close -------------------------------------------------------------------------------------------

def _p(jaw: float, **more: float) -> dict[str, float]:
    """One mouth: how far the jaw is open, and ARKit shapes; ``stretch``, ``lower``, ``upper`` and ``press`` are both sides."""
    out = {"jawOpen": jaw}
    for name, v in more.items():
        both = {"stretch": "mouthStretch", "lower": "mouthLowerDown", "upper": "mouthUpperUp", "press": "mouthPress"}.get(name)
        out.update({f"{both}Left": v, f"{both}Right": v} if both else {name: v})
    return out


_OPEN, _AE, _UH, _SCHWA = _p(.40, lower=.12), _p(.36, stretch=.14, lower=.14, upper=.08), _p(.27, lower=.08), _p(.16, lower=.06)
#: The lower lip stays up on an ee and an s: pulled down, it bares the gaps between the lower teeth.
_EH, _IH, _EE = _p(.26, stretch=.12, lower=.10), _p(.16, stretch=.15, lower=.05), _p(.11, stretch=.30, lower=.04, upper=.08)
_OO, _U, _AW = _p(.10, mouthPucker=.62, mouthFunnel=.20), _p(.15, mouthPucker=.38, mouthFunnel=.12), _p(.31, mouthFunnel=.36, mouthPucker=.10)
_ER = _p(.13, mouthPucker=.24, mouthFunnel=.18)
#: One mouth for each sound (the phoneme letters of misaki, which audio.speak.cpu writes; a diphthong is two), and how hard
#: it holds against its neighbours: lips that must meet, or touch the teeth, win.
SOUNDS: dict[str, tuple[tuple[dict[str, float], ...], float]] = {
    **{c: ((_OPEN,), 1.0) for c in "ɑa"}, "æ": ((_AE,), 1.0), "ʌ": ((_UH,), 1.0), "ɐ": ((_UH,), 1.0),
    **{c: ((_SCHWA,), .6) for c in "əᵊᵻ"}, "ɛ": ((_EH,), 1.0), "e": ((_EH,), 1.0), "ɪ": ((_IH,), .9), "i": ((_EE,), 1.0),
    "u": ((_OO,), 1.4), "ʊ": ((_U,), 1.1), "ɔ": ((_AW,), 1.1), "ɒ": ((_AW,), 1.1), "o": ((_AW,), 1.1), "ɜ": ((_ER,), 1.0),
    "A": ((_EH, _EE), 1.0), "I": ((_OPEN, _IH), 1.0), "O": ((_AW, _OO), 1.2), "Q": ((_SCHWA, _OO), 1.2), "W": ((_AE, _U), 1.1),
    "Y": ((_AW, _IH), 1.1), "ɹ": ((_ER,), 1.0), "w": ((_p(.06, mouthPucker=.72, mouthFunnel=.15),), 1.8),
    **{c: ((_p(.03, mouthClose=.05, press=.28, mouthRollLower=.16, mouthRollUpper=.16),), 4.0) for c in "mbp"},
    **{c: ((_p(.07, mouthRollLower=.45, upper=.16),), 3.0) for c in "fv"},
    **{c: ((_p(.13, lower=.12, tongueOut=.12),), 1.4) for c in "θð"},
    **{c: ((_p(.08, stretch=.10, lower=.06, upper=.05),), 1.1) for c in "tdnszTɾ"}, "l": ((_p(.19, lower=.10),), 1.1),
    **{c: ((_p(.08, mouthFunnel=.40, mouthPucker=.18, lower=.12),), 1.6) for c in "ʃʒʧʤ"},
    **{c: ((_p(.15, lower=.06),), .7) for c in "kɡŋhj"}}
SOUND_CHANNELS = tuple(sorted({n for poses, _ in SOUNDS.values() for pose in poses for n in pose}))
#: A mouth starts towards a sound before it is heard and leaves after it (s).
SPREAD_S = 0.055


#: The voice is off below this share of its loud moments (its 95th percentile), and a gap in it shorter than HOLE_S is the
#: stop of a t or a k, not a pause.
QUIET_SHARE, HOLE_S = 0.06, 0.12
#: A vowel's jaw at the quietest and at the loudest of a line, as a share of its table value: people open wider to be louder.
JAW_SHARE, JAW_TYPICAL = (0.55, 1.35), 0.55
VOWELS = frozenset("ɑaæʌɐəᵊᵻɛeɪiuʊɔɒoɜAIOQWY")
#: Kokoro times these as letters of their own, and what is heard in that time is the sound after them.
STRESS = "ˈˌ"


def wav_level(path: str, hz: int = 100) -> list[float]:
    """The RMS of a 16-bit PCM .wav, ``hz`` times a second."""
    try:
        with wave.open(path, "rb") as f:
            if f.getsampwidth() != 2:
                raise VisemeError("the voice is a 16-bit PCM .wav")
            rate, ways = f.getframerate(), f.getnchannels()
            x = array.array("h", f.readframes(f.getnframes()))
    except (wave.Error, EOFError) as error:
        raise VisemeError(f"the voice is not a .wav this reads: {error}") from None
    if sys.byteorder == "big":
        x.byteswap()
    step = rate * ways / hz
    parts = (x[int(i * step):int((i + 1) * step)] for i in range(int(len(x) / step)))
    return [math.sqrt(sum(v * v for v in p) / len(p)) / 32768.0 if p else 0.0 for p in parts]


def heard(rows: list[tuple[str, float, float]], level: list[float], hz: int = 100) -> list[tuple[str, float, float, float]]:
    """``(sound, start, end, loud)``: each sound cut to where the voice is on, and how loud it is there against the line's
    loud moments. A voice model gives the last sound of a phrase the silence after it too, up to half a second."""
    top = sorted(level)[int(0.95 * (len(level) - 1))] if level else 0.0
    if top <= 0:
        raise VisemeError("the voice is silent")
    on = [v > QUIET_SHARE * top for v in level]
    i = 0
    while i < len(on):                                       # a stop's silence inside a word stays voice
        j = i
        while j < len(on) and not on[j]:
            j += 1
        if j > i and i > 0 and j < len(on) and (j - i) / hz <= HOLE_S:
            on[i:j] = [True] * (j - i)
        i = max(j, i + 1)
    out = []
    for sound, a, b in rows:
        lo, hi = max(0, int(a * hz)), min(len(on), int(math.ceil(b * hz)))
        live = [k for k in range(lo, hi) if on[k]]
        if sound.strip() and sound not in ",.;:!?—…" and live:
            a, b = max(a, live[0] / hz), min(b, (live[-1] + 1) / hz)
        near = sorted(level[lo:hi]) or [0.0]
        out.append((sound, a, b, near[int(0.8 * (len(near) - 1))] / top))
    return out


#: Spelling as sounds, for a word no pronouncing dictionary is at hand for: longest match first.
SPELLED = {"tion": "ʃən", "ough": "O", "igh": "I", "tch": "ʧ", "ee": "i", "ea": "i", "oo": "u", "ou": "W", "ow": "O", "ai": "A", "ay": "A",
           "oa": "O", "oi": "Y", "oy": "Y", "au": "ɔ", "aw": "ɔ", "er": "ɜɹ", "ir": "ɜɹ", "ur": "ɜɹ", "ar": "ɑɹ", "or": "ɔɹ", "th": "ð", "sh": "ʃ",
           "ch": "ʧ", "ph": "f", "wh": "w", "qu": "kw", "ck": "k", "ng": "ŋ", "a": "æ", "b": "b", "c": "k", "d": "d", "e": "ɛ", "f": "f",
           "g": "ɡ", "h": "h", "i": "ɪ", "j": "ʤ", "k": "k", "l": "l", "m": "m", "n": "n", "o": "ɑ", "p": "p", "q": "k", "r": "ɹ", "s": "s",
           "t": "t", "u": "ʌ", "v": "v", "w": "w", "x": "ks", "y": "i", "z": "z"}
DIGITS = dict(zip("0123456789", ("zeero", "wun", "too", "three", "for", "five", "siks", "seven", "ait", "nine")))
#: How long a sound usually is beside its neighbours, and what it sounds like: lips shut (quiet, no hiss), a stop's silence, a hiss.
STOPS, HISS, NASAL = frozenset("tdkɡʧʤ"), frozenset("szʃʒfθʧʤ"), frozenset("nŋlɹwjvðh")


def spelled(word: str) -> str:
    """A written English word as sounds, by rule: near enough for a mouth, wrong for a word that is not said as it is written."""
    if any(c in DIGITS for c in word):                      # a transcript writes nine as 9
        return "".join(spelled(DIGITS.get(c, c)) for c in word)
    text = "".join(c for c in word.lower() if c.isalpha())
    if len(text) > 3 and text.endswith("e") and text[-2] not in "aeiou":
        long = {"a": "A", "i": "I", "o": "O", "u": "u"}.get(text[-3])
        text = text[:-1]
        if long:
            return spelled(text[:-2]) + long + spelled(text[-1])
    out, at = "", 0
    while at < len(text):
        for size in (4, 3, 2, 1):
            if text[at:at + size] in SPELLED:
                out, at = out + SPELLED[text[at:at + size]], at + size
                break
        else:
            at += 1
    return "".join(c for i, c in enumerate(out) if not i or out[i - 1] != c)


def wav_hiss(path: str, hz: int = 100) -> list[float]:
    """How hissy a 16-bit .wav is, ``hz`` times a second: the share of its samples where the wave crosses zero, as at 16 kHz."""
    with wave.open(path, "rb") as f:
        rate, ways = f.getframerate(), f.getnchannels()
        x = array.array("h", f.readframes(f.getnframes()))[::ways]
    if sys.byteorder == "big":
        x.byteswap()
    step = rate / hz
    out = []
    for i in range(int(len(x) / step)):
        part = x[int(i * step):int((i + 1) * step)]
        out.append(sum(1 for p, q in zip(part, part[1:]) if (p < 0) != (q < 0)) / max(1, len(part)) * rate / 16000)
    return out


def place_sounds(words: Iterable[Mapping[str, Any]], level: list[float], hiss: list[float], hz: int = 100) -> list[list[Any]]:
    """``[[sound, start, end], ...]`` for a voice that brings no sound times of its own (a hosted voice, a recording): each
    word's sounds (``phones``, or by ``spelled``) laid over the word's time so that lips meet where the voice dips, a hiss
    lies on the hiss and a vowel on the loud part. The cheapest cut of the word, by dynamic programming; a word's edges may
    move EDGE_S, since a listener's word times are only that good."""
    top = sorted(level)[int(0.95 * (len(level) - 1))] if level else 0.0
    if top <= 0:
        raise VisemeError("the voice is silent")
    loud = [min(1.0, v / top) for v in level]
    rows: list[list[Any]] = []
    said = []
    for w in words:
        try:
            a, b = float(w["start"]), float(w["end"])
        except (KeyError, TypeError, ValueError):
            continue
        phones = [c for c in str(w.get("phones") or spelled(str(w.get("word") or w.get("text") or ""))) if c in SOUNDS]
        if phones and b > a:
            said.append([a, b, phones])
    if not said:
        raise VisemeError("the transcript has no timed word with letters")
    for k, (a, b, phones) in enumerate(said):
        room_a = min(EDGE_S, (a - said[k - 1][1]) if k and a > said[k - 1][1] else (EDGE_S if not k else 0.0))
        room_b = min(EDGE_S, (said[k + 1][0] - b) if k + 1 < len(said) and said[k + 1][0] > b else (EDGE_S if k + 1 == len(said) else 0.0))
        lo, hi = max(0, int((a - room_a) * hz)), min(len(loud), int(math.ceil((b + room_b) * hz)))
        n = len(phones)
        if rows and lo < int(round(rows[-1][2] * hz)):
            lo = int(round(rows[-1][2] * hz))
        if hi - lo < n * 2 or hi - lo > WORD_MOST_S * hz or n > WORD_MOST_SOUNDS:   # too quick to hear, or no single word: evenly
            step = max(0.01, (b - a) / n)
            rows += [[c, round(a + i * step, 3), round(a + (i + 1) * step, 3)] for i, c in enumerate(phones)]
            continue
        size = [1.5 if len(SOUNDS[c][0]) > 1 else 1.15 if c in VOWELS else 0.8 if c in HISS else 0.6 for c in phones]
        mean = [(b - a) * hz * s / sum(size) for s in size]

        def cost(c: str, i: int) -> float:
            v, h = loud[i], min(1.0, hiss[i] / 0.35) if i < len(hiss) else 0.0
            if c in "mbp":
                return 1.4 * v + 0.8 * h if c != "m" else 1.1 * abs(v - 0.3) + 0.8 * h
            if c in HISS:
                return 1.3 * (1 - h) + 0.4 * v
            if c in STOPS:
                return 0.9 * v + 0.1 * h
            if c in VOWELS:
                return 1.2 * (1 - v) + 0.9 * h
            return 0.7 * abs(v - 0.5) + 0.6 * h

        sums = []
        for c in phones:
            run = [0.0]
            for i in range(lo, hi):
                run.append(run[-1] + cost(c, i))
            sums.append(run)
        width, far = hi - lo, 1e9
        edge = lambda i, at: 6.0 * abs((lo + i) / hz - at)       # noqa: E731 - pulls the word's ends to where they were heard
        best = [edge(i, a) + 0.25 * i * (max(loud[lo:lo + i], default=0)) for i in range(width + 1)]
        back: list[list[int]] = []
        for c in range(n):
            now, came = [far] * (width + 1), [0] * (width + 1)
            for j in range(2, width + 1):
                for i in range(max(0, j - int(mean[c] * 4) - 2), j - 1):
                    if best[i] >= far:
                        continue
                    long = math.log((j - i) / mean[c])
                    v = best[i] + sums[c][j] - sums[c][i] + 1.6 * long * long
                    if v < now[j]:
                        now[j], came[j] = v, i
            best = now
            back.append(came)
        j = min(range(width + 1), key=lambda i: best[i] + edge(i, b) + 0.25 * (width - i) * max(loud[lo + i:hi], default=0))
        cuts = [j]
        for came in reversed(back):
            j = came[j]
            cuts.append(j)
        cuts.reverse()
        rows += [[c, round((lo + p) / hz, 3), round((lo + q) / hz, 3)] for c, p, q in zip(phones, cuts, cuts[1:])]
    return rows


#: A listener's word times are off by up to about this (s).
EDGE_S = 0.08
#: A row longer than this is a line or a mistake, not a word: the search grows with the square of its length.
WORD_MOST_S, WORD_MOST_SOUNDS = 3.0, 30


#: A picture is on the screen for its whole frame, so its mouth is the one of the frame's middle; and lips are where a sound needs
#: them a little before it is heard (s). Read at each frame's start, a mouth followed its voice by one frame.
LIPS_LEAD_S = 0.02


def sounds_face(sounds: Iterable[Any], fps: int, seconds: float | None = None, level: list[float] | None = None) -> dict:
    """``[[sound, start, end], ...]`` as ``render.face_curves.v1``: each frame is the mix of the mouths near it in time, by
    how near and how hard each holds, so a vowel between two m's opens less and an oo rounds the s before it. ``level``
    (``wav_level`` of the same voice) shuts the mouth where the voice stops and opens a loud vowel wider than a quiet one."""
    marks: list[tuple[float, float, dict[str, float], float]] = []
    end = 0.0
    rows: list[tuple[str, float, float]] = []
    early = None
    for row in sounds:
        try:
            sound, a, b = str(row[0]), float(row[1]), float(row[2])
        except (TypeError, ValueError, IndexError):
            raise VisemeError("sounds is a list of [sound, start, end]") from None
        end = max(end, b)
        if sound in STRESS:
            early = a if early is None else early
            continue
        rows.append((sound, a if early is None else early, b))
        early = None
    for sound, a, b, loud in heard(rows, level) if level else [(*r, JAW_TYPICAL) for r in rows]:
        poses, hold = SOUNDS.get(sound, ((), 0.0))
        if not poses:
            if sound not in " ,.;:!?—…\"()“”":
                continue                                              # length and tone marks have no mouth
            poses, hold = (({}),), 0.5 if b - a < 0.12 else 1.5       # a pause lets the lips come together
        elif level and sound in VOWELS:
            lo, hi = JAW_SHARE
            share = lo + (1 - lo) * loud / JAW_TYPICAL if loud < JAW_TYPICAL else 1 + (hi - 1) * (loud - JAW_TYPICAL) / (1 - JAW_TYPICAL)
            poses = tuple({**p, "jawOpen": p["jawOpen"] * min(hi, share)} for p in poses)
        step = (b - a) / len(poses)
        marks += [(a + k * step + step / 2, step / 2, pose, hold) for k, pose in enumerate(poses)]
    if not any(pose for _, _, pose, _ in marks):
        raise VisemeError("the transcript has no sound with a mouth")
    count = max(1, int(round((seconds or end + 0.2) * fps)))
    skin = {name: [0.0] * count for name in SOUND_CHANNELS}
    if level:                                                         # where the voice is off the lips come together
        spans = sorted((m - h, m + h) for m, h, pose, _ in marks if pose)
        for (_a, b), (c, _d) in zip(spans, spans[1:]):
            if c - b > HOLE_S:
                marks.append(((b + c) / 2 + 0.02, (c - b) / 2 - 0.03, {}, 2.5))
        end = min(end, spans[-1][1])
    marks = [(marks[0][0] - marks[0][1] - 0.12, 0.05, {}, 1.0), *marks, (end + 0.12, 0.05, {}, 1.0)]
    for i in range(count):
        t, total, mix = (i + 0.5) / fps + LIPS_LEAD_S, 1e-9, {}
        for mid, half, pose, hold in marks:
            d = abs(t - mid) / (half + SPREAD_S)
            if d < 3.0:
                w = hold * math.exp(-2.0 * d * d)
                total += w
                for name, v in pose.items():
                    mix[name] = mix.get(name, 0.0) + w * v
        for name, v in mix.items():
            skin[name][i] = round(v / total, 4)
    return {"schema": FACE_SCHEMA, "model": "face.visemes from the voice's own sounds", "fps": fps, "frames": count,
            "frame_time": "frame i is at i / fps seconds of the line", "skin": skin}


class VisemeError(ValueError):
    """The transcript cannot give cues; the text says why."""


def word_shapes(word: str) -> list[str]:
    """The run of shapes one written word asks for, repeats merged."""
    text = "".join(c for c in word.lower() if c.isalpha())
    if len(text) > 2 and text.endswith("e") and text[-2] not in "aeiou":
        text = text[:-1]                                    # the silent e of "make"
    shapes: list[str] = []
    index = 0
    while index < len(text):
        pair = text[index:index + 2]
        if pair in PAIRS:
            shape, index = PAIRS[pair], index + 2
        else:
            shape, index = LETTERS.get(text[index], "B"), index + 1
        if not shapes or shapes[-1] != shape:
            shapes.append(shape)
    return shapes


def cues(words: Iterable[Mapping[str, Any]], *, fps: int = 30, min_hold: int = 2, shapes: int = 9) -> list[dict]:
    """``[{start, end, shape}]`` covering the first word's start to the last word's end, no cue shorter than
    ``min_hold`` frames."""
    raw: list[list] = []
    clock = None
    for word in words:
        try:
            start, end = float(word["start"]), float(word["end"])
        except (KeyError, TypeError, ValueError):
            continue
        run = word_shapes(str(word.get("word") or ""))
        if not run or end <= start:
            continue
        if clock is not None and start - clock > REST_GAP_S:
            raw.append([clock, start, "X"])
        elif clock is not None:
            start = min(start, clock) if start < clock else clock      # words touch: no gap, no overlap
        if end <= start:
            continue
        step = (end - start) / len(run)
        for place, shape in enumerate(run):
            raw.append([start + place * step, start + (place + 1) * step, shape])
        clock = end
    if not raw:
        raise VisemeError("the transcript has no timed word with letters")
    if shapes == 6:
        for cue in raw:
            cue[2] = SIX.get(cue[2], cue[2])
    hold = min_hold / fps
    merged: list[list] = []
    for cue in raw:
        last = merged[-1] if merged else None
        if last and (last[2] == cue[2] or (cue[1] - cue[0] < hold and last[2] != "X")
                     or (last[2] != "X" and last[1] - last[0] < hold)):
            last[1] = cue[1]           # the same shape again, too short to see, or the shape before is not yet seen
        else:
            merged.append(list(cue))   # a short shape after a rest opens the word: folded into the rest, a quick
                                       # word ("every", "watch") would show a closed mouth while it is spoken
    if len(merged) > 1 and merged[-1][1] - merged[-1][0] < hold and merged[-2][2] == "X":
        cut = max(merged[-2][0], merged[-1][1] - hold)       # a last word too quick to see borrows from the rest
        merged[-2][1] = merged[-1][0] = cut
        if merged[-2][1] - merged[-2][0] < 1e-9:
            merged.pop(-2)
    return [{"start": round(a, 4), "end": round(b, 4), "shape": shape} for a, b, shape in merged]


def from_rhubarb(doc: Mapping[str, Any], *, fps: int = 30, min_hold: int = 2, shapes: int = 9) -> list[dict]:
    """Rhubarb Lip Sync's ``mouthCues`` (its JSON export: start, end, value in the same nine shapes) as cues, each
    held at least ``min_hold`` frames (a shorter cue joins the one before) and folded to six shapes when asked."""
    raw = doc.get("mouthCues") if isinstance(doc, Mapping) else None
    if not isinstance(raw, list) or not raw:
        raise VisemeError("Rhubarb heard no speech in the audio")
    merged: list[list] = []
    for cue in raw:
        shape = str(cue.get("value", "X"))
        shape = SIX.get(shape, shape) if shapes == 6 else shape
        if shape not in SHAPES:
            continue
        a, b = float(cue["start"]), float(cue["end"])
        if merged and (merged[-1][2] == shape or (b - a) * fps < min_hold):
            merged[-1][1] = b
            continue
        merged.append([a, b, shape])
    if not merged:
        raise VisemeError("Rhubarb's cues name no known shape")
    return [{"start": round(a, 4), "end": round(b, 4), "shape": shape} for a, b, shape in merged]


def frames(found: list[dict], fps: int) -> list[str]:
    """The shape at each frame from time 0 to the last cue's end; rest where no cue lies."""
    count = max(1, int(round(found[-1]["end"] * fps)))
    table, place = [], 0
    for frame in range(count):
        t = (frame + 0.5) / fps
        while place < len(found) - 1 and found[place]["end"] <= t:
            place += 1
        cue = found[place]
        table.append(cue["shape"] if cue["start"] <= t < cue["end"] else "X")
    return table


def face(table: list[str], fps: int) -> dict:
    """The frame table as ``render.face_curves.v1`` skin channels, each value eased over its two neighbours."""
    hard = {name: [POSES[shape].get(name, 0.0) for shape in table] for name in CHANNELS}
    skin = {}
    for name, values in hard.items():
        last = len(values) - 1
        skin[name] = [round((values[max(i - 1, 0)] + 2 * values[i] + values[min(i + 1, last)]) / 4, 4)
                      for i in range(len(values))]
    return {"schema": FACE_SCHEMA, "model": "face.visemes from spelling", "fps": fps, "frames": len(table),
            "frame_time": "frame i is at i / fps seconds of the line", "skin": skin}


def report(found: list[dict], table: list[str], words: int, fps: int) -> dict:
    total = sum(c["end"] - c["start"] for c in found) or 1.0
    share = {shape: round(sum(c["end"] - c["start"] for c in found if c["shape"] == shape) / total, 4)
             for shape in SHAPES if any(c["shape"] == shape for c in found)}
    busiest = 0
    for second in range(int(found[-1]["end"]) + 1):
        busiest = max(busiest, sum(1 for c in found if second <= c["start"] < second + 1))
    return {"schema": SCHEMA, "words": words, "cues": len(found), "frames": len(table), "fps": fps,
            "seconds": found[-1]["end"], "share_of_time": share, "most_changes_in_a_second": busiest,
            "method": "spelling rules over the transcript's word times; no audio was heard"}
