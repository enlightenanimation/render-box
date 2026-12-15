# Generate an agent CLI surface from API discovery documents

Method · `method:generate-an-agent-cli-surface-from-api-discovery-documents`

Build a CLI whose commands are created at run time from each service's discovery JSON, so new API methods appear without new code; agents call it with JSON params and body flags and get JSON back.

- Source: https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/AGENTS.md
- First published 2026-03-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/googleworkspace/cli)
- Also called: dynamic discovery cli, google workspace cli, gws
- 'google workspace cli' also names, in rank order: `repo:googleworkspace/cli`

## When to use

Giving agents broad, current coverage of a large REST API.

## Decide

Parse discovery documents at run time instead of generated client crates; JSON in, JSON out; dry-run for writes.

## Inputs

Discovery URL pattern per service.

## Method

Register the service; fetch and cache its discovery document; build nested commands for resources and methods; map params and body to flags; add pagination and file upload helpers.

## Expected artifact

A CLI covering every method of the registered services.

## Check

A newly published API method is callable with no code change.

## Failure clue

Shell quoting of ranges or JSON breaks calls.

## Provenance

https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/AGENTS.md; https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/skills/gws-shared/SKILL.md

## Links

- part of [Google Workspace CLI](../repo/googleworkspace--cli.md) (`repo:googleworkspace/cli`): method:generate-an-agent-cli-surface-from-api-discovery-documents summary names 'cli'
