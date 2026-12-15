---
name: render-box-storyboard-from-character-sheet
description: Make storyboard frames on the hosted service from a character sheet and a shot list - one image a shot from references, the same views every frame, judged for likeness, framing and continuity before any video is spent. Use it for "storyboard my script with my character", "key frames for each shot", "board this scene". Not for a printed comic page (use the comic skill), an animatic cut (render-studio-animatic) or frames with words on them.
---

# Storyboard from a character sheet (hosted, frontier first)

Storyboard frames decide each shot's composition before video is spent, and later become the first or last frame
the shot is generated from. Follows [Hosted: frontier first](../render-box-generators/SKILL.md#hosted-frontier-first).
Frames are film, not slides: each frame tells by composition, performance, prop and light, never by panels or text.

## The chain

1. **Shot list.** From the script (`render-studio-script`, `render-studio-shot-cards`): per shot the framing, lens,
   action, who is in it, which sheet views match their angle, and a time range, so the board is read as shot order
   and not as a style picture. List the shots models fail (people crossing, a hand holding a small object, text,
   mirrors, a one-sided detail, light changing inside a shot) and write around them before spending.
2. **One frame a shot (rung 1).** `gen_models` with modality image edit, mode r2i, the reference count; prefer the
   listed model that takes the most reference images, so the whole sheet goes in. Send the sheet views (closest
   angle first), the location plate and the previous frame for continuity. Prompt the framing, lens, action and
   light; "no written words or lettering anywhere".
3. **Each frame an edit of the last** where the set-up holds, so the room and props stay put; when cameras must
   hold exactly, block the set-up first (replace rung) and draw on it. Word it as an edit ("Edit the first image.
   Change only ..."), the frame first and the sheet after: a full new description over the last frame kept the old
   pose. For a new camera set-up send the sheet alone and describe the room: with the last frame in, the model
   copied its framing.
4. **Lay them out** with `image.sheet` in shot order for review.

## Checks

- `measure.visual` of each frame's character crop against its sheet view; `video.face_match` on front-facing frames,
  0.363 or more.
- Continuity: screen direction, wardrobe and props hold from frame to frame (side by side on the sheet).
- Seen: one readable action a frame, the eye line where the shot card says.

## Edit and replace

Edit: image edit r2i with the same references and one change named, or inpaint with a mask for one region. Replace
after two failed edits: Blender previs frames (`render-studio-previs`) with the built figure.
