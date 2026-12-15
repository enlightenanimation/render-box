# image.anime_fx

Render Box operation · `op:image.anime_fx`

The drawn effects of anime and manga as frames, in numpy on CPU, to lay over a plate or a render.

- Source: ops.py (OPS['image.anime_fx'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.anime_fx, 动漫特效叠加

## Guidance

The drawn effects of anime and manga as frames, in numpy on CPU, to lay over a plate or a render. kind speed_lines: tapered streaks sliding along angle degrees (default 0, left to right), a new place each held frame; focus_lines: radial concentration lines that thin to nothing round a clear centre, redrawn each held frame; impact: whole frames alternating dark and light, each with focus lines in the other colour, the hit flash (2 to 4 frames); sparkle: four-point stars that grow and fade. frames (default 12) and hold (default 2, on twos) set the timing; density (default 60) is how many lines (stars: a tenth of it); colours lists the ink then the paper for impact (#rrggbb; default black and white); width and height default to 1920 by 1080. Every kind but impact is transparent where nothing is drawn. Pin them to footage with video.point_track and ffmpeg.run overlays. Writes out/frames/0001.png and on, and out/fx.json (each frame's share of ink). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for speed lines, focus lines and anime effects frames. Not for painted looks: use image.paint.

## Choice

- Best for: speed lines, focus lines and anime effects frames
- Not for: painted looks
- Instead: `image.paint`
- Costs: cpu on cpu, start 45.0 s, 2 s per image (estimate)
- Limits: whole frames alternating dark and light, each with focus lines in the other colour, the hit flash (2 to 4 frames); each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1200 s
- Evidence (best_for, row): ops.py OPS['image.anime_fx'] guidance
- Evidence (costs, estimate): design estimate, not a live call: up to 200 numpy line masks a 1080p frame
- Evidence (limits, row): ops.py OPS['image.anime_fx'] params and guidance
- Evidence (instead, row): ops.py OPS['image.paint'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.anime_fx: its guidance names numpy
- uses [pin](../tool/pin.md) (`tool:pin`): ops.py row image.anime_fx: its guidance names pin

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Speed lines (manga and anime convention)](https://en.wikipedia.org/wiki/Speed_lines) · Reviewed 2026-12-14 · image.anime_fx draws the conventional speed lines, focus (concentration) lines, impact frames and sparkles as transparent frames; the shapes are Render Box's own numpy code.
  **Limit** · Generated lines follow fixed rules; a key animator's hand-drawn effect has timing and shapes chosen for the shot.
