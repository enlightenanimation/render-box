# Turn API docs into a navigable agent skill tree

Method · `method:turn-api-docs-into-a-navigable-skill-tree`

Convert a large markdown docs site into a root SKILL.md with core concepts and linked subskills per task, installed into the project so an agent loads only the part of the API a task needs.

- Source: https://github.com/anteloc/ldraw-nova/blob/4070dfeab438a75719a9777b49be52a38c654f2b/.agents/skills/iskillz/SKILL.md
- First published 2026-09-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/anteloc/ldraw-nova)
- Also called: docs to skills, iskillz, skill tree

## When to use

A project depends on a library or API whose docs are large or unfamiliar and no skill exists for it.

## Decide

Build a tree, not one flat skill: root holds concepts and a task index; each subskill covers one task; fetch docs from the repo or a local folder.

## Inputs

Markdown docs (e.g. a mkdocs site) from git or a local folder; the target project.

## Method

Fetch the docs; run the skill-tree script to build root plus subskills; review the root's concept summary and task links; install into the project's skills folder; let agents open only the subskill a task names.

## Expected artifact

An installed folder of SKILL.md files: one root, linked subskills.

## Check

The root stays small; each subskill opens standalone; an agent finds the right subskill from the root index.

## Failure clue

A single giant skill that bloats context; subskills that mix concerns.

## Provenance

anteloc/ldraw-nova .agents/skills/iskillz/SKILL.md (licence AGPL-3.0 declared in the skill)

## Links

- part of [ldraw-nova](../repo/anteloc--ldraw-nova.md) (`repo:anteloc/ldraw-nova`): method:turn-api-docs-into-a-navigable-skill-tree provenance names 'anteloc ldraw nova'
