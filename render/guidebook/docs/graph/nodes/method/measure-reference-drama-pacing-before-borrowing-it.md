# Measure a reference drama's pacing before borrowing it

Method · `method:measure-reference-drama-pacing-before-borrowing-it`

Register each reference work, measure episode length, shot length, dialogue density and hook timing with a tool, compare with the project on the same scale, and keep the reference's names and lines out of original work.

- Source: https://github.com/zenstory-ai/drama-skills/blob/028d8698c5ce18d66dba4d6e975fa82fb294869e/skills/short-drama-breakdown/SKILL.md
- First published 2026-07-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/zenstory-ai/drama-skills)
- Also called: benchmark episode, drama breakdown, reference pacing, shot length analysis

## When to use

A creator wants to learn from or match a reference short drama.

## Decide

Measured numbers become project targets only after the creator approves; study-only references never leak into original documents.

## Inputs

Reference video and subtitles, project episodes.

## Method

Assign a reference id and register sources; run the measure command per episode; attach subtitles; compute shot, dialogue and hook statistics; summarise borrowable techniques; compare with the project at the same scale; optionally reverse a clip into a script only when owned or licensed.

## Expected artifact

Reference profile and comparison table.

## Check

Same measurement applied to reference and project.

## Failure clue

Pacing copied by feel, reference names appearing in project scripts.

## Provenance

zenstory-ai/drama-skills skills/short-drama-breakdown/SKILL.md

## Links

- part of [drama-skills](../repo/zenstory-ai--drama-skills.md) (`repo:zenstory-ai/drama-skills`): method:measure-reference-drama-pacing-before-borrowing-it provenance names 'zenstory ai drama skills'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in zenstory-ai/drama-skills at 028d8698c5ce: skills/short-drama-breakdown/SKILL.md names 'ffmpeg'
