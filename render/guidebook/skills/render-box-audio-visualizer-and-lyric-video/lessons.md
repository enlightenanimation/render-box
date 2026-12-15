# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Analysing audio live in the page makes renders differ from run to run. Analyse once to a file and let the picture read it by frame number. Source: https://developer.mozilla.org/en-US/docs/Web/API/AnalyserNode
- Speech recognisers give word times that drift on long audio; users advise chunking with overlap. For lyrics, match the recognised words to the supplied text and keep the supplied spelling. Source: https://www.reddit.com/r/speechtech/comments/1q09mhw/
- Expecting FFmpeg's `showwaves` or `showcqt` in the service: `ffmpeg.run` refuses every visualizer filter. Draw the waveform in the page or shader. Source: https://ffmpeg.org/ffmpeg-filters.html#showwaves
- Using `measure.audio_match` to prove the picture follows the sound: it only compares sounds. Correlate per-frame luma with the feature in a script.
- Raw spectrum bins make the bars twitch and the bass dominate. Use log-spaced bands, per-band normalisation, attack of one frame and a release of about eight. Source: https://en.wikipedia.org/wiki/Mel_scale
- Words that appear after they are sung read as broken, words slightly early read as fine. Lead each line by about 0.15 s and never show a word late. Source: https://en.wikipedia.org/wiki/Karaoke
- A loop whose length is not a whole number of bars jumps at the join. Pick the window on bar lines and make every animated phase complete whole cycles. Source: https://en.wikipedia.org/wiki/Loop_(music)

## Common failures and their fixes

- **Everything reacts to everything.** The picture shivers and reads as noise. Fix: one feature per property, three to five rows.
- **Picture lags the sound.** The analysis window centres late or the release is too long. Fix: centre STFT frames on the video frame time; check lag by cross-correlation.
- **Bars pinned at full or barely moving.** Raw energies were used. Fix: per-band percentile normalisation and a log amplitude scale (clip to a 60 dB range).
- **Lyrics appear late.** Whisper word times trail sung onsets. Fix: lead by 0.15 s and align on the vocal stem.
- **Wrong words on screen.** Transcription was shown instead of the supplied lyric. Fix: timing from audio, spelling from the user's text only.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From vanities/toaster-strudel blender-music-video (GPL-3.0, studied, nothing copied).**
- Agent loop: write source, render.

**From Dracowyn/ai-music-video-skill and bitwize-music-studio lyric-video (licence not stated; CC0-1.0).**
- For lyric video:
- Every line and word on screen names its **anchor** (the sung word's time, or a beat) and a snapping rule; count the **reads** per line against its duration.
- Blockers to check before any render (from the CC0 skill's plan step): no approved take of the song; the track is instrumental, so there are no words to show; no cover or base image; no mastered audio (then say which audio the video carries).
- Shapes are 16:9, 1:1 and 9:16; default 16:9 unless named.
- Agent loop: define the look, judge (blockers first).
- Ours: `audio.transcribe` gives word times (plain transcription of sung words is weaker than of speech; forced alignment against known lyrics is the better route and has a spec); `measure.layout` checks the text frames.
- Does not transfer: both skills' hosted video services.
- Run Basic Pitch on a separated stem, not the full mix. Otherwise: drums and chords come back as stray notes on the piano roll.
