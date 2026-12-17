---
name: render-box-knowledge
description: "Query the free, zero-login SuperDirector Knowledge MCP (https://superdirector.app/mcp/knowledge) for style recipes, verified methods, benchmarks, and multi-step pipeline routes while keeping local rendering 100% offline."
---

# Render Box Knowledge Index (Free Read-Only MCP)

Render Box ships as a lean (~12 MB) offline Apache-2.0 engine with 4 basic usage skills so every local render runs with zero login and zero network calls.

All 178 deep, creative, and detailed craft skills (Blender, three.js, GLSL, Manim, audio, sound synthesis, identity, vision measurement, procedural generation, photoreal/UGC/TVC pipelines), creative production guides, visual styles, verified methods, benchmark sheets, and robotics/simulation routes live in the free, zero-login Knowledge MCP:

- **Environment Variable:** `RENDER_KNOWLEDGE_MCP_URL` (defaults to `https://superdirector.app/mcp/knowledge`; replace with any `http(s)` Knowledge MCP URL, or set `RENDER_KNOWLEDGE_MCP_URL=off` / `""` for strict offline mode)
- **Default Endpoint:** `https://superdirector.app/mcp/knowledge`
- **Auth:** None (zero login, strictly read-only)
- **Tools (2 tools, `< 600` Turn-1 tokens):**
  - `render_docs` — search 2,600+ project-type × style routes, verified methods, and benchmarks by intent query (`q`, `budget`, `near`, `path`)
  - `render_ops` — filterable lookup of Render Box operations and schemas

## Connect in one line

```bash
# Claude Code (default: https://superdirector.app/mcp/knowledge; or pass your RENDER_KNOWLEDGE_MCP_URL)
claude mcp add --transport http render-knowledge https://superdirector.app/mcp/knowledge

# Codex
codex mcp add render-knowledge --url https://superdirector.app/mcp/knowledge
```

## Offline execution guarantee

Local execution (`ops_list`, `world_*`, `call_start`, `measure.*`) never requires the Knowledge MCP or an account. Read `skills/render-box/SKILL.md` (or any of the 4 local basic usage skills) via `docs_get` to obtain an offline `skill_receipt`.

When you need managed NVIDIA L4 24 GB or RTX PRO 6000 96 GB Spot GPUs for heavy Blender Cycles, SeedVR2 3B upscaling, or hosted models, see [Superdirector Cloud Render Box](https://superdirector.app/render).
