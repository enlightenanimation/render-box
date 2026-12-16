# Anchor a multi-chapter production to a style file agreed at intake

Method · `method:anchor-a-multi-part-production-to-an-agreed-style-file`

A short click-through intake (two to four options, recommended first) ends in a style file of the user's words, look, voices, per-step models and budget; every chapter is made and reviewed against it.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/core/style.md
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: creative brief file, intake conversation, style anchor, style.json
- 'style anchor' also names, in rank order: `method:prepend-a-style-anchor-and-fill-per-slot-image-prompts`, `method:assemble-image-prompts-from-a-fixed-style-anchor-and-slot-file`

## When to use

An agent will produce many chapters or episodes and its free guesses would drift between runs.

## Decide

Fix what the work looks and sounds like in one file; leave how each moment is animated free.

## Inputs

The source (PDF, story, argument), the user's answers.

## Method

1) Find the source and confirm it. 2) Ask each needed point as a choice with a recommended default, so accepting all defaults still yields a good result. 3) Record the user's words verbatim, the look, voices, per-step models and cost limits in the style file. 4) Make one pilot chapter; add the user's feedback and the approved chapter to the file. 5) Treat a file still holding template placeholder words as an unfinished intake.

## Expected artifact

A style file plus one approved pilot chapter.

## Check

Later chapters are reviewed against the file and approved pilot; placeholder text absent.

## Failure clue

Chapters that disagree in look or voice; starting production before the user approved a pilot.

## Provenance

DozenTwelve/Papermorph references/core/style.md, references/lessons/intake.md, assets/templates/*/style.json

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:anchor-a-multi-part-production-to-an-agreed-style-file provenance names 'dozentwelve papermorph'
