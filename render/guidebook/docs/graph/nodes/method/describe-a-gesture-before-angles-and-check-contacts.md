# Describe a gesture before angles and check contacts

Method · `method:describe-a-gesture-before-angles-and-check-contacts`

Specify a hand pose or grip by function (point, grab, support, release), target, palm direction and thumb role before setting angles; test closing, opening and opposition at extremes; then check contacts for float, slide and penetration.

- Source: https://github.com/remi-kailli/blender-procedural-animation-skill/blob/c17e674fa5e35ed547504888948fd3b22797a6e3/README.md
- First published 2026-12-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/remi-kailli/blender-procedural-animation-skill)
- Also called: grip contacts, hand animation
- 'hand animation' also names, in rank order: `method:animate-human-and-robot-hands`

## When to use

Hands, grips or surface contacts must read clearly in a shot.

## Decide

Function first; capability gaps go to the rig owner before animating.

## Inputs

Action, rig, target surfaces, cameras.

## Method

Gesture sheet with readability criteria; capability/test/gap matrix; rest and key shapes; contact events keyed in the agreed space; contact checks per frame.

## Expected artifact

Readable gestures with stable contacts.

## Check

Measure hand-to-surface distance and slip per frame in the contact range.

## Failure clue

Inverted palm, unreadable thumb, floating hand.

## Provenance

https://github.com/remi-kailli/blender-procedural-animation-skill skills/three-d-hands-contacts/SKILL.md

## Links

- part of [blender-procedural-animation-skill](../repo/remi-kailli--blender-procedural-animation-skill.md) (`repo:remi-kailli/blender-procedural-animation-skill`): method:describe-a-gesture-before-angles-and-check-contacts provenance names 'remi kailli blender procedural animation skill'
