# Run a sealed-openings panel of agents from different vendors

Method · `method:run-a-sealed-openings-panel-of-agents-from-different-vendors`

Turn a question into a decidable motion, have agents from different vendors research it independently with sealed first answers, map claims, press splits, and write a decision that keeps its dissent.

- Also called: decision with dissent, multi-agent debate, panel of models, roundtable

## When to use

A real fork needs a decision and one model's answer is not enough.

## Decide

Write the motion with constraints and what evidence would settle it; scope evidence tightly to the folder the question turns on.

## Inputs

Motion, evidence path, seats (engines), timeout.

## Method

Write motion.md; open seats with read access to evidence; collect sealed openings before anyone sees others; tag claims into a map; press the main split with targeted follow-ups; write the decision naming the pick and the surviving dissent.

## Expected artifact

motion.md, claim map, decision document.

## Check

Each seat cites evidence; the decision names which claim settled it.

## Failure clue

Four essays on a topic instead of a decision; seats timing out reading a whole monorepo.

## Provenance

github.com/autonomous-ai/openharness store/agents/roundtable

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
