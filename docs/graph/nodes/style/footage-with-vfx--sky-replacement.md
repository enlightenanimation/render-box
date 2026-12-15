# Sky replacement

Style · `style:footage-with-vfx/sky-replacement`

Sky matte from segmentation, new sky tracked to camera rotation only, horizon haze blend 5 to 15 percent, foreground regraded to the sky. Route: video.segment > image or clip sky > composite > video.grade_match. Reference: https://www.youtube.com/watch?v=zwjjSngXCfQ

- Source: docs/index/grid-sublooks.jsonl:170
- Also called: day to dusk, fantasy sky, new sky

## Links

- part of [Footage with VFX](footage-with-vfx.md) (`style:footage-with-vfx`): docs/index/grid-sublooks.jsonl:170
- uses [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): style:footage-with-vfx/sky-replacement summary names video.grade_match
- uses [video.segment](../op/video.segment.md) (`op:video.segment`): style:footage-with-vfx/sky-replacement summary names video.segment
