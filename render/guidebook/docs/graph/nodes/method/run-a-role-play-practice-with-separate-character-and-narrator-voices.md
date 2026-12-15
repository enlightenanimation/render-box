# Run role-play practice with separate character and narrator voices

Method · `method:run-a-role-play-practice-with-separate-character-and-narrator-voices`

Use one prompt that stays in character in first person and a second neutral third-person narrator that moves the scene, then judge the learner on how they handled the interaction, not on knowledge.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: character prompt, narrator prompt, role play simulation

## When to use

A learner practises a conversation, negotiation or debate with simulated people.

## Decide

Character voice never breaks or mentions prompts; scene mechanics belong to the narrator; the report assesses interaction skill.

## Inputs

Cast, premise, staged beats, target skill.

## Method

Write the scenario as beats; run the character prompt for replies and the narrator prompt for scene changes; collect the transcript; write a completion report on the handling of the interaction.

## Expected artifact

A transcript and a skill-focused completion report.

## Check

Scenario judge confirms the learner performs rather than reads; character never self-identifies as an AI.

## Failure clue

Narrator speaking as a character; report praising concepts in a skills exercise.

## Provenance

thu-maic/openmaic lib/pbl/v2/prompts/simulator-system.md, simulator-narrator-system.md, evaluator-final-scenario.md

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:run-a-role-play-practice-with-separate-character-and-narrator-voices provenance names 'thu maic openmaic'

## Linked from

- [Project lesson design and completability judge](../verifier/pbl-project-design-and-completability-judge.md) (`verifier:pbl-project-design-and-completability-judge`) verifies this
