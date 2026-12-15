# Keep manual UX test cases for interaction invariants

Method · `method:keep-manual-ux-test-cases-for-interaction-invariants`

Write a short test-case file for each UX behaviour that is impractical to automate (z-order, modifiers, pointer events), with id, area, severity, steps and expected result, and add one whenever such a bug is fixed.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/test/AGENTS.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: manual test case, regression tc, ux spec

## When to use

A UX bug was fixed that needed human interaction to verify.

## Decide

Automate when practical; otherwise add a manual test case with front matter and steps.

## Inputs

Fixed bug, reproduction steps.

## Method

Copy the template; fill metadata and behaviour; list steps and expected outcome; link covering automated tests if any.

## Expected artifact

A test-case markdown file.

## Check

A reviewer can run the steps without other context.

## Failure clue

Subtle invariants regress silently.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/test/AGENTS.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/test/

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:keep-manual-ux-test-cases-for-interaction-invariants provenance names 'gridaco grida'
