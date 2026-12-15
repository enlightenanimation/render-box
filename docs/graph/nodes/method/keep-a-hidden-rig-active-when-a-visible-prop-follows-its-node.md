# Keep a hidden rig active when a visible prop follows its node

Method · `method:keep-a-hidden-rig-active-when-a-visible-prop-follows-its-node`

Removing an invisible rig can make a prop stop following its animated contact.

- Source: docs/methods-animation-motion.md#keep-a-hidden-rig-active-when-a-visible-prop-follows-its-node
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#keep-a-hidden-rig-active-when-a-visible-prop-follows-its-node)

## Decide

Separate skeleton evaluation from its render visibility. Bind the visible prop to a named node and inspect a second frame after hiding geometry.

## Expected artifact

Model hiding preserves the label trajectory. Disabling pose evaluation leaves a visibly stale contact.

## Check

Animate an unseen stand with a visible dangling paper label. Hide the model, then disable its pose update as a rival.

## Failure clue

Disabling pose evaluation leaves a visibly stale contact.

## Provenance

[Pinned upstream reference](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/en/manual/animation/model-node-links.md#L41) · [Upstream terms](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/LICENSE.md) (MIT).
