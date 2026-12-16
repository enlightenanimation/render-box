# Keep a skill's stated facts true with tests run after each upgrade

Method · `method:keep-a-skills-stated-facts-true-with-tests-run-after-each-upgrade`

Every trap, convention and correction written in an agent skill has a test against the real application; after an upgrade the tests are rerun and the skill text is fixed where they fail.

- Source: https://github.com/tangency-labs/solidcraft/blob/3ccfe251c9463648fb1b5e9bd82434a1770e7d87/skills/solidcraft-checking/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/solidcraft)
- Also called: skill drift, skill fact tests, trap tests
- 'skill drift' also names, in rank order: `method:ship-the-agent-skill-from-the-binary-matched-to-its-version`

## When to use

A skill documents traps and conventions of a tool that keeps changing versions.

## Decide

Treat each factual line in the skill as a test case tied to the version it was checked on.

## Inputs

the skill text, a scripted session of the application, the version number

## Method

Record next to each fact the version it was checked against. Write a test per trap or convention that drives the real application and asserts the stated behaviour. After each upgrade run the tests and edit the text of every failing fact; record the new version.

## Expected artifact

a skill whose facts carry a checked version and a passing test suite

## Check

the fact tests pass against the current application version

## Failure clue

a skill line describing behaviour the current version no longer has; tests that check helper scripts but not the facts

## Provenance

tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-checking/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-checking/scripts/tests/

## Links

- part of [SolidCraft](../repo/tangency-labs--solidcraft.md) (`repo:tangency-labs/solidcraft`): method:keep-a-skills-stated-facts-true-with-tests-run-after-each-upgrade provenance names 'tangency labs solidcraft'
