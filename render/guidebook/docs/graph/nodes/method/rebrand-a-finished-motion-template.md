# Re-brand a finished motion template without retiming it

Method · `method:rebrand-a-finished-motion-template`

When handed a tuned motion composition and asked for 'this but for brand X', change only copy, colour, marks, type, icons and story; keep every frame number, ease and track, then validate the composition.

- Source: https://github.com/heygen-com/hyperframes-launches/blob/d7ac35069d74a3a437780579b3b7fe2f3eeace5f/heygen-apple-motion/01-ui-sting/AGENTS.md
- First published 2026-04-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes-launches)
- Also called: hyperframes template, motion template, rebrand template
- 'motion template' also names, in rank order: `method:author-a-motion-film-as-an-addressable-scene-table`, `method:fill-a-tested-animation-recipe-with-content-data`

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

- part of [HyperFrames Launches](../repo/heygen-com--hyperframes-launches.md) (`repo:heygen-com/hyperframes-launches`): method:rebrand-a-finished-motion-template provenance names 'heygen com hyperframes launches'
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): read in heygen-com/hyperframes-launches at d7ac35069d74: heygen-apple-motion/01-ui-sting/AGENTS.md names 'hyperframes', which op:web.capture runs (tool:hyperframes)
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:rebrand-a-finished-motion-template trigger names 'hyperframes'
