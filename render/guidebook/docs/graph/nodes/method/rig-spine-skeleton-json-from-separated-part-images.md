# Rig Spine skeleton JSON from separated part images

Method · `method:rig-spine-skeleton-json-from-separated-part-images`

From separated body-part PNGs, an atlas or a full character image, have the model write Spine skeleton JSON (bones, slots, attachments) and walk/idle/attack animations, then correct layout with an adjustment file.

- Source: https://github.com/genielabsopensource/spine-animation-ai/blob/702b71689cac826efee942ee4564fef9560d6ef8/docs/claude-prompting-guide.md
- First published 2026-02-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/GenielabsOpenSource/spine-animation-ai)
- Also called: rig character, skeletal animation, spine 2d, spine json
- 'skeletal animation' also names, in rank order: `method:sample-blend-and-skin-skeletal-animation-as-separate-jobs`
- 'spine 2d' also names, in rank order: `tool:spine`
- 'spine json' also names, in rank order: `format:spine`

## When to use

A 2D character must move without frame-by-frame drawing.

## Decide

Give the model the assets, target engine and constraints explicitly.

## Inputs

Part images or atlas, character reference, animation list.

## Method

Lay out parts with pivots; build bone hierarchy; assign slots and draw order; key animations; preview in the web player; fix offsets via adjustment JSON.

## Expected artifact

skeleton.json, atlas, preview page.

## Check

Preview plays without detached parts; loops close.

## Failure clue

Wrong pivot points making limbs swing from the middle.

## Provenance

github.com/genielabsopensource/spine-animation-ai SKILL.md

## Links

- implements [Spine skeleton (JSON/binary)](../format/spine.md) (`format:spine`): method:rig-spine-skeleton-json-from-separated-part-images summary names 'spine'
- part of [spine-animation-ai](../repo/genielabsopensource--spine-animation-ai.md) (`repo:genielabsopensource/spine-animation-ai`): method:rig-spine-skeleton-json-from-separated-part-images provenance names 'genielabsopensource spine animation ai'
- uses [Spine (Esoteric Software)](../tool/spine.md) (`tool:spine`): method:rig-spine-skeleton-json-from-separated-part-images summary names 'spine'
