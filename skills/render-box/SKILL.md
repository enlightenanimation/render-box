---
name: render-box
description: Render video, images, 3D, documents and diagrams with Render Box (MCP at /render/mcp, REST under /render) with ops_list, call_start, call_wait and call_get. Use for Blender, FFmpeg, HyperFrames page capture, Typst, Manim, Mermaid, Graphviz, SVG and image work, segmentation, dialogue clean-up, and consented face or voice replacement on files you send.
---

# Render with Render Box

Render Box (the engine) runs ops (one tool each) on its own machines and answers the output files. You reach it as the MCP server
`render` (tools named `ops_list`, `call_start`, `call_wait` and so on) or over REST at `http://127.0.0.1:8080/render/...`
with `Authorization: Bearer <key>`. `GET /health` says whether it is up. The README says where the key is.

## 1. Read the ops first

`ops_list {}` lists every op this host may run: its name, its `op_version`, its params (names, types, limits), its
guidance, and whether it is available now. An op the host cannot run says why and what to do. Read the guidance of the
op you will use before you build params. Never guess a param name; send only what the list gives. Use the
`op_version` it lists.

For `video.face_replace`, `audio.voice_convert` or `audio.clean`, read `render-box-identity` first: face and voice
replacement need the documented consent of everyone whose face or voice is used or replaced.

## 2. Put the inputs in

An input is `{name, url, sha256, bytes}`: `name` is the path the op sees, and params name inputs by that name. Three ways:

- **A world** (best when the files will be reused or changed): `world_create {files: [...]}` with each file as
  `{path, content_base64}` (small) or `{path, url, sha256, bytes}`, then `call_start {world: {id}}` loads the world's
  files as inputs under their paths. See `render-box-worlds`.
- **An upload**: `upload_slots {scope?, files: [{name, sha256, bytes}]}` answers for each file a `url` to name as the input
  and, unless `present` is true (the engine already holds the bytes), an `upload_url` to PUT the bytes to with the header
  `x-ms-blob-type: BlockBlob`, before `expires_at`. Hash the bytes yourself; the engine checks them. Name the same scope in the call, session or world write that reads it.
- **A link you already have**: a read link plus its sha256 and byte count.

A call may name up to 64 variants in `items` (one params overlay each); they run at once on separate machines and are
answered in one record. A frame range is one call, never one call per frame.

## 3. Start, follow, collect

1. `call_start {schema: "render.call.v2", op, op_version, params, inputs | world, idempotency_key}`. The key is 8 to 128
   characters of letters, digits and `_.:-`; the same key and body answer the same call, so retry freely. A different
   body under the same key is refused `IDEMPOTENCY_CONFLICT`.
2. `call_wait {call_id, seconds: 45}`. While the state is `queued` or `running`, wait again. States: `queued`,
   `running`, `succeeded`, `failed`, `cancelled`.
3. A succeeded record's `outputs` are `{path, sha256, bytes, media_type, url, expires_at}`. Download `url` (no key
   needed). Outputs are kept a day; `call_get` answers fresh links.

Start independent calls in one message so they run side by side. `call_cancel` stops one; give related calls a `tag`
and `tag_cancel` stops them all. A session (`session_open`, `session_call`, `session_close`) keeps a Blender scene or
model loaded for many quick calls; it holds a machine, so close it.

## 4. Formats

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

## 5. Errors

A refusal that carries `retry_after_s` started nothing: send the same body again after that many seconds.

| Code | Meaning, and what to do |
| --- | --- |
| `BAD_REQUEST` | The body or a param is wrong; the message names which. Fix it, do not retry unchanged. |
| `INPUT_HASH_MISMATCH` or `INPUT_UNREADABLE` | The bytes or link do not match what you named. Upload again with the right hash. |
| `NOT_IN_IMAGE` | The host lacks something the call needs (an H.264 encoder, GSAP). Change the call. |
| `OP_NOT_ALLOWED` | Your key may not call this op. |
| `WALL_EXCEEDED` | It ran past its time limit. Send fewer frames per item, or lower the work. |
| `OP_FAILED` | The tool failed; read the log output in the record, change the input, retry. |
| `OP_OUT_OF_MEMORY` or `OP_DISK_FULL` | The machine's share ran out. Lower resolution or samples, or send smaller items. |
| `RENDER_TENANT_BUSY` | Your key has too many calls open. Wait `retry_after_s`. |
| `RENDER_CAPACITY_FULL` | The call waited an hour for a machine; nothing ran. Send it again. |
| `UNKNOWN_OUTCOME` or `WORKER_LOST` | The machine vanished. Send the same call again with a new `idempotency_key`. |
