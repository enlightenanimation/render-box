# Test home automations with what-if scenarios and native traces

Method · `method:test-home-automations-with-what-if-scenarios-and-native-traces`

Write Home Assistant automations as YAML with declared test devices and positive and negative scenarios, run them against the real Core to collect traces, and hand off a reviewed kit.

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

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
