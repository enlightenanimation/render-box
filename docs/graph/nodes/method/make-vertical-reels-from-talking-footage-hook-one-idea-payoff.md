# Make vertical reels from talking footage: hook, one idea, payoff

Method · `method:make-vertical-reels-from-talking-footage-hook-one-idea-payoff`

Pick 20-60 s moments a stranger follows with no setup, open on the hook with no greeting, end on the payoff, and build each as its own 9:16 composition with captions and punch-ins, leaving the long edit untouched.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/reels/SKILL.md
- First published 2026-08-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/iterative-computer/powermove)
- Also called: auto clips, clip finder, reel cutting, shorts from long video, vertical clips
- 'shorts from long video' also names, in rank order: `method:cut-a-long-video-into-topic-clips-via-outline-then-timestamp-prompts`
- 'vertical clips' also names, in rank order: `repo:iamajmeena/neonclipping`

## When to use

A long talk, podcast or finished video must yield short vertical clips or reels.

## Decide

Choose by hook strength, standalone sense and payoff; two strong clips beat five weak ones; never squeeze the long edit, make a new composition per clip.

## Inputs

Source video with word-timed transcript; optional count, length and shape.

## Method

Read the whole transcript, rank moments by energy, surprise and quotable lines. For each: snap the range to whole sentences, start on the strongest line (claim, number, question, result in the first 2-3 s), drop references to earlier context, end on the answer or punchline; no overlaps, best first. Make each a separate composition variant (9:16 or the asked shape), cut only fillers and dead air inside it, burn captions once, add punch-ins across its jump cuts, and name it by its idea.

## Expected artifact

One composition per clip, 15-90 s (usually 25-60 s), captioned, source edit unchanged.

## Check

Watch the first 3 s of each with no context: does it say why to stay? Check no clip opens with a greeting or ends mid-thought, and the source composition hash is unchanged.

## Failure clue

Clip opens with "so" or "as I said", ends on a lead-in to the next topic, or duplicates an existing caption layer.

## Provenance

https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/reels/SKILL.md ; https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/clips/SKILL.md

## Links

- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`): method:make-vertical-reels-from-talking-footage-hook-one-idea-payoff provenance names 'iterative computer powermove'
