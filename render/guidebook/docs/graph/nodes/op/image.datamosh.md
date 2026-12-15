# image.datamosh

Render Box operation · `op:image.datamosh`

Datamosh across a cut, computed on frames in numpy on CPU: the pixels of one held frame are dragged by the motion of the frames after it, the melt a player shows when the key frame at a cut is lost.

- Source: ops.py (OPS['image.datamosh'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.datamosh, 数据损坏转场

## Guidance

Datamosh across a cut, computed on frames in numpy on CPU: the pixels of one held frame are dragged by the motion of the frames after it, the melt a player shows when the key frame at a cut is lost. No bitstream is edited, so the result is the same on every encoder. frames names 3 to 120 pictures of one size, in order: the end of the first shot, then the second shot. hold (default 1) is the last clean frame, counted from 1; the frame after it repeats it, and each later frame moves what is on screen by the block motion found between that frame of the second shot and the one before. length is how many frames the effect lasts (default to the end; 10 to 40 reads as a mosh); after it the clean frames return. block (8, 16 or 32 px, default 16) is the size of a dragged square and search (default 8) how many px a block may move a frame: fast motion needs a larger search and costs more. Cut frames with video.frames first and join the result with ffmpeg.run. Writes out/frames/0001.png and on, and out/datamosh.json (the mean move of each moshed frame). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a datamosh melt across a cut. Not for clean transitions: use video.transition.

## Choice

- Best for: a datamosh melt across a cut
- Not for: clean transitions
- Instead: `video.transition`
- Costs: cpu on cpu, start 45.0 s, 4 s per image (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.datamosh'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a block search of 289 places a 1080p frame
- Evidence (limits, row): ops.py OPS['image.datamosh'] params and guidance
- Evidence (instead, row): ops.py OPS['video.transition'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.datamosh: its guidance names numpy

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Datamosh](../style/glitch-crt-and-y2k-screen--datamosh.md) (`style:glitch-crt-and-y2k-screen/datamosh`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Block-matching algorithm](https://en.wikipedia.org/wiki/Block-matching_algorithm) · Reviewed 2026-12-14 · image.datamosh finds each block's motion by exhaustive search on the summed absolute difference, as a video encoder's motion estimation does, then moves the held frame's pixels by it. The search is Render Box's own numpy code.
  **Limit** · An exhaustive block search costs the square of the search range and finds no motion larger than it. The result imitates a lost key frame; no compressed stream is edited.
