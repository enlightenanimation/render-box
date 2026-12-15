# Lane toolkit: music: what Render Box does today, and what is not available yet

Music in Render Box is written as text (MIDI regions, synthesis patches, cue sheets) and rendered by code. A hosted closed generator also exists for whole songs. This sheet lists what is there, what it cannot do, and what to adopt.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `music.midi` | Compiles MIDI regions written as text into one MIDI file and checks them. | No pattern language: every note is written out. No chord symbols, no humanised timing. |
| `music.render` | Plays MIDI regions through FluidSynth soundfonts, sfizz SFZ instruments and Surge XT (surgepy); one stem per instrument, then the sum. | No other plugin instruments, no effect inserts, no parameter automation, no sidechain between stems. Few sampled instruments are mapped. |
| `score.from_cuts` | Solves the music's tempo from a locked picture cut so bars meet the hard hits. | The reverse case: it does not find beats in an existing song. |
| `sound.cues` | Resolves a cue sheet (music, ambience, hit) onto the shared timeline. | Placement only; it makes no sound. |
| `sound.design` | Designed sounds from code with no samples (whooshes, hits, risers, tones). | No sampled or recorded sources; no layer model per sound. |
| `sound.patch` | Runs a Pure Data vanilla patch offline for synthesis as text. | Pd vanilla lacks many unit generators (granular, physical models, spectral). No SuperCollider, Csound or Faust. |
| `sound.resample` | Trim, varispeed, reverse and re-pitch one bounce, as a sampler does. | Pitch and time move together: no stretch without pitch change. |
| `mix.build` | Mixes lanes (dialogue, music, foley, ambience) with gains, pans, fades, ducking, a room send, masking check and a look-ahead limiter to a loudness profile (film -27, broadcast -23, streaming -16, social -14 LUFS). | No per-clip or per-lane EQ, compressor or colour effects. No mastering to a reference. |
| `sound.measure`, `audio.measure` | Loudness, peak and band-energy checks on a render. | No beat, tempo, key or section reading. |
| `measure.audio_match` | Scores a sound against a text prompt or another sound (CLAP). | A similarity score, not a description. |
| Library | incompetech (1,443 CC-BY tracks), VCSL (4,231 CC0 samples), Sonic Pi samples (206 CC0), a public-domain grand piano. | No impulse responses. Most VCSL samples have no SFZ map, so `music.render` cannot play them. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **Beat This!** (MIT / MIT (the README states code and published weights are MIT; some training data is copyrighted)): Beats, downbeats, bars and tempo curve of any song. Already in the sandbox image; the operation wraps it and adds checks. Proposed as: New operation `music.beats`. Size: 78 MB full, 8 MB small. Spec `03-beat-this`.
- **python-audio-separator (with Demucs htdemucs)** (MIT / per model; htdemucs MIT): Vocals, drums, bass, other; later dialogue, music, effects. Proposed as: New operation `audio.separate`. Size: not read (about 0.1 GB a model expected). Spec `04-python-audio-separator`.
- **MSAF** (MIT / no weights): Section boundaries and repeat labels (A, B, A) by classical methods. Proposed as: New operation `music.structure`. Size: 0. Spec `24-msaf`.
- **All-In-One music structure analyzer** (MIT / read and not settled: the README states no licence for the weights (trained on the Harmonix Set)): Section boundaries and labels (verse, chorus, bridge). Proposed as: New operation `music.structure`. Size: not read. Spec `06-all-in-one-structure`.
- **isobar** (MIT / none): Pattern composition in Python (Euclidean rhythms, Markov chains, scales) straight to MIDI. Proposed as: Package in the image. Size: tiny. Spec `12-isobar`.
- **Virtuosity Drums and sfzinstruments CC0 kits** (CC0 / none): An acoustic drum kit, upright bass and upright piano for `music.render`. Proposed as: Package in the image. Size: not read (sample sets are large). Spec `13-cc0-acoustic-kits`.
- **Matchering 2.0** (GPL-3.0 / none): Masters a mix to a reference track's loudness, tone and width. Proposed as: New operation `music.master`. Size: small. Spec `14-matchering`.
- **DawDreamer** (GPL-3.0 / none): Any open VST3 instrument or effect, Faust code, automation and sidechain, offline. Proposed as: New operation (wider `music.render`). Size: small. Spec `15-dawdreamer`.
- **SuperCollider non-realtime + Supriya** (GPL-3.0 server as its own program; MIT client / none): Hundreds of synthesis units, scored from Python, rendered offline. Proposed as: Wider `sound.patch`. Size: small. Spec `16-supercollider-supriya`.
- **Walzer** (MIT; bundled sounds keep their own terms / none): Songs as short pattern files rendered to WAV by a small engine; seamless loops. Proposed as: New operation `music.pattern`. Size: small. Spec `17-walzer`.
- **NLA Midi Copier and MIDI To Visuals** (GPL-3.0-or-later / none): MIDI notes place Blender actions, so picture follows the score. Proposed as: Blender extension. Size: tiny. Spec `18-nla-midi-copier`.
- **Basic Pitch** (Apache-2.0 / Apache-2.0): Audio to MIDI notes (hummed melody, piano roll from audio). Proposed as: New operation `music.transcribe`. Size: 0.02 GB. Spec `20-basic-pitch`.
- **symusic, music21, tonal, PyChord, Scribbletune, MidiTok** (MIT or BSD / none): Fast MIDI arithmetic in seconds; key and voice-leading checks; chord symbols; JavaScript patterns. Proposed as: Package in the image. Size: tiny. Spec `26-miditok`.
- **torchcrepe, PyWORLD** (MIT / MIT): Steadier pitch curves; pitch correction by code. Proposed as: Wider operation. Size: small. Spec `25-torchcrepe`.

