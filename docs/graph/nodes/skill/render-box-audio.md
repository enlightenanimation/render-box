# render-box-audio

Render Box skill · `skill:render-box-audio`

Check RMS, peak level, band energy and CLAP reference similarity. Compose, render, measure and gate film sound on Render Box without hearing it (cue sheet, mido MIDI, FluidSynth with the MuseScore General SoundFont, librosa and beat_this, EBU R128 loudness with FFmpeg, the audio sheet and the mix gate). Load it before you write a music cue, render or mix a stem, or claim anything about how a film sounds.

- Source: skills/render-box-audio/SKILL.md

## Links

- uses [audio.clean](../op/audio.clean.md) (`op:audio.clean`): skills/render-box-audio/SKILL.md:150 names audio.clean
- uses [audio.fx](../op/audio.fx.md) (`op:audio.fx`): skills/render-box-audio/SKILL.md:21 names audio.fx
- uses [audio.loudness](../op/audio.loudness.md) (`op:audio.loudness`): skills/render-box-audio/SKILL.md:20 names audio.loudness
- uses [audio.measure](../op/audio.measure.md) (`op:audio.measure`): skills/render-box-audio/SKILL.md:20 names audio.measure
- uses [audio.process](../op/audio.process.md) (`op:audio.process`): skills/render-box-audio/SKILL.md:12 names audio.process
- uses [audio.restore](../op/audio.restore.md) (`op:audio.restore`): skills/render-box-audio/SKILL.md:148 names audio.restore
- uses [audio.separate](../op/audio.separate.md) (`op:audio.separate`): skills/render-box-audio/SKILL.md:122 names audio.separate
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-audio/SKILL.md:85 names audio.transcribe
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-audio/SKILL.md:78 names ffmpeg.run
- uses [measure.audio_match](../op/measure.audio_match.md) (`op:measure.audio_match`): skills/render-box-audio/SKILL.md:32 names measure.audio_match
- uses [media.evidence](../op/media.evidence.md) (`op:media.evidence`): skills/render-box-audio/SKILL.md:24 names media.evidence
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-audio/SKILL.md:67 names media.probe
- uses [mix.build](../op/mix.build.md) (`op:mix.build`): skills/render-box-audio/procedure.md:9 names mix.build
- uses [music.beats](../op/music.beats.md) (`op:music.beats`): skills/render-box-audio/SKILL.md:19 names music.beats
- uses [music.sections](../op/music.sections.md) (`op:music.sections`): skills/render-box-audio/SKILL.md:19 names music.sections
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-audio/SKILL.md:12 names sandbox.run
- uses [sound.measure](../op/sound.measure.md) (`op:sound.measure`): skills/render-box-audio/SKILL.md:36 names sound.measure
- uses [beat-this](../tool/beat-this.md) (`tool:beat-this`): skills/render-box-audio/SKILL.md:3 names beat_this
- uses [beat_this-final0](../tool/beat-this-final0.md) (`tool:beat-this-final0`): skills/render-box-audio/SKILL.md:3 names beat_this
- uses [beat_this-small0](../tool/beat-this-small0.md) (`tool:beat-this-small0`): skills/render-box-audio/SKILL.md:3 names beat_this
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): skills/render-box-audio/SKILL.md:3 names ffmpeg
- uses [fluidsynth](../tool/fluidsynth.md) (`tool:fluidsynth`): skills/render-box-audio/SKILL.md:3 names FluidSynth
- uses [h5py](../tool/h5py.md) (`tool:h5py`): skills/render-box-audio/SKILL.md:144 names h5py
- uses [lavasr-denoiser](../tool/lavasr-denoiser.md) (`tool:lavasr-denoiser`): skills/render-box-audio/SKILL.md:150 names LavaSR
- uses [lavasr-v2-enhancer](../tool/lavasr-v2-enhancer.md) (`tool:lavasr-v2-enhancer`): skills/render-box-audio/SKILL.md:150 names LavaSR
- uses [librosa](../tool/librosa.md) (`tool:librosa`): skills/render-box-audio/SKILL.md:3 names librosa
- uses [mido](../tool/mido.md) (`tool:mido`): skills/render-box-audio/SKILL.md:3 names mido
- uses [musescore-general-soundfont](../tool/musescore-general-soundfont.md) (`tool:musescore-general-soundfont`): skills/render-box-audio/SKILL.md:3 names MuseScore General
- uses [numba](../tool/numba.md) (`tool:numba`): skills/render-box-audio/SKILL.md:18 names numba
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-audio/recipes.md:106 names numpy
- uses [opentimelineio](../tool/opentimelineio.md) (`tool:opentimelineio`): skills/render-box-audio/SKILL.md:41 names OTIO
- uses [pyloudnorm](../tool/pyloudnorm.md) (`tool:pyloudnorm`): skills/render-box-audio/SKILL.md:23 names pyloudnorm
- uses [sadie-ii-d2-48k](../tool/sadie-ii-d2-48k.md) (`tool:sadie-ii-d2-48k`): skills/render-box-audio/SKILL.md:144 names sadie-ii-d2-48k
- uses [soxr](../tool/soxr.md) (`tool:soxr`): skills/render-box-audio/SKILL.md:144 names soxr
- uses [vocos](../tool/vocos.md) (`tool:vocos`): skills/render-box-audio/SKILL.md:150 names vocos
