---
name: render-box-cutout-inpaint
description: Cut a subject out of a picture with image.cutout from a mask (made by image.remove_background or image.segment), and fill a masked hole with the lama-fp32 inpainting model in sandbox.run on Render Box. Load it before you need transparent cut-outs, clean plates with an object removed, or alpha you can measure.
---

# Cut-outs and inpainting on Render Box

Read `render-box` first for the call flow. A cut-out is the picture plus a mask turned into alpha. The op that does
that, `image.cutout`, makes no mask itself: a mask comes from another op, or from you. Frames are film, not slides:
these steps make plates and props that a shot is built from, not text or interface on a frame.

## Keep a real portrait intact

For a person against a new background, keep the approved foreground. The optional
[portrait package](portrait_pack.md) uses [portrait_pack.py](portrait_pack.py) to prepare files for
`sandbox.run`. It needs consent and a pinned MODNet checkpoint. Review hair edges and flicker.
Use a tracked mask when continuity matters. Repainting a face can change apparent age and likeness.

## Where each piece comes from

| Piece | Op or tool | You get |
| --- | --- | --- |
| A mask for one subject, no prompt | `image.remove_background` | `out/cutout.png` (RGBA) and `out/mask.png` |
| Masks for named things | `image.segment` | `out/mask_NN.png`, `out/object_NN.png`, `out/objects.json` |
| Alpha from any mask you hold | `image.cutout` | `out/cutout.png` |
| Fill a hole (remove an object) | `image.inpaint` | `out/filled.png`, every pixel outside the grown mask unchanged |
| The subject cut out through a whole shot, no prompt | `video.remove_background` | `out/matte.mp4`, `out/cutout.mp4` (over green), `out/report.json` with `flicker`; give the source and the matte to `video.alpha` for alpha |
| Remove an object from a whole shot | `video.inpaint` | `out/removed.mp4`, `out/report.json` with `flicker` and `outside_hole_max_abs_diff` |

## The fastest correct paths

1. **One subject, one call.** `image.remove_background {image: "photo.png"}`. The default model is `birefnet-general`;
   `birefnet-general-lite`, `isnet-general-use` and `u2net` are the other choices. `alpha_matting: true`
   refines hair and fur edges. The call already writes the cut-out; use `image.cutout` only when you need to change the
   mask first (shrink, invert, feather).
2. **Named things.** `image.segment {image: "room.png", labels: ["lamp", "chair"]}` finds boxes by label and cuts each
   with SAM 2.1 small. Or send `prompts.json` (`{"objects": [{"box": [x1,y1,x2,y2]}]}` or `{"objects": [{"points": [[x,y]],
   "point_labels": [1]}]}`, one entry per object; label 1 keeps a point, 0 leaves it out) and name it in `prompts`. Give exactly one of `labels` and `prompts`.
3. **Edit then cut.** `image.cutout {image: "photo.png", mask: "mask.png", feather: 3}`. White in the mask keeps the
   pixel, black makes it transparent. `invert: true` flips that. `feather` (0 to 64) is a blur radius in pixels on the mask.
   A mask of a different size is resized to the image's, so send one at the image's size if the edge matters.
4. **Remove an object.** Segment it (path 2), then fill the hole with LaMa in a bash `sandbox.run`. See
   [`recipes.md`](recipes.md); the script reads the model's input shapes first and pastes the fill back only where the
   mask is white, so the rest of the picture keeps its original pixels.

## Mistakes people make

- **A mask with the wrong sense.** White keeps. A mask that marks the thing to remove in white keeps that thing
  and drops the rest: send `invert: true` if you wanted the opposite.
- **Feathering the hole.** For inpainting, grow the mask a few pixels (dilate) so the fill covers the object's edge halo;
  `feather` on `image.cutout` is for alpha, not for the hole.
- **Several objects in one `labels` call, then expecting one mask.** `image.segment` writes one mask per object (up
  to `max_objects`, at most 16). Merge the ones you want yourself.
- **Using the whole inpainted picture.** The model reads a fixed-size square (the build check feeds 512 by 512), so
  its output has less detail than a large original. Composite the fill back through the mask.

