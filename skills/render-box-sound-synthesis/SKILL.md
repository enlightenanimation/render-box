---
name: render-box-sound-synthesis
description: "Render MIDI stems, resample slices, synthesise impacts, sync contact Foley and spatialise sound. Synthesise effects, drones and chiptune cues from code on Render Box with sandbox.run (Csound, SuperCollider's scsynth in non-real-time mode, Chirp, and pretty-midi for note files), with no SoundFont needed. Load it when a person wants a sound made from a score or a script rather than played from a General MIDI bank, after render-box-audio has set the cue sheet."
---

# Sound synthesis on Render Box

Read `render-box-audio` first: it owns the cue sheet, the stems, the loudness numbers and the mix gate, and it says
how to work without hearing. Check the host's operation list for each sound call. You cannot listen, so every
claim about a sound is a number from a tool or a picture of it, never "it sounds right". A sound that does not land
is redone as a sound; a caption or text on a frame never fixes it (frames are film, not slides).

The command-line tools in the table run in `sandbox.run` with a `bash` entry on the **open image only**. These tools belong
to the image's second tool group, whose build runs one small check of each tool; the recipes here have not been run.
Probe first: `ls /usr/bin/csound /usr/bin/scsynth /opt/tools/chirp`.

## Where the tools are

| Tool | How you call it | Good for |
| --- | --- | --- |
| csound 6.18 | `csound -d -W -o out/pad.wav pad.csd` | pads, drones, filtered tones, effects, from a score file |
| supercollider-scsynth 3.13 | `scsynth -o 2 -N score.osc _ out/nrt.wav 48000 WAV int16` | many voices from an OSC score (non-real-time) |
| chirp | `chirp build /opt/tools/chirp/examples/basics.cx.js --out out --no-preview` | game sounds and chiptune from a `.cx.js` script; writes WAV |
| pretty-midi | `/opt/tools/ml/bin/python`, `import pretty_midi` | write, read and analyse MIDI files (notes, tempo, piano roll) |

`scsynth` is a GPL program: start it only as its own process, never load it into anything. There is no `sclang`, so a
SuperCollider voice needs a hand-written SynthDef file and a binary OSC score, and no ready writer is shipped here: use Csound. pretty-midi's own SoundFont was deleted and there is no `pyfluidsynth`, so its
`synthesize` and `fluidsynth` methods do not work: render its MIDI with the `fluidsynth` program as `render-box-audio`
describes.

## Tone.js in a browser

On the open image, check for `/opt/tools/vendor/tone/Tone.js` from the npm package `tone`.
Serve a copy beside your page and load `<script src="./Tone.js"></script>`. Check `window.Tone.Offline`,
render the cue with `Tone.Offline` and read the buffer with `getChannelData(0)`. Save the audio separately
for the mix. Frame capture does not record Web Audio. The package includes no sample sets.

## Fast paths

