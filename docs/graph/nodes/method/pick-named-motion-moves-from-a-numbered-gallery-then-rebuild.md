# Pick named motion moves from a numbered gallery, then rebuild them

Method · `method:pick-named-motion-moves-from-a-numbered-gallery-then-rebuild`

Show the user a numbered gallery of motion moves, camera moves, transitions, UI effects, looks and chart types with samples, receive their picks by id, and rebuild exactly those from each element's timing spec and reference code, or turn them into model prompts.

- Source: https://github.com/showheyohtaki/motion-prompt/blob/258f5f35016d1e2104aac9201f24df7a521cbe52/skills/motion-prompt/SKILL.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/showheyohtaki/motion-prompt)
- Also called: motion graphics vocabulary, motion prompt library, named animation moves, transition names

## When to use

A user wants motion but lacks the names for it.

## Decide

Rebuild from the element's spec (timings, easing) rather than from a free description.

## Inputs

Gallery, user picks or ids, target stack.

## Method

Open the gallery with the pick command; let the user tick elements; read each picked element's spec and Canvas 2D code; port it to the project's stack or write a video or image prompt from its spec; show side by side.

## Expected artifact

Implemented moves matching the picked ids.

## Check

Timings and easing match the element spec.

## Failure clue

Moves reinvented from a name alone, wrong easing.

## Provenance

showheyohtaki/motion-prompt skills/motion-prompt/SKILL.md, FORMAT.md

## Links

- part of [motion-prompt](../repo/showheyohtaki--motion-prompt.md) (`repo:showheyohtaki/motion-prompt`): method:pick-named-motion-moves-from-a-numbered-gallery-then-rebuild provenance names 'showheyohtaki motion prompt'
- uses [HTML](../format/html.md) (`format:html`): read in showheyohtaki/motion-prompt at 258f5f35016d: CONTRIBUTING.ja.md names 'html'
