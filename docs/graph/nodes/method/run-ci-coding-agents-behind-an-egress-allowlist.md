# Run CI coding agents behind an egress allowlist

Method · `method:run-ci-coding-agents-behind-an-egress-allowlist`

Jobs that run a coding agent in CI use a firewalled runner, an enforced host allowlist and an automatic permission mode.

- Source: https://github.com/anthropics/claude-code/blob/c068eb9daee2cfc131507abe755b05bfddd334d1/CHANGELOG.md
- First published 2025-02-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/anthropics/claude-code)
- Also called: CI agent security, allowlist, egress firewall

## When to use

A repository workflow calls a coding agent on untrusted issue or PR text.

## Decide

Enforce outbound filtering; add hosts only through the allowlist file.

## Inputs

Workflow files, allowlist file.

## Method

Pin the job to the firewall runner, keep the allowlist in enforce mode, run the agent step in automatic permission mode.

## Expected artifact

Agent jobs that cannot reach unlisted hosts.

## Check

Audit workflows for runner and mode on every agent step.

## Failure clue

A new job on an unfiltered runner.

## Provenance

anthropics/claude-code CLAUDE.md

## Links

- part of [Claude Code](../repo/anthropics--claude-code.md) (`repo:anthropics/claude-code`): method:run-ci-coding-agents-behind-an-egress-allowlist provenance names 'anthropics claude code'
