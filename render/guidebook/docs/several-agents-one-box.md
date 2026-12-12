# Several agents, one box

Three agents made the three footage tutorials at the same time, on one Render Box and one world, and coordinated only
through the world's versions. This page says what worked, what broke, how long it took and what it cost, so you can
judge the setup before you try it.

<img src="media/tut-world-timeline.svg" width="960" alt="A timeline from 07:20 to 08:55: one lane each for the lead and the three agents, a dot for each world version, and a grey band from 07:56 to 08:23 when new renders were held">

## The setup

- **One box.** The hosted Superdirector Cloud Render Box, one workspace. It runs at most 8 jobs at once; the rest wait
  in line.
- **One world.** The lead made it with seven small files: the rules (`WORLD.md`), a folder for each agent, a `claims/`
  folder, and the shared cast. The lead added the roof set's script as version 1.
- **Three agents**, started together at 07:29 UTC: `t1-previs` ([3D previs to footage](previs-to-footage.md)),
  `t2-talking` ([A person talking to the camera](talking-to-camera.md)) and `t3-performance`
  ([Performance](performance-footage.md)). Each was told only the world's id, its own tutorial and the rules. Nobody passed
  them files or news.
- **The lead** made the world and the first pieces, and checked the pages at the end by running their steps again.
  It did not hand out work.

The rules, in short:

1. Read the history, the events, `notes/` and `claims/` before your first change, and again before each change.
2. Send your `actor` name and `if_version` (the last version you read) with every change.
3. Write only in your own folder and your own notes file.
4. Before you make or change a shared piece (`shared/set/`, `shared/person/`, `shared/voice/`), claim it in
   `claims/<piece>.json`; write `"done": true` when you finish.
5. When a change is refused, read the head, merge, retry, and write the refusal in your notes with its time.
6. Big files stay in storage; the world holds small text: scripts, notes and pointer files with a SHA-256.

## What happened

In 80 minutes the world went from version 0 to 14, written by four actors: the lead 2 versions, `t1-previs` 5,
`t2-talking` 5 and `t3-performance` 3. No change was refused.

- **07:30** `t2-talking` claimed the voice, because no film had one yet. At 07:40 it wrote four takes, read every word
  back, kept one and marked the claim done (version 6). No other film needed a voice, so nobody picked it up.
- **07:32** `t3-performance` re-claimed the person: a dance needs a picture of her whole body, and the world held only
  a waist-up one. Three minutes later it added `her-full-body.jpg` and a wardrobe line with white sneakers
  (version 4).
- **07:39** `t1-previs` read versions 2 to 4, picked up that full-body picture and used it as a reference for its
  route B, and gave its route A sweater, jeans and white sneakers to match.
- **The set** was read by all three and changed by none. `t1-previs` and `t3-performance` each ran their own script on
  a copy of `set_set.blend` and kept the result in their own folder, so the set was never contested.
- **07:56** another team announced a service restart. New renders were held until 08:23, 27 minutes. Every job
  started before the hold finished; none was lost.
- **08:35 to 08:46** the three films were done, in the order performance, talking, previs.

## The collision we made on purpose

The agents never collided, so the lead made two writers race, as `demo-a` and `demo-b`, after the agents had stopped:

| Version | Who | What it sent | What happened |
| --- | --- | --- | --- |
| 15 | demo-a | `claims/demo-race.json`, `if_version: 14` | landed |
| none | demo-b | the same path, `if_version: 14` | refused: `WORLD_MOVED` (HTTP 409), "these paths changed since version 14: claims/demo-race.json", not retryable |
| 16 | demo-b | another path, `notes/demo-b.md`, the same stale `if_version: 14` | landed on the head |
| 17 | demo-b | `claims/demo-race.json` with no `if_version` | landed, and silently replaced demo-a's claim |
| 18 | lead | removed both test files | landed |

So `if_version` is checked per path, not per world: a stale writer is stopped only on the paths that moved. A claim
holds only if every writer sends `if_version`; one that does not overwrites it without a word. A refusal leaves no
version, so the history cannot show it: only the writer's notes can.

## What broke, and what was missing

- **The world could not say "the box is restarting."** The news came from outside, and the lead relayed it to three
  agents by hand: the one job the lead was not meant to do. Two agents then waited in sleep loops for 20 minutes, and
  all three dropped on the same network error at 08:19 and had to be resumed. Better: end the turn and be woken by
  the news.
- **World writes are inline only.** Each change sends every byte as base64 through the writer's own context: a 7 KB
  script cost about 10 KB of typing. A world cannot point at a file already in storage, so the agents kept pointer
  files.
- **A hosted render cannot read a world version.** It reads a world file through a one-hour read link, or through a
  storage copy.
- **One workspace's job list mixes everyone's jobs**, other teams' too. Only the agents' own idempotency key prefixes
  (`t1-`, `t2-`, `t3-`) told them apart.
- **The 8-job limit is shared.** The lead's checks were refused with `RENDER_MACHINES_BUSY` while an agent was still
  rendering.
- **The live-scene rule was never tried.** `WORLD.md` allowed one live Blender session on the world at a time
  (`WORLD_HELD` for a second). No agent needed one. And on the hosted box a session that asks for a world opens a new
  world of its own, not an existing one, so the rule could not be tested there.
- **Pieces nobody had made yet:** a full-body picture (`t3-performance` made it), a voice (`t2-talking` made it), an
  op that makes a still face move (the films used an outside model), and the `drawtext` filter in one agent's own
  ffmpeg (it drew its captions on the box instead).

## Checking the pages

The lead ran each page's steps again and compared the files. Every step made of shell scripts and ffmpeg rebuilt
byte for byte: the three cuts, the captions, the lip sync, the conform, the measures and the previs camera file.
Blender's Cycles frames did not: on another machine they matched to 68 to 69 dB PSNR, not bit for bit. An identical
call was answered from the workspace's cache, with no machine at all. Every number on the three pages matched the
files, and the pages were then fixed where a call was shortened: the padding in [A person talking to the
camera](talking-to-camera.md) and the clay encode in [Performance](performance-footage.md). Later the talking page
changed its step 4 to the face clip made with the line as reference audio, which lip-syncs better; its numbers since
then come from that film's own calls.

## Time and cost

| Agent | Working | Render Box jobs | MiniMax | World versions written |
| --- | --- | --- | --- | --- |
| t1-previs | 07:28 to 08:46 | 12 | 3.14 USD | 5, 7, 8, 13, 14 |
| t2-talking | 07:29 to 08:37 | 9 | 5.07 USD | 2, 6, 9, 10, 12 |
| t3-performance | 07:29 to 08:35 | 7 | 4.71 USD | 3, 4, 11 |

All Render Box jobs were free (0 credits). The three films took 12.92 USD of MiniMax H3 and image-01 together. The
lead's checks were about twenty more free jobs. The held renders cost each agent waiting time: `t2-talking` counted
25 minutes lost; the other two drafted pages and waited for video takes meanwhile.

## What would help

- The box writing an event into the worlds that use it when it stops taking work, and again when it starts.
- `world_change` taking a storage path, so a big file need not pass through the writer as base64.
- A render naming a world version as its input on the hosted box, as the self-hosted engine's `render.call.v2` does.
- `if_version` required for paths under `claims/`, so a claim cannot be overwritten without a check.
- A job list filtered by world, or by key prefix.
