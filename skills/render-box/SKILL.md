---
name: render-box
description: "Render video, images, 3D, documents and diagrams with Render Box (MCP at /render/mcp, REST under /render) with ops_list, call_start, call_wait and call_get. Use for Blender, FFmpeg, HyperFrames page capture, Typst, Manim, Mermaid, Graphviz, SVG and image work, segmentation, dialogue clean-up, and consented face or voice replacement on files you send."
---

# Render with Render Box

Render Box (the engine) runs ops (one tool each) on its own machines and answers the output files. You reach it as the MCP server
`render` (tools named `ops_list`, `call_start`, `call_wait` and so on) or over REST at `http://127.0.0.1:8080/render/...`
with `Authorization: Bearer <key>`. `GET /health` says whether it is up. The README says where the key is.

## 1. Plan the result and find the guidance

For creative work, start with `render-box-planning`. Describe what the audience should see or hear, the things to protect and how to tell when the result works. Suggest a short plan before rendering. Before each step use the index to find the method and the relevant style, then read each applicable page. Reuse valid readings when nothing has changed.

Look first. Define the look before any render: the goal, the style and the checks. `docs_list` with the request in plain words answers with a `grid` object when it names a kind of project or a style: the project's skill, the style's file in `docs/styles/`, and the cell between them (fit, the route of operations, the gap to expect). Read the skill and the style file before the first step and look them up again during each later step. Write only source into a world version, render each version once, judge it against its parent, and add complexity in the order the project skill gives until the brief is met.

For revisions, competing ideas or work that spans calls, open `render-box-worlds` first. Reopen the accepted project or create one when authorized. Keep only the recipe, code and source assets remotely in the project. Compare each candidate against its parent and the brief. Add a step only to correct an observed problem. For a recipe world, use its exact numbered version and send `style_receipt` as well as `skill_receipt` on the open MCP. See `docs/world-render.md`.

`ops_list {}` lists every op this host may run: its name, its `op_version`, its params (names, types, limits), its
guidance, and whether it is available now. An op the host cannot run says why and what to do. Read the guidance of the
op you will use before you build params. Never guess a param name; send only what the list gives. Use the
`op_version` it lists.

For hosted jobs, `machines` gives eligible worker kinds in preference order. SuperDirector exposes the default
row's `eligibleMachines` and `requiresGpu` in `render_ops` where available. The legacy `compute` selector can
say `cpu` for a GPU-only operation. Omit it when requesting a quote and return the quoted request unchanged.
These fields describe eligibility. Use the completed job's meters to see which worker actually ran.

To find how to do something, ask `docs_list` with the task in your own words and read the top page with `docs_get`.
A question with two parts (a job and the check or tool it needs) takes two calls: read the top page, then the pages
its Links and Linked from sections list. On a sealed set of such questions that found the answer 83% of the time, against 66% for the top page alone.

For `video.face_replace`, `audio.voice_convert` or `audio.clean`, read `render-box-identity` first: face and voice
replacement need the documented consent of everyone whose face or voice is used or replaced.

For orchestral or electronic composition and sample chopping, read `render-box-sound-synthesis` for
the editable score writer. Search `face swap`, `voice clone` or `human identity alignment` to find the
performance tools. On SuperDirector, read the relevant skill through `render_docs` before quoting or
starting an operation. A search result alone does not count as a read.

## Model selection

For proposed additions, [model_budget.py](model_budget.py) checks the 2 GB limit on the sum of required
weights and the 300-second median of warm calls on the intended device. Run it on a JSON file with
`weights` mapping each checkpoint to its byte count, `warm_seconds` listing measured times for one workload,
and `rights_checked` true only after checking both code and weight permissions. Count the decoder,
encoder and any additional required checkpoints. Use an empty weights object for weightless tools.
Record at least two successful warm calls on the same device and workload. Prefer three or more.
Keep the first cold pass separate. Never repeat a single timing to fill the list. Review failures separately.
A single warm time counts as one run and leaves the median unknown. Supply another measurement before
using the timing for admission. Run `python3 skills/render-box/model_budget.py candidate.json` from the
engine root. Only `within_budget` exits successfully.
Existing image pins are recorded separately. Check availability on the current host before planning work.

