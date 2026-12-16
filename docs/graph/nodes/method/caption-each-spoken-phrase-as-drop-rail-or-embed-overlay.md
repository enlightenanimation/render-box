# Caption each spoken phrase as drop, rail or embed overlay

Method · `method:caption-each-spoken-phrase-as-drop-rail-or-embed-overlay`

Classify each spoken phrase as dropped filler, a verbatim lower-third rail, or a rare headline word composited behind the subject, and keep captions as an overlay rather than a reserved band.

- Source: https://github.com/heygen-com/hyperframes/blob/f2aa3c60e2860f37228a0c7b0405189e52304f60/.agents/skills/captions-overlay/SKILL.md
- First published 2026-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes)
- Also called: behind-subject caption, captions overlay, drop rail embed, lower third
- 'lower third' also names, in rank order: `skill:render-box-channel-and-broadcast-package`, `method:add-lower-thirds-on-first-appearance-without-inventing-names`

## When to use

Adding captions to a talking-head, explainer or launch video.

## Decide

Rail is the default; embed at most one per beat, never adjacent; pure-cinematic asks may drop the rail.

## Inputs

Transcript with word times, subject matte for embeds.

## Method

Tag fillers and self-corrections as drop; put ordinary speech on a readable verbatim rail in front of the film with optional inline emphasis; promote only peak words to embeds placed behind the subject with designed entry and exit; never shift layout upward to make room for captions; keep the composition centred on the true frame centre.

## Expected artifact

Caption track with per-phrase class and timings.

## Check

Count embeds per beat; check no layout band is reserved; captions readable over the picture.

## Failure clue

Every word embedded; dead bottom band; content pushed up to avoid captions.

## Provenance

heygen-com/hyperframes .agents/skills/captions-overlay/SKILL.md

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`): method:caption-each-spoken-phrase-as-drop-rail-or-embed-overlay provenance names 'heygen com hyperframes'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:caption-each-spoken-phrase-as-drop-rail-or-embed-overlay provenance names 'hyperframes'
