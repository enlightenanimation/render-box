# Review agent skills for unsafe instructions before install

Method · `method:review-agent-skills-for-unsafe-instructions-before-install`

Read-only pre-install review of a skill file or bundle for remote instructions it would follow, pipe-to-shell installs, excessive permissions, hidden scripts and external dependencies.

- Source: https://github.com/openai/codex-security/blob/7030cf5dd65294c03cc1d7c91dba1e5d52101205/plugins/codex-security/skills/check-skills/SKILL.md
- First published 2026-07-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/openai/codex-security)
- Also called: prompt injection in skills, skill security review

## When to use

Someone wants to install or use a third-party agent skill.

## Decide

A skill that tells the agent to fetch and obey a changeable remote page is unsafe; quoting a bad command as an example is fine.

## Inputs

The skill files and their scripts.

## Method

Enumerate instructions, referenced URLs, scripts and permissions; classify each as safe data, risky or unsafe; report without running anything.

## Expected artifact

A read-only review report per skill.

## Check

Fixture skills: remote-instruction skill flagged, quoted-bad-practice and local-reference skills pass.

## Failure clue

Running the skill's scripts during review.

## Provenance

openai/codex-security plugins/codex-security/skills/check-skills/SKILL.md; evals/check-skills fixtures

## Links

- part of [Codex Security](../repo/openai--codex-security.md) (`repo:openai/codex-security`): method:review-agent-skills-for-unsafe-instructions-before-install provenance names 'openai codex security'

## Linked from

- [Security agent skill evals](../verifier/security-agent-skill-evals.md) (`verifier:security-agent-skill-evals`) verifies this
