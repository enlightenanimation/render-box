---
name: render-box-sound-synthesis
description: Synthesise effects, drones and chiptune cues from code on Render Box with sandbox.run (Csound, SuperCollider's scsynth in non-real-time mode, Chirp, and pretty-midi for note files), with no SoundFont needed. Load it when a person wants a sound made from a score or a script rather than played from a General MIDI bank, after render-box-audio has set the cue sheet.
---

# Sound synthesis on Render Box

Read `render-box-audio` first: it owns the cue sheet, the stems, the loudness numbers and the mix gate, and it says
how to work without hearing. This skill only adds three more ways to make a cue's audio. You cannot listen, so every
claim about a sound is a number from a tool or a picture of it, never "it sounds right". A sound that does not land
is redone as a sound; a caption or text on a frame never fixes it (frames are film, not slides).

No op of its own. Everything runs in `sandbox.run` with a `bash` entry, on the **open image only**. These tools belong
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

## Mistakes people make

- **Digital silence.** A cue that ends and then nothing is a gate failure in `render-box-audio`; leave room tone
  under it.
- **Clipping.** Csound's `0dbfs = 1` means a sample of 1.0 is full scale. The recipe's three voices at 0.2 sum to 0.6
  before its filter. Set amplitudes so the sum stays under 1, then measure the peak.
- **A cut-off tail.** Score times are seconds, and the render ended with the score (the image's 10 s score gave a
  10 s file). For a tail, make the note longer than the cue needs and trim it later.
- **Expecting a General MIDI sound.** None of these has the MuseScore SoundFont in it. A "piano" is a Csound
  instrument you built.

## Prove it

- Length: `ffprobe` the WAV against the cue's frames divided by fps (the image check allowed 0.1 s on 10 s).
- Channels and rate: 48 kHz, stereo.
- Pitch you asked for: the loudest FFT bin of a steady section sits at the note's frequency (the image check
  required the 440 Hz peak within 2 Hz for scsynth). Use `librosa` or numpy from `/opt/tools/ml/bin/python`.
- Loudness: `ffmpeg -nostats -i out/pad.wav -filter_complex ebur128=peak=true -f null -`, read `I` and the true peak.
- Not silent, not clipped: the measured peak is above digital zero and below full scale.
- Costs the repository states (amd64): Csound 0.0407 CPU seconds an output second, scsynth 0.0065, Chirp 0.123.

## Cannot do

No sampled instruments, no vocals, no speech (`render-box-speech`), no real-time performance, no sound from a
description: you write the instrument and the score. No faust (left out of the image over an AGPL part).

## Do not

- Do not run `scsynth` for a single tone when Csound does it in a page of text.
- Do not skip the numbers above and hand over a cue because the file exists.
- Do not use a loudness figure you did not measure on the delivered file.
