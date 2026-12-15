---
name: render-box-broll-and-plates
description: Make b-roll, establishing shots and background plates on the hosted service in one shot from text or references, then grade and cut them in Render Box. Use it for "b-roll for my explainer", "a background plate of a city at night", "establishing shot", "cutaways". Not for archive or documentary footage that must be real, data, maps or product screens.
---

# B-roll and plates (hosted, frontier first)

Follows [Hosted: frontier first](../render-box-generators/SKILL.md#hosted-frontier-first). A generated clip must
never stand in for archive, evidence or a real place the piece claims to show; say it is generated.

## The chain

1. **One shot (rung 1).** `gen_models` with modality video generate, mode t2v (no inputs) or r2v (a location photo
   or a look frame as reference images). For a still plate: image generate t2i, or image edit r2i from a photo.
   Prompt lens, light, the one camera move and the duration; no people unless the shot needs them; no words.
   A plate asked with no generated audio still carried a faint sound track: strip it before the mix.
2. **Fit it** in Render Box: `video.stabilize`, `video.grade_match` to the hero shots, `video.reframe` for the
   format, `video.interpolate` for frame rate, `media.transcode`.

## Checks

`media.probe` duration and frame rate; `measure.grade` against the hero shots; `video.frames` contact sheet; seen:
no warped geometry, no invented signs or words, the move is the one asked.

## Edit and replace

Edit: hosted video edit (relight, object swap, edit). Replace: stock or library footage (`library_search` on the
hosted service), or a code-built plate (`render-box-blender`, shader or procedural).
