---
name: render-box
description: "Render video, images, 3D, documents, diagrams, and engineering or robotics simulations with Render Box (MCP at /render/mcp, REST under /render) using ops_list, call_start, call_wait, and call_get. Covers Blender, FFmpeg, HyperFrames page capture, Typst, Manim, Mermaid, Graphviz, SVG, image work, segmentation, dialogue clean-up, consented face or voice replacement, MuJoCo robotics, and multi-physics solvers."
---

# Render with Render Box

Render Box (the engine) runs ops (one tool each) on its own machines and returns output files. Reach it as the MCP server `render` (`ops_list`, `call_start`, `call_wait`, and related tools) or over REST at `http://127.0.0.1:8080/render/...` with `Authorization: Bearer <key>`. `GET /health` reports readiness. The README says where the key is.

## 1. Plan the result and find the guidance

For creative work, start with `render-box-planning`. Define what the audience should see or hear, what to protect, and how to judge the result. Suggest a short plan before rendering. Reuse valid readings when nothing has changed.

**Token-efficient progressive disclosure.** Start with `docs_list {q, budget: 350}` (or `render_docs {q, budget: 350}` on the hosted or Knowledge MCP) to receive compact plan-first cards instead of large raw payloads. Expand with `docs_list {near}` / `render_docs {near}` when you need linked verifiers or companions, then read only the chosen guide with `docs_get {path}` / `render_docs {path}`. On the hosted or Knowledge MCP, filter the catalog with `render_ops {family}` or `render_ops {op}` instead of dumping every schema; on the open engine, `ops_list {}` returns the full local catalog, so filter it by `family` or op name client-side before placing it in context. Reuse `world_create` and `world_change` checkpoints instead of re-sending full inputs across calls.

Look first. Define the goal, style, and checks before any render. `docs_list` with plain words answers with a `grid` object when it names a project kind or style: the project's skill, the style's file in `docs/styles/`, and the cell between them (fit, route of operations, expected gap). Read the skill and style file before the first step and check them again as each step changes. Write only source into a world version, render each version once, judge it against its parent, and add complexity in the project skill's order until the brief is met.

For revisions, competing ideas, or multi-call work, open `render-box-worlds` first. Keep only the recipe, code, and source assets remotely in the project. For a recipe world, use its exact numbered version and send `style_receipt` as well as `skill_receipt` on the open MCP. See `docs/world-render.md`.

Each op row lists its name, `op_version`, params (names, types, limits), guidance, and availability. Unavailable ops state why and what to do. Read the op's guidance before building params. Send only listed param names and use the listed `op_version`.

For hosted jobs, `machines` lists eligible worker kinds in preference order. SuperDirector exposes `eligibleMachines` and `requiresGpu` in `render_ops` where available. Omit legacy `compute` when requesting a quote and return the quoted request unchanged. Completed job meters report which worker actually ran.

A two-part question (a job plus the check or tool it needs) takes two reads: fetch the top page, then the pages its Links and Linked from sections list (83% recall on a sealed set vs 66% for the top page alone). For `video.face_replace` or `audio.clean`, read `render-box-identity` first: face and voice replacement require documented consent from everyone whose face or voice is used or replaced. For orchestral or electronic composition and sample chopping, read `render-box-sound-synthesis`. Search `face swap`, `voice clone`, or `human identity alignment` for performance tools. On SuperDirector, read the relevant skill through `render_docs` before quoting or starting; a search result alone does not count as a read.

## Robotics, engineering and compute routing (v0.2.9)

