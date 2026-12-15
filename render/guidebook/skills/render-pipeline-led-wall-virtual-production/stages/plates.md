# Stage 3, `plates`: background plates for 2D playback

**For.** Film or render plates that can be played on the wall, for driving scenes, train windows and other moving
backgrounds. **Takes** `scope.json` (the `2d` sequences) and the wall specification. **Hands to** `ingest`.

**Make.**
- `plates/spec.json` for a plate shoot: synchronised camera array, each camera at least 3840x2160, 10-bit 4:2:2 or
  better, at least 25 degrees of overlap between neighbours, stitched height about a quarter above the wall's so the
  frame can move; lenses chosen with the supervisors and the director of photography.
- When plates are supplied or rendered: check them against the same spec, then stitch and conform to the wall's
  input size.

**Operations.** `media.probe` (size, bit depth, rate); `video.stabilize` for unwanted shake; `sandbox.run` with
OpenCV to stitch the array; `blender.render` when the plate is rendered from a scene; `media.transcode` to the
playback codec; `media.verify`.

**Check.** Every plate meets the spec: size, bit depth from `media.probe`, overlap measured on the stitch, stitched
height at least the wall's plus about 25 per cent, no visible seam on a frame sheet at the seam lines.

**The world holds** the spec, the stitch script and the plate manifest.

**Usual failures.** Low capture resolution or lens distortion showing as moire or soft faults on the wall; too
little overlap to stitch; plates exactly the wall's height, so nothing can be reframed.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I steady hand-held footage?" "How do I check a file's bit depth?"

**Sources.** Studio: Netflix plate capture and conform (array, resolution, bit depth, overlap, height). See
[../SOURCES.md](../SOURCES.md).
