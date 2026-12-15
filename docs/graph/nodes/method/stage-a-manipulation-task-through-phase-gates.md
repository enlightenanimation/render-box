# Stage a manipulation task through phase gates

Method · `method:stage-a-manipulation-task-through-phase-gates`

Build a robot manipulation task one measurable phase at a time and pass scene, reset, action, observation and reward gates before any training run.

- Source: https://github.com/isaac-sim/IsaacLab/blob/be13d848242455cd209316a9018a2d5e485bced7/skills/user/plan-manipulation-tasks/SKILL.md
- First published 2022-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/isaac-sim/IsaacLab)
- Also called: grasp lift place, manipulation task design, rl task gates

## When to use

Creating or debugging a reach, grasp, lift, place or insertion task in simulation.

## Decide

Train only after scripted probes show each gate passes; reward one phase at a time.

## Inputs

Robot and object assets, goal definition, backend choice.

## Method

Define phases (approach, align, contact, transport, goal); build the minimum scene; check collision, mass, inertia, limits and friction; validate reset poses for reachability and no interpenetration; prove the action contract with zero or scripted actions; expose controlled-frame pose in observations; add phase rewards with success, termination and metric using the same geometry; run a short training smoke.

## Expected artifact

A task that launches, resets validly and trains past the current phase.

## Check

Deterministic rollout or scripted probe satisfies the current phase; reward, termination and metric geometry agree.

## Failure clue

Rising reward with no task progress; reset poses inside objects; action dimensions not matching agent config.

## Provenance

isaac-sim/IsaacLab skills/user/plan-manipulation-tasks/SKILL.md

## Links

- part of [Isaac Lab](../repo/isaac-sim--isaaclab.md) (`repo:isaac-sim/isaaclab`): method:stage-a-manipulation-task-through-phase-gates provenance names 'isaac sim isaaclab'
