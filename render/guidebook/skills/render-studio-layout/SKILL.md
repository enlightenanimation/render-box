---
name: render-studio-layout
description: Stage and shoot every shot of a production in 3D or on paper before animation - cameras, lenses, set and character positions, field and camera path - so boards become shots that cut together. Load it after the animatic lock in any pipeline that has a layout stage (3D film, hand-drawn 2D, anime, VFX, real-time cinematics, archviz).
---

# Layout: the first staged version of every shot

**Pipeline stage `layout`.** Comes after the animatic (`render-studio-animatic`) and before animation
(`render-studio-animation`). The pipeline pages in `docs/pipelines/` name it for each production kind; the one that
follows your brief is in the `pipeline` field of every docs answer.

Layout turns the boards cut as a movie into shots: each one gets a camera with a real lens, the set or background,
and the characters at their marks with rough movement. In a computer-animated studio the shot then goes to animation
and comes back to layout for a final pass on camera, focus and composition. Shots that do not cut together or do not
read are added, merged or removed here, while that is still cheap.

## What changes by production kind

| Kind | What layout makes | Render Box route |
|---|---|---|
| 3D film, real-time cinematics | a scene per shot: camera, lens, sets, characters blocked | `previs.render`, `blender.preview`, then `measure.layout` against the board |
| Hand-drawn 2D | a layout drawing per shot: field size, camera moves, character positions, the background guide | `image.perspective` for the guide, `image.paint` or `image.watercolour` for the background it hands on |
| Anime | a layout sheet per cut on the e-konte: frame, characters, background guide and camera work | the same as hand-drawn, cut-numbered |
| VFX shot | CG assets placed on the solved camera of a plate | `blender.preview` on the camera from `render-studio-plate-matchmove`; `measure.layout` |
| Archviz, product viz | eye-level cameras and the walkthrough path | `previs.render` along the path; the client approves the views |

## Steps

1. Read the locked animatic and its cut list. One layout per shot (per cut in anime), named by the shot id.
2. Set the camera first: lens in millimetres, sensor, height, and the move frame by frame. Write it to the shot's
   camera file before any dressing.
3. Place sets and characters at their marks; keep characters as stand-ins or rough rigs.
4. Render the layout playblast at preview quality and put it in the edit in place of the board.
5. Run the checks; send the shot to animation only when they pass.
6. After animation, do the final layout pass: camera, focus and composition against the animated performance.

## Checks

- Framing: `measure.layout` of the layout frame against the board frame, subject inside the board's box.
- Continuity: the playblasts cut together in the edit with no axis jump (`measure.cuts` on the cut list).
- Timing: each shot's frame count equals its animatic duration.
- 2D and anime: the camera path stays inside the drawn field; the background guide matches the layout.

## Failures and fixes

- Shot does not read at edit size: change the lens or the camera height, not the set.
- Two shots cross the line: re-stage one, or add a neutral shot; note it in the cut list.
- Layout drifts from the board after animation: the final layout pass, never a re-animation.

## Hand-off

Shot scenes or layout drawings with their camera files go to animation; backgrounds go to compositing; the layout
playblast replaces the board in the edit.

On a set: a live-action layout is done by the director and cinematographer with previs (`render-studio-previs`); Render
Box makes the previs and the measured cameras, the crew shoots it.
