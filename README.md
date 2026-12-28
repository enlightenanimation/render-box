<!-- mcp-name: app.superdirector/render-box -->
<h1 align="center"><img src="docs/media/readme-hero.svg" width="100%" alt="Superdirector Render Box. Parallel rendering for AI agents."></h1>

<p align="center">
  <strong>Animate in Blender, check the frames, and cut with FFmpeg.</strong><br>
  Render Box is an open-source engine your AI can run locally over MCP, HTTP, or the command line.
</p>

<p align="center">
  <a href="#quick-start"><img src="docs/media/readme-local.svg" width="142" alt="Run locally"></a>&nbsp;
  <a href="#free-superdirector-knowledge-mcp"><img src="docs/media/readme-connect.svg" width="178" alt="Connect your AI"></a>
</p>

<p align="center">
<a href="#the-rooftop-interview"><img src="docs/media/readme-rooftop.webp" width="32%" alt="A presenter in a mustard sweater takes a seat on a rooftop at dusk"></a>
<a href="examples/rain/README.md"><img src="docs/media/rain-boots.webp" width="32%" alt="Rain, a 3D short in which yellow boots stop a rubber duck at a storm drain"></a>
<a href="https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/ukiyo-e-squall-720.mp4"><img src="docs/media/loop-ukiyo-e-squall.webp" width="32%" alt="Ukiyo-e Squall, an animated woodblock print of a boat in a storm beneath Mount Fuji"></a>
</p>

<p align="center"><a href="#the-rooftop-interview">Rooftop interview</a> &nbsp; · &nbsp; <a href="examples/rain/README.md">Blender short</a> &nbsp; · &nbsp; <a href="https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/ukiyo-e-squall-src.tar.gz">Woodblock source</a></p>

## Change one shot. Keep the rest.

*“Move the boots ten frames later.”*

In [Rain](examples/rain/README.md), yellow boots land just in time to save a duck from a storm drain. Move that moment from frame 400 to 410 and the duck slips through. The ending changes from two ducks to one.

<img src="docs/media/readme-timeline.svg" width="100%" alt="Shots 1–9 share 372 frames. Version 0 ends with two ducks. In version 1 the boots arrive ten frames later and the film ends with one duck.">

Change `boots` in [`world/params.json`](examples/rain/world/params.json). The [build script](examples/rain/build.py) keeps the first **372 frames**, renders shots 10–14 again, and rebuilds the soundtrack and final cut.

