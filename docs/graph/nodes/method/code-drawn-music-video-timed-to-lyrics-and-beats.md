# Draw a whole music video in code as a function of time

Method · `method:code-drawn-music-video-timed-to-lyrics-and-beats`

One web page draws every frame from t, staged on lyric timings and beats, with one canvas per shot, seeded randomness, user stops at lyrics, style, character sheet, storyboard and sketch, then headless frame capture and the original song.

- Source: https://github.com/win-hao/music-mv/blob/cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3/music-mv/SKILL.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/wish-motion/skills)
- Also called: animated music video, code drawn mv, lyric video in code
- 'animated music video' also names, in rank order: `skill:render-box-music-video`, `pipeline:music-video`

## When to use

A song needs an animated or lyric MV in a chosen drawn style without video models or clip-stitching tools.

## Decide

Choose a style (pixel, collage, crayon, diorama, ink wash, shadow puppet, ukiyo-e, risograph, rubber hose, one line, or learned from a reference video); one lyric line, one picture of its meaning.

## Inputs

Song file, timed lyrics (or Whisper transcription), beat analysis, style and format choices.

## Method

1) Analyse the song: timed lyrics, BPM, sections, mood. 2) Pick style with sample frames. 3) Draw a character sheet. 4) Storyboard and sketch, stopping for approval. 5) Write the page so frame = f(t) with fixed seeds; background, characters and props on one canvas per shot; transitions move within the canvas. 6) Capture frames with headless Chrome, encode, mux the song. 7) Measure rhythm with a script and review a contact sheet each version; keep every delivered version.

## Expected artifact

An MP4 MV plus its index.html, song analysis and review sheets.

## Check

Rhythm script shows cuts and motion peaks on beats; contact sheet shows each lyric's meaning; same t renders the same frame.

## Failure clue

Ghosting from overlaid separately rendered characters, whole-screen dissolves, push-pull wobble, unrequested on-screen text.

## Provenance

https://github.com/win-hao/music-mv (music-mv/SKILL.md, music-mv/examples/*/scene.html)

## Links

- part of [music-mv](../repo/win-hao--music-mv.md) (`repo:win-hao/music-mv`): method:code-drawn-music-video-timed-to-lyrics-and-beats provenance names 'win hao music mv'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in win-hao/music-mv at cb36ccb0b01b: music-mv/examples/collage/scene.html names 'ffmpeg'
