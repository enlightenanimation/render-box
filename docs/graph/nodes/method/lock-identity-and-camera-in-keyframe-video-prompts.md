# Lock identity and camera in keyframe video prompts

Method · `method:lock-identity-and-camera-in-keyframe-video-prompts`

When animating a subject between accepted first and last frames, prepend an identity-lock block and a locked-camera block naming the only parts allowed to move, give each segment one main change, and start each next segment from the previous segment's actual decoded last frame.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/skills/oil-motion/references/prompting.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: first last frame video, identity lock prompt, locked camera prompt

## When to use

Producing scroll-driven or looping clips of a character or product from keyframes.

## Decide

Remove the camera lock only when camera motion is the point; verify results from decoded files, never from requested values.

## Inputs

Identity notes, accepted keyframes K0/K1, target container size and crop.

## Method

1) Lock aspect, size and crop to the real container. 2) Write the identity block (silhouette, anatomy, colours, line work, proportions; nothing added or removed). 3) Add the locked-camera block and list allowed moving parts. 4) One main change per segment. 5) Chain segments from the real last frame. 6) Decode and check duration, resolution and frame count; place the first segment in the real page before batch production.

## Expected artifact

A chain of clips with stable identity and framing.

## Check

Diff the boundary frames of consecutive clips; decoded duration, size and frame count match the plan.

## Failure clue

Character redesign between segments; zoom or parallax creeps in; a segment starts from the planned rather than actual last frame.

## Provenance

nexu-io/open-design skills/oil-motion/references/prompting.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:lock-identity-and-camera-in-keyframe-video-prompts provenance names 'nexu io open design'
