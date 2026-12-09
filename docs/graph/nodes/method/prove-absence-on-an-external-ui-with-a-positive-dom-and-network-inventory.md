# Prove absence on an external UI with a positive DOM and network inventory

Method · `method:prove-absence-on-an-external-ui-with-a-positive-dom-and-network-inventory`

Before claiming a feature of a service you do not own is missing or broken, capture what is there (DOM inventory, network log, HAR); a selector that fails to match is evidence about the selector, never about the feature.

- Also called: blackbox evidence, selector timeout, spike

## When to use

Someone is about to write "X is not supported" or add a guard, capability table or known-issue entry asserting absence.

## Decide

Only a positive observation of absence counts; a timeout does not.

## Inputs

Live session on the external surface, browser automation.

## Method

Load the surface, dump the interactive DOM and network calls, search for the feature by role and text, record the evidence file, then decide.

## Expected artifact

An evidence artefact listing what exists, attached to the claim.

## Check

The claim cites the inventory; a reviewer can rerun the capture.

## Failure clue

A chain of conclusions grown from one readiness timeout.

## Provenance

https://github.com/ffroliva/gflow-cli skills/spike/SKILL.md

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)
