# Write generation prompts from visible verbs and measurable facts

Method · `method:write-generation-prompts-from-visible-verbs-and-measurable-facts`

Sentence rules for image and video prompts: only visible verbs and checkable positions or quantities, one action per sentence, emotions written as visible behaviour, each fact once, no mood adjectives; choose the template by the model's confirmed input mode.

- Source: https://github.com/hbai-ltd/toonflow-app/blob/4c38a988cf15864603b322baa1cf23be2e4f1bad/packages/skills/workflow/references/methods/promptWriting.md
- First published 2026-01-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/HBAI-Ltd/Toonflow-app)
- Also called: prompt sentence rules, video prompt template by input mode, visible verbs prompt

## When to use

Writing any prompt for an image or video model from a storyboard.

## Decide

Pick the template by what the model actually accepts (multi-reference text, single first frame, first and last frame); do not reuse a template whose fields the model lacks.

## Inputs

Confirmed storyboard shot, reference assets, the model's schema.

## Method

Rewrite each shot into sentences with one observable action each; positions as frame thirds, distances, heights, timecodes; replace feelings with behaviour; remove contradictions and repeats; drop cinematic adjectives; fill the template matching the confirmed input mode.

## Expected artifact

Model-ready prompts per shot.

## Check

Every sentence names something a viewer could check in the frame.

## Failure clue

Three actions in one sentence each half done; contradictory facts make the model pick one.

## Provenance

hbai-ltd/toonflow-app packages/skills/workflow/references/methods/promptWriting.md, v118workflow/references/knowledge/videoPromptCraft.md, imagePromptCraft.md

## Links

- part of [Toonflow](../repo/hbai-ltd--toonflow-app.md) (`repo:hbai-ltd/toonflow-app`): method:write-generation-prompts-from-visible-verbs-and-measurable-facts provenance names 'hbai ltd toonflow app'
