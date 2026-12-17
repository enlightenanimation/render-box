<div align="center">

<img src="docs/media/duck-mark.webp" width="160" alt="The rubber duck from Rain in a circle, with the gold Enlighten Animation mark on a small dark badge at its lower right">

# Render Box: bridge discrete LLMs to the continuous visual world

### Render Box v0.2.4 is a lean (~12 MB) Apache-2.0 headless render server for AI agents.

AI agents call it over HTTP or MCP to make films, images, documents, 3D models, audio and simulations with Blender, FFmpeg, Typst, Chromium, Manim, GLSL, three.js and physics engines.<br>
**Runs 100% offline with zero login and zero network calls.**<br>
**Keeps every scene's files in versioned worlds that can be shared, forked, branched and merged between machines.**

[![License](https://img.shields.io/badge/license-Apache--2.0-111111)](LICENSE) [![Checks](https://github.com/enlightenanimation/render-box/actions/workflows/doors.yml/badge.svg)](https://github.com/enlightenanimation/render-box/actions/workflows/doors.yml) [![Glama MCP Server](https://glama.ai/mcp/servers/enlightenanimation/render-box/badges/score.svg)](https://glama.ai/mcp/servers/enlightenanimation/render-box)<br>
![Linux](https://img.shields.io/badge/Linux-FCC624?logo=linux&logoColor=black) ![macOS](https://img.shields.io/badge/macOS-000000?logo=apple&logoColor=white) ![Windows](https://img.shields.io/badge/Windows-0078D4?logo=windows&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

**[First render](docs/first-render.md)** &nbsp;·&nbsp; **[Agents](docs/agents.md)** &nbsp;·&nbsp; **[Self-hosting](docs/self-hosting.md)** &nbsp;·&nbsp; **[Free Knowledge MCP](#free-superdirector-knowledge-mcp)** &nbsp;·&nbsp; **[Cloud Render Box](https://superdirector.app/render)** &nbsp;·&nbsp; **[Films](docs/films.md)** &nbsp;·&nbsp; **[Glama MCP](https://glama.ai/mcp/servers/enlightenanimation/render-box)**

<br>

<img src="docs/media/hero-quick-cut.webp" width="900" alt="About a second from ten of the films below: a rubber duck in a filling gutter, dominoes falling, a camera's iris closing, a moth by a candle, a stone cat in a door open on summer, a mouse by a jar of rain, a toy hovercraft on a dune, a ship's wake lifting a rowing boat, a dandelion opening into a seed head and a weathercock in the wind">

<sub>About one second from ten of the films below, in their order. <a href="#films">See the films</a></sub>

</div>

<br>

| 6× closer 3D previs | 10×–33× Cloud GPU speed | Zero silent exit-0 cuts |
| :-- | :-- | :-- |
| `0.010` vs `0.060` mean centre error; `r = 0.99` vs `0.53` motion timing ([3D previs](docs/previs-to-footage.md) · [Performance](docs/performance-footage.md)) | Blender Cycles glass scene in `13.9s` (`0.26¢`) on L4 and `4.2s` (`0.20¢`) on RTX PRO 6000 vs `141.1s` CPU ([GPU benchmark](docs/gpu-benchmark.md)) | Every output carries SHA-256 receipts, pixel/layout/grade checks, and visual Sound Sheets ([First render](docs/first-render.md) · [Sound skill](skills/render-box-audio/SKILL.md)) |

## Quick start (100% offline, zero login)

**1 · Start the lean engine in one command (`uvx`).** Setup asks before each download and prints the licence of what it fetches.

```bash
uvx render-box setup --only typst fonts && uvx render-box serve
```

Install the 15 core Render Box agent skills into your coding agent:

```bash
npx skills add enlightenanimation/render-box
```

<details>
<summary>Or run from a git clone or Docker</summary>

```bash
git clone https://github.com/enlightenanimation/render-box.git && cd render-box
python3 -m venv .venv && . .venv/bin/activate      # on Windows (Git Bash): . .venv/Scripts/activate
python -m pip install aiohttp
python -m render.cli setup --only typst fonts
python -m render.cli serve
```

Or build the clean non-root MCP container directly from the repository root (sets `RENDER_KNOWLEDGE_MCP_URL=https://superdirector.app/mcp/knowledge` by default; override with `-e RENDER_KNOWLEDGE_MCP_URL=<url>` or `-e RENDER_KNOWLEDGE_MCP_URL=off`):

```bash
docker build -t render-box-mcp .
docker run --rm -p 127.0.0.1:8080:8080 -v render-data:/data render-box-mcp
```

See [Self-hosting](docs/self-hosting.md) for the full Ubuntu + FFmpeg + Chromium + ML tools Docker image (`render/images/Dockerfile`) and native setup options.

</details>

**2 · Get a local key for your agent.** In a second terminal:

```bash
export RENDER_KEY="$(uvx render-box key)"
```

**3 · (Recommended) Connect the free SuperDirector Knowledge MCP.** `render setup` and `render serve` default `RENDER_KNOWLEDGE_MCP_URL` to `https://superdirector.app/mcp/knowledge` (zero login, strictly read-only). Connect it to your agent so it can query 2,600+ verified style, audio, and multi-tool recipes — or replace the URL with your own server via `RENDER_KNOWLEDGE_MCP_URL` (or `off` for strict air-gapped use):

```bash
# Claude Code (default: https://superdirector.app/mcp/knowledge)
claude mcp add --transport http render-knowledge https://superdirector.app/mcp/knowledge

# Codex
codex mcp add render-knowledge --url https://superdirector.app/mcp/knowledge
```

**4 · Ask your agent for a render.**

```text
Read docs/agents.md and skills/render-box/SKILL.md.
Connect to Render Box at http://127.0.0.1:8080/render/mcp with the key in RENDER_KEY.
Make the poster from docs/first-render.md, and show me that its SHA-256 matches the receipt.
```

## Free SuperDirector Knowledge MCP

Render Box ships as a **~12 MB lean engine** with **15 core engine skills** so `pip` / `uvx` installs are fast, clean, and 100% offline.

When your agent wants deeper creative direction — 2,600+ project-type × style routes, verified visual/audio methods, benchmarks, and multi-step pipelines — connect the **free, zero-login SuperDirector Knowledge MCP**:

- **Default Environment Variable:** `RENDER_KNOWLEDGE_MCP_URL` (defaults to `https://superdirector.app/mcp/knowledge`)
- **Replaceable / Open:** Set `RENDER_KNOWLEDGE_MCP_URL=https://your-host.example/mcp/knowledge` to use your own Knowledge MCP server, or `RENDER_KNOWLEDGE_MCP_URL=off` (or `""`) for strict air-gapped offline operation. `render setup`, `render serve`, `docs_list`, and Docker all respect this variable.
- **Auth:** None (zero login, strictly read-only, 2 tools: `render_docs` and `render_ops`)
- **Skill:** [`skills/render-box-knowledge/SKILL.md`](skills/render-box-knowledge/SKILL.md)

```bash
# Claude Code (default: https://superdirector.app/mcp/knowledge)
claude mcp add --transport http render-knowledge https://superdirector.app/mcp/knowledge

# Codex
codex mcp add render-knowledge --url https://superdirector.app/mcp/knowledge

# Override with your own Knowledge MCP or disable in Docker:
docker run --rm -p 127.0.0.1:8080:8080 -e RENDER_KNOWLEDGE_MCP_URL=off -v render-data:/data render-box-mcp
```

### Turn-1 token budget comparison

| Surface | Package / payload | Turn-1 MCP `tools/list` overhead | Login required |
| :-- | :-- | :-- | :-- |
| **Lean OSS Render Box** (this repo) | ~12 MB repo / 15 core skills, zero `guidebook/` bloat | Engine verbs only, offline `skill_receipt` | None (100% offline) |
| **Free SuperDirector Knowledge MCP** (`https://superdirector.app/mcp/knowledge`) | Hosted 2,600+ cell Knowledge Index, benchmarks & methods | `< 600` Turn-1 tokens (2 tools: `render_docs`, `render_ops`) | None (free, read-only) |
| **Monolithic bundled index** (legacy v0.2) | 10,031+ files / 53.8 MiB wheel bloat | Heavy multi-thousand-token catalog dumps | None |

## Self-host free or run on Cloud Render Box

| | Self-hosted (open source) | [Superdirector Cloud Render Box](https://superdirector.app/render) |
| :-- | :-- | :-- |
| **License & price** | Apache-2.0, free forever on your laptop or server | Hosted pay-as-you-go service on Spot & On-Demand GPUs |
| **Hardware** | Runs on CPU (Linux, macOS, Windows, Docker); no GPU needed | NVIDIA L4 24 GB and RTX PRO 6000 96 GB, zero CUDA setup |
| **Tools & models** | Full open engine, 15 core skills, versioned worlds, Blender, FFmpeg, Typst, Chromium, SAM 2.1, Grounding DINO, Depth Anything | Everything in the open engine plus hosted GPU-exclusive models (SeedVR2 3B upscale, lip sync, relighting, directed voices, grade matching, FILM interpolation) |

Measured wall time and machine cost per job (Spot / On-Demand, from [docs/gpu-benchmark.md](docs/gpu-benchmark.md)):

| Operation | 16-vCPU CPU | NVIDIA L4 24 GB | RTX PRO 6000 96 GB |
| :-- | :-- | :-- | :-- |
| Blender Cycles, glass scene | `141.1s` (`1.59¢` / `2.65¢`) | `13.9s` (`0.26¢` / `0.44¢`) | `4.2s` (`0.20¢` / `0.52¢`) |
| Interpolation (FILM) | `351.0s` (`3.95¢` / `6.59¢`) | `18.5s` (`0.35¢` / `0.59¢`) | `6.1s` (`0.29¢` / `0.76¢`) |
| Upscale (SeedVR2 3B) | GPU only | `49.2s` (`0.94¢` / `1.57¢`) | `14.7s` (`0.71¢` / `1.84¢`) |
| Tracking (SAM 2.1) | `69.6s` (`0.78¢` / `1.31¢`) | `29.0s` (`0.55¢` / `0.92¢`) | `11.8s` (`0.57¢` / `1.48¢`) |

## Supported agents

Any agent that speaks MCP over Streamable HTTP can use Render Box (listed on [Glama](https://glama.ai/mcp/servers/enlightenanimation/render-box)).

| Agent | How to add Render Box |
| :-- | :-- |
| **Claude Code** | `claude mcp add --transport http render http://127.0.0.1:8080/render/mcp --header "Authorization: Bearer <key>"` |
| **Codex** | `codex mcp add render --url http://127.0.0.1:8080/render/mcp --bearer-token-env-var RENDER_KEY` |
| **Cursor** and other MCP clients | Add a Streamable HTTP server with `http://127.0.0.1:8080/render/mcp` and `Authorization: Bearer <key>` |
| **CLI / HTTP** | `render <noun> <verb>` or plain REST under `/render/` |

See [Connect an AI agent](docs/agents.md) for a full walkthrough.

## Versioned worlds

<img src="docs/media/world-tree.svg#gh-light-mode-only" width="390" alt="Version 0 creates the world and version 1 blocks out the scene; a terrain branch and an animation branch start from version 1; merging both makes version 4, the assembled scene, and version 5 is the render">
<img src="docs/media/world-tree-dark.svg#gh-dark-mode-only" width="390" alt="Version 0 creates the world and version 1 blocks out the scene; a terrain branch and an animation branch start from version 1; merging both makes version 4, the assembled scene, and version 5 is the render">

Every change creates a new immutable numbered version. Renders pin `{id, version}`, edits guard against concurrent changes with `if_version` (`WORLD_MOVED`), branches fork without copying bytes, and `world_export` / `world_import` move reproducible `.rwb` bundles between servers. See [the worlds skill](skills/render-box-worlds/SKILL.md) and [the world-tree skill](skills/render-box-world-tree/SKILL.md).

## 15 core engine skills

| Skill | Focus |
| :-- | :-- |
| [`render-box`](skills/render-box/SKILL.md) | Core engine call flow, offline `skill_receipt`, inputs, outputs, errors |
| [`render-box-worlds`](skills/render-box-worlds/SKILL.md) | Versioned worlds, forks, recipes, warm sessions |
| [`render-box-world-tree`](skills/render-box-world-tree/SKILL.md) | Branching, comparing, merging and promoting multi-step worlds |
| [`render-box-planning`](skills/render-box-planning/SKILL.md) | Planning goals, selecting methods, judging drafts |
| [`render-box-blender`](skills/render-box-blender/SKILL.md) | Blender Cycles previews, frame renders and scripts |
| [`render-box-threejs`](skills/render-box-threejs/SKILL.md) | Deterministic three.js r147 shots and camera recipes |
| [`render-box-glsl`](skills/render-box-glsl/SKILL.md) | GLSL ES 3.00 fragment shaders on headless WebGL2 |
| [`render-box-manim`](skills/render-box-manim/SKILL.md) | Manim Community animated diagrams and inserts |
| [`render-box-audio`](skills/render-box-audio/SKILL.md) | Sound sheets, loudness, stems and mix verification |
| [`render-box-sound-synthesis`](skills/render-box-sound-synthesis/SKILL.md) | Csound, SuperCollider and MIDI sound synthesis |
| [`render-box-identity`](skills/render-box-identity/SKILL.md) | Consented face/voice replacement and dialogue cleanup |
| [`render-box-vision-measure`](skills/render-box-vision-measure/SKILL.md) | CPU vision measurement gates (DINOv2, MediaPipe, VMAF, OCR) |
| [`render-box-procedural`](skills/render-box-procedural/SKILL.md) | Seeded cross-renderer procedural terrain, scatter and textures |
| [`render-box-generators`](skills/render-box-generators/SKILL.md) | Choosing between generative passes and engine ops |
| [`render-box-knowledge`](skills/render-box-knowledge/SKILL.md) | Connecting the free zero-login Knowledge MCP (`https://superdirector.app/mcp/knowledge`) |

## Films

Each film is a script in [`examples/`](examples/README.md) that you can read, run and change. All third-party assets are credited in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

<table>
<tr>
<td width="33%" valign="top"><a href="examples/rain/README.md"><img src="docs/media/loop-rain.webp" width="100%" alt="A raindrop splashes on a rubber duck's head, then the duck floats as the gutter fills"></a><br><b>Rain</b><br>A rubber duck waits in a dry gutter for rain.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/rain-720.mp4">Watch</a> · <a href="examples/rain/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/chain-reaction/README.md"><img src="docs/media/loop-chain-reaction.webp" width="100%" alt="Dominoes fall in a curve across the counter, then two mice sit by two pieces of cheese"></a><br><b>The Chain Reaction</b><br>A mouse rolls a lime into eighty-five dominoes.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/chain-reaction-720.mp4">Watch</a> · <a href="examples/chain-reaction/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/the-iris/README.md"><img src="docs/media/loop-the-iris.webp" width="100%" alt="A camera's iris opens on a red balloon, which then floats beside the camera and its photo"></a><br><b>The Iris</b><br>An old camera wants somebody to look at it.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-iris-720.mp4">Watch</a> · <a href="examples/the-iris/README.md">Tutorial</a></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="examples/smoke-and-silk/README.md"><img src="docs/media/loop-smoke-and-silk.webp" width="100%" alt="A moth leaps from a candle's saucer towards the flame, slowed down"></a><br><b>Smoke and Silk</b><br>A moth leaps at a candle, slowed down forty times.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/smoke-and-silk-720.mp4">Watch</a> · <a href="examples/smoke-and-silk/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/courtyard-portal/README.md"><img src="docs/media/loop-courtyard-portal.webp" width="100%" alt="Paw prints in the snow, then a door open on summer with the stone cat sitting by a bowl"></a><br><b>A Door Opens in the Courtyard</b><br>A stone cat in winter sees summer.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/courtyard-portal-720.mp4">Watch</a> · <a href="examples/courtyard-portal/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/weather-in-a-jar/README.md"><img src="docs/media/loop-weather-in-a-jar.webp" width="100%" alt="A mouse walks to its dish while a small storm cloud rains into it"></a><br><b>Weather in a Jar</b><br>The only water in the house is a storm in a jar.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/weather-in-a-jar-720.mp4">Watch</a> · <a href="examples/weather-in-a-jar/README.md">Tutorial</a></td>
</tr>
</table>

[All films and how each one is built](docs/films.md)

## Documentation

| Page | What it covers |
| :-- | :-- |
| **[First render](docs/first-render.md)** | Installing the server, rendering a poster and checking its receipt |
| **[Connect an AI agent](docs/agents.md)** | Claude Code, Codex and other agents, the skills, and a first render as tool calls |
| **[Self-hosting](docs/self-hosting.md)** | Settings, sizing, a TLS proxy and how the server works |
| **[World render](docs/world-render.md)** | Pinned source worlds, recipes and reproducible renders |
| **[Films](docs/films.md)** | Every film, how it is built and how to change it |
| **[What's inside](docs/ml-models.md)** | Every tool and model, its licence and whether we have run it |
| **[How fast it runs](docs/gpu-benchmark.md)** | Hosted Render Box timed on five kinds of GPU and CPU, with cost per job |
| **[Release notes](docs/release-notes.md)** | What changed, newest first |

## License (Apache-2.0 vs GPL-3.0 boundary)

Render Box is licensed under the **[Apache License 2.0](LICENSE)**.

The files that run inside Blender import Blender's Python API (`bpy`), so they are licensed **GPL-3.0-or-later** and kept in a separate companion repository, **[render-box-blender](https://github.com/enlightenanimation/render-box-blender)**. This repository contains **zero GPL-3.0 Blender code**. `render setup --only blender`, the Docker build, and `python3 render/blender_files.py examples` fetch those files at a pinned commit and verify every file's SHA-256 against `render/blender_files.json`. Third-party tools keep their own licences, listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The Enlighten Animation mark at the top of this page is not covered by the Apache License (section 6).
