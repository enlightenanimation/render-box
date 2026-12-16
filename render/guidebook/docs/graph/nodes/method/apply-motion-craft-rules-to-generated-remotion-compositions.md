# Apply motion craft rules to generated Remotion compositions

Method · `method:apply-motion-craft-rules-to-generated-remotion-compositions`

Rules that stop the generic AI-video look: never linear interpolation, springs for entrances, two or three properties animated together, staggered entrances of 3-6 frames, texture and depth instead of flat fills.

- Source: https://github.com/haidrrrry/claude-remotion-skill/blob/f76b998b8835f4f5a89e2485b531497dffc0c407/remotion-motion-graphics/SKILL.md
- First published 2026-06-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/haidrrrry/claude-remotion-skill)
- Also called: easing rules, motion graphics skill, remotion motion design, stagger

## When to use

Generating intros, promos or kinetic text with Remotion.

## Decide

Every interpolate has an easing and clamping; a lone fade is not an entrance; nothing enters at the same frame.

## Inputs

Brief, brand colours, Remotion project.

## Method

Plan beats; build components with spring entrances combining opacity, translate and scale; stagger lists and words; add texture layers; render stills of key frames and the video.

## Expected artifact

An MP4 with eased, staggered motion.

## Check

Key-frame review shows staggered entrances and non-linear timing.

## Failure clue

Simultaneous linear fades, flat colour slabs.

## Provenance

haidrrrry/claude-remotion-skill@f76b998b remotion-motion-graphics/SKILL.md

## Links

- part of [claude-remotion-skill](../repo/haidrrrry--claude-remotion-skill.md) (`repo:haidrrrry/claude-remotion-skill`): method:apply-motion-craft-rules-to-generated-remotion-compositions provenance names 'haidrrrry claude remotion skill'
- requires [Remotion](../tool/remotion.md) (`tool:remotion`): method:apply-motion-craft-rules-to-generated-remotion-compositions inputs names 'remotion'
