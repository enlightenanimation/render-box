# Two blind agent judges per generated clip

Verifier · `verifier:two-blind-agent-judges-per-clip`

Two independent model judges per clip with hidden arm names: one checks source identity against reference crops with stated rule-outs, one checks route and temporal stability; verdicts bound to the clip hash; both must pass.

- Source: https://github.com/eren23/openflipbook/blob/862a75b51ade76aa66c3c2e89700bd5534ff5173/docs/research/40-walk-video-prompt-and-leg-length.md
- Also called: blind judges, landmark labelling, source identity judge
- 'blind judges' also names, in rank order: `verifier:blind-sheet-judge-pair`

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`): verifier:two-blind-agent-judges-per-clip locator names 'eren23 openflipbook'
- verifies [MP4](../format/mp4.md) (`format:mp4`): read in eren23/openflipbook at 862a75b51ade: apps/modal-backend/tests/video_transition_bench/controlled_assets.py names 'mp4'

## Linked from

- [Leave off-route landmarks out of first-last-frame walk prompts](../method/keep-off-route-landmarks-out-of-first-last-frame-walk-prompts.md) (`method:keep-off-route-landmarks-out-of-first-last-frame-walk-prompts`) uses this
