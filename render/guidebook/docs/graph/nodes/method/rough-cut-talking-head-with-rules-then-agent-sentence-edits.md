# Rough-cut a talking head with rules, then agent sentence edits

Method · `method:rough-cut-talking-head-with-rules-then-agent-sentence-edits`

Cut pauses, fillers, repeats and false starts by rule from word timings, then let an agent read numbered sentences and drop the semantic repeats rules miss.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/cut-mistakes/SKILL.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: filler removal, talking head rough cut, 口播粗剪

## When to use

A raw talking-head recording needs a clean A-roll with aligned captions.

## Decide

Rules handle pauses and fillers; the agent decides only sentence-level keep/drop (keep the later of two takes).

## Inputs

Raw video; ASR word timings; pause threshold.

## Method

1. Rule pass: drop pauses over 0.5 s (keep 0.12 s breath each side), fillers, repeats, false starts; write a review file of numbered sentences. 2. Agent writes edits: drop sentences, keep words, drop words. 3. Rebuild the cut with realigned captions into an editor draft.

## Expected artifact

Editor draft with the A-roll cut on one track and aligned captions.

## Check

On a 316.6 s source vs a 232.4 s human cut: rules alone gave 250.0 s keeping 99% of human-kept content; agent edits brought it to 241.7 s.

## Failure clue

ASR omits fillers from text so they hide in pauses; word-level choices remain coarser than a human.

## Provenance

YeJe-cpu/easy-jianying skills/jyr-roughcut

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): graph-locators.json: definition read in nateherkai/hyperframes-student-kit at 10511e5af86fc47756ea89803b397422e2d89284, .claude/skills/cut-mistakes/SKILL.md
- part of [easy-jianying](../repo/yeje-cpu--easy-jianying.md) (`repo:yeje-cpu/easy-jianying`): method:rough-cut-talking-head-with-rules-then-agent-sentence-edits provenance names 'yeje cpu easy jianying'
