"""``audio.align``: known words (lyrics or a script) placed on the sound, each with a start and an end.

``tool_run.py`` loads this file beside itself in the ML interpreter (PyTorch and transformers) and calls ``align`` with
the call's params and the image's tools. The model is wav2vec2-base-960h (Apache-2.0, 0.38 GB), an English letter
recogniser: it gives, for every 20 ms of sound, how likely each letter is. The alignment is our own code: the one path
through those frames that spells the supplied text in order and is most likely (the CTC forced alignment), so the
words shown are the caller's spelling, never a recogniser's guess.

``Absent`` means the image holds no model; ``Refusal`` is a call that cannot be run as asked; ``Failure`` is sound the
text could not be placed on well enough to cut to.
"""
from __future__ import annotations

import json
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

OUT = Path("out")
RATE = 16000
MODEL = "wav2vec2-base-960h"
#: The longest sound a call places words on, and the seconds of sound the model hears at once.
SECONDS_MAX, WINDOW_S = 600, 20
#: A word whose letters average under this probability is marked low; more than LOW_SHARE_MAX of them fails the call.
LOW_SCORE, LOW_SHARE_MAX = 0.2, 0.1
#: The most cells (frames times states) the alignment table may hold.
CELLS_MAX = 250_000_000


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The words could not be placed on this sound."""


def lyric_lines(text: str) -> list[list[str]]:
    """The text as displayed lines of words: one line a line, blank lines dropped."""
    lines = [line.split() for line in text.replace("\r", "").split("\n")]
    return [line for line in lines if line]


def spell(word: str, vocab: Mapping[str, int]) -> list[int]:
    """The word as the model's letters: upper case, with only the letters and the apostrophe it knows."""
    return [vocab[c] for c in word.upper().replace("’", "'") if c in vocab and len(c) == 1 and c != "|"]


def ctc_align(log_probs: Any, tokens: Sequence[int], blank: int) -> list[tuple[int, int, float]]:
    """The most likely path through ``log_probs`` (frames by letters) that spells ``tokens`` in order, as
    (first frame, last frame, mean probability) for each token. Between two letters the path may rest on ``blank``;
    it must rest there between two equal letters."""
    import numpy as np  # noqa: PLC0415

    frames, count = len(log_probs), len(tokens)
    if count == 0 or frames < count:
        raise Failure("the text is longer than the sound can hold: fewer frames than letters")
    states = 2 * count + 1
    if frames * states > CELLS_MAX:
        raise Refusal("the text and the sound are too long to align in one call: align a section at a time")
    labels = np.full(states, blank, dtype=np.int64)
    labels[1::2] = tokens
    skip = np.zeros(states, dtype=bool)                 # a letter may follow the letter before it without a rest
    skip[3::2] = labels[3::2] != labels[1:-2:2]
    low = np.float32(-1e30)
    score = np.full(states, low, dtype=np.float32)
    score[0], score[1] = log_probs[0][blank], log_probs[0][labels[1]]
    back = np.zeros((frames, states), dtype=np.int8)
    for t in range(1, frames):
        one = np.concatenate(([low], score[:-1]))
        two = np.where(skip, np.concatenate(([low, low], score[:-2])), low)
        step = np.argmax(np.stack((score, one, two)), axis=0)
        score = np.maximum(np.maximum(score, one), two) + log_probs[t][labels]
        back[t] = step
    state = states - 1 if score[states - 1] >= score[states - 2] else states - 2
    if score[state] <= low / 2:
        raise Failure("no path through the sound spells the text")
    path = np.empty(frames, dtype=np.int64)
    for t in range(frames - 1, -1, -1):
        path[t] = state
        state -= int(back[t][state])
    spans = []
    for k in range(count):
        held = np.flatnonzero(path == 2 * k + 1)
        spans.append((int(held[0]), int(held[-1]), float(np.exp(log_probs[held, tokens[k]]).mean())))
    return spans


