# Read USD real attributes regardless of authored precision

Method · `method:read-usd-real-attributes-regardless-of-authored-precision`

Read real-valued USD attributes through a reader that accepts float or double and converts, because a typed scalar read matches only the authored precision and silently returns nothing for the other, dropping the value.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/crates/lunco-usd-bevy/AGENTS.md
- First published 2022-05-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/LunCoSim/lunco-sim)
- Also called: precision agnostic read, silent attribute drop, usd float double

## When to use

Code projects USD prims into engine entities and reads dimensions, masses or animated channels.

## Decide

Never read reals with a precision-specific scalar call; use the real family (and its time-sampled variant).

## Inputs

A composed USD stage and the attribute names.

## Method

Route every composed read through one reader interface. For reals call the precision-agnostic accessor (or its at-time form for animated channels). Remember USD primitive sizes are full dimensions, not half extents, so pass them straight to mesh builders.

## Expected artifact

Entities whose sizes and values match the authored file whichever precision was written.

## Check

Author the same attribute as float and as double and confirm both project identically.

## Failure clue

Objects at default size or zero mass after loading a file authored with the other precision.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/crates/lunco-usd-bevy/AGENTS.md

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`): method:read-usd-real-attributes-regardless-of-authored-precision provenance names 'luncosim lunco sim'
- uses [USD](../format/usd.md) (`format:usd`): method:read-usd-real-attributes-regardless-of-authored-precision summary names 'usd'
