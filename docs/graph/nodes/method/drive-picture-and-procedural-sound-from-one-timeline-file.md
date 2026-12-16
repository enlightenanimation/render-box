# Drive picture and procedural sound from one timeline file

Method · `method:drive-picture-and-procedural-sound-from-one-timeline-file`

Put every beat time in one timeline JSON that both the video components and a procedural sound cue sheet read, synthesise sounds in code, and master the mix to a loudness target.

- Source: https://github.com/whaleyxbt/claude-motion/blob/6f80380b91858dad66524a5b34e027dad656d538/.claude/skills/motion-design/SKILL.md
- First published 2026-09-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/whaleyxbt/claude-motion)
- Also called: cue sheet, procedural sfx, timeline.json
- 'cue sheet' also names, in rank order: `op:sound.cues`
- 'timeline json' also names, in rank order: `method:assemble-a-game-capture-edit-from-one-timeline-file`

## When to use

Motion graphics need sound effects locked to visual events.

## Decide

No hardcoded start times in components or cues.

## Inputs

Timeline JSON, components, cue sheet, generators.

## Method

Name beats in timeline.json; components and cues read beats with offsets; synthesise each cue; place in a mix with gain hierarchy and panning; master to -14 LUFS; render.

## Expected artifact

Video with synced generated audio.

## Check

Measure loudness; check cue onsets against beat frames.

## Failure clue

A component with a literal start time drifting after retiming.

## Provenance

whaleyxbt/claude-motion .claude/skills/motion-design/SKILL.md; sound-design/SKILL.md

## Links

- part of [claude-motion](../repo/whaleyxbt--claude-motion.md) (`repo:whaleyxbt/claude-motion`): method:drive-picture-and-procedural-sound-from-one-timeline-file provenance names 'whaleyxbt claude motion'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): read in whaleyxbt/claude-motion at 6f80380b9185: .claude/skills/motion-design/SKILL.md names 'remotion'
