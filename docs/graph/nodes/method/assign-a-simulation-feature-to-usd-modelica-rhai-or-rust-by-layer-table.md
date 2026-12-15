# Assign a simulation feature to USD, Modelica, Rhai or Rust by a layer table

Method · `method:assign-a-simulation-feature-to-usd-modelica-rhai-or-rust-by-layer-table`

Before adding behaviour, decide its single owner: scene identity, topology and standard facts in USD; continuous equations and domain state in Modelica; sequencing, policy, checks and verdicts in Rhai scripts; generic mechanisms, parsers and hot paths in Rust.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/rust-rhai-modelica-boundary/SKILL.md
- First published 2022-05-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/LunCoSim/lunco-sim)
- Also called: digital twin architecture, layer ownership, usd modelica rhai rust, where does this belong

## When to use

A new component, sensor, controller, setting, parser or test is about to be added to a multi-domain simulator.

## Decide

Pick one authoritative owner and the smallest rebuild and test surface that can express the contract; prefer standard USD schemas over custom fields.

## Inputs

The feature request, existing schemas, Modelica library, script tools.

## Method

Check capability discovery first. Classify each fact: identity, hierarchy, transforms, materials and physics topology go to USD with standard schemas; differential and algebraic state and physical networks go to Modelica, reusing existing models; mission sequencing, lint rules and verification verdicts go to Rhai policies; only generic lifecycle, composition, validation and proven hot loops go to Rust. Keep each rule out of the layers that do not own it and remove duplicates.

## Expected artifact

A design note naming the owner of each fact and the test that proves it.

## Check

No fact is authored in two layers; tests run in the owning layer through production paths.

## Failure clue

Policy hard-coded in Rust or continuous maths written in a script means the boundary was skipped.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/rust-rhai-modelica-boundary/SKILL.md

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`): method:assign-a-simulation-feature-to-usd-modelica-rhai-or-rust-by-layer-table provenance names 'luncosim lunco sim'
- uses [USD](../format/usd.md) (`format:usd`): method:assign-a-simulation-feature-to-usd-modelica-rhai-or-rust-by-layer-table summary names 'usd'
