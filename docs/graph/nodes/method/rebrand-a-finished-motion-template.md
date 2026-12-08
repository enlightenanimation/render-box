# Re-brand a finished motion template without retiming it

Method · `method:rebrand-a-finished-motion-template`

When handed a tuned motion composition and asked for 'this but for brand X', change only copy, colour, marks, type, icons and story; keep every frame number, ease and track, then validate the composition.

- Source: https://github.com/heygen-com/hyperframes-launches/blob/main/heygen-apple-motion/01-ui-sting/AGENTS.md
- Also called: hyperframes template, motion template, rebrand template

## When to use

A request to adapt a finished HyperFrames (or similar) template to another brand.

## Decide

Treat it as a re-brand, never a fresh authoring job.

## Inputs

The template project, the new brand's assets and copy.

## Method

Read the template's re-brand notes; swap tokens, logos, fonts and words; keep timing untouched; render and compare against the original's beats.

## Expected artifact

The same film in the new brand with identical timing.

## Check

Frame-number diff of timing tracks is empty; render passes the framework's lint and validation.

## Failure clue

Rewritten animation timing, broken eases, layouts overflowing with longer copy.

## Provenance

https://github.com/heygen-com/hyperframes-launches/blob/main/heygen-apple-motion/01-ui-sting/AGENTS.md

## Links

- part of [HyperFrames Launches](../repo/heygen-com--hyperframes-launches.md) (`repo:heygen-com/hyperframes-launches`)
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)
- uses [web.capture](../op/web.capture.md) (`op:web.capture`)
