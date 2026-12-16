# Report a CAD failure as a minimal replayable command script

Method · `method:report-a-cad-failure-as-a-minimal-replayable-command-script`

Turn a user complaint into a bug report that reproduces in a fresh design: version, exact message and numbers, a shortest command script, expected versus actual, and a screenshot; state what was seen, never a guessed cause.

- Source: https://github.com/tangency-labs/solidcraft/blob/3ccfe251c9463648fb1b5e9bd82434a1770e7d87/skills/solidcraft-reporting/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/solidcraft)
- Also called: bug report template, minimal repro, repro first

## When to use

A user says the CAD app crashed, a command failed or gave a wrong shape, or a number is off, and wants it fixed upstream.

## Decide

Report only observed facts; reproduce in a fresh design before filing; for platform-only bugs collect a recording or log first and keep everyone else's path unchanged.

## Inputs

the failing design or steps, app version and OS, the exact error text

## Method

Gather version and OS. Rebuild the problem in a new design with the fewest commands and save it as a command script. Run it to confirm it fails the same way. Write expected and actual results with exact numbers and the message, attach a screenshot, and fill the report template. For machine-specific bugs get the log or recording before writing code.

## Expected artifact

an issue-ready report with a replayable command script

## Check

the script reproduces the failure in a fresh session on the reported version

## Failure clue

a report naming a suspected kernel cause instead of the observed message; a repro that only fails inside the user's large design

## Provenance

tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-reporting/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 .agents/skills/solidcraft-repro-first/SKILL.md

## Links

- part of [SolidCraft](../repo/tangency-labs--solidcraft.md) (`repo:tangency-labs/solidcraft`): method:report-a-cad-failure-as-a-minimal-replayable-command-script provenance names 'tangency labs solidcraft'
