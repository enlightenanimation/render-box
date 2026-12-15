# Stage 6: design to animation (`animation`)

The motion graphics kind owns this stage: the approved design is made to move on the animatic's clock. Other kinds
point here when a scene is designed type and shape rather than a character or a set.

## What it takes and what it hands on

- **Takes:** the chosen style frames and their palette and type file (stage 3), the board with a transition named per
  beat (stage 4), the animatic's cut list and the beat or word times (stage 5).
- **Hands on:** one timeline source that renders the whole piece at any frame, its hit list (every landing and
  transition frame, as seconds) for sound, and the hold frames for review.

## Choose the engine by what moves

| What moves | Operation | Note |
| --- | --- | --- |
| Type, shapes and layout on a page timeline | `web.capture` | one page, every scene seeked from the frame number (`render-box-pages`, `render-box-web-motion-libraries`) |
| An exported Lottie element | `lottie.render` | proven against ThorVG in `render-box-lottie-thorvg` |
| One drawing becoming another | `svg.morph` | flattens both drawings first |
| A drawing drawing itself on | `svg.strokes` | hand order, speed set per stroke |
| Equations, graphs, geometric proofs | `manim.render` | `trace: true` writes every text's box for checking |
| Depth, materials, soft bodies | `blender.render` | keep shots long; per-frame cost is high |
| A field of colour or pattern | `glsl.render` | beat times passed in as uniforms |

Keep one engine per scene where possible and join scenes with `media.concat` at the animatic's cut times.

## Rounds

1. **Blocking.** Every element placed at its hold position, moved with plain cuts at the animatic's times. Check:
   `measure.cuts` matches the animatic at `tolerance_frames` 1; `measure.layout` passes on each hold frame.
2. **Primary moves.** Each element enters and leaves with eased motion: nothing starts or stops at full speed.
   Entrances keyed to a spoken word land 1 to 2 frames before it. Check: the hold frames are unchanged from round 1
   (`measure.visual` with `expect` same on those frames); timing unchanged.
3. **Offsets and overlap.** Elements of one group start a few frames apart instead of all at once; a follower settles
   after its leader. Check: each hold still lasts 1 s or more.
4. **Transitions.** The transition the board names at each cut (match, push, morph, wipe), built inside the timeline,
   never laid over the finished file. Check: `measure.cuts` still finds the planned hard cuts. A dissolve, or a match
   cut whose frames agree on both sides (a morph that ends on the shape the next scene starts from), is no hard cut:
   list those transitions apart and give `measure.cuts` the hard cuts only.
5. **Finish.** Texture, grain or glow from the style page, each switched off on the final hold if the style says so.
   Check: `measure.layout` and `measure.grade` on the hold frames; labels still read.

Render previews at low quality while judging; render the delivery once the round's check passes.

## Settings that matter

- Frame rate from the brief; the project skills this kind leads to default to 30.
- Every timing as data read from the animatic, never typed into the scene by hand.
- Easing curves named in one place in the source so every scene shares them.

## Usual failures

- Constant-speed movement that feels mechanical.
- Every element arriving on the same frame, so nothing leads the eye.
- A transition effect added to the finished file, which hides cuts from `measure.cuts` and breaks re-timing.
- Type animated past its hold, so the frame a viewer reads never stands still.

Hosted: none; type and logos stay code first (see `skills/render-box-generators/SKILL.md`).

## Ask the index

- "Which operation morphs one icon into another?"
- "How do I seek a GSAP timeline from the frame number on Render Box?"