## 2. Put the inputs in

An input is `{name, url, sha256, bytes}`: `name` is the path the op sees, and params name inputs by that name. Three ways:

- **A world** (best when the files will be reused or changed): `world_create {files: [...]}` with each file as
  `{path, content}` (text as it is), `{path, content_base64}` (small bytes) or `{path, url, sha256, bytes}`, then `call_start {world: {id}}` loads the world's
  files as inputs under their paths for a legacy world. For new projects use the recipe and numeric version described in `render-box-worlds`.
- **An upload**: `upload_slots {scope?, files: [{name, sha256, bytes}]}` answers for each file a `url` to name as the input
  and, unless `present` is true (the engine already holds the bytes), an `upload_url` to PUT the bytes to with the header
  `x-ms-blob-type: BlockBlob`, before `expires_at`. Hash the bytes yourself; the engine checks them. Name the same scope in the call, session or world write that reads it.
- **A link you already have**: a read link plus its sha256 and byte count.
- **A public YouTube video (`media.fetch`)**: when authorized on your tenant key (`public-video` egress), call `media.fetch` with the 11-character `video_id` (optional `max_height` default 720, `max_seconds` default 1200) to fetch `out/video.mp4` and `out/info.json` with no inputs needed, then pass those outputs into downstream ops.

A call may name up to 64 variants in `items` (one params overlay each); they run side by side as machines free, each on
its own machine unless the op's `seats` is over 1, and are answered in one record. A frame range is one call, never one
call per frame.

## 3. Start, follow, collect

1. On the MCP, read the op's skill with `docs_get {path}` first (`docs_list {q: "<op>"}` names it in `skills`). Check
   that its `skill_ops` holds your op and pass its `skill_receipt` at the top level of `call_start`, `world_call`,
   `session_open`, `session_call` and `world_render_diff`. A skill read elsewhere (on your computer, or the Knowledge MCP) gives no receipt.
   On SuperDirector the read is `render_docs {path}`; pass its `skillReceipt` to `render_quote` and `render_start`.
2. `call_start {schema: "render.call.v2", op, op_version, params, inputs | world, idempotency_key, skill_receipt}`. The
   key is 8 to 128 characters of letters, digits and `_.:-`; the same key and body answer the same call, so retry
   freely. A different body under the same key is refused `IDEMPOTENCY_CONFLICT`.
3. `call_wait {call_id, seconds: 45}`. While the state is `queued` or `running`, wait again. States: `queued`,
   `running`, `succeeded`, `failed`, `cancelled`.
4. A succeeded record's `outputs` are `{path, sha256, bytes, media_type, url, expires_at}`. Download `url` (no key
   needed). Outputs are kept a day; `call_get` answers fresh links.

Start independent calls in one message so they run side by side. `call_cancel` stops one; give related calls a `tag`
and `tag_cancel` stops them all. A session (`session_open`, `session_call`, `session_close`) keeps a Blender scene or
model loaded for many quick calls; it holds a machine, so close it.

## 4. Work longer than one call

A call that names no `limits.wall_s` gets the `default_wall_s` that `ops_list` lists, often far below the ceiling
`wall_s_max` (at most 3600 s); a Blender item of more than one frame already gets the ceiling. Name a longer
`limits.wall_s`, up to the ceiling, before you split anything. A call, or an item of one, that runs past its wall fails
`WALL_EXCEEDED` (a call with items then fails `ITEMS_FAILED`) and is not continued. Longer work is a chain of calls, each
well inside its wall:

1. Split what is independent first: frames, shots, variants, as one call's `items` (up to 64, run side by side as
   machines free). A Blender range over 24 frames splits itself into items of 24, at most 64 of them (1536 frames). Each
   item must finish inside the wall, so at high samples send your own items of fewer frames. Each item's outputs are in
   its `items[]` row; one failed item fails the call `ITEMS_FAILED`, so send again only the failed ranges.
