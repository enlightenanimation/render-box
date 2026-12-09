# Storyboard shot boundaries so each shot ends in the next one's start pose

Method · `method:pin-each-shot-to-end-in-the-next-shots-start-pose`

For continuous generated performance (dance, fights, sports), write a timecoded shot script and a numbered panel per shot, and enforce that every shot ends exactly in the pose the next begins from, passing plates, board and key frames as references.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-seedance-storyboard/SKILL.md
- Also called: choreography video generation, continuous motion across cuts, pose handoff storyboard

## When to use

Prompted shot by shot, generated movement teleports limbs, slides feet or resets at every cut.

## Decide

Storyboard the boundaries instead of prompting harder; get cuts a viewer can feel by cutting the delivered clip afterwards.

## Inputs

Character sheet, timecoded shot script, one panel per shot, key frames at boundaries.

## Method

Write the timecoded script; draw the character sheet and a numbered panel per shot; make each boundary key frame serve as end of one shot and start of the next; compose one video prompt in fixed labelled sections with plates, board and key frames as reference images; generate the sequence in one run; cut afterwards if needed.

## Expected artifact

One clip whose performance flows through every boundary.

## Check

At each boundary frame the pose matches the board key frame; no limb jump or foot slide across it.

## Failure clue

Motion resets at a boundary because a panel showed a different pose than the previous panel ended in.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/scenario-seedance-storyboard/SKILL.md ; references/video-prompt.md

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`)
- uses [Chain image references to keep generated characters and props on model](chain-image-references-for-consistent-generated-characters-and-props.md) (`method:chain-image-references-for-consistent-generated-characters-and-props`)
