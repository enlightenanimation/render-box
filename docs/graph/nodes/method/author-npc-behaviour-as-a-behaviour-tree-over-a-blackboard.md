# Author NPC behaviour as a behaviour tree over a blackboard

Method · `method:author-npc-behaviour-as-a-behaviour-tree-over-a-blackboard`

Build game AI in Godot as behaviour trees of reusable tasks (and optional state machines) that share data through a blackboard, growing from a simple melee agent to complex ones, with custom tasks written as small scripts.

- Source: https://github.com/limbonaut/limboai/blob/267f061c97f3a3f49115fbac24847cf0323ffef1/README.md
- First published 2023-07-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/limbonaut/limboai)
- Also called: behavior tree godot, blackboard ai, hsm state machine, limboai
- 'limboai' also names, in rank order: `repo:limbonaut/limboai`

## When to use

An NPC or agent in a Godot game needs decision logic.

## Decide

Behaviour tree for reactive task selection, state machine for coarse modes; share state only through blackboard variables.

## Inputs

Agent scene, task library, blackboard plan.

## Method

Create a tree resource; compose sequences, selectors and decorators of built-in or custom tasks; declare blackboard variables and bind parameters; attach a player to the agent; debug in the editor's tree debugger; study the demo agents from melee to summoner.

## Expected artifact

BehaviorTree resources and agent scenes.

## Check

Agent acts as designed in the demo arena; debugger shows expected task statuses.

## Failure clue

Tasks read stale blackboard keys; long-running tasks never return success.

## Provenance

limbonaut/limboai doc/source, demo/demo

## Links

- part of [LimboAI](../repo/limbonaut--limboai.md) (`repo:limbonaut/limboai`): method:author-npc-behaviour-as-a-behaviour-tree-over-a-blackboard provenance names 'limbonaut limboai'
- uses [godot](../tool/godot.md) (`tool:godot`): method:author-npc-behaviour-as-a-behaviour-tree-over-a-blackboard summary names 'godot'
