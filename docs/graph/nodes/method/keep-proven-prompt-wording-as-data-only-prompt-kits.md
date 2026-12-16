# Keep proven prompt wording as data-only prompt kits

Method · `method:keep-proven-prompt-wording-as-data-only-prompt-kits`

Store reusable generation wording as versioned text templates with a few named slots and choices; the kit owns words only, never the model, provider, media or output size.

- Source: https://github.com/hypit-ai/hypit/blob/3297121b44aec2483d73b9f9615dfd25d85e875a/skills/hypit/references/production/prompt-kits.md
- First published 2026-07-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/hypit-ai/hypit)
- Also called: prompt kit, prompt template, text template source

## When to use

The same capture or performance wording keeps working across productions.

## Decide

Make a kit only when exact text or a small repeated choice improves real productions; keep one-off direction as plain text.

## Inputs

Prompt wording proven in production; the slots that vary (person, shot, setting).

## Method

1) Pick a kit by the direction needed (phone UGC capture, speaking performer, B-roll, motion transfer). 2) Read its template and defaults. 3) Fill slots from the brief and craft notes. 4) Connect references consistently with the kit's stated order. 5) When new wording proves itself, add it as a new kit version.

## Expected artifact

A filled prompt from a named kit version.

## Check

The rendered prompt text equals the template with only slot values changed.

## Failure clue

Splitting every sentence into parameters, or a kit that hard-codes a model.

## Provenance

https://github.com/hypit-ai/hypit/blob/3297121b44aec2483d73b9f9615dfd25d85e875a/skills/hypit/references/production/prompt-kits.md

## Links

- part of [Hypit](../repo/hypit-ai--hypit.md) (`repo:hypit-ai/hypit`): method:keep-proven-prompt-wording-as-data-only-prompt-kits provenance names 'hypit ai hypit'
