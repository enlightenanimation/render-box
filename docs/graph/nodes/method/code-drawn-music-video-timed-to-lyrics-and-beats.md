# Draw a whole music video in code as a function of time

Method · `method:code-drawn-music-video-timed-to-lyrics-and-beats`

One web page draws every frame from t, staged on lyric timings and beats, with one canvas per shot, seeded randomness, user stops at lyrics, style, character sheet, storyboard and sketch, then headless frame capture and the original song.

- Source: https://github.com/win-hao/music-mv (music-mv/SKILL.md, music-mv/examples/*/scene.html)
- Also called: animated music video, code drawn mv, lyric video in code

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

- alternative to [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`): both render a seeded page as a pure function of time; this adds lyric-and-beat staging and ten drawn styles
- part of [music-mv](../repo/win-hao--music-mv.md) (`repo:win-hao/music-mv`)
- requires [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
