# Stay with a change until checks, reviews and production are clean

Method · `method:stay-with-a-change-until-checks-reviews-and-production-are-clean`

Two watch loops: before merge, poll a pull request's checks, comments and review threads until every actionable item is resolved; after release, verify what users receive (packages, production, installed plugins, late reports) through an observation window.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/babysit/SKILL.md
- First published 2025-08-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/thedotmack/claude-mem)
- Also called: babysit pr, childhood, post-release verification, watch ci
- 'babysit pr' also names, in rank order: `method:coordinate-many-agents-on-one-kernel-through-claimed-reported-failures`

## When to use

An agent opened a PR or shipped a release and must not stop at the first green check.

## Decide

A merge or publish command starts the verification work; it does not end it.

## Inputs

PR number or release tag; CI, review and production access.

## Method

1) Identify PR, branch and base (or the release tag, merge commit and deployment). 2) Poll at 30-60 s until checks finish. 3) Read new comments and threads, fix actionable ones, reply, resolve. 4) After release, fetch the published package and production responses and compare with the tag. 5) Fix verified regressions in scope; close when the window is clean.

## Expected artifact

A clean PR or a release report with observed production evidence.

## Check

No unresolved threads; published artefact hash matches the tag build.

## Failure clue

Declaring done on a green check while review threads or late CI remain open.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/babysit/SKILL.md ; https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/childhood/SKILL.md

## Links

- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`): method:stay-with-a-change-until-checks-reviews-and-production-are-clean provenance names 'thedotmack claude mem'
