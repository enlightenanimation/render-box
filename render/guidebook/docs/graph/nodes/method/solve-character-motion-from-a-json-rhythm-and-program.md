# Solve character motion from a JSON rhythm, style and program

Method · `method:solve-character-motion-from-a-json-rhythm-and-program`

Describe a motion as timed events, style ratios and per-part operators in JSON; a solver produces BVH and skinned GLB plus reports; fix by editing config, never code.

- Source: https://github.com/OpenDCAI/GameFactory-3A/blob/7a066e580d9d801379b317933861e9de53c3af03/agent_skills/asset_qa/motion/SKILL.md
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/OpenDCAI/GameFactory-3A)
- Also called: bvh from json, procedural animation json, vibe motion

## When to use

A game or film needs a specific creature or humanoid action without motion capture.

## Decide

Write the skeleton directly or fit one to a mesh; choose one operator per body part (rest, rotation, aim, arm arc, step); root as curves or ballistic.

## Inputs

skeleton (names, parents, rest) or mesh plus rigging config; rhythm (duration, fps, events, phases); style ratios; program parts; refine settings

## Method

Write rhythm with named events and phase-relative times; set style values (turn degrees, travel, jump, crouch, reach); bind root to trunk and pick operators per part; run the solver; read warnings and failures (IK residual as a fraction of chain length, rig outside joints, skin pass); replay at full speed and pause at the widest pose; compare edge-stretch percentiles before and after binding changes on the same motion.

## Expected artifact

BVH, animated GLB, motion/rig/skin reports

## Check

No metrics failures; IK unreachable parts small; skin edge-stretch p99 not worse than baseline.

## Failure clue

Skin pulled off a resting body part by a moving limb; feet sliding; unknown config fields rejected.

## Provenance

https://github.com/OpenDCAI/GameFactory-3A@7a066e580d9d agent_skills/asset_qa/motion/SKILL.md

## Links

- part of [GameFactory-3A](../repo/opendcai--gamefactory-3a.md) (`repo:opendcai/gamefactory-3a`): method:solve-character-motion-from-a-json-rhythm-and-program provenance names 'opendcai gamefactory 3a'
- uses [BVH](../format/bvh.md) (`format:bvh`): method:solve-character-motion-from-a-json-rhythm-and-program summary names 'bvh'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:solve-character-motion-from-a-json-rhythm-and-program summary names 'glb'
- verifies [measure.motion](../op/measure.motion.md) (`op:measure.motion`): measure.motion can score the exported curves
