# Separate the fixing agent from the deploying runner

Method · `method:separate-the-fixing-agent-from-the-deploying-runner`

An unattended production loop where the agent only triages, fixes and commits; a scripted runner then tests, pushes, deploys, smoke-tests and rolls back on failure.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/services/autopilot/prompt.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: agent cannot deploy, autopilot loop, unattended repair agent

## When to use

Letting an agent repair production on a schedule.

## Decide

Block push and deploy commands for the agent; the runner owns release and rollback.

## Inputs

Triage findings for the tick; repository; test suite.

## Method

Each tick: runner collects triage JSON; agent fixes or records why not, and commits; runner runs tests, pushes, deploys, smoke-tests, reverts on failure.

## Expected artifact

Commits per tick and a runner log of deploy and rollback outcomes.

## Check

Smoke test after deploy; automatic rollback proven.

## Failure clue

Agent waiting on a question nobody answers; a broken deploy left live.

## Provenance

nirholas/three.ws@3c76d24 services/autopilot/prompt.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:separate-the-fixing-agent-from-the-deploying-runner provenance names 'nirholas three ws'