- **MuJoCo stability and GPU readiness:** robot model verification runs `stability_checks` (flagging negative explicit velocity damping `biasprm[2] < 0` with `armature < 0.02` at `dt <= 0.002`, and body inertia anisotropy `min(I) < 5e-6` kg·m² or `max(I)/min(I) > 100`) and stamps the exact `mujoco` version. Environment rollouts track `max_qvel` every step and mark `diverged` with an explicit `divergence_reason` on non-finite states, `BADQACC`/`BADQVEL`/`BADQPOS` warnings, or `max_qvel > 1e4`. Crosscheck dynamics across Euler, RK4, and `implicitfast` integrators across decreasing timesteps before trusting rollouts. Offline MJCF GPU-readiness auditing flags `multiccd`, `condim="6"` with `cone="elliptic"`, `noslip_iterations > 0`, oversized explicit `<contact><pair>` tables (with bitmask pruning), and collision hulls over 200 vertices. Cloth simulation supports multi-vertex pad grasps and anchors (`pad_radius_m`, `points`, `coupling`, `pad_compliance`).
- **Trajectory and MPC planning helpers:** pair motion-planning, vehicle MPC, reinforcement-learning, and policy-export workflows with jerk-limited 3rd-order S-curve trajectories, discrete-time LQR (DLQR), box-constrained finite-horizon MPC, and curvature/torque-aware path time-parameterization. Look up each domain's skill via `docs_list {q, budget: 350}` / `render_docs {q, budget: 350}` to get its `skill_receipt` before starting an op.
- **Engineering and metrology solvers:** structural (polygon section properties, 3D truss, and Euler-Bernoulli beam FEA), thermal (1D transient Crank-Nicolson and 2D steady Laplace/Poisson conduction), fluid (Colebrook-White Darcy friction and Newton-Raphson pipe networks), circuit (Modified Nodal Analysis DC and transient SPICE-compatible solving), and metrology (watertightness, inertia, and point-to-triangle CAD-vs-scan mesh deviation) solvers sit beside the engine's FEA, heat, flow, fluid, wave, and measurement families. Search `docs_list {q, budget: 350}` or `render_ops {family}` for the matching op and owning skill.
- **Opt-in multi-tier compute routing:** disabled by default. Operators can opt into policy-driven routing with `RENDER_ROUTER_POLICY` across self-hosted GPU nodes (`RENDER_HOME_GPU_URLS` and `RENDER_HOME_GPU_SECRET`, reachable over Tailscale or HTTPS with zero inbound ports and signed-link mailbox execution), lightweight edge workers, and cloud CPU/GPU machines, using capability, scope allowlists, observed peak memory, and circuit-breaker backoff.

## Model selection

For proposed additions, [model_budget.py](model_budget.py) checks the 2 GB limit on required weights and the 300-second median of warm calls on the intended device. Run it on JSON containing `weights` (checkpoint to bytes; `{}` for weightless tools), `warm_seconds` (at least two warm calls on the same device and workload, keeping cold pass separate), and `rights_checked` (`true` after verifying code and weight licences). Run `python3 skills/render-box/model_budget.py candidate.json` from the engine root; only `within_budget` exits 0. Check current host availability before planning work.

## 2. Put the inputs in

An input is `{name, url, sha256, bytes}`: `name` is the path the op sees, and params reference it by name. Three ways:

- **A world checkpoint (preferred for reused or revised inputs):** `world_create {files: [...]}` with `{path, content}` (UTF-8 text), `{path, content_base64}` (small bytes), or `{path, url, sha256, bytes}`, then `world_change` for incremental edits. Reuse `call_start {world: {id, version}}` so unchanged bytes are never uploaded again. See `render-box-worlds` for source-only recipe worlds.
- **An upload:** `upload_slots {scope?, files: [{name, sha256, bytes}]}` returns each file's `url` and, unless `present` is true, an `upload_url` to PUT with `x-ms-blob-type: BlockBlob` before `expires_at`. Hash the bytes yourself; the engine checks them. Reuse the same scope on the call, session, or world write that reads it.
- **An existing link:** a read link plus its `sha256` and byte count.
- **Public YouTube video.** For an authorized reference on a tenant with `public-video` egress, pass `media.fetch` the 11-character `video_id` and no input files. The worker runs `yt-dlp` signed out with the bundled `yt-dlp-ejs` scripts. Defaults are `max_height` 720 and `max_seconds` 1200 (use `max_height` 1080 for [reference analysis](../render-box-vision-measure/SKILL.md)). If access is refused, stop and request an authorized upload. Keep `out/video.mp4` and `out/info.json` together and verify the served resolution.

Batch up to 64 variants in `items` (one params overlay each) so they run side by side as machines free and return in one record. A frame range is one call, never one call per frame.

## 3. Start, follow, collect

1. On the MCP, read the op's skill with `docs_get {path}` first (`docs_list {q: "<op>", budget: 350}` names it in `skills`). Confirm `skill_ops` holds your op and pass `skill_receipt` at the top level of `call_start`, `world_call`, `session_open`, `session_call`, and `world_render_diff`. On SuperDirector, read `render_docs {path}` and pass `skillReceipt` to `render_quote` and `render_start`.
2. `call_start {schema: "render.call.v2", op, op_version, params, inputs | world, idempotency_key, skill_receipt}`. Keys are 8–128 characters of letters, digits, and `_.:-`. Identical key and body return the same call; a different body returns `IDEMPOTENCY_CONFLICT`.
3. `call_wait {call_id, seconds: 45}`. Repeat while `queued` or `running`. States: `queued`, `running`, `succeeded`, `failed`, `cancelled`.
4. Succeeded records return `outputs` as `{path, sha256, bytes, media_type, url, expires_at}`. Download `url` without a key. Outputs stay one day; `call_get` refreshes links.

