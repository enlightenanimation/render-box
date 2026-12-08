# Generate a teaching Manim animation with collision check and frame review

Method · `method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review`

Four-agent Manim pipeline: analyse the concept, design beats, write code under layout and pacing rules, render, auto-check every mobject for collisions after each play, review sampled frames with a vision model, repair.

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

- alternative to [Plan a Manim explainer by narrative and opacity layers](plan-a-manim-explainer-by-narrative-and-opacity-layers.md) (`method:plan-a-manim-explainer-by-narrative-and-opacity-layers`): this one adds automatic per-play collision measurement, pacing numbers and a frame-review gate; the other gives narrative and opacity layering
- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`)
- requires [manim](../tool/manim.md) (`tool:manim`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
- uses [manim.render](../op/manim.render.md) (`op:manim.render`)

## Linked from

- [Plan a sourced book as a concept graph then typed block pages](plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages.md) (`method:plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages`) uses this