Found and licence-clear, with no spec written yet:

- **VCSL instruments** (CC0 / none; already held): SFZ maps for samples already in the library. No spec yet.
- **Csound** (LGPL-2.1 / none; small): A second text synthesis language with a large public instrument body. No spec yet.
- **sfx-skill** (MIT / none; none): A four-layer model (attack, body, weight, tail) for every designed sound. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### legostin/smashcut/skills/studio-music-as-code/SKILL.md (MIT)

What it teaches that we lack: a whole order of work for scoring a video in code when the agent cannot hear.

1. Write a one-line brief: mood, where the reveal is, whether there is voice-over, target length. Read the cut times and the voice-over word windows first.
2. Choose genre, tempo and key; fit the tempo to the picture's cuts. Ours: `score.from_cuts` solves the tempo from the hard-hit frames.
3. Write an energy curve, one value from 0 to 1 per section: intro of 2 to 4 bars, a change every 4 or 8 bars, the drop on the reveal, a composed ending.
4. Compose in this order: progression, voice leading, bass, arpeggio or comp, melody as a motif, groove. An arrangement step decides which layers play per section and adds transitions. Ours: MIDI regions in `music.midi`, cues in `sound.cues`.
5. Mix: each instrument on a channel with volume, pan and a high-pass; sidechain for pumping layers; master to -14 LUFS. Ours: `mix.build` lanes, `duck`, profile.
6. Verify by measurement, never by "sounds good": loudness, true peak, spectrum against the genre, dynamics, and static loops. Fix the worst class of fault first, re-render, **at most three passes**, then report the remaining flags with numbers. Ours: `sound.measure`, `audio.measure`.
7. The final message gives the curve, key, tempo and the measured verdict, and says it was measured, not heard.

Pitfalls it names: a mono synth fails when notes are triggered out of time order, so queue every trigger and sort before rendering; declare a tail in seconds after the last bar for reverb; seed all randomness; the beat map declared in the score is the same one the pictures sync to (one source of timing).

Agent loop: define the look (brief, energy curve), write source, render, judge and compare (measured report, three passes).
Does not transfer: its Tone.js runtime and helper names; we render MIDI regions with `music.render`, not a browser.

### vanities/toaster-strudel strudel-arrangement, strudel-transitions (GPL-3.0, studied, nothing copied)

Arrangement rules, as numbers an agent can check against `sound.measure` per section:

