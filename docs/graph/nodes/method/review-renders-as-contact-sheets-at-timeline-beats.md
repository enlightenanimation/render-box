# Review renders as contact sheets at timeline beats

Method · `method:review-renders-as-contact-sheets-at-timeline-beats`

Render a fast draft, tile one frame per timeline beat (slightly after it, once motion settles) into labelled contact sheets, review each against a checklist, zoom into suspicious ranges, fix and repeat.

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
- part of [claude-motion](../repo/whaleyxbt--claude-motion.md) (`repo:whaleyxbt/claude-motion`)
- uses [Remotion](../tool/remotion.md) (`tool:remotion`)

## Linked from

- [Run independent director review rounds on contact sheets, then on the exported video](director-review-rounds-on-contact-sheets-then-on-the-exported-video.md) (`method:director-review-rounds-on-contact-sheets-then-on-the-exported-video`) alternative to this
- [Make a papercut explainer reel in staged skills](make-a-papercut-explainer-reel-in-staged-skills.md) (`method:make-a-papercut-explainer-reel-in-staged-skills`) uses this
- [Make a style film around the material's own motion](make-a-style-film-around-the-materials-own-motion.md) (`method:make-a-style-film-around-the-materials-own-motion`) uses this
- [QC generated images with contact sheets and focused sub-agent passes](qc-generated-images-with-contact-sheets-and-focused-subagent-passes.md) (`method:qc-generated-images-with-contact-sheets-and-focused-subagent-passes`) alternative to this
- [Run an agent render loop with each step marked headless or not](run-an-agent-render-loop-with-marked-headless-steps.md) (`method:run-an-agent-render-loop-with-marked-headless-steps`) uses this
