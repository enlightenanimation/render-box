# Direct a ten-second code motion film from a style signature prompt

Method · `method:direct-a-ten-second-code-motion-film-from-a-style-signature-prompt`

Give an agent one prompt that fixes the output spec (size, fps, exact length, loudness), suggests a code route, gives a creative seed with timed beats, and lists the style's signature features it will be judged on; then review with an independent rubric and revise.

- Source: https://github.com/vincentwei1021/mg-styles-15/blob/3d7fcf76ecfb6aabd5f7f8d07f7a6f9324278f1e/README.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/Vincentwei1021/mg-styles-15)
- Also called: code video, html motion film, mg style, motion graphics prompt, style pack
- 'code video' also names, in rank order: `method:narrate-a-code-change-as-a-slide-video-with-timed-subtitles`

## When to use

A short motion-design film in a named style must be made entirely in code (HTML/SVG/GSAP, Three.js or Blender) with sound.

## Decide

Keep the signature-features section intact; change only seed, copy and palette; let the agent change the route only with a stated reason.

## Inputs

Style name, output spec, creative seed with second ranges, signature features and techniques.

## Method

Paste the prompt; the agent acts as director, motion designer, engineer and sound designer; builds the film and score; renders to MP4 at the spec and loudness. Then a separate session reviews it with the rubric and its fixes are applied for one or two rounds.

## Expected artifact

video.mp4 at exact length with mastered audio, plus source.

## Check

Duration, fps, loudness and peak meet spec; rubric scores per dimension.

## Failure clue

Template-looking result; signature features missing; audio hits misaligned with visual events.

## Provenance

Vincentwei1021/mg-styles-15 prompts/*.md, rubric.md, demos/

## Links

- alternative to [Pick an animation style from an indexed prompt library](pick-an-animation-style-from-an-indexed-prompt-library.md) (`method:pick-an-animation-style-from-an-indexed-prompt-library`): each prompt carries a fixed delivery spec, timed creative seed and judged signature list, with a separate jury pass
- part of [mg-styles-15](../repo/vincentwei1021--mg-styles-15.md) (`repo:vincentwei1021/mg-styles-15`): method:direct-a-ten-second-code-motion-film-from-a-style-signature-prompt provenance names 'vincentwei1021 mg styles 15'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in vincentwei1021/mg-styles-15 at 3d7fcf76ecfb: README.md names 'ffmpeg'

## Linked from

- [Independent jury rubric for a style motion film](../verifier/independent-jury-rubric-for-a-style-motion-film.md) (`verifier:independent-jury-rubric-for-a-style-motion-film`) verifies this
