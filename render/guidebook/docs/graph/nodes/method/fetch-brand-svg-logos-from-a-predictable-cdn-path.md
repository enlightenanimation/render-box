# Fetch brand SVG logos from a predictable CDN path

Method · `method:fetch-brand-svg-logos-from-a-predictable-cdn-path`

Get brand and cloud-service icons as SVG by slug and variant from a fixed CDN URL pattern instead of scraping.

- Source: https://github.com/glincker/thesvg/blob/59e5c85467b97ef9073e95244e3b8132c86fab2c/skills/thesvg/SKILL.md
- Licence: MIT
- First published 2026-03-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/glincker/thesvg)
- Also called: brand logo SVG, cloud architecture icons, icon CDN

## When to use

A page, deck or video needs a real brand or cloud service mark.

## Decide

Use the jsDelivr path for automated fetches and the site path for user-facing embeds; use generic UI icon sets for non-brand icons.

## Inputs

Brand slug, variant (default, mono, light, dark, wordmark, color).

## Method

Build the URL from slug and variant, fetch, embed the markup or link.

## Expected artifact

An SVG of the requested mark.

## Check

HTTP 200 and an svg root element; variant matches background.

## Failure clue

Guessed slugs; using brand marks where generic icons are meant.

## Provenance

glincker/thesvg skills/thesvg/SKILL.md

## Links

- part of [thesvg](../repo/glincker--thesvg.md) (`repo:glincker/thesvg`): method:fetch-brand-svg-logos-from-a-predictable-cdn-path provenance names 'glincker thesvg'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- uses [SVG](../format/svg.md) (`format:svg`): method:fetch-brand-svg-logos-from-a-predictable-cdn-path summary names 'svg'