[Watch Rain](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/rain-720.mp4) · [Inspect the edit](examples/rain/README.md#the-version-1-edit)

<details>
<summary><strong>How versioned worlds work</strong></summary>

A world holds your project files and their history. Each render uses a world ID and a specific version. Two agents can branch from the same scene, work on different files, and merge their edits. You can still render the original version.

Use `if_version` to guard edits against a stale copy. If the world has moved, the engine returns `WORLD_MOVED`. Use `world_export` and `world_import` to move the project between servers as a `.rwb` bundle.

[World recipes](docs/world-render.md) · [Branching and merging](skills/render-box-worlds/SKILL.md) · [Several agents on one server](docs/several-agents-one-box.md)

</details>

## Simulate it, then film it

*“Pour the honey into the bowl.” “Bring the building down.” “Have the arm put the mug in the sink.”*

New in v0.2.8: 18 operations for things that fall, flow, bend and grip. Each one saves its numbers next to its motion, so your agent can check the result before it spends time on a render.

| Ask for | Operations |
| --- | --- |
| A structure that breaks and comes down, with volumes for its dust | `structure.collapse`, `volume.vdb` |
| Liquid, dough or grain that is poured, pressed or cut | `fluid.sph`, `softbody.mpm` |
| A robot arm that does a job, and a check that the job is done | `robot.place`, `robot.move`, `task.check`, `contact.drake` |
| A part or a frame under load, up to the first failure | `structure.frame`, `mesh.from_cad`, `fea.solve`, `fea.view` |
| A person who waves while walking, gestures with speech, and speaks | `motion.layer`, `motion.gesture`, `face.expression`, `audio.speak.cpu` |

They run on a CPU. Some need only the Python tools that `render setup` installs. Others need the full Docker image. [See what each one needs](docs/release-notes.md#what-each-new-operation-needs).

## Quick start

Your first render is a poster made with Typst. You need [uv](https://docs.astral.sh/uv/getting-started/installation/), Python 3.12 or newer, and a Bash-compatible shell. A CPU is enough. Local rendering works without a Superdirector account.

### 1. Start Render Box

```bash
uvx render-box-engine setup --only typst fonts
uvx render-box-engine serve
```

Approve the downloads and leave the server running. Once the tools, fonts, and inputs are on your machine, you can render offline.

### 2. Connect your agent

In a second terminal, load the local server key. Keep the key private.

```bash
export RENDER_KEY="$(uvx render-box-engine key)"
```

<details>
<summary><strong>Codex</strong></summary>

```bash
codex mcp add render --url http://127.0.0.1:8080/render/mcp \
  --bearer-token-env-var RENDER_KEY
```

Start Codex from this shell so it can read `RENDER_KEY`.

</details>

<details>
<summary><strong>Claude Code</strong></summary>

Run this in the project where you want to use Render Box.

```bash
claude mcp add --transport http render http://127.0.0.1:8080/render/mcp \
  --header "Authorization: Bearer $RENDER_KEY"
```

</details>

<details>
<summary><strong>Cursor and other MCP clients</strong></summary>

Use Streamable HTTP at `http://127.0.0.1:8080/render/mcp` with the header `Authorization: Bearer <key>`. [Agent setup guide](docs/agents.md#add-render-box-to-your-client)

</details>

### 3. Ask for a poster

> Use local Render Box to make a 16:9 poster that says “Hello from Render” in cream on navy. Read the local guide for `typst.compile`, render a PNG, and show it to me. Check the downloaded file’s SHA-256 against the receipt.

<details>
<summary><strong>Follow the tool calls</strong></summary>

1. Check that `typst.compile` is available with `ops_list`.
2. Search `docs_list` for `typst.compile`. Use `docs_get` to read the matching skill and save its `skill_receipt`.
3. Save the poster source with `world_create`. Pass the world ID, version, operation parameters, and receipt to `call_start`.
4. Use `call_wait` to check the result. Download the PNG and compare its byte count and SHA-256 with the output receipt.

[Render the poster with curl](docs/first-render.md#connect) · [Troubleshoot setup](docs/first-render.md#when-something-goes-wrong)

</details>

<details>
<summary><strong>Run from source or Docker</strong></summary>

Clone the repository for the example projects and the four local skills.

```bash
git clone https://github.com/enlightenanimation/render-box.git
cd render-box
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m render.cli setup --only typst fonts
python -m render.cli serve
```

On Windows with Git Bash, use `python` and activate with `. .venv/Scripts/activate`. In a second terminal with the environment active, use `export RENDER_KEY="$(python -m render.cli key)"`.

For a minimal MCP server, run these commands from the repository root.

```bash
docker build -t render-box-mcp .
docker run --rm --name render-box -p 127.0.0.1:8080:8080 -v render-data:/data render-box-mcp
```

Read its key in a second terminal with `export RENDER_KEY="$(docker exec render-box render key)"`. For the full image with rendering tools, see [Self-hosting](docs/self-hosting.md).

</details>

## Free Superdirector Knowledge MCP

One connection gives your AI **more than 190 production skills**. Ask it to plan a tracking shot, match the light between takes, or find a cut that fits your reference.

[Open Superdirector](https://superdirector.app/render), choose **Connect your AI**, and sign in with a verified account. The skills are free. Hosted rendering and generation are billed separately.

For a read-only connection, use this server address in an MCP client that supports OAuth.

```text
https://superdirector.app/mcp/knowledge
```

Sign in when prompted. Self-hosting needs no account; the hosted index does. This endpoint exposes `render_docs` for guides and `render_ops` for operation details. Use your local Render Box key only with your own server.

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

## Plan on Superdirector, render on your own machine

Your agent can plan with the Superdirector MCP and still run every job on your Render Box. Keep the `render`
connection above, and add Superdirector beside it: [open Superdirector](https://superdirector.app/render), choose
**Connect your AI**, and sign in. Then tell your agent once, in plain words: "Set my Render Box machine to
http://127.0.0.1:8080." It saves that address on your Superdirector workspace with `render_machine`. Only a workspace
owner or admin can change it.

From then on, Superdirector answers each render with the route, the receipts and the exact `call_start` to make, at
0 credits. Your agent sends that call to your own server over its `render` connection. Superdirector's servers never
connect to your machine, and your key stays in your MCP client. On a team server behind TLS, use its public address
(the `RENDER_PUBLIC_URL` your server prints), which must start with `https://`.

| Stays on your machine | Stays on Superdirector |
| --- | --- |
| Compute, tools and images | The Knowledge Index, routes and receipts |
| Worlds and their versions | Generation providers and their keys |
| Your server key | Films, which need Superdirector's verified final check |
| Outputs, unless you upload them | Your Superdirector files |

Your server says its version and what it can run in `/health` and `ops_list` (`engine`). Superdirector uses this to
mark any route step your machine cannot run yet. The results report is off by default, and your server sends nothing
by itself. With `RENDER_REPORT=on`, your agent may send Superdirector each call's operation, version, seconds, machine
type, and output sizes and hashes. It never sends files, links, parameters or keys.
See [Use it with the Superdirector MCP](docs/self-hosting.md#use-it-with-the-superdirector-mcp).

## Films

### The rooftop interview

*“Have her walk in from the right, sit down, then cut to a close-up.”*

Read each column from top to bottom. Render Box staged the walk in Blender, first in gray and then in sunset light. A video model used the gray pass to guide the presenter’s movements in the final take.

<p align="center">
<a href="https://github.com/enlightenanimation/render-box/blob/tutorial-footage-1/docs/previs-to-footage.md"><img src="docs/media/tut-previs-2.webp" width="100%" alt="Clay pass. A stand-in enters the rooftop, crosses to the chair and sits."></a><br>
<a href="https://github.com/enlightenanimation/render-box/blob/tutorial-footage-1/docs/previs-to-footage.md"><img src="docs/media/tut-previs-3.webp" width="100%" alt="Lighting pass. Long shadows fall across the set as the figure approaches the chair."></a><br>
<a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/previs-to-footage.mp4"><img src="docs/media/tut-previs-5.webp" width="100%" alt="Final take. The fictional presenter follows the same path against a city skyline."></a>
</p>

[Watch the interview](https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/talking-to-camera.mp4) · [Block the walk](https://github.com/enlightenanimation/render-box/blob/tutorial-footage-1/docs/previs-to-footage.md) · [Direct the close-up](https://github.com/enlightenanimation/render-box/blob/tutorial-footage-1/docs/talking-to-camera.md) · [Project files](examples/common/tutorials/README.md)

### Vertical shorts

*“Cut this down to 20 seconds. Trim the pauses and keep the captions clear of the controls.”*

<p align="center">
<img src="docs/media/readme-founder.webp" width="23%" alt="A founder points to his app on a laptop">
<img src="docs/media/readme-unboxing.webp" width="23%" alt="A woman opens a delivery on camera">
<img src="docs/media/readme-street.webp" width="23%" alt="A passerby answers a question about his morning routine">
<img src="docs/media/readme-trail.webp" width="23%" alt="A hiker records a trail diary in the fog">
</p>

Four openings for a Reel, from a founder demo to a trail diary. Superdirector generated these covers with fictional creators.

[Caption a vertical clip](examples/common/grid/social-short-with-captions/README.md) · [Plan an app demo](examples/common/grid/app-and-website-demo/README.md)

### Animation in code

<p align="center">
<a href="https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/chromatic-caustics-720.mp4"><img src="docs/media/loop-chromatic-caustics.webp" width="49%" alt="Chromatic Caustics. A glass knot bends light into bands of color."></a>
<a href="https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/pixel-harbor-night-720.mp4"><img src="docs/media/loop-pixel-harbor-night.webp" width="49%" alt="Pixel Harbor Night. A ferry crosses a moonlit pixel harbor."></a>
</p>

[Chromatic Caustics](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/chromatic-caustics-src.tar.gz) bends light with a GLSL shader. [Pixel Harbor Night](https://github.com/enlightenanimation/render-box/releases/download/showcase-v0.2.2/pixel-harbor-night-src.tar.gz) draws the ferry crossing in 96 frames with a fixed palette. [Browse the films and source files](https://github.com/enlightenanimation/render-box/releases/tag/showcase-v0.2.2)

### Blender shorts

<p align="center">
<a href="examples/the-iris/README.md"><img src="docs/media/the-iris.webp" width="32%" alt="The Iris. A red balloon framed by a camera iris"></a>
<a href="examples/one-day-of-tides/README.md"><img src="docs/media/one-day-of-tides.webp" width="32%" alt="One Day of Tides. A ship on the horizon sends a wake toward a stranded boat"></a>
<a href="examples/hover-rally/README.md"><img src="docs/media/hover-rally.webp" width="32%" alt="Hover Rally. Two toy hovercraft race up a sand dune"></a>
</p>

<details>
<summary><strong>Watch the films and recreate each edit</strong></summary>

| Project | Try a second cut | Film |
| --- | --- | --- |
| [The Iris](examples/the-iris/README.md) | Close the shutter 20 frames later and the balloon escapes the photograph. | [Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-iris-720.mp4) |
| [Smoke and Silk](examples/smoke-and-silk/README.md) | Change the slow motion from 40× to 12× and the moth reaches the flame. | [Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/smoke-and-silk-720.mp4) |
| [One Day of Tides](examples/one-day-of-tides/README.md) | Remove the ship and see whether the tide alone can lift a stranded boat. | [Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/one-day-of-tides-720.mp4) |
| [Hover Rally](examples/hover-rally/README.md) | Remove a single steering input and the blue racer finishes alone. | [Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/hover-rally-720.mp4) |
| [The Chain Reaction](examples/chain-reaction/README.md) | Rotate the ramp by 12° to send the lime down a different row of dominoes. | [Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/chain-reaction-720.mp4) |
| [Weather in a Jar](examples/weather-in-a-jar/README.md) | Turn the crack toward the window and the storm escapes into the garden. | [Watch](https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/weather-in-a-jar-720.mp4) |

For the Blender examples, run `python3 render/blender_files.py examples` from the repository root to fetch the pinned scene scripts. [All examples and build instructions](examples/README.md)

</details>

## Documentation

**Get started** &nbsp; [First render](docs/first-render.md) · [Connect an agent](docs/agents.md) · [API verbs](render/VERBS.json)

**Run your own server** &nbsp; [Self-hosting](docs/self-hosting.md) · [Tools and models](docs/ml-models.md) · [GPU benchmarks](docs/gpu-benchmark.md) · [Security](SECURITY.md)

**Project** &nbsp; [Release notes](docs/release-notes.md) · [PyPI](https://pypi.org/project/render-box-engine/) · [Glama](https://glama.ai/mcp/servers/enlightenanimation/render-box) · [Contributing](CONTRIBUTING.md)

## License

Render Box is licensed under [Apache 2.0](LICENSE). The Blender scripts that import `bpy` live in [render-box-blender](https://github.com/enlightenanimation/render-box-blender) under GPL-3.0-or-later. Render Box verifies each script against the [pinned SHA-256 hashes](render/blender_files.json).

[Third-party tools and assets](THIRD_PARTY_NOTICES.md) retain their own licenses. The Superdirector and Enlighten Animation marks are excluded from the Apache license.
