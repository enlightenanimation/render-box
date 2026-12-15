# Publish a local project to GitHub with separate visibility and deploy gates

Method · `method:publish-project-to-github`

Scope a clean repository, write a project-specific README with a real preview and remix prompt, push safely, configure Pages when compatible, and verify the live URL; a push is not proof the site works.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/publish-project-to-github/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: GitHub Pages, open source a demo, publish repo

## When to use

Uploading or open-sourcing a finished local web experiment.

## Decide

Treat repository creation, public visibility and deployment as three separate gates.

## Inputs

Local project folder, intended visibility.

## Method

Scope files; check name availability; write README and preview image; verify locally; create repo; push; enable Pages; fetch the deployed URL and inspect it.

## Expected artifact

A public repo with README, preview and working Pages URL.

## Check

Live URL loads with no console errors and matches the local build.

## Failure clue

Secrets or unrelated files pushed, broken asset paths on Pages.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/publish-project-to-github/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:publish-project-to-github provenance names 'mengto skills'