- Sketch the energy arc before any section: low, rising, peak, valley, rising, peak, receding.
- A peak only reads as a peak if something before it was truly quiet. The commonest fault is every section at one loudness. Pull intros and breakdowns down by removing voices and lowering gains.
- Put the first big climax at 50 to 65 percent of the length. A second peak must differ in timbre or register, not only in level.
- Section lengths in multiples of 8 bars; intro, breakdown and outro 16 to 32 bars in dance forms, build 8 to 16. Change one thing every 8 bars (a pattern, a filter position, one layer in or out).
- In the build, drop the snare for the last two bars and let a riser carry them; the short silence before the kick returns is free impact.
- In some genres the drop is sparser than the build (kick and bass alone after dense layers).
- At a seam, either match the level (carry the bed across at the same gain and let the new layer be the only new energy) or break it on purpose (a beat of near-silence, then the full entry). Never an accidental jump.
- Automate something toward each boundary, timed so it resolves exactly at the change: a filter opening, a gain swell, growing delay feedback that the next section clears.

Agent loop: define the look (the arc), add complexity (one change per 8 bars), judge (section loudness spread).
Does not transfer: Strudel syntax; map layers to MIDI regions and cue entries, ramps to `mix.build` fades and `sound.design` sweeps.

### vanities/toaster-strudel strudel-mixing (GPL-3.0, studied, nothing copied)

A frequency plan our mix guidance lacks:

- Every voice owns a band. High-pass whatever does not need lows (a hat needs nothing below about 800 Hz; a pad nothing at 40 to 80 Hz). Cut before boosting.
- 200 to 500 Hz collects mud: cut non-bass voices there.
- Kick fundamental about 50 to 65 Hz, bass fundamental about 80 to 120 Hz; favour each in its own pocket and tune the kick to the track's root.
- A pure sine sub disappears on phones and laptops, whose speakers stop near 100 to 150 Hz; turning it up does nothing. Put harmonics in the 150 to 400 Hz band. From the bass skill, read in full, five ways: a triangle wave low-passed near 700 Hz; a saw low-passed near 600 Hz; the same note doubled an octave up at lower gain (the most reliable); light saturation on the body layer, not the sub; or frequency modulation of a sine. A bass is two layers: sub (20 to 80 Hz, sine or triangle) and body (80 to 200 Hz, saw or square).
- The kick's click at 2 to 5 kHz is what cuts through; do not low-pass it away.
- Everything below about 150 to 200 Hz stays centred.
- Per voice aim for -18 to -12 dBFS average and peaks no hotter than -6 dBFS before the sum; fix a hot mix on the voices, not on the master. Deliver at -14 LUFS for streaming.
- Vary hit gains; identical velocity on every hit sounds mechanical.

Agent loop: write source (per-voice high-pass and level in the regions or lanes), judge (`audio.measure` band energy per stem; our `mix.build` masking check).
Does not transfer: Strudel's effect names.

### vanities/toaster-strudel strudel-test (GPL-3.0, studied, nothing copied)

A judging step for music the agent cannot hear, in two stages:

1. Cheap first: a parse or structure check of the source with no render. Ours: `music.midi` compiles and checks with no audio.
2. Then render to WAV and measure four things, each against a reference card for the style: spectral flatness (noisiness or harshness; a pure tone is near zero and noisy hats raise it), spectral centroid (brightness; warm around 900 to 1,200 Hz, shrill above about 2,500 Hz), peak (healthy about 0.6 to 0.95 of full scale; under 0.5 too soft; 0.98 or more clipping), and the ratio of loudest to quietest section (a real arc is many times, a flat track near one).

Pitfalls: whole-track numbers are skewed by quiet intros and reverb tails, so also measure per section and compare the card with the peak section; a noisy quiet section is fixed by adding tonal content, not by turning it down, because flatness does not change with level; never run two renders that write the same output path.

Agent loop: render, judge and compare.
Does not transfer: its scripts. Checked in ops.py: no operation measures spectral flatness or centroid. `sound.measure` gives loudness, peak and checks; the two spectral numbers need a `sandbox.run` script (numpy) and are a candidate addition to `sound.measure`.

### vanities/toaster-strudel strudel-automation (GPL-3.0, studied, nothing copied)

Slow movement as a compositional tool: a parameter that moves over 0.5 to 2 bars is heard as tremolo or wobble; over 4 to 8 bars as phrasing; over 16 to 32 bars as the track transforming. Use periods that share no common factor (11, 13, 16) so layers never lock into one repeating cycle. Sweep frequencies on an exponential scale, gains on a linear one. Smooth noise gives drift that never repeats; a ramp gives one-way builds.

