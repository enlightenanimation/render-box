# Find out how a device or app talks before integrating it

Method · `method:reverse-engineer-devices-and-apps`

Work out a device protocol with the smallest tools first, climbing published API, then open-source prior work, then the vendor app's public strings; never bypass auth or DRM; confirm every command by the device's own readback within tolerances.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/mac-development/reverse-engineer-devices-and-apps/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: confirm by readback, device integration, protocol discovery

## When to use

Writing an integration for a real device or third-party app with unclear protocol.

## Decide

Use the source ladder in order; label unverified behaviour; one interface for simulated and real providers.

## Inputs

The device on the local network, discovery tools, open-source libraries, recorded replies.

## Method

Observe discovery and traffic; write down the protocol; build a provider behind one protocol shared with a simulator; mark commands pending until the device report matches; record real replies to replay in tests; pin LAN certificates per host; rate-limit and merge commands.

## Expected artifact

A documented protocol note, a provider with simulated twin, and replay tests.

## Check

Device readback matches the command within stated tolerances before the UI shows success; recorded-reply tests pass.

## Failure clue

UI showing success with no readback; global certificate validation switched off; flooding the device with slider events.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/mac-development/reverse-engineer-devices-and-apps/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:reverse-engineer-devices-and-apps provenance names 'mengto skills'

## Linked from

- [Device readback within tolerance](../verifier/device-readback-within-tolerance.md) (`verifier:device-readback-within-tolerance`) verifies this
