# Worked source: Screen or sign replacement, smallest useful version

A phone or laptop screen in a handheld clip gets a page animation. Uses only operations that exist today; the tracking runs as a script in `sandbox.run` until a planar-track operation exists. Written, not run.

World source files: `insert.html` (the page to show, any page sized to the screen's aspect), `corners.json` (four corners on frame 1), `track_and_insert.py` (this folder).

Recipe of calls, in order:
1. `media.probe` on the clip: size, frame rate, frame count.
2. `video.frames` on the clip: `frames/frame_%04d.png`.
3. `web.capture` of `insert.html` at the clip's `fps` and length (`seconds`), then `video.frames` on the result: `insert/frame_%04d.png`.
4. Optional, when a hand crosses the screen: `video.segment` with a prompt for the hand, masks saved as `mattes/`.
5. `sandbox.run` with `track_and_insert.py` and the folders above.
6. `ffmpeg.run` to encode `out/frame_%04d.png` with the clip's audio copied.
7. `measure.visual` between `out/check_0001.png` and each later check image, inside the screen's ring.

Acceptance: `worst_drift` in `track.json` under 6 grey levels (the ring holds still when warped back); the insert's corners stay within 1 px of the bezel on check frames; no insert pixels over the hand; insert black level above zero.

Lessons built in: track the bezel, never the blank screen; match against frame 1 so drift does not accumulate; lift blacks and keep some real glare; composite in linear light. Not handled: a curved or bending surface (needs point tracks), motion blur on fast moves, and screen-door moire.
