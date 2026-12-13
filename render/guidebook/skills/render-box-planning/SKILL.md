---
name: render-box-planning
description: Choose a supported Render Box or SuperDirector MCP workflow for media production, identity or speech editing, render diagnostics, or simulated robotics tasks. Use when selecting a method, assigning source inputs or planning a run. Skip general explanations and writing tasks that only mention media.
---

# Plan from the requested result

For ongoing media projects, review cycles or a handoff, read `skills/render-box-worlds/SKILL.md`. Locate the existing world, agree on what to keep and verify a numbered version before handing work to the next caller. A planning request alone does not authorize writes.

Identify what may change, what must survive unchanged and what the user already supplied. Treat the stated inputs as available for planning. Preserve any limits on filming, spending, attempts, reuse and execution. Stop if permission was revoked. If a required input is genuinely absent, identify the specific blocker and stop before selecting an executable action. Avoid requesting optional material or asking again for a supplied item.

## Find the method before recommending it

Check which server is connected. The open engine exposes its own operations and guide pages. With the open engine use `docs_list` for discovery, `docs_get` for the matching skill and `ops_list` to confirm a method is installed. Check availability before proposing an operation. A hosted model catalogue requires a separate connection.

With SuperDirector, first search with `render_docs` using a short `q` describing the transformation. Follow the teaching result with a separate `render_docs` read using only its `SKILL.md` path. If it teaches the wrong task, refine the query. Check that the skill covers the intended operation. This planning page does not authorize any operation. Keep the relevant teaching page's receipt private for any subsequently authorized Render Box quote or start.

On SuperDirector, after that read, use `render_ops` for the exact hosted operation or `gen_models` for a genuinely generative request. Search by the brief, input types and actual number of references. Check current availability, mode and accepted fields before choosing. Distinguish a local helper from a hosted operation. Verify any control described in a paper against the installed schema. Respect explicit provider choices, permissions and the allowed tools.

## Give one usable first step

- State the exact operation, local command or available model ID with modality and mode. Label an alternative only if the user asked for one. Keep within the trial budget. Do not expand a planning request into a run.
- Assign every active input to its supported field in the right order. Distinguish a subject reference from a motion driver, an original from a rejected output, and an existing recording from a new performance. Preserve approved source material. Avoid unrequested intermediate conversions.
- For simulation, distinguish inspecting stored states, estimating model properties from observations, and computing new trajectories. Match files to their roles. Carry through the user's units, bounds and evaluation limits.
- Specify a check tied to the requested outcome and when to stop. State what can and cannot be verified without execution. Keep factual validation separate from a creative judgment.
