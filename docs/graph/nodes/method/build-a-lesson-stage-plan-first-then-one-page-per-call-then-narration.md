# Build a lesson: settle the plan, generate one page per call, narrate last

Method · `method:build-a-lesson-stage-plan-first-then-one-page-per-call-then-narration`

Make an AI classroom by agreeing the plan in conversation, writing the roster, generating each page separately into a persisted document, and synthesising narration only after the pages are final.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: ai classroom, course generator, lesson generation, openmaic, slide course
- 'openmaic' also names, in rank order: `repo:thu-maic/openmaic`

## When to use

An agent must produce a multi-page lesson (slides, quizzes, interactive widgets) from a request.

## Decide

Pick the style overlay (lecture, workshop, deep-interactive, vocational, PPT import) from the request; a page is a slide only when there is nothing to manipulate; long requests switch to a minutes-driven plan or a series.

## Inputs

Requirement, learner profile, optional source documents or a deck, the page/element DSL.

## Method

Settle outline and roles with the user; create the stage; call the page generator once per outline entry; inspect each page (render preview when available) and repair bad ones; read the whole course before writing narration, spotlights and laser actions; synthesise audio last; check done-conditions.

## Expected artifact

A persisted stage document: ordered scenes with elements, actions and audio.

## Check

Every page renders; narration refers to elements that exist; audio regenerated after text edits.

## Failure clue

Narration written before pages settle; a slideshow read aloud where manipulation was asked; page count unrelated to the requested minutes.

## Provenance

thu-maic/openmaic skills/agent-runtime/stage-design, lecture-style, workshop-style, deep-interactive, vocational, pptx-import, pro-editing, stage-dsl, slide-dsl, curriculum-planner

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:build-a-lesson-stage-plan-first-then-one-page-per-call-then-narration provenance names 'thu maic openmaic'
- uses [PowerPoint deck](../format/pptx.md) (`format:pptx`): method:build-a-lesson-stage-plan-first-then-one-page-per-call-then-narration provenance names 'pptx'

## Linked from

- [Course outline language judge](../verifier/course-outline-language-judge.md) (`verifier:course-outline-language-judge`) verifies this
