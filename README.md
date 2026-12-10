<div align="center">

<img src="docs/media/duck-mark.webp" width="160" alt="The rubber duck from Rain in a circle, with the gold Enlighten Animation mark on a small dark badge at its lower right">

# Render Box: bridge discrete LLMs to the continuous visual world

### Render Box is a render server you run yourself.

AI agents call it over HTTP or MCP to make video, images and documents with Blender, FFmpeg, Typst and a browser.<br>
**It ships an index that the agent reads to learn what the server can do.**<br>
**It keeps every scene's files in versioned worlds that can be shared, forked and moved between machines.**

[![License](https://img.shields.io/badge/license-Apache--2.0-111111)](LICENSE) [![Checks](https://github.com/enlightenanimation/render-box/actions/workflows/doors.yml/badge.svg)](https://github.com/enlightenanimation/render-box/actions/workflows/doors.yml)<br>
![Linux](https://img.shields.io/badge/Linux-FCC624?logo=linux&logoColor=black) ![macOS](https://img.shields.io/badge/macOS-000000?logo=apple&logoColor=white) ![Windows](https://img.shields.io/badge/Windows-0078D4?logo=windows&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

**[First render](docs/first-render.md)** &nbsp;·&nbsp; **[Agents](docs/agents.md)** &nbsp;·&nbsp; **[Self-hosting](docs/self-hosting.md)** &nbsp;·&nbsp; **[Films](docs/films.md)** &nbsp;·&nbsp; **[Release notes](docs/release-notes.md)**

<br>

<img src="docs/media/hero-quick-cut.webp" width="900" alt="About a second from eleven of the twelve films: a rubber duck in a filling gutter, dominoes falling, a camera's iris closing, a moth by a candle, a stone cat in a door open on summer, a mouse by a jar of rain, a toy hovercraft on a dune, a ship's wake lifting a rowing boat, a dandelion opening into a seed head, a rat on a station platform and a weathercock in the wind">

<sub>About one second from eleven of the twelve films below, in their order. <a href="#films">See the films</a></sub>

</div>

<br>

## Is Render Box for you?

Render Box gives an AI agent 95 operations and 54 skills. An operation does one job, such as rendering Blender
frames or compiling a Typst file. A skill is a written guide that tells the agent how to use the operations for one
kind of work. It also has two features that a collection of skills or a container of tools does not have:

- **An index.** Before it starts, the agent can read a short index of the guides, fetch any doc or skill from the
  server, and ask each operation which parameters it takes and whether this server can run it.
- **Versioned worlds.** A scene's files are kept in a named world with numbered versions. A render records the
  version it used, and each output comes back with its size and SHA-256. An edit names the version it was based on,
  and the server refuses it if someone else has changed the same file since then. A world can be forked without
  copying its files, and exported to another server as a single file.

Use it if you want one or more AI agents to make or edit images, films, sound or documents on your laptop or on your
own server. It does not generate video from a text prompt. It runs tools such as Blender and FFmpeg on the files and
code that you or your agent provide.

It is tested on Ubuntu 24.04, macOS and Windows with Python 3.12, and in Docker on Linux. It does not need a GPU.

## Quick start

**1 · Start the server.** Setup asks before each download and tells you the licence of what it fetches.

```bash
git clone https://github.com/enlightenanimation/render-box.git && cd render-box
python3 -m venv .venv && . .venv/bin/activate      # on Windows (Git Bash): . .venv/Scripts/activate
python -m pip install aiohttp
python -m render.cli setup --only typst fonts
python -m render.cli serve
```

**2 · Get a key for your agent.** In a second terminal, in the same folder:

```bash
export RENDER_KEY="$(python3 -m render.cli key)"
```

**3 · Ask for a render.** Open your agent in the repository folder and paste:

```text
Read docs/agents.md and docs/index/llms.txt.
Connect to Render Box at http://127.0.0.1:8080/render/mcp with the key in RENDER_KEY.
Make the poster from docs/first-render.md, and show me that its SHA-256 matches the receipt.
```

<sub>The [first-render page](docs/first-render.md) covers installing with Docker, pipx or uv, adding Blender
(`render setup --only blender`) and fixing common problems. It also makes the same poster by hand, without an
agent.</sub>

## Supported agents

Any agent that can use an MCP server over HTTP can use Render Box. Each MCP tool is one of the server's verbs, such
as `call_start` or `world_change`.

| Agent | How to add Render Box | What we tested |
| :-- | :-- | :-- |
| **Claude Code** | `claude mcp add --transport http render http://127.0.0.1:8080/render/mcp --header "Authorization: Bearer <key>"` | Connected, and it listed 31 tools (4 Dec 2026) |
| **Codex** | `codex mcp add render --url http://127.0.0.1:8080/render/mcp --bearer-token-env-var RENDER_KEY` | Added and listed. Codex has no health check. |
| **Cursor** and other MCP clients | Add a streamable HTTP server with the same URL and header | Not tested yet |
| **A script**, or an agent that runs commands | `render <noun> <verb>` on the command line, or plain HTTP | Every step of the first-render page over plain HTTP, on a Mac |

[Connect an AI agent](docs/agents.md) shows the commands we ran, the tools the agent gets and one complete call.

## How it fits together

The agent reads the index first. It then sends a call to the server over HTTP or MCP, with its key. The server loads
the files of the world version named in the call and gives the call to a free worker. The worker runs the tool and
writes the outputs and a receipt to a data folder on your disk. The agent gets back a signed link for each file.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/how-dark.webp">
  <img src="docs/media/how-light.webp" width="900" alt="How Render Box fits together: the agent reads the index of docs and 49 skills first, then sends a call with its key to Render Box over HTTP or MCP; a worker runs Blender, FFmpeg, Chromium, Typst, sound or a model and writes outputs and a receipt to the data folder; the agent gets a signed link for each file and checks its SHA-256">
</picture>

## What it does

### The index

A server started from a clone of this repository, as in the quick start, serves its own documentation. A server
installed from the Python package does not include the docs. `docs_list` returns the suggested reading
order for a new agent, the short index ([`docs/index/llms.txt`](docs/index/llms.txt)) and a list of every doc, skill
and worked example. `docs_get` returns one of them with its SHA-256. Any key can read the docs, and reading them is
not metered. `ops_list` returns each operation's parameters, limits and usage notes, and whether this server can run
it now. If it cannot, the row says what is missing and gives the setup command that adds it. See
[Connect an AI agent](docs/agents.md).

The docs also hold a knowledge graph of the methods, tools, file formats, models, papers and checks behind the work,
with typed links between them (what each requires, what it is an alternative to, what checks it). `docs_list` lists
its nodes when asked by kind (`node`) or by words, and each node is a page in [`docs/graph/`](docs/graph/).

<img src="docs/media/readme-map.webp" width="100%" alt="docs_list returns the reading order, the two index files and the guides about worlds; the blender.render row of ops_list gives its parameters and usage notes, says available false, and names the command to run: render setup --only blender">

### Versioned worlds

A scene's files are kept in a named world. Each change creates a new numbered version, and a version never changes
once it exists. A render names the version it uses (`call_start` with `world: {id, version}`), so it can be repeated
later from the same files. An edit names the version it was based on (`if_version`). If someone else has changed the
same file since that version, the server refuses the edit with `WORLD_MOVED`, and the agent reads the newer version
and tries again. Edits to other files are accepted. A fork starts a new world from any version without copying
files. Several agents can work in one world: `world_events` reports each new version and who is working in the
world, and `world_call` lets agents take turns on one open scene. See
[the worlds skill](skills/render-box-worlds/SKILL.md).

A world also branches like a code repository. `world_branch` starts a named branch without copying files,
`world_diff` compares two versions, `world_merge` merges file by file and leaves each conflict as a file to resolve,
and `world_promote` lands a finished branch. For many agents at once, `world_group_open` gives each its own branch
and budget, `world_wait` waits until they settle, and `world_compare` ranks their versions by their saved measure
reports. See [the merge skill](skills/render-box-merge/SKILL.md).

<img src="docs/media/readme-worlds.webp" width="100%" alt="agent-a makes a world at version 0 and changes poster.typ to make version 1; agent-b, still on version 0, changes the same file and is refused with WORLD_MOVED, and the head stays at 1; a fork of version 1 adds no file on disk">

### Sharing a world

`world_export` writes a world's versions to one file, a plain tar archive with the extension `.rwb`. Exporting the
same versions always produces the same file. Another server opens it with `world_import`, which creates a new world
with the same version numbers. Each imported version records the world and version it came from, and each file is
checked against its hash when a call loads it. A render of version 1 on the other server therefore reads exactly the
files that version 1 held on yours. Importing the same file a second time returns the world from the first import.

<img src="docs/media/readme-share.webp" width="100%" alt="Server A exports its world as one 6,144-byte file; server B imports it as a new world with versions 0 and 1, each naming its origin, and poster.typ has the same SHA-256 as on server A; importing the file again answers already: true">

<sub>Both pictures come from the server's own world code, run on one Mac, with two data folders standing in for two
servers.</sub>

### Films

Each film is a script in [`examples/`](examples/README.md) that you can read, run and change. Nothing in them was
filmed or made by a video-generation model. The sets are free 3D scans from Poly Haven, the animals are animated in
code, and the music is made from free samples. All sources are credited in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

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
<tr>
<td width="33%" valign="top"><a href="examples/hover-rally/README.md"><img src="docs/media/loop-hover-rally.webp" width="100%" alt="One toy hovercraft pushes another up a dune, then both stop between the finish flags"></a><br><b>Hover Rally</b><br>The winner turns back for the one that stalled.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/hover-rally-720.mp4">Watch</a> · <a href="examples/hover-rally/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/one-day-of-tides/README.md"><img src="docs/media/loop-one-day-of-tides.webp" width="100%" alt="A tall ship passes, and its wake reaches a stranded rowing boat and floats it"></a><br><b>One Day of Tides</b><br>A passing ship's wake floats a stranded boat.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/one-day-of-tides-720.mp4">Watch</a> · <a href="examples/one-day-of-tides/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/seed-world/README.md"><img src="docs/media/loop-seed-world.webp" width="100%" alt="A dandelion grows, flowers, turns into a seed head and lets its seeds go"></a><br><b>A World from a Seed</b><br>A gust puts a seed down where it can grow.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/seed-world-720.mp4">Watch</a> · <a href="examples/seed-world/README.md">Tutorial</a></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="examples/the-last-train/README.md"><img src="docs/media/hero-the-last-train.webp" width="100%" alt="A rat runs along a platform as a train pulls in, then jumps through its open doors"></a><br><b>The Last Train</b><br>A rat waits where the doors always stop.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-last-train-720.mp4">Watch</a> · <a href="examples/the-last-train/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/storm-front/README.md"><img src="docs/media/loop-storm-front.webp" width="100%" alt="Grass whips around a barn, lightning flashes, and the weathercock on the roof swings free"></a><br><b>Storm Front</b><br>A gust breaks a rusted weathercock free.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/storm-front-720.mp4">Watch</a> · <a href="examples/storm-front/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/the-last-train-nyc/README.md"><img src="docs/media/loop-the-last-train-nyc.webp" width="100%" alt="From inside the train, a young rat leaps through the open doors and runs past the porter's rubber boots"></a><br><b>The Last Train, New York</b><br>Three rats and a night porter, and one last train.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-last-train-nyc-720.mp4">Watch</a> · <a href="examples/the-last-train-nyc/README.md">Tutorial</a></td>
</tr>
</table>

[All films and how each one is built](docs/films.md)

### Pre-vis and real-person workflow

Unlike the twelve films above, these workflows pair Render Box (3D blocking, clay previs, lighting, audio, captions and frame-by-frame measurement) with an outside video model (the tutorials used MiniMax H3) for the one thing the box does not do: make a still picture move. The woman in these tutorials is invented — nobody real; using a real person's face or voice requires documented consent (see the [identity skill](skills/render-box-identity/SKILL.md)).

**Stage by stage** — one rooftop shot (frames 1, 72 and 144):

1. **3D outline** (`blender.preview`)<br><img src="docs/media/tut-previs-2.webp" width="960" alt="Clay previs, frames 1, 72 and 144">
2. **Lit in Blender** (`blender.render`)<br><img src="docs/media/tut-previs-3.webp" width="960" alt="Route A, frames 1, 72 and 144">
3. **Footage** (MiniMax H3, driven by the clay clip)<br><img src="docs/media/tut-previs-5.webp" width="960" alt="Route B: first, middle and last frames">

<table>
<tr>
<td width="33%" valign="top"><a href="docs/previs-to-footage.md"><img src="docs/media/tut-previs-loop.webp" width="100%" alt="Six seconds of four small pictures (grey clay previs, route A in Blender colour, route C, route B), then route B full frame: a woman in a mustard sweater walks across a dusk rooftop to a wooden chair and sits"></a><br><b>3D previs to footage</b><br>A shot blocked on a 3D roof, made into footage three ways and measured against the plan.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/previs-to-footage.mp4">Watch</a> · <a href="docs/previs-to-footage.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="docs/talking-to-camera.md"><img src="docs/media/tut-talking-loop.webp" width="100%" alt="A woman with short dark curly hair in a mustard sweater sits on a dusk rooftop and speaks to the camera; white captions in the lower third"></a><br><b>A person talking to the camera</b><br>Written words to a voice, to a face that says them, to captions.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/talking-to-camera.mp4">Watch</a> · <a href="docs/talking-to-camera.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="docs/performance-footage.md"><img src="docs/media/tut-performance-loop.webp" width="100%" alt="Three 6-second parts on a dusk rooftop: a grey jointed figure steps out and sweeps its right arm overhead; a woman in a mustard sweater does the same on the same beat; then the same woman from words alone, her reach coming late"></a><br><b>A person moving with the whole body</b><br>A dance step keyed on a clay figure in Blender, given to a video model so she moves on your timing.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-footage-1/performance.mp4">Watch</a> · <a href="docs/performance-footage.md">Tutorial</a></td>
</tr>
</table>

[Several agents, one box](docs/several-agents-one-box.md) — how three agents ran these three tutorials at once on one box.

### Blender

`blender.preview` and `blender.render` take a `.blend` file, a Python script or both, and render frames with Cycles.
A range of more than 24 frames is split across machines. `render setup --only blender` downloads Blender 5.3 and the
server's Blender scripts and checks each file's SHA-256. On a Mac on 4 December 2026, Blender's default cube rendered
at 640×360 with 16 samples in 10.6 seconds. See [the Blender skill](skills/render-box-blender/SKILL.md).

<img src="docs/media/storm-front.webp" width="640" alt="Close on the copper weathercock: the rust gives and it swings round into the storm">

### Video and audio

FFmpeg cuts, joins and encodes video and audio. The Docker image adds SuperCollider, Csound and FluidSynth for making
sound, and whisper.cpp for transcribing speech. An agent cannot listen to audio, so the
[sound skill](skills/render-box-audio/SKILL.md) draws a film's soundtrack as an image that the agent can read. Below
is the sheet for The Chain Reaction. It shows the music stopping where the last block rocks.

<img src="docs/media/sound-sheet.webp" width="100%" alt="The sound sheet of The Chain Reaction: cuts, beats, events, loudness and spectrum">

### Pages and documents

Typst makes posters and PDFs. Chromium renders a web page to an image, a PDF or a video. The Docker image also
includes Manim, three.js and Godot for animated diagrams and 3D scenes. The poster below comes from the
[first render](docs/first-render.md), which compiles one Typst file to a PNG. See
[the pages skill](skills/render-box-pages/SKILL.md).

<img src="docs/media/first-render-poster.webp" width="420" alt="The first-render poster: a cream headline, Hello from Render, on a dark blue page">

### Vision models

The Docker image includes SAM 2.1, Grounding DINO and Depth Anything, which run on a CPU. Given a text prompt such as
“rubber duck”, they produce a matte of that object for every frame, and a depth map. Each model is pinned to a version
and listed with its licence, and none of the licences forbids commercial use. See
[the models and the results of our test runs](docs/ml-models.md).

<img src="docs/media/rain-cut.webp" width="100%" alt="A frame of Rain, the duck cut out, and its depth">

### The studio kit

The studio skills make a film in stages, from the premise and script through storyboards, shots, editing, score and
mix to the colour grade. A model produces each stage and a gate checks it, first with measured numbers and then with
votes from models of at least three families. When a stage fails its gate, only that stage runs again. Start with
the [studio skill](skills/render-box-studio/SKILL.md).

```text
brief → premise → story bible → script → theme and tempo → shot cards → look
→ boards → animatic → previs → assets → lighting → anchors → voice
→ animation → shots → edit → score → mix → grade and deliver
```

## Documentation

| Page | What it covers |
| :-- | :-- |
| **[First render](docs/first-render.md)** | Installing the server, rendering a poster and checking its receipt |
| **[Connect an AI agent](docs/agents.md)** | Claude Code, Codex and other agents, the skills, and a first render as tool calls |
| **[Self-hosting](docs/self-hosting.md)** | Settings, sizing, a TLS proxy and how the server works |
| **[Films](docs/films.md)** | Every film, how it is built and how to change it |
| **[3D previs to footage](docs/previs-to-footage.md)** | A shot blocked on a 3D roof, made into footage three ways and measured against the plan |
| **[A person talking to the camera](docs/talking-to-camera.md)** | Written words to a voice, to a face that says them, to captions |
| **[A person moving with the whole body](docs/performance-footage.md)** | A dance step keyed on a clay figure in Blender, given to a video model so she moves on your timing |
| **[Several agents, one box](docs/several-agents-one-box.md)** | How three agents made those three tutorials at once on one box: what worked, what broke, time and cost |
| **[What's inside](docs/ml-models.md)** | Every tool and model, its licence and whether we have run it |
| **[How fast it runs](docs/gpu-benchmark.md)** | The hosted Render Box timed on five kinds of GPU and on a CPU machine, with the cost of each job |
| **[The index for agents](docs/index/llms.txt)** | A short page listing the docs in the order an agent needs them |
| **[Verified methods](docs/methods-audio-video.md)** | 85 meaning-checked, permissively licensed methods across ten topical pages: [audio & video](docs/methods-audio-video.md), [color & image](docs/methods-color-image.md), [3D & camera](docs/methods-3d-camera.md), [typography & layout](docs/methods-typography-layout.md), [animation & motion](docs/methods-animation-motion.md), [geometry & meshes](docs/methods-geometry-mesh.md), [lighting & shading](docs/methods-lighting-shading.md), [compositing & depth](docs/methods-compositing-vfx.md), [simulation & physics](docs/methods-simulation-physics.md), and [pipeline & packaging](docs/methods-pipeline-packaging.md) |
| **[Release notes](docs/release-notes.md)** | What changed, newest first |

## Security and limits

Every route under `/render/` requires a key. A key can only reach the calls, files and worlds of its own tenant.
Workers receive signed links that expire; they never receive a key. Render outputs are kept for 24 hours, and worlds
are kept until you delete them.

A server is meant for one team whose members trust each other. Tenants keep work apart for convenience, and should
not be relied on to isolate untrusted users. Some operations, including directed voices, lip sync, grade matching,
relighting, upscaling and motion smoothing, are only available on the hosted Superdirector Cloud Render Box, which is
a separate service. Using a real person's face or voice requires that person's documented consent; read the
[identity skill](skills/render-box-identity/SKILL.md) first. Full details are in
[Self-hosting](docs/self-hosting.md#what-it-protects-and-what-it-does-not).

## Community

Report bugs and mistakes in the docs by [opening an issue](https://github.com/enlightenanimation/render-box/issues).
New operations, skills and films are welcome; [CONTRIBUTING.md](CONTRIBUTING.md) explains how to contribute and what
evidence a change needs.

## License

Render Box is licensed under the [Apache License 2.0](LICENSE). The files that run inside Blender use Blender's Python
API, so they are licensed GPL-3.0-or-later and kept in a separate repository,
[render-box-blender](https://github.com/enlightenanimation/render-box-blender). This repository contains none of
them. `render setup --only blender`, the Docker build and `python3 render/blender_files.py examples` download them at
a pinned commit and check each file's SHA-256. The third-party tools keep their own licences, which are listed in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The Enlighten Animation mark at the top of this page is not covered by the Apache License: as its section 6 says,
the licence gives no permission to use trade names or marks.
