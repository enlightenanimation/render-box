# Test home automations with what-if scenarios and native traces

Method · `method:test-home-automations-with-what-if-scenarios-and-native-traces`

Write Home Assistant automations as YAML with declared test devices and positive and negative scenarios, run them against the real Core to collect traces, and hand off a reviewed kit.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/home-assistant/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: automation yaml, home assistant, scenario test

## When to use

An automation is wanted without risking real devices.

## Decide

Use labelled example devices; test both the trigger and the non-trigger cases.

## Inputs

Intent, device list.

## Method

Write automations.yaml and project.json scenarios; run in Core; read traces; revise; package kit.

## Expected artifact

automations.yaml, scenarios, traces.

## Check

Every scenario's expected action matches the trace.

## Failure clue

Automation firing in a negative scenario.

## Provenance

github.com/autonomous-ai/openharness store/agents/home-assistant

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:test-home-automations-with-what-if-scenarios-and-native-traces provenance names 'autonomous ai openharness'
