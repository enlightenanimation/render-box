# Review renders as contact sheets at timeline beats

Method · `method:review-renders-as-contact-sheets-at-timeline-beats`

Render a fast draft, tile one frame per timeline beat (slightly after it, once motion settles) into labelled contact sheets, review each against a checklist, zoom into suspicious ranges, fix and repeat.

- Source: https://github.com/0xs4n4tg/papercut-explainer/blob/8d791944453f4e4b2d79322016762464173b1829/skills/papercut-qa/SKILL.md
- First published 2026-10-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/0xS4N4TG/papercut-explainer)
- Also called: beat contact sheet, frame self-review

## When to use

An agent edits a video it cannot watch.

## Decide

Never call the video done without looking at sheets of the current render.

## Inputs

Draft render, timeline beats, checklist.

## Method

Render half-resolution draft; sample frames at beat+0.3 s; tile 4x2 with timestamps; review; scrub transitions with denser sampling; fix; repeat.

## Expected artifact

Contact sheets and a fixed video.

## Check

Each beat frame passes the checklist.

## Failure clue

Sheets from a stale render; sampling exactly on beats catching mid-motion.

## Provenance

whaleyxbt/claude-motion .claude/skills/review-loop/SKILL.md

## Links

- alternative to [Grade agent-built effects from filmstrips with a second agent](grade-agent-built-vfx-from-filmstrips.md) (`method:grade-agent-built-vfx-from-filmstrips`): self-review at authored beats rather than a second-agent grade
- part of [papercut-explainer](../repo/0xs4n4tg--papercut-explainer.md) (`repo:0xs4n4tg/papercut-explainer`): graph-locators.json: definition read in 0xs4n4tg/papercut-explainer at 8d791944453f4e4b2d79322016762464173b1829, skills/papercut-qa/SKILL.md
- part of [claude-motion](../repo/whaleyxbt--claude-motion.md) (`repo:whaleyxbt/claude-motion`): method:review-renders-as-contact-sheets-at-timeline-beats provenance names 'whaleyxbt claude motion'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): read in 0xs4n4tg/papercut-explainer at 8d791944453f: skills/papercut-qa/SKILL.md names 'remotion'

## Linked from

- [Run independent director review rounds on contact sheets, then on the exported video](director-review-rounds-on-contact-sheets-then-on-the-exported-video.md) (`method:director-review-rounds-on-contact-sheets-then-on-the-exported-video`) alternative to this
- [Make a papercut explainer reel in staged skills](make-a-papercut-explainer-reel-in-staged-skills.md) (`method:make-a-papercut-explainer-reel-in-staged-skills`) uses this
