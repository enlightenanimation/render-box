# Protect chosen game states with screenshot baselines

Method · `method:protect-chosen-game-states-with-screenshot-baselines`

Add screenshot baselines only for two to five valuable, seedable states (active play desktop and mobile, pause, fail, signature scene), and defer them for random or particle-dominated scenes.

- Source: https://github.com/majidmanzarpour/threejs-game-skills
- Also called: golden images, screenshot baseline, visual regression

## When to use

A browser game's look or HUD fit must not regress between releases.

## Decide

Add baselines when quality was asked for, HUD fit regressed before, or imported assets must be proven visible; defer for prototypes and unseedable scenes; say which and why.

## Inputs

Test hooks to seed and set state, Playwright, target viewports.

## Method

Seed, set each state, capture, mask only volatile regions, compare with a tolerance; animated models get a motion pass at fixed frames.

## Expected artifact

Baseline images per state and viewport.

## Check

Baselines are stable across reruns on the same commit.

## Failure clue

Masks so large they hide the assertion; baselines on random scenes that flake.

## Provenance

https://github.com/majidmanzarpour/threejs-game-skills (threejs-qa-release/references/visual-test-harness.md)

## Links

- part of [threejs-game-skills](../repo/majidmanzarpour--threejs-game-skills.md) (`repo:majidmanzarpour/threejs-game-skills`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)

## Linked from

- [Browser game invariants, visual and FPS suite](../verifier/browser-game-invariants-visual-and-fps-suite.md) (`verifier:browser-game-invariants-visual-and-fps-suite`) alternative to this
