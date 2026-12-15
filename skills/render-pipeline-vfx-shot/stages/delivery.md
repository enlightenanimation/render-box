# Stage 11, `delivery`: finals back to finishing

**For.** Return finished shots that cut in beside the untouched shots and take the same grade. **Takes** each
FINAL review note and its comp frames. **Hands to** finishing (outside Render Box) or `render-studio-grade-deliver`
when the same project grades.

**Make** per shot: ungraded frames in the agreed image format and the working space; an editorial proxy; for shots
with on-screen text graphics, a textless version and its matte; the element alone with alpha (`video.alpha`) when
asked.

**Operations.** `media.transcode` for proxies; `video.alpha` for alpha clips (ProRes 4444 `mov` for editors);
`measure.visual` final against plate outside the effect area; `measure.grain` on plate and final; `media.verify`
with the delivery size, rate and length.

**Check.** Every final against the show's delivery list: size, rate, frame count, colour space as `colour.json`
says, no look baked in (the final converted with the review transform matches the approved proxy within
`max_delta_e` 2 (this skill's starting limit, not a sourced number; the show may set its own)), grain within the plate's, unchanged outside the effect.

**The world holds** the delivery manifest (shot, version, files, hashes).

**Usual failures.** A graded final, so finishing grades it twice; the review proxy sent instead of frames; a
textless version forgotten.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I write a clip that keeps its alpha for an editor?" "How do I measure grain in footage?"

**Sources.** Studio: Netflix VFX best practices (ungraded finals in the agreed format, editorial proxies, textless
versions and mattes, checked against post specifications). See [../SOURCES.md](../SOURCES.md).
