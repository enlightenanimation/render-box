# Fact-check generated content by shortlisting high-risk claims

Method · `method:fact-check-generated-content-by-shortlisting-high-risk-claims`

After a course or document is complete, read all text once, shortlist only claims likely to hurt trust (exact numbers, dates, names, laws, formulas, absolutes, cross-page contradictions), verify those against sources, and fix or report.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: claim verification, fact check, hallucination check

## When to use

Generated teaching or explanatory content must be reliable without an exhaustive audit.

## Decide

Creating: correct obvious errors before delivery. Reviewing existing content: report evidence first and edit only on approval. Content resting on current facts: research first and keep a claim-to-source ledger.

## Inputs

Finished pages and narration; web or document sources.

## Method

Read every page's text and narration; shortlist high-signal risks; skip harmless simplifications; verify the shortlist; correct or flag; note remaining uncertainty at hand-off.

## Expected artifact

Corrected content plus a short list of material corrections or an evidence-backed report.

## Check

Each changed claim cites a fetched source; no contradiction remains across pages.

## Failure clue

Verifying everything and finishing nothing; silently editing content the user only asked to review.

## Provenance

thu-maic/openmaic skills/agent-runtime/fact-check, deep-research SKILL.md

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:fact-check-generated-content-by-shortlisting-high-risk-claims provenance names 'thu maic openmaic'
