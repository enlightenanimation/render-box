# Write an eight-part motion prompt: brief plus scene

Method · `method:write-an-eight-part-motion-prompt-brief-plus-scene`

Split a code-motion prompt into seven fixed brand parts (bar, format, one rule, look, motion, never, before-you-finish) reused for every video, and one scene part that alone changes; ask at most four questions for real numbers, size and brand first.

- Source: https://github.com/charlie947/motion-graphics-skills/blob/229022ebca76972e119e36ada23a1648d51665ab/skills/motion-prompt-writer/SKILL.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/charlie947/motion-graphics-skills)
- Also called: claude motion prompt, eight part prompt, motion brief

## When to use

Someone wants repeatable on-brand motion graphics from one-line ideas.

## Decide

Keep the brief stable per brand; never invent on-screen words or numbers.

## Inputs

Brand (screenshot, logo, hex) or a stated default, the moment to show, size and length.

## Method

1) Read brand and moment. 2) Ask one batch of up to four questions. 3) Fill parts 1-7 from the brand. 4) Write part 8 as the scene. 5) Hand one paste-ready block to the builder.

## Expected artifact

A paste-ready eight-part prompt.

## Check

Build it and check numbers and words match the user's, brand colours and type used, the never list respected.

## Failure clue

Invented statistics; brief rewritten per video so outputs drift.

## Provenance

charlie947/motion-graphics-skills skills/motion-prompt-writer, motion-brief-writer; prompts/*.md

## Links

- alternative to [Structure a motion prompt as inputs, then direction](structure-a-motion-prompt-as-inputs-then-direction.md) (`method:structure-a-motion-prompt-as-inputs-then-direction`): fixes a reusable seven-part brand brief and varies only a scene part
- part of [motion-graphics-skills](../repo/charlie947--motion-graphics-skills.md) (`repo:charlie947/motion-graphics-skills`): method:write-an-eight-part-motion-prompt-brief-plus-scene provenance names 'charlie947 motion graphics skills'

## Linked from

- [First-try model showdown rendered by one renderer](../verifier/first-try-model-showdown-rendered-by-one-renderer.md) (`verifier:first-try-model-showdown-rendered-by-one-renderer`) verifies this