## How to prove it

- **Alpha is measurable.** In a `sandbox.run` python entry (Pillow and numpy), open `cutout.png`, take the alpha
  channel and print the share of pixels with alpha above 127. Compare that share with what you can see in the picture:
  a subject that fills a third of it and reports almost none or almost all is a wrong mask. Print the bounding box of non-zero alpha and compare it with the box you expect.
- **Halo.** Composite the cut-out on a flat colour unlike the background (magenta, then white) and look at both. Fringes
  of the old background show on one of them.
- **Fill.** Compare the filled picture with the original under the mask's black area: the mean absolute difference
  there must be 0. Inside the mask, look: no ghost outline, no repeated texture of the removed object.
- **Same size.** `media.probe` the output: its width and height equal the original's.

## What it cannot do

- `image.cutout` has no edge refinement of its own: its edge is the mask's edge, blurred by `feather`. For fine hair,
  try `alpha_matting` in the mask op.
- `image.inpaint` runs `lama-fp32`, which the image's second tool group holds. On an image without it the call is
  refused `NOT_IN_IMAGE`: use a clean plate or a re-shoot.
- It fills one picture. To remove something from a shot, use `video.inpaint` with the mask clip `video.segment`
  writes (`out/mask_NN.mp4`), or one still mask for a fixed mark: it follows the hole through the clip, fills every
  frame, steadies the fill over time, puts it back inside the hole only and reports `flicker`. Never run
  `image.inpaint` on each frame: each fill is invented alone and the patch boils.
- A fix for a shot is made on the shot. Masks: `video.segment`. Cut-outs with alpha: `video.remove_background`'s matte or
  `video.segment`'s cutout, then `video.alpha`. Removal: `video.inpaint`. Hands: `video.hand_repair`. A face: `video.face_swap` or
  `video.face_replace`, each with its consent record. The still operations are for stills; no recipe for a shot ends
  at one repaired frame.

## Do not

- Do not ask the model to invent a missing person's face or a real person's likeness.
- Do not trust a cut-out you have not looked at on two backgrounds.

## Choosing and checking image components

Use `rembg` for a foreground matte when one subject dominates. Check the alpha edge over both white and black. Lost strands against both backgrounds point to the matte, while a colored fringe on just one background suggests premultiplication or spill.

More in this folder: [`lane-finger-and-hand-fix.md`](lane-finger-and-hand-fix.md) (finger and hand fix: today and not available yet), [`lane-vfx.md`](lane-vfx.md) (vfx: today and not available yet).

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with the picture and `world.render.json` · check: the target is written first, for example a subject cut with a clean edge and a hole filled with no seam; `world_files` lists every path the recipe names · search: "cut-out and inpaint", "cutout"
2. **Mask** · ops `image.segment` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the mask covers the subject only · search: "mask", "segment"
3. **Cut out** · ops `image.cutout` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the edge holds at 100 percent · search: "cutout", "edge"
4. **Fill the hole** · ops `image.inpaint` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: no seam at the fill's border · search: "inpaint", "fill"
5. **Lay out the parts on trunk** · ops `ffmpeg.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `image.segment`, `image.cutout`, `image.inpaint` · world `world_branch {world_id, name}` per part: `subject`, `hands`, `fill` · check: `subject` writes `cut/subject.json` (subject mask); `hands` writes `cut/hands.json` (hands and fine parts); `fill` writes `cut/fill.json` (the hole's fill); each passes its own check alone · search: "inpaint", "mask"
7. **Assemble by merge** · ops `ffmpeg.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge masks"
8. **Branch and compare** · ops `image.inpaint` · world `world_branch {world_id, name}` per alternative (two mask sources), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "mask source"
9. **Verify** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of How to prove it above passes · search: "how it is verified", "prove it"
10. **Finish and tag** · ops `ffmpeg.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "cut-out and inpaint delivery", "delivery"
### Assemble by merge
Merge subject, then hands, then fill: the fill sees the final mask. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: masks are images and never merge: two branches that wrote one mask is `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two mask sources) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
