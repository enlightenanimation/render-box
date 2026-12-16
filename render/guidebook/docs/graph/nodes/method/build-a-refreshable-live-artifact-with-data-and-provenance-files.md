# Build a refreshable live artifact with data and provenance files

Method · `method:build-a-refreshable-live-artifact-with-data-and-provenance-files`

Make a data-backed HTML view refreshable without redesign by splitting it into a bound template, a data file, an artifact descriptor and a provenance record, refreshing only data through connectors with credentials and raw fields kept out.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/design-templates/live-artifact/SKILL.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: live dashboard, refreshable report

## When to use

A dashboard or report should stay current after the first render.

## Decide

Separate presentation from data; refuse artifacts whose data carries credential-like or forbidden raw fields.

## Inputs

A template, connector or local data source, refresh rules.

## Method

1) Write template.html with bindings. 2) Write data.json, artifact.json (DTO, bindings) and provenance.json (source, query, fetched time). 3) Render index.html from template plus data. 4) To refresh, re-run the source and replace data and provenance only. 5) Validate against the schema and redaction rules.

## Expected artifact

index.html, template.html, artifact.json, data.json, provenance.json.

## Check

Schema validation passes; the invalid examples (credential-like fields, forbidden raw fields) are rejected; a refresh changes data without touching the template.

## Failure clue

Data hard-coded in HTML; secrets or raw provider payloads in data.json.

## Provenance

nexu-io/open-design design-templates/live-artifact/SKILL.md and specs/2026-04-29-live-artifacts/examples @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:build-a-refreshable-live-artifact-with-data-and-provenance-files provenance names 'nexu io open design'
- uses [HTML](../format/html.md) (`format:html`): method:build-a-refreshable-live-artifact-with-data-and-provenance-files summary names 'html'
- uses [JSON](../format/json.md) (`format:json`): method:build-a-refreshable-live-artifact-with-data-and-provenance-files method names 'json'
