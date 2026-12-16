# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Design the lower third first; its move becomes the idea every piece repeats. Otherwise: designing the opener first and bolting on the rest. Source: https://www.youtube.com/watch?v=etemwff6LTQ
- Reverse the entrance in time for the exit; parent all layers to one control. Otherwise: animating a separate exit. Source: https://www.youtube.com/watch?v=etemwff6LTQ
- Deliver PNG frames until alpha output is proved; `media.transcode` has no pixel-format setting and `web.capture` writes H.264. Otherwise: promising alpha video.
- Test the longest expected name and role; the plate must size to the text. Otherwise: testing lower thirds with a short name only. Source: https://www.fiverr.com/categories/video-animation/video-intro-and-outro
- Reduce the reference to primitives: a grid of tiles pivoted on an edge, flipped by a moving field. Otherwise: building a 3D opener as one complex model. Source: https://www.youtube.com/watch?v=rGB4eJqKG0A
- 3 to 5 seconds; viewers leave during long intros. Otherwise: long openers. Source: https://www.reddit.com/comments/1rrxukn

## Common failures and their fixes

- Pieces do not look like one family. Fix: tokens file first; contact sheet at the end.
- Long names overflow. Fix: plates sized from measured text; test the longest name.
- Dirty alpha (dark fringes). Fix: render with straight alpha or premultiply correctly, then check on bright footage.
- Opener too long. Fix: 3 to 5 seconds; viewers skip longer ones.
- Transition hides the cut badly. Fix: mark the fully covered frame and state it in the delivery note.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/motion-skills `lower-thirds` (MIT).**
- Not verified: no alpha, WebM-with-alpha or ProRes 4444 output was found in ops.py, so transparent delivery is a gap to build or to confirm.
- The deliverable is a file with an alpha channel laid over footage the graphic never sees. Streaming tools take VP9 WebM with alpha; editors take ProRes 4444 `.mov`; H.264 MP4 has no alpha and needs a stated ground colour.
- Defaults: 1920x1080, 30 fps, about 8 s (under 1 s in, 5 to 6 s hold, 0.5 s out), lower left, silent.
- Every pixel at least 5% in from each edge (6% used). Name about 50 to 80 px tall at 1080p, role about half.
- First and last frames are empty, so the clip never pops in an edit.
- Words are never cut: shrink a long name to its box; size every wipe to the widest thing it reveals; test the longest entry.
- Keep the person's spelling and punctuation; never invent a title.
- Checks before delivery: fonts loaded (no fallback), transparency present (decode a frame from the hold), empty first and last frame, title-safe, timing; then look at the hold over a checkerboard, a dark and a light ground.
- **Loop position:** define the look (defaults and safe area), judge (the five checks).
- Master online beds to the channel's own released music, never to a broadcast reference. Otherwise: -23 LUFS beds sound weak online.
