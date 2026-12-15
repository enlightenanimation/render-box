# Convert a CAD or source asset to simulation-ready USD

Method · `method:convert-a-cad-asset-to-simulation-ready-usd`

Run conversion, material and physics assignment, conformance validation and packaging as ordered stages, verifying any model service used for property assignment first.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/omniverse-cad-to-simready/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: cad to usd, simready

## When to use

A product or prop must enter a robot or physics simulation as USD.

## Decide

Route single-stage requests to that stage; keep asset boundaries and shared references when optimizing.

## Inputs

CAD/source asset, target profile, optional model endpoint

## Method

Convert to USD; assign materials and physics (mass, colliders); run conformance validation; fix stage performance (load, memory, FPS) without flattening shared assets; package.

## Expected artifact

SimReady USD package with validation report

## Check

Conformance validation passes and the asset simulates with plausible mass and collision.

## Failure clue

Colliders missing; flattened stages losing reuse.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/omniverse-cad-to-simready/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:convert-a-cad-asset-to-simulation-ready-usd provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [USD](../format/usd.md) (`format:usd`): method:convert-a-cad-asset-to-simulation-ready-usd trigger names 'usd'
