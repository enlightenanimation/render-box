"""Review local music.midi scores and optionally compare notes against a cleared reference."""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
from typing import NamedTuple


MAX_NOTES = 2048  # mir_eval computes pairwise distances
MAX_BYTES = 1024 * 1024


class Tone(NamedTuple):
    pitch: int
    start_s: float
    end_s: float
    beat: Fraction
    beats: Fraction


def tones(events, ppq: int) -> list[Tone]:
    """Read merged delta ticks. Tempo changes affect seconds, never the notated beat lengths."""
    if ppq <= 0:
        raise ValueError("Use MIDI with ticks per quarter note.")
    tick, seconds, tempo = 0, 0.0, 500000
    active, notes = {}, []
    for msg in events:
        tick += msg.time
        seconds += msg.time * tempo / (ppq * 1_000_000)
        if msg.type == "set_tempo":
            if msg.tempo <= 0:
                raise ValueError("Invalid MIDI tempo.")
            tempo = msg.tempo
        if msg.type not in ("note_on", "note_off") or msg.channel == 9:
            continue
        key = (msg.channel, msg.note)
        if msg.type == "note_on" and msg.velocity:
            if key in active:
                raise ValueError("Overlapping copies of one pitch on one channel. Review separate stems.")
            if len(active) + len(notes) >= MAX_NOTES:
                raise ValueError("Review passages of at most 2048 pitched notes each.")
            active[key] = (tick, seconds)
        else:
            if key not in active or active[key][0] >= tick:
                raise ValueError("Unmatched note-off or zero length note.")
            start, onset = active.pop(key)
            notes.append(Tone(msg.note, onset, seconds, Fraction(start, ppq), Fraction(tick - start, ppq)))
    if active or not notes:
        raise ValueError("Expected complete pitched notes. Check note-offs and percussion-only regions.")
    return sorted(notes, key=lambda n: (n.start_s, n.pitch, n.end_s))


def read_score(path: Path):
    import mido

    if path.suffix.lower() not in (".mid", ".midi") or not path.is_file():
        raise ValueError("Supply a local .mid or .midi file.")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or not data.startswith(b"MThd"):
        raise ValueError("Use a Standard MIDI file up to 1 MiB.")
    midi = mido.MidiFile(file=BytesIO(data))
    if midi.type not in (0, 1):
        raise ValueError("Independent type 2 tracks have no shared timeline.")
    # compose.py reserves the 'slices' region for sample triggers, not tonal pitches.
    tracks = [t for t in midi.tracks if t.name != "slices"]
    notes = tones(mido.merge_tracks(tracks), midi.ticks_per_beat)
    return notes, {"sha256": hashlib.sha256(data).hexdigest(), "notes": len(notes),
                   "pitch_range": [min(n.pitch for n in notes), max(n.pitch for n in notes)],
                   "last_note_end_s": max(n.end_s for n in notes)}


def tonality(notes: list[Tone]) -> dict:
    from music21 import note, stream

    if len({n.pitch % 12 for n in notes}) < 3:
        return {"status": "insufficient_pitch_classes"}
    score = stream.Stream()
    for item in notes:
        event = note.Note()
        event.pitch.midi = item.pitch
        event.quarterLength = item.beats
        score.insert(item.beat, event)
    key = score.analyze("key")
    if key.correlationCoefficient is None or not math.isfinite(key.correlationCoefficient):
        return {"status": "indeterminate"}
    return {"status": "estimate", "tonic": key.tonic.name, "mode": key.mode,
            "correlation": float(key.correlationCoefficient)}


def compare(reference: list[Tone], candidate: list[Tone]) -> dict:
    import numpy as np
    from mir_eval.transcription import precision_recall_f1_overlap

    def arrays(notes):
        return (np.array([(n.start_s, n.end_s) for n in notes], dtype=float),
                np.array([440 * 2 ** ((n.pitch - 69) / 12) for n in notes], dtype=float))

    ref, take = arrays(reference), arrays(candidate)
    result = {}
    for name, ratio in (("with_offsets", 0.2), ("onsets_and_pitch", None)):
        values = precision_recall_f1_overlap(*ref, *take, onset_tolerance=0.05, pitch_tolerance=50.0,
                                             offset_ratio=ratio, offset_min_tolerance=0.05)
        result[name] = dict(zip(("precision", "recall", "f1", "average_overlap"), map(float, values), strict=True))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("score", type=Path, help="candidate out/score.mid")
    parser.add_argument("--reference", type=Path, help="approved score on the same time origin")
    parser.add_argument("--notes-only", action="store_true", help="compare notes without importing music21")
    args = parser.parse_args(argv)
    if args.notes_only and not args.reference:
        parser.error("--notes-only requires --reference")
    try:
        notes, report = read_score(args.score)
        if not args.notes_only:
            report["key"] = tonality(notes)
        if args.reference:
            ref, report["reference"] = read_score(args.reference)
            report["comparison"] = compare(ref, notes)
        print(json.dumps(report, indent=2, allow_nan=False))
    except ImportError as exc:
        parser.error(f"Missing optional local dependency {exc.name}. See score_review.md.")
    except (OSError, ValueError, EOFError, OverflowError) as exc:
        parser.error(str(exc) or "Invalid MIDI score.")


if __name__ == "__main__":
    main()
