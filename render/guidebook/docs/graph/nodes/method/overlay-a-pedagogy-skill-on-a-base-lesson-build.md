# Overlay a pedagogy skill on a base lesson build

Method · `method:overlay-a-pedagogy-skill-on-a-base-lesson-build`

Keep one base skill that owns how a lesson is built and persisted, and add teaching-method skills (backward design, predict-observe-explain, Feynman teach-back, spiral curriculum, zone of proximal development, SEL, learning to learn) that change only the plan and page briefs.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: feynman, pedagogy skill, predict observe explain, spiral curriculum, ubd, zpd

## When to use

A request names a teaching method or a parallel learning goal.

## Decide

Topic method replaces the lesson's shape; a parallel goal is embedded without replacing the subject concept, and any element that serves no concept understanding is dropped.

## Inputs

Base build skill, the chosen method's stages, the subject.

## Method

Load the base build skill first; apply the method's stages (for example goals, evidence, then experiences for backward design; prediction with reason, observation, revised explanation for POE); write each page brief to serve a stage; validate locally on sample requests.

## Expected artifact

A lesson plan and pages whose sequence follows the chosen method.

## Check

Each method stage maps to at least one page; parallel goals tie to a named concept.

## Failure clue

Method stages replaced by a lecture about the method; a parallel goal crowding out the subject.

## Provenance

thu-maic/openmaic skills/agent-runtime/understanding-by-design, predict-observe-explain, feynman-learning, spiral-curriculum, zone-of-proximal-development, social-emotional-learning, learning-to-learn, k12-core-literacy-planning

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:overlay-a-pedagogy-skill-on-a-base-lesson-build provenance names 'thu maic openmaic'
