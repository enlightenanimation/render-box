# Raise PPTX import fidelity by clustering low-scoring pages

Method · `method:raise-pptx-import-fidelity-by-clustering-low-scoring-pages`

Score imported slides against the original rendering, pull the lowest scores, cluster them by symptom, decide whether each cluster is a parsing or a rendering fault, fix, and report per iteration.

- Source: https://github.com/thu-maic/openmaic
- Also called: pptx import, pptx to html, slide fidelity

## When to use

A PPTX-to-web slide importer must reproduce decks faithfully.

## Decide

Parser fault (group fill spread to children, custom geometry lost, text anchor ignored) versus renderer fault (canvas chrome, alignment).

## Inputs

Comparison runs with per-page scores; source decks.

## Method

Run comparison; sort by score; cluster symptoms; map each to parser or renderer code; fix; re-run; write an iteration report.

## Expected artifact

Per-iteration report and fixes with improved page scores.

## Check

Scores of the clustered pages rise without others falling.

## Failure clue

Fixing renderer symptoms in the parser; screenshots taken with UI chrome on.

## Provenance

thu-maic/openmaic packages/@openmaic/importer/SKILL.md

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`)
- uses [PowerPoint deck](../format/pptx.md) (`format:pptx`)
