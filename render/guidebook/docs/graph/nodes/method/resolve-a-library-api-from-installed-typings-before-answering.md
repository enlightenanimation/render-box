# Resolve a library API from installed typings before answering

Method · `method:resolve-a-library-api-from-installed-typings-before-answering`

Before writing or explaining code for a fast-moving library, read the installed package version and grep its shipped type declarations for every name you plan to use; local typings beat docs and memory, and anything unverifiable is said to be unverified.

- Source: https://github.com/tradingview/lightweight-charts/blob/a7beaab2bb758e247b3298e98e2d89d8b0004453/.github/skills/lightweight-charts/SKILL.md
- First published 2019-05-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/tradingview/lightweight-charts)
- Also called: avoid hallucinated api, check installed version, typings first

## When to use

An agent writes code against a library whose API changed across major versions (e.g. a charting library v4 to v5).

## Decide

Detect consumer app versus upstream checkout; use node_modules typings or dist/typings first, then source, then docs.

## Inputs

Project folder; library name.

## Method

Print the installed package version; grep the declaration file for each export, option and method; note version-specific conventions (explicit series-type imports, timestamps in seconds); if the declaration is unavailable, say what could not be verified instead of inventing names.

## Expected artifact

Code or answer using only names that exist in the installed version.

## Check

Every API name in the answer greps in the installed typings.

## Failure clue

Snippets mixing v4 and v5 calls; option names that do not exist.

## Provenance

https://github.com/tradingview/lightweight-charts/blob/a7beaab2bb758e247b3298e98e2d89d8b0004453/.github/skills/lightweight-charts/SKILL.md

## Links

- part of [Lightweight Charts](../repo/tradingview--lightweight-charts.md) (`repo:tradingview/lightweight-charts`): method:resolve-a-library-api-from-installed-typings-before-answering provenance names 'tradingview lightweight charts'
