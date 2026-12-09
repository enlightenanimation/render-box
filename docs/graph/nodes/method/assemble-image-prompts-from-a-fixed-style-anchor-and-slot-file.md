# Assemble image prompts from a fixed style anchor and slot file

Method · `method:assemble-image-prompts-from-a-fixed-style-anchor-and-slot-file`

Keep a style package of fixed prompt texts (a material anchor plus per-asset-type notes) and let the agent write only a small slot file (character, action, scene) that a script merges into the final prompt.

- Also called: consistent image style, prompt templates, slot filling, style anchor

## When to use

Many generated images must share one look across a project.

## Decide

The agent never writes style text; only slots vary. The anchor states material, real lighting direction and palette, and avoids cast-shadow wording for transparent assets.

## Inputs

Style folder (anchor, per-type notes, shared parts) and a slot file with bracketed names.

## Method

For each asset type concatenate style anchor, the type template, the style notes for that type and common rules; substitute the slot text; send the merged prompt.

## Expected artifact

Prompts whose only differences across a project are the slots.

## Check

Diff two prompts from one project: only slot text differs; generated assets match the style reference.

## Failure clue

Style words leaking into slots, or shadows requested on transparent cut-outs.

## Provenance

lemo-animi references/prompts.md and styles/*/prompts

## Links

- part of [lemo-animi](../repo/lemomo-ai--lemo-animi.md) (`repo:lemomo-ai/lemo-animi`)
