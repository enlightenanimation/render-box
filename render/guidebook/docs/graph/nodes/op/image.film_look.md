# image.film_look

Render Box operation · `op:image.film_look`

Film-stock looks computed by code, with no trained weights.

- Source: ops.py (OPS['image.film_look'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.film_look, 胶片质感

## Guidance

Film-stock looks computed by code, with no trained weights. look names one of eight: warm_negative, cool_negative, print_contrast, slide_vivid, faded_archive, night_tungsten, bw_soft, bw_hard. Each is our own tone curve, black level, saturation and shadow and highlight tints, named for the kind of stock it resembles, not measured from a maker's data. Writes out/look.cube (33 points by default, or 17 or 65) for video.grade, FFmpeg lut3d or any editor, and out/look.json with the look's numbers. image names a picture, up to 3840x2160, and adds out/look.png: the look with halation (0 to 1, default 0.3: bright areas bleed a red-orange glow) and grain (0 to 1, default 0.3, strongest in the mid-tones; grain_size 1 to 4 px; the same seed gives the same grain). strength (0 to 1, default 1) mixes the look with the input. video names a clip instead (up to 1920x1080 and 120 s): the whole look on every frame in one call, as out/look.mp4 (H.264, sound copied), each frame with its own grain draw so the grain moves. A LUT holds the colour only, so the cube alone in video.grade or ffmpeg.run gives no grain. Apply to display-referred frames, after the grade is balanced; read the result with measure.grade. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for eight coded film-stock looks. Not for matching a reference grade: use video.grade_match.

## Choice

- Best for: eight coded film-stock looks
- Not for: matching a reference grade
- Instead: `video.grade_match`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: image names a picture, up to 3840x2160, and adds out/look; grain_size 1 to 4 px; video names a clip instead (up to 1920x1080 and 120 s); wall 900 s
- Evidence (best_for, row): ops.py OPS['image.film_look'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy pass over a 33-point lattice and one picture
- Evidence (limits, row): ops.py OPS['image.film_look'] params and guidance
- Evidence (instead, row): ops.py OPS['video.grade_match'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row image.film_look: its guidance names ffmpeg

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg lut3d filter](https://ffmpeg.org/ffmpeg-filters.html#lut3d) · Reviewed 2026-12-13 · image.film_look writes out/look.cube, a 3D LUT that video.grade, FFmpeg lut3d and editors read.
  **Limit** · Each look is our own tone curve and tints, named for the kind of stock it resembles; none is measured from a film maker's data.
