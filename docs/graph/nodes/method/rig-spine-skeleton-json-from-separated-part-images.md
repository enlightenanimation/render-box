# Rig Spine skeleton JSON from separated part images

Method · `method:rig-spine-skeleton-json-from-separated-part-images`

From separated body-part PNGs, an atlas or a full character image, have the model write Spine skeleton JSON (bones, slots, attachments) and walk/idle/attack animations, then correct layout with an adjustment file.

- Also called: rig character, skeletal animation, spine 2d, spine json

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

- implements [Spine skeleton (JSON/binary)](../format/spine.md) (`format:spine`)
- part of [spine-animation-ai](../repo/genielabsopensource--spine-animation-ai.md) (`repo:genielabsopensource/spine-animation-ai`)
- requires [Spine (Esoteric Software)](../tool/spine.md) (`tool:spine`)
