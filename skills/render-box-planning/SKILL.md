---
name: render-box-planning
description: "Choose a supported Render Box or SuperDirector MCP workflow for media production, identity or speech editing, render diagnostics, or simulated robotics tasks. Use when defining creative goals, selecting a method, assigning source inputs, judging a draft or planning revisions. Skip general explanations and writing tasks that only mention media."
---

# Plan from the requested result

Start with the v0.2.1 discovery loop before proposing work:

1. Search with `render_docs {q, budget: 800}` for plan-first cards with `plan` (`skill`, `style`/`system`, `ops`), `next` pointers and `published` dates.
2. Follow linked pages with `render_docs {near}` when you need adjacent operations, verifiers or companion guides from a skill or doc path.
3. Read the chosen `SKILL.md` and `docs/styles/<slug>.md` with `render_docs {path}` to obtain the exact recipe and private skill receipt before any quote or start.

Describe the intended result in terms a reviewer can see or hear. Name the audience, framing, light, colour, movement, pace, sound and delivery format where relevant. Translate subjective words into testable choices. For “quietly luxurious” try one soft key, a restrained palette and a slow reveal. State assumptions. Give the smallest useful sequence of steps, the reason for each and a stopping condition. A planning request alone does not authorize writes.

For an iterative creation, multi-shot job, revision or handoff, proactively read `skills/render-box-worlds/SKILL.md` before the first trial. Start a named source-only world with `world_create {name, idempotency_key}`, reopen it later by `world_named`, inspect paths with `world_files`, and isolate competing takes with `world_branch`. Use `world_pack_check` only on worlds that hold an identity pack (`packs/<name>/pack.json`), not on regular creative worlds. Preserve `world.render.json`, editable code and source assets remotely. Keep previews, intermediate results, exports and the review record outside the source tree. Skip worlds for one-off requests and instructions against saving.

Identify what may change, what must survive unchanged and what the user already supplied. Treat the stated inputs as available for planning. Preserve any limits on filming, spending, attempts, reuse and execution. Stop if permission was revoked. If a required input is genuinely absent, identify the specific blocker and stop before selecting an executable action. Avoid requesting optional material or asking again for a supplied item.

## Read the method and style before each step

Search twice in plain language, once for the transformation and once for its creative direction. Read the relevant pages, even when the user names no tool. Reuse a current reading for an unchanged step. Search again when the task, look, constraints or role of an input changes. For visual style read `render-studio-look-dev`, for light read `render-studio-lighting`, for vocal direction read `render-studio-voice` and for mix character read `render-studio-mix`. Use just the applicable technique from a film skill. Where no specific style fits, use this planning skill to define the target and checks. Keep separate evidence of the method and style reads.

Check which server is connected. The open engine exposes its own operations and guide pages. With the open engine use `docs_list` for discovery, `docs_get` for the matching skill and `ops_list` to confirm a method is installed. Check availability before proposing an operation. A hosted model catalogue requires a separate connection.

With SuperDirector, first search with `render_docs` using a short `q` describing the transformation. Follow the teaching result with a separate `render_docs` read using only its `SKILL.md` path. If it teaches the wrong task, refine the query. Check that the skill covers the intended operation. This planning page does not authorize any operation. Keep the relevant teaching page's receipt private for any subsequently authorized Render Box quote or start.

On SuperDirector, after that read, use `render_ops` for the exact hosted operation or `gen_models` for a genuinely generative request. Search by the brief, input types and actual number of references. Check current availability, mode and accepted fields before choosing. Distinguish a local helper from a hosted operation. Verify any control described in a paper against the installed schema. Respect explicit provider choices, permissions and the allowed tools.

## Propose the first useful test

- State the exact operation, local command or available model ID with modality and mode. Label an alternative only if the user asked for one. Keep within the trial budget. Do not expand a planning request into a run.
- Assign every active input to its supported field in the right order. Distinguish a subject reference from a motion driver, an original from a rejected output, and an existing recording from a new performance. Preserve approved source material. Avoid unrequested intermediate conversions.
- For simulation, distinguish inspecting stored states, estimating model properties from observations, and computing new trajectories. Match files to their roles. Carry through the user's units, bounds and evaluation limits.
- Specify a check tied to the requested outcome and when to stop. State what can and cannot be verified without execution. Keep factual validation separate from a creative judgment.

## Iterate on evidence

Render the chosen numbered source version through its recipe. Inspect representative frames and transitions, listen where supported, and compare synchronized samples against the brief, the approved parent and any competing branches. Mark an unavailable modality unreviewed. A successful job or a similarity score alone does not establish quality. Keep the job ID, version, observation, decision and next change in the external project record.

For example, if a reflection hides the product, suggest a light adjustment before adding a separate pass. Preserve approved framing and dialogue. Fork the source version for a competing approach, alter one cause and render only the affected work. Add complexity only to close a named gap. Keep the stronger branch, revert regressions and stop on acceptance, exhausted limits or lack of progress. Explain any remaining gap.
