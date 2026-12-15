# render-box-sound-synthesis

Render Box skill · `skill:render-box-sound-synthesis`

Render MIDI stems, resample slices, synthesise impacts, sync contact Foley and spatialise sound. Synthesise effects, drones and chiptune cues from code on Render Box with sandbox.run (Csound, SuperCollider's scsynth in non-real-time mode, Chirp, and pretty-midi for note files), with no SoundFont needed. Load it when a person wants a sound made from a score or a script rather than played from a General MIDI bank, after render-box-audio has set the cue sheet.

- Source: skills/render-box-sound-synthesis/SKILL.md
- Also called: Anticipatory Music Transformer, MIDI infill, SFZ mapping, Surge XT patch, electronic arrangement, mir_eval note comparison, music21 key detection, note onset precision, orchestral voicing, sampler velocity layers, score review, 乐谱校验, 交响乐编曲, 旋律续写, 调性分析, 音符比对

## Links

- uses [audio.measure](../op/audio.measure.md) (`op:audio.measure`): skills/render-box-sound-synthesis/lane-music.md:19 names audio.measure
- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-box-sound-synthesis/SKILL.md:50 names audio.process
- uses [audio.separate](../op/audio.separate.md) (`op:audio.separate`): skills/render-box-sound-synthesis/lane-music.md:28 names audio.separate
- uses [foley.events](../op/foley.events.md) (`op:foley.events`): skills/render-box-sound-synthesis/SKILL.md:104 names foley.events
- uses [measure.audio_match](../op/measure.audio_match.md) (`op:measure.audio_match`): skills/render-box-sound-synthesis/lane-music.md:20 names measure.audio_match
- uses [mix.build](../op/mix.build.md) (`op:mix.build`): skills/render-box-sound-synthesis/SKILL.md:74 names mix.build
- uses [music.beats](../op/music.beats.md) (`op:music.beats`): skills/render-box-sound-synthesis/lane-music.md:27 names music.beats
- uses [music.midi](../op/music.midi.md) (`op:music.midi`): skills/render-box-sound-synthesis/SKILL.md:70 names music.midi
- uses [music.render](../op/music.render.md) (`op:music.render`): skills/render-box-sound-synthesis/SKILL.md:71 names music.render
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-sound-synthesis/SKILL.md:3 names sandbox.run
- uses [score.from_cuts](../op/score.from_cuts.md) (`op:score.from_cuts`): skills/render-box-sound-synthesis/SKILL.md:73 names score.from_cuts
- uses [sound.cues](../op/sound.cues.md) (`op:sound.cues`): skills/render-box-sound-synthesis/lane-music.md:14 names sound.cues
- uses [sound.design](../op/sound.design.md) (`op:sound.design`): skills/render-box-sound-synthesis/SKILL.md:101 names sound.design
- uses [sound.measure](../op/sound.measure.md) (`op:sound.measure`): skills/render-box-sound-synthesis/SKILL.md:72 names sound.measure
- uses [sound.patch](../op/sound.patch.md) (`op:sound.patch`): skills/render-box-sound-synthesis/SKILL.md:66 names sound.patch
- uses [sound.resample](../op/sound.resample.md) (`op:sound.resample`): skills/render-box-sound-synthesis/SKILL.md:68 names sound.resample
- uses [sound.spatial](../op/sound.spatial.md) (`op:sound.spatial`): skills/render-box-sound-synthesis/SKILL.md:108 names sound.spatial
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-sound-synthesis/lane-music.md:37 names Blender
- uses [chirp](../tool/chirp.md) (`tool:chirp`): skills/render-box-sound-synthesis/SKILL.md:3 names chirp
- uses [csound](../tool/csound.md) (`tool:csound`): skills/render-box-sound-synthesis/SKILL.md:3 names csound
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-sound-synthesis/SKILL.md:130 names ffmpeg
- uses [fluidsynth](../tool/fluidsynth.md) (`tool:fluidsynth`): skills/render-box-sound-synthesis/lane-music.md:12 names FluidSynth
- uses [librosa](../tool/librosa.md) (`tool:librosa`): skills/render-box-sound-synthesis/SKILL.md:129 names librosa
- uses [matchering](../tool/matchering.md) (`tool:matchering`): skills/render-box-sound-synthesis/lane-music.md:33 names matchering
- uses [mido](../tool/mido.md) (`tool:mido`): skills/render-box-sound-synthesis/SKILL.md:83 names mido
- uses [musescore-general-soundfont](../tool/musescore-general-soundfont.md) (`tool:musescore-general-soundfont`): skills/render-box-sound-synthesis/SKILL.md:72 names MuseScore General
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-sound-synthesis/SKILL.md:129 names numpy
- uses [pd](../tool/pd.md) (`tool:pd`): skills/render-box-sound-synthesis/lane-music.md:16 names pd
- uses [pretty-midi](../tool/pretty-midi.md) (`tool:pretty-midi`): skills/render-box-sound-synthesis/SKILL.md:3 names pretty-midi
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-sound-synthesis/SKILL.md:59 names python3
- uses [scipy](../tool/scipy.md) (`tool:scipy`): skills/render-box-sound-synthesis/score_review.md:14 names scipy
- uses [sfizz_render](../tool/sfizz-render.md) (`tool:sfizz-render`): skills/render-box-sound-synthesis/SKILL.md:147 names sfizz_render
- uses [supercollider-scsynth](../tool/supercollider-scsynth.md) (`tool:supercollider-scsynth`): skills/render-box-sound-synthesis/SKILL.md:22 names supercollider-scsynth
- uses [surgepy](../tool/surgepy.md) (`tool:surgepy`): skills/render-box-sound-synthesis/SKILL.md:147 names surgepy
- uses [tone](../tool/tone.md) (`tool:tone`): skills/render-box-sound-synthesis/SKILL.md:31 names Tone.js
- uses [torch](../tool/torch.md) (`tool:torch`): skills/render-box-sound-synthesis/amt.md:11 names PyTorch
- uses [transformers](../tool/transformers.md) (`tool:transformers`): skills/render-box-sound-synthesis/amt.md:12 names transformers
- uses [vcsl-instruments](../tool/vcsl-instruments.md) (`tool:vcsl-instruments`): skills/render-box-sound-synthesis/SKILL.md:147 names vcsl-instruments

## Linked from

- [Write a soundtrack as a Python score played by CC0 instrument samples](../method/score-video-music-with-cc0-sampled-instruments.md) (`method:score-video-music-with-cc0-sampled-instruments`) alternative to this