Launch independent calls in parallel. `call_cancel` stops one call; `tag_cancel` stops every call sharing a `tag`. Sessions (`session_open`, `session_call`, `session_close`) keep a Blender scene or model loaded across quick calls; close them when finished.

## 4. Work longer than one call

Without `limits.wall_s`, a call uses `default_wall_s` (often well below `wall_s_max`, at most 3600 s; multi-frame Blender items already get the ceiling). Raise `limits.wall_s` up to the ceiling before splitting. Exceeding the wall fails with `WALL_EXCEEDED` (`ITEMS_FAILED` with items) and returns logs plus files moved into `out/keep/`. Chain longer work inside the wall:

1. Split independent frames, shots, or variants into `items` (up to 64). Blender ranges over 24 frames split automatically into 24-frame items (max 64 items / 1536 frames). Re-send only failed ranges on `ITEMS_FAILED`.
2. Split sequential stages (bake, render, encode, mix), passing each stage's `outputs` (`url`, `sha256`, `bytes`, chosen `name`, up to 20000 inputs) into the next. Rows carrying `ref` reuse the input unchanged.
3. Keep all calls, world writes, and `tag` in one `scope`: outputs are readable only in the scope that created them.
4. Track code, recipe, and source changes in numbered world versions; store derived stage outputs outside the source world keyed to version and job.
5. Key each stage by chain, stage, and attempt (e.g. `film7.render.2`). Keys remain bound for two days after a call ends.
6. Refresh links via `call_get` within one day and copy needed outputs to durable storage before expiry.

## 5. Formats

Each op row states its host's default video codec.

- **Open image (Docker):** VP9 with Opus in WebM (rows named `.mp4` emit `.webm`); MP4 containers hold AV1. H.264 requires operator `enable-openh264` (request `h264` with `video_bitrate_k`, not CRF). HEVC is absent; encode H.264/HEVC deliverables locally. Native installs with x264 default to H.264 in MP4.
- **Hosted Render Box:** H.264 (x264) with AAC in MP4. `media.transcode` also writes HEVC (x265), VP9, AV1, ProRes, and GIF (`crf` unsupported for ProRes/GIF).
- **`ffmpeg.run` anywhere:** refuses `libx264` and `libx265` by name (LGPL builds). Write AV1 (`libsvtav1`), then convert delivery files with `media.transcode`.

## 6. Errors

Refusals carrying `retry_after_s` started nothing: resend the same body after that wait.

| Code | Meaning, and what to do |
| --- | --- |
| `SKILL_REQUIRED` | Missing or expired `skill_receipt`; nothing started. Read a listed skill via `docs_get` and resend (valid 1 h, reset on restart). |
| `BAD_REQUEST` | Invalid body or param; message names the field. Fix before retrying. |
| `INPUT_HASH_MISMATCH` or `INPUT_UNREADABLE` | Bytes or link mismatch. Re-upload with the right hash. |
| `NOT_IN_IMAGE` | Missing host dependency (e.g. H.264 encoder, GSAP). Adjust the call. |
| `OP_NOT_ALLOWED` | Key lacks permission for this op. |
| `WALL_EXCEEDED` | Hit time limit. Raise `limits.wall_s` up to the ceiling, shrink items, or chain stages (section 4). |
| `OP_FAILED` | Tool failed; inspect the log, fix inputs, retry. |
| `OP_OUT_OF_MEMORY` or `OP_DISK_FULL` | Machine quota exceeded. Lower resolution/samples or split items. |
| `RENDER_TENANT_BUSY` | Too many concurrent calls for this key. Wait `retry_after_s`. |
| `RENDER_CAPACITY_FULL` | Waited one hour for a machine; nothing ran. Resend. |
| `UNKNOWN_OUTCOME` or `WORKER_LOST` | Machine disappeared. Retry with a new `idempotency_key`. |

## Choosing and checking image components

The host uses `aiohttp` for HTTP, `uv` for Python environments, and `setpriv` to drop worker privileges. On inconsistent HTTP reads, log request ID and status before retrying and preserve idempotency keys on writes. Check image package pins for missing imports and world paths for permission errors. These are runtime dependencies, never extra operation names.
