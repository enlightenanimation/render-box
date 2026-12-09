# Two blind agent judges per generated clip

Verifier · `verifier:two-blind-agent-judges-per-clip`

Two independent model judges per clip with hidden arm names: one checks source identity against reference crops with stated rule-outs, one checks route and temporal stability; verdicts bound to the clip hash; both must pass.

- Source: eren23/openflipbook docs/research/40-walk-video-prompt-and-leg-length.md, apps/web/scripts/prompts/label-landmarks.md
- Also called: blind judges, landmark labelling, source identity judge

## Links

- alternative to [Vision-language model judge](vlm-judge.md) (`verifier:vlm-judge`): split identity and stability axes, blind arm names, hash-bound verdicts
- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)

## Linked from

- [Leave off-route landmarks out of first-last-frame walk prompts](../method/keep-off-route-landmarks-out-of-first-last-frame-walk-prompts.md) (`method:keep-off-route-landmarks-out-of-first-last-frame-walk-prompts`) uses this
