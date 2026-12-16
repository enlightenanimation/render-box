# Auto-edit a talking-head with evidence layers and a VLM judge loop

Method · `method:auto-edit-a-talking-head-with-evidence-layers-and-a-vlm-judge-loop`

Cut a rough talking-head into a dense motion edit: word-level transcript, real screenshot evidence for each concrete mention, HyperFrames build, a geometry gate, a VLM hard-defect gate and pairwise acceptance, at most three versions.

- Source: https://github.com/yeje-cpu/seecut/blob/b05d7ed27404a064060e0d370402f562b0c0c02e/skill/seecut/SKILL.md
- First published 2026-09-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/YeJe-cpu/SeeCut)
- Also called: auto edit loop, kouboo edit, talking head motion edit, video self-review

## When to use

A speaker clip (plus optional B-roll and screenshots) must become a short vertical or horizontal edit with information overlays.

## Decide

Show real evidence for every concrete product, page or data mention; reveal the speaker when talking to the viewer and hide when showing; stop at a valid pairwise loss, version 3, or only invisible fixes.

## Inputs

Rough cut; source fps and resolution; URLs to capture; optional reference clips and SFX library.

## Method

Preflight tools. For long sources make a 20-30 s sample first. Transcribe word-level; anchor each animation to the frame its keyword is spoken. Mark each sentence as evidenced or not; capture real pages for evidenced ones and list gaps; never fake UI. Write a shotbook per shot (function, layers, component, motion). Build HTML/GSAP with per-frame portrait images, tag elements for geometry checks, render at half scale while iterating. Gate: geometry check (collisions, face covered, empty beats), then VLM defect check, opening the flagged frame before calling anything a false positive; accept a version only on a valid pairwise win.

## Expected artifact

Final MP4 at source resolution with original audio, a layered project package and a report of gates and judgements.

## Check

ffprobe audio-video duration difference under 0.1 s and fps equal to project; three frames compared with source for lip sync; gates pass.

## Failure clue

Placeholder windows posing as evidence, covered faces, text too fast to read, invalid comparison treated as a loss, hand-written wait loops spinning for hours.

## Provenance

yeje-cpu/seecut skill/seecut/SKILL.md v3.4

## Links

- part of [SeeCut](../repo/yeje-cpu--seecut.md) (`repo:yeje-cpu/seecut`): method:auto-edit-a-talking-head-with-evidence-layers-and-a-vlm-judge-loop provenance names 'yeje cpu seecut'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in yeje-cpu/seecut at b05d7ed27404: skill/seecut/SKILL.md names 'ffmpeg'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:auto-edit-a-talking-head-with-evidence-layers-and-a-vlm-judge-loop summary names 'hyperframes'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in yeje-cpu/seecut at b05d7ed27404: skill/seecut/SKILL.md names 'playwright'
- uses [Pairwise VLM judge for talking-head motion edits](../verifier/pairwise-vlm-judge-for-talking-head-motion-edits.md) (`verifier:pairwise-vlm-judge-for-talking-head-motion-edits`): read in yeje-cpu/seecut at b05d7ed27404: skill/seecut/SKILL.md
- uses [VLM hard-defect checklist for talking-head motion edits](../verifier/vlm-hard-defect-checklist-for-talking-head-motion-edits.md) (`verifier:vlm-hard-defect-checklist-for-talking-head-motion-edits`): read in yeje-cpu/seecut at b05d7ed27404: skill/seecut/SKILL.md

## Linked from

- [Pairwise VLM judge for talking-head motion edits](../verifier/pairwise-vlm-judge-for-talking-head-motion-edits.md) (`verifier:pairwise-vlm-judge-for-talking-head-motion-edits`) verifies this
- [VLM hard-defect checklist for talking-head motion edits](../verifier/vlm-hard-defect-checklist-for-talking-head-motion-edits.md) (`verifier:vlm-hard-defect-checklist-for-talking-head-motion-edits`) verifies this
