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
- It does not remove a moving object from video. It fills one picture.

## Do not

- Do not ask the model to invent a missing person's face or a real person's likeness.
- Do not trust a cut-out you have not looked at on two backgrounds.

## Choosing and checking image components

Use `rembg` for a foreground matte when one subject dominates. Check the alpha edge over both white and black. Lost strands against both backgrounds point to the matte, while a colored fringe on just one background suggests premultiplication or spill.