def place(lines: Sequence[Sequence[str]], vocab: Mapping[str, int], log_probs: Any, frame_s: float) -> dict[str, Any]:
    """Every word of every line with its start, end and score, from the letters' alignment."""
    gap, tokens, owners = vocab.get("|"), [], []
    for li, line in enumerate(lines):
        for wi, word in enumerate(line):
            letters = spell(word, vocab)
            if not letters:
                raise Refusal(f"line {li + 1} word {wi + 1} ({word[:20]!r}) has no letter the model hears: spell numbers and signs out")
            if tokens and gap is not None:
                tokens.append(gap)
                owners.append(None)
            tokens += letters
            owners += [(li, wi)] * len(letters)
    spans = ctc_align(log_probs, tokens, vocab["<pad>"])
    words: dict[tuple[int, int], list[tuple[int, int, float]]] = {}
    for owner, span in zip(owners, spans):
        if owner is not None:
            words.setdefault(owner, []).append(span)
    out, low, total = [], 0, 0
    for li, line in enumerate(lines):
        row = []
        for wi, word in enumerate(line):
            got = words[(li, wi)]
            score = sum(s for _, _, s in got) / len(got)
            row.append({"text": word, "start_s": round(got[0][0] * frame_s, 3), "end_s": round((got[-1][1] + 1) * frame_s, 3),
                        "score": round(score, 3)})
            low, total = low + (score < LOW_SCORE), total + 1
        out.append({"text": " ".join(line), "start_s": row[0]["start_s"], "end_s": row[-1]["end_s"], "words": row})
    return {"schema": "render.alignment.v1", "model": MODEL, "lines": out, "words": total, "low_score_words": low,
            "low_score_share": round(low / total, 4), "low_score_under": LOW_SCORE}


def srt(lines: Sequence[Mapping[str, Any]]) -> str:
    def stamp(s: float) -> str:
        ms = round(s * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "".join(f"{i}\n{stamp(line['start_s'])} --> {stamp(line['end_s'])}\n{line['text']}\n\n" for i, line in enumerate(lines, 1))


def emissions(samples: Any, folder: Path) -> Any:
    """Log-probabilities of every letter for every 20 ms, heard ``WINDOW_S`` seconds at a time on CPU."""
    import numpy as np  # noqa: PLC0415
    try:
        import torch  # noqa: PLC0415 - the ML interpreter's
        from transformers import Wav2Vec2ForCTC  # noqa: PLC0415
    except ImportError as error:
        raise Absent(f"this image carries no PyTorch and transformers: {error}") from None
    model = Wav2Vec2ForCTC.from_pretrained(str(folder), local_files_only=True).eval()
    parts = []
    with torch.inference_mode():
        for start in range(0, len(samples), WINDOW_S * RATE):
            piece = samples[start:start + WINDOW_S * RATE]
            if len(piece) < 400:
                break
            piece = (piece - piece.mean()) / float(np.sqrt(piece.var() + 1e-7))
            logits = model(torch.from_numpy(np.ascontiguousarray(piece, dtype=np.float32))[None]).logits[0]
            parts.append(torch.log_softmax(logits, dim=-1).numpy())
    return np.concatenate(parts)


def align(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    import numpy as np  # noqa: PLC0415

    folder = Path(str(tools.get("models") or "")) / MODEL
    if not (folder / "model.safetensors").exists() or not (folder / "vocab.json").exists():
        raise Absent(f"this image does not carry the model {MODEL}")
    lines = lyric_lines(Path(str(params["text"])).read_text(encoding="utf-8", errors="replace"))
    if not lines:
        raise Refusal("params.text holds no words")
    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise Absent("this image carries no FFmpeg")
    done = subprocess.run([ffmpeg, "-v", "error", "-protocol_whitelist", "file,pipe", "-i", str(params["audio"]), "-vn", "-ac", "1",
                           "-ar", str(RATE), "-f", "f32le", "-"], stdin=subprocess.DEVNULL, capture_output=True)
    if done.returncode != 0:
        raise Failure(f"the audio has no sound FFmpeg can read: {done.stderr.decode(errors='replace')[-300:]}")
    samples = np.frombuffer(done.stdout, dtype="<f4")
    if len(samples) < RATE // 2:
        raise Refusal("the audio holds less than half a second of sound")
    if len(samples) > SECONDS_MAX * RATE:
        raise Refusal(f"the audio is longer than {SECONDS_MAX} s: align a section at a time")
    vocab = json.loads((folder / "vocab.json").read_text())
    log_probs = emissions(samples, folder)
    doc = place(lines, vocab, log_probs, len(samples) / RATE / len(log_probs))
    doc["duration_s"] = round(len(samples) / RATE, 3)
    OUT.mkdir(exist_ok=True)
    (OUT / "alignment.json").write_text(json.dumps(doc, indent=1) + "\n")
    (OUT / "captions.srt").write_text(srt(doc["lines"]))
    if doc["low_score_share"] > LOW_SHARE_MAX:
        raise Failure(f"{doc['low_score_words']} of {doc['words']} words score under {LOW_SCORE}: the text does not match this "
                      "sound, or the voice is under music (align the separated vocal); out/alignment.json holds the attempt")
    return {"words": doc["words"], "lines": len(doc["lines"]), "low_score_share": doc["low_score_share"]}
