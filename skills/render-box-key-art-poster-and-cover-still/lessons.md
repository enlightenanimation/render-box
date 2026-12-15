# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Mistake: Judging the poster at full size only: it fails as a thumbnail. Instead: Check a 160 px version first: one shape, three colours, a readable title.
- Mistake: Composing first and squeezing the title in afterwards. Instead: Reserve the title area in the thumbnail stage and keep it calm. Source: https://www.reddit.com/comments/1pwbvy0
- Mistake: Rendering a print-size frame with the default time limit: the job runs out of time. Instead: Ask for a longer `wallS` (up to 30 min on `ffmpeg.run`; set the render's limit likewise) and preview at 25 % first.
- Mistake: Reusing an animation frame as key art: motion blur and mid-pose. Instead: Re-pose and re-render a dedicated still with higher samples.
- Mistake: Applying grain, then cropping the variants: grain size differs between crops. Instead: Crop first, then grain each crop at its delivery size.
- Mistake: Trusting text rendered inside a generated picture. Instead: Set type as real text over the picture and check it with `measure.layout` (it lists expected strings) or tesseract in `sandbox.run`; `measure.text_match` does not read text.
- Mistake: Exceeding `image.edit`'s 8192 px output limit with a large print. Instead: Assemble large prints in `sandbox.run` or `typst.compile`.

## Common failures and their fixes

- No focal point at thumbnail size. Fix: go back to grey blocks; enlarge the subject to at least 30 % of the frame height; raise value contrast.
- Title pasted on top, unrelated to the picture. Fix: reserve space in step 1; match one colour from the picture; overlap subject and letters.
- Type rendered by the 3D scene or an image model, with wrong letters. Fix: always a separate vector layer, verified by `measure.layout` on its SVG and tesseract in `sandbox.run`.
- One layout scaled to every format, so the small capsule is unreadable. Fix: re-compose per format from layers.
- Grade crushes the print: blacks block up or colours leave the printable range. Fix: keep the 1st percentile above 0.02 for print, soft-proof by converting to the delivery colour space, and deliver sRGB unless the printer asks otherwise.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From softmarshmallow/fx-games/skills/movie-poster/SKILL.md (BSD-3-Clause).**
- 1. The poster is evidence for a story already chosen. Fix the title, the facts of the synopsis, the medium, the focus and the allowed copy before making any picture; if the premise is still in question, go back to it.
- 2. Name the medium in production terms (photographed live action, stop-motion, hand-drawn, painted animation, anime), and do not blend them by default.
- 3. Choose one visual proposition the source supports: a scene, a portrait, an ensemble, an object, or a graphic one-sheet. Every person, place, object and symbol in it comes from the source. A colour field or emblem made only for the poster is marked as presentation, so later work does not treat it as story fact.
- Where it sits: define the look.
- Mapping: `render-studio-brief` and `render-studio-look-dev` supply the source; titles are set as real type (`typst.compile`, `svg.render` or `web.capture`), never generated pixels; `image.edit` or `blender.render` for the picture.

**From luckdvr/photo-riso-poster/SKILL.md (MIT).**
- 1. Record observable facts of the source once: main element and up to two relations (count, position, scale, direction), one dominant axis, rhythm, depth order, empty field, the large-area colour temperature and two or three colour roles.
- 2. Every mark on the poster traces to a named fact; decoration is deleted.
- 3. Layout numbers: 65 to 85 percent empty paper; one cluster covering 10 to 25 percent, off centre; no edge hugging.
- 4. Two or three inks, one per colour role; paper colour follows the source temperature (cool source, cool paper); small type as an archive note.
- Where it sits: define the look, judge (the layout numbers are measurable).
- Mark last: measured on a 1280x720 picture with the publisher's ONNX models, the mark costs about 48 dB PSNR and reads back after a JPEG at quality 75 and at half size; any edit after marking can break it, so mark the final pixels once.
