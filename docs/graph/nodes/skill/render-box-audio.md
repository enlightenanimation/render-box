# render-box-audio

Render Box skill · `skill:render-box-audio`

Check RMS, peak level, band energy and CLAP reference similarity. Compose, render, measure and gate film sound on Render Box without hearing it (cue sheet, mido MIDI, FluidSynth with the MuseScore General SoundFont, librosa and beat_this, EBU R128 loudness with FFmpeg, the audio sheet and the mix gate). Load it before you write a music cue, render or mix a stem, or claim anything about how a film sounds.

- Source: skills/render-box-audio/SKILL.md

## Links

- uses [audio.measure](../op/audio.measure.md) (`op:audio.measure`): skills/render-box-audio/SKILL.md:32 names audio.measure
- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-box-audio/SKILL.md:15 names audio.process
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-audio/SKILL.md:89 names audio.transcribe
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-audio/SKILL.md:82 names ffmpeg.run
- uses [measure.audio_match](../op/measure.audio_match.md) (`op:measure.audio_match`): skills/render-box-audio/SKILL.md:36 names measure.audio_match
- uses [media.evidence](../op/media.evidence.md) (`op:media.evidence`): skills/render-box-audio/SKILL.md:28 names media.evidence
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-audio/SKILL.md:71 names media.probe
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-audio/SKILL.md:14 names sandbox.run
- uses [sound.measure](../op/sound.measure.md) (`op:sound.measure`): skills/render-box-audio/SKILL.md:40 names sound.measure
- uses [beat-this](../tool/beat-this.md) (`tool:beat-this`): skills/render-box-audio/SKILL.md:3 names beat_this
- uses [beat_this-final0](../tool/beat-this-final0.md) (`tool:beat-this-final0`): skills/render-box-audio/SKILL.md:3 names beat_this
- uses [beat_this-small0](../tool/beat-this-small0.md) (`tool:beat-this-small0`): skills/render-box-audio/SKILL.md:3 names beat_this
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-audio/SKILL.md:3 names ffmpeg
- uses [fluidsynth](../tool/fluidsynth.md) (`tool:fluidsynth`): skills/render-box-audio/SKILL.md:3 names FluidSynth
- uses [h5py](../tool/h5py.md) (`tool:h5py`): skills/render-box-audio/SKILL.md:150 names h5py
- uses [librosa](../tool/librosa.md) (`tool:librosa`): skills/render-box-audio/SKILL.md:3 names librosa
- uses [mido](../tool/mido.md) (`tool:mido`): skills/render-box-audio/SKILL.md:3 names mido
- uses [musescore-general-soundfont](../tool/musescore-general-soundfont.md) (`tool:musescore-general-soundfont`): skills/render-box-audio/SKILL.md:3 names MuseScore General
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-audio/recipes.md:106 names numpy
- uses [opentimelineio](../tool/opentimelineio.md) (`tool:opentimelineio`): skills/render-box-audio/SKILL.md:45 names OTIO
- uses [pyloudnorm](../tool/pyloudnorm.md) (`tool:pyloudnorm`): skills/render-box-audio/SKILL.md:27 names pyloudnorm
- uses [sadie-ii-d2-48k](../tool/sadie-ii-d2-48k.md) (`tool:sadie-ii-d2-48k`): skills/render-box-audio/SKILL.md:150 names sadie-ii-d2-48k
- uses [soxr](../tool/soxr.md) (`tool:soxr`): skills/render-box-audio/SKILL.md:150 names soxr
- uses [tone](../tool/tone.md) (`tool:tone`): skills/render-box-audio/SKILL.md:65 names tone
