# Cut talking footage by word index in a dialogue pass

Method · `method:cut-talking-footage-by-word-index-in-a-dialogue-pass`

First cut of talking footage: read the whole word-timed transcript, remove retakes, false starts, fillers and dead air by word index, then leave natural air so every sentence stays whole and each join sounds hand-cut.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/dialogue-pass/SKILL.md
- Also called: dialogue edit, podcast edit, remove filler words, rough cut talking head, tighten pauses

## When to use

A person asks for a first cut, a tighter talk, or a podcast/interview edit of recorded speech.

## Decide

Cut by word index from a transcript, never by guessed seconds; keep the last good take of a retake; on multi-speaker talk keep reactions and thinking pauses, cut tangents whole.

## Inputs

Clip with word-level transcript (words with start/end, sentence lines, gaps, filler and restart flags, speaker numbers when several voices).

## Method

Read the entire transcript before cutting (a retake may come much later). Mark restarts and retakes (cut earlier tries), fillers, and pauses. Shorten only pauses above about 0.7 s, leaving roughly 0.10 s inside a sentence and 0.12-0.18 s between sentences; between speaker turns keep about 0.2-0.5 s. Never cut inside a word or inside overlapped speech. Apply all cuts in one call so joins land on measured quiet; optionally hide jump cuts with a small punch-in.

## Expected artifact

A shorter timeline whose meaning and order match the source, with whole sentences and clean joins.

## Check

Run a review pass that lists every join: no clipped word, level jump or pause left at each join within range; listen to a sample of joins.

## Failure clue

Clipped word onsets, a kept early take instead of the final one, conversation that feels robotic because all turn gaps were set equal.

## Provenance

https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/dialogue-pass/SKILL.md ; https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/tighten-pauses/SKILL.md ; https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/podcast-edit/SKILL.md

## Links

- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`)
- requires [MP4](../format/mp4.md) (`format:mp4`)

## Linked from

- [Make vertical reels from talking footage: hook, one idea, payoff](make-vertical-reels-from-talking-footage-hook-one-idea-payoff.md) (`method:make-vertical-reels-from-talking-footage-hook-one-idea-payoff`) requires this
