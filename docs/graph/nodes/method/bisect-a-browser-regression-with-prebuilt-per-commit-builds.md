# Bisect a browser regression with prebuilt per-commit builds

Method · `method:bisect-a-browser-regression-with-prebuilt-per-commit-builds`

Find the upstream commit behind a regression by bisecting prebuilt per-commit browser builds or published package versions side by side, without a browser checkout or build.

- Source: https://github.com/microsoft/playwright/blob/61be99fb36d639fb774436f3b1a95d86c9069261/.claude/skills/playwright-bisect-chromium/SKILL.md
- First published 2019-11-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/microsoft/playwright)
- Also called: chromium bisect, regression between releases, version bisect

## When to use

A repro passes on an older browser or library version and fails on a newer one.

## Decide

Use prebuilt artefacts (per-commit Chrome for Testing builds, published npm versions) rather than building from source.

## Inputs

a minimal repro script, the good and bad versions

## Method

Reduce the failure to a script with a clear pass/fail exit. List available prebuilt builds between good and bad. Binary-search: download a build, run the repro, record the result. For library versions install both side by side and read the compiled output. Report the first bad commit range and its changelog.

## Expected artifact

a first-bad commit or version range with the repro

## Check

the repro fails on the reported first-bad build and passes on its parent

## Failure clue

flaky repro producing a wrong range; testing with mismatched driver and browser

## Provenance

microsoft/playwright@61be99fb36 .claude/skills/playwright-bisect-chromium/SKILL.md; microsoft/playwright@61be99fb36 .claude/skills/playwright-dev/bisect-published-versions.md

## Links

- part of [Playwright](../repo/microsoft--playwright.md) (`repo:microsoft/playwright`): method:bisect-a-browser-regression-with-prebuilt-per-commit-builds provenance names 'microsoft playwright'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): method:bisect-a-browser-regression-with-prebuilt-per-commit-builds provenance names 'playwright'
