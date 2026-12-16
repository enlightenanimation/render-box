# Run independent director review rounds on contact sheets, then on the exported video

Method · `method:director-review-rounds-on-contact-sheets-then-on-the-exported-video`

A fresh report-only reviewer ranks findings from contact sheets of every beat against the approved reference; findings merge into one rework list; a second round uses the exported MP4; a closing pass counts what got fixed.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/core/review.md
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: contact sheet review, director pass, independent reviewer, review rounds
- 'contact sheet review' also names, in rank order: `verifier:frame-sheet-review-per-timeline-beat`, `verifier:sprite-sheet-inspect-and-contact-sheet-ladder`, `method:crop-the-full-frame-before-acting-on-a-contact-sheet-critique`, `verifier:blender-animation-contact-sheet-acceptance-gate`
- 'independent reviewer' also names, in rank order: `method:draft-with-full-context-then-review-with-fresh-subagents`

## When to use

A generated animation or film is ready for its first viewing and the maker has been looking at it too long to see its faults.

## Decide

Use a reviewer that never saw how the beats were built; take the director's side when reviewers disagree; verify any measurement a reviewer reports before treating it as work.

## Inputs

Contact sheets of every beat, the approved chapters or reference film, the exported MP4.

## Method

1) Static checks, strips and frame sheets first. 2) Fresh report-only reviewer ranks findings: scene, beat time, what a viewer sees, a fix. 3) Coordinator merges reports into one rework list and sends parts back to their makers. 4) Second round on the exported video's frames. 5) Next round opens by checking which findings were fixed; stop after two or three rounds; then the user watches.

## Expected artifact

Ranked review reports, a merged rework list and before/after contact sheets.

## Check

Closing pass shows prior findings fixed; no new picture-versus-voice contradictions.

## Failure clue

About half of findings are the picture saying something other than the voice; sheets hide defects that only the exported video shows.

## Provenance

DozenTwelve/Papermorph references/core/review.md, references/core/team.md

## Links

- alternative to [Review renders as contact sheets at timeline beats](review-renders-as-contact-sheets-at-timeline-beats.md) (`method:review-renders-as-contact-sheets-at-timeline-beats`): adds a separate fresh reviewer, a second round on the exported video and a fixed/not-fixed closing count
- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:director-review-rounds-on-contact-sheets-then-on-the-exported-video provenance names 'dozentwelve papermorph'