2. Split what must run in order into stages that each end in files (bake, then render, then encode and mix). Pass a
   stage's outputs to the next as inputs: `url`, `sha256` and `bytes` from each output row and a `name` you choose
   (up to 20000 inputs). A row with `ref` instead of `url` is that input unchanged: pass the input itself.
3. Keep all of a chain's calls, world writes and its `tag` in one `scope`: an output is read only in the scope of the
   call that made it. `tag_cancel` then stops the whole chain.
4. To resume a project, keep the code, recipe and source changes in numbered versions. Keep stage
   outputs outside the project, keyed to the version and job in separate storage. Reuse unchanged steps
   when their inputs agree. Never checkpoint build products into the source world.
5. A key names one call, failed or not, until two days after it ends: key each stage by chain, stage and try
   (`film7.render.2`).
6. Outputs and their links end a day after the call finishes. Use `call_get` within that day for fresh links.
   Preserve needed results separately before expiry.

## 5. Formats

Each row of the op list that chooses a codec states its own host's default video.

- **Open image (Docker).** The default is VP9 with Opus in WebM (an output a row names `.mp4` is then `.webm`); an MP4
  container you ask for holds AV1. H.264 is off unless the operator ran `enable-openh264` (then ask for `h264`
  explicitly, with `video_bitrate_k`, not CRF). HEVC is not available. For H.264 or HEVC deliverables, render here and
  encode on your own machine. A native install uses the host's own FFmpeg: where that has x264, the default is H.264 in
  MP4.
- **Hosted Render Box.** The default is H.264 (x264) with AAC in MP4. `media.transcode` also makes HEVC (x265), VP9, AV1,
  ProRes and GIF, and takes `crf` (not for ProRes or GIF).
- **`ffmpeg.run` anywhere** refuses `libx264` and `libx265` by name (in both images it is an LGPL build): write AV1
  (`libsvtav1`) there, then make the delivery file with `media.transcode`.

## 6. Errors

A refusal that carries `retry_after_s` started nothing: send the same body again after that many seconds.

| Code | Meaning, and what to do |
| --- | --- |
| `SKILL_REQUIRED` | The MCP call carried no current `skill_receipt` for its op; nothing started. Read one of the listed `skills` with `docs_get`, then send the call again with its `skill_receipt`. A receipt lasts one hour and ends when the server restarts. |
| `BAD_REQUEST` | The body or a param is wrong; the message names which. Fix it, do not retry unchanged. |
| `INPUT_HASH_MISMATCH` or `INPUT_UNREADABLE` | The bytes or link do not match what you named. Upload again with the right hash. |
| `NOT_IN_IMAGE` | The host lacks something the call needs (an H.264 encoder, GSAP). Change the call. |
| `OP_NOT_ALLOWED` | Your key may not call this op. |
| `WALL_EXCEEDED` | It ran past its time limit. Name a longer `limits.wall_s` if below the ceiling, send fewer frames per item, or chain it (section 4). |
| `OP_FAILED` | The tool failed; read the log output in the record, change the input, retry. |
| `OP_OUT_OF_MEMORY` or `OP_DISK_FULL` | The machine's share ran out. Lower resolution or samples, or send smaller items. |
| `RENDER_TENANT_BUSY` | Your key has too many calls open. Wait `retry_after_s`. |
| `RENDER_CAPACITY_FULL` | The call waited an hour for a machine; nothing ran. Send it again. |
| `UNKNOWN_OUTCOME` or `WORKER_LOST` | The machine vanished. Send the same call again with a new `idempotency_key`. |

## Choosing and checking image components

The host uses `aiohttp` for HTTP. If two reads return different statuses, record the request ID and HTTP status before retrying. Preserve idempotency keys for writes. The installer uses `uv` for Python environments and the worker uses `setpriv` to drop privileges. For missing imports check the chosen image and package pins. For permission errors check the input and output paths inside the world. These are infrastructure dependencies, never extra operation names.
