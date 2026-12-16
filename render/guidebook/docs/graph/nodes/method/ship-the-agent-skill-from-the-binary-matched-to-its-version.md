# Ship the agent skill from the binary, matched to its version

Method · `method:ship-the-agent-skill-from-the-binary-matched-to-its-version`

The tool prints its own agent skill and references for the exact installed version, and installs it into each agent's skill folder; an agent whose copy names a different version reads the printed one.

- Source: https://github.com/shinyobjectz/raea/blob/3ad8c2cd855cd2017cc9e1b274c53d4c45e469d6/docs/manual/reference/cli/skill.md
- First published 2026-10-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/shinyobjectz/raea)
- Also called: raea skill, skill drift, skills install --agent, versioned skill
- 'skill drift' also names, in rank order: `method:keep-a-skills-stated-facts-true-with-tests-run-after-each-upgrade`

## When to use

A CLI tool is used by several coding agents and its skill text drifts from the installed version.

## Decide

The binary is the source of truth for its skill; skill front matter records the version it came with.

## Inputs

The CLI's help JSON; skill source; target agents.

## Method

1) Generate the skill references (cli, files, sdk) from the CLI's own help output. 2) Provide `tool skill [--reference X]` to print them. 3) Provide `tool skills install --agent A` writing to that agent's folder (optionally hooks and MCP). 4) In the skill, instruct: if your copy's version differs from `tool --version`, read `tool skill`.

## Expected artifact

Version-stamped skill files in each agent's skill folder.

## Check

Skill version equals tool --version; generated reference regions match help --json.

## Failure clue

Agents follow flags removed two versions ago.

## Provenance

shinyobjectz/raea docs/manual/reference/cli/skill.md

## Links

- part of [raea](../repo/shinyobjectz--raea.md) (`repo:shinyobjectz/raea`): method:ship-the-agent-skill-from-the-binary-matched-to-its-version provenance names 'shinyobjectz raea'
