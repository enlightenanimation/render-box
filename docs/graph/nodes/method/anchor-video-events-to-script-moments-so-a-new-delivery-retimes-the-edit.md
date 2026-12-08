# Anchor video events to script moments so a new delivery retimes the edit

Method · `method:anchor-video-events-to-script-moments-so-a-new-delivery-retimes-the-edit`

Author a video as one timeline where reveals, captions and graphics attach to named moments in the script's words; when a new performance changes timing, the measured word times move every anchored event with its meaning.

- Source: https://github.com/hypit-ai/hypit/blob/3297121b44aec2483d73b9f9615dfd25d85e875a/skills/hypit/SKILL.md
- Also called: hypit, semantic composition, speech-timed motion graphics, word anchored edit

## When to use

Cloning or adapting a reference edit, or any speech-led video whose wording or performer may change.

## Decide

Semantic anchors for events tied to speech; plain durations for authored animation that is not.

## Inputs

Brief or reference video; script; accepted performance audio; word-timed transcript; components.

## Method

1) Watch the reference, read its speech in time and note what each cut, picture or sound responds to. 2) Write the new script and mark Moments (answers, payoffs) and Selections (explanations) on its words. 3) Direct and generate the performance; measure word times. 4) Bind each component event to a Moment or an explicit Window. 5) Compose on one finite timeline and one canvas; review hierarchy and timing; render.

## Expected artifact

A composition whose events follow the measured speech, plus the rendered video.

## Check

Swap the performance take and re-render: every anchored reveal must still land on its word.

## Failure clue

Graphics hard-timed in seconds drift off their words after a new take.

## Provenance

https://github.com/hypit-ai/hypit/blob/3297121b44aec2483d73b9f9615dfd25d85e875a/skills/hypit/SKILL.md ; https://github.com/hypit-ai/hypit/blob/3297121b44aec2483d73b9f9615dfd25d85e875a/docs/guide/skill.md ; https://github.com/hypit-ai/hypit/blob/3297121b44aec2483d73b9f9615dfd25d85e875a/examples/semantic-composition/README.md

## Links

- alternative to [Plan animated inserts from a word-timed transcript](plan-animated-inserts-from-a-word-timed-transcript.md) (`method:plan-animated-inserts-from-a-word-timed-transcript`): anchors stay live in the composition so a new take retimes them
- part of [Hypit](../repo/hypit-ai--hypit.md) (`repo:hypit-ai/hypit`)
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`)
