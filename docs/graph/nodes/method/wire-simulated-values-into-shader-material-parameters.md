# Wire simulated values into shader material parameters

Method · `method:wire-simulated-values-into-shader-material-parameters`

Make visuals a consequence of physics: the solver publishes a value on a port, a USD connection wires that port to a shader input, and the renderer receives it as a live uniform on the same tick; no clocks, tweens or script painting.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/visualize-physics-with-shaders/SKILL.md
- First published 2022-05-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/LunCoSim/lunco-sim)
- Also called: data driven material, live shader uniform, load heatmap, physics driven shader

## When to use

A strut should redden under load, a panel glow with heat, or a wheel show slip.

## Decide

Wire from authoritative outputs; treat shader parameters as ordinary port sinks.

## Inputs

A solver output port, a USD material with a declared input, the shader.

## Method

Declare the shader input on the material, author an inputs connection from the port to it, let the connection graph resolve the slot once at a topology boundary and write by handle afterwards; use authored values for static parameters and live values for engine-owned updates.

## Expected artifact

A material whose parameter follows the simulated value tick by tick.

## Check

Change the load in the solver and confirm the colour changes on the same tick by the same number.

## Failure clue

Colour animating on a timer or lagging behind the solver means it was not wired from the port.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/visualize-physics-with-shaders/SKILL.md

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`): method:wire-simulated-values-into-shader-material-parameters provenance names 'luncosim lunco sim'
- uses [USD](../format/usd.md) (`format:usd`): method:wire-simulated-values-into-shader-material-parameters summary names 'usd'
