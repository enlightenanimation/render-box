# Consecutive-frame difference pre-screen

Verifier · `verifier:consecutive-frame-difference-prescreen`

Free pre-screen for generated clips: mean absolute difference between consecutive downscaled grey frames at a fixed rate; a spike marks an abrupt jump or morph before paying for judges.

- Source: eren23/openflipbook docs/research/40-walk-video-prompt-and-leg-length.md
- Also called: frame diff spike, temporal stability prescreen

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`)
- uses [measure.motion](../op/measure.motion.md) (`op:measure.motion`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)

## Linked from

- [Leave off-route landmarks out of first-last-frame walk prompts](../method/keep-off-route-landmarks-out-of-first-last-frame-walk-prompts.md) (`method:keep-off-route-landmarks-out-of-first-last-frame-walk-prompts`) uses this
