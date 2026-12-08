# Benchmark a skill as a prompt pack and in the real harness

Method · `method:benchmark-a-skill-as-prompt-pack-and-in-the-real-harness`

Evaluate a skill two ways: compile it into a system prompt for bare API calls on fixed briefs, and run the real agent CLI with the skill to check it loaded, which references it read and what it cost.

- Also called: skill eval, two-tier skill benchmark

## When to use

A skill must be measured across models and harnesses.

## Decide

Separate how much works as pure prompt from conformance in the real harness.

## Inputs

Briefs with expected outcome types, model arms, the skill.

## Method

Compile pack; run each brief per model; run CLI arm invoking the skill by name; parse transcript for stamp, files, reads, cost; lint and judge outputs; report.

## Expected artifact

Run tree with outputs and a report.

## Check

Briefs include traps (fabricated metrics, decline cases) with expected behaviour.

## Failure clue

Assuming skills auto-trigger in non-interactive runs.

## Provenance

nutlope/hallmark eval/README.md

## Links

- part of [hallmark](../repo/nutlope--hallmark.md) (`repo:nutlope/hallmark`)
