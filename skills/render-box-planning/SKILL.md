---
name: render-box-planning
description: "Choose a supported Render Box or SuperDirector MCP workflow for media production, identity or speech editing, render diagnostics, engineering solvers, or simulated robotics tasks. Use when defining creative goals, selecting a method, assigning source inputs, judging a draft, or planning revisions. Skip general explanations and writing tasks that only mention media."
---

# Plan from the requested result

Start with the leanest discovery call and expand only as needed:

1. Search with `docs_list {q, budget: 350}` (or `render_docs {q, budget: 350}` on the hosted or Knowledge MCP) for compact plan-first cards. Raise `budget` to `600`–`1200` only when comparing multiple routes across domains. `routes` lists every route the index knows for the request's cell: operation steps (authored steps in brackets), cheap `preview`, projected time with its `basis` (declared or measured), `grade` (proven or halves), and `hosted_now` (false when a step needs a GPU unavailable on the hosted tier). `plan` (`skill`, `style`/`system`, `ops`), `next` pointers, and `published` dates follow.
2. Follow linked pages with `docs_list {near}` / `render_docs {near}` (default `budget` 600) for adjacent operations, verifiers, or companion guides.
3. Read only the chosen `SKILL.md` and `docs/styles/<slug>.md` with `docs_get {path}` / `render_docs {path}` to obtain the exact recipe and private skill receipt before any quote or start.

Describe the intended result in terms a reviewer can see, hear, or measure. Name audience, framing, light, colour, movement, pace, sound, physical tolerances, and delivery format where relevant. Translate subjective words into testable choices (e.g. one soft key, restrained palette, slow reveal). State assumptions, the smallest useful step sequence, why each step exists, and a stopping condition. A planning request alone does not authorize writes.

For iterative creation, multi-shot jobs, revisions, or handoffs, read `skills/render-box-worlds/SKILL.md` before the first trial. Start a named source-only world with `world_create {name, idempotency_key}`, reopen it later by `world_named`, inspect paths with `world_files`, update incrementally with `world_change`, and isolate competing takes with `world_branch`. Use `world_pack_check` only on worlds holding an identity pack (`packs/<name>/pack.json`). Put the chosen route's steps in `world.render.json` (`steps`) and render from that numbered checkpoint so sources are never re-sent. Keep previews, intermediates, exports, and review records outside the source tree. Skip a world only for a single measurement or an explicit no-save request.

Identify what may change, what must survive unchanged, and what inputs are already supplied. Preserve limits on filming, spending, attempts, reuse, and execution. Stop if permission was revoked or a genuinely required input is absent.

## Read the method and style before each step

Search twice in plain language: once for the transformation and once for its creative or technical direction. Reuse a current reading for an unchanged step; search again when the task, look, constraints, or input role changes. For visual style read `render-studio-look-dev`, for light `render-studio-lighting`, for vocal direction `render-studio-voice`, and for mix character `render-studio-mix`. Three habits save the most tokens and time: start with budgeted cards (`budget: 350`) before full `docs_get` / `render_docs {path}` reads; batch like calls into one call with `items`; and reuse `world_create` / `world_change` checkpoints instead of re-sending full inputs.

Check which server is connected:

- **Open engine:** discover with `docs_list {q, budget: 350}`, read with `docs_get {path}`, and inspect available ops with `ops_list {}`, filtering by `family` or op name client-side before placing results in context.
- **SuperDirector / Knowledge MCP:** search with `render_docs {q, budget: 350}`, then read the chosen `SKILL.md` path via `render_docs {path}` (keeping its receipt private for any subsequent quote or start). Use `render_ops {family}` or `render_ops {op}` instead of dumping the full catalog, or `gen_models` for genuinely generative requests. Check availability, mode, accepted fields, and distinguish local helpers from hosted ops.

## Propose the first useful test

- Weigh every listed route before running anything: compare steps, preview, projected time and basis, grade, and `hosted_now`, noting in one line why other routes lose. State the exact operation, local helper, or model ID with modality and mode for each step. Keep within the trial budget and do not expand a planning request into a run.
- Assign each active input to its supported field in order: distinguish subject reference from motion driver, original from rejected output, and existing recording from new performance. Avoid unrequested intermediate conversions.
- For **robotics and simulation (v0.2.9)**, separate inspecting stored states, identifying model parameters, planning trajectories, and running rollouts. Plan robot model checks (`stability_checks` for explicit velocity damping and body inertia anisotropy, plus `mujoco` version stamp), rollout divergence checks (`max_qvel` guard with explicit `divergence_reason`), and Euler/RK4/`implicitfast` integrator crosschecks. Note MJCF GPU-readiness audits (`multiccd`, `condim="6"` with `cone="elliptic"`, `noslip_iterations`, contact-pair pruning, hull limits) and multi-vertex cloth pad grasps/anchors where relevant. Combine motion-planning, vehicle MPC, RL, and policy-export workflows with jerk-limited S-curve, DLQR, finite-horizon MPC, and path time-parameterization helpers.
- For **engineering and metrology (v0.2.9)**, match geometry, units, boundary conditions, and convergence tolerances across structural (polygon section properties, 3D truss, and Euler-Bernoulli beam FEA), thermal (1D transient Crank-Nicolson and 2D steady Laplace/Poisson conduction), fluid (Colebrook-White Darcy friction and Newton-Raphson pipe networks), circuit (Modified Nodal Analysis DC/transient SPICE-compatible solving), and metrology (watertightness, inertia, convergence, clearance, and CAD-vs-scan point-to-triangle deviation) workflows. Look up each domain's op and owning skill via `docs_list {q, budget: 350}` / `render_docs {q, budget: 350}` before quoting or starting.
- **Opt-in multi-tier compute routing** (`RENDER_ROUTER_POLICY`, `RENDER_HOME_GPU_URLS` / `RENDER_HOME_GPU_SECRET`) stays off unless operators enable it; plan against current advertised host capability and scope limits.
- Tie checks directly to the requested outcome, state what can and cannot be verified without execution, and separate factual validation from creative judgment.

## Iterate on evidence

Render the chosen numbered source version through its recipe. Inspect representative frames and transitions, listen where supported, and compare synchronized samples against the brief, parent, and competing branches. Mark unavailable modalities unreviewed. A succeeded job or similarity score alone does not prove quality. Record job ID, version, observation, decision, and next change externally.

Alter one cause per branch (e.g. adjust key light before adding a post pass), preserve approved framing and dialogue, and render only affected work. Keep the stronger branch, revert regressions, and stop when the goal is met, limits expire, or further attempts stall.
