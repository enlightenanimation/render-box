# Order shoulder rotation abduction before flexion in code rigs

Method · `method:order-shoulder-rotation-abduction-before-flexion-in-code-rigs`

In a 2.5D character rig drawn in code, apply shoulder abduction before flexion, raise and advance the shoulder girdle as the arm lifts, and do not outline the arm where it overlaps the torso.

- Source: https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/TECHNIQUE.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/lemomo-ai/lemo-opuscar)
- Also called: 2.5D rig shoulders, arm crossing X, puppet seam

## When to use

Characters are drawn and posed procedurally (canvas or SVG) and arms are raised or reach.

## Decide

Fix rotation order and girdle motion rather than patching poses one by one.

## Inputs

Rig with torso, head and limbs solved per frame; key poses.

## Method

Compose shoulder rotation as abduction then flexion; move the girdle up and forward with arm elevation; skip the outline on the overlapping arm segment; blend poses with keyframes and easing; check a large action sheet (reach, raise, run, kneel) and 0.2 s strips of key actions.

## Expected artifact

Action test sheet where raised arms do not cross and joints read as continuous.

## Check

Render the action sheet enlarged and step key actions at 0.2 s.

## Failure clue

Raised arms cross into an X; a visible seam at the shoulder makes the figure look like a puppet; poses snap inside an if.

## Provenance

github.com/lemomo-ai/lemo-opuscar @439b98af (AGENTS.md, DIRECTOR.md, TECHNIQUE.md, styles/*/demo) TECHNIQUE.md section 10, DIRECTOR.md section 9

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`): method:order-shoulder-rotation-abduction-before-flexion-in-code-rigs provenance names 'lemomo ai lemo opuscar'