Agent loop: add complexity. Ours: envelopes and sweeps in `sound.design` and `sound.patch`, fades in `mix.build`.

### jeremyruppel/claude-collider songwriting and arrange-tape (MIT)

Part-writing rules to state in the skill:

- Repeat a phrase, then change one thing (a note, a rhythm, an octave, a rest).
- Leave rests; do not fill every subdivision.
- Keep registers apart: bass in octaves 2 to 3, chords and pads 3 to 4, melody 4 to 5.
- If one part sits on the beat, another syncopates; parts that all hit together blur.
- Follow a dense section with a sparse one, staccato with sustained.
- Its house rule bans the four-chord I-V-vi-IV loop and its rotations in favour of modal interchange, chromatic mediants and suspended chords. Treat that as a default for originality, not a law.

Arrangement as data: a list of `[section name, bars, active elements]`, and the player starts and stops elements by comparing each section's list with the previous one. Standard shapes: dance (intro, build, drop, break, second drop, outro), ambient (emerge, develop, peak, dissolve), hip-hop (intro, verse, hook, verse, hook, outro). Plan the table before writing code.

    // jeremyruppel/claude-collider, MIT
    [\intro, 8, [\kick, \hat]],
    [\build, 8, [\kick, \hat, \bass, \rim]],
    [\drop, 16, [\kick, \hat, \bass, \rim, \lead, \pad]],

Agent loop: define the look (section table), write source.
Ours: the same table generates `music.midi` regions (one per element per section) and `sound.cues` entries; `score.from_cuts` supplies the bar grid.
Does not transfer: live start and stop of running patterns.

### conorluddy/vcr/skills/supercollider/SKILL.md (Apache-2.0)

The recipe an offline SuperCollider render needs, should it enter the image (it is not there today; `sound.patch` runs Pure Data):

- `sclang -D file.scd` runs headless; the file builds a `Score` of timed messages (`d_recv` to load the instrument, `g_new`, `s_new` per note) and calls `Score.recordNRT`, which runs `scsynth -N` with no sound device.
- Set `Score.program` to the `scsynth` binary explicitly. Never start the editor binary from a script. Wrap the call in a timeout.
- Every instrument frees itself (`doneAction: 2`).
- Reruns were byte-identical on the author's one tested setup (version 3.14.1, one sine instrument, 48 kHz 16-bit stereo); its own frame-count check failed by 64 frames, so length must be measured, not assumed.

Agent loop: render (one trigger from source to WAV).
Does not transfer: its repository commands. GPL-3.0 program, run as its own process like Pure Data.

### vecnode/text-to-sc supercollider-synthdefs (MIT)

One rule worth lifting into every synthesis sheet: **start from a shelf, then vary.** The pack ships sixteen known-good instruments (gong, FM bell, plucked string, three drums, pad, formant voice, organ, grain cloud, drone, noise texture and others), each one file that names the single DSP idea it rests on and is already at a level that does not clip. The agent reads one, changes a ratio or a decay, and re-renders, instead of deriving FM from nothing. It also separates four failure stages (source, compile, load, play) so an error is debugged at the right one.

Agent loop: look up (the shelf) before write source; add complexity by varying.
Ours: a shelf of `sound.patch` patches and `sound.design` recipes with the same one-idea header; `music.render` already has named instruments.
Does not transfer: its live server tools.

### bitwize-music-studio/claude-ai-music-skills mastering-engineer (CC0-1.0)

Mastering as a preset of named fields, by genre, that a future mastering profile could take (today `mix.build` has four loudness profiles and a limiter, and `audio.process` one loudness target with a fixed -1.5 dBTP and range 11; neither takes EQ, compression or de-ess fields): loudness (`target_lufs`, `target_lra`), EQ cuts in the high-mids and highs, a low shelf, a sub-bass cut frequency, compression (ratio, threshold, attack, release, mix, make-up), optional multiband with two crossovers, mid-side EQ, stereo width with a bass-mono frequency, de-essing, limiter look-ahead and release, a DC filter, and output bit depth with dither. Its examples: a dark electronic preset at -12 LUFS with ratio 2.0, an ambient one at -16 LUFS with ratio 1.2. Presets merge field by field over a base.

Agent loop: write source (the preset is text in the world state), render, judge.
Does not transfer: its hosted-song workflow and its service-specific terms.
