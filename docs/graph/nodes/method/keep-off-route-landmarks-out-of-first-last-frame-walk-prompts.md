# Leave off-route landmarks out of first-last-frame walk prompts

Method · `method:keep-off-route-landmarks-out-of-first-last-frame-walk-prompts`

For image-to-video legs between two stills, a short walking prompt kept architecture stable while a prompt naming landmarks made the camera swing toward them and rebuild facades; clip length (3 s vs 5 s) did not matter.

- Source: https://github.com/eren23/openflipbook/blob/862a75b51ade76aa66c3c2e89700bd5534ff5173/docs/research/40-walk-video-prompt-and-leg-length.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/eren23/openflipbook)
- Also called: first last frame prompt, landmark drift, walk video legs

## When to use

Generating a walk-through as chained first/last-frame video legs between approved stills.

## Decide

Use a short motion prompt; name only what is ahead on the leg; use the shorter, cheaper length.

## Inputs

Adjacent approved stills, a short walking prompt.

## Method

1. Generate one leg per adjacent pair. 2. Prompt the motion, not a landmark list. 3. Pre-screen with frame differences. 4. Judge survivors with two blind judges. 5. Repair or regenerate failed legs.

## Expected artifact

A chain of legs whose buildings match the source artwork.

## Check

Both judges pass each leg; no isolated difference spikes.

## Failure clue

Camera turns toward named buildings mid-clip: the prompt listed landmarks beside or behind the walker.

## Provenance

eren23/openflipbook docs/research/40-walk-video-prompt-and-leg-length.md

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`): method:keep-off-route-landmarks-out-of-first-last-frame-walk-prompts provenance names 'eren23 openflipbook'
- uses [Consecutive-frame difference pre-screen](../verifier/consecutive-frame-difference-prescreen.md) (`verifier:consecutive-frame-difference-prescreen`): read in eren23/openflipbook at 862a75b51ade: docs/research/40-walk-video-prompt-and-leg-length.md
- uses [Two blind agent judges per generated clip](../verifier/two-blind-agent-judges-per-clip.md) (`verifier:two-blind-agent-judges-per-clip`): method:keep-off-route-landmarks-out-of-first-last-frame-walk-prompts method names 'blind judges'
