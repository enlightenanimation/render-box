<!-- mcp-name: app.superdirector/render-box -->
<div align="center">

<img src="docs/media/duck-mark.webp" width="84" alt="Render Box rubber duck">

# Render Box

**An open-source render engine for AI agents**

Direct a camera in Blender, animate a shader, or cut a film with FFmpeg.<br>
Your agent can preview a shot, change one detail, and keep both versions.

[**Run locally**](#quick-start) &nbsp; · &nbsp; [**Connect with Superdirector**](https://superdirector.app/render) &nbsp; · &nbsp; [**Explore the films**](#films)

<a href="examples/rain/README.md"><img src="docs/media/rain-boots.webp" width="32%" alt="Rain, a 3D short in which yellow boots stop a rubber duck at a storm drain"></a>
<a href="https://github.com/enlightenanimation/render-box/releases/tag/showcase-v0.2.2"><img src="docs/media/loop-chromatic-caustics.webp" width="32%" alt="Chromatic Caustics, a GLSL shader that casts colored light through a twisting glass knot"></a>
<a href="https://github.com/enlightenanimation/render-box/releases/tag/showcase-v0.2.2"><img src="docs/media/loop-pixel-harbor-night.webp" width="32%" alt="Pixel Harbor Night, a pixel animation of a ferry crossing a moonlit harbor"></a>

<sub><a href="examples/rain/README.md">Rain</a> · Blender &nbsp;&nbsp; / &nbsp;&nbsp; <a href="https://github.com/enlightenanimation/render-box/releases/tag/showcase-v0.2.2">Chromatic Caustics</a> · GLSL &nbsp;&nbsp; / &nbsp;&nbsp; <a href="https://github.com/enlightenanimation/render-box/releases/tag/showcase-v0.2.2">Pixel Harbor Night</a> · Pixel art</sub>

</div>

## Quick start

Render Box runs on your machine over MCP, HTTP, or the command line. You can use the [Apache 2.0](LICENSE) engine without a Superdirector account. A free verified account adds [188 production skills](#free-superdirector-knowledge-mcp).

### 1. Start the engine

The first project is a poster made with Typst. A CPU is enough. Use [uv](https://docs.astral.sh/uv/getting-started/installation/) with Python 3.12 or newer in a Bash-compatible shell.

```bash
uvx render-box-engine setup --only typst fonts
uvx render-box-engine serve
```

Approve the downloads and leave the server running. Once the tools, fonts, and inputs are on your machine, you can render offline.

### 2. Connect your agent

In a second terminal, load the local server key, then choose your client. Keep this key private.

```bash
export RENDER_KEY="$(uvx render-box-engine key)"
```

**Codex** · Add the server, then start Codex from this shell so it can read `RENDER_KEY`.

```bash
codex mcp add render --url http://127.0.0.1:8080/render/mcp --bearer-token-env-var RENDER_KEY
```

**Claude Code** · Run this in the project where you want to use Render Box.

```bash
claude mcp add --transport http render http://127.0.0.1:8080/render/mcp --header "Authorization: Bearer $RENDER_KEY"
```

**Cursor and other MCP clients** · Use Streamable HTTP at `http://127.0.0.1:8080/render/mcp` with the header `Authorization: Bearer <key>`. [Agent setup guide](docs/agents.md#add-render-box-to-your-client)

### 3. Ask for your first render

> Use the local Render Box server to make a 16:9 poster that says “Hello from Render” in cream on navy. Read the local guide for `typst.compile`, render a PNG, and show it to me. Check the downloaded file's SHA-256 against the render receipt.

<details>
<summary>What happens during a render?</summary>

The agent finds the operation with `ops_list`, reads its skill with `docs_list` and `docs_get`, then passes the returned `skill_receipt` to `call_start`. When `call_wait` reports success, you get a download link, byte count, and checksum.

</details>

[Follow the tool calls](docs/agents.md#a-first-render-as-tool-calls) · [Make the same poster with curl](docs/first-render.md#connect) · [Troubleshoot setup](docs/first-render.md#when-something-goes-wrong)

<details>
<summary><strong>Run from source or Docker</strong></summary>

Clone the repository for the example projects and the four local skills.

```bash
git clone https://github.com/enlightenanimation/render-box.git
cd render-box
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
render setup --only typst fonts
render serve
```

On Windows with Git Bash, use `python` and activate with `. .venv/Scripts/activate`. In a second terminal with the environment active, use `export RENDER_KEY="$(render key)"`.

For a minimal MCP server, run these commands from the repository root.

```bash
docker build -t render-box-mcp .
docker run --rm --name render-box -p 127.0.0.1:8080:8080 -v render-data:/data render-box-mcp
```

Read its key in a second terminal with `export RENDER_KEY="$(docker exec render-box render key)"`. For the full image with rendering tools, see [Self-hosting](docs/self-hosting.md).

</details>

## Versioned worlds

> “Move the boots ten frames later. Keep the first nine shots exactly as they are.”

In [Rain](examples/rain/README.md), a rubber duck is drifting toward a drain. Yellow boots land at frame 400 and save it. Change one number in [`world/params.json`](examples/rain/world/params.json) and the boots arrive too late.

```diff
- "boots": 400
+ "boots": 410
```

The [example driver](examples/rain/build.py) reuses the first **372 frames**, redraws shots 10–14, and rebuilds the soundtrack and final cut. [Watch the film](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/rain-720.mp4) · [Inspect the edit](examples/rain/README.md#the-version-1-edit)

A **world** holds the source files for a project and their history. A render pins a world ID and version. Two agents can branch from the same scene, work on different files, and merge their changes. The original version stays available.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/media/world-tree-dark.svg">
    <img src="docs/media/world-tree.svg" width="390" alt="Terrain and animation branch from the same scene, then merge for the final render">
  </picture>
</p>

Use `if_version` to guard edits against a stale copy. If the world has moved, the engine returns `WORLD_MOVED`. Use `world_export` and `world_import` to move a project between servers as a `.rwb` bundle.

[World recipes](docs/world-render.md) · [Branching and merging](skills/render-box-worlds/SKILL.md) · [Several agents on one server](docs/several-agents-one-box.md)

## Free Superdirector Knowledge MCP

Ask your agent to plan a tracking shot, match the light between takes, or edit a sequence to a reference. One connection gives it access to **188 production skills** without installing each one.

[Open Superdirector](https://superdirector.app/render), choose **Connect your AI**, and sign in with a verified account. Knowledge access is free. Hosted rendering and generation have separate costs.

For a read-only connection, use this server address in an MCP client that supports OAuth.

```text
https://superdirector.app/mcp/knowledge
```

Sign in when prompted. This endpoint exposes `render_docs` for guides and `render_ops` for operation details. Use your local Render Box key only with your own server.

<details>
<summary><strong>Local skills, offline use, and privacy</strong></summary>

The package includes a built-in guide for local calls. The repository also includes four skills.

| Skill | What your agent learns |
| --- | --- |
| [Render Box](skills/render-box/SKILL.md) | Inspect operations, run a job, and check its outputs |
| [Worlds](skills/render-box-worlds/SKILL.md) | Save versions, compare renders, and merge branches |
| [Planning](skills/render-box-planning/SKILL.md) | Plan a project and choose the right tools |
| [Knowledge](skills/render-box-knowledge/SKILL.md) | Configure an optional guide server |

Install the repository skills in a compatible agent with `npx skills add enlightenanimation/render-box`.

Render Box advertises the Knowledge MCP address to your agent. The engine does not send your project files, renders, or local keys to it. When your agent searches the hosted index, the service receives the search terms and guide paths. It rate-limits by IP, counts connections and calls using a daily IP hash, and briefly samples search terms in memory with links, emails, and keys removed.

Set `RENDER_KNOWLEDGE_MCP_URL` to your own guide server or set it to `off` before launching Render Box to hide the suggestion. For local-only use, also disconnect any hosted MCP server configured in your agent.

</details>

## Films

These six projects each include a build script and a change you can make to the story. Select a scene to open its tutorial.

<table>
<tr>
<td width="33%" valign="top"><a href="examples/the-iris/README.md"><img src="docs/media/the-iris.webp" width="100%" alt="A red balloon framed by a camera iris"></a><br><b>The Iris</b><br>Close the shutter 20 frames later and the balloon escapes the photograph.<br><a href="examples/the-iris/README.md">Tutorial</a> · <a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-iris-720.mp4">Film</a></td>
<td width="33%" valign="top"><a href="examples/smoke-and-silk/README.md"><img src="docs/media/smoke-and-silk.webp" width="100%" alt="A moth approaches a candle in slow motion"></a><br><b>Smoke and Silk</b><br>Change the slow motion from 40× to 12× and the moth reaches the flame.<br><a href="examples/smoke-and-silk/README.md">Tutorial</a> · <a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/smoke-and-silk-720.mp4">Film</a></td>
<td width="33%" valign="top"><a href="examples/one-day-of-tides/README.md"><img src="docs/media/one-day-of-tides.webp" width="100%" alt="A ship on the horizon sends a wake toward a stranded boat"></a><br><b>One Day of Tides</b><br>Remove the ship and see whether the tide alone can lift a stranded boat.<br><a href="examples/one-day-of-tides/README.md">Tutorial</a> · <a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/one-day-of-tides-720.mp4">Film</a></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="examples/hover-rally/README.md"><img src="docs/media/hover-rally.webp" width="100%" alt="Two toy hovercraft race up a sand dune"></a><br><b>Hover Rally</b><br>Remove a single steering input and the blue racer finishes alone.<br><a href="examples/hover-rally/README.md">Tutorial</a> · <a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/hover-rally-720.mp4">Film</a></td>
<td width="33%" valign="top"><a href="examples/chain-reaction/README.md"><img src="docs/media/chain-reaction.webp" width="100%" alt="A mouse watches a lime roll toward a row of dominoes"></a><br><b>The Chain Reaction</b><br>Rotate the ramp by 12° to send the lime down a different row of dominoes.<br><a href="examples/chain-reaction/README.md">Tutorial</a> · <a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/chain-reaction-720.mp4">Film</a></td>
<td width="33%" valign="top"><a href="examples/weather-in-a-jar/README.md"><img src="docs/media/weather-in-a-jar.webp" width="100%" alt="A mouse waits beside a jar containing a tiny rainstorm"></a><br><b>Weather in a Jar</b><br>Turn the crack toward the window and the storm escapes into the garden.<br><a href="examples/weather-in-a-jar/README.md">Tutorial</a> · <a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/weather-in-a-jar-720.mp4">Film</a></td>
</tr>
</table>

For the Blender examples, run `python3 render/blender_files.py examples` from the repository root to fetch the pinned scene scripts. [All examples and build instructions](examples/README.md)

## Documentation

| I want to… | Guide |
| --- | --- |
| Render my first PNG and verify it | [First render](docs/first-render.md) |
| Connect an MCP client or use the HTTP API | [Agents](docs/agents.md) · [API verbs](render/VERBS.json) |
| Run a server on Linux, macOS, Windows, or Docker | [Self-hosting](docs/self-hosting.md) · [Security](SECURITY.md) |
| Choose a tool or size a machine | [Tools and models](docs/ml-models.md) · [Historical GPU benchmarks](docs/gpu-benchmark.md) |
| Check a release or contribute | [Release notes](docs/release-notes.md) · [PyPI](https://pypi.org/project/render-box-engine/) · [Glama](https://glama.ai/mcp/servers/enlightenanimation/render-box) · [Contributing](CONTRIBUTING.md) |

## License

Render Box is licensed under [Apache 2.0](LICENSE). The Blender scripts that import `bpy` live in [render-box-blender](https://github.com/enlightenanimation/render-box-blender) under GPL-3.0-or-later. Render Box verifies each script against the [pinned SHA-256 hashes](render/blender_files.json).

[Third-party tools and assets](THIRD_PARTY_NOTICES.md) retain their own licenses. The Enlighten Animation mark is excluded from the Apache license.
