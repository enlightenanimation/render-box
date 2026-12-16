# Clone a website from real source before browser probing

Method · `method:clone-a-website-from-real-source-before-browser-probing`

Site-cloning decision tree: scaffold a project, search code hosts for the real source first (deploy slugs often name the repo), only then probe the live site in a browser, pull every used asset local, grade complexity and build.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/skills/web-clone/SKILL.md
- Licence: Apache-2.0
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: site replica, website clone, 仿站

## When to use

Asked to replicate an existing website.

## Decide

Never trust model-guessed code when real source can be found; choose the rebuild path from the probe results and an honest complexity grade.

## Inputs

Target URL, product name, deploy host slug.

## Method

1) Scaffold. 2) Search GitHub by site name, product and deploy slug. 3) If none, scroll the page in a real browser, download images, fonts and media, write self-hosted font CSS and a URL-to-local map. 4) Grade complexity before promising. 5) Choose the path and build in the project.

## Expected artifact

A runnable local clone with local assets and a source map.

## Check

Side-by-side screenshots against the live site and a clone audit for residue and external links.

## Failure clue

Assets still served from the source CDN; layout reconstructed from screenshots when source existed.

## Provenance

nexu-io/open-design skills/web-clone/SKILL.md @cfd8c4f

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:clone-a-website-from-real-source-before-browser-probing provenance names 'nexu io open design'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in nexu-io/open-design at cfd8c4fa3a1e: skills/web-clone/SKILL.md names 'playwright'

## Linked from

- [Website clone handoff audit](../verifier/website-clone-handoff-audit.md) (`verifier:website-clone-handoff-audit`) verifies this
