# Hand a task verbatim to a second agent with the session as prefix

Method · `method:hand-a-task-verbatim-to-a-second-agent-with-session-prefix`

Delegate a request from one coding agent to another: check the worker is ready, split options from task, write the task text exactly as given, pass the current conversation as prefix context, and return its answer, session and cost.

- Source: https://github.com/nvlabs/sol-pi/blob/097fad0105181dd93003eb4948a0d649a550bfe2/examples/sol-pi-skill/README.md
- First published 2026-09-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVlabs/SoL-Pi)
- Also called: SoL-Pi skill, agent hand-off, delegate to another agent

## When to use

A user asks to run a task with another (cheaper or different) agent from inside the current one.

## Decide

Do not reword or re-explain; the prefix context carries the background.

## Inputs

User request with optional model and effort flags; session id.

## Method

Run the worker's doctor check and setup if not ready; parse leading -m and -t as options; write the remaining text unchanged to a task file; export the session as prefix; run the worker; report its answer, session path and cost; note when a hook should have done this.

## Expected artifact

Worker's answer with session and cost.

## Check

Task file equals the user's text byte for byte; doctor reports ready.

## Failure clue

Rewritten task changes the request; background duplicated into the task.

## Provenance

github.com/nvlabs/sol-pi examples/sol-pi-skill

## Links

- part of [SoL-Pi](../repo/nvlabs--sol-pi.md) (`repo:nvlabs/sol-pi`): method:hand-a-task-verbatim-to-a-second-agent-with-session-prefix provenance names 'nvlabs sol pi'
