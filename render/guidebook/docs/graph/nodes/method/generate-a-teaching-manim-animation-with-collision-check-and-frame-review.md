# Generate a teaching Manim animation with collision check and frame review

Method · `method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review`

Four-agent Manim pipeline: analyse the concept, design beats, write code under layout and pacing rules, render, auto-check every mobject for collisions after each play, review sampled frames with a vision model, repair.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/agents/math_animator/prompts/en/code_generator_agent.yaml
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: frame review loop, manim animation agent, manim layout collision, math animation pipeline, math explainer video

## When to use

A learner or script needs a math concept shown as a short Manim video or a set of Manim stills.

## Decide

Video vs storyboard stills (one standalone scene per anchored block); default to at least five beats and 12-30 s unless brevity is asked; an explicit duration wins and is budgeted to at least 90%.

## Inputs

Request, history, style hint, optional reference images, output mode.

## Method

Analyse into goal, focus, visual targets and ordered steps; design scene outline and pacing; generate Manim Community code with 3D points, c2p placement, no LaTeX path, content inside x +-6.6 and y +-3.6, labels placed with next_to buffers, old beats faded before new ones, 1.2-2.5 s run_time plus holds; render; measure bounding boxes after each play/wait and send overlaps back; sample frames for a vision review of overlap, readability, crowding; repair with the reviewer fix; store a short summary as history.

## Expected artifact

An MP4 (or PNG stills) plus the final script and a short summary record.

## Check

Renderer runs; collision check reports no text-text or line-through-label overlaps; frame review returns passed true.

## Failure clue

Clips ending seconds after objects appear, stacked formulas, old API names (ShowCreation, get_graph), LaTeX missing on the host.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/agents/math_animator/prompts/en/*.yaml

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review provenance names 'hkuds deeptutor'
- requires [manim](../tool/manim.md) (`tool:manim`): method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review method names 'manim'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review expected_artifact names 'mp4'
- uses [manim.render](../op/manim.render.md) (`op:manim.render`): read in hkuds/deeptutor at 2f3eada2f7e7: deeptutor/agents/math_animator/prompts/en/code_generator_agent.yaml names 'manim', which op:manim.render runs (tool:manim)

## Linked from

- [Plan a sourced book as a concept graph then typed block pages](plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages.md) (`method:plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages`) uses this
