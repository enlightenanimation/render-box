# Stage 6, `prep-<shot>`: roto, paint and clean plates

**For.** Separate what must stay in front, and remove rigs, wires, markers and dust, so comp starts from clean
layers. **Takes** the plate and the track. **Hands to** `comp-<shot>` (and `assets-anim` when a matte guides
animation).

**Make.**
- Mattes for every person or object in `crosses`: `video.segment {video, prompts, frame}` prompted on a clear
  frame; `video.matte_refine {video, matte}` for hair, fur and blurred edges; `video.remove_background` when the
  whole subject is cut out of a static background.
- Clean plates: `video.inpaint` with the mask clip (`grow`, `feather`), or a median over stabilised frames when the
  background is seen at some point; `image.inpaint` for one held frame.
- Tracked shapes from the matchmove (`video.point_track` points) when a hand-drawn garbage matte must follow.

**Settings.** `max_frames` covers the shot's range plus handles, or the clip is split at a cut and joined after.

**Check.** Watch in motion at full rate and at 200 per cent on the edge: no crawl, no lag on fast edges; the inpaint's
`flicker` within its reported limit; outside the masks `measure.visual` against the plate is same.

**The world holds** prompts, frames chosen and mask parameters; mattes and clean plates in named storage.

**Usual failures.** Hard segment edges on hair; a mask that lags a fast edge; inpainting close parallax with moving
water or leaves (plan a CG or element fix instead); foreground forgotten, found only in comp.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I remove a microphone stand through a clip?" "Soft hair matte from a hard mask?"

**Sources.** Studio: Foundry Nuke RotoPaint and Inpaint pages (roto, rig removal, tracked strokes). Practice: an
open ingest tool running roto, matte and clean plate in that order before the solve; an open Nuke pipeline with
prep and roto-paint as separate task folders. See [../SOURCES.md](../SOURCES.md).
