# Explainer: smallest useful version (written, not run)

Files: `beats.json` (script and timings), `index.html` (three scenes), plus `timeline.js`, a copy of `../timeline.js`.

Recipe, in order:
1. `audio.speak` with a script of the three lines of `beats.json`: the voice take.
2. `audio.transcribe` on the take: word times. Rewrite `start`, `end` and `reveal_at` in `beats.json` from them (a reveal lands 1 to 2 frames before the word it illustrates).
3. `web.snapshot` at each `reveal_at` time plus 0.5 s: the storyboard stills. Fix layout here.
4. `measure.layout` on each still: no overlap, labels at least 4% of frame height.
5. `web.capture` (`fps` 30, `seconds` 11.5).
6. `mix.build` with the voice take, then `ffmpeg.run` to lay the mix under the capture.

Acceptance for this version: every label passes `measure.layout`; each reveal holds at least one second before the next; the film's length equals the voice take's within 0.2 s.

Unconfirmed: whether `fetch('beats.json')` works for a local file in the capture browser (if not, inline the JSON in a script tag); whether the capture waits for a timeline registered after a fetch; the script shape of `audio.speak` and the mix file of `mix.build` were not exercised. The science in the sample script is the standard account and is there only as filler text.
