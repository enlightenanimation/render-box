# Record before and after clips of a UI change from two builds

Method · `method:record-before-and-after-clips-of-a-ui-change-from-two-builds`

Script each user-visible change from its PR description, perform the same scripted action against the old and new builds frame by frame, and encode a side-by-side clip per change for review.

- Source: repo:tldraw/tldraw
- Also called: before after video, release clips

## When to use

Release notes or marketing need short videos showing what changed.

## Decide

Per change decide: before/after clip, after-only clip, or no clip, based on whether the difference is visible within seconds.

## Inputs

Range of merged PRs with before/after descriptions, two builds, headless browser, ffmpeg.

## Method

Choose filmable changes; write an action script per change; drive both builds with identical scripted input under a deterministic clock; capture frames; draw cursor; encode MP4; post as drafts for a human.

## Expected artifact

One short MP4 per change, before and after aligned.

## Check

Watch each clip; the two takes differ only where the PR says.

## Failure clue

Non-deterministic timing between builds, clips of changes users cannot see.

## Provenance

repo:tldraw/tldraw skills/dotcom-release-clips/SKILL.md

## Links

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [Playwright](../tool/playwright.md) (`tool:playwright`)