1. **A Csound cue** ([`recipe.sh`](recipe.sh)): `sandbox.run {runtime: "bash", entry: "recipe.sh", argv: ["10"]}` with
   input `recipe.sh`. It writes a `.csd` (48 kHz, `ksmps = 32`, two channels, `0dbfs = 1`; three `vco2` voices through
   a `moogladder` filter, the image's own check) and renders `out/pad.wav`. Change the instrument and the score lines
   `i <instr> <start> <length> <p4...>`; the start times are seconds from the cue's start.
2. **A chiptune or game effect**: copy one of the three examples in `/opt/tools/chirp/examples/` (`basics`,
   `ambience`, `theme`, each `.cx.js`), change it, and run `chirp build`. Read the example first: the script format is
   Chirp's own and this skill does not restate it. Run all three examples once to see what a build writes.
3. **A written score**: build the notes with `pretty_midi` (`PrettyMIDI(initial_tempo=120)`, `Instrument(program=0)`,
   `Note(velocity, pitch, start, end)`, `pm.write(path)`), then reopen with `PrettyMIDI(path)` and count notes: the
   image's check wrote 2,000 notes and read back 2,000.
4. **Then**: bring the file to the stem format with `audio.process {audio, format: "wav", sample_rate: 48000,
   bit_depth: "32f"}` and carry on with `render-box-audio` step 5 on.

## Mini music production, orchestration and electronic composition

Use [compose.py](compose.py) to write editable MIDI regions. Run it locally with Python 3. It only writes
source JSON into a new directory. Read the skill for each subsequent operation before requesting a quote.

```sh
python3 compose.py cue --style hybrid --tonic D --scale minor --bars 8 --bpm 112 --progression 1 6 3 7 --motif 0 2 4 1
```

- For an orchestra, select `orchestra`. Cello carries the bass, viola moves through the chord, horn accents
  the phrase, violin states a motif and flute answers. The numbers in the progression are scale degrees
  from 1 to 7. The four motif numbers count diatonic steps from each bar's root. Edit individual notes by ID.
- For electronic music, select `electronic`. The pulse uses a Surge XT synthesizer. Adjust
  `music/pulse.surge.json` and keep the bass, lead and channel-10 drums separate. Use `sound.patch` for
  a custom Pure Data synth. Check that the chosen host supports each engine and patch parameter.
- For sample chopping, use `sound.resample` on cleared audio. Pass its `slices.json` as `--slices` and
  stage the matching `bank/instrument.sfz` with `bank/slices/*.wav`. The sampler uses the reported keys.
- Give the region paths and `music/tempo.json` to `music.midi`. Fix every region problem. For
  `music.render` add the patch and sample inputs at their relative paths. Check the dry stems with
  `sound.measure` for tempo, onsets and peak level. Credit the MuseScore General soundfont when used.
  Use `score.from_cuts` to place hit points against picture, then recompile with the revised tempo map.
  Use `mix.build` to balance stems, retaining headroom for dialogue.

For a new melodic answer inside a pitched General MIDI part, use the optional
[Anticipatory Music Transformer adapter](amt.md). It writes a replacement region locally,
preserves the notes outside the selected beats and can measure repeated warm calls.
It requires separately provisioned weights and has no hosted operation.

After `music.midi`, use the [optional offline score review](score_review.md) to estimate tonality with music21
or compare note pitch, onset and duration against a cleared MIDI reference with mir_eval.
The [Python attachment](score_review.py) reads compiled scores through Mido and requires no sound bank.

## From MIDI regions to a playable sample bank

Use [sample banks](sample_bank.md) for cleared multisamples, pitch centers, velocity layers and sfizz orchestral
or drum kits. Keep the source credits and sample hashes with the instrument.

1. Give `music.render` ordered `regions` files in `studio.midi_region.v1` and the matching `tempo` map.
   Pick a GM program, packaged instrument, supplied soundfont, SFZ with its sample paths, or Surge patch.
   Check the region ids, timing and instrument names in `out/report.json`. If a stem is missing, check its
   sample paths and patch parameters. Verify `out/render.wav` with `sound.measure` and keep the dry stems.
2. To play slices, send a bounce as `audio` to `sound.resample`. Set the trim window. Use `rate` or
   `semitones` to change speed and pitch together, `stretch` for time alone. Choose `slice` by transients
   or by grid with `bpm`. Check `duration_error_ms`, slice boundaries and keys in `out/slices.json`.
   Increase sensitivity for fewer transient cuts. Return `out/instrument.sfz` with all referenced slices.

## Effects, contact sounds and spatial audio

- For original effects, pass `sound.design` a `design` JSON file containing `sounds` with stable ids, seeds,
  lengths in `length_s` and a `kind` of impact, whoosh, riser or boom. Choose an impact material or sweep
  frequencies. Check audibility, duration and peak in `out/metrics.json` before using the individual WAVs.
- For timed impacts, give `foley.events` contact `events` measured at stride 1 and a `map` assigning body
  names to materials and alphabetised material pairs to samples or designs. Inspect `out/hits.json` for
  low impulses and closely spaced hits that were combined. Check mapping, dropped contacts, clipping and
  frame offset at the delivery fps in `out/metrics.json` before mixing `out/foley.wav`.
- For headphones or first-order AmbiX, use `sound.spatial` with a `spatial` file containing audio paths and
  timed source and listener keys. A previs `dump` can supply camera and subject motion. Choose `format`
  as `binaural`, `foa` or `both`. Check direction and peak blockers in `out/metrics.json`. Investigate
  sudden path jumps, sources held beyond their keys and gain trims over 6 dB before using the spatial WAVs.

## Mistakes people make

- **Digital silence.** A cue that ends and then nothing is a gate failure in `render-box-audio`; leave room tone
  under it.
- **Clipping.** Csound's `0dbfs = 1` means a sample of 1.0 is full scale. The recipe's three voices at 0.2 sum to 0.6
  before its filter. Set amplitudes so the sum stays under 1, then measure the peak.
- **A cut-off tail.** Score times are seconds, and the render ended with the score (the image's 10 s score gave a
  10 s file). For a tail, make the note longer than the cue needs and trim it later.
- **Expecting a General MIDI sound.** None of these has the MuseScore SoundFont in it. A "piano" is a Csound
  instrument you built.

## Check a synthesised stereo cue

- Length: `ffprobe` the WAV against the cue's frames divided by fps (the image check allowed 0.1 s on 10 s).
- Channels and rate: 48 kHz, stereo.
- Pitch you asked for: the loudest FFT bin of a steady section sits at the note's frequency (the image check
  required the 440 Hz peak within 2 Hz for scsynth). Use `librosa` or numpy from `/opt/tools/ml/bin/python`.
- Loudness: `ffmpeg -nostats -i out/pad.wav -filter_complex ebur128=peak=true -f null -`, read `I` and the true peak.
- Not silent, not clipped: the measured peak is above digital zero and below full scale.
- Costs the repository states (amd64): Csound 0.0407 CPU seconds an output second, scsynth 0.0065, Chirp 0.123.

## Cannot do

Use `render-box-speech` for spoken lines. These calls render offline. For sampled instruments use `music.render`
with a supplied bank or the image’s library. Faust is excluded because of an AGPL component.

## Do not

- Do not run `scsynth` for a single tone when Csound does it in a page of text.
- Do not skip the numbers above and hand over a cue because the file exists.
- Do not use a loudness figure you did not measure on the delivered file.

## Choosing and checking image components

For a sampled passage choose an SFZ instrument from `vcsl-instruments` and render MIDI with `sfizz_render`. For a synthesized part use `surgepy` and keep patch settings with the score. If the start is silent check note range and velocity. Leave release time after the final note and measure the tail before trimming.

More in this folder: [`lane-music.md`](lane-music.md) (music: today and not available yet).
