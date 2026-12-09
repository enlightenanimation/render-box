# Require live evidence against the external service before done

Method · `method:require-live-evidence-against-the-external-service-before-done`

Offline checks cannot prove a reverse-engineered external service still behaves as captured; confirm the checkout is current before starting, and before claiming done exercise the change against the real service and keep the artefact.

- Also called: external service check, live verify, preflight freshness

## When to use

Work touches a generation path or any call into a service that changes without notice.

## Decide

Done requires a fresh live artefact, not only lint and unit tests.

## Inputs

Up-to-date checkout, a signed-in live profile.

## Method

Preflight: fetch and count commits behind the base. Postflight: run the changed command for real, save output ids and files, attach them to the PR.

## Expected artifact

Live run evidence attached to the change.

## Check

The artefact is newer than the last code edit and shows the expected output.

## Failure clue

Green offline suite while the live service now rejects the request shape.

## Provenance

https://github.com/ffroliva/gflow-cli skills/live-verify/SKILL.md

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`)
