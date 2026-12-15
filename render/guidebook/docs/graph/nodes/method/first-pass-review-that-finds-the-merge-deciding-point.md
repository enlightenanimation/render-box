# Write a first-pass review that finds the one or two merge-deciding points

Method · `method:first-pass-review-that-finds-the-merge-deciding-point`

An AI first review reads trusted review rules and untrusted PR inputs, checks the description's claims against the diff, cannot run code so reviews test code instead of claiming results, and reports only important findings, nothing when nothing matters.

- Source: https://github.com/docling-project/docling/blob/6967150595bb60d67bbca17c5bce398049c23f1f/.github/ai-triage/review-prompt.md
- First published 2024-07-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/docling-project/docling)
- Also called: ai code review, first review, pr review prompt

## When to use

A human reviewer wants a short pre-read before the code.

## Decide

Prefer one correct finding over many; never claim a test result that was not run.

## Inputs

PR metadata, diff, discussion threads, repository review skill.

## Method

Fix the scope (base and head commits, earlier findings). Follow input through changed code to user-visible output. Check tests cover the change. Report ranked findings with the contract affected; re-reviews verify each earlier finding.

## Expected artifact

A short review with reproducible findings.

## Check

Each finding names a reproducible failure or contract; empty review when none.

## Failure clue

Long reviews of style nits; trusting the PR description.

## Provenance

docling-project/docling .github/ai-triage/review-prompt.md, .agents/skills/review/SKILL.md

## Links

- part of [docling](../repo/docling-project--docling.md) (`repo:docling-project/docling`): method:first-pass-review-that-finds-the-merge-deciding-point provenance names 'docling project docling'
