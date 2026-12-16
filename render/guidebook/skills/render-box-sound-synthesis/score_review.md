# Review a score and compare notes

Use [score_review.py](score_review.py) to estimate a cue's key or compare a MIDI transcription with an
approved reference. This optional local attachment needs no weights, synthesis, network or hosted operation.
Runtime depends on the passage and local environment. No benchmark is claimed.

1. Write or edit regions with [compose.py](compose.py). Keep the note IDs stable.
2. Send the regions and matching tempo map through `music.midi`. Resolve the problems in `out/regions.json`
   and save the derived `out/score.mid`. Keep reference and candidate on the same timeline.
3. Run the checks you need. Review the JSON on standard output. Correct the original regions and tempo map,
   then compile again.

Use Python 3.11 or later and a local environment with `mido`. Add `music21` for key estimation.
Add `mir_eval` and its NumPy and SciPy dependencies for reference comparison.

```sh
python3 score_review.py out/score.mid
python3 score_review.py out/score.mid --reference approved/score.mid
python3 score_review.py out/score.mid --reference approved/score.mid --notes-only
```

The first command estimates tonality. The second also compares notes. The last skips music21.
Each file must be type 0 or 1 Standard MIDI with ticks per quarter note, at most 1 MiB and 2,048 pitched
notes. Separate longer passages or overlapping copies of one pitch on the same channel into stems.
Channel 9 percussion (zero-based) and the `slices` track from the composer are excluded. For custom
trigger tracks, compile only the pitched regions. Pedal, bends, loudness, instrument identity and the sound
of the render are outside the comparison.

## Reading the result

- `key` uses the written durations in quarter beats. Its correlation describes the fit to a key profile.
  A modulation or short motif can mislead it. Fewer than three pitch classes returns an insufficient-data
  status. Check the intended tonic and scale against `music/tempo.json`.
- `comparison` uses each file's own tempo changes to compute seconds. Precision measures the fraction of
  candidate notes matched. Recall measures the fraction of reference notes recovered. F1 combines them.
  Average overlap describes how well matched intervals cover one another.
- Both comparisons allow 50 ms onset error and 50 cents pitch error. `with_offsets` also checks release
  timing within the larger of 50 ms and 20 percent of reference duration. If `onsets_and_pitch` scores
  higher, inspect written lengths and cutoffs. If both scores fall, check alignment, tempo and transposition.

Use cleared scores only. The adapter builds an in-memory stream from MIDI events. It ships no corpus,
examples or third-party music. [music21 code](https://github.com/cuthbertLab/music21/blob/master/LICENSE)
is BSD-3-Clause and [its corpus has separate restrictions](https://music21.org/music21docs/about/about.html).
[Mido](https://github.com/mido/mido/blob/main/LICENSE) and
[mir_eval](https://github.com/mir-evaluation/mir_eval/blob/main/LICENSE.txt) use MIT licenses.
See the upstream [key analysis](https://music21.org/music21docs/usersGuide/usersGuide_15_key.html),
[MIDI timing](https://mido.readthedocs.io/en/stable/files/midi.html) and
[note matching](https://mir-eval.readthedocs.io/latest/api/transcription.html) guides.
