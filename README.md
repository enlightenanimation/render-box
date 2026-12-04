<div align="center">

<img src="docs/media/mark.webp" width="112" alt="The rubber duck from Rain, in a circle">

# Superdirector Render Box

### A render engine for AI agents, with a map to read first and a memory of every version.

**Your agent reads the map before it acts, so it does not guess.**<br>
**A scene's files live in a versioned world that agents share; a clash is refused, not overwritten.**<br>
**A world travels as one file and opens on another engine with the same versions.**<br>
It runs Blender, FFmpeg, Typst and a browser on your own machine. Eleven short films show what it makes.

[![License](https://img.shields.io/badge/license-Apache--2.0-111111)](LICENSE) [![Checks](https://github.com/enlightenanimation/render-box/actions/workflows/doors.yml/badge.svg)](https://github.com/enlightenanimation/render-box/actions/workflows/doors.yml)<br>
![Linux](https://img.shields.io/badge/Linux-FCC624?logo=linux&logoColor=black) ![macOS](https://img.shields.io/badge/macOS-000000?logo=apple&logoColor=white) ![Windows](https://img.shields.io/badge/Windows-0078D4?logo=windows&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

**[First render](docs/first-render.md)** &nbsp;·&nbsp; **[Agents](docs/agents.md)** &nbsp;·&nbsp; **[Self-hosting](docs/self-hosting.md)** &nbsp;·&nbsp; **[Films](docs/films.md)** &nbsp;·&nbsp; **[Release notes](docs/release-notes.md)**

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/hero-dark.webp">
  <img src="docs/media/hero-light.webp" width="900" alt="Stills from the eleven films: a rubber duck in the rain, mice and dominoes, a red balloon and an old camera, a moth at a candle, a stone cat at an open door, a storm in a jar, two toy hovercraft, a rowing boat, a dandelion, a rat at a train door, a weathercock in lightning">
</picture>

</div>

<br>

## Is Render Box for you?

A skills collection tells an agent how to use a tool. A container gives it the tools. Render Box has both, 49 skills
and 43 operations behind one door, and adds the map and the memory of what was made:

- **The map.** Before it acts, the agent reads a short index of every guide, lists and fetches the docs and skills
  through the engine, and asks each operation what it needs and whether this engine can run it now.
- **The memory.** A scene's files live in a named world with a version history. A render names the exact version it
  used, and every output comes back with its size and SHA-256. An edit names the version it was made from, and
  one that would overwrite someone's newer change is refused. Worlds fork without copying, and travel to another
  engine as one file.

It is for you if you want an agent, or several, to make or change pictures, films, sound or documents with real
tools, on your laptop or your own server. It is not a text-to-video generator: it runs real tools on the code and
files you give it.

Tested on Ubuntu 24.04, macOS and Windows with Python 3.12, and in Docker on Linux. It needs no GPU.

## Quick start

**1 · Start the engine.** It asks before each download and names its licence.

```bash
git clone https://github.com/enlightenanimation/render-box.git && cd render-box
python3 -m venv .venv && . .venv/bin/activate      # on Windows (Git Bash): . .venv/Scripts/activate
python -m pip install aiohttp
python -m render.cli setup --only typst fonts
python -m render.cli serve
```

**2 · Give your agent the key.** In a second terminal, in the same folder:

```bash
export RENDER_KEY="$(python3 -m render.cli key)"
```

**3 · Ask for a render.** Open your agent in the repository and paste:

```text
Read docs/agents.md and docs/index/llms.txt.
Connect to Render Box at http://127.0.0.1:8080/render/mcp with the key in RENDER_KEY.
Make the poster from docs/first-render.md, and show me that its SHA-256 matches the receipt.
```

<sub>Docker, pipx and uv, Blender (`render setup --only blender`), and what to do when something goes wrong are on
the [first-render page](docs/first-render.md), which also makes the same poster by hand.</sub>

## Supported agents

Any agent that speaks MCP over HTTP can drive it. Each tool is one engine verb.

| Agent | How to add Render Box | Checked |
| :-- | :-- | :-- |
| **Claude Code** | `claude mcp add --transport http render http://127.0.0.1:8080/render/mcp --header "Authorization: Bearer <key>"` | Connected, 31 tools (4 Dec 2026) |
| **Codex** | `codex mcp add render --url http://127.0.0.1:8080/render/mcp --bearer-token-env-var RENDER_KEY` | Added and listed; Codex has no health check |
| **Cursor** and other MCP clients | A streamable HTTP server with the same URL and header | Not tried by us yet |
| **A script**, or an agent that runs commands | `render <noun> <verb>` on the command line, or plain HTTP | Plain HTTP: every block of the first-render page, on a Mac |

[Connect an AI agent](docs/agents.md) shows each command as it ran, the tools your agent receives and one finished call.

## How it fits together

Your agent reads the map, then sends a call through one door with its key. The engine loads the files of the world
version a call names and hands it to a free worker, which runs the tool and writes the outputs and a receipt to one
data folder on your disk.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/how-dark.webp">
  <img src="docs/media/how-light.webp" width="900" alt="How Render Box fits together: your agent reads the map, the docs and 49 skills, and sends a call with its key to Render Box, one door over HTTP and MCP; a worker runs Blender, FFmpeg, Chromium, Typst, sound or a model, and writes outputs and a receipt to the data folder; the agent gets a signed link per file and checks its SHA-256">
</picture>

## What it does

### The map your agent reads first

An engine started from a checkout, as in the Quick start, serves its own guides. `docs_list` answers the reading
order for a new agent, the short map ([`docs/index/llms.txt`](docs/index/llms.txt)) and every doc, skill and worked
example; `docs_get` fetches one, with its SHA-256. Any key may read them, and nothing is metered. `ops_list` gives
each operation's parameters, limits and guidance, and says whether this engine can run it now; when it cannot, it
says why and the command that fixes it. [Connect an AI agent](docs/agents.md)

<img src="docs/media/readme-map.webp" width="100%" alt="docs_list answers the reading order, the two index files and the guides about worlds; ops_list's row for blender.render gives its parameters and guidance, says available false, and names the fix: render setup --only blender">

### World states: a memory of every version

A scene's files live in a named world. Each change makes a new numbered version, and a version never changes after. A
render names the version it used (`call_start` with `world: {id, version}`), so it can be made again from the same
files, whatever changed later. An edit names the version it was made from (`if_version`); if someone has changed
the same file since, it is refused with `WORLD_MOVED`, and the agent reads the new version and tries again. Edits to
other files go through. A fork starts a new world from any version
without copying a file. Several agents can work on one world: `world_events` shows each new version and who is on
it, and `world_call` lets them take turns on one open scene. [The worlds skill](skills/render-box-worlds/SKILL.md)

<img src="docs/media/readme-worlds.webp" width="100%" alt="agent-a makes a world at version 0 and changes poster.typ to make version 1; agent-b, still on version 0, changes the same file and is refused WORLD_MOVED, and the head stays 1; a fork of version 1 adds no file on disk">

### Sharing a world

A world travels as one file. `world_export` packs its versions into a plain tar (`.rwb`), and the same versions
always make the same file. Hand it to someone, and their engine opens it with `world_import`: a new world with the
same version numbers, each naming where it came from, and every file checked against its hash when a call loads it.
So a render of version 1 there reads exactly the files version 1 held here. The same file imported twice gives the
same world.

<img src="docs/media/readme-share.webp" width="100%" alt="Engine A exports its world as one 6,144-byte file; engine B imports it as a new world with versions 0 and 1, each naming its origin, poster.typ with the same SHA-256 as at engine A; importing the file again answers already: true">

<sub>Both pictures: two data folders on one Mac as two engines, run through the engine's own world code.</sub>

### Films made from code

Each film is a script in [`examples/`](examples/README.md) to read, run and change with one edit. Nothing was filmed
or generated: the sets are Poly Haven's free scans, the animals move by code, and the music is free samples,
[credited here](THIRD_PARTY_NOTICES.md).

<table>
<tr>
<td width="33%" valign="top"><a href="examples/rain/README.md"><img src="docs/media/still-rain.webp" width="100%" alt="A raindrop crowns a rubber duck"></a><br><b>Rain</b><br>A rubber duck waits in a dry gutter for rain.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/rain-720.mp4">Watch</a> · <a href="examples/rain/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/chain-reaction/README.md"><img src="docs/media/still-chain-reaction.webp" width="100%" alt="Two mice share the cheese by fallen dominoes"></a><br><b>The Chain Reaction</b><br>A mouse rolls a lime into eighty-five dominoes.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/chain-reaction-720.mp4">Watch</a> · <a href="examples/chain-reaction/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/the-iris/README.md"><img src="docs/media/still-the-iris.webp" width="100%" alt="A red balloon, an old camera and its photo"></a><br><b>The Iris</b><br>An old camera wants somebody to look at it.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-iris-720.mp4">Watch</a> · <a href="examples/the-iris/README.md">Tutorial</a></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="examples/smoke-and-silk/README.md"><img src="docs/media/still-smoke-and-silk.webp" width="100%" alt="A moth flies at a candle as silk comes in"></a><br><b>Smoke and Silk</b><br>A moth leaps for a candle, forty times slowed.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/smoke-and-silk-720.mp4">Watch</a> · <a href="examples/smoke-and-silk/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/courtyard-portal/README.md"><img src="docs/media/still-courtyard-portal.webp" width="100%" alt="A stone cat looks through a door at summer"></a><br><b>A Door Opens in the Courtyard</b><br>A stone cat in winter sees summer.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/courtyard-portal-720.mp4">Watch</a> · <a href="examples/courtyard-portal/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/weather-in-a-jar/README.md"><img src="docs/media/still-weather-in-a-jar.webp" width="100%" alt="A small storm rains into a mouse's dish"></a><br><b>Weather in a Jar</b><br>The only water in the house is a storm in a jar.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/weather-in-a-jar-720.mp4">Watch</a> · <a href="examples/weather-in-a-jar/README.md">Tutorial</a></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="examples/hover-rally/README.md"><img src="docs/media/still-hover-rally.webp" width="100%" alt="One toy hovercraft pushes another up a dune"></a><br><b>Hover Rally</b><br>The winner turns back for the one that stalled.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/hover-rally-720.mp4">Watch</a> · <a href="examples/hover-rally/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/one-day-of-tides/README.md"><img src="docs/media/still-one-day-of-tides.webp" width="100%" alt="A rowing boat afloat in a ship's wake"></a><br><b>One Day of Tides</b><br>A passing ship's wake floats a stranded boat.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/one-day-of-tides-720.mp4">Watch</a> · <a href="examples/one-day-of-tides/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/seed-world/README.md"><img src="docs/media/still-seed-world.webp" width="100%" alt="A dandelion clock lets its seeds go"></a><br><b>A World from a Seed</b><br>A gust puts a seed down where it can grow.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/seed-world-720.mp4">Watch</a> · <a href="examples/seed-world/README.md">Tutorial</a></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="examples/the-last-train/README.md"><img src="docs/media/still-the-last-train.webp" width="100%" alt="A rat leaps the gap into an open train door"></a><br><b>The Last Train</b><br>A rat waits where the doors always stop.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/the-last-train-720.mp4">Watch</a> · <a href="examples/the-last-train/README.md">Tutorial</a></td>
<td width="33%" valign="top"><a href="examples/storm-front/README.md"><img src="docs/media/still-storm-front.webp" width="100%" alt="A copper weathercock in a flash of lightning"></a><br><b>Storm Front</b><br>A gust breaks a rusted weathercock free.<br><a href="https://github.com/enlightenanimation/render-box/releases/download/tutorial-films-2/storm-front-720.mp4">Watch</a> · <a href="examples/storm-front/README.md">Tutorial</a></td>
<td width="33%" valign="top"></td>
</tr>
</table>

[All the films and how to build them](docs/films.md)

### Blender

`blender.preview` and `blender.render` take a `.blend`, a Python script, or both, and render Cycles frames; a range of
more than 24 frames is split across machines. `render setup --only blender` fetches Blender 5.3 and the engine's
Blender scripts, each checked by SHA-256. On a Mac on 4 December 2026, Blender's factory cube rendered at 640×360 and 16 samples in
10.6 seconds. [The Blender skill](skills/render-box-blender/SKILL.md)

<img src="docs/media/storm-front.webp" width="640" alt="Close on the copper weathercock: the rust gives and it swings round into the storm">

### Video and audio

FFmpeg cuts, joins and encodes. The Docker image adds SuperCollider, Csound and FluidSynth to make sound, and
whisper.cpp to read speech back. An agent cannot hear, so the [sound skill](skills/render-box-audio/SKILL.md) draws
a film's sound as a sheet it can read. This is The Chain Reaction's: you can see the music stop as the last block rocks.

<img src="docs/media/sound-sheet.webp" width="100%" alt="The sound sheet of The Chain Reaction: cuts, beats, events, loudness and spectrum">

### Pages and documents

Typst for posters and PDFs, Chromium for a web page as a still, a PDF or a video, and, in the Docker image, Manim,
three.js and Godot for moving diagrams and 3D scenes. This poster is the [first render](docs/first-render.md): one
Typst file in, one PNG out. [The pages skill](skills/render-box-pages/SKILL.md)

<img src="docs/media/first-render-poster.webp" width="420" alt="The first-render poster: a cream headline, Hello from Render, on a dark blue page">

### The models

In the Docker image, SAM 2.1, Grounding DINO and Depth Anything see what is in a shot, on a CPU. Type “rubber duck”
and get a matte for every frame, and the depth. Every tool is pinned with its licence, and none bars commercial use.
[The models and what their runs showed](docs/ml-models.md)

<img src="docs/media/rain-cut.webp" width="100%" alt="A frame of Rain, the duck cut out, and its depth">

### The studio kit

A film made in stages, from premise and script through boards, shots, edit, score and mix to the grade. Each stage is
made by a model and approved by a gate: numbers first, then votes from at least three model families. A failed gate
reruns only its stage. Start with the [studio skill](skills/render-box-studio/SKILL.md).

```text
brief → premise → story bible → script → theme and tempo → shot cards → look
→ boards → animatic → previs → assets → lighting → anchors → voice
→ animation → shots → edit → score → mix → grade and deliver
```

## Documentation

| Page | What it covers |
| :-- | :-- |
| **[First render](docs/first-render.md)** | Install the engine, render a poster, check its receipt |
| **[Connect an AI agent](docs/agents.md)** | Claude Code, Codex and others, the skills, a first render as tool calls |
| **[Self-hosting](docs/self-hosting.md)** | Settings, sizing, a TLS proxy, and how it works inside |
| **[Films](docs/films.md)** | Every film, how it is built and how to change it |
| **[What's inside](docs/ml-models.md)** | Every tool and model, its licence, and whether it has run |
| **[The map for agents](docs/index/llms.txt)** | One short page in the order an agent looks things up |
| **[Release notes](docs/release-notes.md)** | What changed, newest first |

## What it protects, and what it does not

Every route under `/render/` needs a key, and a key reaches only its own tenant's calls, files and worlds. Workers get signed
links that expire, never a key. Renders are kept 24 hours; worlds until you delete them.

It is made for one trusted team per engine: tenants are a convenience, not a security boundary. Directed voices, lip
sync, grade matching, relighting, upscaling and smoother motion run only on the hosted Superdirector Cloud Render Box, a separate
service. Faces and voices need the documented consent of everyone whose face or voice is used; read the
[identity skill](skills/render-box-identity/SKILL.md) first. [The full list](docs/self-hosting.md#what-it-protects-and-what-it-does-not)

## Community

Found a bug or a wrong line in the docs? [Open an issue](https://github.com/enlightenanimation/render-box/issues).
We would love a new operation, skill or film: [CONTRIBUTING.md](CONTRIBUTING.md) says how, and what evidence a
change needs.

## License

Render Box is under the [Apache License 2.0](LICENSE). Its files that run inside Blender use Blender's Python API, so
they are GPL-3.0-or-later and live in their own repository,
[render-box-blender](https://github.com/enlightenanimation/render-box-blender); this one holds none of them.
`render setup --only blender`, the Docker build and `python3 render/blender_files.py examples` fetch them at a pinned
commit, each checked by SHA-256. The tools inside keep their own licences, listed in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
