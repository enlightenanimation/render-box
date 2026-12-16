# Run an agent render loop with each step marked headless or not

Method · `method:run-an-agent-render-loop-with-marked-headless-steps`

Order of work for a coding agent making a video, game or 3D composition: read taste, brief and craft floor; write a frame-pure composition; check; look; render; check again; hand over. Each step is labelled by where it can run.

- Source: https://github.com/shinyobjectz/raea/blob/3ad8c2cd855cd2017cc9e1b274c53d4c45e469d6/docs/manual/start/agents.md
- First published 2026-10-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/shinyobjectz/raea)
- Also called: craft floor, headless steps, raea agent loop, read write check look render
- 'craft floor' also names, in rank order: `method:design-a-frontend-by-visitor-mode-then-build-to-a-craft-floor`

## When to use

A coding agent with only a terminal must produce compositions a person will review.

## Decide

Mark every step HEADLESS, HOST, PAGE or PERSON; give each non-headless step a headless substitute; person-only steps (approve storyboard, watch the cut) are never faked.

## Inputs

Project folder with brief, look, taste files; the engine CLI.

## Method

1) Print the context in order (person's taste, workspace taste, project taste, brief, look, craft floor, mode guides); the person's taste wins over guide defaults. 2) Re-read the craft floor before any edit. 3) Write one composition file: everything that moves reads the current frame, clamp interpolations, cue on spoken words not guessed frames, games as a pure step function. 4) Run the check, look at stills, render, check again. 5) Hand over with what needs the person.

## Expected artifact

A rendered composition plus a handover listing person-only steps.

## Check

Engine check passes before and after the render; stills reviewed.

## Failure clue

Animations driven by timers or component state (render frames come out static); cues drifting after a recut because they were frame numbers.

## Provenance

shinyobjectz/raea docs/manual/start/agents.md

## Links

- part of [raea](../repo/shinyobjectz--raea.md) (`repo:shinyobjectz/raea`): method:run-an-agent-render-loop-with-marked-headless-steps provenance names 'shinyobjectz raea'

## Linked from

- [Fault-injected render regression checks (PASS/MISS per case)](../verifier/fault-injected-render-regression-checks.md) (`verifier:fault-injected-render-regression-checks`) verifies this
