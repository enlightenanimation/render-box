# Negotiate an SDK seam with an adversarial maintainer agent

Method · `method:negotiate-an-sdk-seam-with-an-adversarial-maintainer-agent`

When one hand writes both sides of a contract, spawn a subagent playing the producer's maintainer, pretend the boundary is FFI or a wire protocol, and argue each change as a feature request until the contract is clean.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/sdk-seam/SKILL.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: adversarial reviewer, api boundary review, sdk seam
- 'adversarial reviewer' also names, in rank order: `method:critic-agent-that-judges-against-owner-standards-but-never-authorises`

## When to use

Changing a package API and its consumer together.

## Decide

Default to a strict core that refuses; accept a customisation only when a deciding table justifies it.

## Inputs

The proposed change on both sides.

## Method

Write the change as a request to the producer; have a subagent profiled as its maintainer accept, reject or counter; iterate; apply only the agreed contract.

## Expected artifact

An agreed contract change and its rationale.

## Check

The producer side stays testable alone.

## Failure clue

Consumer-specific branches leak into the producer.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/sdk-seam/SKILL.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/sdk-design/SKILL.md

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:negotiate-an-sdk-seam-with-an-adversarial-maintainer-agent provenance names 'gridaco grida'
