---
name: render-box-knowledge
description: "Query the SuperDirector Knowledge MCP (https://superdirector.app/mcp/knowledge), free with a SuperDirector account, using budgeted progressive disclosure for style recipes, verified methods, robotics/engineering guidance, benchmarks, and multi-step pipeline routes while keeping local rendering offline."
---

# Render Box Knowledge Index (Free Read-Only MCP)

Render Box ships as a lean (~12 MB) offline Apache-2.0 engine with 4 basic usage skills so every local render runs with no account and zero network calls.

More than 180 deep craft skills (Blender, three.js, GLSL, Manim, audio, sound synthesis, identity, vision measurement, procedural generation), production guides, visual styles, verified methods, benchmark sheets, robotics/MuJoCo stability workflows (`stability_checks`, `max_qvel`, Euler/RK4/`implicitfast` crosschecks, trajectory/MPC helpers), and structural/thermal/fluid/circuit/metrology solver guidance live in the Knowledge MCP, free with a SuperDirector account (sign-in opens in your AI app):

- **Environment Variable:** `RENDER_KNOWLEDGE_MCP_URL` (defaults to `https://superdirector.app/mcp/knowledge`; override with any `http(s)` Knowledge MCP URL, or set `RENDER_KNOWLEDGE_MCP_URL=off` / `""` for strict offline mode)
- **Default Endpoint:** `https://superdirector.app/mcp/knowledge`
- **Auth:** a free, verified SuperDirector account; your AI app opens the sign-in page (strictly read-only)
- **Tools (2 tools, `< 600` Turn-1 tokens):**
  - `render_docs` — search 2,600+ project-type × style routes, verified methods, and benchmarks (`q`, `budget`, `near`, `path`)
  - `render_ops` — compact one-line index or filtered lookup by `family` or `op`

## Token-efficient progressive disclosure and `budget` tuning

Use three lightweight steps instead of dumping large documents or catalogs into context:

1. **Triage with budgeted cards:** call `render_docs {q, budget: 350}` (or `docs_list {q, budget: 350}` offline) to get compact plan-first cards — skill path, style or system page, operations, one-line summary, match reason, and next links.
   - `budget: 250` — fast single-task routing triage
   - `budget: 350` — default discovery for one request
   - `budget: 600` — linked-page expansion via `near` (default `near` budget)
   - `budget: 1200` — weighing multiple competing routes across domains
2. **Fetch only the chosen page:** call `render_docs {path}` (or `docs_get {path}` offline) once you know the target `SKILL.md` or doc path. That read issues the `skillReceipt` / `skill_receipt` needed for compute while keeping earlier turns tiny.
3. **Filter ops and reuse checkpoints:** call `render_ops` with no args for the one-line index, or `render_ops {family}` / `render_ops {op}` for one family or schema (locally, filter `ops_list {}` by family or op name client-side). Reuse `world_create` / `world_change` checkpoints instead of re-sending full inputs.

Compact JSON responses, field deduplication (removing overlapping snippet copies and empty boilerplate keys while preserving `skill_receipt`, `style_receipt`, `path`, `title`, `error`, `next`, and ranking order), and budgeted cards cut routine doc and catalog lookup tokens sharply compared to full unfiltered responses.

**Privacy.** Render Box makes no call to the Knowledge MCP itself; it only names the address for your agent. Your agent signs in there with your free SuperDirector account and its verified email. After that, each search sends its search words and the guide paths it reads to that server. Render Box never sends your files, renders, worlds, keys or job inputs there. Kept with your account: the connection (your app's name, the access you approved, when you connected and disconnected, and its sign-in tokens, only as one-way hashes); how many requests it made, for the limits, for up to a day; and, on a free account, a hashed mark for each guide opened, for two days. That you approved a connection is also counted in our analytics under your account. Your search words are not kept with your account. The latest searches and guide reads of everybody together stay in the server's memory to improve search, with no account name, and with the links, emails and keys it recognizes removed; a restart clears them. The server also counts requests per IP address for its limits, and counts connections and calls in its analytics under a hash of the IP address that changes every day, with the kind of app, without the search words or paths. This is about the Knowledge MCP address; the full Superdirector connection (`/mcp`) keeps more with your account, as Superdirector's privacy policy says. Set `RENDER_KNOWLEDGE_MCP_URL=off` to keep every search on your machine.

## Connect in one line

```bash
# Claude Code (default: https://superdirector.app/mcp/knowledge; or pass your RENDER_KNOWLEDGE_MCP_URL)
claude mcp add --transport http render-knowledge https://superdirector.app/mcp/knowledge

# Codex
codex mcp add render-knowledge --url https://superdirector.app/mcp/knowledge
```

## Offline execution and opt-in compute routing

Local execution (`ops_list`, `world_*`, `call_start`, `measure.*`) requires no Knowledge MCP or account. Read `skills/render-box/SKILL.md` (or any of the 4 local basic usage skills) via `docs_get` to obtain an offline `skill_receipt`. Opt-in multi-tier routing (`RENDER_ROUTER_POLICY` and self-hosted Tailscale/HTTPS GPU nodes via `RENDER_HOME_GPU_URLS` / `RENDER_HOME_GPU_SECRET`) stays off unless enabled.

For managed NVIDIA L4 24 GB or RTX PRO 6000 96 GB Spot GPUs for heavy Blender Cycles, SeedVR2 3B upscaling, or hosted models, see [Superdirector Cloud Render Box](https://superdirector.app/render).
